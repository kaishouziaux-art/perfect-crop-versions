#!/bin/bash
# L'application, telle qu'un utilisateur la reçoit : sa signature, son lancement, ses menus, sa fenêtre, ses fichiers, sa mise à jour.
O="$HOME/sorties"; mkdir -p "$O"; exec > "$O/journal.txt" 2>&1
dit() { echo; echo "== $* ($(date +%T))"; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
cd "$(dirname "$0")"; ICI=$PWD
dit machine; sw_vers; uname -m; sysctl -n machdep.cpu.brand_string hw.memsize hw.ncpu; system_profiler SPDisplaysDataType | grep -v "^$" | head -20
swiftc -O souris.swift -o /tmp/souris || exit 1
M="lim 40 /tmp/souris"; V=1.5.1; mkdir -p ~/essai; cp plage.jpg ~/essai/
vue() { sleep "${2:-1}"; screencapture -x -t png "/tmp/$1.png" && sips -Z ${3:-1700} -s format jpeg -s formatOptions 78 "/tmp/$1.png" --out "$O/$1.jpg" > /dev/null; }
# Une machine d'essai qui vient de démarrer est débordée : même une application vide n'obtient pas ses fenêtres. On attend qu'elle soit calme.
dit "la machine se calme"; for i in $(seq 1 60); do l=$(sysctl -n vm.loadavg | awk '{print int($2)}'); [ $((i % 6)) = 1 ] && echo "charge $l"; [ "$l" -lt 9 ] && break; sleep 5; done; uptime
dit "une application vide ouvre-t-elle la fenêtre d'enregistrement ?"; swiftc -O temoin.swift -o /tmp/temoin && lim 200 /tmp/temoin 2>&1 | cut -c1-300 | head -8
dit "le fichier à télécharger, comme une personne"; case "$(uname -m)" in arm64) N=apple ;; *) N=intel ;; esac
D=~/Downloads/PerfectCrop-$V-mac-$N.dmg; curl -sSL --max-time 240 -o "$D" "https://github.com/kaishouziaux-art/perfect-crop-versions/raw/main/PerfectCrop-$V-mac-$N.dmg"; ls -la "$D"; shasum -a 256 "$D"
if hdiutil verify "$D" 2>&1 | tail -2 && hdiutil attach "$D" 2>&1 | tail -3; then
  open "/Volumes/Perfect Crop"; vue 0a-image 5; ls -la "/Volumes/Perfect Crop"; ditto "/Volumes/Perfect Crop/Perfect Crop.app" "$HOME/essai/Perfect Crop.app"
  # Une copie avec la marque d'Internet : ce que dit macOS au premier lancement.
  mkdir -p ~/marque; ditto "$HOME/essai/Perfect Crop.app" "$HOME/marque/Perfect Crop.app"; xattr -rw com.apple.quarantine "0083;$(printf %x "$(date +%s)");Safari;" "$HOME/marque/Perfect Crop.app"
  open "$HOME/marque/Perfect Crop.app"; vue 0b-alerte 9; lim 10 osascript -e 'tell application "System Events" to get {name, value of static texts of window 1} of (processes whose name contains "UIAgent")'; $M touche 53, dort 1; vue 0c-apres 1
  open "x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?Security"; vue 0d-reglages 7; pkill -x "System Settings"; hdiutil detach "/Volumes/Perfect Crop" -force > /dev/null 2>&1
else ditto -xk "application-$(uname -m).zip" ~/essai; echo "la page n'a pas rendu le fichier : application de la branche"; fi
A="$HOME/essai/Perfect Crop.app"; B="$A/Contents/MacOS/perfect-crop"; DONNEES="$HOME/Library/Application Support/Perfect Crop"
dit signature; plutil -lint "$A/Contents/Info.plist"; codesign --verify --deep --strict --verbose=2 "$A"; codesign -dvv "$A" 2>&1 | head -20; spctl -a -vv -t exec "$A"; lipo -info "$B"; vtool -show-build "$B" | head -8
P='first process whose bundle identifier is "app.perfect-crop.desktop"'
menus() { lim 20 osascript -e "tell application \"System Events\" to tell ($P) to get name of every menu bar item of menu bar 1"; }
vivant() { pgrep -x perfect-crop > /dev/null && ps -o pid=,rss=,%cpu=,etime= -p "$(pgrep -x perfect-crop | head -1)" || echo "PLUS LÀ"; }
finir() { pkill -x perfect-crop; sleep 2; }

