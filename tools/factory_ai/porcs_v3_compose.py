#!/usr/bin/env python3
"""Site porcin v3 : BASE FLUX (gabarit scenes_porcs3.py -> brut -> détourage géométrique, sol, porte de quai) puis COMPOSITION de sprites :
auges et abreuvoirs, ~52 porcs (sprites isolés du cloud), camion de porcs au quai, camion d'aliment aux silos (+ tuyau souple), tracteur + tonne à lisier, 3 voitures, 2 bacs d'équarrissage, ouvriers.
Règles de pose (mesurées ensuite par verifier_porcs_v3.py) : porcs seulement sur la terre du parc (polygone du gabarit), jamais sur une auge, un abreuvoir, la dalle, l'abri ni le toit (le bâtiment est DEVANT le parc :
un porc derrière le toit est coupé, jamais plus de 45 % caché) ; véhicules, voitures, bacs et ouvriers posés à leurs coordonnées (u, v) du dossier, triés par profondeur, avec ombre.
    /root/imggen/venv/bin/python porcs_v3_compose.py base <graine>      /   composer <graine_flux> [graine_pose]"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import dossier_porcs_v3 as D, scenes_porcs3 as S3, scenes_pilote as SP, scenes_poulets2 as S2, fermes_post as FP, pilote_final as PF
import porcs_v2_compose as C2, porcs_v2_equip as EQ
from porcs_v3_objets import SORTIE as SPR3
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
T3 = os.path.join(ICI, 'travail', 'v3'); NOM = 'ferme_porcs_ext_v3'
SP.SCENES[NOM] = S3.exterieur_porcs3
FACT = dict(camion_betail=1.05, camion_citerne=1.0, tracteur_tonne=1.0, voiture=1.0, bac_equarrissage=1.4, ouvrier=1.2)       # facteurs de lisibilité (documentés dans le dossier)
VEH_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'vehicules')
# équipements du parc (sprites) : positions (u, v) en m, hors de la dalle des auges FLUX, de l'abri et de la bauge
EQUIP = [('auge', 9.5, 16.5), ('auge', 31.0, 14.5), ('auge', 53.0, 9.0), ('auge', 42.0, 22.0),
         ('abreuvoir', 18.5, 14.0), ('abreuvoir', 52.5, 15.5), ('abreuvoir', 27.0, 8.8), ('abreuvoir', 4.5, 9.0), ('abreuvoir', 33.5, 21.5), ('abreuvoir', 57.0, 21.0)]
LONG_AUGE_M = 6.0


def cam(): return S3.exterieur_porcs3()[0].cam


# ------------------------------------------------------------------ BASE
def base(graine, post_extra=None):
    brut = os.path.join(T3, 'out', f'porcs_v3_ext_{graine}.png'); sortie = os.path.join(T3, 'base'); os.makedirs(sortie, exist_ok=True); mes = {}
    def post(im, sc, meta):
        im = FP.corrige_sol(im, sc, mes)
        if post_extra: im = post_extra(im, sc, meta, mes)
        im = FP.peindre_porte_quai(im, sc.cam, meta['porte_quai'])
        return im
    fich, m = PF.finalise(NOM, graine, sortie=sortie, brut=brut, suffixe=f'_base_{graine}', post=post, palette=False)
    return fich, m, mes


# ------------------------------------------------------------------ masques
def masque_poly(shape, cam_, poly_uv, z=0.0):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([cam_.p(u, v, z) for u, v in poly_uv], fill=255); return np.asarray(m) > 0


def masques(cam_, meta):
    H, W = cam_.H, cam_.W
    parc = masque_poly((H, W), cam_, meta['parc'])
    occ = {o['nom']: o for o in meta['occulteurs']}
    bat = S2.masque_occulteurs(cam_, [occ['batiment']], marge=12) | S2.masque_occulteurs(cam_, [o for o in meta['occulteurs'] if o['nom'] in ('silo', 'bureau', 'cuve', 'quai')], marge=3)
    fixes = S2.masque_occulteurs(cam_, [dict(nom='dalle', rect=[(D.DALLE_AUGES[0], D.DALLE_AUGES[1]), (D.DALLE_AUGES[2], D.DALLE_AUGES[3])], haut=1.6), occ['abri']], marge=6)
    ba = D.BAUGE; bauge = masque_poly((H, W), cam_, ba)
    return dict(parc=parc, bat=bat, fixes=fixes, bauge=bauge)


# ------------------------------------------------------------------ sprites
def charge_sprite(nom):
    f = os.path.join(SPR3, nom + '.png'); im = Image.open(f).convert('RGBA'); m = json.load(open(f[:-4] + '.json')); return im, m


def combo_tracteur_tonne(tonne='tonne_lisier'):
    """Sprite composé : tracteur (cap +v) + tonne à lisier attelée DERRIÈRE (−v), à l'échelle du tracteur (120 px/m). Écrit vehicules_v3/tracteur_tonne.png/json."""
    tr = Image.open(os.path.join(VEH_D, 'tracteur.png')).convert('RGBA'); mt = json.load(open(os.path.join(VEH_D, 'tracteur.json')))
    to, mto = charge_sprite(tonne); k = mt['kx_gen'] / mto['kx_gen']; to = to.resize((round(to.width * k), round(to.height * k)), Image.LANCZOS)
    d = 5.45; kx = mt['kx_gen']; dx, dy = d * kx, -d * kx / 2                      # −v de d mètres : x + d·kx, y − d·ky (ky = kx/2)
    ax_t, ay_t = mt['ancre_sol']; ax_o, ay_o = mto['ancre_sol'][0] * k, mto['ancre_sol'][1] * k
    ox_to, oy_to = ax_t + dx - ax_o, ay_t + dy - ay_o                               # coin haut-gauche de la tonne dans le repère du tracteur
    x0, y0 = min(0, ox_to), min(0, oy_to); x1 = max(tr.width, ox_to + to.width); y1 = max(tr.height, oy_to + to.height)
    cv = Image.new('RGBA', (round(x1 - x0), round(y1 - y0)), (0, 0, 0, 0)); cv.alpha_composite(to, (round(ox_to - x0), round(oy_to - y0))); cv.alpha_composite(tr, (round(-x0), round(-y0)))
    bb = cv.getchannel('A').getbbox(); cv = cv.crop(bb)
    meta = dict(nom='tracteur_tonne', kx_gen=kx, ancre_sol=[round(ax_t - x0 - bb[0], 1), round(ay_t - y0 - bb[1], 1)], dims_m=[4.2 + d + 3.3, 2.6], ombre=[[-d - 3.3, 2.1, -1.3, 1.3]])
    f = os.path.join(SPR3, 'tracteur_tonne.png'); cv.save(f); json.dump(meta, open(f[:-4] + '.json', 'w'), indent=1); return cv, meta


