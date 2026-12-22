#include "sdkconfig.h"
#include "lab_core.h"
#include "network.h"
#include "replay.h"
#include <inttypes.h>
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include "driver/gpio.h"
#include "esp_err.h"
#include "esp_timer.h"
#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "identify.h"
static constexpr gpio_num_t CLK=GPIO_NUM_18, DATA=GPIO_NUM_19, RD=GPIO_NUM_20,
                            ROW=GPIO_NUM_21, LATCH=GPIO_NUM_22;
#if CONFIG_LAB_ROLE_TX
static void pause_us(unsigned us){esp_rom_delay_us(us);}
#include "driver/spi_master.h"
#include "driver/uart.h"
#include "raster.hpp"
#include "playback.hpp"
static void pulse(gpio_num_t pin,unsigned us=2){
    ESP_ERROR_CHECK(gpio_set_level(pin,1));pause_us(us);ESP_ERROR_CHECK(gpio_set_level(pin,0));
}
extern "C" __attribute__((optimize("O3"))) void app_main(){
    start_id();
    gpio_config_t out{};out.pin_bit_mask=(1ULL<<RD)|(1ULL<<ROW)|(1ULL<<LATCH);out.mode=GPIO_MODE_OUTPUT;
    ESP_ERROR_CHECK(gpio_config(&out));
    for(auto pin:{RD,ROW,LATCH})ESP_ERROR_CHECK(gpio_set_level(pin,0));
    gpio_config_t probe{};
    probe.pin_bit_mask=1ULL<<DATA;probe.mode=GPIO_MODE_INPUT_OUTPUT;
    ESP_ERROR_CHECK(gpio_config(&probe));
    ESP_ERROR_CHECK(gpio_set_level(DATA,0));
    printf("TX GPIO19 preflight: starting in 6 seconds, SPI disabled\n");
    vTaskDelay(pdMS_TO_TICKS(6000));
    unsigned faults=0;
    for(int i=0;i<100;i++){
        for(int level:{1,0}){
            ESP_ERROR_CHECK(gpio_set_level(DATA,level));
            vTaskDelay(pdMS_TO_TICKS(25));
            faults+=gpio_get_level(DATA)!=level;
        }
    }
    printf("TX GPIO19 pulses=100 readback_errors=%u; low for 3 seconds\n",faults);
    vTaskDelay(pdMS_TO_TICKS(3000));
    spi_bus_config_t bus{};bus.mosi_io_num=DATA;bus.miso_io_num=-1;bus.sclk_io_num=CLK;
    bus.quadwp_io_num=-1;bus.quadhd_io_num=-1;
    // The receiver is an input-only tap. The generator has no CS connection.
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST,&bus,SPI_DMA_DISABLED));
    spi_device_interface_config_t dev{};dev.mode=0;dev.clock_speed_hz=CONFIG_LAB_CLOCK_HZ;
    dev.spics_io_num=-1;dev.queue_size=1;
    spi_device_handle_t spi;ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST,&dev,&spi));
    playback::init();
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_0,512,0,0,nullptr,0));
    printf("TX C6 generator: wait 5 s; CLK=%d DATA=%d RDATA=%d RCLK=%d COLLAT=%d\n",CLK,DATA,RD,ROW,LATCH);
    vTaskDelay(pdMS_TO_TICKS(5000));

    char command[64]={};
    int got=uart_read_bytes(UART_NUM_0,command,sizeof(command)-1,0);
    bool stress=got>0&&strstr(command,"PC006:stress\n");
    printf("MODE %s\n",stress?"stress":"realistic");
    spi_device_handle_t fast;
    dev.clock_speed_hz=5000000;
    ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST,&dev,&fast));
    struct Model {const char *name;unsigned w,h,passes,period[4];};
    // Separated shared-family samples force a fresh lock after each change.
    const Model models[]={
        {"DE16",128,16,2,{130,370}},
        {"DE32",128,32,2,{285,145}},
        {"WPC",128,32,1,{256}},
        {"SEGA32",128,32,2,{285,145}},
        {"GTS3",128,32,1,{83}},
        {"WHITESTAR",128,32,2,{285,145}},
        {"SAM",128,32,4,{84,168,42,210}},
        {"SEGA64",192,64,2,{190,100}}};
    static uint8_t data[3072];
    unsigned clocks=0,rows=0,planes=0;
    static const uint8_t blankProbe[32]={};
    // Three untrusted intervals before the first valid scan.
    for(int k=0;stress&&k<3;k++){
        pulse(RD,k==0?20:389);
        for(int i=0;i<32;i++){
            spi_transaction_t t{};t.length=256;t.tx_buffer=blankProbe;
            ESP_ERROR_CHECK(spi_device_polling_transmit(spi,&t));
            if(k!=1||i!=31)pulse(ROW);
            pause_us(300);
        }
        if(k==2){spi_transaction_t t{};t.length=8;t.tx_buffer=blankProbe;
            ESP_ERROR_CHECK(spi_device_polling_transmit(spi,&t));}
    }
    if(stress)printf("PROBES short-marker missing-row extra-byte\n");
    for(auto &m:models){
        unsigned w=m.w,h=m.h,p=m.passes;
        const bool dual=h==32&&p==2;
        const bool even=dual&&!strcmp(m.name,"WHITESTAR");
        const unsigned physical=h+unsigned(even);

        printf("START profile=%s width=%u height=%u\n",m.name,w,h);
        if(dual){
            playback::run(even,row2,strstr(command,"PC006:guarded")==nullptr);
            rows+=physical*100;clocks+=w*physical*p*100;planes+=100;
        }else for(unsigned seq=0;seq<100*(p==1?3u:1u);++seq){
            unsigned frame=p==1?seq/3:seq;
            const uint8_t *scan=data;
            if(w==128)scan=(h==16?de16:p==1?triple:p==2?row2:sam)+seq*h*p*16;
            else for(unsigned y=0;y<h;y++){
                for(unsigned x=0;x<w;x+=8){
                    unsigned bytes[4]={};
                    for(unsigned j=x;j<x+8;j++){
                        unsigned v=(((j+frame)/5)^((y+frame*3)/3)^((j*y+frame*7)>>4))&3;
                        // SAM totals 0,4,8,12 from weights 2,4,1,5.
                        constexpr unsigned masks[]={0,2,13,15};
                        unsigned code=p==1?unsigned(v>seq%3):p==4?masks[v]:h==16?v:((v>>1)|((v&1)<<1));
                        for(unsigned z=0;z<p;z++)bytes[z]=2*bytes[z]+((code>>z)&1);
                    }
                    for(unsigned z=0;z<p;z++)data[(y*p+z)*(w/8)+x/8]=bytes[z];
                }
            }

            pulse(RD,20);pause_us(20);
            for(unsigned y=0;y<physical;y++)for(unsigned z=0;z<p;z++){
                int64_t start=esp_timer_get_time();
                spi_transaction_t t{};t.length=w;t.tx_buffer=scan+(y*p+z)*(w/8);
                auto device=p==1&&m.period[0]==256?spi:fast;
                ESP_ERROR_CHECK(spi_device_polling_transmit(device,&t));
                pulse(LATCH);if(z+1==p)pulse(ROW);
                int64_t left=m.period[z]-(esp_timer_get_time()-start);
                if(left>0)pause_us(unsigned(left));
            }
            rows+=physical;clocks+=w*physical*p;++planes;
            if(p!=1 && planes%16==0)vTaskDelay(1);
        }
        printf("SENT profile=%s frames=100\n",m.name);
        const bool last=&m==&models[7];
        if(!stress||last){
            // Boundary marker followed by zero clocks to drain the final DMA node.
            pulse(RD,20);pause_us(100);
            const unsigned chunk=lab::dma_chunk_bytes;
            // PARLIO can still hold the last bytes when external DCLK stops
            // exactly at a node boundary. Clock through a node plus FIFO margin.
            const unsigned pad=chunk+64;
            for(unsigned i=0;i<pad;i+=16){
                spi_transaction_t t{};t.length=128;t.tx_buffer=blankProbe;
                ESP_ERROR_CHECK(spi_device_polling_transmit(spi,&t));
            }
            if(!last){
                printf("IDLE 2000 ms\n");
                vTaskDelay(pdMS_TO_TICKS(2000));
            }
        }
    }
    printf("TX DONE planes=%u clocks=%u rows=%u marker_edges=%u\n",planes,clocks,rows,planes+(stress?4:8));
    while(true)vTaskDelay(pdMS_TO_TICKS(1000));
}
#else
#include "driver/parlio_rx.h"
#include "link.hpp"
#include "fingerprint.h"
#include "driver/pulse_cnt.h"
#include "esp_attr.h"
#include "esp_intr_alloc.h"
#include "esp_heap_caps.h"
#include "freertos/queue.h"

