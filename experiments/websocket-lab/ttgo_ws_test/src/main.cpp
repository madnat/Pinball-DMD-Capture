#include <Arduino.h>
#include <WiFi.h>
#include <atomic>
#include "esp_websocket_client.h"
#include "dmd_ws_local.h"
#include "dmd_ws_protocol.h"
#include "pattern.h"
#ifndef DMD_WS_WIFI_SSID
#define DMD_WS_WIFI_SSID "YOUR_WIFI_SSID"
#endif
#ifndef DMD_WS_URL
#define DMD_WS_URL "ws://192.0.2.1:8765/dmd"
#endif
static std::atomic<uint32_t> connection{0};
static std::atomic<bool> connected{false};
static uint8_t pixels[4096],packet[dmd_ws::frameBytes];
static esp_websocket_client_handle_t client;
static void event(void *,esp_event_base_t,int32_t id,void *) {
 if(id==WEBSOCKET_EVENT_CONNECTED){++connection;connected=true;}
 if(id==WEBSOCKET_EVENT_DISCONNECTED || id==WEBSOCKET_EVENT_CLOSED)connected=false;
}
static bool send(const uint8_t *p,size_t n) {
 return esp_websocket_client_send_bin(client,reinterpret_cast<const char *>(p),n,pdMS_TO_TICKS(100))==int(n);
}
void setup() {
 Serial.begin(115200);delay(500);
 Serial.println("TTGO standalone WebSocket test; no DMD GPIO/SPI/interrupt setup");
 WiFi.persistent(false);WiFi.mode(WIFI_STA);WiFi.setAutoReconnect(true);WiFi.begin(DMD_WS_WIFI_SSID,DMD_WS_WIFI_PASSWORD);
 esp_websocket_client_config_t cfg={};cfg.uri=DMD_WS_URL;cfg.buffer_size=2048;cfg.task_prio=1;cfg.task_stack=4096;
 client=esp_websocket_client_init(&cfg);
 if(!client || esp_websocket_register_events(client,WEBSOCKET_EVENT_ANY,event,nullptr)!=ESP_OK || esp_websocket_client_start(client)!=ESP_OK){Serial.println("FATAL websocket init");while(true)delay(1000);}
 Serial.printf("Receiver %s; generated 128x32 four-shade pattern at target 30 fps\n",DMD_WS_URL);
}
void loop() {
 static uint32_t generation=0,frame=0,sent=0,errors=0,lastFrame=0,lastReport=0;
 uint32_t now=millis();
 if(connected && generation!=connection.load()) {
  uint8_t dimensions[dmd_ws::dimensionsBytes];dmd_ws::dimensions(dimensions);
  if(send(dimensions,sizeof(dimensions))){generation=connection.load();Serial.printf("WS READY generation=%lu IP=%s\n",(unsigned long)generation,WiFi.localIP().toString().c_str());}
  else ++errors;
 }
 if(connected && generation==connection.load() && now-lastFrame>=33){
  lastFrame=now;pattern(pixels,frame);dmd_ws::gray2(packet,pixels,now);
  if(send(packet,sizeof(packet))){++frame;++sent;}else ++errors;
 }
 if(now-lastReport>=5000){lastReport=now;Serial.printf("TEST wifi=%u connected=%u generation=%lu frame=%lu sent=%lu errors=%lu heap=%u\n",WiFi.status()==WL_CONNECTED,unsigned(connected.load()),(unsigned long)generation,(unsigned long)frame,(unsigned long)sent,(unsigned long)errors,ESP.getFreeHeap());}
 delay(1);
}
