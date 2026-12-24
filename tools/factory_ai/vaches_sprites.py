"""Adaptateur bibliothèque vaches_v1 -> scène Blender : composition de sprites avec occlusion par la profondeur.

Principe : la scène (sans vaches) est rendue normalement, puis une 2e passe donne la profondeur caméra de chaque pixel.
Chaque sprite est posé sur son point d'ancrage ; pour chaque pixel du sprite on retrouve, à partir de la profondeur de la scène,
la position (distance horizontale DD le long de la vue, hauteur h) de l'objet de la scène relativement à la vache.
Si cet objet est devant la vache (DD < -marge) et au-dessus du sol (h > hmin), il la cache (barres, cornadis, humains, murs).
Les ombres (calque séparé) sont multipliées sur le sol avant les sprites.
"""
import os, json, math, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, '..', '..', 'wall-street-empire', 'assets', 'vaches_v1')
PHI = math.radians(30.0)
SP, CP = math.sin(PHI), math.cos(PHI)
DIR_VEC = {'S': (1, -1), 'E': (1, 1), 'N': (-1, 1), 'O': (-1, -1), 'NE': (0, 1), 'SE': (1, 0), 'SO': (0, -1), 'NO': (-1, 0)}
ROBES = ['r%02d' % i for i in range(1, 13)]
# pose du plan -> (espece, pose bibliothèque)
POSES = dict(mange=('vache', 'mange'), rumine=('vache', 'rumine'), couchee=('vache', 'couchee'), marche=('vache', 'marche'), recule=('vache', 'recule'),
             traite=('vache', 'traite'), boit=('vache', 'boit'), debout=('vache', 'debout'), leche=('vache', 'leche'),
             veau=('veau', 'debout'), veau_leve=('veau', 'tete_levee'), veau_couche=('veau', 'couche'), veau_marche=('veau', 'marche'),
             paire=('paire_biberon', 'tete_biberon'))
_IDX = None; _CACHE = {}


def index():
    global _IDX
    if _IDX is None:
        _IDX = json.load(open(os.path.join(LIB, 'index.json')))
        _IDX['_e'] = {(e['espece'], e['pose']): e for e in _IDX['entrees']}
    return _IDX


def direction(entry, th):
    """Direction de la bibliothèque la plus proche du cap th (plan u,v ; repère Blender (cos th, -sin th))."""
    x, y = math.cos(th), -math.sin(th); best = None
    for d in entry['directions']:
        vx, vy = DIR_VEC[d]; n = math.hypot(vx, vy); s = (vx * x + vy * y) / n
        if best is None or s > best[0]: best = (s, d)
    return best[1], best[0]


def choisir(pose, th, rnd):
    """-> (espece, pose_lib, dir, ligne, robe) ; traite hors axes -> debout (8 directions)."""
    esp, pl = POSES[pose]; I = index(); e = I['_e'][(esp, pl)]
    d, s = direction(e, th)
    if pose == 'traite' and s < 0.93:
        esp, pl = POSES['debout']; e = I['_e'][(esp, pl)]; d, s = direction(e, th)
    return esp, pl, d, e['directions'].index(d), rnd.choice(ROBES)


def atlas(esp, pl, robe, ombre=False):
    k = (esp, pl, robe, ombre)
    if k not in _CACHE:
        nom = '%s_%s_ombre@2x.png' % (esp, pl) if ombre else '%s_%s_%s@2x.png' % (esp, pl, robe)
        _CACHE[k] = Image.open(os.path.join(LIB, nom)).convert('RGBA')
    return _CACHE[k]


def cellule(esp, pl, robe, ligne, frame, ombre=False):
    I = index(); W, H = I['cellule_2x']; a = atlas(esp, pl, robe, ombre)
    return a.crop((frame * W, ligne * H, (frame + 1) * W, (ligne + 1) * H))


def mise_echelle(im, s):
    return im.convert('RGBa').resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS).convert('RGBA')


def composer(rgba, depth, cows, proj, ppm, marge=0.45, hmin=0.45, force_ombre=0.85, graine=7):
    """rgba : float32 (H,W,4) 0..1 de la scène ; depth : float32 (H,W) (inf si vide).
    cows : liste (u,v,th,pose,z0) ; proj(u,v,z) -> (px, py, profondeur_cam) dans le repère de l'image rgba.
    ppm : pixels par mètre le long de la diagonale écran dans cette image."""
    I = index(); W2, H2 = I['cellule_2x']; ax, ay = I['ancrage_pieds_2x']; s = ppm / I['echelle']['px_par_m_sol_2x']
    H, W = depth.shape; items = []
    for (u, v, th, pose, z0) in cows:
        rnd = random.Random(int(u * 100) * 1000003 + int(v * 100) * 7919 + graine)
        esp, pl, d, lig, robe = choisir(pose, th, rnd)
        e = I['_e'][(esp, pl)]; fr = rnd.randrange(e['frames'])
        px, py, da = proj(u, v, z0); items.append((da, px, py, esp, pl, robe, lig, fr))
    items.sort(key=lambda t: -t[0])          # loin -> près
    fin = np.isfinite(depth)
    # 1) ombres sur le sol
    for (da, px, py, esp, pl, robe, lig, fr) in items:
        try: sh = mise_echelle(cellule(esp, pl, robe, lig, fr, True), s)
        except Exception: continue
        _poser(rgba, depth, fin, sh, px, py, ax, ay, s, ppm, da, marge, hmin, force_ombre, True)
    # 2) vaches
    for (da, px, py, esp, pl, robe, lig, fr) in items:
        sp = mise_echelle(cellule(esp, pl, robe, lig, fr), s)
        _poser(rgba, depth, fin, sp, px, py, ax, ay, s, ppm, da, marge, hmin, 1.0, False)
    return rgba


def _poser(rgba, depth, fin, sp, px, py, ax, ay, s, ppm, da, marge, hmin, force, ombre):
    H, W = depth.shape; w, h = sp.size
    x0 = int(round(px - ax * s)); y0 = int(round(py - ay * s))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    a = np.asarray(sp).astype(np.float32) / 255.0; a = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    al = a[..., 3].copy(); D = depth[Y0:Y1, X0:X1]
    yy = (py - (np.arange(Y0, Y1, dtype=np.float32)[:, None] + 0.5)) / ppm        # hauteur écran (m) relative au pied
    dd = D - da; DD = yy * SP + dd * CP; hh = yy * CP - dd * SP
    fin_r = np.isfinite(D)
    occ = fin_r & (DD < -marge) & (hh > hmin)
    if ombre:
        al = al * force * (fin_r & (hh < hmin) & ~occ)
        rgba[Y0:Y1, X0:X1, :3] *= (1.0 - al)[..., None]
        return
    al = np.where(occ, 0.0, al)
    dst = rgba[Y0:Y1, X0:X1]; da_ = dst[..., 3:4]
    src = a[..., :3]; A = al[..., None]
    dst[..., :3] = src * A + dst[..., :3] * (1 - A)
    dst[..., 3:4] = A + da_ * (1 - A)
