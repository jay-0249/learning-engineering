#!/bin/bash
cd "$(dirname "$0")"; ./build.sh && NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node shot2.js $1 && python3 mont2.py $1
