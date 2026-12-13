#!/usr/bin/env python3
"""Ferme de cochons v2, ETAPE 2 : pose des auges, abreuvoirs, cochons (sprites isolés du cloud : porc_1..4) et du camion sur l'image de base SANS cochons.
Règles de profondeur (mesurées ensuite par verifier_porcs_v2.py) :
 - les cochons sont triés par la position de leurs pieds à l'écran (y croissant = plus proche) ; ils sont collés sur la TERRE du parc uniquement ;
 - le bâtiment et les silos sont DEVANT le parc : tout pixel de cochon qui tombe sur le toit / un silo est effacé (le cochon est coupé, donc caché derrière) ;
   un cochon peut avoir les pieds derrière le toit (≤ 45 % de sa surface cachée), jamais un pixel de cochon n'est peint sur le toit, un mur ou un silo ;
 - la clôture : un cochon derrière la clôture n'a aucun pixel sur elle ; un cochon devant peut la recouvrir ;
 - les cochons ne recouvrent ni auge, ni abreuvoir, ni auge de FLUX, ni la bauge ; pas de chevauchement entre cochons (cœur du sprite).
    /root/imggen/venv/bin/python porcs_v2_compose.py [graine]"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, porcs_v2_equip as EQ
from dossiers_fermes import DOSSIERS
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SPR = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
T3 = os.path.join(ICI, 'travail', 'v3')
BASE = os.path.join(T3, 'cochons_base', os.environ.get('PORCS_BASE', 'ferme_cochons_ext_v2_base_herbe.png'))
ANC = json.load(open(os.path.join(SPR, 'ancres.json')))
E_PORC = 2.0                                  # facteur de lisibilité (documenté : 1,6 m réel = 13 px à 8 px/m ; x2 -> 26 px)
POSES = {1: 'debout', 2: 'marche, tête basse', 3: 'tête basse', 4: 'couché'}
# fenêtre de la clôture principale : ligne du lisse supérieur (px), mesurée sur l'image de base
LISSE = [(385, 197), (492, 232), (589, 277), (656, 311), (717, 339), (800, 375)]
GATE = [(640, 296), (728, 252)]                # petite clôture de séparation (vers la dalle d'auge de droite)
EQUIP = [('auge', 8.5, 8.0), ('auge', 30.0, 9.0), ('auge', 52.5, 8.5), ('auge', 18.0, 3.5), ('abreuvoir', 17.0, 12.0), ('abreuvoir', 42.5, 6.0), ('abreuvoir', 48.0, 11.5), ('abreuvoir', 37.0, 12.5), ('abreuvoir', 25.5, 5.5), ('abreuvoir', 5.0, 5.5)]


def cam():
    from gabarit_iso import Cam
    return Cam(6, 6, (1024 - 64) * 2 / 12, 1024, 640, marge_bas=24)          # la caméra du gabarit des cochons (sans reconstruire la scène)


def uv(c, x, y):
    s = (y - c.oy) / c.ky; d = (x - c.ox) / c.kx; return ((s + d) / 2, (s - d) / 2)


def y_lisse(x, poly=LISSE):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; return float(np.interp(x, xs, ys, left=ys[0] + (x - xs[0]) * 0.32, right=ys[-1] + (x - xs[-1]) * 0.44))


def masques(rgba, c):
    """Masques de la base (segmentation par la couleur, la géométrie du gabarit ne colle pas au rendu FLUX) :
    T = terre du PARC (composante connexe de pixels « terre » qui contient le parc : les briques du mur, de même teinte, forment une autre composante) ;
    B = toit, silos, tuyaux (non-terre, non-herbe, à ≤ 40 px du parc) : devant le parc, ils cachent les cochons ; CL = bande de clôture ; AL = losange visible."""
    a = np.asarray(rgba); rgb = a[..., :3]; H, W = a.shape[:2]; AL = a[..., 3] > 200
    lab = rgb2lab(rgb / 255.0)
    T0 = (((lab[..., 1] >= 3.0) & (lab[..., 2] >= 5)) | ((lab[..., 0] < 40) & (lab[..., 1] >= 1.0) & (lab[..., 2] >= 2.0))) & (lab[..., 0] > 15) & AL
    T0 = ndi.binary_opening(T0, iterations=1)
    lb, n = ndi.label(T0); T = lb == (1 + int(np.argmax(ndi.sum(T0, lb, range(1, n + 1)))))      # la plus grande composante = le parc
    N = AL & ~T0; ln_, nn = ndi.label(N); ar = ndi.sum(N, ln_, range(1, nn + 1))
    gros = np.isin(ln_, [i + 1 for i, x in enumerate(ar) if x > 20000])
    vert = (lab[..., 1] < -3) & (lab[..., 2] > 0)
    T = ndi.binary_fill_holes(ndi.binary_closing(T, iterations=2)) & AL & ~ndi.binary_dilation(gros & ~vert, iterations=1)
    B = gros & ~vert & (lab[..., 0] > 28) & (lab[..., 2] < 2.5) & (np.abs(lab[..., 1]) < 6) & ndi.binary_dilation(T, iterations=40)
    B = ndi.binary_closing(B, iterations=2)
    yy, xx = np.mgrid[0:H, 0:W]
    ly = np.array([y_lisse(x) for x in range(W)]); CL = (yy >= ly[None, :] - 5) & (yy <= ly[None, :] + 21) & (xx >= 380) & (xx <= 810)
    g0, g1 = GATE; t = np.clip((xx - g0[0]) / (g1[0] - g0[0]), 0, 1); gy = g0[1] + (g1[1] - g0[1]) * t
    CLg = (yy >= gy - 18) & (yy <= gy + 14) & (xx >= g0[0] - 6) & (xx <= g1[0] + 6)
    return dict(T=T, B=B, CL=CL, CLg=CLg, AL=AL, lab=lab)


# ------------------------------------------------------------------ sprites de porcs
def sprite_porc(pose, mir, ech, col=None):
    f = f'porc_{pose}.png'; a = ANC[f]
    im = Image.open(os.path.join(SPR, f)).convert('RGBA')
    k = E_PORC * 8.008 / a['echelle_px_par_m'] * ech
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    ax, ay = a['ancre_x'] * k, a['ancre_y'] * k
    if col is not None: im = recolore(im, col)
    if mir: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    return im, (ax, ay)


BASE_PEAU = None
ROBES = {'rose': None, 'clair': (1.07, 1.03, 1.04), 'rose_fonce': (0.94, 0.86, 0.88), 'duroc': (0.60, 0.40, 0.31), 'duroc_clair': (0.74, 0.52, 0.40)}


def recolore(im, mult):
    """Robe : multiplie les pixels de PEAU (rose) ; yeux, sabots et ombres foncées gardent leur couleur."""
    if mult is None: return im
    a = np.asarray(im).astype(float); rgb = a[..., :3]
    rose = np.clip(((rgb[..., 0] - rgb[..., 2]) - 12) / 30.0, 0, 1)[..., None]
    out = rgb * (1 - rose) + np.clip(rgb * np.array(mult)[None, None], 0, 255) * rose
    return Image.fromarray(np.dstack([out, a[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')


def sprite_equip(nom):
    im, anc = EQ.sprites()[nom]; return im, anc


# ------------------------------------------------------------------ placement
REJ = {}


def _equip_obstacles(c, M):
    T = M['T']; H, W = T.shape; obst = np.zeros((H, W), bool); eq = []
    for (nom, u, v) in EQUIP:
        im, (ax, ay) = sprite_equip(nom); x, y = c.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay)
        a = np.zeros((H, W), bool); al = np.asarray(im.getchannel('A')) > 40
        yy0, xx0 = max(0, y0), max(0, x0); yy1, xx1 = min(H, y0 + im.height), min(W, x0 + im.width)
        if yy1 <= yy0 or xx1 <= xx0: continue
        a[yy0:yy1, xx0:xx1] = al[yy0 - y0:yy1 - y0, xx0 - x0:xx1 - x0]
        if (a & ~T).sum() > 0.08 * a.sum(): print('équipement hors terre (ignoré) :', nom, u, v); continue
        obst |= a; eq.append(dict(nom=nom, u=u, v=v, x=round(x), y=round(y), bbox=[x0, y0, im.width, im.height]))
    return obst, eq


def _essai(c, M, x, y, pose, mir, ech, rob, obst, rects, cache_min=0.0, cache_max=0.0, mode='cluster'):
    """Teste un cochon à (x, y) = pieds. Retourne un dict (ou None) ; chaque refus est compté dans REJ."""
    T, B, CL, CLg, AL = M['T'], M['B'], M['CL'], M['CLg'], M['AL']; H, W = T.shape
    im, (ax, ay) = sprite_porc(pose, mir, ech, ROBES[rob]); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
    if x0 < 1 or y0 < 1 or x1 >= W - 1 or y1 >= H - 1: return None
    al = np.asarray(im.getchannel('A')) > 90; tot = int(al.sum()); sl = (slice(y0, y1), slice(x0, x1))
    def non(k): REJ[k] = REJ.get(k, 0) + 1; return None
    if (obst[sl] & al).any(): return non('obstacle')
    if CLg[sl][al].any(): return non('petite_cloture')
    if (al & ~T[sl] & ~B[sl] & ~CL[sl]).sum() > (14 if cache_min > 0 else 2): return non('hors_terre')
    if (al & ~AL[sl]).any(): return non('hors_losange')
    if (ndi.binary_dilation(al, iterations=7) & M['SILO'][sl]).any(): return non('pres_silo')
    cache = int((B[sl] & al).sum()) / max(1, tot)
    if cache > cache_max or cache < cache_min: return non('cache')
    devant = y > y_lisse(x) + 20                                          # pieds sous le pied de la clôture : le cochon est DEVANT la clôture
    cl_ = (CL[sl] & al).any()
    if cl_ and not devant: return non('derriere_cloture')
    if devant and cl_ and (y - y_lisse(x)) < 22: return non('sur_cloture')
    f = 0.22 if mode == 'cluster' else 0.14
    rc = (x0 + f * im.width, y0 + 0.18 * im.height, x1 - f * im.width, y1 - 0.0 * im.height)
    dmin = 30 if mode == 'seul' else 0
    for r_, (cx_, cy_) in rects:
        if not (rc[2] < r_[0] or rc[0] > r_[2] or rc[3] < r_[1] or rc[1] > r_[3]): return non('chevauche')
        if dmin and math.hypot(x - cx_, y - cy_) < dmin: return non('trop_pres')
    u, v = uv(c, x, y)
    rects.append((rc, (x, y)))
    return dict(u=round(u, 2), v=round(v, 2), x=int(x), y=int(y), pose=pose, mir=bool(mir), ech=round(ech, 3), robe=rob, cache=round(cache, 3), bbox=[x0, y0, im.width, im.height], devant_cloture=bool(devant))


def place(rgba, c, M, graine=7, n=56):
    rnd = random.Random(graine); T, B, CL, CLg = M['T'], M['B'], M['CL'], M['CLg']; H, W = T.shape
    obst, eq = _equip_obstacles(c, M); obst_d = ndi.binary_dilation(obst, iterations=2)
    Tf = T & ~CLg
    bas = np.zeros((H, W), bool)
    for dy in range(1, 14): bas |= np.roll(T, dy, axis=0)
    terre = Tf & ~obst_d; derriere = B & bas & ~obst_d
    ty, tx = np.nonzero(terre); pts = list(zip(tx, ty)); hy, hx = np.nonzero(derriere); hpts = list(zip(hx, hy))
    # centres de grappes : devant chaque auge / abreuvoir (côté caméra) et près des auges de FLUX (bord du parc)
    centres = [(e['x'], e['y'] + (9 if e['nom'] == 'auge' else 7)) for e in eq] + [(600, 182), (640, 198), (790, 292), (835, 318), (700, 228), (470, 205), (430, 195)]
    sortie = []; rects = []
    POSES = [1] * 17 + [2] * 14 + [3] * 14 + [4] * 11                             # debout, marche, tête basse, couché (~ 30 / 25 / 25 / 20 %)
    ROB = ['rose'] * 11 + ['clair'] * 4 + ['rose_fonce'] * 3 + ['duroc'] * 1 + ['duroc_clair'] * 1
    def tire():
        return rnd.choice(POSES), rnd.random() < 0.5, rnd.uniform(0.94, 1.06), rnd.choice(ROB)
    # 1) pigs cachés en partie derrière le bâtiment (pieds derrière le toit) : 6 au plus
    n_h = 0; t = 0
    while n_h < 8 and hpts and t < 8000:
        t += 1; x, y = hpts[rnd.randrange(len(hpts))]; p = _essai(c, M, x, y, *tire(), obst, rects, 0.18, 0.45, 'cluster')
        if p: sortie.append(p); n_h += 1
    # 2) grappes (60 %) puis isolés
    t = 0; n_g = int(n * 0.6)
    while len(sortie) < n_g and t < 30000:
        t += 1; cx, cy = rnd.choice(centres); x = int(round(rnd.gauss(cx, 26))); y = int(round(rnd.gauss(cy, 12)))
        if not (0 <= x < W and 0 <= y < H) or not terre[y, x]: continue
        p = _essai(c, M, x, y, *tire(), obst, rects, 0.0, 0.30, 'cluster')
        if p: sortie.append(p)
    t = 0
    while len(sortie) < n and t < 30000:
        t += 1; x, y = pts[rnd.randrange(len(pts))]
        p = _essai(c, M, x, y, *tire(), obst, rects, 0.0, 0.30, 'seul')
        if p: sortie.append(p)
    return sortie, eq


def poser(rgba, c, M, pigs, eq):
    """Colle auges et abreuvoirs, puis les cochons triés par y des pieds ; ombre sur la terre ; cache par toit / silos (B) et par la clôture pour les cochons derrière."""
    im = rgba.convert('RGBA'); H, W = M['T'].shape; B, T, CL = M['B'], M['T'], M['CL']
    base = np.asarray(im).copy(); Bc = ndi.binary_dilation(B, iterations=2)
    items = [('eq', e['y'], e) for e in eq] + [('pig', p['y'], p) for p in pigs]
    ombres = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ombres)
    # ombres (douces, vers le bas-droite) sous chaque élément
    for kind, _y, e in items:
        if kind == 'pig':
            imp, (ax, ay) = sprite_porc(e['pose'], e['mir'], e['ech'], ROBES[e['robe']]); w = imp.width * 0.46
            dr.ellipse([e['x'] - w * 0.85 + 3, e['y'] - w * 0.2 + 1, e['x'] + w * 1.0 + 3, e['y'] + w * 0.28 + 3], fill=150 if e['pose'] != 4 else 165)
        else:
            imp, (ax, ay) = sprite_equip(e['nom']); w = imp.width * 0.5
            dr.polygon([(e['x'] - w * 0.8, e['y'] + 1), (e['x'] + w * 0.9, e['y'] + 1 + w * 0.45), (e['x'] + w * 1.0 + 6, e['y'] + w * 0.5 + 5), (e['x'] - w * 0.6 + 6, e['y'] + 6)], fill=90)
    sh = np.asarray(ombres.filter(ImageFilter.GaussianBlur(1.3))).astype(float) / 255
    arr = base[..., :3].astype(float); arr = arr * (1 - 0.6 * (sh * (T & ~B))[..., None])
    im = Image.fromarray(np.dstack([arr, base[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')
    couche = Image.new('RGBA', im.size, (0, 0, 0, 0)); couche_p = Image.new('RGBA', im.size, (0, 0, 0, 0)); couche_e = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for kind, _y, e in sorted(items, key=lambda t: t[1]):
        if kind == 'pig':
            imp, (ax, ay) = sprite_porc(e['pose'], e['mir'], e['ech'], ROBES[e['robe']])
            tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay)))
            a = np.asarray(tmp).copy(); cache = Bc.copy()
            if not e['devant_cloture']: cache |= CL                         # derrière la clôture : la clôture repasse devant (aucun pixel dans les faits : sécurité)
            a[cache, 3] = 0; ca = Image.fromarray(a, 'RGBA'); couche.alpha_composite(ca); couche_p.alpha_composite(ca)
        else:
            imp, (ax, ay) = sprite_equip(e['nom']); couche.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay))); couche_e.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay)))
    im.alpha_composite(couche)
    return im, couche_p, couche_e


def camion(im, c):
    class _S: pass
    sc = _S(); sc.cam = c; vl = [dict(nom=n, u=u, v=v, axe=ax, facteur=(f[0] if f else 1.0)) for (n, u, v, ax, *f) in DOSSIERS['cochons']['vehicules']]
    vehs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    return FP.pose_vehicules(im, sc, vl, vehs), vl


def composer(graine=7, n=64, sortie=None):
    c = cam(); base = Image.open(BASE).convert('RGBA'); M = masques(base, c); M['SILO'] = M['B'] & (np.arange(M['B'].shape[1])[None, :] > 690)
    pigs, eq = place(base, c, M, graine, n); im, couche, couche_e = poser(base, c, M, pigs, eq)
    im, vl = camion(im, c)
    sortie = sortie or os.path.join(T3, 'cochons_v2'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    f = os.path.join(sortie, 'ferme_cochons_ext_v2.png'); im.save(f, compress_level=3)
    mb = json.load(open(os.path.join(os.path.dirname(BASE), '_meta', 'ferme_cochons_ext_v2_base.json'))); mb.update(scene='ferme_cochons_ext_v2', graine_pose=graine, E_porc=E_PORC, porcs=pigs, equipements=eq, vehicules=vl, base=os.path.relpath(BASE, RACINE))
    json.dump(mb, open(os.path.join(sortie, '_meta', 'ferme_cochons_ext_v2.json'), 'w'), indent=1)
    ab = json.load(open(os.path.join(os.path.dirname(BASE), 'ancres.json'))); json.dump({'ferme_cochons_ext_v2.png': ab['ferme_cochons_ext_v2_base.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    couche.save(os.path.join(sortie, '_meta', 'couche_animaux.png')); couche_e.save(os.path.join(sortie, '_meta', 'couche_equipements.png'))
    return f, pigs, eq


if __name__ == '__main__':
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    f, pigs, eq = composer(g); print(f, len(pigs), 'porcs', len(eq), 'équipements', REJ)
    q = {}
    for p in pigs: k = (p['u'] >= 30, p['v'] >= 9); q[k] = q.get(k, 0) + 1
    print('quarts', q)
