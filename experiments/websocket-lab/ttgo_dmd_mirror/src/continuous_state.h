#pragma once
#include "signal_session.h"
static SignalSession contSession;
static portMUX_TYPE contMux=portMUX_INITIALIZER_UNLOCKED;
static volatile bool contWaiting=true,contStopped=false;
static volatile uint32_t contFrames=0,contMaxReopen=0,contMaxAlignment=0,contStaleBinary=0,contEventLost=0;
#if DMD_LCD_RENDER
static uint32_t contLcdEpoch=0;
static bool contHaveLcd=false;
#endif
#ifdef DMD_WS_PHASE_DIAG
static bool wsCaptureActive() {
    return !contWaiting && !contStopped;
}
#endif
static QueueHandle_t contEventQueue=nullptr;
struct ContEvent {const char *kind;uint32_t us,episode,epoch,a,b,c,d;};
#ifdef DMD_FINAL_ROW_TIMING
struct ContRowTiming {
    uint32_t notification,settled,csClosed,snapshotStart,snapshotEnd,handover;
#ifdef DMD_SPI_ISR_TIMING
    uint32_t handlerEntry;
    bool handlerPaired;
#endif
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
    uint32_t timestampDone;
#endif
};
static ContRowTiming contFirstRowTiming;
static void contReportRowTiming(const char *kind,uint32_t transaction,uint32_t ref,const ContRowTiming &t) {
    Serial.printf("CONT ROW_TIMING kind=%s transaction=%lu cyclesPerUs=%lu deadlineStartCycle=%lu "
                  "notifyCycle=%lu settledCycle=%lu csClosedCycle=%lu snapshotStartCycle=%lu "
                  "snapshotEndCycle=%lu handoverEntryCycle=%lu"
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
                  " timestampDoneCycle=%lu"
#endif
#ifdef DMD_SPI_ISR_TIMING
                  " spiDriverEntryCycle=%lu spiDriverEntryPaired=%u"
#endif
                  "\n",
                  kind,(unsigned long)transaction,(unsigned long)cyclesPerUs,(unsigned long)ref,
                  (unsigned long)t.notification,(unsigned long)t.settled,(unsigned long)t.csClosed,
                  (unsigned long)t.snapshotStart,(unsigned long)t.snapshotEnd,(unsigned long)t.handover
#ifdef DMD_ACQUISITION_TIMESTAMP_TIMING
                  ,(unsigned long)t.timestampDone
#endif
#ifdef DMD_SPI_ISR_TIMING
                  ,(unsigned long)t.handlerEntry,unsigned(t.handlerPaired)
#endif
                  );
}
#endif
// Single Core-1 producer, Core-0 deferred reader. No queue/lock in handover.
struct ContFirstHandoverTiming {
    uint32_t transaction,candidate,deadlineStart,handoverEntry,callbackEntry,observation,preReopen;
    uint32_t bits;
    int rowDelta,dotDelta,csHighDots,spiResult;
    bool callbackSeen,preReopenReached,reopened,valid;
    const char *reason;
};
static ContFirstHandoverTiming contFirstTiming;
static uint32_t contFirstTimingReady=0;
static void contReportFirstTiming() {
    static bool reported=false;
    if(reported || !__atomic_load_n(&contFirstTimingReady,__ATOMIC_ACQUIRE))return;
    reported=true;const auto &t=contFirstTiming;
    Serial.printf("CONT FIRST_HANDOVER transaction=%lu candidate=%lu outcome=%s reason=\"%s\" "
                  "cyclesPerUs=%lu deadlineStartCycle=%lu handoverEntryCycle=%lu callbackEntryCycle=%lu "
                  "generationSampleCycle=%lu finalPreReopenCycle=%lu callbackSeen=%u preReopenReached=%u "
                  "reopened=%u rowObserved=%d dotObserved=%d csHighDotObserved=%d bitsObserved=%lu spiResult=%d\n",
                  (unsigned long)t.transaction,(unsigned long)t.candidate,t.valid?"PASS":"FAIL",t.reason,
                  (unsigned long)cyclesPerUs,(unsigned long)t.deadlineStart,(unsigned long)t.handoverEntry,
                  (unsigned long)t.callbackEntry,(unsigned long)t.observation,(unsigned long)t.preReopen,
                  unsigned(t.callbackSeen),unsigned(t.preReopenReached),unsigned(t.reopened),
                  t.rowDelta,t.dotDelta,t.csHighDots,(unsigned long)t.bits,t.spiResult);
#ifdef DMD_FINAL_ROW_TIMING
    contReportRowTiming("FIRST",t.transaction,t.deadlineStart,contFirstRowTiming);
#endif
}

