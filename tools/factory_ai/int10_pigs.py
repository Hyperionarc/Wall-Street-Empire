#!/usr/bin/env python3
"""Placement et rendu des porcs de l'interieur v5 : 8-12 par enclos, activites variees (mange / couche / boit / fouille / debout), variation par porc, occlusion par cloisons et auges."""
import json, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import porcs_lib as PL, scenes_porcs3_int as SI

PEN_W = SI.PEN_W; W_ = SI.W; ALLEE = SI.ALLEE
ROBES = [(228, 152, 148), (238, 176, 168), (222, 160, 140), (206, 124, 112), (216, 144, 128), (166, 98, 66)]
ROBES8 = ROBES + [(240, 214, 198), (186, 152, 136), (150, 92, 64), (214, 178, 156)]          # v8 : plus de diversite (tres claire, gris-rose, duroc fonce, creme)
META = json.load(open(os.path.join(PL.LIB, 'bibliotheque.json')))
STAND = {'u': [0, 5, 4], 'v': [0, 5, 4]}; EAT = {'u': [1], 'v': [1]}; LIE = {'u': [2], 'v': [2]}


def fam_mir(th):
    """famille de feuille + miroir pour un cap th (0=+u, pi/2=+v, pi=-u, -pi/2=-v)."""
    q = int(round((th % (2 * math.pi)) / (math.pi / 2))) % 4
    return ('u' if q in (0, 1) else 'v'), q in (1, 3)


def choisir(pose, th, rnd, phase=0.0):
    f, mir = fam_mir(th)
    if pose == 'walk': return f'marche_{f}_{rnd.randrange(6)}.png', mir
    if pose == 'lie':
        mir = rnd.random() < 0.5; return f'poses_v_{rnd.choice((2, 3, 3))}.png', mir
    lst = {'stand': STAND, 'eat': EAT}[pose][f]; return f'poses_{f}_{rnd.choice(lst)}.png', mir


# ------------------------------------------------------------------ placement
def mir_v(v): return W_ - v                                         # symetrie rangee arriere -> avant


RF = 1.9                                                            # int v7 : espacement des porcs (tour 3 : amas fusionnes)


def plan_case(c, n, rnd, etat='normal', ne=4):
    """Liste de porcs (u, v, pose, cap, rayon) pour une case ; rangee arriere : auge v=6.4, cap vers l'auge = +v ; avant : -v. Coordonnees calculees en repere 'arriere' puis symetrisees."""
    arr = c['rangee'] == 'arriere'; u0, u1 = c['u0'], c['u1']; uc = (u0 + u1) / 2; out = []
    ulo, uhi = u0 + 0.6, u1 - 0.85                                 # 0,85 m du fond de la cloison +u (occultation)
    def ok(u, v, r):
        if not (ulo <= u <= uhi): return False
        return all((u - p[0]) ** 2 + ((v - p[1]) * 1.15) ** 2 > (RF * (r + p[4])) ** 2 for p in out)
    def add(u, v, pose, th, r, essais=40, jit=0.0):
        for _ in range(essais):
            uu = u + rnd.uniform(-jit, jit); vv = v + rnd.uniform(-jit, jit)
            if ok(uu, vv, r): out.append((uu, vv, pose, th, r)); return True
        return False
    # v10 : 4 mangeurs en file a l'auge (tete dans la mangeoire, ~40-50 % de la case), 1 buveur + parfois 1 en attente a l'abreuvoir, le reste couche / en deplacement
    for j in range(ne):
        u = uc - 0.24 + (-0.475 * (ne - 1)) + j * 0.95 + rnd.uniform(-.04, .04)
        if ulo <= u <= uhi + 0.2: out.append((u, 5.5 + rnd.uniform(-.06, .06), 'eat', math.pi / 2 + rnd.uniform(-.08, .08), 0.30))
    nl = 4 if n >= 10 else 3; cu = rnd.uniform(ulo + 0.9, uhi - 0.9); cv = rnd.uniform(2.9, 3.9)
    for j in range(nl): add(cu + rnd.uniform(-1.1, 1.1), cv + rnd.uniform(-.7, .7), 'lie', rnd.choice((0, math.pi, math.pi / 2)), 0.27, 300)
    add(u0 + 1.35, 1.75, 'stand', -math.pi / 2, 0.38, 20, 0.1)                 # boit a l'abreuvoir (u0+0.8, v 0.9)
    if rnd.random() < 0.55: add(u0 + 2.45, 1.9, 'stand', -math.pi / 2 - 0.5, 0.38, 20, 0.1)   # un second attend son tour (pas d'attroupement)
    add(rnd.uniform(ulo + .3, uhi), rnd.uniform(2.6, 3.6), 'walk', rnd.choice((0.0, math.pi, math.pi / 2)), 0.40, 60)
    add(rnd.uniform(ulo + .3, uhi), rnd.uniform(3.0, 4.4), 'stand', rnd.choice((0.0, math.pi)), 0.40, 60)
    for r_ in (0.36, 0.31, 0.27, 0.24):                                                                                      # complete jusqu'a n en serrant un peu les porcs (couches en groupe)
        k_ = 0
        while len(out) < n and k_ < 40:
            k_ += 1; add(rnd.uniform(ulo + .2, uhi), rnd.uniform(2.4, 4.6), rnd.choice(('stand', 'lie', 'walk', 'lie', 'lie')), rnd.uniform(0, 2 * math.pi), r_, 200)
    nlie = sum(1 for o in out if o[2] == 'lie')
    for _ in range(40):
        if nlie >= 2: break
        if add(cu + rnd.uniform(-1.3, 1.3), cv + rnd.uniform(-1.0, 1.0), 'lie', rnd.choice((0, math.pi)), 0.24, 200): nlie += 1
    res = []
    for (u, v, pose, th, r) in out:
        if not arr: v = mir_v(v); th = -th if abs(th - math.pi / 2) < 1.0 or abs(th + math.pi / 2) < 1.0 else th
        res.append(dict(u=u, v=v, pose=pose, th=th))
    return res


