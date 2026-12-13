#!/bin/bash
# Chaîne complète du pilote aligné (CPU, en arrière-plan : nohup ./pilote_tout.sh > travail/pilote/tout.log 2>&1 &).
# 1 contrat -> 2 gabarits + FLUX (référence) -> 3 choix automatique (verifier_regles) -> 4 bétail -> 5 règles + imbrication -> 6 jeu (copie de test) + planche
set -e
cd "$(dirname "$0")"
PY=/root/imggen/venv/bin/python
python3 extraire_contrat.py
$PY pilote_gen.py fpig_6x6:42 fpig_6x6:143 usine_petite_f1:42 usine_petite_f1:143 eolienne:42 eolienne:143
$PY - <<'P'
import sys; sys.path.insert(0, '.')
import pilote_choisir as C
C.main('fpig_6x6', [42, 143], suffixe='_sans_porcs')
C.main('usine_petite_f1', [42, 143])
C.main('eolienne', [42, 143])
P
$PY demo_cochons.py fpig_6x6
$PY test_imbrication.py
python3 verifier_regles.py ../../assets/phase2_hd_cloud/pilote --json ../../assets/phase2_hd_cloud/pilote/_apercus/regles_mesurees.json --md ../../assets/phase2_hd_cloud/pilote/_apercus/regles_mesurees.md
T=${1:-/tmp/apercu_jeu}
python3 apercu_jeu.py $T
export NODE_PATH=$(npm root -g) CLIP='{"x":100,"y":90,"width":1100,"height":690}'
node apercu_jeu.js $T/city_avant.html $T/avant.png 2 1.2
node apercu_jeu.js $T/city_apres.html $T/apres.png 6 1.2
python3 planche_pilote.py $T/avant.png $T/apres.png ../../assets/phase2_hd_cloud/pilote/_apercus/pilote_aligne.png
