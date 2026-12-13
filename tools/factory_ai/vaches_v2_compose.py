#!/usr/bin/env python3
"""Ferme de bovins v2, ETAPE 2 : pose de 30 à 40 vaches à partir des sprites isolés du cloud (vache_1..4.png) sur la base SANS vaches (vaches_v2_base.py).
Échelle commune (E_VACHE x 8,008 px/m), robes (holstein, pie rousse, rousse claire) par recoloration des taches sombres, ombre portée vers la droite (le soleil vient de la gauche : ombre du
bâtiment dans le pré), éclairage du sprite ramené à celui de l'herbe sous les pieds (zone d'ombre du bâtiment), tri par y des pieds, jamais sur le bâtiment / la salle de traite / la clôture
du bâtiment / le gravier ; devant la clôture du fond autorisé, jamais derrière une auge.     /root/imggen/venv/bin/python vaches_v2_compose.py [graine]"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import vaches_v2_base as VB
T3 = os.path.join(ICI, 'travail', 'v3'); RACINE = os.path.abspath(os.path.join(ICI, '..', '..'))
BASE = os.path.join(T3, 'bovins_base', 'ferme_bovins_ext_v2_base.png')
SPR = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
ANC = json.load(open(os.path.join(SPR, 'ancres.json')))
E_VACHE = 2.0                      # facteur de lisibilité (le dossier dit 1,5 ; les cochons dehors sont à 2,0) : une vache de 2,4 m fait ~ 33 px de long
H, W = VB.H, VB.W; YY, XX = VB.YY, VB.XX
REJ = {}
ROBES = {'holstein': None, 'pie_rousse': (0.0, 'rousse'), 'rousse_claire': (0.0, 'claire')}


def cam():
    from gabarit_iso import Cam
    return Cam(6, 6, (1024 - 64) * 2 / 12, 1024, 640, marge_bas=24)


def uv(c, x, y):
    s = (y - c.oy) / c.ky; d = (x - c.ox) / c.kx; return ((s + d) / 2, (s - d) / 2)


def recolore(im, robe):
    """Taches noires -> châtaigne (pie rousse) ou beige roux (rousse claire) ; le blanc, les sabots clairs et les yeux ne bougent pas."""
    if robe == 'holstein': return im
    a = np.asarray(im).astype(float); rgb = a[..., :3]; lum = rgb.mean(axis=2)
    w = np.clip((105 - lum) / 70.0, 0, 1)[..., None] * (np.abs(rgb[..., 0] - rgb[..., 2]) < 40)[..., None]
    if robe == 'pie_rousse': tint = np.stack([lum * 1.7 + 46, lum * 1.0 + 24, lum * 0.6 + 14], axis=-1)
    else: tint = np.stack([lum * 2.2 + 92, lum * 1.5 + 54, lum * 0.9 + 28], axis=-1)
    out = rgb * (1 - w) + np.clip(tint, 0, 255) * w
    return Image.fromarray(np.dstack([out, a[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')


def nettoie(im):
    """Le détourage du cloud laisse un liseré clair : on mange 2 px d'alpha et on repeint les pixels du bord avec la couleur de l'intérieur le plus proche."""
    a = np.asarray(im).copy(); al = a[..., 3] > 128; er = ndi.binary_erosion(al, iterations=2)
    idx = ndi.distance_transform_edt(~er, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]
    nal = ndi.gaussian_filter(er.astype(float), 0.7); out = np.dstack([rgb, (nal * 255).clip(0, 255)]).astype('uint8')
    return Image.fromarray(out, 'RGBA')


_cache = {}
def sprite_vache(pose, mir, ech, robe):
    k_ = (pose, mir, round(ech, 3), robe)
    if k_ in _cache: return _cache[k_]
    f = f'vache_{pose}.png'; a = ANC[f]; im = Image.open(os.path.join(SPR, f)).convert('RGBA')
    im = recolore(im, robe)
    k = E_VACHE * 8.008 / a['echelle_px_par_m'] * ech
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=2))
    ax, ay = a['ancre_x'] * k, a['ancre_y'] * k
    if mir: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    _cache[k_] = (im, (ax, ay)); return _cache[k_]


def masques(rgba):
    a = np.asarray(rgba); rgb = a[..., :3]; AL = a[..., 3] > 200
    lab = rgb2lab(rgb / 255.0); L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]; ch = np.hypot(A, B); hue = np.degrees(np.arctan2(B, A))
    herbe = ((hue >= 85) & (hue <= 145) & (ch >= np.where(L > 35, 6.5, 3.5))) & AL
    dd = YY - (136 + (XX - 512) * 0.5)
    pre = VB.PRE & VB.LOSANGE_INT
    G = ndi.binary_opening(herbe & pre, iterations=1)
    G = G & ~ndi.binary_dilation(VB.PARLOIR, iterations=2)
    Gpied = ndi.binary_erosion(G & (dd >= 26) & ~ndi.binary_dilation(VB.AUGES, iterations=6) & ~ndi.binary_dilation(VB.GRAVIER, iterations=8) & ~ndi.binary_dilation(VB.PARLOIR, iterations=4), iterations=4)
    # OBST : tout ce qui est dans le losange, hors herbe, hors bande de clôture du fond (devant laquelle les vaches passent) : bâtiment, salle de traite, clôture du bâtiment, gravier, auges
    OBST = AL & ~herbe & (dd >= 20)
    OBST = ndi.binary_opening(OBST, iterations=1) | VB.AUGES | VB.PARLOIR | ndi.binary_dilation(VB.GRAVIER, iterations=3)
    OBST &= ~(G & ~ndi.binary_dilation(VB.AUGES, iterations=1))
    return dict(G=G, Gpied=Gpied, OBST=OBST, AL=AL, lab=lab, herbe=herbe, dd=dd)


def _essai(c, M, x, y, pose, mir, ech, robe, rects, mode):
    Gp, OBST, AL = M['Gpied'], M['OBST'], M['AL']
    im, (ax, ay) = sprite_vache(pose, mir, ech, robe); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
    def non(k): REJ[k] = REJ.get(k, 0) + 1; return None
    if x0 < 1 or y0 < 1 or x1 >= W - 1 or y1 >= H - 1: return non('bord')
    if not Gp[int(y), int(x)]: return non('pas_herbe')
    al = np.asarray(im.getchannel('A')) > 90; sl = (slice(y0, y1), slice(x0, x1))
    if (OBST[sl] & al).any(): return non('obstacle')
    if (al & ~AL[sl]).any(): return non('hors_losange')
    # derrière une auge : interdit (le polygone de l'auge est approximatif)
    for (tx, ty) in AUGES_REF:
        if y < ty - 2 and (ndi.binary_dilation(VB.AUGES[sl], iterations=2) & al).any(): return non('derriere_auge')
    w = im.width
    rc = (x0 + 0.20 * w, y0 + 0.25 * im.height, x1 - 0.20 * w, y1)
    dmin = 36 if mode == 'seul' else 20
    for r_, (cx_, cy_) in rects:
        if not (rc[2] < r_[0] or rc[0] > r_[2] or rc[3] < r_[1] or rc[1] > r_[3]): return non('chevauche')
        if dmin and math.hypot(x - cx_, y - cy_) < dmin: return non('trop_pres')
    u, v = uv(c, x, y); rects.append((rc, (x, y)))
    return dict(u=round(u, 2), v=round(v, 2), x=int(x), y=int(y), pose=pose, mir=bool(mir), ech=round(ech, 3), robe=robe, bbox=[x0, y0, im.width, im.height])


AUGES_REF = [(600, 280), (795, 350)]            # pied (x, y) des deux auges de FLUX


def place(M, c, graine=7, n=36):
    rnd = random.Random(graine); Gp = M['Gpied']; ys, xs = np.nonzero(Gp); pts = list(zip(xs, ys))
    POSES = [1] * 11 + [2] * 9 + [3] * 8 + [4] * 8
    ROB = ['holstein'] * 22 + ['pie_rousse'] * 9 + ['rousse_claire'] * 5
    def tire(): return rnd.choice(POSES), rnd.random() < 0.5, rnd.uniform(0.94, 1.06), rnd.choice(ROB)
    out = []; rects = []
    # grappes (60 %) : centres au hasard, plus devant les auges (vaches qui boivent) ; puis isolées
    centres = [(595, 292), (640, 296), (800, 362), (770, 352)] + [pts[rnd.randrange(len(pts))] for _ in range(7)]
    t = 0; n_g = int(n * 0.6)
    while len(out) < n_g and t < 20000:
        t += 1; cx, cy = rnd.choice(centres); x = int(round(rnd.gauss(cx, 34))); y = int(round(rnd.gauss(cy, 14)))
        if not (0 <= x < W and 0 <= y < H): continue
        p = _essai(c, M, x, y, *tire(), rects, 'cluster')
        if p: out.append(p)
    t = 0
    while len(out) < n and t < 30000:
        t += 1; x, y = pts[rnd.randrange(len(pts))]
        p = _essai(c, M, x, y, *tire(), rects, 'seul')
        if p: out.append(p)
    return out


def poser(rgba, M, cows):
    im = rgba.convert('RGBA'); base = np.asarray(im).copy(); L = M['lab'][..., 0]; G = M['G']
    ombres = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ombres); OB1 = ndi.binary_dilation(M['OBST'], iterations=1)
    for e in cows:
        spr, (ax, ay) = sprite_vache(e['pose'], e['mir'], e['ech'], e['robe']); w = spr.width * 0.46
        # soleil à gauche : l'ombre part vers la droite et un peu vers le haut ; couché : plus plate
        h = 0.20 if e['pose'] != 4 else 0.24
        dr.ellipse([e['x'] - w * 0.55 + 4, e['y'] - w * h - 1, e['x'] + w * 0.95 + 8, e['y'] + w * h * 0.9 + 1], fill=175)
    sh = np.asarray(ombres.filter(ImageFilter.GaussianBlur(1.4))).astype(float) / 255
    arr = base[..., :3].astype(float); arr = arr * (1 - 0.55 * (sh * G * ~OB1)[..., None])
    im = Image.fromarray(np.dstack([arr, base[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')
    couche = Image.new('RGBA', im.size, (0, 0, 0, 0)); Lref = 55.0
    for e in sorted(cows, key=lambda e: e['y']):
        spr, (ax, ay) = sprite_vache(e['pose'], e['mir'], e['ech'], e['robe'])
        yy0, yy1, xx0, xx1 = max(0, e['y'] - 6), min(H, e['y'] + 6), max(0, e['x'] - 14), min(W, e['x'] + 14)
        loc = L[yy0:yy1, xx0:xx1][G[yy0:yy1, xx0:xx1]]; fl = float(np.median(loc)) if loc.size else Lref
        mult = float(np.clip(0.60 + 0.40 * fl / Lref, 0.62, 1.04)); e['eclairage'] = round(mult, 3)
        a = np.asarray(spr).astype(float); a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
        sp = Image.fromarray(a.astype('uint8'), 'RGBA'); couche.alpha_composite(sp, (round(e['x'] - ax), round(e['y'] - ay)))
    im.alpha_composite(couche)
    return im, couche


def composer(graine=7, n=36, sortie=None):
    c = cam(); base = Image.open(BASE).convert('RGBA'); M = masques(base)
    cows = place(M, c, graine, n); im, couche = poser(base, M, cows)
    sortie = sortie or os.path.join(T3, 'bovins_v2'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    f = os.path.join(sortie, 'ferme_bovins_ext_v2.png'); im.save(f, compress_level=3)
    mb = json.load(open(os.path.join(os.path.dirname(BASE), '_meta', 'ferme_bovins_ext_v2_base.json'))); mb.update(scene='ferme_bovins_ext_v2', graine_pose=graine, E_vache=E_VACHE, vaches=cows, vehicules=[dict(nom='camion_citerne', bbox=[418, 505, 102, 78], origine='base (pose_vehicules, 1 cabine)')], base=os.path.relpath(BASE, RACINE))
    json.dump(mb, open(os.path.join(sortie, '_meta', 'ferme_bovins_ext_v2.json'), 'w'), indent=1)
    ab = json.load(open(os.path.join(os.path.dirname(BASE), 'ancres.json'))); json.dump({'ferme_bovins_ext_v2.png': ab['ferme_bovins_ext_v2_base.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    couche.save(os.path.join(sortie, '_meta', 'couche_animaux.png'))
    return f, cows


if __name__ == '__main__':
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    f, cows = composer(g); print(f, len(cows), 'vaches', REJ)
    q = {}
    for p in cows: k = (p['u'] >= 30, p['v'] >= 11); q[k] = q.get(k, 0) + 1
    print('quarts', q)
