#pragma once
#ifdef DMD_STARTUP_GPIO
#include "esp_timer.h"
#include "startup_gpio_decode.h"
// Single Core-1 ISR writer. Plain DRAM, no retained state across reset.
struct StartupRowSample {uint32_t cycle,core,status0,status1,app0,app1,input0,input1;};
static StartupRowSample startupRows[8];
static uint32_t startupRowCount=0;
#ifdef DMD_GPIO_LOSS_WINDOW
struct LossRow {uint32_t cycle,status,input0,input1;};
static LossRow lossRing[16],lossBefore[16],lossAfter[16];
static uint32_t lossRingWritten=0,lossAfterWritten=0,lossArmed=0,lossBeforeCount=0;
static uint64_t lossUs=0;
static inline __attribute__((always_inline)) void lossRowProbe(uint32_t cycle) {
    if(!__atomic_load_n(&lossArmed,__ATOMIC_RELAXED)) {
        const uint32_t n=lossRingWritten;
        lossRing[n&15]={cycle,GPIO.status,GPIO.in,GPIO.in1.val};
        lossRingWritten=n+1;
    } else {
        const uint32_t n=__atomic_load_n(&lossAfterWritten,__ATOMIC_RELAXED);
        if(n<16){lossAfter[n]={cycle,GPIO.status,GPIO.in,GPIO.in1.val};__atomic_store_n(&lossAfterWritten,n+1,__ATOMIC_RELEASE);}
    }
}
// Core-1 task only, after CS closes. Never clears status or masks interrupts.
static void lossWindowArm() {
    if(__atomic_load_n(&lossArmed,__ATOMIC_RELAXED))return;
    __atomic_store_n(&lossArmed,1,__ATOMIC_RELEASE);
    const uint32_t count=lossRingWritten<16?lossRingWritten:16;
    for(uint32_t i=0;i<count;++i)lossBefore[i]=lossRing[(lossRingWritten-count+i)&15];
    lossBeforeCount=count;lossUs=esp_timer_get_time();
    __atomic_store_n(&lossArmed,2,__ATOMIC_RELEASE);
}
static void lossWindowReport() {
    static bool printed=false;
    if(printed || __atomic_load_n(&lossArmed,__ATOMIC_ACQUIRE)!=2)return;
    const uint64_t now=esp_timer_get_time();
    const uint32_t after=__atomic_load_n(&lossAfterWritten,__ATOMIC_ACQUIRE);
    if(after<16 && now-lossUs<100000)return;
    printed=true;
    Serial.printf("LOSS_WINDOW commonUs=%llu before=%lu after=%lu status1=%08lX app0=%08lX app1=%08lX\n",
        (unsigned long long)lossUs,(unsigned long)lossBeforeCount,(unsigned long)after,
        (unsigned long)GPIO.status1.val,(unsigned long)GPIO.acpu_int,(unsigned long)GPIO.acpu_int1.val);
    for(unsigned side=0;side<2;++side)for(uint32_t i=0;i<(side?after:lossBeforeCount);++i){
        const auto &r=side?lossAfter[i]:lossBefore[i];
        Serial.printf("LOSS_ROW side=%u index=%lu cycle=%lu status=%08lX in0=%08lX in1=%08lX\n",side,(unsigned long)i,
            (unsigned long)r.cycle,(unsigned long)r.status,(unsigned long)r.input0,(unsigned long)r.input1);
    }
}
#endif
static inline __attribute__((always_inline)) void startupRowProbe(uint32_t cycle) {
#ifdef DMD_GPIO_LOSS_WINDOW
    lossRowProbe(cycle);
#endif
    const uint32_t n=__atomic_load_n(&startupRowCount,__ATOMIC_RELAXED);
    if(n<8) {
        auto &r=startupRows[n];r.cycle=cycle;r.core=xPortGetCoreID();
        r.status0=GPIO.status;r.status1=GPIO.status1.val;
        r.app0=GPIO.acpu_int;r.app1=GPIO.acpu_int1.val;
        r.input0=GPIO.in;r.input1=GPIO.in1.val;
    }
    __atomic_store_n(&startupRowCount,n+1,__ATOMIC_RELEASE);
}
struct StartupGpioStage {
    const char *name;uint64_t us;
    uint32_t core,cycle,rows,status0,status1,app0,app1,pro0,pro1,input0,input1,config[40];
};
static StartupGpioStage startupStages[8];
static uint32_t startupStagesWritten=0;
static void startupGpioSnapshot(const char *name) {
    const uint32_t n=__atomic_load_n(&startupStagesWritten,__ATOMIC_RELAXED);
    if(n>=8)return;
    auto &s=startupStages[n];s.name=name;s.us=esp_timer_get_time();s.cycle=cycles();s.core=xPortGetCoreID();
    s.rows=__atomic_load_n(&startupRowCount,__ATOMIC_ACQUIRE);
    s.status0=GPIO.status;s.status1=GPIO.status1.val;s.app0=GPIO.acpu_int;s.app1=GPIO.acpu_int1.val;
    s.pro0=GPIO.pcpu_int;s.pro1=GPIO.pcpu_int1.val;s.input0=GPIO.in;s.input1=GPIO.in1.val;
    for(unsigned pin=0;pin<40;++pin)s.config[pin]=GPIO.pin[pin].val;
    __atomic_store_n(&startupStagesWritten,n+1,__ATOMIC_RELEASE);
}
static void startupGpioReport() {
#ifdef DMD_GPIO_LOSS_WINDOW
    lossWindowReport();
#endif
    static unsigned printed=0,rowPrinted=0;
    static uint64_t lastUs=0;static uint32_t lastRows=0;
    const unsigned stages=__atomic_load_n(&startupStagesWritten,__ATOMIC_ACQUIRE);
    if(printed<stages) {
        const auto &s=startupStages[printed++];uint64_t enabled=0;
        for(unsigned p=0;p<40;++p)if(startup_gpio::enable(s.config[p]))enabled|=1ULL<<p;
        Serial.printf("GPIO_STAGE stage=%s core=%lu commonUs=%llu cycle=%lu rows=%lu enabled=%010llX status0=%08lX status1=%08lX app0=%08lX app1=%08lX pro0=%08lX pro1=%08lX input0=%08lX input1=%08lX\n",
            s.name,(unsigned long)s.core,(unsigned long long)s.us,(unsigned long)s.cycle,(unsigned long)s.rows,
            (unsigned long long)enabled,(unsigned long)s.status0,(unsigned long)s.status1,(unsigned long)s.app0,
            (unsigned long)s.app1,(unsigned long)s.pro0,(unsigned long)s.pro1,(unsigned long)s.input0,(unsigned long)s.input1);
        for(unsigned pin=0;pin<40;++pin)if(startup_gpio::relevant(pin) || startup_gpio::enable(s.config[pin]))
            Serial.printf("GPIO_CONFIG stage=%s pin=%u raw=%08lX type=%u enable=%u\n",s.name,pin,
                (unsigned long)s.config[pin],startup_gpio::type(s.config[pin]),startup_gpio::enable(s.config[pin]));
    }
    const uint32_t rows=__atomic_load_n(&startupRowCount,__ATOMIC_ACQUIRE);
    while(rowPrinted<8 && rowPrinted<rows) {
        const auto &r=startupRows[rowPrinted];
        Serial.printf("GPIO_ROW entry=%u core=%lu cycle=%lu status0=%08lX status1=%08lX app0=%08lX app1=%08lX input0=%08lX input1=%08lX\n",
            ++rowPrinted,(unsigned long)r.core,(unsigned long)r.cycle,(unsigned long)r.status0,(unsigned long)r.status1,
            (unsigned long)r.app0,(unsigned long)r.app1,(unsigned long)r.input0,(unsigned long)r.input1);
    }
    const uint64_t now=esp_timer_get_time();
    if(now-lastUs>=(now<3000000?100000:1000000)) {
        Serial.printf("GPIO_RATE core=%u commonUs=%llu elapsedUs=%llu rows=%lu deltaRows=%lu lastRowCycle=%lu status0=%08lX status1=%08lX app0=%08lX app1=%08lX input0=%08lX input1=%08lX\n",
            unsigned(xPortGetCoreID()),(unsigned long long)now,(unsigned long long)(now-lastUs),(unsigned long)rows,
            (unsigned long)startup_gpio::delta(rows,lastRows),(unsigned long)lastRowCycles,
            (unsigned long)GPIO.status,(unsigned long)GPIO.status1.val,(unsigned long)GPIO.acpu_int,(unsigned long)GPIO.acpu_int1.val,
            (unsigned long)GPIO.in,(unsigned long)GPIO.in1.val);
        lastUs=now;lastRows=rows;
    }
}
#endif