FHD = os.path.join(os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')), 'assets', 'factory_hd')
OUVRIER_SPR = {'ouvrier': 'ouvrier_h2_debout', 'ouvrier_marche': 'ouvrier_gilet_bleu_marche', 'ouvrier_orange': 'ouvrier_gilet_orange_debout'}


def sprite_ouvrier(nom):
    """Ouvrier = sprite propre de factory_hd (les mêmes personnages que l'intérieur v2) ; kx_gen calé pour 1,75 m a facteur 1 (hauteur silhouette mesurée / (1,75 m x kz))."""
    fn = OUVRIER_SPR[nom]; anc = json.load(open(os.path.join(FHD, 'ancres.json')))['poses/' + fn + '.png']; im = Image.open(os.path.join(FHD, 'poses', fn + '.png')).convert('RGBA')
    ys = np.nonzero(np.asarray(im.getchannel('A')) > 40)[0]; hs = anc['ancre_y'] - ys.min(); kz = 9.8073; kx = 8.0
    return im, dict(ancre_sol=[anc['ancre_x'], anc['ancre_y']], kx_gen=kx * hs / (1.75 * kz), dims_m=[0.6, 0.6])


def sprite_vehicule(nom, camion_plein=True):
    if nom in OUVRIER_SPR: return sprite_ouvrier(nom)
    if nom == 'camion_betail':
        f = os.path.join(VEH_D, 'camion_betail_plein.png' if camion_plein else 'camion_betail.png'); im = Image.open(f).convert('RGBA'); m = json.load(open(os.path.join(VEH_D, 'camion_betail.json')))
        if camion_plein: m = dict(m, ancre_sol=[m['ancre_sol'][0], m['ancre_sol'][1] + (im.height - 754)])      # le sprite « plein » ajoute 90 px de toit en haut : l'ancre descend d'autant
        return im, m
    if nom == 'camion_citerne': return Image.open(os.path.join(VEH_D, 'camion_citerne.png')).convert('RGBA'), json.load(open(os.path.join(VEH_D, 'camion_citerne.json')))
    return charge_sprite(nom)


def poser_sprites(im, cam_, items, mes_ombre=None):
    """items : dicts (nom_sprite, u, v, cap 'u'|'v', facteur, z=0, ordre=None). Ombre portée vers le bas-droite, tri par profondeur u+v (ou `ordre`). Retourne (image, items avec bbox)."""
    im = im.convert('RGBA'); sh = Image.new('L', im.size, 0); dr = ImageDraw.Draw(sh); couches = []
    for it in sorted(items, key=lambda i: i.get('ordre', i['u'] + i['v'])):
        spr, meta = it['spr']; ech = cam_.kx / meta['kx_gen'] * it['facteur']
        spr = spr.resize((max(1, round(spr.width * ech)), max(1, round(spr.height * ech))), Image.LANCZOS); ax, ay = meta['ancre_sol'][0] * ech, meta['ancre_sol'][1] * ech
        if it['cap'] == 'u': spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        z = it.get('z', 0.0); x, y = cam_.p(it['u'], it['v'], z); th = math.pi / 2 if it['cap'] == 'v' else 0.0
        rects = meta.get('ombre') or [[-meta['dims_m'][0] / 2, meta['dims_m'][0] / 2, -meta['dims_m'][1] / 2, meta['dims_m'][1] / 2]]
        for (f0, f1, l0, l1) in rects:
            pts = []
            for (a, b) in ((f0, l0), (f1, l0), (f1, l1), (f0, l1)):
                a, b = a * it['facteur'], b * it['facteur']
                du = a * math.cos(th) - b * math.sin(th) + 1.2; dv = a * math.sin(th) + b * math.cos(th) + 0.4; pts.append(cam_.p(it['u'] + du, it['v'] + dv, z))
            dr.polygon(pts, fill=95)
        couches.append((spr, (round(x - ax), round(y - ay)))); it['bbox'] = [round(x - ax), round(y - ay), spr.width, spr.height]
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255; al = np.asarray(im.getchannel('A')).astype(float) / 255
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.36 * (sh * (al > 0.5))[..., None])
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA')
    for spr, pos in couches: im.alpha_composite(spr, pos)
    return im, items


