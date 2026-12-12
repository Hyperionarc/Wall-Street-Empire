#!/bin/sh
# Priorité patron : parcelles d'élevage grande échelle sans animaux + animaux isolés, puis le reste de l'intérieur (i1c, i1a2). Un seul processus à la fois.
cd "$(dirname "$0")"
PY=${PY:-/root/imggen/venv/bin/python}
B="$PY batch.py --moteur diffusers --manifeste cloud"
$B --seul fchicken --tour 1 --choix-auto 3 --forcer; echo "FIN fchicken $(date +%H:%M)"
$B --lot f2b --choix-auto 3; echo "FIN f2b $(date +%H:%M)"
$B --seul fcattle --seul fpig --seul fsheep --tour 1 --choix-auto 3 --forcer; echo "FIN f2c $(date +%H:%M)"
$B --lot i1c --choix-auto 3; echo "FIN i1c $(date +%H:%M)"
$B --lot i1a2 --choix-auto 3; echo "FIN i1a2 $(date +%H:%M)"
echo "FIN CHAINE $(date +%H:%M)"
