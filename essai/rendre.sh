#!/bin/bash
# Rend les images et les journaux de l'essai, dans une branche à part.
cd "$HOME/sorties" || exit 1
git init -q
git checkout -q -b r
git add -A
git -c user.name=essai -c user.email=essai@localhost commit -qm "Essai sur $MACHINE"
git push -qf "https://x-access-token:$JETON@github.com/$GITHUB_REPOSITORY" "HEAD:resultats-$MACHINE"
