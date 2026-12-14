#pragma once
#include <atomic>
#include <WiFi.h>
#include "esp_timer.h"
#include "esp_system.h"
#include "esp_websocket_client.h"
#include "dmd_ws_protocol.h"
#include "stream_gate.h"

#if __has_include("dmd_ws_local.h")
#include "dmd_ws_local.h"
#endif
#ifndef DMD_WS_CLIENT_ENABLED
#define DMD_WS_CLIENT_ENABLED 1
#endif
#ifndef DMD_WS_WIFI_SSID
#define DMD_WS_WIFI_SSID "YOUR_WIFI_SSID"
#endif
#ifndef DMD_WS_URL
#define DMD_WS_URL "ws://192.0.2.1:8765/dmd"
#endif
#ifdef DMD_WS_WIFI_PASSWORD
static constexpr bool wsConfigured = true;
#else
static constexpr bool wsConfigured = false;
#define DMD_WS_WIFI_PASSWORD ""
#endif

static constexpr unsigned wsQueueDepth = 2;
static constexpr uint64_t wsMaxAgeUs = 150000;
struct WsFrame {
    uint64_t acquiredUs;
    uint32_t connection;
    uint8_t bytes[dmd_ws::frameBytes];
};

static QueueHandle_t wsQueue;
static std::atomic<uint32_t> wsReady{0}, wsOfflineDrops{0}, wsQueueDrops{0};

#ifdef DMD_WS_STOP_DIAG
static std::atomic<const char *> wsStopReason{nullptr};
static uint32_t wsStopTransaction, wsStopHandoverCycles, wsStopCyclesPerUs;
static bool wsStopCallbackSeen;

static void wsReportCaptureStop(const char *reason, uint32_t transaction,
                                uint32_t elapsedCycles, uint32_t cyclesPerUs,
                                bool callbackSeen) {
    wsStopTransaction = transaction;
    wsStopHandoverCycles = elapsedCycles;
    wsStopCyclesPerUs = cyclesPerUs;
    wsStopCallbackSeen = callbackSeen;
    wsStopReason.store(reason, std::memory_order_release);
}
#endif

#ifdef DMD_WS_PHASE_DIAG
enum class WsPhase : unsigned { WifiOnly, Connecting, Idle, Streaming, Count };
static std::atomic<WsPhase> wsPhase{WsPhase::WifiOnly};
static std::atomic<uint32_t> wsPhaseMax[unsigned(WsPhase::Count)]{};
static std::atomic<bool> wsFramesEnabled{false};
static const char *wsPhaseName(WsPhase phase) {
    switch (phase) {
        case WsPhase::WifiOnly: return "WIFI_ONLY";
        case WsPhase::Connecting: return "CONNECTING";
        case WsPhase::Idle: return "CONNECTED_IDLE";
        case WsPhase::Streaming: return "STREAMING";
        default: return "UNKNOWN";
    }
}
static bool wsCaptureActive();
#endif

static StreamGate wsStreamGate, wsCaptureGate;
static std::atomic<bool> wsNetworkRequested{false}, wsConnectRequested{false}, wsTransmitRequested{false};
static std::atomic<unsigned> wsCaptureStable{0};
static std::atomic<uint32_t> wsGateCount{0}, wsGateSuppressed{0};
static void wsOffer(const uint8_t *pixels, uint32_t capturedUs, uint32_t epoch,
                    const uint8_t *packedPlanes = nullptr) {
#ifdef DMD_WS_PHASE_DIAG
    if (!wsFramesEnabled.load()) return;
#endif
    wsCaptureGate.offer(epoch, 1);
    wsCaptureStable.store(wsCaptureGate.count);
    const uint32_t connection = wsReady.load();
    const bool gateOpen = wsStreamGate.offer(epoch, connection);
    wsGateCount.store(wsStreamGate.count);
    if (!gateOpen || !wsTransmitRequested.load()) { ++wsGateSuppressed; return; }
    if (!connection) {
        ++wsOfflineDrops;
        return;
    }
    WsFrame frame;
    frame.connection = connection;
    frame.acquiredUs = dmd_ws::acquisitionTime(esp_timer_get_time(), capturedUs);
    const uint32_t timestampMs = uint32_t(frame.acquiredUs / 1000);
    if (packedPlanes) {
        dmd_ws::frameHeader(frame.bytes, timestampMs);
        memcpy(frame.bytes + dmd_ws::frameHeaderBytes, packedPlanes, 2 * dmd_ws::planeBytes);
    } else {
        dmd_ws::gray2(frame.bytes, pixels, timestampMs);
    }
    if (xQueueSend(wsQueue, &frame, 0) != pdTRUE) ++wsQueueDrops;
}

