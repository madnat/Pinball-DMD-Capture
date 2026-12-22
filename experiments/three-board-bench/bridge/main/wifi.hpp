#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "lwip/sockets.h"
#include "private.h"
static_assert(sizeof(BENCH_SSID)<=32 && sizeof(BENCH_KEY)>=9 && sizeof(BENCH_KEY)<=64);
#include <atomic>
#include "esp_heap_caps.h"
#include <unistd.h>

struct Slot { unsigned size; unsigned char data[3196]; };
// Keep the original fixed storage, then add slots from internal RAM.
static Slot slots[8];
static constexpr unsigned capacity=24;
static unsigned poolSize=8,waits=0,starved=0;
static std::atomic<unsigned> sendFailures{0},flushed{0},maxSendUs{0};
static QueueHandle_t available, pending;
static std::atomic<unsigned> connected{0},sent{0},drops{0},clients{0},offline{0};
static unsigned peak;
static void publish(unsigned n){
    if(!connected){if(buf[6]==6)offline++;return;}
    Slot *p;
    if(!xQueueReceive(available,&p,0)){
        // A full 2 Mbaud stream adds at most 7 kB in 35 ms. Preserve
        // headroom in the 32 KiB UART ring on repeated stalls.
        ++waits;
        size_t backlog=0;
        uart_get_buffered_data_len(UART_NUM_1,&backlog);
        if(backlog>16384 || !xQueueReceive(available,&p,pdMS_TO_TICKS(35))){
            ++starved;drops++;return;
        }
    }
    if(!connected){
        if(buf[6]==6)offline++;
        xQueueSend(available,&p,0);return;
    }
    p->size=n;
    memcpy(p->data,buf,n);
    if(xQueueSend(pending,&p,0)!=pdTRUE){
        ++starved;drops++;xQueueSend(available,&p,0);return;
    }
    unsigned depth=uxQueueMessagesWaiting(pending);
    if(depth>peak)peak=depth;
}
static void serve(void*){
    int server=socket(AF_INET,SOCK_STREAM,0);
    sockaddr_in addr{};
    addr.sin_family=AF_INET;
    addr.sin_port=htons(6006);
    if(server<0||bind(server,(sockaddr*)&addr,sizeof addr)||listen(server,1))abort();
    for(;;){
        int fd=accept(server,nullptr,nullptr);
        if(fd<0){vTaskDelay(100);continue;}
        timeval timeout{1,0};
        int one=1;
        setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof timeout);
        setsockopt(fd,IPPROTO_TCP,TCP_NODELAY,&one,sizeof one);
        bool syncing=true,ok=true;
        clients++;connected=1;
        while(ok){
            Slot *p;
            if(!xQueueReceive(pending,&p,pdMS_TO_TICKS(250))){
                char c;
                if(recv(fd,&c,1,MSG_DONTWAIT)>=0 || (errno!=EWOULDBLOCK && errno!=EAGAIN))break;
                continue;
            }
            if(p->data[6]==3)syncing=false;
            if(!syncing){
                int64_t begin=esp_timer_get_time();
                unsigned pos=0;
                while(pos<p->size){
                    int written=send(fd,p->data+pos,p->size-pos,0);
                    if(written<0 && errno==EINTR)continue;
                    if(written<=0){ok=false;sendFailures++;drops++;break;}
                    pos+=written;
                }
                unsigned elapsed=unsigned(esp_timer_get_time()-begin);
                if(elapsed>maxSendUs.load())maxSendUs=elapsed;
                if(ok)sent++;
            }else if(p->data[6]==6)offline++;
            xQueueSend(available,&p,0);
        }
        connected=0;
        close(fd);
        Slot *p;
        while(xQueueReceive(pending,&p,0)){flushed++;drops++;xQueueSend(available,&p,0);}
    }
}
static void start_wifi(){
    available=xQueueCreate(capacity,sizeof(Slot*));pending=xQueueCreate(capacity,sizeof(Slot*));
    if(!available||!pending)abort();
    for(auto &slot:slots){Slot *p=&slot;xQueueSend(available,&p,0);}
    ESP_ERROR_CHECK(esp_netif_init());
    ESP_ERROR_CHECK(esp_event_loop_create_default());
    esp_netif_create_default_wifi_ap();
    wifi_init_config_t init=WIFI_INIT_CONFIG_DEFAULT();
    init.nvs_enable=0;
    ESP_ERROR_CHECK(esp_wifi_init(&init));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    wifi_config_t config{};
    strcpy((char*)config.ap.ssid,BENCH_SSID);
    strcpy((char*)config.ap.password,BENCH_KEY);
    config.ap.channel=6;config.ap.max_connection=1;
    config.ap.authmode=WIFI_AUTH_WPA2_PSK;
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_AP));
    ESP_ERROR_CHECK(esp_wifi_set_config(WIFI_IF_AP,&config));
    ESP_ERROR_CHECK(esp_wifi_start());
    // Reserve space for the UART driver, tasks, Wi-Fi and TCP buffers.
    while(poolSize<capacity && heap_caps_get_free_size(MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT)>96*1024){
        Slot *p=static_cast<Slot*>(heap_caps_malloc(sizeof(Slot),MALLOC_CAP_INTERNAL|MALLOC_CAP_8BIT));
        if(!p)break;
        xQueueSend(available,&p,0);++poolSize;
    }
    if(xTaskCreatePinnedToCore(serve,"forward",4096,nullptr,5,nullptr,0)!=pdPASS)abort();
}
