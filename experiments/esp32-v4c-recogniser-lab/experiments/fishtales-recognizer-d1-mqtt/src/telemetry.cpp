#include <Arduino.h>
#include <WiFi.h>
#include <atomic>
#include <cstdarg>
#include "mqtt_client.h"
#include "telemetry.h"
#include "../../v4c-mqtt/src/mqtt_config.h"

namespace {
constexpr int ActivityLedPin = 2;
constexpr int ActivityLedOn = HIGH;
constexpr int ActivityLedOff = LOW;
constexpr uint32_t ActivityLedMs = 80;

struct Message {
    bool event;
    char payload[256];
};

QueueHandle_t messages;
std::atomic<bool> connected{false};
std::atomic<unsigned> connections{0};
std::atomic<unsigned> dropped{0};

void onMqttEvent(void *, esp_event_base_t, int32_t event, void *) {
    if (event == MQTT_EVENT_CONNECTED) {
        ++connections;
        connected = true;
    }
    if (event == MQTT_EVENT_DISCONNECTED) connected = false;
}

void transmit(void *) {
    digitalWrite(ActivityLedPin, ActivityLedOff);
    pinMode(ActivityLedPin, OUTPUT);
    WiFi.persistent(false);
    WiFi.mode(WIFI_STA);
    WiFi.setAutoReconnect(true);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    esp_mqtt_client_config_t config{};
    config.uri = MQTT_URI;
    config.username = MQTT_USERNAME[0] ? MQTT_USERNAME : nullptr;
    config.password = MQTT_PASSWORD[0] ? MQTT_PASSWORD : nullptr;
    config.network_timeout_ms = 1000;
    auto client = esp_mqtt_client_init(&config);
    if (!client || esp_mqtt_client_register_event(client, MQTT_EVENT_ANY, onMqttEvent, nullptr) != ESP_OK ||
        esp_mqtt_client_start(client) != ESP_OK) {
        Serial.println("D1 MQTT client startup failed");
        if (client) esp_mqtt_client_destroy(client);
        vTaskDelete(nullptr);
        return;
    }
    Message message;
    Message latestStatus{};
    unsigned announcedConnection = 0;
    unsigned reportedConnection = 0;
    bool statusPending = false;
    bool ledLit = false;
    uint32_t lastSendMs = 0;
    auto publish = [&](const Message &item) {
        const char *topic = item.event ? "pinball/fishtales/d1/events" : "pinball/fishtales/d1/status";
        if (esp_mqtt_client_publish(client, topic, item.payload, 0, item.event ? 1 : 0, 0) < 0) {
            ++dropped;
            return false;
        }
        digitalWrite(ActivityLedPin, ActivityLedOn);
        lastSendMs = millis();
        ledLit = true;
        return true;
    };
    const Message online{false, "{\"state\":\"online\",\"source\":\"d1_clone\"}"};
    while (true) {
        const uint32_t sinceSend = millis() - lastSendMs;
        if (ledLit && sinceSend >= ActivityLedMs) {
            digitalWrite(ActivityLedPin, ActivityLedOff);
            ledLit = false;
        }
        // Poll the connection state even when capture has stopped and the queue is empty.
        const TickType_t wait = pdMS_TO_TICKS(ledLit ? ActivityLedMs - sinceSend : 100) + 1;
        const bool received = xQueueReceive(messages, &message, wait) == pdTRUE;
        if (received && !message.event) {
            latestStatus = message;
            statusPending = true;
        }
        if (!connected) {
            if (received && message.event) ++dropped;
            continue;
        }
        const unsigned connection = connections.load();
        if (announcedConnection != connection && publish(online))
            announcedConnection = connection;
        if (latestStatus.payload[0] && (statusPending || reportedConnection != connection) && publish(latestStatus)) {
            statusPending = false;
            reportedConnection = connection;
        }
        if (received && message.event) publish(message);
    }
}
}

bool startTelemetry() {
    messages = xQueueCreate(16, sizeof(Message));
    return messages && xTaskCreatePinnedToCore(transmit, "d1-mqtt", 6144, nullptr, 1, nullptr, 0) == pdPASS;
}

bool telemetryConnected() {
    return connected.load();
}

void queueTelemetry(bool event, const char *format, ...) {
    Message message{};
    message.event = event;
    va_list args;
    va_start(args, format);
    const int length = vsnprintf(message.payload, sizeof(message.payload), format, args);
    va_end(args);
    if (length < 0 || length >= static_cast<int>(sizeof(message.payload)) ||
        xQueueSend(messages, &message, 0) != pdTRUE)
        ++dropped;
}