def tuyau_souple(im, cam_, p0, p1, aff=0.9):
    """Tuyau souple d'aliment (camion -> raccord du silo) : courbe en chaînette dessinée en Pillow (noir mat + liseré clair), p0/p1 = (u, v, z)."""
    sc = 3; big = Image.new('RGBA', (im.width * sc, im.height * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    A = np.array(cam_.p(*p0)); B = np.array(cam_.p(*p1)); pts = []
    for t in np.linspace(0, 1, 40): q = A + (B - A) * t; q[1] += 22 * math.sin(math.pi * t) * aff; pts.append(tuple(q * sc))
    d.line(pts, fill=(34, 34, 36, 255), width=int(3.4 * sc), joint='curve'); d.line([(x, y - 1.2 * sc) for x, y in pts], fill=(96, 98, 104, 255), width=int(1.0 * sc), joint='curve')
    big = big.resize(im.size, Image.LANCZOS); out = im.convert('RGBA'); out.alpha_composite(big); return out


# ------------------------------------------------------------------ porcs
def place_porcs(cam_, meta, M, n=52, graine=7):
    rnd = random.Random(graine); H, W = M['parc'].shape; parc = ndi.binary_erosion(M['parc'], iterations=4)
    obst = np.zeros((H, W), bool); eq = []; EQs = EQ.sprites()
    for (nom, u, v) in EQUIP:
        im, (ax, ay) = EQs[nom]; x, y = cam_.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay)
        a = np.zeros((H, W), bool); al = np.asarray(im.getchannel('A')) > 40
        y0c, x0c = max(0, y0), max(0, x0); y1c, x1c = min(H, y0 + im.height), min(W, x0 + im.width)
        a[y0c:y1c, x0c:x1c] = al[y0c - y0:y1c - y0, x0c - x0:x1c - x0]
        obst |= a; eq.append(dict(nom=nom, u=u, v=v, x=round(x), y=round(y), bbox=[x0, y0, im.width, im.height]))
    obst_d = ndi.binary_dilation(obst | M['fixes'], iterations=3)
    ty, tx = np.nonzero(parc & ~obst_d); pts = list(zip(tx, ty))
    centres = [(e['x'], e['y'] + (9 if e['nom'] == 'auge' else 7)) for e in eq] + [cam_.p(*c)[:2] for c in ((22, 6), (30, 19), (47, 4), (10, 12), (56, 12), (47, 21), (14, 22))]
    ba = M['bauge']; by, bx = np.nonzero(ba & parc); bpts = list(zip(bx, by))
    sortie = []; rects = []
    POSES = [1] * 17 + [2] * 14 + [3] * 14 + [4] * 11; ROB = ['rose'] * 11 + ['clair'] * 4 + ['rose_fonce'] * 3 + ['duroc'] * 1 + ['duroc_clair'] * 1
    tire = lambda: (rnd.choice(POSES), rnd.random() < 0.5, rnd.uniform(0.94, 1.06), rnd.choice(ROB))

    def essai(x, y, pose, mir, ech, rob, dmin=0):
        im, (ax, ay) = C2.sprite_porc(pose, mir, ech, C2.ROBES[rob]); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 1 or y0 < 1 or x1 >= W - 1 or y1 >= H - 1: return False
        al = np.asarray(im.getchannel('A')) > 90; tot = int(al.sum()); sl = (slice(y0, y1), slice(x0, x1))
        if (obst_d[sl] & al).any(): return False
        cache = int((M['bat'][sl] & al).sum()) / max(1, tot)
        if cache > 0.45: return False
        if (al & ~M['parc'][sl] & ~M['bat'][sl]).sum() > 3: return False                  # les pieds et le corps restent dans le parc (le reste est derrière le toit)
        if (al & ~parc[sl] & ~M['bat'][sl]).sum() > 0.25 * tot: return False
        rc = (x0 + 0.22 * im.width, y0 + 0.18 * im.height, x1 - 0.22 * im.width, y1)
        for r_, (cx_, cy_) in rects:
            if not (rc[2] < r_[0] or rc[0] > r_[2] or rc[3] < r_[1] or rc[1] > r_[3]): return False
            if dmin and math.hypot(x - cx_, y - cy_) < dmin: return False
        rects.append((rc, (x, y))); sx = (x - cam_.ox) / cam_.kx; sy = (y - cam_.oy) / cam_.ky
        sortie.append(dict(u=round((sy + sx) / 2, 2), v=round((sy - sx) / 2, 2), x=int(x), y=int(y), pose=pose, mir=bool(mir), ech=round(ech, 3), robe=rob, cache=round(cache, 3), bbox=[x0, y0, im.width, im.height])); return True
    qd = lambda u, v: (0 if u < 30 else 2) + (0 if v < 13 else 1)
    pts_q = [[] for _ in range(4)]
    for (x, y) in pts:
        sx = (x - cam_.ox) / cam_.kx; sy = (y - cam_.oy) / cam_.ky; pts_q[qd((sy + sx) / 2, (sy - sx) / 2)].append((x, y))
    pts_q = [q_ if q_ else pts for q_ in pts_q]
    t = 0
    while len(sortie) < 6 and bpts and t < 4000:                                       # quelques porcs couchés dans la bauge
        t += 1; x, y = bpts[rnd.randrange(len(bpts))]; essai(x, y, 4, rnd.random() < 0.5, rnd.uniform(0.94, 1.06), rnd.choice(['rose', 'rose_fonce', 'duroc']))
    t = 0
    while len(sortie) < int(n * 0.40) and t < 40000:                                   # grappes devant les auges et abreuvoirs
        t += 1; cx, cy = rnd.choice(centres); x = int(round(rnd.gauss(cx, 26))); y = int(round(rnd.gauss(cy, 11)))
        if 0 <= x < W and 0 <= y < H and parc[y, x] and not obst_d[y, x]: essai(x, y, *tire())
    t = 0
    while sum(1 for q_ in sortie if qd(q_['u'], q_['v']) == 0) < 6 and t < 6000:       # le quart du fond (abri, coin haut) est étroit : on y garantit 6 porcs
        t += 1; x, y = pts_q[0][rnd.randrange(len(pts_q[0]))]; essai(x, y, *tire(), dmin=24)
    t = 0
    while len(sortie) < n and t < 40000:                                               # isolés, sur tout le parc
        t += 1; qn = min(range(4), key=lambda k: (sum(1 for q_ in sortie if qd(q_['u'], q_['v']) == k), rnd.random())) if t % 3 else rnd.randrange(4)      # le quart du parc le moins peuplé d'abord
        x, y = pts_q[qn][rnd.randrange(len(pts_q[qn]))]
        if not essai(x, y, *tire(), dmin=27): continue                                    # un « meneur » isolé (≥ 5 m des autres), puis 1 à 3 compagnons tout près (petit groupe) : répartition irrégulière
        for _ in range(rnd.choice((0, 1, 1, 2, 3))):
            for _t in range(30):
                x2 = int(round(rnd.gauss(x, 22))); y2 = int(round(rnd.gauss(y, 10)))
                if len(sortie) < n and 0 <= x2 < W and 0 <= y2 < H and parc[y2, x2] and not obst_d[y2, x2] and essai(x2, y2, *tire(), dmin=23): break
    return sortie, eq


def poser_parc(im, cam_, M, pigs, eq):
    """Colle auges et abreuvoirs puis les porcs triés par y des pieds ; ombre sur la terre ; les pixels de porc qui tombent sur le bâtiment (masque + 12 px) sont effacés (le porc est derrière)."""
    im = im.convert('RGBA'); H, W = M['parc'].shape; base = np.asarray(im).copy(); EQs = EQ.sprites()
    items = [('eq', e['y'], e) for e in eq] + [('pig', p['y'], p) for p in pigs]
    ombres = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ombres)
    for kind, _y, e in items:
        if kind == 'pig':
            imp, _a = C2.sprite_porc(e['pose'], e['mir'], e['ech'], C2.ROBES[e['robe']]); w = imp.width * 0.46
            dr.ellipse([e['x'] - w * 0.85 + 3, e['y'] - w * 0.2 + 1, e['x'] + w * 1.0 + 3, e['y'] + w * 0.28 + 3], fill=150 if e['pose'] != 4 else 165)
        else:
            imp, _a = EQs[e['nom']]; w = imp.width * 0.5
            dr.polygon([(e['x'] - w * 0.8, e['y'] + 1), (e['x'] + w * 0.9, e['y'] + 1 + w * 0.45), (e['x'] + w * 1.0 + 6, e['y'] + w * 0.5 + 5), (e['x'] - w * 0.6 + 6, e['y'] + 6)], fill=90)
    sh = np.asarray(ombres.filter(ImageFilter.GaussianBlur(1.3))).astype(float) / 255
    arr = base[..., :3].astype(float) * (1 - 0.6 * (sh * (M['parc'] & ~M['bat']))[..., None])
    im = Image.fromarray(np.dstack([arr, base[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')
    couche = Image.new('RGBA', im.size, (0, 0, 0, 0)); couche_p = Image.new('RGBA', im.size, (0, 0, 0, 0)); couche_e = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for kind, _y, e in sorted(items, key=lambda t: t[1]):
        if kind == 'pig':
            imp, (ax, ay) = C2.sprite_porc(e['pose'], e['mir'], e['ech'], C2.ROBES[e['robe']])
            tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay)))
            a = np.asarray(tmp).copy(); a[M['bat'], 3] = 0; ca = Image.fromarray(a, 'RGBA'); couche.alpha_composite(ca); couche_p.alpha_composite(ca)
        else:
            imp, (ax, ay) = EQs[e['nom']]; couche.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay))); couche_e.alpha_composite(imp, (round(e['x'] - ax), round(e['y'] - ay)))
    im.alpha_composite(couche); return im, couche_p, couche_e


