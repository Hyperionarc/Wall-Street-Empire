#!/bin/bash
# Lot FLUX du Mac (spéciaux, tours, équipements) : reprenable, par tranches, sorties PNG dans $U2_RENDUS/sorties/.
#   lancer_mac.sh                        tous les ids de mac/ids_mac.txt (le lot complet)
#   lancer_mac.sh aaa_tw25_a,aaa_eq_police_a      seulement ces ids
#   lancer_mac.sh --generer-seul [ids]   rendus bruts SANS contrôle (sorties/brut/), à contrôler au conteneur
#   lancer_mac.sh --graine-idx 1 --generer-seul ids   2e passe (graine 143) pour les rejets
# Arrêt propre : touch $U2_RENDUS/travail/STOP. Relancer reprend là où c'est resté (état : $U2_RENDUS/travail/etat.json). Un seul lot à la fois (verrou).
set -u
ICI="$(cd "$(dirname "$0")" && pwd)"; FT="$(cd "$ICI/.." && pwd)"; FA="$(cd "$FT/.." && pwd)"
export U2_RENDUS="${U2_RENDUS:-$HOME/Documents/u2-rendus}"
PY="$U2_RENDUS/venv/bin/python"; [ -x "$PY" ] || { echo "venv absent : lancer $ICI/installer.sh d'abord" >&2; exit 2; }
export HF_HOME="$U2_RENDUS/hf" U2_HF_HOME="$U2_RENDUS/hf" HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export U2_DEVICE=mps U2_ROLE=mac U2_THREADS="${U2_THREADS:-8}" U2_RAM_EXIT=4 PYTORCH_ENABLE_MPS_FALLBACK=1
export FLUX_TOUT_TRAVAIL="$U2_RENDUS/travail" U2_EMB_DIR="$U2_RENDUS/travail/emb" TMPDIR="$U2_RENDUS/tmp"
mkdir -p "$FLUX_TOUT_TRAVAIL" "$U2_EMB_DIR" "$TMPDIR" "$U2_RENDUS/sorties/brut"
GENERER=0; IDX=0; ARGS=()
while [ $# -gt 0 ]; do case "$1" in --generer-seul) GENERER=1;; --graine-idx) shift; IDX="$1";; *) ARGS+=("$1");; esac; shift; done
if [ ${#ARGS[@]} -gt 0 ]; then IDS="${ARGS[0]}"; else IDS="$(grep -v '^[[:space:]]*#' "$ICI/ids_mac.txt" | sed 's/#.*//' | tr -d ' \r' | grep -v '^$' | paste -sd, -)"; fi
PREF=""; command -v caffeinate >/dev/null 2>&1 && PREF="caffeinate -i"
N="${N:-6}"
copier_sorties() {
  for d in final_hd; do [ -d "$FLUX_TOUT_TRAVAIL/$d" ] && cp -p "$FLUX_TOUT_TRAVAIL/$d/"*.png "$U2_RENDUS/sorties/" 2>/dev/null; done
  mkdir -p "$U2_RENDUS/sorties/rejets"; [ -d "$FLUX_TOUT_TRAVAIL/rejets" ] && cp -p "$FLUX_TOUT_TRAVAIL/rejets/"*.png "$U2_RENDUS/sorties/rejets/" 2>/dev/null
  [ -f "$FLUX_TOUT_TRAVAIL/etat.json" ] && cp -p "$FLUX_TOUT_TRAVAIL/etat.json" "$U2_RENDUS/sorties/etat_mac.json"; return 0
}
cd "$FA" || exit 1
if [ "$GENERER" = 1 ]; then
  exec $PREF nice -n 10 "$PY" "$ICI/generer_seul.py" --ids "$IDS" --graine-idx "$IDX"
fi
nice -n 10 "$PY" "$FT/orchestrateur.py" jobs                       # jobs.json reconstruit : prompts à jour (l'état n'est pas touché)
while [ ! -e "$FLUX_TOUT_TRAVAIL/STOP" ]; do
  $PREF nice -n 10 "$PY" "$FT/orchestrateur.py" run --moteur diffusers --max "$N" --ids "$IDS"; rc=$?
  copier_sorties
  [ $rc -eq 3 ] && { echo "lot terminé (plus rien d'éligible)"; break; }
  [ $rc -eq 4 ] && { echo "arrêt : garde-fou mémoire (U2_RAM_MAX_MO)"; break; }
  [ $rc -ne 0 ] && { echo "arrêt, code $rc (2 = un autre lot tourne déjà)"; break; }
done
nice -n 10 "$PY" "$FT/orchestrateur.py" etat
