#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
role="${1:-}"
case "$role" in
  rx) defaults=sdkconfig.defaults ;;
  tx) defaults='sdkconfig.defaults;config/tx.defaults' ;;
  *) echo "Usage: $0 rx|tx [idf.py arguments]" >&2; exit 2 ;;
esac
shift
exec idf.py -B "build-$role" -D "SDKCONFIG=$PWD/sdkconfig.$role" -D "SDKCONFIG_DEFAULTS=$defaults" "$@"
