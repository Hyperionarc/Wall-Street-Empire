#!/bin/sh
# Lance le lot complet avec Blender, par tranches de 10 rendus (un Blender neuf par tranche : mémoire propre, coupure sans conséquence), jusqu'à ce que tout soit rendu.
#   ./lancer.sh [dossier_de_sortie] [options de rendre.py : --ppc 792 --samples 256 --lot habitat ...]
# Variable BLENDER : chemin de l'exécutable (défaut : Mac /Applications/Blender.app/Contents/MacOS/Blender, sinon "blender" du PATH). GPU Metal activé par défaut sur Mac (GPU=0 pour le désactiver).
cd "$(dirname "$0")" || exit 1
SORTIE="${1:-png}"; [ $# -gt 0 ] && shift
if [ -z "$BLENDER" ]; then
  if [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then BLENDER=/Applications/Blender.app/Contents/MacOS/Blender; else BLENDER=blender; fi
fi
GPUOPT="--gpu"; [ "$GPU" = "0" ] && GPUOPT=""
while true; do
  "$BLENDER" --background --python rendre.py -- --manifeste manifeste.json --sortie "$SORTIE" $GPUOPT --max 10 "$@"
  rc=$?
  [ $rc -eq 0 ] && { echo "Lot termine : $SORTIE"; break; }
  [ $rc -eq 3 ] || { echo "Arret (code $rc) : voir $SORTIE/erreurs.txt"; break; }
done
