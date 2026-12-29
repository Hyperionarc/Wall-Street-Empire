#!/bin/bash
# CONTENEUR : contrôle (géométrie, détourage, alpha) des rendus bruts venus du Mac (mode --generer-seul). Usage : importer_cote_conteneur.sh DOSSIER_DES_BRUTS
# Attend que le lot en cours libère le verrou (tranche terminée) : réessaie toutes les 60 s, 30 fois au plus. N'interrompt rien.
cd "$(dirname "$0")/../.." || exit 1
PY=${PY:-/root/imggen/venv/bin/python}; export TMPDIR=${TMPDIR:-/dev/shm}
for i in $(seq 1 30); do
  nice -n 10 "$PY" flux_tout/orchestrateur.py importer "$1"; rc=$?
  [ $rc -ne 2 ] && exit $([ $rc -eq 3 ] && echo 0 || echo $rc)
  echo "verrou pris par un lot en cours : nouvel essai dans 60 s ($i/30)"; sleep 60
done
