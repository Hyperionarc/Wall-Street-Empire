#!/bin/bash
# Grand lot reprenable, par tranches de N images (l'encodage des textes de 150 jobs d'un coup remplirait le disque : 7,9 Mo par texte).
# Conteneur :  cd tools/factory_ai && nohup flux_tout/lot.sh > flux_tout/travail/lot.log 2>&1 &      Arrêt propre : touch flux_tout/travail/STOP
# Mac        :  MOTEUR=mflux flux_tout/lot.sh   (interpréteur : PY=.venv/bin/python)
cd "$(dirname "$0")/.." || exit 1
PY=${PY:-/root/imggen/venv/bin/python}; MOTEUR=${MOTEUR:-diffusers}; N=${N:-12}
export TMPDIR=${TMPDIR:-/dev/shm}
while [ ! -e flux_tout/travail/STOP ]; do
  nice -n 10 "$PY" flux_tout/orchestrateur.py run --moteur "$MOTEUR" --max "$N" "$@"; rc=$?
  nice -n 10 "$PY" flux_tout/orchestrateur.py decouper          # poses de vache : détourage BiRefNet entre deux tranches FLUX (jamais ensemble : RAM)
  nice -n 10 "$PY" flux_tout/orchestrateur.py planche_finale > flux_tout/travail/familles.log 2>&1      # travail/planche.png + travail/etat_familles.txt (ok / a_revoir par lot) à chaque tranche
  [ $rc -eq 3 ] && { echo "lot terminé (plus rien d'éligible)"; break; }
  [ $rc -ne 0 ] && { echo "arrêt, code $rc"; break; }
done
