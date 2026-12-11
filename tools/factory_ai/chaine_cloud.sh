#!/bin/sh
# Enchaîne des batchs cloud l'un après l'autre (un seul rendu à la fois). Usage : ./chaine_cloud.sh p2b p2c p3a ...  (chaque lot : N=3 max, le manifeste limite à 1-3 par sprite)
cd "$(dirname "$0")"
for lot in "$@"; do ./produire_cloud.sh "$lot" 3; done
echo "FIN CHAINE $(date +%H:%M)"
