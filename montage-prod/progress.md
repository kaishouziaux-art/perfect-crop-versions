# Où j'en suis
Version 3, repartie de zéro après le refus de la V2. Code dans `film2/`.
- [x] Voix transcrite, montée et nettoyée (`src/voix.py`, `plan.json`)
- [x] Référence vue en entier, analyse refaite
- [x] Moteur 3D et 13 décors (`src/moteur.js`, `src/film.js`)
- [x] Mixage voix devant (`src/son.py`)
- [x] Maquette complète, critique, corrections
- [x] Rendu final de cette version ARRÊTÉ : l'auteur a refusé les textes, le décor gréco-romain et le mouvement trop linéaire

## Nouvelle direction (en attente de validation sur 5 s)
- Extrait 5.70 → 10.87 s : `film2/src/chambre.html`, `chambre.js` (image), `extrait_son.py` (son). Rendu : `PAGE=chambre node src/rendu.js video sortie.mp4 5.7 10.8667 16 2`
- Gardé : le buste de bronze. Retiré : autres statues, gravures, papier déchiré, étiquettes de texte.
- Décor « chambre » validé par l'auteur. Le reste du film : `film2/src/suite.js` (image), `suite_son.py` (son : `FILM=1 python3 src/extrait_son.py <f2> film.wav`).
- [x] Aperçu léger contrôlé et corrigé, accord de l'auteur pour toute la vidéo.
- [x] Rendu final terminé, contrôlé (1793 images, son calé, -14,8 LUFS, -1,1 dBTP) et envoyé. Vidéo et WAV non versés dans le dépôt (public) : `film2/src/livrer2.sh <scratchpad>` (reprenable, 15 tronçons dans `fin/`). Ensuite : contrôles, couverture, WAV, analyse.md, licences.md.
L'ancienne version (`src/`, `assets/`) est abandonnée ; `film2/src/son.py` réutilise ses fonctions de bruitage.
