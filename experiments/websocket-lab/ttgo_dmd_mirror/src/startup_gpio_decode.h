#pragma once
#include <stdint.h>
namespace startup_gpio {
constexpr unsigned type(uint32_t raw) {return (raw>>7)&7;}
constexpr unsigned enable(uint32_t raw) {return (raw>>13)&31;}
constexpr uint32_t delta(uint32_t current,uint32_t previous) {return current-previous;}
constexpr bool relevant(unsigned pin) {return pin==13 || pin==25 || pin==26 || pin==27 || pin==32 || pin==33;}
}
