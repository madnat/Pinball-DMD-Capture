#include <Arduino.h>
#include <WiFi.h>
#include <atomic>
#include <cstring>
#include "freertos/event_groups.h"
#include "mqtt_client.h"
#include "mqtt_snapshot.h"

#if __has_include("mqtt_config.h")
#include "mqtt_config.h"
#elif __has_include("../../v4c-mqtt/src/mqtt_config.h")
#include "../../v4c-mqtt/src/mqtt_config.h"
#else
#include "mqtt_config.example.h"
#endif

namespace {
constexpr char LiveTopic[] = "pinball/dmd/live/v1";
constexpr EventBits_t Connected = BIT0;
static EventGroupHandle_t connection;
static esp_mqtt_client_handle_t client;
static std::atomic<uint32_t> submitted{0}, skipped{0}, sendErrors{0}, lastSequence{0};

void onMqttEvent(void *, esp_event_base_t, int32_t event, void *) {
    if (event == MQTT_EVENT_CONNECTED)
        xEventGroupSetBits(connection, Connected);
    else if (event == MQTT_EVENT_DISCONNECTED)
        xEventGroupClearBits(connection, Connected);
}

void putU32(uint8_t *out, uint32_t value) {
    for (int byte = 0; byte < 4; ++byte)
        out[byte] = static_cast<uint8_t>(value >> (24 - 8 * byte));
}

void sendFrames(void *context) {
    const auto queue = static_cast<QueueHandle_t>(context);
    DmdSnapshot snapshot;
    uint32_t previous = 0;
    while (xQueueReceive(queue, &snapshot, portMAX_DELAY) == pdTRUE) {
        skipped += snapshot.sequence - previous - 1;
        previous = snapshot.sequence;
        uint8_t payload[16 + sizeof(snapshot.pixels)] = {'D', 'M', 'D', 0};
        putU32(payload + 4, snapshot.sequence);
        putU32(payload + 8, snapshot.elapsedUs);
        putU32(payload + 12, snapshot.crc);
        memcpy(payload + 16, snapshot.pixels, sizeof(snapshot.pixels));
        if ((xEventGroupGetBits(connection) & Connected) &&
            esp_mqtt_client_publish(client, LiveTopic,
                reinterpret_cast<const char *>(payload), sizeof(payload), 0, 0) == 0) {
            ++submitted;
        } else {
            ++sendErrors;
        }
        lastSequence = previous;
    }
    vTaskDelete(nullptr);
}
} // namespace

bool startDmdStream(QueueHandle_t snapshots) {
    Serial.printf("Diagnostic mode=%d (0=radio off, 1=Wi-Fi idle, 2=stream)\n", DMD_DIAG_MODE);
    if (DMD_DIAG_MODE == 0) return true;
    if (!WIFI_SSID[0]) {
        Serial.println("Live MQTT: Wi-Fi credentials are required");
        return false;
    }
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    if (!WiFi.setSleep(false)) {
        Serial.println("Diagnostic: could not disable Wi-Fi modem sleep");
        return false;
    }
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    const uint32_t start = millis();
    while (WiFi.status() != WL_CONNECTED && uint32_t(millis() - start) < 15000)
        delay(100);
    if (WiFi.status() != WL_CONNECTED || WiFi.getSleep() != WIFI_PS_NONE) return false;
    Serial.println("Diagnostic: Wi-Fi modem sleep disabled");

    if (DMD_DIAG_MODE == 1) return true;

    connection = xEventGroupCreate();
    if (!connection) return false;
    esp_mqtt_client_config_t config = {};
    config.uri = MQTT_URI;
    config.username = MQTT_USERNAME[0] ? MQTT_USERNAME : nullptr;
    config.password = MQTT_PASSWORD[0] ? MQTT_PASSWORD : nullptr;
    config.network_timeout_ms = 1000;
    client = esp_mqtt_client_init(&config);
    if (!client ||
        esp_mqtt_client_register_event(client, MQTT_EVENT_ANY, onMqttEvent, nullptr) != ESP_OK ||
        esp_mqtt_client_start(client) != ESP_OK ||
        !(xEventGroupWaitBits(connection, Connected, pdFALSE, pdFALSE, pdMS_TO_TICKS(7000)) &
          Connected))
        return false;

    Serial.println("Live MQTT connected; publishing best-effort on pinball/dmd/live/v1");
    return xTaskCreatePinnedToCore(sendFrames, "dmd-mqtt", 4096, snapshots, 1, nullptr, 0) == pdPASS;
}

void reportDmdStream() {
    Serial.printf("Live MQTT: submitted=%lu overwritten=%lu sendErrors=%lu latestAttempt=%lu\n",
        static_cast<unsigned long>(submitted.load()), static_cast<unsigned long>(skipped.load()),
        static_cast<unsigned long>(sendErrors.load()), static_cast<unsigned long>(lastSequence.load()));
}
