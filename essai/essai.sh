#!/bin/bash
# Premier essai : la signature, le lancement, l'image.
O="$HOME/sorties"; mkdir -p "$O"; exec > "$O/journal.txt" 2>&1
set -x
sw_vers; uname -m; sysctl -n machdep.cpu.brand_string hw.memsize hw.ncpu; system_profiler SPDisplaysDataType | head -30
cd "$(dirname "$0")"
swiftc -O souris.swift -o /tmp/souris; ls -la /tmp/souris
mkdir -p ~/essai; ditto -xk application.zip ~/essai; cp plage.jpg ~/essai/
A="$HOME/essai/Perfect Crop.app"; B="$A/Contents/MacOS/perfect-crop"
plutil -lint "$A/Contents/Info.plist"; codesign --verify --deep --strict --verbose=4 "$A"; codesign -dvv "$A"; spctl -a -vv "$A"; file "$B"
vue() { sleep "${2:-0}"; screencapture -x -t png "$O/$1.png"; sips -Z 1600 -s format jpeg -s formatOptions 80 "$O/$1.png" --out "$O/$1.jpg" > /dev/null; rm "$O/$1.png"; }
"$B" > "$O/app1.txt" 2>&1 & P=$!
vue 1-accueil 12
ps -o pid,rss,%cpu,etime,command -p $P
osascript -e 'tell application "System Events" to get name of every process whose visible is true' -e 'tell application "System Events" to get {position, size} of window 1 of process "perfect-crop"'
kill $P; sleep 2
"$B" "$HOME/essai/plage.jpg" > "$O/app2.txt" 2>&1 & P=$!
vue 2-photo 12
/tmp/souris roule 800 500 0 30, dort 0.5; vue 3-deplace 1
/tmp/souris touche 40 cmd, dort 0.5; vue 4-palette 1
/tmp/souris touche 53; ps -o pid,rss,%cpu,etime,command -p $P
kill $P; sleep 2
open -a "$A" "$HOME/essai/plage.jpg"; vue 5-finder 12
ls -la ~/Library/Logs/DiagnosticReports ~/Library/Application\ Support/Perfect\ Crop
cp ~/Library/Logs/DiagnosticReports/*erfect* "$O/" 2> /dev/null
exit 0
