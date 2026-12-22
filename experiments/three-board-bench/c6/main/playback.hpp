#pragma once
#include "wave.h"
#include "driver/parlio_tx.h"
#include "soc/gpio_reg.h"
#include "soc/soc.h"
namespace playback {
static parlio_tx_unit_handle_t unit;
static uint32_t pins[2][4];
alignas(64) static uint8_t buf[2][wave::capacity+56];
static void save(unsigned n){
    for(int i=0;i<4;++i)pins[n][i]=REG_READ(GPIO_FUNC0_OUT_SEL_CFG_REG+4*(18+i));
}
static void route(unsigned n){
    for(int i=0;i<4;++i)REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG+4*(18+i),pins[n][i]);
}
static void init(){
    save(0);
    parlio_tx_unit_config_t c{};
    c.clk_src=PARLIO_CLK_SRC_DEFAULT;
    c.clk_in_gpio_num=c.clk_out_gpio_num=c.valid_gpio_num=gpio_num_t(-1);
    c.output_clk_freq_hz=4000000;c.data_width=4;
    for(int i=0;i<4;++i)c.data_gpio_nums[i]=gpio_num_t(18+i);
    c.trans_queue_depth=2;c.max_transfer_size=wave::capacity;
    c.bit_pack_order=PARLIO_BIT_PACK_ORDER_LSB;
    ESP_ERROR_CHECK(parlio_new_tx_unit(&c,&unit));
    ESP_ERROR_CHECK(parlio_tx_unit_enable(unit));
    save(1);route(0);
}
static void run(bool white,const uint8_t *pixels,bool strict){
    parlio_transmit_config_t t{};t.idle_value=white?0:8;
    unsigned guard=white&&!strict?64:0;
    printf("PARLIO guard_ticks=%u\n",guard);
    route(1);
    int64_t first=esp_timer_get_time();
    for(unsigned i=0;i<100;++i){
        auto b=buf[i%2];
        unsigned bytes=wave::render(b,pixels+i*1024,white,guard);
        if(i)ESP_ERROR_CHECK(parlio_tx_unit_wait_all_done(unit,1000));
        else first=esp_timer_get_time();
        ESP_ERROR_CHECK(parlio_tx_unit_transmit(unit,b,bytes*8,&t));
    }
    ESP_ERROR_CHECK(parlio_tx_unit_wait_all_done(unit,1000));
    route(0);
    printf("WAVE samples_per_us=4 scans=100 elapsed_us=%lld\n",(long long)(esp_timer_get_time()-first));
}
}
