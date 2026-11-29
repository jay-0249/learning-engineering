#!/bin/bash
# usage: sheet.sh slug  -> makes sheets in shots/
cd "$(dirname "$0")"; mkdir -p shots; rm -f shots/$1-*; NODE_PATH= NODE_OPTIONS= NODE_DISABLE_COMPILE_CACHE=1 node shot.js $1 shots || exit 1
n=$(ls shots/$1-desk-*.png | wc -l)
i=0; while [ $i -lt $n ]; do fs=""; for k in 0 1 2 3; do j=$((i+k)); [ -f shots/$1-desk-$j.png ] && fs="$fs shots/$1-desk-$j.png"; done
 montage $fs -tile 2x -geometry 780x+6+6 -background '#888' shots/$1-D$((i/4)).png; i=$((i+4)); done
montage $(ls shots/$1-phone-*.png | sort -t- -k3 -n) -tile 4x -geometry +6+6 -background '#888' shots/$1-P.png
ls shots/$1-[DP]*.png
