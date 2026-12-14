#pragma once
static Buffer *contOwned(spi_slave_transaction_t *t) {
    for(auto &b:buffers)if(&b.trans==t)return &b;
    return nullptr;
}
static bool contOpen(Counts &previous,spi_slave_transaction_t *&current,uint32_t &generation,bool &dirty) {
    dirty=false;current=armed;generation=armGeneration;Counts c;
    if(!current || !contOwned(current) || !snapshot(c) || c.rows!=previous.rows || c.dots!=previous.dots ||
       c.filtered!=previous.filtered || c.filtered!=c.filteredAfter)return false;
    if(uint32_t(cycles()-lastRowCycles)>=HANDOVER_LIMIT_US*cyclesPerUs)return false;
    dirty=true;GPIO.out_w1tc=1u<<PIN_CS_OUT;
    const uint32_t elapsed=cycles()-lastRowCycles;
    if(elapsed>=HANDOVER_LIMIT_US*cyclesPerUs) {GPIO.out_w1ts=1u<<PIN_CS_OUT;return false;}
    const uint32_t us=elapsed/cyclesPerUs;if(us>contMaxAlignment)contMaxAlignment=us;
    dirty=false;return true;
}
// 0: still driver-owned, 1: reclaimed cleanly, -1: ownership is unsafe.
static int contDiscard(spi_slave_transaction_t *discarded,uint32_t generation,bool probe) {
    GPIO.out_w1ts=1u<<PIN_CS_OUT;
    spi_slave_transaction_t *finished=nullptr;
    esp_err_t result=descriptorResult(HOST,&finished,0);
    if(result!=ESP_OK && result!=ESP_ERR_TIMEOUT)return -1;
    if(result==ESP_ERR_TIMEOUT && probe) {
        // A zero-clock transaction may not finish on CS alone. After clocks return,
        // clock only the still-owned suspect descriptor until the first DCLK move.
        const int16_t before=fastDotCount();const uint32_t start=micros();
        GPIO.out_w1tc=1u<<PIN_CS_OUT;
        while(fastDotCount()==before && uint32_t(micros()-start)<1000) {}
        GPIO.out_w1ts=1u<<PIN_CS_OUT;
        result=descriptorResult(HOST,&finished,pdMS_TO_TICKS(2));
        contEmit("DISCARD_PROBE",uint32_t(micros()-start));
    }
    if(result==ESP_ERR_TIMEOUT)return 0;
    if(result!=ESP_OK || finished!=discarded)return -1;
    Buffer *b=contOwned(finished);
    if(!b || finished->user!=b)return -1;
    const uint32_t bits=finished->trans_len;
#ifdef DMD_DISCARD_COMPARE
    if(discardReclaimPending && !discard_compare::ownedCompletion(finished==discarded,b!=nullptr,finished->user==b,bits)) {
        discardState.disposition="OWNERSHIP_COMPLETION_FAILED";return -1;
    }
#endif
#ifdef DMD_DESCRIPTOR_TRACE
    if(!descriptorTraceClosed)descriptorRecord("DISCARD_RESULT",finished,generation,0,0,bits,probe);
#endif
    // A second unseen setup generation could contain clocked, unvalidated data.
    const uint32_t ready=micros();
    while(armGeneration==generation && uint32_t(micros()-ready)<2000)taskYIELD();
    if(armGeneration-generation!=1 || !armed || armed==discarded || !contOwned(armed))return -1;
#ifdef DMD_DISCARD_COMPARE
    if(discardReclaimPending) {
        Buffer *nextOwned=contOwned(armed);
        if(!discard_compare::nextSafe(generation,armGeneration,armed!=discarded,nextOwned!=nullptr,nextOwned && armed->user==nextOwned)) {
            discardState.disposition="OWNERSHIP_NEXT_FAILED";return -1;
        }
        descriptorRecord("EXPERIMENT_OWNERSHIP_PASS",discarded,generation,1,0,bits,1,armCallbackCycles,0,0,armed,armGeneration);
    }
#endif
    memset(b->data,0xa5,BUFFER_BYTES);memset(&b->trans,0,sizeof(b->trans));
    b->trans.length=BUFFER_BYTES*8;b->trans.rx_buffer=b->data;b->trans.user=b;
    if(descriptorQueue(HOST,&b->trans,0)!=ESP_OK)return -1;
#ifdef DMD_DESCRIPTOR_TRACE
    if(!descriptorTraceClosed)descriptorRecord("DISCARDED",discarded,generation,0,0,bits,probe,armCallbackCycles,0,0,armed,armGeneration);
#endif
#ifdef DMD_DISCARD_COMPARE
    if(discardReclaimPending) {
        discardReclaimPending=false;discardState.completed();
        contEmit("EXPERIMENT_DISCARDED",1,bits,bits/8,armGeneration);
    }
#endif
#ifdef DMD_GPIO_LOSS_WINDOW
    if(__atomic_load_n(&lossArmed,__ATOMIC_ACQUIRE)==2)startupGpioSnapshot("AFTER_RECLAIM");
#endif
    contEmit("DISCARDED_DMA",bits,probe,armGeneration);return 1;
}
#ifdef DMD_RCLK_QUALIFY
static void contDisarmRowInterrupt() {
    detachInterrupt(digitalPinToInterrupt(PIN_RCLK));
    ulTaskNotifyTake(pdTRUE,0);
}

