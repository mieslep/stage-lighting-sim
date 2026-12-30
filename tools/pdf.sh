#!/bin/bash
# Build the printed stage light map. Needs Python (numpy, opencv-python, pillow) and Chrome.
set -e
mkdir -p print
"${PYTHON:-python}" tools/sheet_html.py
"${CHROME:-google-chrome}" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$PWD/print/stage-light-map.pdf" "file://$PWD/print/stage-light-map.html"
