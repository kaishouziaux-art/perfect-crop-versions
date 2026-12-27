#!/bin/bash
# La fenêtre d'enregistrement de macOS marche-t-elle sur cette machine ? D'abord pour les autres applications, puis pour la nôtre.
O="$HOME/sorties"; mkdir -p "$O"; exec > "$O/journal.txt" 2>&1
dit() { echo; echo "== $* ($(date +%T))"; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
vue() { sleep "${2:-1}"; screencapture -x -t png "/tmp/$1.png" && sips -Z 1400 -s format jpeg -s formatOptions 78 "/tmp/$1.png" --out "$O/$1.jpg" > /dev/null; }
service() { log show --last "$1" --style compact --predicate 'process CONTAINS "SavePanel" OR eventMessage CONTAINS "SavePanel" OR eventMessage CONTAINS "savePanel" OR subsystem == "com.apple.ViewBridge"' 2> /dev/null | cut -c1-330 | head -${2:-60}; }
cd "$(dirname "$0")"
dit machine; sw_vers; uname -m; uptime; launchctl managername; ps -axo pid,etime,comm | grep -i "savepanel\|spotlight\|WindowServer\|loginwindow" | grep -v grep
ls ~/Library/Logs/DiagnosticReports 2> /dev/null | sed 's/-20.*//' | sort | uniq -c
swiftc -O souris.swift -o /tmp/souris; M="lim 40 /tmp/souris"
dit "témoin, lancé à la main"; swiftc -O temoin.swift -o /tmp/temoin && { lim 200 /tmp/temoin > "$O/temoin-1.txt" 2>&1 & }; vue T1 8; wait %1 2> /dev/null; wait; cat "$O/temoin-1.txt" | cut -c1-600
dit "témoin, emballé et signé comme nous, ouvert par le Finder"
T=/tmp/Temoin.app; mkdir -p $T/Contents/MacOS; cp /tmp/temoin $T/Contents/MacOS/temoin
printf '<?xml version="1.0" encoding="UTF-8"?><plist version="1.0"><dict><key>CFBundleExecutable</key><string>temoin</string><key>CFBundleIdentifier</key><string>local.temoin</string><key>CFBundlePackageType</key><string>APPL</string><key>CFBundleShortVersionString</key><string>1</string><key>CFBundleVersion</key><string>1</string><key>NSPrincipalClass</key><string>NSApplication</string></dict></plist>' > $T/Contents/Info.plist
codesign -s - -f $T; lim 210 open -W --stdout /tmp/t2.txt --stderr /tmp/t2.txt $T & sleep 1; vue T2 8; wait; cut -c1-600 /tmp/t2.txt; cp /tmp/t2.txt "$O/temoin-2.txt"
dit "plein écran d'une fenêtre toute simple"; swiftc -O plein.swift -o /tmp/plein && { lim 60 /tmp/plein > "$O/plein.txt" 2>&1 & }; vue P0 2; vue P1 7; vue P2 3; vue P3 8; wait; cat "$O/plein.txt"
dit "TextEdit"; echo bonjour > ~/essai-texte.txt; open -a TextEdit ~/essai-texte.txt; sleep 6; $M touche 1 cmd shift; $M touche 1 cmd shift alt; vue T3 6; vue T4 20
lim 20 osascript -e 'tell application "System Events" to tell process "TextEdit" to get {name, subrole} of every window'; lim 20 osascript -e 'tell application "System Events" to tell process "TextEdit" to get count of sheets of window 1'
dit "le service, pendant tout cela"; ps -axo pid,etime,comm | grep -i "savepanel" | grep -v grep; service 8m 90
pkill -x TextEdit
dit "notre application"; mkdir -p ~/essai; ditto -xk "application-$(uname -m).zip" ~/essai; cp plage.jpg ~/essai/; A="$HOME/essai/Perfect Crop.app"
vtool -show-build "$A/Contents/MacOS/perfect-crop" | grep -i "minos\|sdk"; vtool -show-build /tmp/temoin | grep -i "minos\|sdk"
open -a "$A" ~/essai/plage.jpg; sleep 14; vue N1 0; D0=$(date +%s)
dit "notre plein écran"; /tmp/souris touche 3 cmd ctrl; vue E1 3; vue E2 5; /tmp/souris touche 3 cmd ctrl; vue E3 3; vue E4 5; /tmp/souris touche 11; vue E5 2
dit "notre fenêtre d'enregistrement"; /tmp/souris touche 1 cmd; vue N2 4; vue N3 10
for i in $(seq 1 40); do ls ~/Library/Application\ Support/Perfect\ Crop/*pann* ~/Library/Application\ Support/Perfect\ Crop/*.txt 2> /dev/null | head -3 | tr '\n' ' '; pgrep -x perfect-crop > /dev/null || { echo "partie après $(($(date +%s) - D0)) s"; break; }; [ $(($(date +%s) - D0)) -gt 170 ] && break; sleep 4; done
vue N4 0; dit "la pile, si elle est encore bloquée"; PID=$(pgrep -x perfect-crop | head -1); [ -n "$PID" ] && { sudo -n sample "$PID" 2 -file /tmp/pile.txt > /dev/null 2>&1 || sample "$PID" 2 -file /tmp/pile.txt; head -120 /tmp/pile.txt | cut -c1-200; }
dit "notre journal"; cat ~/Library/Application\ Support/Perfect\ Crop/*.txt 2> /dev/null | tail -20 | cut -c1-300; service 5m 80
dit fin
