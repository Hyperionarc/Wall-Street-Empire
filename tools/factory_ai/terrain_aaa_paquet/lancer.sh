#!/bin/sh
# Lance tout le lot de tuiles de terrain avec Blender, par tranches de 12 rendus (un Blender neuf par tranche), jusqu'à ce que tout soit rendu (reprise automatique).
#   ./lancer.sh [dossier_de_sortie] [options de rendre.py : --ppc 792 --samples 256 --filtre ta_herbe --lot 1/2 ...]
# BLENDER = chemin de l'exécutable (défaut : Mac /Applications/Blender.app, sinon "blender" du PATH). GPU Metal activé par défaut (GPU=0 pour le processeur).
cd "$(dirname "$0")" || exit 1
SORTIE="${1:-png}"; [ $# -gt 0 ] && shift
if [ -z "$BLENDER" ]; then
  if [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then BLENDER=/Applications/Blender.app/Contents/MacOS/Blender; else BLENDER=blender; fi
fi
GPUOPT="--gpu"; [ "$GPU" = "0" ] && GPUOPT=""
while true; do
  "$BLENDER" --background --python rendre.py -- --sortie "$SORTIE" $GPUOPT --max 12 "$@"
  rc=$?
  [ $rc -eq 0 ] && { echo "Lot termine : $SORTIE"; break; }
  [ $rc -eq 3 ] || { echo "Arret (code $rc) : voir $SORTIE/erreurs.txt"; break; }
done
