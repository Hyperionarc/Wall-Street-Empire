#!/usr/bin/env python3
"""Vaches de la laiterie v3 : sprites isolés (vache_1 debout, vache_2 broute, vache_3 debout 3/4) posés dans le pré. La pose COUCHÉE (vache_4 : tête posée au sol, « l'air morte » pour Rémy) n'est JAMAIS utilisée.
Règles de pose : dans le pré (pieds), jamais sur un volume (bâtiments, abreuvoirs, râteliers, balles : masque convexe + marge), jamais sur une clôture (masque), 2,2 m de recul devant les clôtures proches de la caméra,
pas de recouvrement, ordre de profondeur u + v, ombre vers le bas-droite, éclairage ramené à celui de l'herbe sous les pieds. Grappes aux abreuvoirs (elles boivent) et aux râteliers (elles broutent / mangent).
    Robes : holstein, pie rousse, rousse claire (recoloration des taches sombres)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SPR = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
ANC = json.load(open(os.path.join(SPR, 'ancres.json')))
POSES_OK = (1, 2, 3)                      # 1 debout, 2 broute, 3 debout 3/4 ; 4 (couchée) interdite
POIDS = {1: 0.38, 2: 0.34, 3: 0.28}


def recolore(im, robe):
    if robe == 'holstein': return im
    a = np.asarray(im).astype(float); rgb = a[..., :3]; lum = rgb.mean(axis=2)
    w = np.clip((105 - lum) / 70.0, 0, 1)[..., None] * (np.abs(rgb[..., 0] - rgb[..., 2]) < 40)[..., None]
    if robe == 'pie_rousse': tint = np.stack([lum * 1.7 + 46, lum * 1.0 + 24, lum * 0.6 + 14], axis=-1)
    else: tint = np.stack([lum * 2.2 + 92, lum * 1.5 + 54, lum * 0.9 + 28], axis=-1)
    out = rgb * (1 - w) + np.clip(tint, 0, 255) * w
    return Image.fromarray(np.dstack([out, a[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')


def nettoie(im):
    a = np.asarray(im).copy(); al = a[..., 3] > 128; er = ndi.binary_erosion(al, iterations=2)
    idx = ndi.distance_transform_edt(~er, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]; nal = ndi.gaussian_filter(er.astype(float), 0.7)
    return Image.fromarray(np.dstack([rgb, (nal * 255).clip(0, 255)]).astype('uint8'), 'RGBA')


def variante(im, graine, amp=4.5, sigma=12.0, lum=0.07):
    """Variante d'un même sprite (évite les doublons à l'identique) : déformation élastique douce de la TEXTURE (les taches changent de forme) à silhouette inchangée, léger écart de luminosité."""
    rs = np.random.RandomState(graine); a = np.asarray(im).astype(float); H, W = a.shape[:2]
    dx = ndi.gaussian_filter(rs.randn(H, W), sigma); dy = ndi.gaussian_filter(rs.randn(H, W), sigma); dx *= amp / (dx.std() + 1e-9); dy *= amp / (dy.std() + 1e-9)
    yy, xx = np.mgrid[0:H, 0:W]; out = np.stack([ndi.map_coordinates(a[..., c], [yy + dy, xx + dx], order=1, mode='nearest') for c in range(3)], axis=-1)
    out = np.clip(out * (1 + rs.uniform(-lum, lum)), 0, 255)
    return Image.fromarray(np.dstack([out, a[..., 3]]).astype('uint8'), 'RGBA')


_cache = {}
def sprite(pose, mir, robe, kx, E, var=0):
    """Sprite redimensionné : une vache de 2,4 m fait 2,4 * E * kx px. Retourne (RGBA, (ancre_x, ancre_y))."""
    k_ = (pose, mir, robe, round(kx * E, 3), var)
    if k_ in _cache: return _cache[k_]
    f = f'vache_{pose}.png'; a = ANC[f]; im = nettoie(recolore(Image.open(os.path.join(SPR, f)).convert('RGBA'), robe))
    if var: im = variante(im, var)
    k = E * kx / a['echelle_px_par_m']
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.8, percent=55, threshold=2))
    ax, ay = a['ancre_x'] * k, a['ancre_y'] * k
    if mir: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    _cache[k_] = (im, (ax, ay)); return _cache[k_]


def dans_poly(P, u, v):
    c = False
    for i in range(len(P)):
        (a, b), (c2, d) = P[i], P[(i + 1) % len(P)]
        if (b > v) != (d > v) and u < (c2 - a) * (v - b) / (d - b) + a: c = not c
    return c


def dist_bords(P, u, v):
    """Distance minimale (m) d'un point aux segments du polygone."""
    best = 1e9
    for i in range(len(P)):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]; dx, dy = x1 - x0, y1 - y0; t = max(0, min(1, ((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(u - (x0 + t * dx), v - (y0 + t * dy)))
    return best


def masque_cloture(cam, P, shape, h=1.5, marge=3):
    """Masque écran des clôtures (bande verticale 0 -> h m le long de chaque segment) + marge."""
    m = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(m)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        d.polygon([cam.p(a[0], a[1], 0), cam.p(b[0], b[1], 0), cam.p(b[0], b[1], h), cam.p(a[0], a[1], h)], fill=255)
    return ndi.binary_dilation(np.asarray(m) > 0, iterations=marge)


EXACT = 0          # v4 : > 0 = test exact des silhouettes (aucun contact, marge de EXACT pixels) en plus des boîtes
RX = (0.2, 0.8)          # part de la largeur du sprite qui compte pour le non-chevauchement (v4 : 0.0 / 1.0 = aucune boîte ne se touche)


def placer(cam, meta, E, n=36, graine=11, mv=None, shape=(640, 1024), recul=2.2, centres_actifs=True, deja=None, dist_min=17):
    """Positions des vaches. `mv` : masque écran (bool) des volumes (déjà dilaté). Retourne une liste de dicts."""
    rnd = random.Random(graine); P = meta['parc']; kx = cam.kx
    mc = masque_cloture(cam, P, shape)
    centres = ([('abreuvoir', a[0], a[1]) for a in meta.get('abreuvoirs', [])] + [('ratelier', a[0], a[1]) for a in meta.get('rateliers', [])]) if centres_actifs else []
    prairies = []; ub = (min(p[0] for p in P), max(p[0] for p in P)); vb = (min(p[1] for p in P), max(p[1] for p in P))
    for uu in np.arange(ub[0] + 2.5, ub[1], 5.0):                          # points de départ répartis sur tout le pré (quadrillage de 5 m), pour ne laisser aucun grand vide
        for vv in np.arange(vb[0] + 2.5, vb[1], 5.0):
            if dans_poly(P, uu, vv) and dist_bords(P, uu, vv) > min(2.0, recul): prairies.append(('prairie', float(uu), float(vv)))
    rnd.shuffle(prairies)
    sortie = list(deja or []); rects = [(q['bbox'][0] + RX[0] * q['bbox'][2], q['bbox'][1] + 0.4 * q['bbox'][3], q['bbox'][0] + RX[1] * q['bbox'][2], q['bbox'][1] + 0.98 * q['bbox'][3]) for q in sortie]

    occ = np.zeros(shape, bool) if EXACT else None
    if EXACT:
        for q in sortie:
            sp_, (ax_, ay_) = sprite(q['pose'], q['mir'], q['robe'], kx, E, q.get('var', 0)); a_ = np.asarray(sp_.getchannel('A')) > 90; x_, y_ = round(q['x'] - ax_), round(q['y'] - ay_)
            occ[max(0, y_):y_ + a_.shape[0], max(0, x_):x_ + a_.shape[1]] |= ndi.binary_dilation(a_, iterations=EXACT)[max(0, -y_):, max(0, -x_):][:shape[0] - max(0, y_), :shape[1] - max(0, x_)]

    def tente(u, v, typ):
        if not dans_poly(P, u, v) or dist_bords(P, u, v) < recul: return False
        pose = rnd.choices(POSES_OK, [POIDS[p] for p in POSES_OK])[0]
        if typ == 'ratelier' and rnd.random() < 0.6: pose = 2
        if typ == 'abreuvoir' and rnd.random() < 0.6: pose = 1
        robe = rnd.choices(['holstein', 'pie_rousse', 'rousse_claire'], [0.84, 0.13, 0.03])[0]
        var = rnd.randint(1, 10 ** 6); im, (ax, ay) = sprite(pose, False, robe, kx, E, var); mir = rnd.random() < 0.5
        if mir: im, (ax, ay) = sprite(pose, True, robe, kx, E, var)
        x, y = cam.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 1 or y0 < 1 or x1 >= shape[1] - 1 or y1 >= shape[0] - 1: return False
        al = np.asarray(im.getchannel('A')) > 90
        if mv is not None and (mv[y0:y1, x0:x1] & al).any(): return False
        if (mc[y0:y1, x0:x1] & al).any(): return False
        if EXACT and (occ[y0:y1, x0:x1] & al).any(): return False
        rc = (x0 + RX[0] * im.width, y0 + 0.4 * im.height, x1 - RX[0] * im.width, y1 - 0.02 * im.height)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): return False
        if any(math.hypot(x - q['x'], y - q['y']) < dist_min for q in sortie): return False
        if EXACT: occ[y0:y1, x0:x1] |= ndi.binary_dilation(al, iterations=EXACT)
        rects.append(rc); sortie.append(dict(u=round(u, 2), v=round(v, 2), x=int(x), y=int(y), pose=pose, mir=bool(mir), robe=robe, type=typ, var=var, bbox=[x0, y0, im.width, im.height])); return True

    for typ, cu, cv in centres:                                      # 4 à 5 vaches autour de chaque abreuvoir / râtelier
        k = 0; t = 0
        while k < 3 and t < 300:
            t += 1; a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(2.4, 5.0)
            if tente(cu + d * math.cos(a), cv + d * math.sin(a) * 0.9, typ): k += 1
    t = 0
    while len(sortie) < n + len(deja or []) and t < 2500:
        t += 1
        typ, cu, cv = prairies[t % len(prairies)]
        tente(rnd.gauss(cu, 2.2), rnd.gauss(cv, 2.2), 'prairie')
    return sortie[len(deja or []):]


def poser(im, cam, vaches, E, couche=False):
    """Pose les vaches (ordre u + v croissant) avec ombre portée vers le bas-droite et éclairage ramené à celui du sol sous les pieds."""
    im = im.convert('RGBA'); kx = cam.kx; W, H = im.size; base = np.asarray(im).astype(float)
    Lc = rgb2lab(base[..., :3] / 255.0)[..., 0]; sh = Image.new('L', im.size, 0); d = ImageDraw.Draw(sh)
    for p in vaches:
        spr, (ax, ay) = sprite(p['pose'], p['mir'], p['robe'], kx, E, p.get('var', 0)); w = spr.width * 0.46; x, y = p['x'], p['y']
        d.ellipse([x - w * 0.55 + 4, y - w * 0.20 - 1, x + w * 0.95 + 8, y + w * 0.18 + 1], fill=170)
    sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.4))).astype(float) / 255; al = base[..., 3] > 200
    arr = base[..., :3] * (1 - 0.5 * (sm * al)[..., None]); out = Image.fromarray(np.dstack([arr, base[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')
    cl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for p in sorted(vaches, key=lambda p: p['u'] + p['v']):
        spr, (ax, ay) = sprite(p['pose'], p['mir'], p['robe'], kx, E, p.get('var', 0)); x, y = p['x'], p['y']
        loc = Lc[max(0, y - 6):y + 6, max(0, x - 14):x + 14]; fl = float(np.median(loc)) if loc.size else 55.0
        mult = float(np.clip(0.60 + 0.40 * fl / 55.0, 0.62, 1.04)); p['eclairage'] = round(mult, 3)
        a = np.asarray(spr).astype(float); a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
        cl.alpha_composite(Image.fromarray(a.astype('uint8'), 'RGBA'), (round(x - ax), round(y - ay)))
    out.alpha_composite(cl)
    return (out, np.asarray(cl.getchannel('A'))) if couche else out
