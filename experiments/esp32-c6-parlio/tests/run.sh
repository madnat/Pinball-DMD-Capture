#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out="$(mktemp)"
trap 'rm -f "$out"' EXIT
${CXX:-c++} -std=c++17 -O2 -Wall -Wextra -Werror -I main main/lab_core.cpp tests/host_tests.cpp -o "$out"
"$out"
python3 -m unittest discover -s tests -p 'test_*.py'
