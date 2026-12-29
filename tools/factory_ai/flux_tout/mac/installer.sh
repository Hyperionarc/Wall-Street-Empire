#!/bin/bash
# Installe le moteur FLUX.2 klein 4B (diffusers, backend MPS) sous $U2_RENDUS (défaut ~/Documents/u2-rendus) : venv + poids. RIEN d'autre n'est touché.
# Relançable (reprend le téléchargement). Aucun secret : le modèle est Apache 2.0, téléchargement anonyme.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
ICI="$(cd "$(dirname "$0")" && pwd)"
U2_RENDUS="${U2_RENDUS:-$HOME/Documents/u2-rendus}"
VENV="$U2_RENDUS/venv"; export HF_HOME="$U2_RENDUS/hf"
if [[ "$(uname -s)" != "Darwin" || "$(uname -m)" != "arm64" ]]; then echo "ERREUR : Mac Apple Silicon (arm64) exigé. Ici : $(uname -sm)" >&2; exit 2; fi
MAJ="$(sw_vers -productVersion | cut -d. -f1)"
if [[ "$MAJ" -lt 14 ]]; then echo "ERREUR : macOS 14 minimum (roues torch 2.15 / onnxruntime 1.32 macosx_14_0_arm64) ; ici $(sw_vers -productVersion)" >&2; exit 2; fi
command -v uv >/dev/null 2>&1 || { echo "ERREUR : uv absent (https://docs.astral.sh/uv/ : brew install uv)" >&2; exit 3; }
LIBRE_GO="$(df -g "$HOME" | awk 'NR==2{print $4}')"
if [[ "${LIBRE_GO:-0}" -lt 45 ]]; then echo "ERREUR : 45 Go libres nécessaires (poids ~15 Go + venv ~3 Go + sorties) ; libre : ${LIBRE_GO} Go" >&2; exit 4; fi
mkdir -p "$U2_RENDUS" "$HF_HOME"
if [[ ! -x "$VENV/bin/python" ]]; then uv venv --python 3.13 "$VENV"; fi
uv pip install --python "$VENV/bin/python" -r "$ICI/requirements_mac.txt"
# Poids : dépôt black-forest-labs/FLUX.2-klein-4B (transformeur 7,3 Go, encodeur de texte Qwen3 7,5 Go, VAE 0,16 Go, tokenizer). Le fichier monolithique flux-2-klein-4b.safetensors (doublon) et les .jpg sont exclus.
"$VENV/bin/python" - <<'PY'
import os
from huggingface_hub import snapshot_download
p = snapshot_download('black-forest-labs/FLUX.2-klein-4B', ignore_patterns=['flux-2-klein-4b.safetensors', '*.jpg'])
print('poids dans', p)
PY
"$VENV/bin/python" "$ICI/verifier_mps.py"
echo "OK : installation terminée. Lancer : $ICI/lancer_mac.sh"
