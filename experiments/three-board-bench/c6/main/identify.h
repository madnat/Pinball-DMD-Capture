#pragma once
#include "driver/rmt_tx.h"
static void identify(void *arg){
    rmt_tx_channel_config_t cfg{};
    cfg.gpio_num=GPIO_NUM_8;
    cfg.clk_src=RMT_CLK_SRC_DEFAULT;
    cfg.resolution_hz=10000000;
    cfg.mem_block_symbols=48;
    cfg.trans_queue_depth=1;
    rmt_channel_handle_t channel=nullptr;
    ESP_ERROR_CHECK(rmt_new_tx_channel(&cfg,&channel));
    rmt_copy_encoder_config_t copy{};
    rmt_encoder_handle_t encoder=nullptr;
    ESP_ERROR_CHECK(rmt_new_copy_encoder(&copy,&encoder));
    ESP_ERROR_CHECK(rmt_enable(channel));
#if CONFIG_LAB_ROLE_TX
    constexpr uint32_t grb=0x000020;
    printf("ID TX blue GPIO8\n");
#else
    constexpr uint32_t grb=0x142000;
    printf("ID RX yellow GPIO8\n");
#endif
    bool on=true;
    for(;;){
        rmt_symbol_word_t symbols[24]={};
        for(unsigned i=0;i<24;i++){
            bool one=on && (grb & (1u<<(23-i)));
            symbols[i].level0=1;symbols[i].duration0=one?8:4;
            symbols[i].level1=0;symbols[i].duration1=one?5:9;
        }
        rmt_transmit_config_t tx{};
        ESP_ERROR_CHECK(rmt_transmit(channel,encoder,symbols,sizeof(symbols),&tx));
        ESP_ERROR_CHECK(rmt_tx_wait_all_done(channel,100));
        vTaskDelay(pdMS_TO_TICKS(on?650:350));on=!on;
    }
}
static void start_id(){
    configASSERT(xTaskCreate(identify,"board_id",3072,nullptr,1,nullptr)==pdPASS);
}
