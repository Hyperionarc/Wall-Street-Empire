#!/bin/sh
# Producteur cloud : un batch du manifeste cloud, en arrière-plan.  Usage : ./produire_cloud.sh <lot> <candidats> [journal]
# Écrit FIN <lot> dans le journal à la fin (une seule attente suffit). Reprise : les sprites ok sont sautés.
cd "$(dirname "$0")"
PY=${PY:-/root/imggen/venv/bin/python}
$PY batch.py --moteur diffusers --manifeste cloud --lot "$1" --choix-auto "$2"
echo "FIN $1 $(date +%H:%M)"
