#!/usr/bin/env python3
"""Intérieur du poulailler de pondeuses v4 = v3 + UNE zone refaite : calibreuse / table d'emballage / palettes / ouvriers de la salle de calibrage.
Demande de Rémy : « Pourquoi pas des boîtes à œufs ici ? ». Rien d'autre ne change (scenes_poulets_int3.py est importé, pas modifié ; même graine, mêmes poules, même grain).
 1. sortie de chaque voie de la calibreuse : goulotte de la couleur de la voie + boîte à œufs de 6 ou 12 (alvéoles, œufs visibles, couvercle clair relevé) qui se remplit sur une tablette ;
 2. table d'emballage : piles de boîtes de 6 / 12 pleines et FERMÉES (couvercle clair, étiquette bleue), boîtes ouvertes en cours de remplissage, 3 plateaux de 30 ;
 3. ouvriers de la table : le carton générique porté est repeint en PILE DE BOÎTES À ŒUFS (lignes d'empilement, étiquette bleue, œufs visibles sur la boîte du dessus) ;
 4. 3 palettes de grands cartons d'expédition kraft à étiquette (œuf + bande bleue, comme la chambre froide), un carton ouvert par palette montrant des boîtes à œufs.
    /root/imggen/venv/bin/python scenes_poulets_int4.py"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int3 as S3
from scenes_poulets_int3 import P, sh, S, W, H, KX, KZ, FP
BLEU_FR = (70, 120, 180)                           # bleu de la chambre froide (bandeau, porte)
PULPE = (214, 208, 190); PULPE_S = (176, 170, 152)  # pulpe moulée des alvéoles
COUV = (234, 240, 246)                             # couvercle clair
KRAFT = (204, 170, 120)
PE = 0.145                                         # pas des alvéoles (m) ; œuf Ø 0,13 m (exagéré comme les œufs des tapis, pour rester lisible)
HB, HC = 0.09, 0.07                                # hauteur du fond / du couvercle de boîte


class Scene4(S3.Scene3):
    # ---------- boîtes à œufs ----------
    def voile(self, pts, col, alpha):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, y0 = int(min(xs)) - 1, int(min(ys)) - 1
        lay = Image.new('RGBA', (int(max(xs)) - x0 + 2, int(max(ys)) - y0 + 2), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([(x - x0, y - y0) for x, y in pts], fill=tuple(col) + (alpha,)); self.im.alpha_composite(lay, (x0, y0)); self.d = ImageDraw.Draw(self.im)

    def oeuf_alv(self, u, v, z, blanc):
        a = 0.062 * KX * math.sqrt(2) * S; b = a / 2 * 1.05; x, y = P(u, v, z); c = (251, 249, 240) if blanc else (206, 152, 100)
        self.d.ellipse([x - a, y - b - 0.012 * KZ * S, x + a, y + b - 0.012 * KZ * S], fill=c, outline=sh(c, 0.62), width=max(1, S // 2))
        self.d.ellipse([x - a * 0.5, y - b * 0.85 - 0.012 * KZ * S, x - a * 0.05, y - b * 0.3 - 0.012 * KZ * S], fill=(255, 255, 255) if blanc else sh(c, 1.15)); self.eggs += 1

    def boite_oeufs(self, u, v, z, nu, nv, etat, plein=1.0, rnd=None, blancs=0.6):
        """Boîte de nu x nv alvéoles posée en (u, v, z). etat : 'ouverte' (couvercle relevé derrière, remplie à `plein`) ou 'fermee' (couvercle clair translucide + étiquette bleue). Retourne la hauteur totale."""
        rnd = rnd or random.Random(5); lu, lv = nu * PE + 0.04, nv * PE + 0.04; zt = z + HB
        if not hasattr(self, 'boites'): self.boites = []
        self.boites.append(dict(lieu=getattr(self, 'lieu', '?'), nu=nu, nv=nv, etat=etat, u=round(u, 2), v=round(v, 2), z=round(z, 2)))
        self.box(u, u + lu, v, v + lv, z, zt, PULPE, toit=sh(PULPE, 1.05))
        if etat == 'ouverte':                                                                    # couvercle relevé, vu de l'intérieur (clair, translucide)
            pts = [P(u, v + 0.01, zt), P(u + lu, v + 0.01, zt), P(u + lu, v - 0.07, zt + 0.30), P(u, v - 0.07, zt + 0.30)]
            self.poly(pts, (224, 232, 240), sh(COUV, 0.6), 1)
        cells = [(i, j) for i in range(nu) for j in range(nv)]
        for (i, j) in cells:
            cu, cv = u + 0.02 + (i + 0.5) * PE, v + 0.02 + (j + 0.5) * PE; x, y = P(cu, cv, zt); a = 0.066 * KX * math.sqrt(2) * S
            self.d.ellipse([x - a, y - a / 2, x + a, y + a / 2], fill=sh(PULPE_S, 0.62))                          # alvéole creuse
        for (i, j) in sorted(cells, key=lambda t: (t[1], t[0])):
            if rnd.random() < plein: self.oeuf_alv(u + 0.02 + (i + 0.5) * PE, v + 0.02 + (j + 0.5) * PE, zt, rnd.random() < blancs)
        if etat == 'fermee':
            zc = zt + HC                                                                           # couvercle clair : parois translucides, dessus translucide (les œufs se voient dessous)
            self.voile([P(u, v + lv, zt), P(u + lu, v + lv, zt), P(u + lu, v + lv, zc), P(u, v + lv, zc)], (226, 234, 242), 150); self.voile([P(u + lu, v, zt), P(u + lu, v + lv, zt), P(u + lu, v + lv, zc), P(u + lu, v, zc)], (200, 210, 222), 150)
            self.voile([P(u, v, zc), P(u + lu, v, zc), P(u + lu, v + lv, zc), P(u, v + lv, zc)], (244, 248, 252), 95)
            for pts in ([P(u, v + lv, zt), P(u + lu, v + lv, zt), P(u + lu, v + lv, zc), P(u, v + lv, zc)], [P(u, v, zc), P(u + lu, v, zc), P(u + lu, v + lv, zc), P(u, v + lv, zc)], [P(u + lu, v, zt), P(u + lu, v + lv, zt), P(u + lu, v + lv, zc), P(u + lu, v, zc)]): self.d.line(pts + [pts[0]], fill=(120, 130, 142), width=1)
            self.fv(v + lv, u + 0.05 * lu, u + 0.95 * lu, zt + 0.012, zt + 0.045, BLEU_FR)                  # étiquette bleue sur la face avant du couvercle
            return HB + HC
        return HB

    def pile_fermee(self, u, v, z, nu, nv, n, rnd):
        h = 0.0
        for k in range(n): h += self.boite_oeufs(u, v, z + h, nu, nv, 'fermee', 1.0, rnd, blancs=0.55)
        return h

    # ---------- ouvriers : le carton porté devient une pile de boîtes à œufs ----------
    def humain(self, u, v, nom, pose, mir=False, sac=False):
        if pose == 'porte_carton' and not sac and (nom, pose) not in self.hum_lib_oeufs():
            pass
        if pose == 'porte_carton' and not sac and nom in ('f1', 'f2', 'gilet_orange'):
            k = (nom, pose, 'oeufs')
            if k not in self.hum_lib:
                spr, ancre = self.spr_humain(nom, pose); self.hum_lib[k] = (repeint_boites(spr), ancre)
            base = self.hum_lib[(nom, pose)]; self.hum_lib[(nom, pose)] = self.hum_lib[k]
            try: return super().humain(u, v, nom, pose, mir, sac)
            finally: self.hum_lib[(nom, pose)] = base
        return super().humain(u, v, nom, pose, mir, sac)

    def hum_lib_oeufs(self): return ()


def repeint_boites(spr):
    """Repeint le carton porté (région brune connexe, faces claires + face sombre) en pile de boîtes à œufs : couvercle clair, lignes d'empilement, étiquette bleue, œufs sur la face du dessus. Ombrage d'origine conservé ; mains, bras et corps inchangés."""
    a = np.asarray(spr).copy(); r, g, b = [a[..., i].astype(float) for i in range(3)]; Hh, Ww = r.shape
    brun = (a[..., 3] > 200) & (r > 105) & (r >= g) & (g > b) & (r - b > 28) & (r - b < 130) & ~((r > 190) & (g < 130)) & (np.arange(Ww)[None, :] > 40)
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    clair = brun & (lum > 135); lab, n = ndi.label(ndi.binary_opening(clair, iterations=1))
    if n == 0: return spr
    big = lab == (1 + int(np.argmax(ndi.sum(clair, lab, range(1, n + 1)))))
    reg = ndi.binary_dilation(big, iterations=14) & brun & (np.arange(Ww)[None, :] > 40)                                  # carton = partie claire + faces sombres voisines
    sombre = ndi.binary_opening(reg & (lum <= 135) & ~big, iterations=1); lab2, n2 = ndi.label(sombre)
    if n2: sombre = lab2 == (1 + int(np.argmax(ndi.sum(sombre, lab2, range(1, n2 + 1)))))
    m = ndi.binary_closing(big | sombre, iterations=2) & (a[..., 3] > 120) & ~((r > 190) & (g < 130)); m = ndi.binary_fill_holes(m)
    YY, XX = np.mgrid[0:Hh, 0:Ww].astype(float); out = a.copy(); sl = 0.54
    ys, xs = np.nonzero(m); x1 = xs.max()
    sm = m & ~big                                                                                                          # face sombre (gauche-devant)
    if sm.sum() > 30: xc = np.nonzero(sm)[1].max() if False else (np.nonzero(sm)[1].max())
    else: xc = xs.min() + 0.3 * (x1 - xs.min())
    cols = np.nonzero(sm)[1]; rows = np.nonzero(sm)[0]; sel_c = cols >= xc - 2
    yc = rows[sel_c].min() if sel_c.any() else ys.min() + 0.3 * (ys.max() - ys.min()); c0 = yc + sl * xc                           # arête haute de la face droite : y + sl*x = c0
    droite = m & big & (YY + sl * XX >= c0); haut = m & big & (YY + sl * XX < c0); gauche = m & ~droite & ~haut
    fl = np.array((238, 236, 226), np.float32)
    def teinte(msk, base, f=1.0):
        mu = lum[msk].mean() + 1e-6; k = np.clip(lum[msk] / mu * f, 0.6, 1.15); out[msk, :3] = np.clip(np.array(base, np.float32)[None, :] * k[:, None], 0, 255)
    teinte(droite, fl, 0.96); teinte(haut, COUV, 1.0); teinte(gauche, (205, 204, 196), 0.9)
    if droite.sum() > 20:
        c1 = (YY + sl * XX)[droite].max(); lv = lambda i: c0 + (c1 - c0) * i / 4.0; t = YY + sl * XX
        for i in (1, 2, 3):
            ln = droite & (np.abs(t - lv(i)) < 0.8); out[ln, :3] = (118, 124, 134)
        xr0 = (XX[droite]).min(); xr1 = (XX[droite]).max(); et = droite & (t > lv(1) + 1.2) & (t < lv(2) - 1.2) & (XX > xr0 + 0.12 * (xr1 - xr0)) & (XX < xr0 + 0.62 * (xr1 - xr0))
        kk = np.clip(lum / (lum[droite].mean() + 1e-6), 0.8, 1.1); out[et, :3] = np.clip(np.array(BLEU_FR, np.float32)[None, :] * kk[et][:, None], 0, 255)
        et2 = et & (XX > xr0 + 0.16 * (xr1 - xr0)) & (XX < xr0 + 0.30 * (xr1 - xr0)) & (t > lv(1) + 2.6) & (t < lv(2) - 2.6); out[et2, :3] = (246, 246, 240)
    if gauche.sum() > 20:
        t2 = YY - sl * XX; c2 = t2[gauche].min(); c3 = t2[gauche].max()
        for i in (1, 2, 3):
            ln = gauche & (np.abs(t2 - (c2 + (c3 - c2) * i / 4.0)) < 0.8); out[ln, :3] = (110, 116, 126)
    if haut.sum() > 20:                                                                                                     # œufs vus à travers le couvercle du dessus (grille iso)
        p = 5.2; uu = (XX + 2.0 * YY) / (2 * p); vv = (XX - 2.0 * YY) / (2 * p); fu_ = uu - np.floor(uu) - 0.5; fv_ = vv - np.floor(vv) - 0.5
        oe = haut & (fu_ ** 2 + fv_ ** 2 < 0.07); blanc = ((np.floor(uu) + np.floor(vv)) % 3) != 0
        out[oe & blanc, :3] = (250, 247, 238); out[oe & ~blanc, :3] = (204, 148, 96)
    return Image.fromarray(out, 'RGBA')


# ---------------------------------------------------------------- éléments de la zone
CAL_COLS = [(70, 150, 220), (90, 190, 110), (240, 200, 60), (240, 140, 50), (220, 80, 70), (160, 110, 200)]


def sortie_calibreuse(sc):
    """Tablette le long de la face avant de la calibreuse (fixée à la face), une goulotte et une boîte à œufs qui se remplit à la sortie de chacune des 6 voies."""
    def f():
        sc.lieu = 'sortie'; d = sc.d; zt = 0.30; u0, u1, v0, v1 = 41.8, 46.85, 11.7, 12.18
        sc.box(u0, u1, v0, v1, 0.24, zt, (150, 156, 164), toit=(176, 182, 190))
        for uu in (u0 + 0.05, (u0 + u1) / 2, u1 - 0.06): d.line([P(uu, v1 - 0.04, 0.0), P(uu, v1 - 0.04, 0.24)], fill=(96, 102, 110), width=2 * S)      # pieds de la tablette
        plan = [(6, 0.50), (3, 0.67), (6, 0.83), (3, 0.33), (6, 0.25), (3, 0.5)]; rr = random.Random(77)
        for k in range(6):
            a = 41.9 + k * 0.95; nu, pl = plan[k]; col = CAL_COLS[k]
            sc.fv(v1, a, a + 0.8, 0.255, 0.30, col)                                                  # repère de couleur de la voie sur le chant de la tablette
            lu = nu * PE + 0.04; ub = a + (0.8 - lu) / 2 + 0.04
            sc.boite_oeufs(ub, 11.77, zt, nu, 2, 'ouverte', pl, rr)
            pts = [P(a + 0.2, 11.70, 0.78), P(a + 0.6, 11.70, 0.78), P(a + 0.6, 11.97, 0.50), P(a + 0.2, 11.97, 0.50)]                         # goulotte inclinée de la voie vers la boîte
            sc.poly(pts, sh(col, 0.95), sh(col, 0.55), 1); sc.fu(a + 0.6, 11.70, 11.97, 0.50, 0.58, sh(col, 0.7)); sc.fu(a + 0.2, 11.70, 11.97, 0.50, 0.58, sh(col, 0.8))
    return f


def table_emballage(sc):
    def f():
        sc.lieu = 'table'; d = sc.d; rr = random.Random(123)
        sc.box(47.8, 51.6, 9.4, 12.0, 0.0, 0.9, (176, 180, 184), toit=(214, 218, 222))
        sc.fv(12.0, 47.8, 51.6, 0.0, 0.84, (96, 102, 110)); sc.fu(51.6, 9.4, 12.0, 0.0, 0.84, (80, 86, 94))
        for (u, v) in ((48.4, 9.9), (49.6, 9.9), (50.8, 9.9)):                                      # 3 plateaux de 30 œufs (comme en v3)
            sc.top(0.92, u, u + 0.95, v, v + 0.9, (216, 204, 176), (150, 136, 108))
            for i in range(6):
                for j in range(5):
                    x, y = P(u + 0.1 + i * 0.15, v + 0.1 + j * 0.16, 0.93); c = (252, 250, 242) if (i + j) % 3 else (208, 154, 102); r = 2.6 * S; d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c, outline=sh(c, 0.7)); sc.eggs += 1
        z = 0.9
        sc.boite_oeufs(48.0, 10.88, z, 6, 2, 'ouverte', 0.75, rr)                                   # rang 2 (au fond) : boîte en cours de remplissage + piles fermées
        sc.pile_fermee(49.05, 10.88, z, 3, 2, 3, rr); sc.pile_fermee(49.60, 10.88, z, 3, 2, 2, rr)
        sc.pile_fermee(50.15, 10.88, z, 6, 2, 2, rr); sc.boite_oeufs(51.12, 10.88, z, 3, 2, 'ouverte', 0.5, rr)
        sc.pile_fermee(48.0, 11.38, z, 6, 2, 4, rr); sc.pile_fermee(49.0, 11.38, z, 6, 2, 3, rr)    # rang 1 (devant) : piles de boîtes de 12 / de 6 pleines et fermées
        sc.pile_fermee(50.0, 11.38, z, 3, 2, 5, rr); sc.pile_fermee(50.55, 11.38, z, 3, 2, 3, rr); sc.pile_fermee(51.08, 11.38, z, 3, 2, 4, rr)
    return f


def palette_oeufs(sc, u, v, variante):
    """Palette de grands cartons d'expédition kraft (3 couches de 4) à étiquette (œuf + bande bleue) ; un carton du dessus est OUVERT et laisse voir des boîtes à œufs."""
    def f():
        sc.lieu = 'palette'; d = sc.d; sc.box(u, u + 1.2, v, v + 0.8, 0.0, 0.14, (176, 140, 90))
        if not hasattr(sc, 'cartons'): sc.cartons = []
        ouvert = {0: (1, 1), 1: (0, 1), 2: (1, 0)}[variante]                                         # (k, m) du carton ouvert sur la couche du dessus
        for lay in range(3):
            z0, z1 = 0.14 + 0.28 * lay, 0.42 + 0.28 * lay
            for m in range(2):                                                                       # m = 0 rang du fond, m = 1 rang du devant ; on dessine du fond vers le devant
                for k in range(2):
                    cu0 = u + 0.05 + k * 0.57; cu1 = cu0 + 0.52; cv0 = v + 0.04 + m * 0.4; cv1 = cv0 + 0.36
                    if lay == 2 and (k, m) == ouvert:
                        sc.fv(cv0, cu0, cu1, z0, z1, sh(KRAFT, 0.62)); sc.fu(cu0, cv0, cv1, z0, z1, sh(KRAFT, 0.7)); sc.top(z0 + 0.02, cu0, cu1, cv0, cv1, sh(KRAFT, 0.5))            # intérieur du carton
                        rr = random.Random(variante * 11 + 3); nu, nv = (6, 2) if variante != 1 else (3, 2)
                        if nu == 6: sc.pile_fermee(cu0 + 0.03, cv0 + 0.02, z0 + 0.02, 3, 2, 1, rr); sc.boite_oeufs(cu0 + 0.03 + 0.5 - 0.02, cv0 + 0.02, z0 + 0.02, 0 + 3, 2, 'fermee', 1.0, rr)
                        else: sc.pile_fermee(cu0 + 0.03, cv0 + 0.02, z0 + 0.02, 3, 2, 1, rr)
                        sc.fv(cv1, cu0, cu1, z0, z1 - 0.1, KRAFT, sh(KRAFT, 0.5)); sc.fu(cu1, cv0, cv1, z0, z1 - 0.1, sh(KRAFT, 0.66), sh(KRAFT, 0.5))
                        sc.poly([P(cu0, cv1, z1 - 0.1), P(cu1, cv1, z1 - 0.1), P(cu1, cv1 + 0.13, z1 - 0.18), P(cu0, cv1 + 0.13, z1 - 0.18)], sh(KRAFT, 1.04), sh(KRAFT, 0.55), 1)     # rabat avant rabattu vers l'extérieur
                    else:
                        sc.box(cu0, cu1, cv0, cv1, z0, z1, KRAFT, toit=sh(KRAFT, 1.1))
                    sc.cartons.append(dict(palette=variante, couche=lay, k=k, m=m, ouvert=bool(lay == 2 and (k, m) == ouvert), etiquette=m == 1))
                    if m == 1:                                                                       # étiquette (blanc + œuf brun + bande bleue) sur la face avant des cartons du devant
                        zl0, zl1 = z0 + 0.04, z1 - 0.06 if not (lay == 2 and (k, m) == ouvert) else z1 - 0.14
                        sc.fv(cv1, cu0 + 0.07, cu0 + 0.30, zl0, zl1, (246, 244, 238), sh(KRAFT, 0.5)); sc.fv(cv1, cu0 + 0.07, cu0 + 0.30, zl0, zl0 + 0.05, BLEU_FR)
                        x, y = P(cu0 + 0.185, cv1, (zl0 + zl1) / 2 + 0.03); a = 0.03 * KX * math.sqrt(2) * S; d.ellipse([x - a * 0.85, y - a * 1.0 + a * 0.5, x + a * 0.85, y + a * 1.0 + a * 0.5], fill=(206, 150, 98), outline=(120, 84, 52))
        sc.fv(v + 0.8, u, u + 1.2, 0.60, 0.64, BLEU_FR); sc.fu(u + 1.2, v, v + 0.8, 0.60, 0.64, sh(BLEU_FR, 0.75))              # feuillard bleu autour du fardeau
    return f