enum class WsLink { Connecting, Connected, Closed };
static std::atomic<WsLink> wsLink{WsLink::Closed};

#ifdef DMD_BOOT_LOG
static std::atomic<bool> wsAssociatedOnce{false};
#endif
#ifdef DMD_WS_LINK_WATCHDOG
static constexpr uint32_t wsReconnectDelayMs = 500;
static constexpr uint32_t wsAssociationGraceMs = 15000;
static constexpr uint32_t wsOfflineLimitMs = 3000;

#ifdef DMD_CAPTURE_WATCHDOG
static std::atomic<bool> captureRecoveryInProgress{false};
static std::atomic<uint32_t> wsCaptureRetries{0};
#endif

static void wsWatchdogTask(void *) {
    const uint32_t started = millis();
    uint32_t offlineSince = started;
    bool tracking = false;
    for (;;) {
        const uint32_t now = millis();
        if (wsReady.load()
#ifdef DMD_CAPTURE_WATCHDOG
            || captureRecoveryInProgress.load()
#endif
        ) {
            tracking = false;
        } else if (tracking) {
            if (now - offlineSince >= wsOfflineLimitMs) {
                bootlog::record(BootEvent::WatchdogRestart, now - offlineSince);
                Serial.println("WS WATCHDOG restarting after 3000 ms without a ready WebSocket");
                esp_restart();
            }
        } else if (wsAssociatedOnce.load() || now - started >= wsAssociationGraceMs) {
            offlineSince = now;
            tracking = true;
        }
        vTaskDelay(pdMS_TO_TICKS(100));
    }
}
#else
static constexpr uint32_t wsReconnectDelayMs = 2000;
#endif

static void wsEvent(void *, esp_event_base_t, int32_t event, void *) {
    if (event == WEBSOCKET_EVENT_CONNECTED) wsLink.store(WsLink::Connected);
    if (event == WEBSOCKET_EVENT_DISCONNECTED || event == WEBSOCKET_EVENT_CLOSED) {
#ifdef DMD_BOOT_LOG
        if (wsReady.load()) bootlog::record(BootEvent::WebSocketLost);
#endif
        wsReady.store(0);
        wsLink.store(WsLink::Closed);
    }
}

static bool wsSend(esp_websocket_client_handle_t client, const uint8_t *data, int length) {
#ifdef DMD_WS_WRITE_TIMEOUT_MS
    const uint32_t start = millis();
    const int written = esp_websocket_client_send_bin(
        client, reinterpret_cast<const char *>(data), length,
        pdMS_TO_TICKS(DMD_WS_WRITE_TIMEOUT_MS));
    const uint32_t elapsed = millis() - start;
    if (written != length || elapsed >= 100) {
        Serial.printf("WS WRITE bytes=%d expected=%d elapsedMs=%u wifi=%u\n",
                      written, length, unsigned(elapsed),
                      unsigned(WiFi.status() == WL_CONNECTED));
    }
    return written == length;
#else
    return esp_websocket_client_send_bin(client, reinterpret_cast<const char *>(data), length,
                                         pdMS_TO_TICKS(100)) == length;
#endif
}

