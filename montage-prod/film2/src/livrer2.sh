#!/bin/bash
# livrer2.sh <dossier de travail> : rendu final reprenable (15 tronçons de 4 s), son, assemblage, couverture. Attend f2/voix-seule.wav et f2/prod-seule.wav.
set -e; cd "$(dirname "$0")/.."; W=$1; export NODE_PATH=$(npm root -g) PAGE=chambre; mkdir -p $W/fin; : > $W/fin/liste.txt
FILM=1 python3 src/extrait_son.py $W/f2 $W/film.wav > $W/film-son.log
for i in $(seq 0 14); do a=$((i*4)); b=$((a+4)); [ $i = 14 ] && b=59.7667; f=$W/fin/$i.mp4
 [ -f $f ] || { node src/rendu.js video $W/fin/tmp.mp4 $a $b 10 2 > $W/fin/$i.log 2>&1; grep -q "ERREUR\|ÉCHEC" $W/fin/$i.log && exit 1; mv $W/fin/tmp.mp4 $f; }; echo "file '$f'" >> $W/fin/liste.txt; done
ffmpeg -v error -y -f concat -safe 0 -i $W/fin/liste.txt -i $W/film.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 11M -maxrate 16M -bufsize 22M -pix_fmt yuv420p -af volume=-0.5dB -c:a aac -aac_coder fast -cutoff 18000 -b:a 320k -shortest -movflags +faststart $W/montage-final.mp4
node src/rendu.js images 46.0 $W/couv4 1080 16; echo LIVRÉ