# ------------------------------------------------------------------ occulteurs
def hull(cam, u0, u1, v0, v1, z0, z1):
    P = np.array([cam.p(u, v, z)[:2] for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)]); h = ConvexHull(P); return [tuple(P[i]) for i in h.vertices]


def occulteurs(cam):
    """Cloisons pleines (h 0,95) + auges (face avant) : (type, u_bord, v0, v1, polygone ecran)."""
    occ = []
    for k in range(SI.NB_CASES + 1):
        u = k * PEN_W
        occ.append(('clois', u, 0.3, ALLEE[0], hull(cam, u, u + 0.1, 0.3, ALLEE[0], 0, 0.95)))
        occ.append(('clois', u, ALLEE[1], W_ - 0.3, hull(cam, u, u + 0.1, ALLEE[1], W_ - 0.3, 0, 0.95)))
    occ.append(('barv', SI.U_CASES + 0.3, 0.3, ALLEE[0], hull(cam, SI.U_CASES + 0.2, SI.U_CASES + 11.8, ALLEE[0], ALLEE[0] + 0.1, 0, 0.95)))
    return occ


def augeocc(cam, c):
    """Auge de la rangee arriere (pigs a v < v_auge) : face +v et face +u de l'auge masquent le bas de leur corps."""
    uc = (c['u0'] + c['u1']) / 2; v = c['v_auge']
    return hull(cam, uc - 1.6, uc + 1.6, v + 0.249, v + 0.251, 0, 0.3)


def clip_polys(cam, occ, uo, vo, tough=None):
    out = []
    for (t, up, v0, v1, poly) in occ:
        if t == 'clois':
            if uo < up - 0.02 and vo >= v0 - 1.4 and vo <= v1 + 0.15 and up - uo < 9: out.append(poly)
        elif t == 'barv':
            if vo < ALLEE[0] + 0.1 and uo > SI.U_CASES: out.append(poly)
    if tough is not None: out.append(tough)
    return out