# ---------------------------------------------------------------- scène
def construire(graine=21, ignore=None):
    S3.Scene3 = Scene4                                                                               # le constructeur de v3 instancie la scène par ce nom
    try: sc = S3.construire(graine, ignore)
    finally: S3.Scene3 = Scene4.__mro__[1]
    gardes = []
    for it in sc.items:
        if it['nom'] == "table d'emballage" or it['nom'] == 'palette de cartons': continue          # remplacés ci-dessous (même emprise)
        gardes.append(it)
    sc.items = gardes
    sc.ajoute((47.8, 51.6, 9.4, 12.0, 0, 1.55), table_emballage(sc), "table d'emballage (boîtes à œufs)")
    sc.ajoute((41.8, 46.85, 11.7, 12.18, 0, 0.8), sortie_calibreuse(sc), 'sorties de la calibreuse (boîtes à œufs)')
    for i, (u, v) in enumerate(((48.2, 4.6), (48.2, 6.5), (45.6, 4.8))): sc.ajoute((u, u + 1.2, v, v + 0.8, 0, 1.0), palette_oeufs(sc, u, v, i), 'palette de cartons d\'œufs')
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items(); return sc


def finaliser(sc, sortie, nom='ferme_poulets_int_v4'):
    return S3.finaliser(sc, sortie, nom)


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int4'); sc = rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = rendre(ignore=cachees); fin, meta = finaliser(sc, out); print('poules retirées :', len(cachees), 'œufs', meta['oeufs'])
