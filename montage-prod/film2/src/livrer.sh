#!/bin/bash
# livrer.sh <dossier de travail> : rendu final reprenable (tronçons de 6 s), son, assemblage. Attend obs.wav et f2/voix.wav dans le dossier.
set -e; cd "$(dirname "$0")/.."; W=$1; export NODE_PATH=$(npm root -g); mkdir -p $W/t
python3 src/son.py $W/obs.wav $W/f2/voix.wav plan.json $W/f2 > $W/son.log
: > $W/t/liste.txt
for i in 0 1 2 3 4 5 6 7 8 9; do a=$((i*6)); b=$((a+6)); [ $i = 9 ] && b=59.7667; f=$W/t/$i.mp4
 [ -f $f ] || { node src/rendu.js video $W/t/tmp.mp4 $a $b 9 2 >> $W/rendu.log 2>&1; grep -q "ERREUR\|ÉCHEC" $W/rendu.log && exit 1; mv $W/t/tmp.mp4 $f; }; echo "file '$f'" >> $W/t/liste.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $W/t/liste.txt -i $W/f2/mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 11M -maxrate 16M -bufsize 22M -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart $W/montage-V3.mp4
node src/rendu.js images 1.95 $W/couv 1080 16
