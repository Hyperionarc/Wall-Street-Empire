#!/bin/bash
# Fin de chaîne laiterie « dans l'axe » une fois les deux bruts FLUX présents (travail/v8/out/laiterie_v8_ext_901.png et laiterie_v9_int_901.png).
# Lancer le worker FLUX seulement quand la RAM est libre (garde-fou 13 Go) : nohup /root/imggen/venv/bin/python flux_file.py > travail/v2/worker.log &   (la file contient déjà les 2 jobs, ext puis int)
set -e; cd "$(dirname "$0")"; PY=/root/imggen/venv/bin/python; A=../../assets/_apercus/audit
GV=31 NPRE=14 $PY laiterie_axe_chaine.py --brut travail/v8/out/laiterie_v8_ext_901.png 901
GI=11 $PY laiterie_axe_int.py --brut travail/v8/out/laiterie_v9_int_901.png 901
$PY verifier_laiterie_axe_ext.py travail/v8/cand/laiterie_v8_ext_901 ferme_bovins_ext_v8
$PY verifier_laiterie_axe_int.py travail/v8/cand/laiterie_v9_int_901 ferme_bovins_int_v9 travail/v8/cand/laiterie_v8_ext_901 ferme_bovins_ext_v8
python3 auditer_tuiles.py travail/v8/cand/laiterie_v9_int_901/ferme_bovins_int_v9.png --sortie $A/laiterie_v9_int/
python3 auditer_tuiles.py travail/v8/cand/laiterie_v8_ext_901/ferme_bovins_ext_v8.png --sortie $A/laiterie_v8_ext/
$PY livre_laiterie_axe.py 901 901