static void wsTask(void *) {
#ifdef DMD_WS_PHASE_DIAG
    bool clientRequested = false;
    uint32_t phaseStableSince = 0;
    auto phaseChange = [&](WsPhase phase) {
        const auto previous = wsPhase.exchange(phase);
        if (previous != phase)
            Serial.printf("WS PHASE us=%lu phase=%s\n", (unsigned long)micros(), wsPhaseName(phase));
        phaseStableSince = 0;
    };
#endif
    static WsFrame frame;
    bool gateReported = false;
    uint8_t dimensions[dmd_ws::dimensionsBytes];
    dmd_ws::dimensions(dimensions);
    esp_websocket_client_config_t config{};
    config.uri = DMD_WS_URL;
    config.disable_auto_reconnect = true;
    config.buffer_size = 2048;
    config.task_prio = 1;
    config.task_stack = 4096;
#ifdef DMD_WS_LINK_WATCHDOG
    config.ping_interval_sec = 1;
    config.pingpong_timeout_sec = 2;
#endif

#ifdef DMD_POWER_COMPARE
    // Select once while J603 is off. All modes retain the same image/tasks/queues.
    char compareMode = 0;
    Serial.println("POWER_COMPARE SELECT: A=radio off B=wifi only C=connected idle");
    while (!compareMode) {
        if (Serial.available()) {
            const char command = Serial.read();
#ifdef DMD_DISCARD_COMPARE
            const auto chosen=discard_compare::variant(command);
            if(chosen!=discard_compare::Variant::Unselected) {
                discardSelected.store(chosen);
                compareMode='C';
                Serial.printf("DISCARD_COMPARE variant=%s command=%c\n",discard_compare::name(chosen),command);
            }
#else
            if (command == 'A' || command == 'B' || command == 'C') compareMode = command;
#endif
        }
        vTaskDelay(1);
    }
    const bool radioEnabled = compareMode != 'A';
    clientRequested = compareMode == 'C';
    if (!radioEnabled) WiFi.mode(WIFI_OFF);
    Serial.printf("POWER_COMPARE selected=%c radio=%s client=%s frames=DISABLED wifiMode=%u\n",
                  compareMode, radioEnabled ? "ON" : "OFF",
                  clientRequested ? "CONNECTED_IDLE" : "DISABLED", unsigned(WiFi.getMode()));
#else
#ifdef DMD_WS_WIFI_AT_BOOT
    const bool radioEnabledAtBoot = true;
    wsNetworkRequested.store(true);
#ifdef DMD_WS_BEFORE_CAPTURE
    wsConnectRequested.store(true);
    wsTransmitRequested.store(true); // The existing valid-frame settling gate still controls image sends.
#endif
#else
    const bool radioEnabledAtBoot = false;
#endif
    bool radioEnabled = radioEnabledAtBoot;
#endif
    if (radioEnabled && wsConfigured) {
#ifdef DMD_BOOT_LOG
        bootlog::record(BootEvent::WifiBegin);
#ifdef DMD_BOOT_UPLOAD
        bootlog::checkpoint();
#endif
#endif
        WiFi.persistent(false);
        WiFi.mode(WIFI_STA);
        WiFi.setAutoReconnect(true);
        WiFi.begin(DMD_WS_WIFI_SSID, DMD_WS_WIFI_PASSWORD);
    } else if (radioEnabled) {
        Serial.println("WS CONFIG missing DMD_WS_WIFI_PASSWORD; sender offline");
    }

    esp_websocket_client_handle_t client = nullptr;
    uint32_t attempts = 0, connections = 0, sent = 0, staleDrops = 0;
    uint32_t sendDrops = 0, dimensionErrors = 0, startErrors = 0;
#ifdef DMD_WS_STOP_DIAG
    uint32_t statusConnection = 0;
    const char *reportedStop = nullptr;
#endif
    uint32_t lastAttempt = millis() - wsReconnectDelayMs, lastWifi = millis(), lastReport = millis();
    for (;;) {
        const uint32_t now = millis();
        if (Serial.available()) {
            const char command = Serial.read();
#ifdef DMD_BOOT_LOG
            if (command == 'l') {
                bootlog::print();
                continue;
            }
#endif
            bool accepted = false;
            if (command == 'w' && !wsNetworkRequested.load() && wsCaptureStable.load() >= 8) {
                wsNetworkRequested.store(true); accepted = true;
            } else if (command == 'c' && WiFi.status() == WL_CONNECTED && !wsConnectRequested.load()) {
                wsConnectRequested.store(true); accepted = true;
            } else if (command == 's' && wsReady.load() && !wsTransmitRequested.load()) {
                wsTransmitRequested.store(true); accepted = true;
            }
            if (command != '\r' && command != '\n')
                Serial.printf("WS CONTROL command=%c accepted=%u us=%lu\n",command,unsigned(accepted),(unsigned long)micros());
        }
        if (!radioEnabled && wsNetworkRequested.load() && wsConfigured) {
#ifdef DMD_BOOT_LOG
            bootlog::record(BootEvent::WifiBegin);
#endif
            Serial.printf("WS RADIO_ENABLE us=%lu trigger=host_after_off_baseline\n", (unsigned long)micros());
            WiFi.persistent(false);
            WiFi.mode(WIFI_STA);
            WiFi.setAutoReconnect(true);
            WiFi.begin(DMD_WS_WIFI_SSID, DMD_WS_WIFI_PASSWORD);
            radioEnabled = true;
        }
        const bool wifi = radioEnabled && wsConfigured && WiFi.status() == WL_CONNECTED;
#ifdef DMD_BOOT_LOG
        if (wifi && !wsAssociatedOnce.load()) {
            bootlog::record(BootEvent::WifiHasIp, WiFi.channel());
            wsAssociatedOnce.store(true);
        }
#endif
#ifdef DMD_WS_PHASE_DIAG
        const auto phase = wsPhase.load();
        const bool active = wifi && wsCaptureActive();
        if (active && (phase == WsPhase::WifiOnly || (phase == WsPhase::Idle && wsReady.load()))) {
            if (!phaseStableSince) phaseStableSince = now;
        } else {
            phaseStableSince = 0;
        }
        if (Serial.available()) {
            const int cmd = Serial.read();
            const bool stable = phaseStableSince && now - phaseStableSince >= 10000;
#ifndef DMD_POWER_COMPARE
            if (cmd == 'c' && phase == WsPhase::WifiOnly && stable) {
                clientRequested = true;
                phaseChange(WsPhase::Connecting);
            } else if (cmd == 's' && phase == WsPhase::Idle && stable) {
                phaseChange(WsPhase::Streaming);
                wsFramesEnabled.store(true);
            } else if (cmd == 'c' || cmd == 's') {
                Serial.printf("WS COMMAND rejected cmd=%c phase=%s; need 10 s active in the required phase\n",
                              cmd, wsPhaseName(phase));
            }
#else
            (void)cmd; (void)stable; // Selection is immutable; image sends remain disabled.
#endif
        }
#endif
        if (client && (!wifi || wsLink.load() == WsLink::Closed ||
                       (!wsReady.load() && now - lastAttempt >= 12000))) {
#ifdef DMD_WS_PHASE_DIAG
            wsFramesEnabled.store(false);
            phaseChange(WsPhase::Connecting);
#endif
            wsReady.store(0);
            esp_websocket_client_stop(client);
            esp_websocket_client_destroy(client);
            client = nullptr;
            while (xQueueReceive(wsQueue, &frame, 0) == pdTRUE) ++staleDrops;
            lastAttempt = millis();
        }
        if (radioEnabled && !wifi && wsConfigured && now - lastWifi >= 5000) {
            lastWifi = now;
            WiFi.reconnect();
        }
        if (DMD_WS_CLIENT_ENABLED && wsConnectRequested.load() && wifi && !client && uint32_t(millis() - lastAttempt) >= wsReconnectDelayMs
#ifdef DMD_WS_PHASE_DIAG
            && clientRequested
#ifndef DMD_POWER_COMPARE
            && wsCaptureActive()
#endif
#endif
        ) {
            lastAttempt = millis();
            ++attempts;
#ifdef DMD_BOOT_LOG
            bootlog::record(BootEvent::WebSocketAttempt, attempts);
#ifdef DMD_BOOT_UPLOAD
            if (attempts == 1) bootlog::checkpoint();
#endif
#endif
            wsLink.store(WsLink::Connecting);
            client = esp_websocket_client_init(&config);
            if (!client ||
                esp_websocket_register_events(client, WEBSOCKET_EVENT_ANY, wsEvent, nullptr) != ESP_OK ||
                esp_websocket_client_start(client) != ESP_OK) {
                ++startErrors;
                if (client) esp_websocket_client_destroy(client);
                client = nullptr;
                wsLink.store(WsLink::Closed);
            }
        }
#ifdef DMD_BOOT_UPLOAD
        static uint32_t uploaded = 0;
        auto sendHistory = [&]() {
            static bootlog::History packet;
            const uint32_t version = bootlog::snapshot(packet);
            if (!wsSend(client, reinterpret_cast<uint8_t *>(&packet), sizeof(packet))) return false;
            uploaded = version;
            return true;
        };
#endif
        if (client && wsLink.load() == WsLink::Connected && !wsReady.load()) {
            if (wsSend(client, dimensions, sizeof(dimensions)) && wsLink.load() == WsLink::Connected) {
#ifdef DMD_BOOT_LOG
                bootlog::record(BootEvent::WebSocketReady, connections + 1);
#endif
#ifdef DMD_BOOT_UPLOAD
                // First association precedes the capture gate. Never write NVS
                // on a reconnect during active acquisition.
                if (!connections) bootlog::checkpoint();
                if (!sendHistory() || wsLink.load() != WsLink::Connected) {
                    wsLink.store(WsLink::Closed);
                    continue;
                }
#endif
                wsReady.store(++connections);
#ifdef DMD_WS_PHASE_DIAG
                phaseChange(WsPhase::Idle);
#endif
            } else {
                ++dimensionErrors;
                wsLink.store(WsLink::Closed);
            }
        }
        const uint32_t ready = wsReady.load();
#ifdef DMD_BOOT_UPLOAD
        if (ready && client && uploaded != bootlog::revision.load() && !sendHistory()) {
            wsReady.store(0);
            wsLink.store(WsLink::Closed);
            continue;
        }
#endif
#ifdef DMD_WS_STOP_DIAG
        const char *stop = wsStopReason.load(std::memory_order_acquire);
        if (client && ready && (ready != statusConnection || stop != reportedStop)) {
            char status[256];
            const int length = snprintf(status, sizeof(status),
                "D1 STATUS capture=%s reason=%s sent=%lu send_drops=%lu reset_reason=%d "
                "transaction=%lu handover_cycles=%lu cycles_per_us=%lu callback_seen=%u"
#ifdef DMD_CAPTURE_WATCHDOG
                " capture_retries=%lu"
#endif
                ,
                stop ? "stopped" : "no_terminal_error", stop ? stop : "-",
                (unsigned long)sent, (unsigned long)sendDrops, int(esp_reset_reason()),
                (unsigned long)(stop ? wsStopTransaction : 0),
                (unsigned long)(stop ? wsStopHandoverCycles : 0),
                (unsigned long)(stop ? wsStopCyclesPerUs : 0),
                unsigned(stop && wsStopCallbackSeen)
#ifdef DMD_CAPTURE_WATCHDOG
                , (unsigned long)wsCaptureRetries.load()
#endif
                );
            if (length > 0 && size_t(length) < sizeof(status) &&
                esp_websocket_client_send_text(client, status, length, pdMS_TO_TICKS(100)) == length) {
                statusConnection = ready;
                reportedStop = stop;
            } else {
                wsReady.store(0);
                wsLink.store(WsLink::Closed);
                continue;
            }
        }
#endif
        const bool gateOpen = wsTransmitRequested.load() && wsGateCount.load() >= StreamGate::required;
        if (gateOpen != gateReported) {
            gateReported = gateOpen;
            Serial.printf("WS STAGE state=%s acceptedGray=%lu threshold=%u suppressed=%lu\n",
                gateOpen ? "STREAMING" : "SETTLING", (unsigned long)wsGateCount.load(),
                StreamGate::required, (unsigned long)wsGateSuppressed.load());
        }
        if (ready
#ifdef DMD_WS_PHASE_DIAG
            && wsFramesEnabled.load()
#endif
            && xQueueReceive(wsQueue, &frame, 0) == pdTRUE) {
            if (frame.connection != ready || esp_timer_get_time() - frame.acquiredUs > wsMaxAgeUs) {
                ++staleDrops;
            } else if (!wsSend(client, frame.bytes, sizeof(frame.bytes))) {
                ++sendDrops;
#ifdef DMD_BOOT_LOG
                bootlog::record(BootEvent::WebSocketLost, sendDrops);
#endif
                wsReady.store(0);
                wsLink.store(WsLink::Closed);
            } else {
                ++sent;
            }
        }
        if (uint32_t(millis() - lastReport) >= 5000) {
            lastReport = millis();
            Serial.printf("WS STATUS wifi=%u ready=%u attempts=%lu connections=%lu reconnects=%lu sent=%lu "
                          "offlineDrops=%lu queueDrops=%lu staleDrops=%lu sendDrops=%lu dimensionErrors=%lu startErrors=%lu\n",
                          unsigned(wifi), unsigned(wsReady.load() != 0), (unsigned long)attempts,
                          (unsigned long)connections, (unsigned long)(connections ? connections - 1 : 0),
                          (unsigned long)sent, (unsigned long)wsOfflineDrops.load(),
                          (unsigned long)wsQueueDrops.load(), (unsigned long)staleDrops,
                          (unsigned long)sendDrops, (unsigned long)dimensionErrors, (unsigned long)startErrors);
        }
        vTaskDelay(1);
    }
}

