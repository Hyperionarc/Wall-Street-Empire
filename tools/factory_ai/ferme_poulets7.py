#!/usr/bin/env python3
"""Extérieur poulets v7 (re-audit fonctionnel F+ du 15 déc., v6 : 1 majeur « aucun humain ») : v6 + 4 ouvriers en action (chargement des œufs au quai, ramassage dans une cabane du parc avec caisse jaune,
distribution d'aliment au seau près d'une mangeoire, opérateur au pied du silo), palette d'œufs au quai, camion collé au quai, poules en GROUPES naturels (mangeoires, abreuvoirs, ombre des abris, picorage) au lieu du confetti,
objet noir de la rampe effacé. Pas de FLUX : base = v6 sans poules (équipements nets déjà dessinés).
    /root/imggen/venv/bin/python ferme_poulets7.py -> travail/v2/cand/poulets_v7/"""
import json, math, os, random, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets2 as S2, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, humains_acteurs as HA
T = FP.T; NOM = 'ferme_poulets_ext_v7'; PIL_D = FP.PIL_D; ndi = F6.ndi
E_POULE = 1.5; DMIN = 0.62; GRAINE = 31
CAMION_V = 53.9                                                    # centre du camion (L = 9 m) : arrière à v = 49,4, contre la face du quai (v = 49,5)
KRAFT = (204, 170, 120); BLEU_FR = (70, 120, 180)


def efface_objet_noir(im, rect=(1000, 1010, 1090, 1095), decal=(46, 23)):
    """Efface l'objet noir sans usage posé sur l'arête de la rampe du quai, puis son ombre sombre : en deux temps, chaque zone est remplacée par la texture voisine prise plus loin le long de l'arête (décalage dans l'axe u), bord adouci."""
    a = np.asarray(im).copy().astype(float); x0, y0, x1, y1 = rect; lum = a[..., :3].mean(axis=2); alpha = a[..., 3].copy(); npx = 0
    noyau = np.zeros(a.shape[:2], bool); noyau[y0:y1, x0:x1] = lum[y0:y1, x0:x1] < 90; ombre = np.zeros(a.shape[:2], bool); ombre[1050:1100, 1050:1105] = lum[1050:1100, 1050:1105] < 112
    for msk, it in ((noyau, 5), (ombre, 3)):
        m = ndi.binary_dilation(msk, iterations=it); mf = ndi.gaussian_filter(m.astype(float), 1.2); src = np.roll(a, shift=(decal[1], decal[0]), axis=(0, 1))
        a = a * (1 - mf[..., None]) + src * mf[..., None]; npx += int(m.sum())
    a[..., 3] = alpha
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'), npx


def poly(d, cam, pts, col, ol=None):
    P = [cam.p(*p) for p in pts]; d.polygon(P, fill=col)
    if ol: d.line(P + [P[0]], fill=ol, width=1)


def boite(d, cam, u0, u1, v0, v1, z0, z1, col):
    sh = lambda c, f: tuple(max(0, min(255, int(x * f))) for x in c); o = sh(col, 0.5)
    poly(d, cam, [(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)], sh(col, 0.86), o); poly(d, cam, [(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)], sh(col, 0.66), o); poly(d, cam, [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)], sh(col, 1.1), o)


def palette_oeufs(im, cam, u, v, z=0.0):
    """Palette 1,2 x 0,8 m de cartons kraft empilés (3 couches), feuillard bleu, étiquettes : les œufs partent au quai."""
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ov = [cam.p(u + du, v + dv, z) for (du, dv) in ((0.1, 0.0), (1.5, 0.0), (1.5, 1.0), (0.1, 1.0))]; sd = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sd).polygon(ov, fill=(0, 0, 0, 70)); im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(2)))
    boite(d, cam, u, u + 1.2, v, v + 0.8, z, z + 0.14, (176, 140, 90))
    for k in range(3):
        z0 = z + 0.14 + 0.28 * k
        for m in range(2):
            for kk in range(2): boite(d, cam, u + 0.05 + kk * 0.57, u + 0.57 + kk * 0.57, v + 0.04 + m * 0.4, v + 0.40 + m * 0.4, z0, z0 + 0.28, KRAFT)
    for (u0, u1, v0, v1, a, b) in ((u, u + 1.2, v + 0.8, v + 0.8, None, None),):
        poly(d, cam, [(u, v + 0.8, z + 0.58), (u + 1.2, v + 0.8, z + 0.58), (u + 1.2, v + 0.8, z + 0.64), (u, v + 0.8, z + 0.64)], BLEU_FR)
    for kk in range(2):                                                                                          # étiquettes (blanc) sur la face avant des cartons du devant
        poly(d, cam, [(u + 0.12 + kk * 0.57, v + 0.8, z + 0.2), (u + 0.32 + kk * 0.57, v + 0.8, z + 0.2), (u + 0.32 + kk * 0.57, v + 0.8, z + 0.34), (u + 0.12 + kk * 0.57, v + 0.8, z + 0.34)], (246, 244, 238))
    im.alpha_composite(lay)


def seau(d, x, y, ech, mir):
    s = -1 if mir else 1; cx = x + s * 37 * ech; cy = y - 82 * ech; w = 9 * ech; h = 15 * ech
    d.polygon([(cx - w, cy - h / 2), (cx + w, cy - h / 2), (cx + w * 0.78, cy + h / 2), (cx - w * 0.78, cy + h / 2)], fill=(120, 130, 142, 255), outline=(60, 66, 74, 255))
    d.ellipse([cx - w, cy - h / 2 - 1.5 * ech, cx + w, cy - h / 2 + 2.5 * ech], fill=(236, 196, 60, 255), outline=(150, 110, 20, 255))                          # aliment jaune dans le seau
    d.arc([cx - w * 0.9, cy - h * 0.95, cx + w * 0.9, cy - h * 0.1], 180, 360, fill=(50, 54, 60, 255), width=max(1, int(ech * 1.4)))


