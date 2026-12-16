#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build/vendor web/vendor
cp web/vendor/package-lock.json build/vendor/package-lock.json
printf '%s\n' '{"name":"vendor","version":"1.0.0","license":"ISC","dependencies":{"zxing-wasm":"3.1.4"}}' > build/vendor/package.json
(cd build/vendor && npm ci --ignore-scripts)
P=build/vendor/node_modules/zxing-wasm
install -m 644 "$P/dist/iife/reader/index.js" web/vendor/reader.js
install -m 644 "$P/dist/reader/zxing_reader.wasm" web/vendor/zxing_reader.wasm
find "$P" -maxdepth 2 -iname '*license*' -type f -exec cp {} web/vendor/ \;
(cd web/vendor && sha256sum -c SHA256SUMS)
