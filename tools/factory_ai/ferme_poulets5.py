#!/usr/bin/env python3
"""Extérieur poulets v5 = v4 dont les mangeoires / abreuvoirs / auges (peints par FLUX : flous, pas ronds) sont EFFACÉS puis REDESSINÉS en objets géométriques nets (objets_nets.py).
Rien d'autre ne change : bâtiment, route, silo, parc, abris, poules (mêmes 125 positions), camion, tracteur. Pas de FLUX.
    /root/imggen/venv/bin/python ferme_poulets5.py   ->  travail/v2/cand/poulets_v5/ferme_poulets_ext_v5.png (+ _sans_poules, _meta)"""
import json, os, sys, math, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets2 as S2, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets2 as V2, verifier_poulets4 as V4, objets_nets as ON
from dossiers_fermes import DOSSIERS
T = FP.T; NOM = 'ferme_poulets_ext_v5'; PIL_D = FP.PIL_D; D = DOSSIERS['poulets_v4']
ndi = V2.ndi; G_ = ndi.gaussian_filter


def hull_mask(shape, pts):
    from scipy.spatial import ConvexHull
    P = np.array(pts, float); hp = P[ConvexHull(P).vertices]
    im = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(q) for q in hp], fill=255)
    return np.asarray(im) > 0


def masque_objet(cam, kind, u, v, th, shape):
    """Zone à effacer autour d'un objet du plan : enveloppe du volume (sol -> sommet) + 1 m de marge + ombre vers le bas-droite (+u,+v)."""
    pts = []
    if kind == 'auge':
        L, W = (5.2, 1.0) if th == 0 else (1.0, 5.2)
        zs = (0.0, 1.1)
        for z in zs:
            for du, dv in ((-L / 2 - 0.5, -W / 2 - 0.5), (L / 2 + 0.5, -W / 2 - 0.5), (L / 2 + 0.5, W / 2 + 0.5), (-L / 2 - 0.5, W / 2 + 0.5)): pts.append(cam.p(u + du, v + dv, z))
    else:
        r = 1.5 if kind == 'feed' else 1.3; zmax = 2.3 if kind == 'feed' else 1.3
        for z in (0.0, zmax):
            for a in range(0, 360, 20):
                pts.append(cam.p(u + r * math.cos(math.radians(a)), v + r * math.sin(math.radians(a)), z))      # +0.8 : ombre portée
    m = hull_mask(shape, pts)
    return m


