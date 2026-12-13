#!/usr/bin/env python3
"""Ferme de bovins v2, ETAPE 1 : image de base SANS vaches peintes. Les vaches de FLUX (formes molles, taches incohérentes) sont détectées par la couleur
(tout ce qui n'est pas de l'herbe dans le pré), effacées, et le pré est reconstruit par patchs d'herbe copiés le LONG de l'axe u du bâtiment (même lumière, mêmes
bandes d'ombre). Puis : détourage propre au losange (bosses de vaches coupées au bord), dalle de la cuve et rampe regrainées.
Sortie : travail/v3/bovins_base/ferme_bovins_ext_v2_base.png (+ _meta).    /root/imggen/venv/bin/python vaches_v2_base.py"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
T3 = os.path.join(ICI, 'travail', 'v3'); RACINE = os.path.abspath(os.path.join(ICI, '..', '..'))
SRC = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'ferme_bovins_ext.png')
H, W = 640, 1024
YY, XX = np.mgrid[0:H, 0:W]


def pmask(pts):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return np.asarray(m) > 0


def ell(cx, cy, rx, ry): return (((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2) < 1


# zones fixes (mesurées sur l'image livrée, vues quadrillées)
PRE = pmask([(338, 222), (512, 120), (992, 380), (905, 425), (740, 448), (728, 420), (640, 360), (590, 352)])
AUGES = pmask([(548, 238), (578, 228), (632, 256), (632, 274), (610, 278), (550, 250)]) | pmask([(766, 318), (784, 312), (817, 334), (817, 344), (792, 351), (768, 331)])
GRAVIER = pmask([(880, 358), (922, 360), (920, 378), (880, 430), (790, 456), (770, 440), (850, 405)])
PARLOIR = ell(617, 412, 116, 63)
BANDE = [ell(592, 180, 9, 7), ell(656, 214, 10, 6), ell(836, 300, 10, 7), ell(935, 358, 16, 14)]       # vaches à cheval sur la clôture (repérées à la main)
LOSANGE_INT = ndi.binary_erosion(pmask([(512, 136), (992, 376), (512, 616), (32, 376)]), iterations=3)
BORD_HD = (YY - (136 + (XX - 512) * 0.5)) < 8                                    # arête haut-droite (v = 0) : clôture


def masque_vaches(rgba):
    a = np.asarray(rgba); rgb = a[..., :3]; al = a[..., 3] > 200
    lab = rgb2lab(rgb / 255.0); L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    ch = np.hypot(A, B); hue = np.degrees(np.arctan2(B, A))
    herbe = (hue >= 93) & (hue <= 140) & (ch >= 7.5)
    ali = LOSANGE_INT
    brut = PRE & ali & ~BORD_HD & ~herbe & ~AUGES & ~GRAVIER & ~PARLOIR
    cow = ndi.binary_opening(brut, iterations=1)
    for (cx, cy, rx, ry) in [(586, 268, 11, 9), (552, 227, 4, 4), (522, 160, 5, 5)]: cow |= ell(cx, cy, rx, ry) & ~AUGES
    cow = ndi.binary_fill_holes(ndi.binary_closing(cow, iterations=3)); cow = ndi.binary_opening(cow, iterations=2)
    lb, n = ndi.label(ndi.binary_dilation(cow, iterations=2)); ar = ndi.sum(cow, lb, range(1, n + 1))
    cow &= np.isin(lb, [i + 1 for i in range(n) if ar[i] > 40])
    cow |= brut & ndi.binary_dilation(cow, iterations=9)                      # pattes fines et museaux
    for e in BANDE: cow |= e & ~AUGES
    return cow


def etendre(cow, rgb=None):
    """vache + ombre portée (vers le bas et la droite) + liseré anti-aliasing."""
    d = ndi.binary_dilation(cow, structure=ndi.generate_binary_structure(2, 2), iterations=4)
    sh = np.roll(np.roll(ndi.binary_dilation(cow, iterations=3), 4, axis=0), 3, axis=1)
    dd = (d | sh) & PRE & ~AUGES & ~GRAVIER & ~PARLOIR & ~BORD_HD
    for e in BANDE: dd |= ndi.binary_dilation(e, iterations=4) & LOSANGE_INT
    if FORCE is not None: dd |= FORCE
    if rgb is not None:                                                         # ombres portées : creux de luminance autour des vaches
        Lc = rgb2lab(rgb / 255.0)[..., 0]; bg = ndi.median_filter(Lc[::2, ::2], size=17); bg = np.kron(bg, np.ones((2, 2)))[:H, :W]
        creux = (Lc < bg - 6) & ndi.binary_dilation(cow, structure=ndi.generate_binary_structure(2, 2), iterations=14) & PRE & ~AUGES & ~PARLOIR & ~GRAVIER & ~BORD_HD & ((YY - (136 + (XX - 512) * 0.5)) >= 22)
        creux = ndi.binary_opening(creux, iterations=1)
        dd |= ndi.binary_dilation(creux, iterations=2) & PRE & ~AUGES & ~BORD_HD
    return dd


MQ = []


def remplir(rgb, D, graine=5, P=16):
    """Reconstruit l'herbe dans D par patchs copiés le long de u (décalage multiple de (2, 1) px) ; choisit le patch qui colle le mieux au contexte connu."""
    rnd = np.random.RandomState(graine); rgb = rgb.astype(float)
    lab = rgb2lab(np.clip(rgb, 0, 255) / 255.0); ch = np.hypot(lab[..., 1], lab[..., 2]); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    herbe = (hue >= 93) & (hue <= 140) & (ch >= 7.5)
    interdit = ndi.binary_dilation(D, iterations=5)
    dd_ = YY - (136 + (XX - 512) * 0.5)
    bon = (herbe | (dd_ < 26)) & (ALPHA | (dd_ < 26)) & ~ndi.binary_dilation(AUGES, iterations=4) & ~ndi.binary_dilation(GRAVIER | PARLOIR, iterations=4)
    fr = ndi.uniform_filter(bon.astype(float), size=P, mode='constant'); fi = ndi.uniform_filter((~interdit).astype(float), size=P, mode='constant')
    valide = None
    known = ~D; acc = np.zeros((H, W, 3)); wt = np.zeros((H, W))
    w1 = np.hanning(P + 2)[1:-1]; win = np.outer(w1, w1)
    pas = P // 2; ys, xs = np.nonzero(D); cands = [(2 * m - 2 * q, m + q, q) for m in range(-170, 171) for q in range(-10, 11) if abs(m) >= 3]
    manque = 0; cands0 = [c for c in cands if c[2] == 0]
    for yb in range(max(0, ys.min() - P), min(H - P, ys.max() + 1), pas):
        for xb in range(max(0, xs.min() - P), min(W - P, xs.max() + 1), pas):
            t = (slice(yb, yb + P), slice(xb, xb + P))
            if not D[t].any(): continue
            kn = known[t]; best = None; dc = dd_[yb + P // 2, xb + P // 2]
            CL = cands0 if dc < 24 else cands
            for k in rnd.permutation(len(CL))[:700]:
                dx, dy, q = CL[k]; y2, x2 = yb + dy, xb + dx
                if (dc < 24 and q != 0) or (dc >= 24 and dd_[min(H - 1, max(0, y2 + P // 2)), min(W - 1, max(0, x2 + P // 2))] < 24): continue
                if y2 < 0 or x2 < 0 or y2 + P > H or x2 + P > W: continue
                if fr[y2 + P // 2, x2 + P // 2] < 0.95 or fi[y2 + P // 2, x2 + P // 2] < 0.999: continue
                if kn.sum() == 0: cost = rnd.rand()
                else: cost = float((((rgb[y2:y2 + P, x2:x2 + P] - rgb[t]) ** 2).sum(axis=2) * kn).sum() / kn.sum())
                if best is None or cost < best[0]: best = (cost, y2, x2)
            if best is None:
                for k in rnd.permutation(len(CL))[:900]:
                    dx, dy, q = CL[k]; y2, x2 = yb + dy, xb + dx
                    if y2 < 0 or x2 < 0 or y2 + P > H or x2 + P > W: continue
                    if (dc < 24 and q != 0) or (dc >= 24 and dd_[min(H - 1, max(0, y2 + P // 2)), min(W - 1, max(0, x2 + P // 2))] < 24): continue
                    if fr[y2 + P // 2, x2 + P // 2] < 0.85 or fi[y2 + P // 2, x2 + P // 2] < 0.93: continue
                    cost = 1e9 if kn.sum() == 0 else float((((rgb[y2:y2 + P, x2:x2 + P] - rgb[t]) ** 2).sum(axis=2) * kn).sum() / kn.sum())
                    if best is None or cost < best[0]: best = (cost, y2, x2)
            if best is None: manque += 1; MQ.append((xb, yb)); continue
            _, y2, x2 = best
            acc[t] += rgb[y2:y2 + P, x2:x2 + P] * win[..., None]; wt[t] += win
            known[t] |= wt[t] > 0.35
    tex = acc / np.maximum(wt, 1e-6)[..., None]
    couvert = wt > 0.05
    m = ndi.gaussian_filter((D & couvert).astype(float), 1.4); m = np.where(ndi.binary_dilation(D, iterations=2), m, 0)
    out = rgb * (1 - m[..., None]) + tex * m[..., None]
    return out, int(manque), int((D & ~couvert).sum())


def losange_propre(a):
    """Alpha = losange exact + bords de clôture utiles ; supprime les bosses (vaches / herbe) qui dépassent l'arête haute."""
    return a


def clone_bande(rgb, zone, mmin=-150, mmax=-50):
    """Remplace `zone` (bande de clôture) par le même tronçon décalé le long de u ((2m, m) px : même d, même éclairage), m choisi pour que l'anneau colle."""
    rgb = rgb.astype(float); ring = ndi.binary_dilation(zone, iterations=4) & ~zone; ys, xs = np.nonzero(zone); ry, rx = np.nonzero(ring); best = None
    for m in range(mmin, mmax + 1):
        if abs(m) < 30: continue
        if ys.max() + m >= H or xs.max() + 2 * m >= W or ry.max() + m >= H or rx.max() + 2 * m >= W: continue
        if ys.min() + m < 0 or xs.min() + 2 * m < 0 or ry.min() + m < 0 or rx.min() + 2 * m < 0: continue
        c = float(((rgb[ry, rx] - rgb[ry + m, rx + 2 * m]) ** 2).sum(axis=1).mean())
        if best is None or c < best[0]: best = (c, m)
    m = best[1]; new = rgb.copy(); new[ys, xs] = rgb[ys + m, xs + 2 * m]
    f = ndi.gaussian_filter(zone.astype(float), 1.3)[..., None]; return rgb * (1 - f) + new * f, best


VB_AUGES_D = None
DIAMANT = pmask([(512, 136), (992, 376), (512, 616), (32, 376)])


def texture_rampe(a, graine=11):
    """La rampe / quai de la cuve est un aplat gris (écart-type 0,2) : on lui donne le grain du béton (3 échelles) et des joints de dilatation tous les 3 m."""
    rgb = a[..., :3].astype(float); lab = rgb2lab(rgb / 255.0); L = lab[..., 0]; ch = np.hypot(lab[..., 1], lab[..., 2])
    sd = np.sqrt(np.maximum(ndi.uniform_filter(L ** 2, 5) - ndi.uniform_filter(L, 5) ** 2, 0))
    m = (sd < 0.9) & (ch < 9) & (L > 55) & (L < 85) & (XX > 440) & (XX < 640) & (YY > 520) & (a[..., 3] > 200); m = ndi.binary_opening(m, iterations=2)
    lb, n = ndi.label(m); ar = ndi.sum(m, lb, range(1, n + 1)); r = lb == (int(np.argmax(ar)) + 1); r = ndi.binary_dilation(r, iterations=1) & (a[..., 3] > 200)
    rnd = np.random.RandomState(graine); g = lambda s_: ndi.gaussian_filter(rnd.randn(H, W), s_)
    bruit = 2.6 * g(0.8) / g(0.8).std() * 0.6 + 2.0 * g(2.5) / (g(2.5).std() + 1e-9) * 0.5 + 1.6 * g(10) / (g(10).std() + 1e-9) * 0.4
    bruit = 2.0 * (lambda g: g / g.std())(ndi.gaussian_filter(rnd.randn(H, W), 0.7)) + 1.6 * (lambda g: g / g.std())(ndi.gaussian_filter(rnd.randn(H, W), 2.5)) + 1.4 * (lambda g: g / g.std())(ndi.gaussian_filter(rnd.randn(H, W), 10))
    # joints : lignes u = cste et v = cste tous les 3 m (repère du jeu, kx = 8,008 ; ky = 4,004)
    s_ = (YY - 136) / 4.004; d_ = (XX - 512) / 8.008; u = (s_ + d_) / 2; v = (s_ - d_) / 2
    joint = (np.minimum(np.abs(((u + 1.5) % 3.0) - 1.5), np.abs(((v + 1.5) % 3.0) - 1.5)) < 0.09).astype(float)
    joint = ndi.gaussian_filter(joint, 0.6)
    out = rgb.copy(); k = r[..., None]
    out = np.where(k, np.clip(rgb + bruit[..., None] * 1.0 - 9.0 * joint[..., None] + np.array([1.5, 0.8, -1.5]), 0, 255), out)
    a = a.copy(); a[..., :3] = out.astype('uint8'); return a, int(r.sum())


def grain_plats(a, graine=21):
    """Zones plates (écart-type local < 1 sur 9x9 : crépi de la salle de traite, aplats de toit) : grain fin + traînées verticales sur les murs, grain fin sur les toits ; la moyenne ne bouge pas."""
    rgb = a[..., :3].astype(float); lab = rgb2lab(rgb / 255.0); L = lab[..., 0]; al = ndi.binary_erosion(a[..., 3] > 200, iterations=5)
    sd = np.sqrt(np.maximum(ndi.uniform_filter(L ** 2, 9) - ndi.uniform_filter(L, 9) ** 2, 0))
    plat = (sd < 1.15) & al & ~VB_AUGES_D
    plat = ndi.binary_opening(plat, iterations=1); lb, n = ndi.label(ndi.binary_closing(plat, iterations=2)); ar = ndi.sum(plat, lb, range(1, n + 1))
    z = np.isin(lb, [i + 1 for i, v in enumerate(ar) if v >= 60]) & plat
    rnd = np.random.RandomState(graine)
    nz = lambda sx, sy: (lambda g: g / (g.std() + 1e-9))(ndi.gaussian_filter(rnd.randn(H, W), (sy, sx)))
    mur = lab[..., 2] > 6
    fin = 1.5 * nz(0.7, 0.7) + 0.9 * nz(2.5, 2.5)
    stries = 1.5 * nz(0.7, 7.0) + 0.6 * nz(0.6, 18.0)
    bruit = np.where(mur, fin * 0.8 + stries, fin)
    f = ndi.gaussian_filter(z.astype(float), 1.5)[..., None]
    clair = ndi.gaussian_filter((z & (L > 88)).astype(float), 3.0)[..., None]                 # crépi presque blanc : le bruit sortirait de la plage, on le ramène à un crème (-6 %)
    rgb = rgb * (1 - 0.065 * clair)
    out = np.clip(rgb + bruit[..., None] * f * np.array([1.0, 1.0, 0.95]), 0, 255)
    o = a.copy(); o[..., :3] = out.astype('uint8'); return o, int(z.sum())


def alpha_propre(a):
    """Le sol est un losange exact : l'herbe, les vaches ou l'ombre qui dépassent l'arête sont retirées ; on garde ce qui est dressé (bâtiments, silo, clôture dans 12 px de l'arête haute)."""
    al = a[..., 3] > 200; rgb = a[..., :3]; lab = rgb2lab(rgb / 255.0); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])); ch = np.hypot(lab[..., 1], lab[..., 2])
    dehors = al & ~ndi.binary_dilation(DIAMANT, iterations=1)
    herbe = (hue >= 80) & (hue <= 150) & (ch >= 6)
    dd = YY - (136 + (XX - 512) * 0.5)
    ret = dehors & herbe
    ret |= dehors & (XX > 512) & (dd < -12)                                    # au-dessus de l'arête haute-droite : rien (clôture comprise au-delà de 12 px)
    ret |= dehors & (XX <= 520) & (YY < 200) & (XX > 380)                      # pointe haute : plus rien d'autre que le sol
    ret |= dehors & (XX > 512) & (ch < 9) & (lab[..., 0] < 35) & (dd < 3)
    out = a.copy(); out[ret, 3] = 0
    # petits îlots restants hors losange
    lb, n = ndi.label(out[..., 3] > 200); ar = ndi.sum(out[..., 3] > 200, lb, range(1, n + 1))
    for i in range(n):
        if ar[i] < 200: out[lb == i + 1, 3] = 0
    return out, int(ret.sum())


def base(graine=5):
    rgba = Image.open(SRC).convert('RGBA'); a = np.asarray(rgba).copy()
    global ALPHA, BANDE, FORCE, DOS; ALPHA = ndi.binary_erosion(a[..., 3] > 200, iterations=2)
    lab = rgb2lab(a[..., :3] / 255.0); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])); ch = np.hypot(lab[..., 1], lab[..., 2])
    dd = YY - (136 + (XX - 512) * 0.5); box = np.zeros((H, W), bool); box[256:278, 574:602] = True
    FORCE = None; DOS = ndi.binary_dilation(box & (hue < 75) & (ch > 12) & (lab[..., 0] < 40), iterations=2) & box      # dos de vache derrière l'auge (retouché plus bas)
    FORCE = ndi.binary_dilation(DOS, iterations=3) & ~AUGES
    bt = np.zeros((H, W), bool); bt[344:392, 896:980] = True; FORCE |= bt & (dd >= 14) & LOSANGE_INT & ~ndi.binary_dilation(GRAVIER, iterations=2)
    b2 = np.zeros((H, W), bool); b2[336:380, 912:962] = True; FORCE |= b2 & (dd >= -2) & ~ndi.binary_dilation(GRAVIER, iterations=2)   # extrémité droite de la clôture (vache coupée par l'arête)
    cow = masque_vaches(rgba); D = etendre(cow, None); D0 = D.copy(); info = dict(vaches_px=int(cow.sum()), efface_px=int(D.sum())); bande = BANDE
    for it in range(3):
        out, manque, reste = remplir(a[..., :3], D, graine + it)
        a[..., :3] = np.clip(out, 0, 255).astype('uint8'); info[f'passe{it}'] = (int(D.sum()), manque, reste)
        BANDE = []; c2 = masque_vaches(Image.fromarray(a, 'RGBA')) & ((YY - (136 + (XX - 512) * 0.5)) >= 22); D = etendre(c2, None) & ((YY - (136 + (XX - 512) * 0.5)) >= 20) & ~ndi.binary_erosion(D0 & False)
        if D.sum() < 40: break
    BANDE = bande
    dd = YY - (136 + (XX - 512) * 0.5); zt = np.zeros((H, W), bool); zt[330:372, 902:968] = True; zt &= (dd >= -9) & (dd <= 17)
    rgbt, bt = clone_bande(a[..., :3], zt); a[..., :3] = np.clip(rgbt, 0, 255).astype('uint8'); info['clone_bout'] = bt
    z2 = np.zeros((H, W), bool); z2[164:190, 578:614] = True; z2 &= (dd >= -9) & (dd <= 17)
    rgbt, bt = clone_bande(a[..., :3], z2, -150, 150); a[..., :3] = np.clip(rgbt, 0, 255).astype('uint8'); info['clone_cheval'] = bt
    import cv2
    rgb = cv2.inpaint(a[..., :3].copy(), ((DOS & AUGES) * 255).astype('uint8'), 2, cv2.INPAINT_TELEA); a[..., :3] = rgb
    return Image.fromarray(a, 'RGBA'), cow, D0, info


def finaliser(graine=5):
    im, cow, D0, info = base(graine); a = np.asarray(im).copy()
    global VB_AUGES_D; VB_AUGES_D = ndi.binary_dilation(AUGES, iterations=3)
    a, info['rampe_px'] = texture_rampe(a); a, info['plats_px'] = grain_plats(a); a, info['alpha_retire_px'] = alpha_propre(a)
    return Image.fromarray(a, 'RGBA'), info


if __name__ == '__main__':
    im, info = finaliser(); print(info)
    d = os.path.join(T3, 'bovins_base'); os.makedirs(os.path.join(d, '_meta'), exist_ok=True)
    cw = masque_vaches(Image.open(SRC).convert('RGBA')); lb, n = ndi.label(ndi.binary_dilation(cw, iterations=2)); bx = []
    for i, sl in enumerate(ndi.find_objects(lb)):
        if (lb[sl] == i + 1).sum() > 150: bx.append((sl[1].start, sl[0].start, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start))
    np.save(os.path.join(d, 'cow_avant_boxes.npy'), np.array(bx))
    f = os.path.join(d, 'ferme_bovins_ext_v2_base.png'); im.save(f, compress_level=3)
    pil = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
    m = json.load(open(os.path.join(pil, '_meta', 'ferme_bovins_ext.json'))); m.update(scene='ferme_bovins_ext_v2_base', source=os.path.relpath(SRC, RACINE), retouches=info)
    json.dump(m, open(os.path.join(d, '_meta', 'ferme_bovins_ext_v2_base.json'), 'w'), indent=1)
    an = json.load(open(os.path.join(pil, 'ancres.json')))['ferme_bovins_ext.png']; json.dump({'ferme_bovins_ext_v2_base.png': an}, open(os.path.join(d, 'ancres.json'), 'w'), indent=1)
    print(f)
