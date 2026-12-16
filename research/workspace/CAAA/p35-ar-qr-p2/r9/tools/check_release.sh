#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
test -s web/vendor/reader.js && test -s web/vendor/zxing_reader.wasm
(cd web/vendor && sha256sum -c SHA256SUMS)
node --test tests/test_protocol.mjs tests/test_workflow.mjs tests/test_r5.mjs tests/test_p3.mjs tests/test_golden.mjs tests/test_data_package.mjs
python -m unittest discover -s tests -p 'test_*.py' -v
for f in web/*.mjs web/*.js; do node --check "$f"; done

# Actual product decoder, deterministic distinct frames; OpenCV characterization is not the gate.
case_dir=$(mktemp -d)
trap 'rm -rf "$case_dir"' EXIT
python tests/generate_wasm_cases.py "$case_dir"
node tests/wasm_multicode.mjs "$case_dir"
