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

static constexpr gpio_num_t CLK=GPIO_NUM_18, DATA=GPIO_NUM_19, RD=GPIO_NUM_20,
                            ROW=GPIO_NUM_21, LATCH=GPIO_NUM_22;
#if CONFIG_LAB_ROLE_TX
static void pause_us(unsigned us){esp_rom_delay_us(us);}
#include "driver/spi_master.h"
static void pulse(gpio_num_t pin,unsigned us=2){
    ESP_ERROR_CHECK(gpio_set_level(pin,1));pause_us(us);ESP_ERROR_CHECK(gpio_set_level(pin,0));
}
extern "C" void app_main(){
    gpio_config_t out{};out.pin_bit_mask=(1ULL<<RD)|(1ULL<<ROW)|(1ULL<<LATCH);out.mode=GPIO_MODE_OUTPUT;
    ESP_ERROR_CHECK(gpio_config(&out));
    for(auto pin:{RD,ROW,LATCH})ESP_ERROR_CHECK(gpio_set_level(pin,0));
    spi_bus_config_t bus{};bus.mosi_io_num=DATA;bus.miso_io_num=-1;bus.sclk_io_num=CLK;
    bus.quadwp_io_num=-1;bus.quadhd_io_num=-1;
    // The receiver is an input-only tap. The generator has no CS connection.
    ESP_ERROR_CHECK(spi_bus_initialize(SPI2_HOST,&bus,SPI_DMA_DISABLED));
    spi_device_interface_config_t dev{};dev.mode=0;dev.clock_speed_hz=CONFIG_LAB_CLOCK_HZ;
    dev.spics_io_num=-1;dev.queue_size=1;
    spi_device_handle_t spi;ESP_ERROR_CHECK(spi_bus_add_device(SPI2_HOST,&dev,&spi));
    printf("TX C6 generator: wait 5 s; CLK=%d DATA=%d RDATA=%d RCLK=%d COLLAT=%d\n",CLK,DATA,RD,ROW,LATCH);
    vTaskDelay(pdMS_TO_TICKS(5000));
    const auto mode=lab::configured_tx_mode();
    printf("TX mode=%s replay_planes=%u (WPC-like bench timing, not cabinet reproduction)\n",lab::mode_name(mode),unsigned(lab::replay_count()));
    if(mode==lab::Mode::Replay && !lab::replay_count()){printf("ERROR: generate main/replay_local.h first\n");abort();}
    if(CONFIG_LAB_TX_COUNT && CONFIG_LAB_TX_COUNT%3){printf("ERROR: plane count must be a multiple of 3\n");abort();}
    const int64_t start=esp_timer_get_time();uint32_t seq=0;
    while(CONFIG_LAB_TX_COUNT==0||seq<(uint32_t)CONFIG_LAB_TX_COUNT){
        lab::Plane p{};if(!lab::mode_plane(mode,seq,p))abort();
        for(unsigned row=0;row<32;++row){
            int64_t row_start=esp_timer_get_time();
            if(row==0){pulse(RD,4);pause_us(36);}
            spi_transaction_t t{};t.length=128;t.tx_buffer=p.data()+16*row;
            ESP_ERROR_CHECK(spi_device_polling_transmit(spi,&t));
            pulse(LATCH);pulse(ROW);
            int64_t remaining=CONFIG_LAB_ROW_US-(esp_timer_get_time()-row_start);
            if(remaining>0)pause_us((unsigned)remaining);
        }
        ++seq;
        // Periodically let the idle task run; this intentionally introduces a small gap.
        if(seq%16==0)vTaskDelay(1);
        if(seq%300==0)printf("TX planes=%" PRIu32 " clocks=%" PRIu64 " rate=%.2f/s\n",seq,uint64_t(seq)*4096,seq*1e6/double(esp_timer_get_time()-start));
    }
    // Sentinel: closes the final plane for marker-based comparison without extra DCLK.
    pulse(RD,4);
    printf("TX DONE planes=%" PRIu32 " clocks=%" PRIu64 " rows=%" PRIu64 " marker_edges=%" PRIu64 "\n",seq,uint64_t(seq)*4096,uint64_t(seq)*32,uint64_t(seq)+1);
    while(true)vTaskDelay(pdMS_TO_TICKS(1000));
}
#else
#include "driver/parlio_rx.h"
#include "driver/pulse_cnt.h"
#include "esp_attr.h"
#include "esp_intr_alloc.h"
#include "esp_heap_caps.h"
#include "freertos/queue.h"

