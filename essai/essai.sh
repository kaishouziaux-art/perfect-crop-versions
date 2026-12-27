#!/bin/bash
# L'application, telle qu'un utilisateur la reçoit : sa signature, son lancement, ses menus, sa fenêtre, ses fichiers.
O="$HOME/sorties"; mkdir -p "$O"; exec > "$O/journal.txt" 2>&1
dit() { echo; echo "== $* ($(date +%T))"; }
cd "$(dirname "$0")"; ICI=$PWD
dit machine; sw_vers; uname -m; sysctl -n machdep.cpu.brand_string hw.memsize hw.ncpu; system_profiler SPDisplaysDataType | grep -v "^$" | head -20
swiftc -O souris.swift -o /tmp/souris || exit 1
M=/tmp/souris
mkdir -p ~/essai; ditto -xk "application-$(uname -m).zip" ~/essai; cp plage.jpg ~/essai/
A="$HOME/essai/Perfect Crop.app"; B="$A/Contents/MacOS/perfect-crop"
dit signature; plutil -lint "$A/Contents/Info.plist"; codesign --verify --deep --strict --verbose=2 "$A"; codesign -dvv "$A" 2>&1 | head -20; spctl -a -vv -t exec "$A"; lipo -info "$B"
vue() { sleep "${2:-1}"; screencapture -x -t png "/tmp/$1.png" && sips -Z ${3:-1700} -s format jpeg -s formatOptions 78 "/tmp/$1.png" --out "$O/$1.jpg" > /dev/null; }
menus() { osascript -e 'tell application "System Events" to tell (first process whose bundle identifier is "app.perfect-crop.desktop") to get name of every menu bar item of menu bar 1'; }
vivant() { pgrep -x perfect-crop > /dev/null && ps -o pid=,rss=,%cpu=,etime= -p "$(pgrep -x perfect-crop | head -1)" || echo "PLUS LÀ"; }

dit lancement; "$B" > "$O/app1.txt" 2>&1 &
vue 01-accueil 10; $M fen; vivant
dit menus; menus
osascript -e 'tell application "System Events" to tell (first process whose bundle identifier is "app.perfect-crop.desktop")
set o to ""
repeat with b in menu bar items of menu bar 1
set o to o & (name of b) & " : "
repeat with i in menu items of menu 1 of b
set o to o & (name of i as text) & " | "
end repeat
set o to o & linefeed
end repeat
return o
end tell' | cut -c1-900
osascript -e 'tell application "System Events" to tell (first process whose bundle identifier is "app.perfect-crop.desktop") to click menu bar item 5 of menu bar 1'; vue 02-menu 1; $M touche 53

dit "ouvrir depuis le Finder, application déjà ouverte"; open -a "$A" ~/essai/plage.jpg; vue 03-photo 7; $M fen; vivant
dit "molette et pavé"; $M fen, roule 800 500 0 14, dort 0.4; vue 04-deplace 1; $M fen, roule 800 500 0 6 cmd, dort 0.4; vue 05-zoom 1
dit palette; $M touche 40 cmd, dort 0.5; vue 06-palette 1; $M touche 53
dit plugins; $M touche 40 cmd shift, dort 0.8; vue 07-plugins 2; $M touche 53

dit "glisser la fenêtre par sa barre, puis par un bouton"; $M fen, tire 760 8 860 48, dort 0.5, fen; $M fen, tire 700 34 800 74, dort 0.5, fen
dit "double clic sur la barre"; $M fen, double 760 8, dort 1.2, fen; vue 08-agrandie 1; $M double 760 40, dort 1.2, fen
dit "plein écran"; $M touche 3 cmd ctrl, dort 2.5, fen; vue 09-plein 1; $M touche 3 cmd ctrl, dort 2.5, fen; vue 10-retour 1

dit presse-papiers; $M touche 8 cmd, dort 1.5; osascript -e 'clipboard info'
sips -Z 700 -s format png ~/essai/plage.jpg --out /tmp/petite.png > /dev/null; osascript -e 'set the clipboard to (read (POSIX file "/tmp/petite.png") as «class PNGf»)'; $M touche 9 cmd, dort 2; vue 11-colle 1
dit "quitter avec un travail non enregistré"; $M touche 12 cmd; vue 12-quitter 2; vivant; $M touche 53, dort 0.5; vivant
osascript -e 'tell application id "app.perfect-crop.desktop" to quit' & sleep 4; vue 13-quitter-dock 0; vivant; $M touche 53, dort 0.5
dit "réduire puis revenir"; $M touche 46 cmd ctrl, dort 2.5; vue 14-reduite 0; open -a "$A"; vue 15-revenue 2; vivant
kill "$(pgrep -x perfect-crop)"; sleep 2

dit "photo d'iPhone, à froid, depuis le Finder"; sips -s format heic ~/essai/plage.jpg --out ~/essai/plage.heic > /dev/null; ls -la ~/essai/*.heic
open -a "$A" ~/essai/plage.heic; vue 16-heic 9; vivant; kill "$(pgrep -x perfect-crop)"; sleep 2
for l in ja zh-Hans ru en; do
  dit "langue $l"; mv ~/Library/Application\ Support/Perfect\ Crop ~/essai/donnees-avant-$l; open -a "$A" --args -AppleLanguages "($l)"; sleep 7; menus; vue "17-$l" 0 1400; kill "$(pgrep -x perfect-crop)"; sleep 2
done
dit mesure; (PERFECT_CROP_TEMPS=1 "$B" --mesure > "$O/mesure.txt" 2>&1 & P=$!; sleep 70; kill $P 2> /dev/null); tail -30 "$O/mesure.txt" | cut -c1-200
dit "journaux de panne"; ls ~/Library/Logs/DiagnosticReports 2> /dev/null; cp ~/Library/Logs/DiagnosticReports/*erfect* "$O/" 2> /dev/null; cat ~/essai/donnees-avant-*/erreurs.log ~/Library/Application\ Support/Perfect\ Crop/erreurs.log 2> /dev/null | tail -20
dit fin
exit 0