# ------------------------------------------------------------------ retouche locale de la base
PARASITES = {201: [((743, 243, 780, 283), 7.0, 'copie'), ((803, 271, 840, 325), 9.0, 'copie')]}   # seed -> [(bbox px, décalage m le long de -u, mode)] : 2 petits « silos » peints par FLUX sur la dalle d'auges (tailles différentes des vrais silos)


def retire_parasites(im, graine, cam_):
    """Recouvre chaque objet parasite. 'copie' : bande clôture + terre prise plus loin le long de -u (décor invariant par translation le long de u), bords fondus.
    'inpaint' : quand la translation recopierait une auge, remplissage OpenCV (Telea) + grain de la terre voisine ; l'alpha (bord du losange) vient de la translation."""
    import cv2
    a = np.asarray(im.convert('RGBA')).astype(float); out = a.copy(); H, W = a.shape[:2]
    for (x0, y0, x1, y1), dm, mode in PARASITES.get(graine, []):
        dx, dy = -dm * cam_.kx, -dm * cam_.ky
        src = np.roll(np.roll(out, -int(round(dy)), axis=0), -int(round(dx)), axis=1)         # pixel (x, y) <- (x + dx, y + dy)
        mk = np.zeros((H, W)); mk[y0:y1, x0:x1] = 1; mk = ndi.gaussian_filter(mk, 1.5)[..., None]
        if mode == 'copie': out = out * (1 - mk) + src * mk; continue
        if mode == 'dalle':                                                                   # reste de l'objet posé sur la dalle de béton : on remet la couleur médiane de la dalle voisine
            rr = out[y0 - 14:y1 + 6, x0 - 40:x0 - 4, :3].reshape(-1, 3); lm = rr @ np.array([0.299, 0.587, 0.114]); sa = (rr.max(axis=1) - rr.min(axis=1)) / np.maximum(rr.max(axis=1), 1)
            dal = np.median(rr[(lm > 150) & (sa < 0.2)], axis=0); out[..., :3] = out[..., :3] * (1 - mk) + dal * mk; out[..., 3:] = out[..., 3:] * (1 - mk) + src[..., 3:] * mk; continue
        m8 = np.zeros((H, W), np.uint8); m8[y0:y1, x0:x1] = 255
        rgb = cv2.inpaint(out[..., :3].clip(0, 255).astype(np.uint8), m8, 4, cv2.INPAINT_TELEA).astype(float)
        ring = ndi.binary_dilation(m8 > 0, iterations=8) & ~ndi.binary_dilation(m8 > 0, iterations=2) & (out[..., 3] > 250)
        sd = float(np.std(out[..., :3][ring].mean(axis=1))) if ring.any() else 8.0
        rng = np.random.default_rng(3); noise = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 0.7) * sd * 0.0
        rgb = rgb + noise[..., None] * (m8[..., None] > 0)
        out[..., :3] = out[..., :3] * (1 - mk) + rgb * mk; out[..., 3:] = out[..., 3:] * (1 - mk) + src[..., 3:] * mk
    return Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGBA')


