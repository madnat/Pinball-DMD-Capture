#include "replay.h"
#include "patterns.h"
#include "sdkconfig.h"
#include <cstring>
#if (CONFIG_LAB_TX_REPLAY || CONFIG_LAB_RX_EXPECT_REPLAY) && __has_include("replay_local.h")
#include "replay_local.h"
#define HAVE_REPLAY 1
#endif

namespace lab {
const char *mode_name(Mode m){
    switch(m){
    case Mode::Deterministic:return "deterministic";
    case Mode::Diagnostic:return "diagnostic";
    case Mode::Gray:return "grayscale";
    case Mode::Replay:return "replay";
    default:return "raw-cabinet";
    }
}
size_t replay_count(){
#if HAVE_REPLAY
    return sizeof(c6_replay_data)/plane_bytes;
#else
    return 0;
#endif
}
bool mode_plane(Mode m,uint32_t seq,Plane &out){
    switch(m){
    case Mode::Deterministic:out=synthetic_plane(seq);return true;
    case Mode::Diagnostic:out=diagnostic_plane(seq);return true;
    case Mode::Gray:out=grayscale_plane(seq);return true;
    case Mode::Replay:
#if HAVE_REPLAY
        static_assert(sizeof(c6_replay_data)>0 && sizeof(c6_replay_data)%plane_bytes==0);
        memcpy(out.data(),c6_replay_data+(seq%replay_count())*plane_bytes,plane_bytes);
        return true;
#else
        return false;
#endif
    default:return false;
    }
}
Mode configured_tx_mode(){
#if CONFIG_LAB_TX_DIAGNOSTIC
    return Mode::Diagnostic;
#elif CONFIG_LAB_TX_GRAY
    return Mode::Gray;
#elif CONFIG_LAB_TX_REPLAY
    return Mode::Replay;
#else
    return Mode::Deterministic;
#endif
}
Mode configured_rx_mode(){
#if CONFIG_LAB_SYNTHETIC
    return Mode::Deterministic;
#elif CONFIG_LAB_RX_EXPECT_DIAGNOSTIC
    return Mode::Diagnostic;
#elif CONFIG_LAB_RX_EXPECT_GRAY
    return Mode::Gray;
#elif CONFIG_LAB_RX_EXPECT_REPLAY
    return Mode::Replay;
#else
    return Mode::Raw;
#endif
}
}
