#include <Arduino.h>
#include <WiFi.h>
#include <cstring>
#include "freertos/event_groups.h"
#include "mqtt_client.h"
#include "mqtt_snapshot.h"

#if __has_include("mqtt_config.h")
#include "mqtt_config.h"
#else
#include "mqtt_config.example.h"
#endif

namespace {
constexpr EventBits_t Connected = BIT0;
constexpr EventBits_t Acknowledged = BIT1;
constexpr EventBits_t Failed = BIT2;

void onMqttEvent(void *context, esp_event_base_t, int32_t event, void *) {
    const auto events = static_cast<EventGroupHandle_t>(context);
    switch (event) {
        case MQTT_EVENT_CONNECTED: xEventGroupSetBits(events, Connected); break;
        case MQTT_EVENT_PUBLISHED: xEventGroupSetBits(events, Acknowledged); break;
        case MQTT_EVENT_ERROR:
        case MQTT_EVENT_DISCONNECTED: xEventGroupSetBits(events, Failed); break;
        default: break;
    }
}

void putU32(uint8_t *out, uint32_t value) {
    for (int byte = 0; byte < 4; ++byte)
        out[byte] = static_cast<uint8_t>(value >> (24 - 8 * byte));
}

bool publish(const DmdSnapshot &snapshot, bool streamPassed) {
    const auto events = xEventGroupCreate();
    if (!events) return false;

    esp_mqtt_client_config_t config = {};
    config.uri = MQTT_URI;
    config.username = MQTT_USERNAME[0] ? MQTT_USERNAME : nullptr;
    config.password = MQTT_PASSWORD[0] ? MQTT_PASSWORD : nullptr;
    config.disable_auto_reconnect = true;
    config.network_timeout_ms = 5000;

    bool acknowledged = false;
    const auto client = esp_mqtt_client_init(&config);
    if (client &&
        esp_mqtt_client_register_event(client, MQTT_EVENT_ANY, onMqttEvent, events) == ESP_OK &&
        esp_mqtt_client_start(client) == ESP_OK) {
        const auto connected = xEventGroupWaitBits(events, Connected | Failed, pdFALSE,
                                                  pdFALSE, pdMS_TO_TICKS(7000));
        if ((connected & Connected) && !(connected & Failed)) {
            uint8_t payload[16 + sizeof(snapshot.pixels)] = {'D', 'M', 'D',
                static_cast<uint8_t>(streamPassed)};
            putU32(payload + 4, snapshot.sequence);
            putU32(payload + 8, snapshot.elapsedUs);
            putU32(payload + 12, snapshot.crc);
            memcpy(payload + 16, snapshot.pixels, sizeof(snapshot.pixels));
            if (esp_mqtt_client_enqueue(client, MQTT_TOPIC,
                    reinterpret_cast<const char *>(payload), sizeof(payload), 1, 0, true) > 0) {
                const auto result = xEventGroupWaitBits(events, Acknowledged | Failed,
                    pdFALSE, pdFALSE, pdMS_TO_TICKS(7000));
                acknowledged = (result & Acknowledged) != 0;
            }
        }
    }
    if (client) esp_mqtt_client_destroy(client);
    vEventGroupDelete(events);
    return acknowledged;
}
} // namespace

void publishDmdSnapshot(const DmdSnapshot &snapshot, bool streamPassed) {
    if (!WIFI_SSID[0]) {
        Serial.println("MQTT: configure mqtt_config.h to publish");
        return;
    }

    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    const uint32_t start = millis();
    while (WiFi.status() != WL_CONNECTED && uint32_t(millis() - start) < 15000)
        delay(100);

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("MQTT: Wi-Fi connection timed out");
    } else {
        const bool acknowledged = publish(snapshot, streamPassed);
        Serial.printf("MQTT: %s frame=%lu crc=%08lX streamPass=%d\n",
            acknowledged ? "broker acknowledged" : "broker acknowledgment missing",
            static_cast<unsigned long>(snapshot.sequence),
            static_cast<unsigned long>(snapshot.crc), streamPassed);
    }
    WiFi.mode(WIFI_OFF);
}
