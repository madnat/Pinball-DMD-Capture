#include "network.h"
#include "sdkconfig.h"
#if CONFIG_LAB_WIFI
#include <atomic>
#include <cstdlib>
#include <cstring>
#include <cstdio>
#include "esp_check.h"
#include "esp_event.h"
#include "esp_netif.h"
#include "esp_wifi.h"
#include "nvs_flash.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"
#include "lwip/sockets.h"
#include "lwip/inet.h"

namespace labnet {
struct Packet { uint8_t bytes[524]; }; // C6LB + source sequence + CRC + 512-byte plane
static QueueHandle_t queue;
static std::atomic<bool> connected{false};
static std::atomic<uint32_t> lost{0}, successful{0};
static void event_handler(void *,esp_event_base_t base,int32_t id,void *){
    if(base==WIFI_EVENT&&id==WIFI_EVENT_STA_START)esp_wifi_connect();
    else if(base==WIFI_EVENT&&id==WIFI_EVENT_STA_DISCONNECTED){connected.store(false);esp_wifi_connect();}
    else if(base==IP_EVENT&&id==IP_EVENT_STA_GOT_IP)connected.store(true);
}
static void send_task(void *){
    int fd=socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);
    sockaddr_in target{};target.sin_family=AF_INET;target.sin_port=htons(CONFIG_LAB_UDP_PORT);
    bool address_ok=inet_pton(AF_INET,CONFIG_LAB_UDP_HOST,&target.sin_addr)==1;
    Packet p;
    while(true){
        if(xQueueReceive(queue,&p,portMAX_DELAY)!=pdTRUE)continue;
        if(fd<0||!address_ok||!connected.load()||sendto(fd,p.bytes,sizeof p.bytes,MSG_DONTWAIT,(sockaddr*)&target,sizeof target)!=(int)sizeof p.bytes)++lost;
        else ++successful;
    }
}
void start(){
    queue=xQueueCreate(16,sizeof(Packet));if(!queue)abort();
    // Do not erase NVS on failure; this is a newly flashed lab device.
    ESP_ERROR_CHECK(nvs_flash_init());
    ESP_ERROR_CHECK(esp_netif_init());ESP_ERROR_CHECK(esp_event_loop_create_default());
    if(!esp_netif_create_default_wifi_sta())abort();
    wifi_init_config_t init=WIFI_INIT_CONFIG_DEFAULT();
    ESP_ERROR_CHECK(esp_wifi_init(&init));
    ESP_ERROR_CHECK(esp_event_handler_register(WIFI_EVENT,ESP_EVENT_ANY_ID,event_handler,nullptr));
    ESP_ERROR_CHECK(esp_event_handler_register(IP_EVENT,IP_EVENT_STA_GOT_IP,event_handler,nullptr));
    wifi_config_t wifi{};
    static_assert(sizeof(CONFIG_LAB_WIFI_SSID)<=sizeof(wifi.sta.ssid)+1,"SSID too long");
    static_assert(sizeof(CONFIG_LAB_WIFI_PASSWORD)<=sizeof(wifi.sta.password),"Password too long");
    memcpy(wifi.sta.ssid,CONFIG_LAB_WIFI_SSID,strlen(CONFIG_LAB_WIFI_SSID));
    memcpy(wifi.sta.password,CONFIG_LAB_WIFI_PASSWORD,strlen(CONFIG_LAB_WIFI_PASSWORD));
    ESP_ERROR_CHECK(esp_wifi_set_storage(WIFI_STORAGE_RAM));
    ESP_ERROR_CHECK(esp_wifi_set_mode(WIFI_MODE_STA));ESP_ERROR_CHECK(esp_wifi_set_config(WIFI_IF_STA,&wifi));
    ESP_ERROR_CHECK(esp_wifi_start());ESP_ERROR_CHECK(esp_wifi_set_ps(WIFI_PS_NONE));
    if(xTaskCreate(send_task,"udp_lab",4096,nullptr,4,nullptr)!=pdPASS)abort();
}
void offer(const lab::Plane &p,uint32_t seq){
    Packet out{};
#if CONFIG_LAB_SYNTHETIC
    memcpy(out.bytes,"C6LB",4);
#else
    memcpy(out.bytes,"C6RA",4); // Unvalidated WPC marker candidate
#endif
    lab::put_be32(out.bytes+4,seq);
    lab::put_be32(out.bytes+8,lab::crc32(p.data(),p.size()));memcpy(out.bytes+12,p.data(),p.size());
    if(xQueueSend(queue,&out,0)!=pdTRUE)++lost;
}
uint32_t drops(){return lost.load();}
uint32_t sent(){return successful.load();}
}
#else
namespace labnet {void start(){} void offer(const lab::Plane&,uint32_t){} uint32_t drops(){return 0;} uint32_t sent(){return 0;}}
#endif
