#pragma once
#include "lab_core.h"
namespace lab {
enum class Mode { Deterministic, Diagnostic, Gray, Replay, Raw };
const char *mode_name(Mode mode);
bool mode_plane(Mode mode, uint32_t seq, Plane &out);
size_t replay_count();
Mode configured_tx_mode();
Mode configured_rx_mode();
}
