#!/bin/sh
# offline test host (ARM, run under qemu-arm): needs mpc-vst-plugins checked out beside this repo
set -e
cd "$(dirname "$0")"
W=../mpc-vst-plugins/wrapper
python3 tools/gen_fit.py >/dev/null
python3 -m ziglang cc -target arm-linux-gnueabihf.2.31 -O2 -std=gnu11 -DSHER_RAW_OPTS -Wall -Wno-unused-function -I$W -Isrc src/sher.c src/sher_dsp.c tools/qtest.c -lm -lpthread -o build_qtest