# ------------------------------------------------------------------ composition complète
def composer(graine_flux, choix, graine_pose=7, n=52, sortie=None, base_png=None):
    """choix : {'voiture_a': 'voiture_a', ...} noms de sprites d'objets déjà finalisés dans vehicules_v3 ; retourne le chemin de l'image finale."""
    sc, meta = S3.exterieur_porcs3(); cam_ = sc.cam
    base_png = base_png or os.path.join(T3, 'base', f'{NOM}_base_{graine_flux}.png'); bim = retire_parasites(Image.open(base_png).convert('RGBA'), graine_flux, cam_)
    M = masques(cam_, meta); pigs, eq = place_porcs(cam_, meta, M, n, graine_pose); im, couche_p, couche_e = poser_parc(bim, cam_, M, pigs, eq)
    # --- logistique
    items = []
    manquants = []
    def add(nom_spr, u, v, cap, fk, **kw):
        try: spr = sprite_vehicule(nom_spr)
        except FileNotFoundError: manquants.append(nom_spr); return
        items.append(dict(nom=nom_spr, u=u, v=v, cap=cap, facteur=FACT[fk], spr=spr, **kw))
    for (nom, u, v, cap, f) in D.VEHICULES:
        if nom == 'tracteur_tonne':
            try: combo_tracteur_tonne()
            except FileNotFoundError: manquants.append('tonne_lisier'); continue
            add('tracteur_tonne', u, v, cap, 'tracteur_tonne')
        else:
            add(nom, u, v, cap, nom)
    for (nom, u, v, cap) in D.VOITURES: add(choix.get(nom, nom), u, v, cap, 'voiture')
    for (nom, u, v) in D.BACS: add(nom, u, v, 'v', 'bac_equarrissage')
    for (nom, u, v, z, role) in D.OUVRIERS: add(choix.get(nom, nom), u, v, 'v', 'ouvrier', z=z, ordre=u + v + 0.5)
    # le tuyau souple passe sous le camion d'aliment (dessiné avant) mais au-dessus du sol
    vc = [x for x in D.VEHICULES if x[0] == 'camion_citerne'][0]; sl = D.SILOS[-1]
    im = tuyau_souple(im, cam_, (vc[1] - 0.6, vc[2] - 4.4, 1.3), (sl[1] + 1.1, sl[2] + 1.8, 0.9))
    im, items = poser_sprites(im, cam_, items)
    sortie = sortie or os.path.join(T3, 'v3'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    f = os.path.join(sortie, 'ferme_cochons_ext_v3.png'); im.save(f, compress_level=3)
    mb = json.load(open(os.path.join(T3, 'base', '_meta', f'{NOM}_base_{graine_flux}.json'))); mb.update(scene='ferme_cochons_ext_v3', graine_flux=graine_flux, graine_pose=graine_pose, E_porc=C2.E_PORC, porcs=pigs, equipements=eq,
                                                                                                   sprites=[{k: v for k, v in it.items() if k in ('nom', 'u', 'v', 'cap', 'facteur', 'z', 'bbox')} for it in items], base=os.path.relpath(base_png, RACINE))
    json.dump(mb, open(os.path.join(sortie, '_meta', 'ferme_cochons_ext_v3.json'), 'w'), indent=1)
    ab = json.load(open(os.path.join(T3, 'base', 'ancres.json'))); json.dump({'ferme_cochons_ext_v3.png': ab[f'{NOM}_base_{graine_flux}.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    couche_p.save(os.path.join(sortie, '_meta', 'couche_animaux.png')); couche_e.save(os.path.join(sortie, '_meta', 'couche_equipements.png'))
    return f, pigs, eq, items


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'base':
        def nett(im, sc, meta, mes):                       # même nettoyage du bord que le poulets v4 (importé, non modifié) : retire les franges de terre/herbe/fond au-delà des arêtes hautes
            import ferme_poulets4 as P4
            im, n = P4.nettoie_hors_losange(im, sc, meta['occulteurs']); mes['px_retires_hors_losange'] = n; return im
        print(base(int(sys.argv[2]), post_extra=nett)[0])
    else:
        sd = int(sys.argv[2]); gp = int(sys.argv[3]) if len(sys.argv) > 3 else 9
        f, pigs, eq, items = composer(sd, {}, gp); print(f, len(pigs), 'porcs', len(items), 'sprites')
