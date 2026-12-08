#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
exec /Library/Frameworks/Python.framework/Versions/3.12/bin/pio run -e ttgo_tdisplay
