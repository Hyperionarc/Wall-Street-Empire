#!/usr/bin/env python3
"""Poules en sprites (assets/phase2_hd_cloud/poule_blanche|poule_brune|coq _1..4 : 4 poses chacune) posées dans le parc d'herbe de la ferme de poulets v2.
Échelle : 1 poule = 0,45 m, la caméra donne cam.kx px par mètre, facteur de lisibilité E (dossier : 4,2 ; les porcs sont à 1,8, les vaches à 1,5, une poule réelle ferait 3,6 px).
Règles de pose (toutes mesurées ensuite par verifier_poulets2.py) : jamais sur le bâtiment ni sur un volume (enveloppe convexe du volume, marge 3 px), jamais dans la cour,
3,2 m de recul devant les clôtures proches de la caméra, pas de recouvrement entre poules, ordre de profondeur u + v croissant, ombre douce au pied.
    /root/imggen/venv/bin/python poules_lib.py     (aperçu rapide sur le gabarit)"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SPR = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
ANC = json.load(open(os.path.join(SPR, 'ancres.json')))
ESPECES = {'blanche': ('poule_blanche', 0.45), 'brune': ('poule_brune', 0.45), 'coq': ('coq', 0.5)}
MARGE_BAT = 22
POSES = {1: 'debout', 2: 'picore', 3: 'marche', 4: 'dos'}


def charge(espece, pose, kx_px_m):
    """Sprite redimensionné à kx_px_m (px par mètre réel de poule) -> (RGBA, (ancre_x, ancre_y))."""
    nom, _L = ESPECES[espece]; f = f'{nom}_{pose}.png'; a = ANC[f]
    im = Image.open(os.path.join(SPR, f)).convert('RGBA'); ech = kx_px_m / a['echelle_px_par_m']
    im = im.resize((max(1, round(im.width * ech)), max(1, round(im.height * ech))), Image.LANCZOS)
    return im, (a['ancre_x'] * ech, a['ancre_y'] * ech)


def dans_poly(P, u, v):
    c = False
    for i in range(len(P)):
        (a, b), (c2, d) = P[i], P[(i + 1) % len(P)]
        if (b > v) != (d > v) and u < (c2 - a) * (v - b) / (d - b) + a: c = not c
    return c


def zone_ok(P, u, v, recul=3.2, bord=1.2):
    """Dans le parc, avec recul devant les clôtures proches de la caméra (u = 59,2 ; v = 45,5 ; v = 32,2) et un petit recul le long des clôtures du fond."""
    if not dans_poly(P, u, v): return False
    umax = max(p[0] for p in P); vmax = max(p[1] for p in P); umin = min(p[0] for p in P); vmin = min(p[1] for p in P)
    if u > umax - recul or u < umin + bord or v < vmin + bord or v > vmax - recul: return False
    if v > 32.2 - recul and u < 53.5 + 0.2: return False           # le long de la clôture arrière du bâtiment
    return True


def placer(cam, meta, E, n, graine=11, masque_vol=None, par_poste=0):
    """Positions des poules. Retourne une liste de dicts (u, v, espece, pose, mir). masque_vol : masque écran (bool) des volumes (déjà dilaté)."""
    from scenes_poulets2 import masque_occulteurs
    rnd = random.Random(graine); P = meta['parc']; kx = cam.kx * E
    mv = masque_vol if masque_vol is not None else (masque_occulteurs(cam, [o for o in meta['occulteurs'] if o['nom'] != 'batiment'], marge=3) | masque_occulteurs(cam, [o for o in meta['occulteurs'] if o['nom'] == 'batiment'], marge=MARGE_BAT))       # le toit rendu par FLUX déborde de 6-8 px du gabarit : marge de 22 px autour du bâtiment
    lib = {}
    def spr(esp, pose):
        if (esp, pose) not in lib: lib[(esp, pose)] = charge(esp, pose, kx)
        return lib[(esp, pose)]
    centres_f = [('mangeoire', *c) for c in meta['feed']] + [('abreuvoir', *c) for c in meta['drink']] + [('cabane', a[0], a[1]) for a in meta['arks']] + [('mangeoire', a[0], a[1]) for a in meta.get('augets', [])]
    prairies = []
    while len(prairies) < 16:
        u, v = rnd.uniform(1, 59), rnd.uniform(1, 45)
        if zone_ok(P, u, v): prairies.append(('prairie', u, v))
    sortie = []; rects = []; essais = 0

    def tente(u, v, typ, pose=None):
        if not zone_ok(P, u, v): return False
        r = rnd.random(); esp = 'blanche' if r < 0.47 else ('brune' if r < 0.94 else 'coq')
        pose = pose or (2 if (typ in ('mangeoire', 'abreuvoir') and rnd.random() < 0.7) else rnd.choice([1, 1, 3, 3, 2, 4]))
        im, (ax, ay) = spr(esp, pose); mir = rnd.random() < 0.5
        if mir: ax = im.width - ax
        x, y = cam.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 0 or y0 < 0 or x1 >= cam.W or y1 >= cam.H: return False
        if mv[y0:y1, x0:x1].any(): return False                      # recouvre un volume (bâtiment, silo, cabane, mangeoire...) : refusé
        rc = (x0 + 0.15 * im.width, y0 + 0.2 * im.height, x1 - 0.15 * im.width, y1 - 0.02 * im.height)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): return False
        rects.append(rc); sortie.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=mir, type=typ, bbox=[x0, y0, im.width, im.height])); return True

    if par_poste:                                                    # d'abord `par_poste` poules autour de chaque mangeoire, auge et abreuvoir (elles mangent, picorent, boivent)
        for typ, cu, cv in [c for c in centres_f if c[0] != 'cabane']:
            k = 0; t = 0
            while k < par_poste and t < 400:
                t += 1; a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(1.6, 4.6)
                if tente(cu + d * math.cos(a), cv + d * math.sin(a), typ): k += 1
    n_grappe = int(n * 0.66)
    while len(sortie) < n and essais < 60000:
        essais += 1
        if len(sortie) < n_grappe:
            typ, cu, cv = rnd.choice(centres_f + prairies * 2) if rnd.random() < 0.6 else rnd.choice(prairies)
            sg = {'mangeoire': 1.9, 'abreuvoir': 1.8, 'cabane': 2.6, 'prairie': 3.2}[typ]
            u, v = rnd.gauss(cu, sg), rnd.gauss(cv, sg)
        else:
            typ = 'isolee'; u, v = rnd.uniform(1, 59), rnd.uniform(1, 45)
        tente(u, v, typ)
    return sortie


def poser(im, cam, poules, E, retourne_couche=False):
    """Colle les poules (ordre de profondeur u + v croissant) avec une ombre douce vers le bas-droite."""
    im = im.convert('RGBA'); kx = cam.kx * E; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); pl = Image.new('RGBA', im.size, (0, 0, 0, 0)); cache = {}
    for p in sorted(poules, key=lambda p: p['u'] + p['v']):
        k = (p['espece'], p['pose'])
        if k not in cache: cache[k] = charge(p['espece'], p['pose'], kx)
        spr, (ax, ay) = cache[k]
        if p['mir']: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = cam.p(p['u'], p['v'], 0); w = spr.width * 0.5
        ImageDraw.Draw(sh).ellipse([x - w * 0.9 + 2, y - w * 0.22 + 1, x + w * 1.0 + 2, y + w * 0.3 + 2], fill=(0, 0, 0, 95))
        pl.alpha_composite(spr, (round(x - ax), round(y - ay)))
    sh = sh.filter(ImageFilter.GaussianBlur(1.0))
    al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.45 * s_[..., None])
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); im.alpha_composite(pl)
    return (im, np.asarray(pl.getchannel('A'))) if retourne_couche else im


if __name__ == '__main__':
    import scenes_poulets2 as S2
    from dossiers_fermes import DOSSIERS
    s, m = S2.exterieur_poulets2(); D = DOSSIERS['poulets_v2']
    po = placer(s.cam, m, D['E_poule'], D['n_ext']); print(len(po), 'poules placées')
    g = poser(s.rendu(), s.cam, po, D['E_poule']); g.convert('RGB').save(os.path.join(ICI, 'travail', 'v2', 'gab', 'poulets_v2_poules_sur_gabarit.png'))