# ------------------------------------------------------------------ sprite d'un porc
def sprite_porc(cam, fn, mir, col, E, k, rot, gain, boue, rnd, tache=False):
    m = META[fn]; spr = PL.recolore(Image.open(os.path.join(PL.LIB, fn)).convert('RGBA'), col); ech = cam.kx * E * k / m['kx_gen']
    spr = spr.resize((max(1, round(spr.width * ech)), max(1, round(spr.height * ech))), Image.LANCZOS); ax, ay = m['ancre_sol'][0] * ech, m['ancre_sol'][1] * ech
    a = np.asarray(spr).astype(float); rgb = a[..., :3] * gain
    if boue > 0:                                                           # boue / lisier sur le ventre et les pattes + eclaboussures
        h, w = a.shape[:2]; yy, xx = np.mgrid[:h, :w]; al = a[..., 3] > 60; ys = np.nonzero(al.any(axis=1))[0]; y0, y1 = ys.min(), ys.max()
        f = (yy - y0) / max(1, y1 - y0); n = ndi.gaussian_filter(np.random.default_rng(rnd.randrange(10 ** 6)).normal(0, 1, (h, w)), 1.6); n = (n - n.mean()) / (n.std() + 1e-9)
        mk = np.clip((f - (0.72 - 0.25 * boue) + 0.18 * n) * 5, 0, 1) * boue + np.clip(n - 2.0, 0, 1) * 0.5 * boue
        rgb = rgb * (1 - 0.8 * mk[..., None]) + np.array([86, 68, 44]) * 0.8 * mk[..., None]
    h_, w_ = a.shape[:2]; r_ = np.random.default_rng(rnd.randrange(10 ** 6)); yy_, xx_ = np.mgrid[:h_, :w_]; al_ = a[..., 3] > 60
    mot = ndi.gaussian_filter(r_.normal(0, 1, (h_, w_)), 5.0); mot = mot / (mot.std() + 1e-9); rgb = rgb * (1 + 0.07 * mot[..., None])                                  # marbrures de peau (v8)
    if tache and al_.any():                                                                                                                                               # taches sombres (type Pietrain) : 2-3 blobs dans le corps
        ys_, xs_ = np.nonzero(al_); m_ = np.zeros((h_, w_))
        for _ in range(r_.integers(2, 4)):
            j = r_.integers(0, len(ys_)); cy_, cx_ = ys_[j], xs_[j]; ry_, rx_ = r_.uniform(0.07, 0.16) * h_, r_.uniform(0.08, 0.2) * w_
            m_ = np.maximum(m_, np.exp(-(((yy_ - cy_) / ry_) ** 2 + ((xx_ - cx_) / rx_) ** 2) * 1.2))
        m_ = ndi.gaussian_filter(m_, 1.2) * al_; rgb = rgb * (1 - 0.55 * m_[..., None]) + np.array([60, 44, 40]) * 0.55 * m_[..., None]
    spr = Image.fromarray(np.dstack([rgb.clip(0, 255), a[..., 3]]).astype('uint8'), 'RGBA')
    if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
    if abs(rot) > 0.1:
        pad = int(max(spr.size) * 0.3); big = Image.new('RGBA', (spr.width + 2 * pad, spr.height + 2 * pad), (0, 0, 0, 0)); big.paste(spr, (pad, pad)); ax += pad; ay += pad
        cx, cy = ax, ay; sp = big.rotate(rot, resample=Image.BICUBIC, center=(cx, cy)); spr = sp; bb = spr.getbbox(); spr = spr.crop(bb); ax -= bb[0]; ay -= bb[1]
    return spr, ax, ay


def porcs_items(cam, plan, rnd):
    """plan : liste de dicts (u,v,pose,th,robe,etat,E) -> items (layer, pos, u, v, shadow)."""
    items = []
    for p in plan:
        fn, mir = choisir(p['pose'], p['th'], rnd); k = rnd.uniform(0.9, 1.1) * (1.08 if p['pose'] == 'lie' else 1.0) * p.get('kk', 1.0); rot = rnd.uniform(-4, 4); gain = rnd.uniform(0.95, 1.05)
        if p['etat'] == 'lave': gain *= 1.0
        boue = {'sale': rnd.uniform(0.5, 0.95), 'normal': rnd.uniform(0.0, 0.55), 'lave': rnd.uniform(0.0, 0.12)}.get(p['etat'], 0.0)
        spr, ax, ay = sprite_porc(cam, fn, mir, p['robe'], p['E'], k, rot, gain, boue, rnd, p.get('tache', False)); x, y = cam.p(p['u'], p['v'], p.get('z', 0.0))
        items.append(dict(img=spr, pos=(round(x - ax), round(y - ay)), u=p['u'], v=p['v'], kind='porc', sprite=fn, mir=bool(mir), k=round(k, 2), pose=p['pose'], tough=p.get('tough'),
                          depth=p['u'] + p['v'] + p.get('ddec', 0.0), shadow=(x, y, spr.width * (0.46 if p['pose'] == 'lie' else 0.40), 0.25 if p['pose'] != 'lie' else 0.3)))
    return items
