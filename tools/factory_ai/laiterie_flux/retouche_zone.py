"""Repeint UNE zone du decor avec une consigne precise (FLUX.2 klein 4B, Mac).  python retouche_zone.py <image.png> <x> <y> <l> <h> <graine> <sortie.png> "<consigne>" """
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.environ['U2_RENDUS']; os.environ['HF_HOME'] = R + '/hf'; os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
import gc, numpy as np, torch
from PIL import Image, ImageFilter
from diffusers import Flux2KleinPipeline
REPO = R + '/hf/hub/models--black-forest-labs--FLUX.2-klein-4B/snapshots/e7b7dc27f91deacad38e78976d1f2b499d76a294'
f, x, y, l, h, g, s, t = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7], sys.argv[8]; I = Image.open(f).convert('RGBA'); Z = I.crop((x, y, x + l, y + h)); L = int(os.environ.get('LARGEUR', 1296)); k = L / l; W, H = L, round(h * k) // 16 * 16
p = Flux2KleinPipeline.from_pretrained(REPO, transformer=None, vae=None, torch_dtype=torch.bfloat16); p.to('mps')
with torch.no_grad(): e = p.encode_prompt(prompt=t, device='mps', num_images_per_prompt=1)[0].to(torch.bfloat16).cpu()
del p; gc.collect(); torch.mps.empty_cache(); p = Flux2KleinPipeline.from_pretrained(REPO, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); p.to('mps')
with torch.no_grad(): o = p(image=Z.convert('RGB').resize((W, H), Image.LANCZOS), prompt_embeds=e.to('mps'), height=H, width=W, guidance_scale=1.0, num_inference_steps=4, generator=torch.Generator('cpu').manual_seed(g)).images[0]
o.save(s[:-4] + '_zone.jpg', quality=92); m = Image.new('L', (l, h), 0); m.paste(255, (40, 40, l - 40, h - 40)); m = m.filter(ImageFilter.GaussianBlur(16)); C = Z.convert('RGB'); C.paste(o.convert('RGB').resize((l, h), Image.LANCZOS), (0, 0), m); C.putalpha(Z.getchannel('A')); I.paste(C, (x, y)); I.save(s); print('fini', flush=True)