def source_propre(rgb, m, interdit, rng, essais=400, frac=0.985, tol=0.06):
    """Cherche un décalage (dx, dy) tel que la zone décalée est de l'herbe pure (verte, sans jaune ni gris), hors zones interdites, avec une couleur de bord proche."""
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; H, W = m.shape
    ring = ndi.binary_dilation(m, iterations=5) & ~m; meil = (1e9, None)
    h, s, v = FP_hsv(rgb); herbe = ~((rgb[..., 2] > 0.97 * rgb[..., 1]) | ((h > 38) & (h < 65) & (s > 0.45)))
    mauvais = (rgb[..., 2] > 0.95 * rgb[..., 1]) | ((h > 38) & (h < 65) & (s > 0.45))
    for _ in range(essais):
        dx = int(rng.integers(-260, 261)); dy = int(rng.integers(-200, 201))
        if abs(dx) < 20 and abs(dy) < 20: continue
        if y0 + dy < 0 or y1 + dy > H or x0 + dx < 0 or x1 + dx > W: continue
        ms = np.zeros_like(m); ms[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = m[y0:y1, x0:x1]
        if interdit[ms].any() or not herbe[ms].mean() > frac: continue
        rs = np.zeros_like(m); rs[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = ring[y0:y1, x0:x1]
        if interdit[rs].mean() > tol: continue
        a = rgb[ring].mean(axis=0); b = rgb[rs].mean(axis=0) if rs.any() else a; sc_ = np.abs(a - b).sum()
        if sc_ < meil[0]: meil = (sc_, (dx, dy))
    return meil[1]


def FP_hsv(rgb):
    return V4.hsv(rgb)


def efface(im, sc, m_, equip, parc_mask):
    cam = sc.cam; a = np.asarray(im.convert('RGBA')).copy(); rgb = a[..., :3].astype(float); shape = a.shape[:2]; rng = np.random.default_rng(5)
    ark_m0 = np.zeros(shape, bool)
    for (au, av, th) in S4.equipements_parc()[0]:
        L, W = (4.6, 2.8) if abs(math.sin(th)) < 0.5 else (2.8, 4.6); ark_m0 |= hull_mask(shape, [cam.p(au + du, av + dv, z) for z in (0, 1.9) for du, dv in ((-L / 2 - 0.3, -W / 2 - 0.3), (L / 2 + 0.3, -W / 2 - 0.3), (L / 2 + 0.3, W / 2 + 0.3), (-L / 2 - 0.3, W / 2 + 0.3))])
    masques = []; h_, s_, v_ = FP_hsv(rgb); lum = rgb @ np.array([0.299, 0.587, 0.114]); herbe = ~((rgb[..., 2] > 0.97 * rgb[..., 1]) | ((h_ > 38) & (h_ < 65) & (s_ > 0.45)))
    for (kind, u, v, th) in equip:
        hull = ndi.binary_dilation(masque_objet(cam, kind, u, v, th, shape), iterations=5); ring = ndi.binary_dilation(hull, iterations=4) & ~hull
        ref = np.median(lum[ring & herbe]) if (ring & herbe).any() else 90
        med = np.median(rgb[ring], axis=0); dist = np.abs(rgb - med).sum(axis=2); obj = hull & ((dist > 62) | (rgb[..., 2] > 0.9 * rgb[..., 1]) | ((h_ > 38) & (h_ < 65) & (s_ > 0.45)))           # objet = tout ce qui n'est pas de l'herbe claire dans l'enveloppe (jaune, gris, ombre sombre)
        lab, n = ndi.label(ndi.binary_dilation(obj, iterations=3))
        if n > 1: obj = np.isin(lab, [1 + int(np.argmax(ndi.sum(obj, lab, range(1, n + 1))))]) & ndi.binary_dilation(obj, iterations=3)
        masques.append(ndi.binary_fill_holes(ndi.binary_dilation(obj, iterations=3)) & ndi.binary_dilation(hull, iterations=3) & ~ark_m0)
    masques = [m & ~ndi.binary_dilation(ark_m0, iterations=0) for m in masques] if False else masques
    tous = np.zeros(shape, bool)
    for m in masques: tous |= m
    ark_m = np.zeros(shape, bool)
    for (au, av, th) in S4.equipements_parc()[0]:
        L, W = (5.0, 3.6) if abs(math.sin(th)) < 0.5 else (3.6, 5.0); pts = [cam.p(au + du, av + dv, z) for z in (0, 2.6) for du, dv in ((-L / 2 - 1.5, -W / 2 - 1.5), (L / 2 + 2.5, -W / 2 - 1.5), (L / 2 + 2.5, W / 2 + 2.5), (-L / 2 - 1.5, W / 2 + 2.5))]
        ark_m |= hull_mask(shape, pts)
    interdit = ark_m | ~ndi.binary_erosion(parc_mask, iterations=10) | S2.masque_occulteurs(cam, m_['occulteurs'], marge=6) | ndi.binary_dilation(tous, iterations=3) | (a[..., 3] < 250)
    n = 0; G = ndi.gaussian_filter; bon = herbe & ~interdit & ~tous; moy = rgb[bon].mean(axis=0); SG = 12; etat = {'rgb': rgb, 'inp': 0}

    def lp(img, w):
        d = G(w, SG)[..., None]; num = np.stack([G(img[..., c] * w, SG) for c in range(3)], -1)
        return np.where(d > 0.06, num / np.maximum(d, 1e-3), moy)                  # basses fréquences (couleur locale de l'herbe) ; moyenne générale si pas de voisinage sûr

    def source(m):
        for kw in (dict(essais=400), dict(essais=6000), dict(essais=20000, frac=0.96, tol=1.0)):
            dec = source_propre(etat['rgb'], m, interdit, rng, **kw)
            if dec is not None: return dec
        return None

    def traite(m, k_):
        """Efface le masque m en clonant de l'herbe propre ; si aucune source ne convient, coupe le masque en deux et recommence (petits morceaux = sources plus faciles à trouver) ; en dernier recours, retouche locale."""
        rgb = etat['rgb']; ys, xs = np.nonzero(m)
        if len(ys) == 0: return
        dec = source(m)
        if dec is None and max(ys.max() - ys.min(), xs.max() - xs.min()) > 18:
            if ys.max() - ys.min() >= xs.max() - xs.min(): cut = (ys.min() + ys.max()) // 2; m1 = m & (np.arange(shape[0])[:, None] <= cut)
            else: cut = (xs.min() + xs.max()) // 2; m1 = m & (np.arange(shape[1])[None, :] <= cut)
            traite(m1, k_); traite(m & ~m1, k_); return
        if dec is None:
            import cv2
            mm = ndi.binary_dilation(m, iterations=2); u8 = np.clip(rgb, 0, 255).astype('uint8'); ink = cv2.inpaint(u8, mm.astype('uint8') * 255, 6, cv2.INPAINT_TELEA).astype(float)
            ink += (G(np.random.default_rng(7 + k_).normal(0, 1, shape), 0.9) * 22)[..., None]
            al = np.clip(G(mm.astype(float), 1.5) * 1.5, 0, 1)[..., None]; etat['rgb'] = rgb * (1 - al) + ink * al; etat['inp'] += 1; return
        dx, dy = dec; dec_img = np.roll(np.roll(rgb, -dy, 0), -dx, 1)                # en (y, x) on lit l'herbe de (y+dy, x+dx)
        connu = (bon & ~ndi.binary_dilation(m, iterations=4)).astype(float); bon_s = np.roll(np.roll(bon, -dy, 0), -dx, 1).astype(float)
        neuf = dec_img - lp(dec_img, bon_s) + lp(rgb, connu)                          # texture de l'herbe source, couleur locale du site : pas de raccord visible
        al = np.clip(G(m.astype(float), 3.0) * 1.8, 0, 1)[..., None]; etat['rgb'] = rgb * (1 - al) + neuf * al

    for k_, m in enumerate(masques): traite(m, k_); n += int(m.sum())
    rgb = etat['rgb']; print('  morceaux retouchés localement :', etat['inp'])
    a[..., :3] = np.clip(rgb, 0, 255).astype('uint8')
    return Image.fromarray(a, 'RGBA'), n


def equipements():
    arks, feed, augets, drink = S4.equipements_parc()
    eq = [('feed', u, v, 0.0) for (u, v) in feed] + [('auge', u, v, th) for (u, v, th) in augets] + [('drink', u, v, 0.0) for (u, v) in drink]
    return eq


def dessine(im, cam, eq):
    for (kind, u, v, th) in sorted(eq, key=lambda e: e[1] + e[2]):
        R = {'feed': lambda: ON.mangeoire(cam, u, v), 'drink': lambda: ON.abreuvoir(cam, u, v), 'auge': lambda: ON.auge(cam, u, v, th)}[kind]()
        im = ON.pose(im, R, cam, u, v)
    return im


def construire(sortie, equipement=True):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam = sc.cam; mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v4.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v4_sans_poules.png')).convert('RGBA'); eq = equipements(); mes = {}
    if equipement:
        parc = V2.poly_masque(cam, m_['parc'], base.size[::-1]); parc = ndi.binary_erosion(parc, iterations=4)
        im, n = efface(base, sc, m_, eq, parc); mes['px_effaces'] = n; im = dessine(im, cam, eq)
    else: im = base
    im.save(os.path.join(sortie, NOM + '_sans_poules.png')); shutil.copy(os.path.join(sortie, NOM + '_sans_poules.png'), os.path.join(sortie, '_meta', NOM + '_sans_poules.png'))
    out = PL.poser(im, cam, mj['poules'], mj['E_poule'])
    vl = [dict(v) for v in mj['vehicules_poses']]; vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(out, sc, vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(vehicules_poses=vl, sol_couleur=dict(mj.get('sol_couleur', {}), **mes), equipement_net=[list(e) for e in eq], scene=NOM)
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1)
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v5')
    if '--test-identique' in sys.argv:
        out, M = construire(sortie, equipement=False); a = np.asarray(out.convert('RGBA')).astype(int); b = np.asarray(Image.open(os.path.join(PIL_D, 'ferme_poulets_ext_v4.png')).convert('RGBA')).astype(int)
        print('ecart max', np.abs(a - b).max(), 'px differents', int((np.abs(a - b).sum(axis=2) > 8).sum()))
    else:
        out, M = construire(sortie); print('ok', M['sol_couleur'].get('px_effaces'))
