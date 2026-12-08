#pragma once
#ifdef DMD_DESCRIPTOR_TRACE
#include "esp_timer.h"
// Task-only writers: setup/acquisition on core 1; worker on core 0. Never ISR.
// Each core owns an append-only array; release/acquire publishes immutable entries.
struct DescriptorTraceRecord {
    const char *kind;
    spi_slave_transaction_t *descriptor,*next;
    uint64_t us;
    uint32_t before,after,generation,nextGeneration,candidate,transaction,a,b,c,d,e;
};
constexpr unsigned descriptorTraceCapacity=48;
static DescriptorTraceRecord descriptorTrace[2][descriptorTraceCapacity];
static uint32_t descriptorTraceWritten[2]={},descriptorTraceLost[2]={};
static unsigned descriptorQueueCount[2]={};
static uint32_t descriptorTraceFrozen=0;
static bool descriptorTraceClosed=false; // Core-1 only.
static int descriptorTraceIsrCore=-1;

static void descriptorRecord(const char *kind,spi_slave_transaction_t *descriptor,
                             uint32_t generation,uint32_t candidate=0,uint32_t transaction=0,
                             uint32_t a=0,uint32_t b=0,uint32_t c=0,uint32_t d=0,uint32_t e=0,
                             spi_slave_transaction_t *next=nullptr,uint32_t nextGeneration=0) {
    const unsigned core=xPortGetCoreID();
    const uint32_t n=__atomic_load_n(&descriptorTraceWritten[core],__ATOMIC_RELAXED);
    if(n>=descriptorTraceCapacity){++descriptorTraceLost[core];return;}
    auto &r=descriptorTrace[core][n];
    r.kind=kind;r.descriptor=descriptor;r.next=next;r.generation=generation;
    r.nextGeneration=nextGeneration;r.candidate=candidate;r.transaction=transaction;
    r.a=a;r.b=b;r.c=c;r.d=d;r.e=e;
    r.before=cycles();r.us=esp_timer_get_time();r.after=cycles();
    __atomic_store_n(&descriptorTraceWritten[core],n+1,__ATOMIC_RELEASE);
}

static esp_err_t descriptorQueue(spi_host_device_t host,const spi_slave_transaction_t *t,TickType_t wait) {
    const unsigned core=xPortGetCoreID();
    // Retain startup, discard requeues and the first two worker requeues only.
    const bool record=core==0 ? descriptorQueueCount[core]<2 : !descriptorTraceClosed;
    ++descriptorQueueCount[core];
    if(!record)return spi_slave_queue_trans(host,t,wait);
    const uint32_t generation=armGeneration;
    const uint32_t before=cycles();const uint64_t entryUs=esp_timer_get_time();const uint32_t entryCycle=cycles();
    const esp_err_t result=spi_slave_queue_trans(host,t,wait);
    const uint32_t exitCycle=cycles();const uint64_t returnUs=esp_timer_get_time();const uint32_t after=cycles();
    // One bounded record stores call boundaries, rather than adding a callback hook.
    const unsigned n=__atomic_load_n(&descriptorTraceWritten[core],__ATOMIC_RELAXED);
    if(n>=descriptorTraceCapacity){++descriptorTraceLost[core];return result;}
    auto &r=descriptorTrace[core][n];
    r={"QUEUE",const_cast<spi_slave_transaction_t *>(t),nullptr,entryUs,before,after,
       generation,armGeneration,0,0,entryCycle,exitCycle,uint32_t(result),uint32_t(returnUs-entryUs),0};
    __atomic_store_n(&descriptorTraceWritten[core],n+1,__ATOMIC_RELEASE);
    return result;
}
static esp_err_t descriptorResult(spi_host_device_t host,spi_slave_transaction_t **t,TickType_t wait) {
    if(descriptorTraceClosed)return spi_slave_get_trans_result(host,t,wait);
    const unsigned core=xPortGetCoreID();const uint32_t generation=armGeneration;
    const uint32_t before=cycles();const uint64_t entryUs=esp_timer_get_time();const uint32_t entryCycle=cycles();
    const esp_err_t result=spi_slave_get_trans_result(host,t,wait);
    const uint32_t exitCycle=cycles();const uint64_t returnUs=esp_timer_get_time();const uint32_t after=cycles();
    // Successful retrievals only: unbounded timeout polling must not evict initial evidence.
    if(result!=ESP_OK)return result;
    const unsigned n=__atomic_load_n(&descriptorTraceWritten[core],__ATOMIC_RELAXED);
    if(n>=descriptorTraceCapacity){++descriptorTraceLost[core];return result;}
    descriptorTrace[core][n]={"GET_RESULT",*t,nullptr,entryUs,before,after,generation,armGeneration,
        0,0,entryCycle,exitCycle,uint32_t(result),uint32_t(returnUs-entryUs),0};
    __atomic_store_n(&descriptorTraceWritten[core],n+1,__ATOMIC_RELEASE);
    return result;
}
static void descriptorFinish() {
    descriptorTraceClosed=true;
    __atomic_store_n(&descriptorTraceFrozen,1,__ATOMIC_RELEASE);
}
static void descriptorReport() {
    static uint32_t seen=0;static bool done=false;
    if(done || !__atomic_load_n(&descriptorTraceFrozen,__ATOMIC_ACQUIRE))return;
    // Let the first accepted worker requeue be captured. Printing stays on telemetry core 0.
    if(!seen){seen=millis();return;}
    if(uint32_t(millis()-seen)<200)return;
    done=true;
    Serial.printf("DESC TRACE begin capacityPerCore=%u isrCore=%d cyclesPerUs=%lu commonClock=esp_timer_us\n",
                  descriptorTraceCapacity,descriptorTraceIsrCore,(unsigned long)cyclesPerUs);
    for(unsigned core=0;core<2;++core) {
        const uint32_t count=__atomic_load_n(&descriptorTraceWritten[core],__ATOMIC_ACQUIRE);
        for(uint32_t i=0;i<count;++i) {
            const auto &r=descriptorTrace[core][i];
            Serial.printf("DESC kind=%s core=%u index=%lu descriptor=%08lX next=%08lX generation=%lu nextGeneration=%lu candidate=%lu transaction=%lu commonUs=%llu anchorBefore=%lu anchorAfter=%lu a=%lu b=%lu c=%lu d=%lu e=%lu\n",
                r.kind,core,(unsigned long)i,(unsigned long)r.descriptor,(unsigned long)r.next,
                (unsigned long)r.generation,(unsigned long)r.nextGeneration,(unsigned long)r.candidate,
                (unsigned long)r.transaction,(unsigned long long)r.us,(unsigned long)r.before,
                (unsigned long)r.after,(unsigned long)r.a,(unsigned long)r.b,(unsigned long)r.c,
                (unsigned long)r.d,(unsigned long)r.e);
        }
        Serial.printf("DESC TRACE core=%u count=%lu lost=%lu\n",core,(unsigned long)count,(unsigned long)descriptorTraceLost[core]);
    }
    Serial.println("DESC TRACE end");
#ifdef DMD_DISCARD_COMPARE
    discardReport();
#endif
}
#else
#define descriptorQueue spi_slave_queue_trans
#define descriptorResult spi_slave_get_trans_result
#endif
