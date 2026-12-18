#!/bin/bash
set -e
cd "$(dirname "$0")"
mkdir -p ../web
em++ -O3 -std=c++17 -Iinclude \
    src/prng.cpp src/qpsk.cpp src/fft.cpp src/framing.cpp src/fec.cpp \
    src/tx.cpp src/rx.cpp src/decode.cpp wasm/bindings.cpp \
    -lembind \
    -sMODULARIZE=1 -sEXPORT_ES6=1 -sEXPORT_NAME=createModem \
    -sALLOW_MEMORY_GROWTH=1 -sENVIRONMENT=web,worker,node \
    -o ../web/modem.js
ls -lh ../web/modem.js ../web/modem.wasm