static void wsInit() {
#ifdef DMD_CAPTURE_WATCHDOG
    wsCaptureRetries.store(bootlog::captureRetries.used);
#endif
    WiFi.persistent(false);
    WiFi.mode(WIFI_OFF);
#ifdef DMD_WS_BEFORE_CAPTURE
    Serial.println("WS BEFORE_CAPTURE enabled; automatic network and frame settling");
#elif defined(DMD_WS_WIFI_AT_BOOT)
    Serial.println("WS WIFI_AT_BOOT enabled; manual stages=c_websocket,s_stream");
#else
    Serial.printf("WS RADIO_OFF_START wifiMode=%u manual_stages=w_wifi,c_websocket,s_stream; no automatic network start\n", unsigned(WiFi.getMode()));
#endif
#if !DMD_WS_CLIENT_ENABLED
    Serial.println("WS CLIENT disabled for Wi-Fi-associated comparison; Wi-Fi/task/queue retained");
#endif
#ifdef DMD_WS_PHASE_DIAG
    Serial.println("WS PHASE us=0 phase=WIFI_ONLY; c=start client, s=enable frames");
#endif
    wsQueue = xQueueCreate(wsQueueDepth, sizeof(WsFrame));
    if (!wsQueue || xTaskCreatePinnedToCore(wsTask, "dmd-websocket", 8192, nullptr, 1, nullptr, 0) != pdPASS)
        fatal("WebSocket queue/task allocation");
#ifdef DMD_WS_LINK_WATCHDOG
    if (wsConfigured && DMD_WS_CLIENT_ENABLED &&
        xTaskCreatePinnedToCore(wsWatchdogTask, "dmd-ws-watchdog", 2048, nullptr, 1, nullptr, 0) != pdPASS)
        fatal("WebSocket watchdog task allocation");
#endif
    Serial.printf("WS CONFIG url=%s ssid=%s queue=%u maxAgeMs=%u\n",
                  DMD_WS_URL, DMD_WS_WIFI_SSID, wsQueueDepth, unsigned(wsMaxAgeUs / 1000));
}
