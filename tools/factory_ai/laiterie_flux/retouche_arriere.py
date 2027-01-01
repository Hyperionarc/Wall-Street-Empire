"""Vue de derriere : rebouche les deux trous dans les cuisses et adoucit l'ombre noire le long de la queue.  python retouche_arriere.py <entree> <sortie>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
im = Image.open(sys.argv[1]).convert('RGB'); a = np.asarray(im).astype(np.float32)
def masque(f):
    m = Image.new('L', im.size, 0); f(ImageDraw.Draw(m)); return np.asarray(m) > 0
def boucher(a, m, dec):                                        # fond lisse prolonge depuis le bord + grain du poil pris a cote
    b = a.copy(); b[m] = a[~m & np.asarray(Image.fromarray(m).filter(ImageFilter.MaxFilter(9)))].mean(0)
    for _ in range(900): b[m] = (.25 * (np.roll(b, 1, 0) + np.roll(b, -1, 0) + np.roll(b, 1, 1) + np.roll(b, -1, 1)))[m]
    fl = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32); g = np.roll(a - fl, dec, (0, 1)); b[m] += g[m]
    d = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255; return b * d + a * (1 - d)
a = boucher(a, masque(lambda d: d.ellipse((268, 446, 296, 486), fill=255)), (-46, -40))
a = boucher(a, masque(lambda d: d.ellipse((194, 412, 211, 444), fill=255)), (40, -2))
a = boucher(a, masque(lambda d: d.ellipse((291, 358, 313, 384), fill=255)), (-4, 34))
z = masque(lambda d: d.polygon([(292, 380), (306, 392), (284, 440), (282, 520), (300, 600), (268, 560), (244, 520), (244, 440), (262, 400)], fill=255))
lum = a.mean(2); s = np.clip((78 - lum) / 45, 0, 1) * z; s = np.asarray(Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255
a = a * (1 - .42 * s) + np.array([104, 54, 22], np.float32) * .42 * s                                # ombre brune au lieu de noire
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(sys.argv[2])
