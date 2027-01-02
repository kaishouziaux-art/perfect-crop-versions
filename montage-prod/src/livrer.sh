#!/bin/bash
# usage : livrer.sh capture.wav tmp   -> livraison/
set -e; cd "$(dirname "$0")/.."; python3 src/audio.py "$1" "$2" > "$2/audio.log" & A=$!
node src/rendu.js video "$2/muet.mp4" 0 120 60 4; wait $A
ffmpeg -v error -y -i "$2/muet.mp4" -i "$2/mix.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart -shortest "$2/final.mp4"
python3 src/verif.py "$2/final.mp4"; grep -E "LUFS -|TP" "$2/audio.log"; ls -la "$2/final.mp4"
