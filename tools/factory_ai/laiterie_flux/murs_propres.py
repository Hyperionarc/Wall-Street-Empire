"""Remet les vrais murs du decor 3D la ou FLUX a peint du sol ou de la paille dessus.  python murs_propres.py <peint.png> <decor.png> <murs.png> <sortie.png>"""
import sys, numpy as np
from scipy import ndimage as ND
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
p, d, m, s = sys.argv[1:5]; P = Image.open(p).convert('RGB'); al = Image.open(d).convert('RGBA').getchannel('A').resize(P.size, Image.LANCZOS); D = Image.open(d).convert('RGB').resize(P.size, Image.LANCZOS)
m0 = np.asarray(Image.open(m).convert('L')) > 127; L0 = Image.fromarray(m0); w0, h0 = L0.size
def petit(im): return np.asarray(im.resize((w0, h0), Image.LANCZOS)).astype(np.float32)
for i in range(1, 15): m0 = m0 | np.pad(m0, ((i, 0), (0, 0)))[:-i]                                     # le bas du mur et sa plinthe aussi
def bleu(a): return (a[..., 2] - a[..., 0] > 28) & (a.mean(2) < 135)
b = ND.binary_opening(bleu(petit(P)), iterations=1); vrai = ND.binary_dilation(bleu(petit(D)), iterations=9); l, n = ND.label(ND.binary_dilation(b, iterations=3)); faux = [i for i in range(1, n + 1) if b[l == i].sum() > 25 and not vrai[l == i].any()] if n < 400 else []
F0 = ND.binary_dilation(np.isin(l, faux), iterations=9, structure=np.ones((3, 3))); F0 |= np.pad(F0, ((0, 8), (0, 0)))[8:]; print(len(faux), 'ouvriers inventes effaces')   # personnages que FLUX a ajoutes
M = Image.fromarray(((m0 | F0) * 255).astype(np.uint8)).resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
g = np.random.default_rng(1).normal(0, 1, (P.height // 2, P.width // 2)); G = np.asarray(Image.fromarray(((g * 20) + 128).clip(0, 255).astype(np.uint8)).resize(P.size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(1))).astype(np.float32) - 128   # grain d'enduit
A = np.asarray(D).astype(np.float32) * 1.04 + G[..., None] * .35; a = np.asarray(M).astype(np.float32)[..., None] / 255
R = Image.fromarray((np.asarray(P) * (1 - a) + A * a).clip(0, 255).astype(np.uint8)); R.putalpha(al); R.save(s); F = Image.new('RGBA', R.size, (38, 46, 68, 255)); F.alpha_composite(R); R = F.convert('RGB'); R.resize((P.width // 3, P.height // 3), Image.LANCZOS).save(s[:-4] + '.jpg', quality=92); print(R.size)
