#!/usr/bin/env python3
"""Vérifie l'installation Mac SANS lancer FLUX : versions, MPS, bfloat16 sur MPS, poids présents dans le cache, bibliothèques du contrôle de géométrie."""
import glob, os, sys
rendus = os.environ.get('U2_RENDUS', os.path.expanduser('~/Documents/u2-rendus')); os.environ.setdefault('HF_HOME', os.path.join(rendus, 'hf')); ok = True
import torch, diffusers, transformers, huggingface_hub
print('python', sys.version.split()[0], '| torch', torch.__version__, '| diffusers', diffusers.__version__, '| transformers', transformers.__version__, '| huggingface_hub', huggingface_hub.__version__)
if not torch.backends.mps.is_available(): print('ERREUR : MPS indisponible'); ok = False
else:
    a = torch.randn(256, 256, device='mps', dtype=torch.bfloat16); b = (a @ a).float().cpu(); print('MPS bfloat16 : ok', tuple(b.shape))
try:
    rep = huggingface_hub.snapshot_download('black-forest-labs/FLUX.2-klein-4B', local_files_only=True)
    f = sorted(os.path.relpath(x, rep) for x in glob.glob(os.path.join(rep, '**', '*.safetensors'), recursive=True)); print('poids :', len(f), 'fichiers', f)
    if len(f) < 5: print('ERREUR : poids incomplets (relancer installer.sh)'); ok = False
except Exception as e: print('ERREUR poids :', repr(e)[:200]); ok = False
for m in ('numpy', 'scipy', 'PIL', 'rapidocr_onnxruntime', 'psutil'):
    try: __import__(m); print(m, 'ok')
    except ImportError: print('MANQUE', m); ok = False
sys.exit(0 if ok else 1)
