#!/bin/bash
# usage: shot.sh slug N...
s=$1; shift
for n in "$@"; do NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node /tmp/animshot.js http://localhost:8765/c/$s.html /tmp/$s-$n $n | sed "s/^/$s step$n /"; done
