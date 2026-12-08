#pragma once

bool startTelemetry();
bool telemetryConnected();
void queueTelemetry(bool event, const char *format, ...)
    __attribute__((format(printf, 2, 3)));