namespace {
constexpr unsigned slots=8,marker_capacity=128;
struct Chunk {uint64_t first_byte;uint32_t ordinal;uint16_t len;uint8_t data[lab::dma_chunk_bytes];};
struct Marker {uint32_t ordinal;uint32_t clocks,rows;int64_t us;unsigned span,peak,count,lead,high,overlap,endLow,endUs,low;};
static DRAM_ATTR Chunk pool[slots];
static QueueHandle_t free_q,ready_q,marker_q;
static DRAM_ATTR volatile uint32_t dma_callbacks=0,dma_drops=0,dma_size_errors=0,end_events=0,marker_drops=0,marker_ord=0,counter_errors=0;
static DRAM_ATTR uint64_t next_byte=0;  // DMA ISR only
static pcnt_unit_handle_t low_dots,low_rows,high_dots,high_rows;
static uint8_t *dma_ring;
static bool origin_valid=false;
static pcnt_unit_handle_t make_counter(gpio_num_t pin,bool high){
    pcnt_unit_config_t cfg{};cfg.low_limit=-30000;cfg.high_limit=30000;cfg.flags.accum_count=true;
    pcnt_unit_handle_t u;ESP_ERROR_CHECK(pcnt_new_unit(&cfg,&u));
    pcnt_chan_config_t ch{};ch.edge_gpio_num=pin;ch.level_gpio_num=RD;
    pcnt_channel_handle_t c;ESP_ERROR_CHECK(pcnt_new_channel(u,&ch,&c));
    ESP_ERROR_CHECK(pcnt_channel_set_edge_action(c,PCNT_CHANNEL_EDGE_ACTION_INCREASE,PCNT_CHANNEL_EDGE_ACTION_HOLD));
    ESP_ERROR_CHECK(pcnt_channel_set_level_action(c,high?PCNT_CHANNEL_LEVEL_ACTION_KEEP:PCNT_CHANNEL_LEVEL_ACTION_HOLD,high?PCNT_CHANNEL_LEVEL_ACTION_HOLD:PCNT_CHANNEL_LEVEL_ACTION_KEEP));
    ESP_ERROR_CHECK(pcnt_unit_add_watch_point(u,cfg.low_limit));
    ESP_ERROR_CHECK(pcnt_unit_add_watch_point(u,cfg.high_limit));
    ESP_ERROR_CHECK(pcnt_unit_enable(u));ESP_ERROR_CHECK(pcnt_unit_clear_count(u));return u;
}
static int count(pcnt_unit_handle_t u){int n=0;ESP_ERROR_CHECK(pcnt_unit_get_count(u,&n));return n;}

// Completion ISR does not rearm RX, allocate, log, run CRC, or send network data.
// A completed DMA node is copied into a preallocated ownership queue before reuse.
static bool IRAM_ATTR on_partial(parlio_rx_unit_handle_t,const parlio_rx_event_data_t *e,void*){
    BaseType_t wake=pdFALSE;
    uint32_t ordinal=dma_callbacks+1;dma_callbacks=ordinal;
    uint64_t first=next_byte;next_byte+=e->recv_bytes;
    if(e->recv_bytes!=lab::dma_chunk_bytes||!e->data){dma_size_errors=dma_size_errors+1;return false;}
    Chunk *c=nullptr;
    if(xQueueReceiveFromISR(free_q,&c,&wake)!=pdTRUE){dma_drops=dma_drops+1;return wake==pdTRUE;}
    c->first_byte=first;c->ordinal=ordinal;c->len=(uint16_t)e->recv_bytes;
    memcpy(c->data,e->data,e->recv_bytes);
    if(xQueueSendFromISR(ready_q,&c,&wake)!=pdTRUE){
        dma_drops=dma_drops+1;xQueueSendFromISR(free_q,&c,&wake);
    }
    return wake==pdTRUE;
}
static bool IRAM_ATTR on_done(parlio_rx_unit_handle_t,const parlio_rx_event_data_t*,void*){
    end_events=end_events+1;return false; // may recur in infinite mode; not a request to rearm
}
static volatile uint32_t markerTime=0,firstDelay=0,prevRow=0,span=0,peak=0,rowIntervals=0;
static volatile uint32_t endLow=0,endUs=0;
static void IRAM_ATTR on_row(void*){
    uint32_t now=uint32_t(esp_timer_get_time());
    if(!prevRow)firstDelay=now-markerTime;
    if(prevRow){
        unsigned delta=now-prevRow;
        span=span+delta;
        if(delta>peak)peak=delta;
        rowIntervals=rowIntervals+1;
    }
    // On short-marker panels RCLK follows the last dot of a scan row.
    // Save the data position before a possible extra idle RCLK.
    if((rowIntervals==15||rowIntervals==31)&&!gpio_get_level(RD)){
        int n=0;
        if(pcnt_unit_get_count(low_dots,&n)==ESP_OK){
            endLow=uint32_t(n);endUs=now-markerTime;
        }
    }
    prevRow=now;
}
static void IRAM_ATTR on_marker(void *){
    // PCNT divides each input into two disjoint edge streams at RDATA.
    // Read only the frozen half. A new row can start before this ISR runs.
    static uint32_t high=0,lastGate=0;
    static int dotsHigh=0,rowsHigh=0;
    if(!gpio_get_level(RD)){
        high=uint32_t(esp_timer_get_time())-markerTime;
        if(pcnt_unit_get_count(high_dots,&dotsHigh)!=ESP_OK||
           pcnt_unit_get_count(high_rows,&rowsHigh)!=ESP_OK)
            counter_errors=counter_errors+1;
        return;
    }
    BaseType_t wake=pdFALSE;int n=0;
    Marker m{marker_ord+1,0,0,esp_timer_get_time(),span,peak,rowIntervals,firstDelay,high,0,endLow,endUs,0};high=0;endLow=0;endUs=0;
    markerTime=uint32_t(m.us);firstDelay=0;
    prevRow=0;span=0;peak=0;rowIntervals=0;marker_ord=m.ordinal;
    if(pcnt_unit_get_count(low_dots,&n)!=ESP_OK||n<0){counter_errors=counter_errors+1;return;}
    m.low=uint32_t(n);
    m.clocks=uint32_t(n)+uint32_t(dotsHigh);
    if(pcnt_unit_get_count(low_rows,&n)!=ESP_OK||n<0){counter_errors=counter_errors+1;return;}
    m.rows=uint32_t(n)+uint32_t(rowsHigh);
    m.overlap=uint32_t(rowsHigh)-lastGate;lastGate=uint32_t(rowsHigh);
    if(xQueueSendFromISR(marker_q,&m,&wake)!=pdTRUE)marker_drops=marker_drops+1;
    if(wake)portYIELD_FROM_ISR();
}
static void start_capture(){
    free_q=xQueueCreate(slots,sizeof(Chunk*));ready_q=xQueueCreate(slots,sizeof(Chunk*));
    marker_q=xQueueCreate(marker_capacity,sizeof(Marker));
    if(!(free_q&&ready_q&&marker_q))abort();
    for(auto &c:pool){Chunk *p=&c;if(xQueueSend(free_q,&p,0)!=pdTRUE)abort();}
    // Both pulse counters and PARLIO monitor independent GPIO matrix inputs.
    gpio_config_t inputs{};inputs.pin_bit_mask=(1ULL<<CLK)|(1ULL<<DATA)|(1ULL<<RD)|(1ULL<<ROW);
    inputs.mode=GPIO_MODE_INPUT;inputs.pull_down_en=GPIO_PULLDOWN_ENABLE;
    ESP_ERROR_CHECK(gpio_config(&inputs));
    low_dots=make_counter(CLK,false);high_dots=make_counter(CLK,true);
    low_rows=make_counter(ROW,false);high_rows=make_counter(ROW,true);
    ESP_ERROR_CHECK(gpio_set_intr_type(RD,GPIO_INTR_ANYEDGE));
    ESP_ERROR_CHECK(gpio_install_isr_service(ESP_INTR_FLAG_IRAM));
    ESP_ERROR_CHECK(gpio_set_intr_type(ROW,GPIO_INTR_POSEDGE));
    ESP_ERROR_CHECK(gpio_isr_handler_add(ROW,on_row,nullptr));
    ESP_ERROR_CHECK(gpio_isr_handler_add(RD,on_marker,nullptr));
    ESP_ERROR_CHECK(gpio_intr_disable(RD));

    parlio_rx_unit_config_t cfg{};cfg.trans_queue_depth=1;cfg.max_recv_size=lab::dma_ring_bytes;
    cfg.data_width=1;cfg.clk_src=PARLIO_CLK_SRC_EXTERNAL;
    cfg.ext_clk_freq_hz=CONFIG_LAB_CLOCK_HZ;cfg.exp_clk_freq_hz=CONFIG_LAB_CLOCK_HZ;
    cfg.clk_in_gpio_num=CLK;cfg.clk_out_gpio_num=GPIO_NUM_NC;cfg.valid_gpio_num=GPIO_NUM_NC;
    for(auto &pin:cfg.data_gpio_nums)pin=GPIO_NUM_NC;
    cfg.data_gpio_nums[0]=DATA;cfg.flags.free_clk=false;
    parlio_rx_unit_handle_t rx;ESP_ERROR_CHECK(parlio_new_rx_unit(&cfg,&rx));
    parlio_rx_soft_delimiter_config_t dc{};
#if CONFIG_LAB_RX_FALLING
    dc.sample_edge=PARLIO_SAMPLE_EDGE_NEG;
#else
    dc.sample_edge=PARLIO_SAMPLE_EDGE_POS;
#endif
#if CONFIG_LAB_RX_LSB
    dc.bit_pack_order=PARLIO_BIT_PACK_ORDER_LSB;
#else
    dc.bit_pack_order=PARLIO_BIT_PACK_ORDER_MSB;
#endif
    // Match the official IDF infinite-transaction test: EOF per complete transaction.
    dc.eof_data_len=lab::dma_ring_bytes;dc.timeout_ticks=0;
    parlio_rx_delimiter_handle_t delimiter;ESP_ERROR_CHECK(parlio_new_rx_soft_delimiter(&dc,&delimiter));
    dma_ring=(uint8_t*)heap_caps_aligned_calloc(32,1,lab::dma_ring_bytes,MALLOC_CAP_DMA|MALLOC_CAP_INTERNAL);
    if(!dma_ring)abort();
    parlio_rx_event_callbacks_t callbacks{};callbacks.on_partial_receive=on_partial;callbacks.on_receive_done=on_done;
    ESP_ERROR_CHECK(parlio_rx_unit_register_event_callbacks(rx,&callbacks,nullptr));
    ESP_ERROR_CHECK(parlio_rx_unit_enable(rx,true));
    // Synchronisation requires quiet DCLK during the short startup sequence.
    ESP_ERROR_CHECK(pcnt_unit_start(high_rows));ESP_ERROR_CHECK(pcnt_unit_start(low_dots));ESP_ERROR_CHECK(pcnt_unit_start(low_rows));
    ESP_ERROR_CHECK(pcnt_unit_start(high_dots));ESP_ERROR_CHECK(gpio_intr_enable(RD));
    parlio_receive_config_t rc{};rc.delimiter=delimiter;
    rc.flags.partial_rx_en=true;rc.flags.indirect_mount=false;
    ESP_ERROR_CHECK(parlio_rx_soft_delimiter_start_stop(rx,delimiter,true));
    ESP_ERROR_CHECK(parlio_rx_unit_receive(rx,dma_ring,lab::dma_ring_bytes,&rc));
    const int dots=count(low_dots)+count(high_dots),rows=count(low_rows)+count(high_rows),rds=int(marker_ord);
    origin_valid=(dots==0&&rows==0&&rds==0);
    printf("Initial counters: dot=%d row=%d rd=%d origin_valid=%d\n",dots,rows,rds,origin_valid);
    printf("RX ARMED: GPIO18 CLK GPIO19 DATA GPIO20 RDATA GPIO21 RCLK; start source now.\n");
    if(!origin_valid)printf("WARNING: source active during arm; marker candidates disabled until quiet restart.\n");
}


// Bench receiver: no knowledge of TX order or dwell length.
static uint8_t history[16384],plane[3072],gray[12288],shape[12288];
static unsigned received=0,processed=0,errors=0,width=0,height=0,planes=0,frames=0,part=0;
static uint32_t crc[3];
static uint64_t first_us;
static Marker pending[3];
static unsigned waiting=0;
static const char *candidate=nullptr;
static bool have=false;
static void discard(){
    waiting=part=0;have=false;candidate=nullptr;
    if(link11::active){++errors;link11::gap(false);link11::stop();}
}
static void consume(){
    static Marker a{},b{};

    if(!have){if(!xQueueReceive(marker_q,&a,0))return;have=true;}
    while(xQueuePeek(marker_q,&b,0)){
        if(b.clocks/8>received)return;
        xQueueReceive(marker_q,&b,0);
        unsigned dots=b.clocks-a.clocks,h=b.rows-a.rows;
        // A source handoff can toggle RCLK with no data before the next
        // marker. Only close an already locked, complete short-marker scan.
        const bool idleEdge=link11::active && dots==4096 && b.high<80 &&
            b.overlap==0 && b.count+1==h && b.endLow==b.low &&
            ((h==17 && !strcmp(link11::profile,"DE16") && b.endUs>=6000 && b.endUs<10000) ||
             (h==33 && !strcmp(link11::profile,"WPC") && b.endUs>=6600 && b.endUs<13500) ||
             (h==33 && !strcmp(link11::profile,"GTS3") && b.endUs>=2000 && b.endUs<5200));
        if(idleEdge)--h;
        unsigned wireRows=h;
        if(h==33&&dots==33*256)h=32; // synthetic spare scan follows the 32 visible rows
        unsigned w=h==64?192:128,bits=w*h;
        unsigned passes=bits?dots/(w*wireRows):0;
        auto dt=idleEdge?int64_t(b.endUs):b.us-a.us;
        const char *model=nullptr;
        if(h==16&&passes==2)model="DE16";
        if(h==64&&passes==2)model="SEGA64";
        if(h==32&&passes==2){
            model=marked_family(b.span,b.peak,b.count,b.lead);
        }
        if(h==32&&passes==4)model="SAM";
        if(h==32&&passes==1){
            if(dt>=2000&&dt<5200)model="GTS3";
            if(dt>=6600&&dt<13500)model="WPC";
        }
        bool paired=h==32&&passes==2;
        bool even=wireRows==33;
        bool phase=!paired||(b.high>=320&&b.high<=470&&b.overlap==unsigned(even)&&
            (even?b.lead<=100:(b.lead>=575&&b.lead<=760)));
        const char *raw=model;
        if(paired&&phase)model=even?"EVEN":"LONG32";
        if(!model||!phase||b.ordinal!=a.ordinal+1||(a.clocks%8)||dots!=w*wireRows*passes||
           received-a.clocks/8>sizeof(history)){
            printf("REJECT rows=%u dots=%u high=%u overlap=%u lead=%u\n",wireRows,dots,b.high,b.overlap,b.lead);
            if(link11::active)snprintf(link11::rejection,sizeof link11::rejection,
                "reject|%u|%u|%lld|%u|%u|%u|%u|%u",wireRows,dots,(long long)dt,b.high,b.overlap,b.lead,b.count,b.peak);
            if(!frames)++link11::probes;
            discard();a=b;have=true;continue;
        }
        if(waiting&&strcmp(candidate,model)){
            discard();have=true;
        }
        if(!link11::active||strcmp(model,link11::profile)){
            if(!candidate||strcmp(candidate,model)){waiting=0;candidate=model;}
            pending[waiting++]=a;
            if(waiting<3){a=b;continue;}
            if(received-pending[0].clocks/8>sizeof(history)){discard();a=b;have=true;continue;}
            if(part){++errors;part=0;link11::gap(false);}
            link11::profile=model;
            link11::observations=0;
            link11::samples=0;
            link11::lockUs=unsigned(esp_timer_get_time()-pending[0].us);
            link11::start();
            width=w;height=h;
            printf("DETECT family=%s width=%u height=%u passes=%u us=%lld\n",model,w,h,passes,(long long)dt);
        }
        Marker end=b;
        for(unsigned idx=0;idx<(waiting?waiting:1);++idx){
        if(waiting){
            a=pending[idx];b=idx+1<waiting?pending[idx+1]:end;
            if(paired)raw=marked_family(b.span,b.peak,b.count,b.lead);
        }
        if(paired){
            link11::markerHigh=b.high;link11::overlap=b.overlap;
            link11::rowCount=wireRows;
            link11::rowUs=b.count>1?(b.span-b.peak)/(b.count-1):0;
            link11::maxUs=b.peak;link11::leadUs=b.lead;
            ++link11::samples;
            if(strcmp(raw,"ROW2")&& !strcmp(model,raw))++link11::observations;
            if(link11::samples==1||link11::samples%20==0)link11::status(3);
        }
        unsigned n=dots/8;
        for(unsigned i=0;i<n;i++)plane[i]=history[(a.clocks/8+i)%sizeof(history)];
        if(!part){first_us=a.us;memset(gray,0,bits);}
        if(passes==1)crc[part]=lab::crc32(plane,n);
        for(unsigned y=0;y<h;y++)for(unsigned x=0;x<w;x++){
            unsigned value=0;
            for(unsigned z=0;z<passes;z++){
                unsigned j=(y*passes+z)*w+x;
                constexpr unsigned sam[]={2,4,1,5};
                unsigned weight=passes==1?1:passes==4?sam[z]:h==16?z+1:2-z;
                if(plane[j/8]&(128>>(j%8)))value+=weight;
            }
            gray[y*w+x]+=passes==4?(value+2)/4:value;
        }
        ++planes;
        if(++part==(passes==1?3u:1u)){
            for(unsigned i=0;i<bits;i++)shape[i]=gray[i]!=0;
            link11::frame(w,h,first_us,gray,link11::sum(gray,bits),link11::sum(shape,bits),passes==1?crc:nullptr);
            ++frames;part=0;
            if(waiting&&idx<2)vTaskDelay(pdMS_TO_TICKS(h==64?15:5));
        }
        a=b;
        }
        waiting=0;candidate=nullptr;
    }
}
}
extern "C" void app_main(){
    start_id();link11::init();start_capture();
    int64_t last=0;
    while(true){
        Chunk *c=nullptr;
        if(xQueueReceive(ready_q,&c,pdMS_TO_TICKS(10))){
            if(c->ordinal!=processed+1||c->first_byte!=received){
                discard();received=c->first_byte;processed=c->ordinal-1;xQueueReset(marker_q);
            }
            for(unsigned i=0;i<c->len;i++)history[(received+i)%sizeof(history)]=c->data[i];
            received+=c->len;++processed;
            if(!xQueueSend(free_q,&c,0))abort();
        }
        static unsigned previous=0;
        unsigned faults=counter_errors+dma_size_errors+dma_drops+marker_drops;
        if(faults!=previous){
            previous=faults;discard();++errors;
            xQueueReset(marker_q);
        }
        if(origin_valid)consume();
        bool wasActive=link11::active;
        link11::tick(errors+faults);
        if(wasActive&&!link11::active){
            // The terminal drain clocks never belong to the next source.
            discard();++link11::releases;
        }
        if(esp_timer_get_time()-last>=1000000){
            last=esp_timer_get_time();
            printf("LINK records=%u lost=%u high=%u\n",link11::sent.load(),link11::lost,link11::high);
            printf("RX dot=%d row=%d gated_dots=%d marks=%u bytes=%u callbacks=%u processed=%u planes=%u frames=%u errors=%u drops=%u part=%u origin=%d\n",
                   count(low_dots)+count(high_dots),count(low_rows)+count(high_rows),count(high_dots),unsigned(marker_ord),received,
                   unsigned(dma_callbacks),processed,planes,frames,errors+unsigned(counter_errors+dma_size_errors),
                   unsigned(marker_drops+dma_drops),part,int(origin_valid));
        }
    }
}
#endif
