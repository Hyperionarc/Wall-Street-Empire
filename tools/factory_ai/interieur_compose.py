#!/usr/bin/env python3
"""Pose des vaches et des ouvriers (sprites isolés, propres) dans la coupe intérieure de la laiterie v3.
Principe : FLUX peint le lieu VIDE (murs, sols, auges à foin, barrières vertes, carrousel, tanks) ; les êtres vivants sont des sprites posés ensuite, jamais peints par FLUX (donc jamais fusionnés).
Projection d'un sprite de PROFIL : image plane de la vache dans le plan vertical de son axe -> transformation affine de l'écran : échelle horizontale |dx| (dx = déplacement écran d'un mètre de cap),
cisaillement vertical dy/dx (la ligne du dos suit l'axe du bâtiment : pente +0,5 vers +u/-u, -0,5 vers +v/-v, 0 pour la diagonale), pattes restant verticales.
Caps proches de la verticale à l'écran (vers / loin de la caméra) : sprites de FACE ou de DOS (générés par FLUX à partir d'un mannequin, cf. scenes_objets_laiterie3.py)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import vaches_v3_lib as VL
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SOR = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v3')


def prepare(im, ax, ay, sx, sy, s=0.0, mir=False):
    """Redimensionne (sx, sy), miroir horizontal éventuel, cisaillement s autour de l'ancre."""
    im = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.LANCZOS); ax, ay = ax * sx, ay * sy
    if mir: im = im.transpose(Image.FLIP_LEFT_RIGHT); ax = im.width - ax
    if abs(s) > 1e-3:
        w, h = im.size; pad = int(abs(s) * w) + 2
        # sortie (xo, yo) <- entrée (xi, yi) avec xi = xo, yi = yo - pad - s (xo - ax)
        out = im.transform((w, h + 2 * pad), Image.AFFINE, (1, 0, 0, -s, 1, -pad + s * ax), resample=Image.BICUBIC)
        im, ay = out, ay + pad
    return im, (ax, ay)


def cap_ecran(th):
    """Déplacement écran (en unités de kx) d'un mètre de cap th : (dx, dy)."""
    return math.cos(th) - math.sin(th), 0.5 * (math.cos(th) + math.sin(th))


def choisit(th, objets):
    """Choix du sprite pour un cap : 'profil' (vache_1/2 cisaillée), 'face' ou 'dos'. objets : dict de listes de sprites disponibles."""
    dx, dy = cap_ecran(th); n = math.hypot(dx, dy)
    if abs(dx) / n >= TH_PROFIL: return 'profil'
    return 'face' if dy > 0 else 'dos'


def charge_generes(noms_choisis):
    """noms_choisis : {'vache_face': ['vache_face_11', ...], ...} -> {nom: [(image, meta)]}"""
    out = {}
    for k, lst in noms_choisis.items():
        out[k] = []
        for n in lst:
            f = os.path.join(SOR, n + '.png')
            if os.path.exists(f): out[k].append((Image.open(f).convert('RGBA'), json.load(open(f[:-4] + '.json'))))
    return out


def sprite_vache(cam, E, th, rnd, gen, robe='holstein', broute=False):
    """Retourne (image, ancre, type) d'une vache au cap th (profil cisaillé, ou face / dos généré)."""
    typ = choisit(th, gen); kx = cam.kx
    if typ == 'profil':
        pose = 2 if (broute and rnd.random() < 0.5) else 1                     # pose 2 = tête basse (mange dans l'auge) : natif tourné vers la gauche ; pose 1 : natif tourné vers la droite
        f = f'vache_{pose}.png'; a = VL.ANC[f]; im = VL.nettoie(VL.recolore(Image.open(os.path.join(VL.SPR, f)).convert('RGBA'), robe)); im = VL.variante(im, rnd.randint(1, 10 ** 6))
        dx, dy = cap_ecran(th); mir = (dx < 0) if pose == 1 else (dx > 0)
        k0 = E * rnd.uniform(0.95, 1.05) / a['echelle_px_par_m']; sx = k0 * kx * abs(dx); sy = k0 * cam.kz; s = (dy / dx) if dx != 0 else 0.0
        im, anc = prepare(im, a['ancre_x'], a['ancre_y'], sx, sy, s, mir)
        return im, anc, typ
    if typ == 'face' and not gen.get('vache_face'):                          # repli : la vache 3/4 existante (vache_3), regard vers la caméra
        a = VL.ANC['vache_3.png']; im = VL.nettoie(VL.recolore(Image.open(os.path.join(VL.SPR, 'vache_3.png')).convert('RGBA'), robe)); k = E * kx / a['echelle_px_par_m']
        im, anc = prepare(im, a['ancre_x'], a['ancre_y'], k, k * cam.kz / kx, 0.0, rnd.random() < 0.5); return im, anc, typ
    lst = gen.get('vache_' + typ) or []
    if not lst: return None
    im, meta = rnd.choice(lst); k = E * kx / meta['kx_gen']; mir = rnd.random() < 0.5
    im, anc = prepare(im, meta['ancre_sol'][0], meta['ancre_sol'][1], k, k * cam.kz / kx, 0.0, mir); return im, anc, typ


def sprite_humain(cam, E, nom, gen, flip=False):
    lst = gen.get(nom) or []
    if not lst: return None
    im, meta = lst[0]; k = E * cam.kx / meta['kx_gen']
    return prepare(im, meta['ancre_sol'][0], meta['ancre_sol'][1], k, k * cam.kz / cam.kx, 0.0, flip)


def ombre_sol(layer, x, y, w, ep=0.17):
    d = ImageDraw.Draw(layer); d.ellipse([x - w * 0.55, y - w * ep + 1, x + w * 0.55, y + w * ep + 1], fill=95)