// Poll the existing hardware counters with the GPIO interrupt detached.
// Raw PCNT deltas are modulo PCNT_LIMIT; consecutive windows and the
// independent RD cadence reduce false matches before normal alignment.
static bool contPlausibleClocks(uint32_t us,int rows,int dots,int marks) {
    if(us<3000 || us>8000 || rows<1 || marks>2)return false;
    const int expectedRows=int((us+128)/256);
    const int rowError=rows-expectedRows;
    const int dotError=dots-128*rows;
    return rowError>=-2 && rowError<=2 && dotError>=-256 && dotError<=256;
}
#endif

static void contEnterWait(bool silent,const char *reason) {
    GPIO.out_w1ts=1u<<PIN_CS_OUT;
#ifdef DMD_RCLK_QUALIFY
    contDisarmRowInterrupt();
#endif
#ifdef DMD_GPIO_LOSS_WINDOW
    if(silent){lossWindowArm();startupGpioSnapshot("SIGNAL_LOSS");}
#endif
    bool fresh=false,marked=false;
    portENTER_CRITICAL(&contMux);
    const uint32_t oldLosses=contSession.losses;
    fresh=contSession.enterWait(silent);marked=contSession.losses!=oldLosses;
    replicaErrors=contSession.errors;contWaiting=true;
    portEXIT_CRITICAL(&contMux);
    __atomic_add_fetch(&replicaEpoch,1,__ATOMIC_RELEASE);
    contEmit(fresh?"WAITING_OUTAGE":(contSession.hasImage?"WAITING_RETRY":"WAITING_STARTUP_RETRY"),processed,replicaBuilt,replicaLatestCRC,silent);
    if(marked)contEmit("SIGNAL_LOSS",contSession.losses);
    (void)reason;
}
struct ContHandoverFailure {
    uint32_t transaction, candidate, elapsedCycles, bitLength;
    int rowDelta, dotDelta, handoverDotDelta;
    esp_err_t spiResult;
    bool bitsKnown, dotSampled;
    uint32_t deadlineStart, callbackEntry, generationSample;
    bool callbackSeen;
};

static const char *contHandoverReason(ReopenError error,const ReopenResult &timing) {
    switch(error) {
        case ReopenError::NOT_READY:
            if(!timing.callbackSeen)return "SPI setup callback not observed by deadline";
            if(!timing.next)return "SPI setup callback has no armed descriptor";
            return "SPI setup callback observed too late";
        case ReopenError::CLOCKS:return "DCLK advanced while CS was high";
        case ReopenError::DEADLINE:return "deadline exceeded before CS reopen";
        case ReopenError::LATE_WRITE:return "deadline exceeded at CS reopen";
        case ReopenError::NONE:return nullptr;
    }
    return "unknown handover error";
}