static void contEmit(const char *kind,uint32_t a=0,uint32_t b=0,uint32_t c=0,uint32_t d=0) {
    ContEvent e;portENTER_CRITICAL(&contMux);e={kind,micros(),contSession.episode,replicaEpoch,a,b,c,d};portEXIT_CRITICAL(&contMux);
    if(!contEventQueue || xQueueSend(contEventQueue,&e,0)!=pdTRUE)++contEventLost;
}
static void contGrayReady(const GreyRecord &record) {
    bool accepted=false,recovered=false;uint32_t detected=0,episode=0;
    portENTER_CRITICAL(&contMux);
    if(record.epoch==replicaEpoch && contSession.waiting) {
        recovered=contSession.goodGroup();accepted=true;detected=contSession.returnUs;episode=contSession.episode;
        replicaRecoveries=contSession.recoveries;
#if !DMD_LCD_RENDER
        contWaiting=false;
#endif
    }
    portEXIT_CRITICAL(&contMux);
    if(accepted)contEmit(recovered?"RESUMED_GRAY":"STARTED_GRAY",record.n,record.crc,
                         uint32_t(micros()-detected),episode);
}
#if DMD_LCD_RENDER
static void contLcdReady(const GreyRecord &record,uint32_t drawEnd) {
    if(record.epoch==replicaEpoch && (!contHaveLcd || record.epoch!=contLcdEpoch)) {
        contLcdEpoch=record.epoch;contHaveLcd=true;contWaiting=false;
        contEmit("LCD_RESUMED",record.n,record.crc,drawEnd,uint32_t(drawEnd-contSession.returnUs));
    }
}
#endif
static void contTelemetryTask(void *) {
    uint32_t last=0;ContEvent e;
    while(true) {
        if(xQueueReceive(contEventQueue,&e,pdMS_TO_TICKS(50))==pdTRUE)
            Serial.printf("CONT EVENT kind=%s us=%lu episode=%lu epoch=%lu a=%lu b=%lu c=%lu d=%lu\n",
                e.kind,(unsigned long)e.us,(unsigned long)e.episode,(unsigned long)e.epoch,
                (unsigned long)e.a,(unsigned long)e.b,(unsigned long)e.c,(unsigned long)e.d);
#ifdef DMD_STARTUP_GPIO
        startupGpioReport();
#endif
        contReportFirstTiming();
#ifdef DMD_DESCRIPTOR_TRACE
        descriptorReport();
#endif
        if(uint32_t(millis()-last)>=1000) {
            SignalSession s;portENTER_CRITICAL(&contMux);s=contSession;portEXIT_CRITICAL(&contMux);
            Serial.printf("CONT STATUS us=%lu state=%s frames=%lu gray=%lu emitted=%lu crcLost=%lu Errors=%lu Losses=%lu Recoveries=%lu FilteredRD=%lu attempts=%lu maxReopen=%lu maxAlignment=%lu binaryDrops=%lu rendererDrops=%lu staleBinary=%lu eventLost=%lu partial=%u partialDiscarded=%lu LCDn=%lu LCDcrc=%08lX\n",
                (unsigned long)micros(),contStopped?"STOPPED":(contWaiting?"WAITING":"ACTIVE"),
                (unsigned long)contFrames,(unsigned long)replicaBuilt,(unsigned long)replicaCrcEmitted,
                (unsigned long)replicaCrcLost,(unsigned long)s.errors,(unsigned long)s.losses,
                (unsigned long)s.recoveries,(unsigned long)replicaFilteredRD,(unsigned long)s.attempts,
                (unsigned long)contMaxReopen,(unsigned long)contMaxAlignment,(unsigned long)replicaBinaryDrops,
                (unsigned long)replicaRenderDrops,(unsigned long)contStaleBinary,(unsigned long)contEventLost,
                replicaDecoder->partial,(unsigned long)replicaDecoder->partialDiscards,
                (unsigned long)replicaLcdN,(unsigned long)replicaLcdCRC);
#ifdef DMD_WS_PHASE_DIAG
            Serial.printf("WS PHASE_MAX us=%lu wifiOnlyCycles=%lu connectingCycles=%lu idleCycles=%lu streamingCycles=%lu cyclesPerUs=%lu\n",
                          (unsigned long)micros(), (unsigned long)wsPhaseMax[0].load(),
                          (unsigned long)wsPhaseMax[1].load(), (unsigned long)wsPhaseMax[2].load(),
                          (unsigned long)wsPhaseMax[3].load(), (unsigned long)cyclesPerUs);
#endif
            last=millis();
        }
    }
}
static void contInit() {
    contEventQueue=xQueueCreate(32,sizeof(ContEvent));
    if(!contEventQueue || xTaskCreatePinnedToCore(contTelemetryTask,"dmd-state",4096,nullptr,1,nullptr,0)!=pdPASS)
        fatal("Continuous telemetry allocation");
    contEmit("WAITING_STARTUP");
}
