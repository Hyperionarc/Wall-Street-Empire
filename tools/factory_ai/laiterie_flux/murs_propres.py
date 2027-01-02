"""Remet les vrais murs du decor 3D la ou FLUX a peint du sol ou de la paille dessus.  python murs_propres.py <peint.png> <decor.png> <murs.png> <sortie.png>"""
import sys, numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
p, d, m, s = sys.argv[1:5]; P = Image.open(p).convert('RGB'); al = Image.open(d).convert('RGBA').getchannel('A').resize(P.size, Image.LANCZOS); D = Image.open(d).convert('RGB').resize(P.size, Image.LANCZOS)
M = Image.open(m).convert('L').resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
g = np.random.default_rng(1).normal(0, 1, (P.height // 2, P.width // 2)); G = np.asarray(Image.fromarray(((g * 20) + 128).clip(0, 255).astype(np.uint8)).resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))).astype(np.float32) - 128   # grain d'enduit
A = np.asarray(D).astype(np.float32) * 1.04 + G[..., None] * .35; a = np.asarray(M).astype(np.float32)[..., None] / 255
R = Image.fromarray((np.asarray(P) * (1 - a) + A * a).clip(0, 255).astype(np.uint8)); R.putalpha(al); R.save(s); F = Image.new('RGBA', R.size, (38, 46, 68, 255)); F.alpha_composite(R); R = F.convert('RGB'); R.resize((P.width // 3, P.height // 3), Image.LANCZOS).save(s[:-4] + '.jpg', quality=92); print(R.size)
