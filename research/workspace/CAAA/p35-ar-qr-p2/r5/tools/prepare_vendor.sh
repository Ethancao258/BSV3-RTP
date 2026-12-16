#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
# One-time connected build; never fetch remote JS/WASM on employee phones.
mkdir -p build/vendor web/vendor
cd build/vendor
npm init -y >/dev/null
npm install --ignore-scripts --save-exact zxing-wasm@3.1.4
cd ../..
P=build/vendor/node_modules/zxing-wasm
install -m 644 "$P/dist/iife/reader/index.js" web/vendor/reader.js
install -m 644 "$P/dist/reader/zxing_reader.wasm" web/vendor/zxing_reader.wasm
cp build/vendor/package-lock.json web/vendor/package-lock.json
find "$P" -maxdepth 2 -iname '*license*' -type f -exec cp {} web/vendor/ \;
(cd web/vendor && sha256sum reader.js zxing_reader.wasm > SHA256SUMS)