dit "les mots de macOS pour une application sans certificat"
for f in /System/Library/ExtensionKit/Extensions/SecurityPrivacyExtension.appex/Contents/Resources/*.loctable /System/Library/CoreServices/CoreServicesUIAgent.app/Contents/Resources/*.loctable; do
  plutil -convert json -o - "$f" 2> /dev/null | python3 -c '
import json, sys
d = json.load(sys.stdin)
for k, v in d.get("en", {}).items():
    if isinstance(v, str) and any(w in v for w in ("Open Anyway", "could not verify", "Privacy & Security", "is damaged")):
        print(k, "|", " | ".join(str(d.get(l, {}).get(k)) for l in ("en", "fr", "ru", "ja", "zh_CN"))[:700])
' 2> /dev/null
done

dit lancement; "$B" > "$O/app1.txt" 2>&1 &
for i in 1 2 3 4 5 6 7 8; do screencapture -x -t jpg "/tmp/l$i.jpg"; sleep 0.4; done
for i in 2 4 6 8; do sips -Z 700 "/tmp/l$i.jpg" --out "$O/00-lancement-$i.jpg" > /dev/null; done
vue 01-accueil 7; $M fen; vivant
dit menus; menus
lim 40 osascript -e "tell application \"System Events\" to tell ($P)
set o to \"\"
repeat with b in menu bar items of menu bar 1
set o to o & (name of b) & \" : \"
repeat with i in menu items of menu 1 of b
set o to o & (name of i as text) & \" | \"
end repeat
set o to o & linefeed
end repeat
return o
end tell" | cut -c1-900
lim 20 osascript -e "tell application \"System Events\" to tell ($P) to click menu bar item 5 of menu bar 1"; vue 02-menu 1; $M touche 53

dit "ouvrir depuis le Finder, application déjà ouverte"; open -a "$A" ~/essai/plage.jpg; vue 03-photo 7; $M fen; vivant
dit "molette et pavé"; $M fen, roule 800 500 0 14, dort 0.4; vue 04-deplace 1; $M fen, roule 800 500 0 6 cmd, dort 0.4; vue 05-zoom 1
dit "un trait de pinceau"; $M fen, touche 11, dort 0.4, tire 600 400 900 600, dort 1; vue 06-pinceau 1
dit palette; $M touche 40 cmd, dort 0.5; vue 07-palette 1; $M touche 53
dit plugins; $M touche 40 cmd shift, dort 0.8; vue 08-plugins 2; $M touche 53, dort 0.5
dit "réglages"; $M touche 43 cmd, dort 0.8; vue 09-reglages 1; $M touche 53, dort 0.5

dit "glisser la fenêtre par sa barre, puis par un bouton"; $M fen, tire 760 6 860 46, dort 0.5, fen; $M fen, tire 700 34 800 74, dort 0.5, fen
dit "double clic sur la barre"; $M fen, double 760 6, dort 1.2, fen; vue 10-agrandie 1; $M fen, double 760 6, dort 1.2, fen
dit "plein écran"; $M touche 3 cmd ctrl, dort 6, fen; vue 11-plein 1; $M touche 3 cmd ctrl, dort 6, fen; vue 12-retour 1

dit presse-papiers; $M touche 8 cmd, dort 1.5; lim 10 osascript -e 'clipboard info'
sips -Z 700 -s format png ~/essai/plage.jpg --out /tmp/petite.png > /dev/null; lim 10 osascript -e 'set the clipboard to (read (POSIX file "/tmp/petite.png") as «class PNGf»)'; $M touche 9 cmd, dort 2; vue 13-colle 1
dit "enregistrer sous, la fenêtre de macOS"
pile() { lim 25 sample "$(pgrep -x perfect-crop | head -1)" 1 5 -mayDie -file "/tmp/$1.txt" > /dev/null 2>&1; sed -n '/Call graph/,/Total number in stack/p' "/tmp/$1.txt" | cut -c1-190 | head -150 > "$O/$1.txt"; }
panneaux() { $M liste 2> /dev/null; lim 20 osascript -e "tell application \"System Events\" to tell ($P) to get {name, subrole, position, size} of every window"; }
$M touche 1 cmd, dort 2; vue 14-enregistrer 1; pile pile-1; panneaux
for k in 1 2 3 4; do sleep 3; vue "14-enregistrer-$k" 0 1100; done; pile pile-2; panneaux; vivant
$M touche 53, dort 1.5; vue 14-ferme 0 1100; vivant
dit "enregistrer pour de vrai"; $M touche 1 cmd, dort 6, tape essai du mac, dort 1; vue 14-nomme 0; $M touche 36, dort 4; vue 14-fait 0; find ~ -name "essai du mac*" -not -path "*/Library/*" 2> /dev/null; vivant
F=$(find ~/Documents ~/Desktop -name "essai du mac*" 2> /dev/null | head -1); [ -n "$F" ] && { echo "enregistré : $F"; stat -f "%Sm %z octets" "$F"
  $M fen, touche 11, dort 0.4, tire 500 600 800 700, dort 1, touche 1 cmd, dort 5; echo "après un second trait et ⌘S, sans fenêtre :"; stat -f "%Sm %z octets" "$F"; vue 14-encore 0; }
dit "exporter"; $M touche 14 cmd shift, dort 3; vue 14-export 0; $M touche 36, dort 7; vue 14-export-ou 0; $M touche 36, dort 6; vue 14-exporte 0; find ~/Documents ~/Desktop ~/Pictures ~/essai -newer /tmp/temoin \( -name "*.jpg" -o -name "*.png" \) 2> /dev/null | head
dit "ouvrir par la fenêtre de macOS"; $M touche 31 cmd, dort 6; vue 14-ouvrir 0; $M touche 5 cmd shift, dort 2, tape $HOME/essai/plage.jpg, dort 1, touche 36, dort 2, touche 36, dort 4; vue 14-ouvert 0; vivant
$M touche 53, dort 1; $M fen, touche 11, dort 0.4, tire 600 600 900 700, dort 1
dit "quitter avec un travail non enregistré"; $M touche 12 cmd; vue 15-quitter 2; vivant; $M touche 53, dort 0.5; vivant
dit "le même, demandé par le Dock"; (lim 15 osascript -e 'tell application id "app.perfect-crop.desktop" to quit' &); vue 16-quitter-dock 4; vivant; $M touche 53, dort 0.5
dit "réduire puis revenir"; $M touche 46 cmd ctrl, dort 2.5; vue 17-reduite 0; open -a "$A"; vue 18-revenue 2; vivant
dit "arrêt brutal, puis récupération, puis fermer sans rien changer"; sleep 22; pkill -9 -x perfect-crop; sleep 1; ls "$DONNEES/recuperation" | head
open -a "$A"; vue 19-recuperer 7; vivant; finir

dit "photo d'iPhone, à froid, depuis le Finder"; sips -s format heic ~/essai/plage.jpg --out ~/essai/plage.heic > /dev/null; ls -la ~/essai/*.heic
open -a "$A" ~/essai/plage.heic; vue 20-heic 9; vivant
dit "quitter sans rien à perdre"; lim 15 osascript -e 'tell application id "app.perfect-crop.desktop" to quit'; sleep 3; vivant; ls "$DONNEES/recuperation" | head; finir
for l in fr ja zh-Hans ru; do
  dit "langue $l"; mv "$DONNEES" ~/essai/donnees-avant-$l; open -a "$A" --args -AppleLanguages "($l)"; sleep 7; menus; vue "21-$l" 0 1400; finir
done
dit "le plein écran d'une application vide"; swiftc -O plein.swift -o /tmp/plein && { lim 60 /tmp/plein > "$O/plein.txt" 2>&1 & }; vue P1 9; vue P2 12; wait; cat "$O/plein.txt"
dit mesure; (PERFECT_CROP_TEMPS=1 lim 60 "$B" --mesure > "$O/mesure.txt" 2>&1); tail -30 "$O/mesure.txt" | cut -c1-200
dit "journaux de panne"; ls ~/Library/Logs/DiagnosticReports 2> /dev/null; cp ~/Library/Logs/DiagnosticReports/*erfect* "$O/" 2> /dev/null; cat ~/essai/donnees-avant-*/erreurs.log "$DONNEES/erreurs.log" 2> /dev/null | tail -20
lim 30 log show --last 12m --style compact --predicate 'process == "perfect-crop"' 2> /dev/null | grep -iE "exception|assert|fault|constraint" | head -30 | cut -c1-300
dit fin
exit 0
