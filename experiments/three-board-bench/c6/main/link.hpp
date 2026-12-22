#pragma once
#include "driver/uart.h"
#include "esp_random.h"
#include "esp_mac.h"
#include "esp_rom_crc.h"
#include <atomic>
namespace link11 {
static constexpr int cap=8;
struct Packet {uint8_t data[3196]; unsigned len;};
static Packet pool[cap];
static QueueHandle_t freeq,outq;
static uint8_t uid[16]={'P','C','A','P','C','6',0x40,0,0x80,0},boot[16],epoch[16];
static uint64_t tx=0,seq=0;
static unsigned high=0,lost=0,total=0;
static std::atomic<unsigned> sent{0};
static unsigned leadUs=0;
static unsigned lockUs,releases,markerHigh,overlap,probes,rowUs,maxUs,rowCount,observations,samples;
static const char *profile="";
static bool active=false,overflow=false;
static uint64_t lastState=0,lastDiag=0,lastData=0;
static uint32_t sum(const uint8_t*p,unsigned n){return esp_rom_crc32_le(0,p,n);}
static void put(uint8_t*p,uint64_t v,int n){while(n){p[--n]=v;v>>=8;}}
static void uuid(uint8_t*p){esp_fill_random(p,16);p[6]=(p[6]&15)|64;p[8]=(p[8]&63)|128;}
static void writer(void*){
    static uint8_t wire[3210];
    Packet*p;
    for(;;){
        if(!xQueueReceive(outq,&p,portMAX_DELAY))continue;
        unsigned pos=0,j=1;
        for(unsigned i=0;i<p->len;i++){
            auto b=p->data[i];
            if(b)wire[j++]=b;
            if(!b||j-pos==255){wire[pos]=j-pos;pos=j++;}
        }
        wire[pos]=j-pos;wire[j++]=0;
        if(uart_write_bytes(UART_NUM_0,wire,j)!=int(j))abort();
        sent.fetch_add(1);
        if(!xQueueSend(freeq,&p,0))abort();
    }
}
static Packet* begin(int kind,uint64_t us){
    Packet*p; ++tx;
    if(!xQueueReceive(freeq,&p,0)){++lost;overflow=true;return nullptr;}
    auto b=p->data;memset(b,0,88);memcpy(b,"PCAP",4);b[4]=1;b[5]=1;b[6]=kind;b[7]=kind==6;b[9]=88;
    memcpy(b+16,uid,16);memcpy(b+32,boot,16);memcpy(b+48,epoch,16);
    put(b+64,tx,8);put(b+72,us,8);if(kind==6)put(b+80,seq,8);
    return p;
}
static void finish(Packet*p,unsigned n){
    put(p->data+12,n,4);put(p->data+88+n,sum(p->data,88+n),4);p->len=n+92;
    unsigned depth=uxQueueMessagesWaiting(outq)+1;
    if(depth>high)high=depth;
    if(!xQueueSend(outq,&p,0))abort();
}
static void control(int kind,const char* body){
    auto p=begin(kind,esp_timer_get_time());if(!p)return;
    unsigned n=strlen(body);if(n>2048)abort();
    memcpy(p->data+88,body,n);finish(p,n);
}
static char rejection[96];
static void status(int kind,unsigned errors=0){
    static char msg[640];char mark[160],frame[32];
    if(active)snprintf(frame,sizeof frame,"\"%llu\"",(unsigned long long)seq);else strcpy(frame,"null");
    snprintf(mark,sizeof mark,"\"last_generated_tx\":\"%llu\",\"last_generated_frame\":%s",(unsigned long long)(tx+1),frame);
    if(kind==3){
        lastState=esp_timer_get_time();
        char reason[160];
        if(active&&samples)snprintf(reason,sizeof reason,"%s|%u|%u|%u|%u|%u|%u|%u|%u|%u",profile,rowUs,maxUs,rowCount,observations,samples,leadUs,markerHigh,overlap,probes);
        else if(active)snprintf(reason,sizeof reason,"%s|%u|%u|%u",profile,lockUs,probes,releases);
        else if(*rejection){strcpy(reason,rejection);*rejection=0;}
        else strcpy(reason,"idle");
        snprintf(msg,sizeof msg,"{%s,\"capture_state\":\"%s\",\"signal\":\"%s\",\"reason\":\"%s\"}",mark,active?"running":"waiting",active?"present":"unknown",reason);
    }else if(kind==4){
        snprintf(msg,sizeof msg,"{%s,\"checked_frames\":\"%u\",\"capture_errors\":\"%u\",\"network_drops\":\"0\",\"local_drops\":\"%u\",\"queue_depth\":\"%u\",\"queue_capacity\":\"8\",\"queue_high_water\":\"%u\",\"reconnects\":\"0\"}",mark,total,errors,lost,unsigned(uxQueueMessagesWaiting(outq)),high);
    }else snprintf(msg,sizeof msg,"{%s}",mark);
    control(kind,msg);
}
static void gap(bool queue){
    char msg[240];
    snprintf(msg,sizeof msg,"{\"reason\":\"%s\",\"first_frame\":null,\"last_frame\":null,\"first_tx\":null,\"last_tx\":null,\"lost_frames\":null,\"lost_records\":null}",queue?"queue_overflow":"capture_discontinuity");
    control(7,msg);
}
static void stop(){active=false;seq=0;memset(epoch,0,16);status(3);}
static void start(){uuid(epoch);active=true;seq=0;lastData=esp_timer_get_time();status(3);}
static void tick(unsigned errors){
    uint64_t now=esp_timer_get_time();
    if(overflow&&uxQueueMessagesWaiting(freeq)>=4){overflow=false;gap(true);status(3);}
    if(active&&now-lastData>1000000){stop();status(4,errors);}
    if(now-lastState>=5000000){status(3);status(5);}
    if(now-lastDiag>=10000000){lastDiag=now;status(4,errors);}
}
static void frame(unsigned w,unsigned h,uint64_t time,const uint8_t*g,uint32_t gc,uint32_t sc,const uint32_t*pc){
    if(!active)start();
    ++seq;++total;lastData=esp_timer_get_time();
    if(overflow){++lost;++tx;return;}
    Packet*p=begin(6,time);if(!p)return;
    auto b=p->data;unsigned n=w*h/4;
    b[88]=2;b[89]=1;put(b+90,w,2);put(b+92,h,2);put(b+94,n,2);
    for(unsigned i=0;i<n;i++,g+=4)b[120+i]=(g[0]<<6)|(g[1]<<4)|(g[2]<<2)|g[3];
    put(b+96,sum(b+120,n),4);put(b+100,gc,4);put(b+104,sc,4);
    if(!pc)b[7]=0;
    for(int i=0;i<3;i++)put(b+108+4*i,pc?pc[i]:0,4);
    finish(p,32+n);
}
static void init(){
    ESP_ERROR_CHECK(esp_read_mac(uid+10,ESP_MAC_WIFI_STA));uuid(boot);
    uart_config_t cfg{};cfg.baud_rate=2000000;cfg.data_bits=UART_DATA_8_BITS;
    cfg.stop_bits=UART_STOP_BITS_1;cfg.parity=UART_PARITY_DISABLE;cfg.flow_ctrl=UART_HW_FLOWCTRL_DISABLE;cfg.source_clk=UART_SCLK_DEFAULT;
    ESP_ERROR_CHECK(uart_driver_install(UART_NUM_0,512,4096,0,nullptr,0));
    ESP_ERROR_CHECK(uart_param_config(UART_NUM_0,&cfg));
    ESP_ERROR_CHECK(uart_set_pin(UART_NUM_0,16,-1,-1,-1));
    uart_write_bytes(UART_NUM_0,"",1);
    freeq=xQueueCreate(cap,sizeof(Packet*));outq=xQueueCreate(cap,sizeof(Packet*));
    if(!freeq||!outq)abort();
    for(auto &x:pool){Packet*p=&x;xQueueSend(freeq,&p,0);}
    if(xTaskCreate(writer,"pc006",3072,nullptr,2,nullptr)!=pdPASS)abort();
    status(3);
}
}
