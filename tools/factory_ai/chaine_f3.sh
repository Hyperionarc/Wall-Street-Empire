#!/bin/sh
# Après chaine_f2 : 2e tour d'améliorations (prompts_cloud.json, variante 2), puis comparaison à la main avant/après (--retenir pour rétablir l'ancien rendu).
cd "$(dirname "$0")"
PY=${PY:-/root/imggen/venv/bin/python}
B="$PY batch.py --moteur diffusers --manifeste cloud"
until grep -aq "^FIN CHAINE" /tmp/claude-0/s/008671911035/scratchpad/journal_f2.log; do sleep 10; done
$B --seul convoyeur_vide_coin_sw --tour 1 --choix-auto 3 --forcer; echo "FIN sw $(date +%H:%M)"
$B --seul fsheep --seul fchicken --tour 2 --choix-auto 3 --forcer; echo "FIN t2 $(date +%H:%M)"
echo "FIN CHAINE3 $(date +%H:%M)"