def placer_poules7(cam2, m_, eq_dessin, humains_zones, E=E_POULE, graine=GRAINE, dmin=DMIN):
    """Poules en groupes : autour de chaque mangeoire (nombreuses, qui picorent), de chaque abreuvoir, à l'ombre des abris (côté +u/+v), + quelques isolées ; jamais sur un volume ni dans les zones des ouvriers."""
    rnd = random.Random(graine); P = m_['parc']; kx = cam2.kx * E; shape = (cam2.H, cam2.W)
    occ_bat = [o for o in m_['occulteurs'] if o['nom'] == 'batiment']; occ_autres = [o for o in m_['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')]
    mv = S2.masque_occulteurs(cam2, occ_autres, marge=6) | S2.masque_occulteurs(cam2, occ_bat, marge=48)
    for (kind, u, v, th) in eq_dessin:                                           # empreinte écran réelle de la mangeoire / de l'abreuvoir dessinés (échelle 0,75) : rectangle, pas l'enveloppe haute de 2,5 m
        cx, cy = cam2.p(u, v, 0); hw, ht = (26, 28) if kind == 'feed' else (24, 24); mv[max(0, int(cy - ht)):int(cy + 10), max(0, int(cx - hw)):int(cx + hw)] = True
    lib = {}
    def spr(esp, pose):
        if (esp, pose) not in lib: lib[(esp, pose)] = PL.charge(esp, pose, kx)
        return lib[(esp, pose)]
    groupes = []                                                                  # (u, v, sigma, n, type)
    for c in m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])]: groupes.append((c[0], c[1], 1.3, rnd.randint(18, 24), 'feed'))
    for c in m_['drink']: groupes.append((c[0], c[1], 1.1, rnd.randint(10, 14), 'drink'))
    for (u, v, th) in m_['arks']:
        if v < 31: groupes.append((u + 3.4, v, 1.3, rnd.randint(12, 16), 'ombre'))      # ombre des abris : l'ombre portée est du côté +u
    for h in humains_zones: groupes.append((h[0], h[1], 1.8, rnd.randint(6, 9), 'suit'))      # quelques poules suivent l'ouvrier qui nourrit
    out = []; rects = []; pos = []
    def tente(u, v, typ):
        if not PL.zone_ok(P, u, v): return False
        if any((u - a) ** 2 + (v - b) ** 2 < dmin ** 2 for a, b in pos): return False
        r = rnd.random(); esp = 'blanche' if r < 0.47 else ('brune' if r < 0.94 else 'coq')
        pose = 2 if (typ in ('feed', 'drink', 'suit') and rnd.random() < 0.55) else rnd.choice([1, 1, 3, 3, 4]) if typ != 'ombre' else rnd.choice([1, 3, 3])
        im, (ax, ay) = spr(esp, pose); mir = rnd.random() < 0.5
        if mir: ax = im.width - ax
        x, y = cam2.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 2 or y0 < 2 or x1 >= cam2.W - 2 or y1 >= cam2.H - 2 or mv[y0:y1, x0:x1].any(): return False
        rc = (x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): return False
        rects.append(rc); pos.append((u, v)); out.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=mir, type=typ, bbox=[x0, y0, im.width, im.height])); return True
    for (cu, cv, sg, n, typ) in groupes:
        k = 0; essais = 0
        while k < n and essais < 600:
            essais += 1
            if tente(rnd.gauss(cu, sg), rnd.gauss(cv, sg), typ): k += 1
    k = 0; essais = 0
    while k < 28 and essais < 20000:
        essais += 1
        if tente(rnd.uniform(1, 59), rnd.uniform(1, 45), 'isolee'): k += 1
    return out


HUMAINS = [   # nom, pose, (u, v, z), miroir, retouche, accessoire, rôle
    ('h3', 'porte_carton', (48.6, 48.3, 1.3), False, HA.retouche_boites, None, 'charge les boîtes d\'œufs du quai vers le camion'),
    ('f2', 'porte_carton', (46.0, 19.9, 0.0), False, HA.retouche_caisse, None, 'ramasse les œufs dans l\'abri et emporte la caisse jaune'),
    ('gilet_bleu', 'marche', (23.6, 20.7, 0.0), False, None, seau, 'distribue l\'aliment au seau près de la mangeoire'),
    ('h1', 'machine', (10.4, 50.6, 0.0), False, None, None, 'commande la vis / le silo à aliment (coffret de commande)'),
]


def construire(sortie):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = efface_objet_noir(base)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    palette_oeufs(base, cam2, 41.0, 46.9, 1.3); palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    zones = [h[2] for h in HUMAINS if h[1] == 'marche']
    poules = placer_poules7(cam2, m_, ed, zones); im = PL.poser(base, cam2, poules, E_POULE)
    hum = []
    for (nom, pose, (u, v, z), mir, ret, acc, role) in sorted(HUMAINS, key=lambda h: h[2][0] + h[2][1]):
        hh = HA.pose_humain(im, cam2, u, v, nom, pose, z=z, mir=mir, retouche=ret, accessoire=acc, ombre=1.0); hh['role'] = role; hum.append(hh)
    vl = [dict(x) for x in mj['vehicules_poses']]
    for x in vl:
        if x['nom'] == 'camion_betail': x['v'] = CAMION_V
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(im, F6.ScG(cam2), vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(scene=NOM, poules=poules, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=E_POULE, graine_poules=GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7]])
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v7'); out, M = construire(sortie); print('ok poules', len(M['poules']), 'humains', len(M['humains']), out.size)