void loop() {
    static bool ran=false;if(ran){delay(1000);return;}ran=true;
    stage("20 continuous replica entered; no refresh limit");
    const UBaseType_t saved=uxTaskPriorityGet(nullptr);
    vTaskPrioritySet(nullptr,configMAX_PRIORITIES-4);
    acquisitionTask=xTaskGetCurrentTaskHandle();
#ifdef DMD_STARTUP_GPIO
    startupGpioSnapshot("PRE_ATTACH");
#endif
#ifndef DMD_RCLK_QUALIFY
    attachInterrupt(digitalPinToInterrupt(PIN_RCLK),onRow,RISING);
#endif
#ifdef DMD_STARTUP_GPIO
    startupGpioSnapshot("POST_ATTACH");
#endif
#ifdef DMD_RCLK_QUALIFY
    stage("22 continuous signal monitor polling; GPIO25 interrupt detached");
#else
    stage("22 continuous signal monitor attached; startup silence is waiting");
#endif
    uint32_t frames=0,candidate=1,phase=0,generation=0;
    bool active=false,pending=false;
#ifdef DMD_BOOT_LOG
    bool loggedClock = false, loggedAlignment = false;
#endif
    spi_slave_transaction_t *current=nullptr,*discarded=nullptr;
    uint32_t discardedGeneration=0;
    Counts previous={},monitor={};snapshot(monitor);
    uint32_t lastActivity=micros();const char *fatalReason=nullptr;
#ifdef DMD_RCLK_QUALIFY
    uint32_t previousPoll=lastActivity;
    unsigned goodWindows=0;
    int qualifiedMarkers=0;
#endif
    ContHandoverFailure handoverFailure={};
#ifdef DMD_FINAL_ROW_TIMING
    ContRowTiming failedRowTiming={};
#endif
#ifdef DMD_WS_PHASE_DIAG
    WsPhase failurePhase = WsPhase::WifiOnly;
#endif
    while(!fatalReason) {
#ifdef DMD_DISCARD_COMPARE
        if(discardReclaimPending && uint32_t(micros()-discardReclaimStarted)>=discardReclaimLimitUs) {
            discardState.disposition="OWNERSHIP_RECLAIM_TIMEOUT";
            fatalReason="Experimental DMA ownership reclaim timeout";break;
        }
#endif
        if(!active) {
            if(pending) {
                const int result=contDiscard(discarded,discardedGeneration,false);
                if(result<0){
#ifdef DMD_DISCARD_COMPARE
                    if(discardReclaimPending){discardState.disposition="OWNERSHIP_FAILED";descriptorRecord("EXPERIMENT_OWNERSHIP_FAILED",discarded,discardedGeneration,1);}
#endif
                    fatalReason="DMA ownership unsafe while waiting";break;}
                if(result>0)pending=false;
            }
            vTaskDelay(pdMS_TO_TICKS(5));Counts now={};
            if(!snapshot(now)){fatalReason="Counter read error while waiting";break;}
            const int dr=delta(now.rows,monitor.rows),dd=delta(now.dots,monitor.dots);
#ifdef DMD_BOOT_LOG
            if (!loggedClock && dr > 0) {
                loggedClock = true;
                bootlog::record(BootEvent::RclkSeen, dr);
            }
#endif
#ifdef DMD_RCLK_QUALIFY
            const uint32_t polled=micros();
            const int marks=delta(now.filtered,monitor.filtered);
            if(
#ifdef DMD_WS_BEFORE_CAPTURE
                wsReady.load() &&
#endif
                contPlausibleClocks(polled-previousPoll,dr,dd,marks)) {
                ++goodWindows;
                qualifiedMarkers+=marks;
            } else {
                goodWindows=0;
                qualifiedMarkers=0;
            }
            previousPoll=polled;
#endif
            monitor=now;
#ifdef DMD_RCLK_QUALIFY
            if(goodWindows<4 || qualifiedMarkers<1) {
#else
            if(!dr || dd<128) {
#endif
                if(uint32_t(micros()-lastActivity)>10000) {
                    bool marked=false;portENTER_CRITICAL(&contMux);marked=contSession.markSilent();portEXIT_CRITICAL(&contMux);
                    if(marked)contEmit("SIGNAL_LOSS",contSession.losses);
                }
                continue;
            }
            lastActivity=micros();
            portENTER_CRITICAL(&contMux);contSession.returned(lastActivity);portEXIT_CRITICAL(&contMux);
            contEmit("SIGNAL_RETURN",dr,dd,replicaBuilt,contSession.attempts);
            if(pending) {
                const int result=contDiscard(discarded,discardedGeneration,
#ifdef DMD_DISCARD_COMPARE
                    !discardReclaimPending
#else
                    true
#endif
                );
                if(result<0){
#ifdef DMD_DISCARD_COMPARE
                    if(discardReclaimPending){discardState.disposition="OWNERSHIP_FAILED";descriptorRecord("EXPERIMENT_OWNERSHIP_FAILED",discarded,discardedGeneration,1);}
#endif
                    fatalReason="DMA ownership unsafe after signal return";break;}
                if(!result)continue;
                pending=false;
            }
            ulTaskNotifyTake(pdTRUE,0);
#ifdef DMD_RCLK_QUALIFY
            contEmit("RCLK_QUALIFIED",dr,dd,goodWindows,qualifiedMarkers);
            goodWindows=0;
            qualifiedMarkers=0;
            attachInterrupt(digitalPinToInterrupt(PIN_RCLK),onRow,RISING);
#endif
            if(!initialMarker(previous)){
#ifdef DMD_RCLK_QUALIFY
                contDisarmRowInterrupt();
                previousPoll=micros();
#endif
                contEmit("ALIGN_RETRY",1);snapshot(monitor);continue;
            }
            bool dirty=false;
            if(!contOpen(previous,current,generation,dirty)) {
#ifdef DMD_DESCRIPTOR_TRACE
                if(!descriptorTraceClosed)descriptorRecord("ALIGN_RETRY",current,generation,candidate,frames+1,unsigned(dirty),armCallbackCycles);
#endif
#ifdef DMD_DISCARD_COMPARE
                if(dirty)discardState.natural(discardSelected.load(),candidate,"NATURAL_DIRTY_ALIGNMENT");
#endif
                if(dirty){pending=true;discarded=current;discardedGeneration=generation;++candidate;}
#ifdef DMD_RCLK_QUALIFY
                contDisarmRowInterrupt();
                previousPoll=micros();
#endif
                contEmit("ALIGN_RETRY",2);snapshot(monitor);continue;
            }
            filterPrevious=previous;filterLast={previous,UINT32_MAX,0,0,previous.levelEnd};
#ifdef DMD_DESCRIPTOR_TRACE
            if(!descriptorTraceClosed)descriptorRecord("ALIGNED",current,generation,candidate,frames+1,armCallbackCycles);
#endif
#ifdef DMD_DISCARD_COMPARE
            if(discardState.reclaimed)discardState.disposition="RECLAIMED_REALIGNED";
#endif
            phase=0;active=true;
#ifdef DMD_BOOT_LOG
            if (!loggedAlignment) {
                loggedAlignment = true;
                bootlog::record(BootEvent::RdAligned);
            }
#endif
            contEmit("ALIGNED",previous.rows,previous.dots,previous.filtered,contMaxAlignment);
            continue;
        }
        const uint32_t notifications=ulTaskNotifyTake(pdTRUE,pdMS_TO_TICKS(10));
        if(!notifications) {
#ifdef DMD_DESCRIPTOR_TRACE
            if(!descriptorTraceClosed)descriptorRecord("TIMEOUT",current,generation,candidate,frames+1,phase);
#endif
#ifdef DMD_DISCARD_COMPARE
            discardState.natural(discardSelected.load(),candidate,"NATURAL_RCLK_TIMEOUT");
#endif
            contEnterWait(true,"RCLK timeout");pending=true;discarded=current;discardedGeneration=generation;
            ++candidate;active=false;snapshot(monitor);lastActivity=micros();continue;
        }
#ifdef DMD_FINAL_ROW_TIMING
        const uint32_t notifyCycle=phase==31?cycles():0;
#endif
        delayMicroseconds(10);const bool endFrame=phase==31;
#ifdef DMD_FINAL_ROW_TIMING
        const uint32_t settledCycle=endFrame?cycles():0;
#endif
        uint32_t closedCycles=0,closedUs=0;
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
        uint32_t timestampDone=0;
#endif
        if(endFrame){
            GPIO.out_w1ts=1u<<PIN_CS_OUT;closedCycles=cycles();
#ifndef DMD_DEFER_ACQUISITION_TIMESTAMP
            closedUs=micros();
#endif
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
            timestampDone=cycles();
#endif
        }
        const uint32_t isr=lastRowCycles;Counts c;
#ifdef DMD_FINAL_ROW_TIMING
        const uint32_t snapshotStart=endFrame?cycles():0;
#endif
        if(!snapshot(c)){fatalReason="Counter read error";break;}
#ifdef DMD_FINAL_ROW_TIMING
        const uint32_t snapshotEnd=endFrame?cycles():0;
#endif
        const int dr=delta(c.rows,previous.rows),dd=delta(c.dots,previous.dots),df=delta(c.filtered,previous.filtered);
        const RdTraceRow row={c,frames*32+phase,notifications,isr,c.levelEnd};
        if(notifications!=1 || dr!=1 || dd!=128 || df!=(endFrame?1:0) || c.filtered!=c.filteredAfter) {
#ifdef DMD_DESCRIPTOR_TRACE
            if(!descriptorTraceClosed)descriptorRecord("VALIDATION_FAULT",current,generation,candidate,frames+1,phase,dr,dd,df,notifications);
#endif
#ifdef DMD_DISCARD_COMPARE
            discardState.natural(discardSelected.load(),candidate,"NATURAL_VALIDATION_FAULT");
#endif
            contEnterWait(false,"Clock or filtered RD validation mismatch");
            contEmit("VALIDATION_FAULT",phase,dr,dd,df);recordRdRow(row);
            pending=true;discarded=current;discardedGeneration=generation;++candidate;active=false;
            snapshot(monitor);lastActivity=micros();continue;
        }
        previous=c;
        if(!endFrame){recordRdRow(row);++phase;continue;}
#ifdef DMD_DISCARD_COMPARE
        // After all candidate-1 row checks, with CS HIGH, before any normal handover.
        if(candidate==1 && discardState.trigger(discardSelected.load(),candidate,true)) {
            descriptorRecord("EXPERIMENT_TRIGGER",current,generation,candidate,0,32,FRAME_BYTES*8);
            contEmit("EXPERIMENT_DISCARD_TRIGGER",candidate,generation,32,FRAME_BYTES);
            recordRdRow(row);
            contEnterWait(false,"Explicit experiment first-candidate discard");
            pending=true;discarded=current;discardedGeneration=generation;
            discardReclaimPending=true;discardReclaimStarted=micros();
            ++candidate;active=false;snapshot(monitor);lastActivity=micros();continue;
        }
#endif
        spi_slave_transaction_t *completed=current;ReopenResult timing;
#ifdef DMD_DESCRIPTOR_TRACE
        const uint32_t completedGeneration=generation;
#endif
        const bool firstHandover=frames==0;
        // Marker is handover entry, NOT queue entry: all descriptors were queued before ALIGNED.
#ifdef DMD_FINAL_ROW_TIMING
        const uint32_t handoverEntry=cycles();
#else
        const uint32_t handoverEntry=firstHandover?cycles():0;
#endif
        const ReopenError error=fastReopen(generation,previous.dots,HANDOVER_LIMIT_US*cyclesPerUs,closedCycles,true,timing);
#ifdef DMD_SPI_ISR_TIMING
        const uint32_t handlerEntry=spiTraceCallbackHandlerEntry;
        const bool handlerPaired=timing.callbackSeen && armGeneration==timing.generation &&
            armCallbackCycles==timing.deadlineStartCycles+timing.callbackOffset;
#endif
#ifdef DMD_WS_PHASE_DIAG
        const auto diagnosticPhase = wsPhase.load();
        auto &phaseMax = wsPhaseMax[unsigned(diagnosticPhase)];
        const uint32_t elapsed = error == ReopenError::NOT_READY ? timing.observedOffset : timing.reopenOffset;
        if (elapsed > phaseMax.load(std::memory_order_relaxed)) phaseMax.store(elapsed, std::memory_order_relaxed);
        failurePhase = diagnosticPhase;
#endif
        recordRdRow(row);
        if(timing.reopened){current=timing.next;generation=timing.generation;
            const uint32_t us=timing.reopenOffset/cyclesPerUs;if(us>contMaxReopen)contMaxReopen=us;}
        spi_slave_transaction_t *finished=nullptr;
        const esp_err_t spiResult=descriptorResult(HOST,&finished,0);
        const bool bitsKnown=spiResult==ESP_OK && finished==completed && contOwned(finished);
#ifdef DMD_DESCRIPTOR_TRACE
        if(!descriptorTraceClosed) {
            // Deferred: do not add work before fastReopen's CS decision.
            const bool pre=error==ReopenError::NONE || error==ReopenError::DEADLINE || error==ReopenError::LATE_WRITE;
            descriptorRecord("HANDOVER",completed,completedGeneration,candidate,frames+1,
                timing.deadlineStartCycles,timing.callbackSeen?timing.deadlineStartCycles+timing.callbackOffset:0,
                timing.deadlineStartCycles+timing.observedOffset,handoverEntry,
                pre?timing.finalPreReopenCycles:0,timing.next,timing.generation);
            descriptorRecord("RESULT",finished,completedGeneration,candidate,frames+1,
                uint32_t(spiResult),bitsKnown?uint32_t(finished->trans_len):0,unsigned(error),
                unsigned(timing.reopened),timing.reopened?timing.deadlineStartCycles+timing.reopenOffset:0,
                completed,timing.generation);
        }
#endif
        if(firstHandover && !contFirstTimingReady) {
            const bool preReached=error==ReopenError::NONE || error==ReopenError::DEADLINE || error==ReopenError::LATE_WRITE;
            const bool valid=bitsKnown && finished->trans_len==FRAME_BYTES*8 && error==ReopenError::NONE;
            const char *reason=spiResult!=ESP_OK?"SPI result unavailable":(!bitsKnown?"SPI descriptor mismatch":
                (finished->trans_len!=FRAME_BYTES*8?"SPI bit length mismatch":(valid?"handover passed":contHandoverReason(error,timing))));
            contFirstTiming={frames+1,candidate,timing.deadlineStartCycles,handoverEntry,
                timing.callbackSeen?timing.deadlineStartCycles+timing.callbackOffset:0,
                timing.deadlineStartCycles+timing.observedOffset,preReached?timing.finalPreReopenCycles:0,
                bitsKnown?uint32_t(finished->trans_len):0,dr,dd,timing.dotDelta,int(spiResult),
                timing.callbackSeen,preReached,timing.reopened,valid,reason};
#ifdef DMD_FINAL_ROW_TIMING
            contFirstRowTiming={notifyCycle,settledCycle,closedCycles,snapshotStart,snapshotEnd,handoverEntry};
#ifdef DMD_SPI_ISR_TIMING
            contFirstRowTiming.handlerEntry=handlerPaired?handlerEntry:0;
            contFirstRowTiming.handlerPaired=handlerPaired;
#endif
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
            contFirstRowTiming.timestampDone=timestampDone;
#endif
#endif
            __atomic_store_n(&contFirstTimingReady,1,__ATOMIC_RELEASE);
        }
        if(!bitsKnown || finished->trans_len!=FRAME_BYTES*8 || error!=ReopenError::NONE) {
            if(spiResult!=ESP_OK)fatalReason="SPI completion result unavailable";
            else if(!bitsKnown)fatalReason="SPI completion descriptor mismatch";
            else if(finished->trans_len!=FRAME_BYTES*8)fatalReason="SPI transaction bit length mismatch";
            else fatalReason=contHandoverReason(error,timing);
            const bool dotSampled=error!=ReopenError::NOT_READY;
            const uint32_t elapsed=dotSampled?timing.reopenOffset:timing.observedOffset;
#ifdef DMD_FINAL_ROW_TIMING
            failedRowTiming={notifyCycle,settledCycle,closedCycles,snapshotStart,snapshotEnd,handoverEntry};
#ifdef DMD_SPI_ISR_TIMING
            failedRowTiming.handlerEntry=handlerPaired?handlerEntry:0;
            failedRowTiming.handlerPaired=handlerPaired;
#endif
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
            failedRowTiming.timestampDone=timestampDone;
#endif
#endif
            handoverFailure={frames+1,candidate,elapsed,
                bitsKnown?uint32_t(finished->trans_len):0,dr,dd,timing.dotDelta,spiResult,bitsKnown,dotSampled,
                timing.deadlineStartCycles,
                timing.callbackSeen?timing.deadlineStartCycles+timing.callbackOffset:0,
                timing.deadlineStartCycles+timing.observedOffset,timing.callbackSeen};
            break;
        }
#ifdef DMD_DISCARD_COMPARE
        if(!discardState.mayPublish(candidate)){fatalReason="Experimental discard publication prohibited";break;}
#endif
        Buffer *b=contOwned(finished);b->captureId=candidate;b->validatedRows=32;b->replicaEpoch=replicaEpoch;
#ifdef DMD_DEFER_ACQUISITION_TIMESTAMP
        // Map the saved CS-close cycle count back onto the microsecond clock
        // after the deadline check and successful reopen. Unsigned subtraction
        // also covers a wrap during the short handover interval.
        const uint32_t nowUs=micros();
        const uint32_t ageCycles=cycles()-closedCycles;
        closedUs=nowUs-ageCycles/cyclesPerUs;
#endif
        b->sequence=++frames;b->endUs=closedUs;
        if(xQueueSend(completedQueue,&b,0)!=pdTRUE){fatalReason="Completed buffer queue full";break;}
#ifdef DMD_BOOT_LOG
        if (frames == 1) bootlog::record(BootEvent::FirstFrame, frames);
#endif
#ifdef DMD_DESCRIPTOR_TRACE
#ifdef DMD_DISCARD_COMPARE
        if(discardState.reclaimed)discardState.disposition="RECLAIMED_ACCEPTED";
#endif
        if(!descriptorTraceClosed)descriptorFinish();
#endif
        contFrames=frames;++candidate;phase=0;
        if(workerError){fatalReason="Worker validation error";break;}
    }
#ifdef DMD_DESCRIPTOR_TRACE
    descriptorFinish();
#endif
    GPIO.out_w1ts=1u<<PIN_CS_OUT;detachInterrupt(digitalPinToInterrupt(PIN_RCLK));acquisitionTask=nullptr;
    vTaskPrioritySet(nullptr,saved);contStopped=true;
#ifdef DMD_CAPTURE_WATCHDOG
    captureRecoveryInProgress.store(true);
#endif
#ifdef DMD_BOOT_LOG
    bootlog::record(BootEvent::CaptureStopped, handoverFailure.transaction, fatalReason);
#ifdef DMD_CAPTURE_WATCHDOG
    const bool stopSaved = bootlog::checkpoint();
    const bool retryCapture = stopSaved && handoverFailure.transaction &&
        bootlog::captureRetries.used < bootlog::retryLimit;
    if (retryCapture) {
        wsCaptureRetries.store(++bootlog::captureRetries.used);
    }
#else
    bootlog::checkpoint();
#endif
#endif
#ifdef DMD_WS_STOP_DIAG
    wsReportCaptureStop(fatalReason, handoverFailure.transaction,
                        handoverFailure.elapsedCycles, cyclesPerUs, handoverFailure.callbackSeen);
#endif
    portENTER_CRITICAL(&contMux);contSession.enterWait(false);replicaErrors=contSession.errors;contWaiting=true;portEXIT_CRITICAL(&contMux);
#ifdef DMD_WS_PHASE_DIAG
    Serial.printf("WS FAILURE_PHASE us=%lu phase=%s\n",
                  (unsigned long)micros(), wsPhaseName(failurePhase));
#endif
    if(handoverFailure.transaction) {
        const auto &f=handoverFailure;
#ifdef DMD_FINAL_ROW_TIMING
        contReportRowTiming("TERMINAL",f.transaction,f.deadlineStart,failedRowTiming);
#endif
        Serial.printf("CONT HANDOVER_FAIL transaction=%lu candidate=%lu reason=\"%s\" "
                      "handoverCycles=%lu cyclesPerUs=%lu limitUs=%lu "
                      "rowExpected=1 rowObserved=%d dotExpected=128 dotObserved=%d "
                      "csHighDotExpected=0 csHighDotObserved=%d csHighDotSampled=%u "
                      "bitsExpected=%u bitsObserved=%lu bitsKnown=%u spiResult=%d "
                      "deadlineStartCycle=%lu callbackEntryCycle=%lu generationSampleCycle=%lu callbackSeen=%u\n",
                      (unsigned long)f.transaction,(unsigned long)f.candidate,fatalReason,
                      (unsigned long)f.elapsedCycles,(unsigned long)cyclesPerUs,(unsigned long)HANDOVER_LIMIT_US,
                      f.rowDelta,f.dotDelta,f.handoverDotDelta,unsigned(f.dotSampled),
                      unsigned(FRAME_BYTES*8),(unsigned long)f.bitLength,unsigned(f.bitsKnown),int(f.spiResult),
                      (unsigned long)f.deadlineStart,(unsigned long)f.callbackEntry,
                      (unsigned long)f.generationSample,unsigned(f.callbackSeen));
    }
    contEmit("FATAL",0);Serial.printf("CONT FATAL reason=%s\n",fatalReason);Serial.flush();
#ifdef DMD_CAPTURE_WATCHDOG
    if (retryCapture) {
        Serial.printf("CAPTURE WATCHDOG restarting attempt=%lu/%lu\n",
            (unsigned long)bootlog::captureRetries.used, (unsigned long)bootlog::retryLimit);
        delay(800);
        esp_restart();
    }
    if (stopSaved && handoverFailure.transaction) {
        Serial.println("CAPTURE WATCHDOG retry limit reached");
    }
    captureRecoveryInProgress.store(false);
#endif
}
