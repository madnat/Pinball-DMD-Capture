#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="$(mktemp)"
trap 'rm -f "$out"' EXIT
${CXX:-c++} -std=c++17 -O2 -Wall -Wextra -Werror -I main main/lab_core.cpp main/patterns.cpp tests/host_tests.cpp -o "$out"
"$out"
python3 -m unittest discover -s tests -p 'test_*.py'
scratch="$(mktemp -d)"
trap 'rm -f "$out"; rm -rf "$scratch"' EXIT
printf '#define CONFIG_LAB_TX_REPLAY 1\n#define CONFIG_LAB_RX_EXPECT_REPLAY 1\n' > "$scratch/sdkconfig.h"
python3 tools/prepare_replay.py --demo --output "$scratch/replay_local.h"
${CXX:-c++} -std=c++17 -O2 -Wall -Wextra -Werror -I main -I "$scratch" main/lab_core.cpp main/patterns.cpp main/replay.cpp tests/replay_host.cpp -o "$out"
"$out"