TH_PROFIL = 0.62        # v4 : 0.8 (un poste de carrousel à moins de ~34° de la verticale d'écran se dessine de face ou de dos)
BROUTE_FOND = True          # v4 : False = la rangée du fond garde la tête haute (la tête baissée, très cisaillée, se lisait comme un dos)


def composer(base, cam, plan, gen, E_vache=1.18, E_hum=1.3, graine=7, hp=0.5, carr=None, E_carr=1.0, rang_fn=None):
    """base : RGBA de la coupe vide. plan = (rangees, carrousel, humains) de scenes_laiterie3_int.plan_interieur. Retourne (image, liste des éléments posés)."""
    rnd = random.Random(graine); im = base.convert('RGBA'); W, H = im.size; kz = cam.kz
    deb, car, hum = plan; items = []; ombres = Image.new('L', im.size, 0); log = []
    arr = np.asarray(im).astype(float); lum = arr[..., :3] @ np.array([0.299, 0.587, 0.114])
    def eclairage(x, y):
        loc = lum[max(0, int(y) - 5):int(y) + 5, max(0, int(x) - 12):int(x) + 12]; fl = float(np.median(loc)) if loc.size else 150.0
        return float(np.clip(0.52 + 0.55 * fl / 200.0, 0.62, 1.02))
    def ajoute(spr, anc, u, v, z, nom, th=None, prof=None, extra=None):
        x, y = cam.p(u, v, z); x0, y0 = round(x - anc[0]), round(y - anc[1])
        items.append((u + v + (0 if prof is None else prof), spr, (x0, y0), x, y, len(log))); ombre_sol(ombres, x + 3, y, spr.width * 0.7)
        log.append(dict(nom=nom, u=round(u, 2), v=round(v, 2), z=z, th=None if th is None else round(th, 2), bbox=[x0, y0, spr.width, spr.height], **(extra or {})))
    robes = ['holstein'] * 24 + ['pie_rousse'] * 2 + ['rousse_claire']
    for (u, v, th) in deb:                                                   # rangées face à face
        r = sprite_vache(cam, E_vache, th, rnd, gen, rnd.choice(robes), broute=(u > 44 and abs(math.cos(th)) > 0.9 and (BROUTE_FOND or math.cos(th) < 0)))
        if rang_fn is not None: r = rang_fn(cam, E_vache, u, v, th, r) or r          # v5 : sprite de remplacement (ou None = on garde celui-ci)
        if r: ajoute(r[0], r[1], u, v, 0.0, 'vache_rangee', th, extra=dict(type=r[2]))
    cu, cv = carr['cu'], carr['cv']
    clus = []
    for (u, v, th) in car:                                                   # vaches du carrousel (tête vers l'extérieur) + griffes bleues branchées sous le pis
        r = sprite_vache(cam, E_carr, th, rnd, gen, rnd.choice(robes))
        if not r: continue
        ajoute(r[0], r[1], u, v, hp, 'vache_carrousel', th, extra=dict(type=r[2]))
        uc, vc = cu + 3.2 * math.cos(th), cv + 3.2 * math.sin(th); clus.append((uc, vc, th))
    for (nom, u, v, z, th) in hum:
        flip = nom in ('ouvrier_jauge',) and False
        r = sprite_humain(cam, E_hum, nom, gen, flip)
        if r: ajoute(r[0], r[1], u, v, z, nom, th, prof=1.5)
    ombres = ombres.filter(ImageFilter.GaussianBlur(1.3)); sm = np.asarray(ombres).astype(float) / 255; al = arr[..., 3] > 128
    arr[..., :3] *= (1 - 0.45 * (sm * al)[..., None]); im = Image.fromarray(arr.astype('uint8'), 'RGBA')
    cl = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cl)
    liste = [(p, 'spr', s, pos, x, y) for (p, s, pos, x, y, _i) in items]
    for (uc, vc, th) in clus:                                                # griffe + tuyau vers l'anneau de lait
        liste.append((uc + vc + 0.35, 'clus', (uc, vc, th), None, None, None))
    for (p, typ, s, pos, x, y) in sorted(liste, key=lambda t: t[0]):
        if typ == 'spr':
            a = np.asarray(s).astype(float); a[..., :3] = np.clip(a[..., :3] * eclairage(x, y), 0, 255); cl.alpha_composite(Image.fromarray(a.astype('uint8'), 'RGBA'), pos)
        else:
            uc, vc, th = s; xa, ya = cam.p(uc, vc, hp + 0.62); xb, yb = cam.p(cu + 2.7 * math.cos(th), cv + 2.7 * math.sin(th), hp + 1.75)
            d.line([(xa, ya), (xb, yb)], fill=(70, 130, 215, 255), width=2); d.ellipse([xa - 3, ya - 2, xa + 3, ya + 2], fill=(40, 100, 200, 255), outline=(220, 230, 240, 255))
    im.alpha_composite(cl)
    # visibilité de chaque sprite après recouvrement par ceux dessinés après lui (contrôle « pas de fusion »)
    ordre = sorted(items, key=lambda t_: t_[0]); devant = np.zeros((H, W), bool)
    for (p, s, pos, x, y, i) in reversed(ordre):
        mk = np.zeros((H, W), bool); a = np.asarray(s.getchannel('A')) > 90; h, w = a.shape; ys, xs = max(0, pos[1]), max(0, pos[0]); ye, xe = min(H, pos[1] + h), min(W, pos[0] + w)
        if ye > ys and xe > xs: mk[ys:ye, xs:xe] = a[ys - pos[1]:ye - pos[1], xs - pos[0]:xe - pos[0]]
        log[i]['visible'] = round(float((mk & ~devant).sum() / max(1, mk.sum())), 3); devant |= mk
    return im, log
