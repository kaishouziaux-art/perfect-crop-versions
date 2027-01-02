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
- Règle : ne PAS rendre la vidéo entière avant son accord.
L'ancienne version (`src/`, `assets/`) est abandonnée ; `film2/src/son.py` réutilise ses fonctions de bruitage.
