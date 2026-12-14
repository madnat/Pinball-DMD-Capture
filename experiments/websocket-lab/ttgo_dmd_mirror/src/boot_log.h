#pragma once

#if defined(DMD_WS_LINK_WATCHDOG) || defined(DMD_BOOT_UPLOAD)
#define DMD_BOOT_LOG
#include <atomic>
#include <Preferences.h>
#include "esp_attr.h"
#include "esp_system.h"

enum class BootEvent : uint8_t {
    Boot, CaptureHardwareReady, WifiBegin, WifiHasIp, WebSocketAttempt,
    WebSocketReady, RclkSeen, RdAligned, FirstFrame, CaptureStopped,
    WebSocketLost, WatchdogRestart, Count
};

namespace bootlog {
constexpr uint32_t schema = 0x444d4401;
constexpr size_t historySize = 5;
constexpr uint32_t absent = UINT32_MAX;
constexpr const char *names[] = {
    "boot", "capture_hardware_ready", "wifi_begin", "wifi_has_ip",
    "websocket_attempt", "websocket_ready", "j603_rclk_seen", "j603_rd_aligned",
    "j603_first_frame", "capture_stopped", "websocket_lost", "watchdog_restart",
};
static_assert(sizeof(names) / sizeof(names[0]) == size_t(BootEvent::Count), "missing event label");

struct Event {
    uint32_t ms;
    uint32_t value;
};
struct Trace {
    uint32_t schemaId;
    uint32_t bootId;
    Event events[size_t(BootEvent::Count)];
    char stopReason[72];
};
struct History {
    uint32_t schemaId;
    Trace slots[historySize];
};

RTC_NOINIT_ATTR static Trace current;
static portMUX_TYPE mux = portMUX_INITIALIZER_UNLOCKED;
static History history;
static std::atomic<uint32_t> revision{0};

// Fixed little-endian D1 wire layout. Copy under lock, send outside it.
static_assert(sizeof(Trace) == 176 && sizeof(History) == 884, "update Core decoder");
static uint32_t snapshot(History &out) {
    portENTER_CRITICAL(&mux);
    out = history;
    out.slots[current.bootId % historySize] = current;
    const auto version = revision.load();
    portEXIT_CRITICAL(&mux);
    return version;
}
static Trace lastWatchdog, lastCaptureStop;


#ifdef DMD_CAPTURE_WATCHDOG
constexpr uint32_t retryMagic = 0x43574401;
constexpr uint32_t retryLimit = 2;
struct CaptureRetries {
    uint32_t magic;
    uint32_t used;
};
RTC_NOINIT_ATTR static CaptureRetries captureRetries;

static void prepareRetries(esp_reset_reason_t reset) {
    if (reset == ESP_RST_POWERON || captureRetries.magic != retryMagic ||
        captureRetries.used > retryLimit) {
        captureRetries = {retryMagic, 0};
    }
}
#endif

static void record(BootEvent kind, uint32_t value = 0, const char *reason = nullptr) {
    const uint32_t at = millis();
    portENTER_CRITICAL(&mux);
    Event &event = current.events[size_t(kind)];
    if (event.ms == absent) {
        if (reason) {
            strncpy(current.stopReason, reason, sizeof(current.stopReason) - 1);
        }
        event = {at, value};
        ++revision;
    }
    portEXIT_CRITICAL(&mux);
}

// Called only before capture setup, or after the terminal capture path
// has closed CS and detached RCLK. The watchdog itself never writes flash.
static void rememberFault(Preferences &store, const char *key, Trace &saved,
                          const Trace &trace, BootEvent kind) {
    if (trace.schemaId != schema || trace.bootId <= saved.bootId ||
        trace.events[size_t(kind)].ms == absent) return;
    if (store.putBytes(key, &trace, sizeof(trace)) != sizeof(trace)) {
        Serial.printf("BOOTLOG save_failed key=%s\n", key);
        return;
    }
    portENTER_CRITICAL(&mux);
    saved = trace;
    portEXIT_CRITICAL(&mux);
}

static Trace readFault(Preferences &store, const char *key) {
    Trace trace = {};
    if (store.getBytesLength(key) == sizeof(trace)) store.getBytes(key, &trace, sizeof(trace));
    return trace.schemaId == schema ? trace : Trace{};
}

static bool persist(Preferences &store) {
    portENTER_CRITICAL(&mux);
    history.slots[current.bootId % historySize] = current;
    const History copy = history;
    portEXIT_CRITICAL(&mux);
    for (const Trace &trace : copy.slots) {
        rememberFault(store, "last-wdt", lastWatchdog, trace, BootEvent::WatchdogRestart);
        rememberFault(store, "last-stop", lastCaptureStop, trace, BootEvent::CaptureStopped);
    }
    if (store.putBytes("history", &copy, sizeof(copy)) != sizeof(copy)) {
        Serial.println("BOOTLOG save_failed");
        return false;
    }
    return true;
}

static void begin() {
    Preferences store;
    const bool opened = store.begin("dmd-bootlog", false);
    history = {};
    if (opened) {
        lastWatchdog = readFault(store, "last-wdt");
        lastCaptureStop = readFault(store, "last-stop");
    }
    if (opened && store.getBytesLength("history") == sizeof(history)) {
        store.getBytes("history", &history, sizeof(history));
    }
    // Migrate the former four-slot NVS ring without losing its boot IDs.
    struct Legacy { uint32_t schemaId; Trace slots[4]; };
    if (opened && store.getBytesLength("history") == sizeof(Legacy)) {
        Legacy old = {};
        if (store.getBytes("history", &old, sizeof(old)) == sizeof(old) && old.schemaId == schema) {
            history.schemaId = schema;
            for (const Trace &t : old.slots)
                if (t.schemaId == schema) history.slots[t.bootId % historySize] = t;
        }
    }
    if (history.schemaId != schema) history = {};
    history.schemaId = schema;

    uint32_t latest = 0;
    for (const Trace &trace : history.slots) {
        if (trace.schemaId == schema && trace.bootId > latest) latest = trace.bootId;
    }
    const auto reset = esp_reset_reason();
#ifdef DMD_CAPTURE_WATCHDOG
    prepareRetries(reset);
#endif
    if (reset != ESP_RST_POWERON && current.schemaId == schema &&
        current.bootId && current.bootId >= latest) {
        history.slots[current.bootId % historySize] = current;
        latest = current.bootId;
    }
    current = {};
    current.bootId = latest + 1;
    for (Event &event : current.events) event.ms = absent;
    current.schemaId = schema;
    record(BootEvent::Boot, unsigned(reset));
    if (opened) {
        persist(store);
    } else {
        Serial.println("BOOTLOG open_failed");
    }
    Serial.printf("BOOTLOG ready boot=%lu history=5\n",
                  (unsigned long)current.bootId);
}

// The upload profile gates acquisition on wsReady, so startup checkpoints
// run before the first DMA capture. Later milestones go to Core from RAM.
static bool checkpoint() {
    Preferences store;
    if (store.begin("dmd-bootlog", false)) return persist(store);
    Serial.println("BOOTLOG open_failed");
    return false;
}

static void printTrace(const Trace &trace) {
    if (trace.schemaId != schema || !trace.bootId) return;
    for (size_t i = 0; i < size_t(BootEvent::Count); ++i) {
        const Event &event = trace.events[i];
        if (event.ms == absent) continue;
        Serial.printf("BOOTLOG boot=%lu ms=%lu event=%s value=%lu",
                      (unsigned long)trace.bootId, (unsigned long)event.ms,
                      names[i], (unsigned long)event.value);
        if (i == size_t(BootEvent::CaptureStopped)) {
            Serial.printf(" reason=%.*s", int(sizeof(trace.stopReason)), trace.stopReason);
        }
        Serial.println();
    }
}

static void print() {
    portENTER_CRITICAL(&mux);
    const History saved = history;
    const Trace running = current;
    const Trace watchdog = lastWatchdog;
    const Trace stopped = lastCaptureStop;
    portEXIT_CRITICAL(&mux);
    Serial.println("BOOTLOG BEGIN");
    for (const Trace &trace : saved.slots) {
        if (trace.bootId != running.bootId) printTrace(trace);
    }
    auto printPreserved = [&](const Trace &trace, const char *kind) {
        if (!trace.bootId || trace.bootId == running.bootId) return;
        for (const Trace &recent : saved.slots) {
            if (recent.bootId == trace.bootId) return;
        }
        Serial.printf("BOOTLOG preserved=%s\n", kind);
        printTrace(trace);
    };
    printPreserved(watchdog, "websocket_watchdog");
    if (stopped.bootId != watchdog.bootId) printPreserved(stopped, "capture_stop");
    printTrace(running);
    Serial.println("BOOTLOG END");
}
}  // namespace bootlog
#endif
