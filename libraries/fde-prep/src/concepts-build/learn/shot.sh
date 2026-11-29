#!/bin/bash
# usage: shot.sh slug [desk|phone]
D=/tmp/claude-0/-home-user/c5fd174b-3e6a-5583-9dcc-0a90392ae758/scratchpad/learn
cd $D && python3 build.py $1 && cd /tmp && NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node $D/shots.js $1 $D/s-$1 $2