namespace {
constexpr unsigned slots=8,marker_capacity=128;
struct Chunk {uint64_t first_byte;uint32_t ordinal;uint16_t len;uint8_t data[lab::dma_chunk_bytes];};
struct Marker {uint32_t ordinal;uint32_t clocks;};
static DRAM_ATTR Chunk pool[slots];
static QueueHandle_t free_q,ready_q,marker_q;
static DRAM_ATTR volatile uint32_t dma_callbacks=0,dma_drops=0,dma_size_errors=0,end_events=0,marker_drops=0,marker_ord=0,counter_errors=0;
static DRAM_ATTR uint64_t next_byte=0;  // DMA ISR only
static pcnt_unit_handle_t dot_counter,row_counter,rd_counter;
static uint8_t *dma_ring;
static bool origin_valid=false;
static lab::History history;
static lab::BenchScanner scanner;
static lab::GrayDecoder grayscale;
static lab::Gray gray;
static uint64_t marker_planes=0,marker_invalid=0,marker_expired=0,marker_match=0,marker_bad=0,gray_frames=0,callback_discontinuities=0;
static uint32_t last_plane_crc=0,last_gray_crc=0,last_mask_shape_crc=0;

static pcnt_unit_handle_t make_counter(gpio_num_t pin){
    pcnt_unit_config_t cfg{};cfg.low_limit=-30000;cfg.high_limit=30000;cfg.flags.accum_count=true;
    pcnt_unit_handle_t u;ESP_ERROR_CHECK(pcnt_new_unit(&cfg,&u));
    pcnt_chan_config_t ch{};ch.edge_gpio_num=pin;ch.level_gpio_num=-1;
    pcnt_channel_handle_t c;ESP_ERROR_CHECK(pcnt_new_channel(u,&ch,&c));
    ESP_ERROR_CHECK(pcnt_channel_set_edge_action(c,PCNT_CHANNEL_EDGE_ACTION_INCREASE,PCNT_CHANNEL_EDGE_ACTION_HOLD));
    ESP_ERROR_CHECK(pcnt_channel_set_level_action(c,PCNT_CHANNEL_LEVEL_ACTION_KEEP,PCNT_CHANNEL_LEVEL_ACTION_KEEP));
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
static void IRAM_ATTR on_marker(void *){
    BaseType_t wake=pdFALSE;int n=0;
    Marker m{marker_ord+1,0};marker_ord=m.ordinal;
    if(pcnt_unit_get_count(dot_counter,&n)!=ESP_OK||n<0){counter_errors=counter_errors+1;return;}
    m.clocks=(uint32_t)n;
    if(xQueueSendFromISR(marker_q,&m,&wake)!=pdTRUE)marker_drops=marker_drops+1;
    if(wake)portYIELD_FROM_ISR();
}
#if CONFIG_LAB_SYNTHETIC
static void bench_result(const lab::Plane &p,uint32_t seq,void*){
    labnet::offer(p,seq);
}
#endif
static void start_capture(){
    free_q=xQueueCreate(slots,sizeof(Chunk*));ready_q=xQueueCreate(slots,sizeof(Chunk*));
    marker_q=xQueueCreate(marker_capacity,sizeof(Marker));
    if(!(free_q&&ready_q&&marker_q))abort();
    for(auto &c:pool){Chunk *p=&c;if(xQueueSend(free_q,&p,0)!=pdTRUE)abort();}
    // Both pulse counters and PARLIO monitor independent GPIO matrix inputs.
    gpio_config_t inputs{};inputs.pin_bit_mask=(1ULL<<CLK)|(1ULL<<DATA)|(1ULL<<RD)|(1ULL<<ROW);
    inputs.mode=GPIO_MODE_INPUT;inputs.pull_down_en=GPIO_PULLDOWN_ENABLE;
    ESP_ERROR_CHECK(gpio_config(&inputs));
    dot_counter=make_counter(CLK);row_counter=make_counter(ROW);rd_counter=make_counter(RD);
    ESP_ERROR_CHECK(gpio_set_intr_type(RD,GPIO_INTR_POSEDGE));
    ESP_ERROR_CHECK(gpio_install_isr_service(ESP_INTR_FLAG_IRAM));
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
    ESP_ERROR_CHECK(pcnt_unit_start(dot_counter));ESP_ERROR_CHECK(pcnt_unit_start(row_counter));
    ESP_ERROR_CHECK(pcnt_unit_start(rd_counter));ESP_ERROR_CHECK(gpio_intr_enable(RD));
    parlio_receive_config_t rc{};rc.delimiter=delimiter;
    rc.flags.partial_rx_en=true;rc.flags.indirect_mount=false;
    ESP_ERROR_CHECK(parlio_rx_soft_delimiter_start_stop(rx,delimiter,true));
    ESP_ERROR_CHECK(parlio_rx_unit_receive(rx,dma_ring,lab::dma_ring_bytes,&rc));
    const int dots=count(dot_counter),rows=count(row_counter),rds=count(rd_counter);
    origin_valid=(dots==0&&rows==0&&rds==0);
    printf("Initial counters: dot=%d row=%d rd=%d origin_valid=%d\n",dots,rows,rds,origin_valid);
    printf("RX ARMED: GPIO18 CLK GPIO19 DATA GPIO20 RDATA GPIO21 RCLK; start source now.\n");
    if(!origin_valid)printf("WARNING: source active during arm; marker candidates disabled until quiet restart.\n");
}

// Preserve ordered marker pair until the relevant DMA bytes arrive. RDATA ISR
// samples PCNT, not a hardware-latched count; late ISR is detectable but not
// proof of correctness. The synthetic scanner is independent of these markers.
static void process_markers(){
    static Marker a{},b{};static bool have_a=false,have_b=false;
    static lab::Plane p;
    if(!origin_valid){Marker discard;while(xQueueReceive(marker_q,&discard,0)==pdTRUE){}return;}
    unsigned budget=marker_capacity;
    while(budget--){
        if(!have_a){if(xQueueReceive(marker_q,&a,0)!=pdTRUE)return;have_a=true;}
        if(!have_b){if(xQueueReceive(marker_q,&b,0)!=pdTRUE)return;have_b=true;}
        int64_t begin=int64_t(a.clocks)+CONFIG_LAB_MARKER_OFFSET_BITS;
        int64_t end=int64_t(b.clocks)+CONFIG_LAB_MARKER_OFFSET_BITS;
        if(b.ordinal!=a.ordinal+1||begin<0||end<begin||end-begin!=4096){
            ++marker_invalid;grayscale.gap();
        }else{
            auto result=history.plane(uint64_t(begin),uint64_t(end),p);
            if(result==lab::History::Result::Pending)return;
            if(result==lab::History::Result::Ready){
                ++marker_planes;last_plane_crc=lab::crc32(p.data(),p.size());
#if CONFIG_LAB_SYNTHETIC
                uint32_t seq;
                if(lab::verify_synthetic(p,seq)&&seq==a.ordinal-1)++marker_match;
                else{++marker_bad;grayscale.gap();a=b;have_b=false;continue;}
#elif CONFIG_LAB_RX_EXPECT_DIAGNOSTIC || CONFIG_LAB_RX_EXPECT_GRAY || CONFIG_LAB_RX_EXPECT_REPLAY
                lab::Plane expected{};
                if(lab::mode_plane(lab::configured_rx_mode(),a.ordinal-1,expected)&&p==expected)++marker_match;
                else{++marker_bad;grayscale.gap();a=b;have_b=false;continue;}
#endif
                // Grayscale deliberately provisional; never sent as validated PC-006 data.
                if(grayscale.push(p,a.ordinal,gray)){++gray_frames;last_gray_crc=lab::serum_crc(gray);
                    last_mask_shape_crc=lab::serum_crc(gray,nullptr,true);}
#if !CONFIG_LAB_SYNTHETIC
                labnet::offer(p,a.ordinal);
#endif
            }else{++marker_expired;grayscale.gap();}
        }
        a=b;have_b=false;
    }
}
}
extern "C" void app_main(){
    const auto check=lab::crc32(reinterpret_cast<const uint8_t*>("123456789"),9);
    if(check!=0xcbf43926u){printf("CRC self-test FAILED\n");abort();}
    printf("CRC self-test %08" PRIx32 " OK. Keep source off until ARMED.\n",check);
    #if CONFIG_LAB_RX_EXPECT_REPLAY
    if(!lab::replay_count()){printf("ERROR: generate main/replay_local.h first\n");abort();}
#endif
    printf("RX validation=%s replay_planes=%u\n",lab::mode_name(lab::configured_rx_mode()),unsigned(lab::replay_count()));
    labnet::start();
    start_capture();
    uint32_t previous=0;uint64_t processed=0;
    uint64_t received_bytes=0;int64_t last_report=esp_timer_get_time();
    while(true){
        Chunk *c=nullptr;
        if(xQueueReceive(ready_q,&c,pdMS_TO_TICKS(20))==pdTRUE){
            bool gap=c->ordinal!=previous+1;
            if(gap){++callback_discontinuities;scanner.discontinuity();history.reset(c->first_byte);grayscale.gap();}
            previous=c->ordinal;
#if CONFIG_LAB_RX_LSB
            for(unsigned i=0;i<c->len;++i)c->data[i]=lab::reverse_bits(c->data[i]);
#endif
            if(!history.append(c->first_byte,c->data,c->len)&&!gap){++callback_discontinuities;scanner.discontinuity();grayscale.gap();}
#if CONFIG_LAB_SYNTHETIC
            scanner.feed(c->data,c->len,bench_result,nullptr);
#endif
            received_bytes+=c->len;++processed;
            if(xQueueSend(free_q,&c,0)!=pdTRUE)abort();
        }
        process_markers();
        const int64_t now=esp_timer_get_time();
        if(now-last_report>=1000000){
            last_report=now;
            printf("RX dot=%d row=%d rd=%d callbacks=%" PRIu32 " processed=%" PRIu64 " bytes=%" PRIu64 
                   " drop=%" PRIu32 " size_err=%" PRIu32 " end=%" PRIu32 " chunk_gaps=%" PRIu64 
                   " marks=%" PRIu32 " mark_drop=%" PRIu32 " count_err=%" PRIu32 " aligned=%" PRIu64 
                   " invalid=%" PRIu64 " expired=%" PRIu64 " marker_ok=%" PRIu64 " marker_bad=%" PRIu64 
                   " bench_ok=%" PRIu64 " corrupt=%" PRIu64 " lost=%" PRIu64 " duplicate=%" PRIu64 " backwards=%" PRIu64 
                   " skipped=%" PRIu64 " last=%" PRIu32 " plane_crc=%08" PRIx32 " gray=%" PRIu64 " serum_crc=%08" PRIx32 " shape_crc=%08" PRIx32 
                   " udp_sent=%" PRIu32 " udp_drop=%" PRIu32 "\n",
                   count(dot_counter),count(row_counter),count(rd_counter),dma_callbacks,processed,received_bytes,
                   dma_drops,dma_size_errors,end_events,callback_discontinuities,marker_ord,marker_drops,counter_errors,marker_planes,
                   marker_invalid,marker_expired,marker_match,marker_bad,scanner.stats.valid,scanner.stats.corrupt,scanner.stats.gaps,
                   scanner.stats.duplicate,scanner.stats.backwards,scanner.stats.skipped_bytes,scanner.stats.last,last_plane_crc,gray_frames,
                   last_gray_crc,last_mask_shape_crc,labnet::sent(),labnet::drops());
        }
    }
}
#endif
