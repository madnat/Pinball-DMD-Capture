#include <cstdio>
#include <cstring>
#include "driver/uart.h"
#include "esp_timer.h"
#include "esp_rom_crc.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
// Receive only. GPIO18 must be free on the particular board.
static constexpr int pin=18;
static unsigned char buf[3196],source[32],epoch[16],pixels[12288];
static unsigned count,frames,invalid,gaps,overruns,changes,highwater,breaks;
static unsigned width,height;
static uint64_t record,seq,stamp;
static uint64_t be(const unsigned char*p,int n){
    uint64_t v=0;while(n--)v=(v<<8)|*p++;return v;
}
static uint32_t crc(const unsigned char*p,int n){return esp_rom_crc32_le(0,p,n);}
#include "wifi.hpp"
static bool locked=false;
static unsigned discarded,syncErrors;
static bool packet(unsigned n){
    if(n<92||memcmp(buf,"PCAP\1\1",6)||be(buf+8,4)!=0x00580000||be(buf+12,4)!=n-92||crc(buf,n-4)!=be(buf+n-4,4))return false;
    unsigned k=buf[6];uint64_t r=be(buf+64,8),s=be(buf+80,8),us=be(buf+72,8);
    if(!r||k<3||k>7)return false;
    if(k!=6 && (buf[7]||s||n>2140))return false;
    unsigned w=0,h=0;
    if(k==6){
        if(n<124||buf[7]>1||buf[88]!=2||buf[89]!=1||!s)return false;
        w=be(buf+90,2);h=be(buf+92,2);
        if(!((w==128&&(h==16||h==32))||(w==192&&h==64)))return false;
        unsigned len=w*h/4;
        if(n!=124+len||be(buf+94,2)!=len||be(buf+96,4)!=crc(buf+120,len))return false;
        for(unsigned i=0;i<w*h;i++)pixels[i]=(buf[120+i/4]>>(6-2*(i%4)))&3;
        if(be(buf+100,4)!=crc(pixels,w*h))return false;
        for(unsigned i=0;i<w*h;i++)pixels[i]=pixels[i]!=0;
        if(be(buf+104,4)!=crc(pixels,w*h))return false;
    }
    if(!locked||memcmp(source,buf+16,32)){
        if(k!=3){discarded++;return true;}
        locked=true;
        memset(epoch,0,sizeof epoch);
        memcpy(source,buf+16,32);record=seq=stamp=0;width=height=0;
    }
    if(record&&r!=record+1)gaps++;
    record=r;count++;
    if(k==7)breaks++;
    if(k==6){
        if(memcmp(epoch,buf+48,16)){
            memcpy(epoch,buf+48,16);seq=stamp=0;width=w;height=h;changes++;
            printf("EPOCH %ux%u first=%llu\n",w,h,(unsigned long long)s);
        }
        if(w!=width||h!=height||(seq&&(s!=seq+1||us<=stamp)))gaps++;
        seq=s;stamp=us;frames++;

    }
    publish(n);
    return true;
}
static void capture(void*){
    unsigned fifo=0,framing=0,full=0;
    uart_config_t cfg{};cfg.baud_rate=2000000;cfg.data_bits=UART_DATA_8_BITS;cfg.stop_bits=UART_STOP_BITS_1;
    cfg.parity=UART_PARITY_DISABLE;cfg.flow_ctrl=UART_HW_FLOWCTRL_DISABLE;cfg.source_clk=UART_SCLK_DEFAULT;
    QueueHandle_t events;
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_1,32768,0,64,&events,0));
    ESP_ERROR_CHECK(uart_param_config(UART_NUM_1,&cfg));
    ESP_ERROR_CHECK(uart_set_pin(UART_NUM_1,-1,pin,-1,-1));
    ESP_ERROR_CHECK(uart_set_rx_full_threshold(UART_NUM_1,32));
    unsigned n=0,left=0;bool zero=false,bad=false;
    int64_t last=0,lastByte=0;
    for(;;){
        if(locked && esp_timer_get_time()-lastByte>6500000){
            locked=false;n=left=0;zero=bad=false;
        }
        uart_event_t ev;
        while(xQueueReceive(events,&ev,0)){
            fifo+=ev.type==UART_FIFO_OVF;
            framing+=ev.type==UART_FRAME_ERR;
            full+=ev.type==UART_BUFFER_FULL;
            if(ev.type==UART_FIFO_OVF||ev.type==UART_BUFFER_FULL||ev.type==UART_FRAME_ERR){if(locked)overruns++;else syncErrors++;
                bad=true;}
        }
        size_t waiting=0;uart_get_buffered_data_len(UART_NUM_1,&waiting);if(waiting>highwater)highwater=waiting;
        unsigned char block[512];
        int used=uart_read_bytes(UART_NUM_1,block,sizeof block,pdMS_TO_TICKS(5));
        if(used)lastByte=esp_timer_get_time();
        for(int i=0;i<used;i++){
            unsigned char v=block[i];
            if(!v){
                if(bad||left||(n&&!packet(n))){
                    if(locked)invalid++;else discarded++;
                }
                n=left=0;zero=bad=false;continue;
            }
            if(bad)continue;
            if(!left){
                if(zero){if(n>=sizeof buf){bad=true;continue;}buf[n++]=0;}
                left=v-1;zero=v!=255;
            }else{
                if(n>=sizeof buf){bad=true;continue;}buf[n++]=v;left--;
            }
        }
        if(esp_timer_get_time()-last>1000000){
            last=esp_timer_get_time();
            printf("NET fifo=%u framing=%u full=%u lock=%d startup_skips=%u startup_uart=%u online=%u clients=%u sent=%u drops=%u offline_frames=%u peak=%u\n",fifo,framing,full,locked,discarded,syncErrors,connected.load(),clients.load(),sent.load(),drops.load(),offline.load(),peak);
            printf("FLOW slots=%u waits=%u exhausted=%u send_errors=%u flushed=%u max_send_us=%u min_heap=%u\n",
                   poolSize,waits,starved,sendFailures.load(),flushed.load(),maxSendUs.load(),
                   unsigned(heap_caps_get_minimum_free_size(MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT)));
            printf("BRIDGE records=%u frames=%u epochs=%u invalid=%u gaps=%u upstream_gap=%u uart_errors=%u highwater=%u last=%llu\n",count,frames,changes,invalid,gaps,breaks,overruns,highwater,(unsigned long long)seq);
        }
    }
}

extern "C" void app_main(){
    start_wifi();
    if(xTaskCreatePinnedToCore(capture,"uart",6144,nullptr,18,nullptr,1)!=pdPASS)abort();
}
