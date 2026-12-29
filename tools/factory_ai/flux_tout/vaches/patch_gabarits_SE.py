#!/usr/bin/env python3
"""Corrige les gabarits SE (audit AUDIT_VACHES_V3) :
 1. bosse de hanche (os de la hanche lointaine) qui dépasse la ligne du dos : FLUX la peint en nageoire à sommet blanc -> la bosse est retirée (alpha + RGB) ;
 2. queue : cachée derrière la croupe dans la vue SE (seule la touffe dépasse) -> on dessine une queue sombre qui longe le bord gauche de la croupe jusqu'à une touffe blanche (sauf couchee).
Originaux sauvegardés dans refs/avant_patch_SE/ ; idempotent (repart de l'original).  python3 vaches/patch_gabarits_SE.py"""
import os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(ICI, 'refs'); S = os.path.join(R, 'avant_patch_SE'); os.makedirs(S, exist_ok=True)
POSES = ['debout', 'broute', 'marchef0', 'marchef6', 'couchee']
CORDE = {'debout': (404, 470), 'broute': (404, 470), 'marchef0': (404, 470), 'marchef6': (404, 470), 'couchee': (410, 470)}


def top(al, x): return int(np.argmax(al[:, x])) if al[:, x].any() else None


def main():
    for p in POSES:
        for suf in ('', '_alpha'):
            f = os.path.join(R, f'gab_{p}_SE_r01{suf}.png'); o = os.path.join(S, os.path.basename(f))
            if not os.path.exists(o): shutil.copy(f, o)
        im = Image.open(os.path.join(S, f'gab_{p}_SE_r01.png')).convert('RGB'); al_im = Image.open(os.path.join(S, f'gab_{p}_SE_r01_alpha.png')).convert('RGBA')
        sil = np.asarray(al_im)[..., 3] > 127; xa, xb = CORDE[p]
        # xb : colonne où le bord du dos retombe après la bosse (saut de plus de 10 px)
        ya = top(sil, xa); yb = None
        for x in range(xa + 30, xa + 90):
            if top(sil, x + 1) - top(sil, x) > 10: xb = x + 1; yb = top(sil, x + 1); break
        if yb is None: print(p, 'bosse non trouvée'); continue
        yy, xx = np.mgrid[0:sil.shape[0], 0:sil.shape[1]]
        ligne = ya + (xx - xa) * (yb - ya) / float(xb - xa); zone = (xx >= xa) & (xx <= xb) & (yy < ligne + 1.0)
        a = np.asarray(im).copy(); al = np.asarray(al_im).copy()
        retire = zone
        a[retire] = 205; al[retire] = 0
        print(p, 'chorde', (xa, ya), (xb, yb), int(retire.sum()), 'px')
        im2 = Image.fromarray(a, 'RGB'); al2 = Image.fromarray(al, 'RGBA')
        if p != 'couchee':                                    # queue : trait sombre du haut de la croupe jusqu'à une touffe blanche sous le jarret
            for img, est_alpha in ((im2, False), (al2, True)):
                S4 = 4; W, H = img.size; lay = Image.new('RGBA', (W * S4, H * S4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
                pts = [(286, 168), (279, 190), (274, 222), (264, 255), (258, 295), (259, 335)]
                d.line([(x * S4, y * S4) for x, y in pts], fill=(58, 58, 60, 255), width=9 * S4, joint='curve')
                d.ellipse([(251 * S4, 330 * S4), (273 * S4, 385 * S4)], fill=(236, 234, 228, 255))
                lay = lay.resize((W, H), Image.LANCZOS)
                if est_alpha:
                    base = np.asarray(img).astype(float); l = np.asarray(lay).astype(float); k = l[..., 3:4] / 255.0
                    out = base.copy(); out[..., :3] = base[..., :3] * (1 - k) + l[..., :3] * k; out[..., 3:4] = np.maximum(base[..., 3:4], l[..., 3:4]); img_out = Image.fromarray(out.astype(np.uint8), 'RGBA'); al2 = img_out
                else:
                    img2 = img.convert('RGBA'); img2.alpha_composite(lay); im2 = img2.convert('RGB')
        im2.save(os.path.join(R, f'gab_{p}_SE_r01.png')); al2.save(os.path.join(R, f'gab_{p}_SE_r01_alpha.png'))


if __name__ == '__main__': main()
