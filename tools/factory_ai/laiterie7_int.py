#!/usr/bin/env python3
"""INTÉRIEUR v6 = v5 + correctifs de l'audit fonctionnel (F+3..F+8) :
  carrousel de traite cohérent : 22 postes occupés tout autour de la plateforme (profil, 3/4, face, dos choisis selon le cap à l'écran), TOUTES les vaches avec une griffe (gobelets + flexible noir + tuyau à lait blanc)
  reliée à un anneau à lait en inox autour de la fosse ; conduite de lait jusqu'aux cuves ; écran de traite sur le moyeu ; 3 ouvriers dans la fosse (gobelets, trempage, écran) ;
  file d'attente de 3 vaches qui entrent ; stabulation : un ouvrier pousse le foin (brouette), un racle le lisier (allée sale d'un côté / propre de l'autre) ; pattes avant de la rangée du fond derrière la barrière.
  GI=11 /root/imggen/venv/bin/python laiterie6_int.py 705"""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import cv2
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import laiterie5_int as L5
import scenes_laiterie3_int as SI, interieur_compose as IC, laiterie3_int as L3, vaches_v3_lib as VL, fermes_post as FP
import scenes_objets_laiterie3 as O3
SI.V4 = True; IC.BROUTE_FOND = False; IC.TH_PROFIL = 0.8; L3.NOM = 'ferme_bovins_int_v7'
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
SPR5 = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v5')
T5 = os.path.join(ICI, 'travail', 'v5')
CARRE = SI.CARRE; CU, CV, HP = CARRE['cu'], CARRE['cv'], CARRE['h']
NB = int(os.environ.get('NB', '16')); RC = float(os.environ.get('RC', '3.9')); E_CARR = float(os.environ.get('E_CARR', '0.85'))
VIDES = (0, NB - 1)                                   # 2 postes laissés libres à l'entrée (côté +u, vers la file d'attente)
U_FRONT = float(os.environ.get('U_FRONT', '53.1'))
U_FOND = float(os.environ.get('U_FOND', '44.9'))     # rangée du fond reculée (v5 : 45.5) : les pattes avant restent derrière la barrière
ACIER = (176, 182, 190); NOIR = (26, 26, 28)
R_ANNEAU, Z_ANNEAU = 2.45, HP + 1.35
SEED_HUM = {'ouvrier_brouette': 21, 'ouvrier_racloir': 21, 'ouvrier_spray': 21, 'ouvrier_tuyau': 21, 'ouvrier_berger': 21}


def charge5(noms_seed):
    out = {}
    for n, sd in noms_seed.items():
        f = os.path.join(SPR5, f'{n}_{sd}.png')
        if os.path.exists(f): out[n] = [(Image.open(f).convert('RGBA'), json.load(open(f[:-4] + '.json')))]
    return out


# ---------------------------------------------------------------- décor : allée sale / propre, conduite de lait, écran
def monde_inverse(cam, W, H):
    """Pour chaque pixel : (u, v) du point du SOL (z = 0) qui s'y projette."""
    x0, y0 = cam.p(0, 0, 0); X, Y = np.meshgrid(np.arange(W), np.arange(H)); du = (X - x0) / cam.kx; sm = (Y - y0) / (cam.kx / 2)
    return (sm + du) / 2, (sm - du) / 2


def bruit(shape, sig, seed):
    r = np.random.default_rng(seed).normal(0, 1, shape); r = ndi.gaussian_filter(r, sig); return r / (r.std() + 1e-6)


def allee_sale_propre(vide, cam, v_rac, v_fin=45.6):
    """Allée centrale en terre/fourrage : derrière le racleur (v < v_rac) le sol est raclé, clair, à stries parallèles ; devant la lame (v > v_rac) c'est du lisier brun-vert foncé, luisant, avec des bouses."""
    a = np.asarray(vide).astype(float); H, W = a.shape[:2]; U, V = monde_inverse(cam, W, H)
    rgb = a[..., :3]; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    terre = (r > g + 6) & (g > b + 6) & ((0.299 * r + 0.587 * g + 0.114 * b) < 160)                                          # pixels de terre rouge-brun (pas le foin jaune, pas le vert, pas le gris)
    terre = ndi.binary_closing(ndi.binary_opening(terre, iterations=2), iterations=2)
    pts = np.array([cam.p(u, v, z) for u in (50.4, 51.3) for v in (12.0, 46.5) for z in (0.0, 0.7)], np.float32)                # barrière + auge proches : leurs pixels ne sont pas du sol
    cache = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(cache, cv2.convexHull(pts).astype(np.int32), 255); cache = ndi.binary_dilation(cache > 0, iterations=3)
    bande = (U > 47.2) & (U < 50.85) & (V > 12.4) & (V < v_fin) & terre & ~cache
    front = v_rac + 0.5 * bruit((H, W), 8, 3) * 0.5 + 0.25 * bruit((H, W), 3, 4)                # limite irrégulière
    sale = bande & (V > front); propre = bande & (V <= front)
    n1 = bruit((H, W), 1.0, 5); n2 = bruit((H, W), 5, 6); n3 = bruit((H, W), 2.2, 8); n4 = bruit((H, W), 11, 9)
    # lisier vu de dessus : nappes sombres à bords FRANCS, liseré humide clair, flaques brillantes, bouses, traînées du racloir (stries le long de l'allée)
    nappe = ((n2 * 0.8 + n4 * 0.5 + 0.15) > 0) & sale
    nappe = ndi.binary_opening(nappe, iterations=1)
    cov = ndi.gaussian_filter(nappe.astype(float), 0.55)[..., None]
    bord = (nappe & ~ndi.binary_erosion(nappe, iterations=1)); bordf = ndi.gaussian_filter(bord.astype(float), 0.5)[..., None]
    trainee = (np.sin(U * 17.0 + 3.0 * n4) > 0.55) & sale & (V < v_rac + 7.0)                       # sillons du racloir derrière la lame
    base = np.array([58, 44, 27.0]) + n3[..., None] * 5 + trainee[..., None] * np.array([-14, -11, -8.0])
    flaq = (n2 > 1.15) & nappe; fl = ndi.gaussian_filter(flaq.astype(float), 0.55)[..., None]
    base = base * (1 - fl) + np.array([88, 86, 74.0]) * fl
    bz = ndi.gaussian_filter(((bruit((H, W), 2.0, 7) > 1.45) & sale).astype(float), 0.5)[..., None]
    base = base * (1 - bz) + np.array([36, 28, 15.0]) * bz
    pro = ndi.gaussian_filter(propre.astype(float), 1.0)[..., None]
    reste = np.where(sale[..., None], rgb * 0.72, rgb)                                              # terre alentour : humide, plus sombre
    stries = np.sin((U * 11.0) + 2.5 * n2) * 0.5 + 0.5
    clair = np.array([176, 166, 148.0]) + (n1[..., None] * 3.0) + (stries[..., None] - 0.5) * 13
    joints = (np.abs(((V + 0.0) % 3.0) - 1.5) > 1.44).astype(float)[..., None]                       # joints de dalle tous les 3 m, traits nets
    clair = clair + bruit((H, W), 0.8, 12)[..., None] * 4.5 - joints * 26
    sortie = a.copy(); sortie[..., :3] = reste * (1 - cov - pro).clip(0, 1) + base * cov + clair * pro
    sortie[..., :3] = sortie[..., :3] * (1 - bordf * 0.6) + np.array([112, 92, 62.0]) * bordf * 0.6
    # tas de lisier poussé devant la lame
    d = np.abs(V - (v_rac + 0.9)); tas = np.exp(-(d / 0.5) ** 2) * ((U > 47.6) & (U < 50.4) & bande).astype(float)
    tas = ndi.gaussian_filter(tas, 1.5)[..., None]; sortie[..., :3] = sortie[..., :3] * (1 - tas * 0.65) + np.array([40, 32, 18.0]) * tas * 0.65
    return Image.fromarray(np.clip(sortie, 0, 255).astype('uint8'), 'RGBA')


def brins_de_foin(vide, cam, v0, v1, graine=3, n=45):
    """Brins de foin tombés de la brouette le long de son passage (axe de l'allée)."""
    S = 4; W, H = vide.size; cl = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(cl); rnd = random.Random(graine)
    for _ in range(n):
        u = 49.0 + rnd.gauss(0, 0.8); v = rnd.uniform(v0, v1); a = rnd.uniform(0, math.pi); L = rnd.uniform(0.15, 0.4)
        p = cam.p(u, v, 0.0); q = cam.p(u + L * math.cos(a), v + L * math.sin(a), 0.0)
        c = (rnd.randint(186, 214), rnd.randint(160, 184), rnd.randint(84, 110), 255)
        d.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=c, width=S)
    cl = cl.resize((W, H), Image.LANCZOS); im = vide.copy(); im.alpha_composite(cl); return im


def tuile(bbox, fn, S=4):
    """Rend un petit dessin sur-échantillonné : fn(draw, f) où f(x, y) -> coords du calque 4x. Retourne (image RGBA, (x0, y0))."""
    x0, y0, x1, y1 = [int(v) for v in bbox]; w, h = x1 - x0, y1 - y0; im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fn(d, lambda x, y: ((x - x0) * S, (y - y0) * S), S); return im.resize((w, h), Image.LANCZOS), (x0, y0)


def tube_ecran(cam, pts3, larg, coul, S=4):
    """Tube (polyligne 3D) : liseré sombre + corps + reflet clair. Retourne l'élément de dessin."""
    p = [cam.p(*q) for q in pts3]; xs = [q[0] for q in p]; ys = [q[1] for q in p]; m = larg + 3
    def f(d, T, S):
        P = [T(x, y) for x, y in p]
        d.line(P, fill=tuple(int(c * 0.45) for c in coul) + (255,), width=int((larg + 1.6) * S), joint='curve')
        d.line(P, fill=tuple(coul) + (255,), width=int(larg * S), joint='curve')
        Q = [(x - 0.25 * larg * S, y - 0.25 * larg * S) for x, y in P]; d.line(Q, fill=(245, 247, 250, 200), width=max(1, int(larg * 0.3 * S)), joint='curve')
    return tuile((min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m), f)


def anneau_segments(cam, n=48):
    """Anneau à lait (tube inox) autour de la fosse, découpé en segments pour le tri en profondeur."""
    out = []
    for k in range(n):
        a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1.15) / n; am = (a0 + a1) / 2
        pts = [(CU + R_ANNEAU * math.cos(a), CV + R_ANNEAU * math.sin(a), Z_ANNEAU) for a in (a0, am, a1)]
        out.append((CU + CV + R_ANNEAU * (math.cos(am) + math.sin(am)) + 0.2, tube_ecran(cam, pts, 3.4, (188, 194, 202))))
    return out


def conduite_lait(cam):
    """Conduite de lait en inox de l'anneau jusqu'au collecteur des cuves (z = 3), avec un regard blanc."""
    a = math.pi; p0 = (CU + R_ANNEAU * math.cos(a), CV + R_ANNEAU * math.sin(a), Z_ANNEAU)
    pts = [p0, (CU - 3.2, CV, Z_ANNEAU), (CU - 5.2, CV + 0.2, 3.0), (27.6, 40.2, 3.0)]
    return [(CU + CV - 2.8, tube_ecran(cam, pts, 4.0, (196, 201, 208)))]


def ecran_moyeu(cam):
    """Écran de la traite fixé sur le moyeu, face à la caméra : n° de poste, débit, couleur du cycle."""
    c = cam.p(CU + 0.62, CV + 0.62, HP + 1.7)
    def f(d, T, S):
        x, y = T(*c); w, h = 8.5 * S, 6.5 * S
        d.rounded_rectangle([x - w - S, y - h - S, x + w + S, y + h + S], radius=S, fill=(52, 56, 62, 255), outline=(22, 24, 28, 255), width=S // 2)
        d.rectangle([x - w, y - h, x + w, y + h], fill=(20, 38, 34, 255))
        for i, (hh, col) in enumerate(((0.55, (120, 235, 150)), (0.85, (120, 235, 150)), (0.4, (235, 215, 110)), (0.7, (120, 235, 150)), (0.95, (120, 235, 150)), (0.3, (235, 120, 110)))):
            xx = x - w + (i + 0.7) * (2 * w / 6.4); d.rectangle([xx - S, y + h - 1.2 * S - hh * 2 * h * 0.78, xx + S, y + h - 1.2 * S], fill=col + (255,))
        d.line([(x - w, y - h + 1.6 * S), (x + w, y - h + 1.6 * S)], fill=(190, 230, 215, 255), width=S // 2)
    return [(CU + CV + 1.9, tuile((c[0] - 14, c[1] - 12, c[0] + 14, c[1] + 12), f))]


# ---------------------------------------------------------------- vaches et griffes
ROBES = ['holstein', 'pie_rousse', 'holstein', 'rousse_claire', 'holstein', 'pie_rousse', 'holstein', 'holstein', 'rousse_claire', 'holstein', 'pie_rousse', 'holstein', 'holstein', 'rousse_claire', 'holstein', 'pie_rousse']


def sprite_poste(cam, a, rnd, gen, E=None, robe=None):
    E = E or E_CARR
    """Vache d'un poste du carrousel (tête vers l'extérieur, cap = angle a) : sprite choisi d'après le cap À L'ÉCRAN."""
    dx, dy = IC.cap_ecran(a); n = math.hypot(dx, dy); fr = abs(dx) / n; robe = robe or 'holstein'
    if fr >= 0.88: return IC.sprite_vache(cam, E, a, rnd, gen, robe)[:3]                            # profil cisaillé (vache_1)
    if fr >= 0.40:
        if dy > 0:                                                                                # 3/4 face tête basse (vache_3, tête vers le bas-droite) ; miroir si le cap va à gauche
            f = 'vache_3.png'; an = VL.ANC[f]; im = VL.nettoie(VL.recolore(Image.open(os.path.join(VL.SPR, f)).convert('RGBA'), robe)); im = VL.variante(im, rnd.randint(1, 10 ** 6))
            k = E * 1.0 * cam.kx / an['echelle_px_par_m']; im, anc = IC.prepare(im, an['ancre_x'], an['ancre_y'], k, k * cam.kz / cam.kx, 0.0, dx < 0); return im, anc, '3q_face'
        im, meta = gen['vache_dos34'][0]; k = E * cam.kx / meta['kx_gen']; im, anc = IC.prepare(im, meta['ancre_sol'][0], meta['ancre_sol'][1], k, k * cam.kz / cam.kx, 0.0, dx > 0)   # 3/4 dos : tête en haut à gauche
        return im, anc, '3q_dos'
    return IC.sprite_vache(cam, E, a, rnd, gen, robe)[:3]                                          # de face / de dos générés


def griffe(cam, a, face):
    """Griffe (4 gobelets inox + noir, corps inox), flexible noir et tuyau à lait blanc jusqu'à l'anneau. face = vache vue de face (le pis est masqué : on ne voit que le flexible)."""
    ru, zu = ((3.62, HP + 0.50) if face else (3.1, HP + 0.62)); P0 = cam.p(CU + ru * math.cos(a), CV + ru * math.sin(a), zu)
    P1 = cam.p(CU + R_ANNEAU * math.cos(a), CV + R_ANNEAU * math.sin(a), Z_ANNEAU)
    Pm = ((P0[0] + P1[0]) / 2 + 2.0 * math.cos(a), max(P0[1], P1[1]) - 3.0 + 3.0)
    xs = [P0[0], P1[0], Pm[0]]; ys = [P0[1], P1[1], Pm[1]]; m = 14
    def f(d, T, S):
        pts = []
        for t in np.linspace(0, 1, 18):
            x = (1 - t) ** 2 * P0[0] + 2 * t * (1 - t) * Pm[0] + t * t * P1[0]; y = (1 - t) ** 2 * P0[1] + 2 * t * (1 - t) * Pm[1] + t * t * P1[1]; pts.append(T(x, y))
        d.line(pts, fill=NOIR + (255,), width=int(3.0 * S), joint='curve')                           # flexible noir
        d.line([(x + 1.3 * S, y - 0.4 * S) for x, y in pts], fill=(240, 240, 234, 255), width=int(1.5 * S), joint='curve')   # tuyau à lait blanc
        d.line([(x - 0.5 * S, y - 0.4 * S) for x, y in pts], fill=(92, 92, 98, 200), width=max(1, int(0.5 * S)), joint='curve')
        if True:
            x, y = T(*P0)
            for dxx in (-3.2, -1.1, 1.1, 3.2):                                                       # 4 gobelets remontent vers les trayons
                d.rounded_rectangle([x + (dxx - 0.8) * S, y - 5.0 * S, x + (dxx + 0.8) * S, y + 0.5 * S], radius=int(0.6 * S), fill=(150, 156, 164, 255), outline=(40, 42, 46, 255), width=max(1, S // 4))
                d.rectangle([x + (dxx - 0.8) * S, y - 5.0 * S, x + (dxx + 0.8) * S, y - 3.8 * S], fill=NOIR + (255,))
            d.rounded_rectangle([x - 4.2 * S, y - 0.2 * S, x + 4.2 * S, y + 2.8 * S], radius=int(1.3 * S), fill=ACIER + (255,), outline=(44, 46, 50, 255), width=max(1, S // 3))
            d.line([(x - 3 * S, y + 0.5 * S), (x + 3 * S, y + 0.5 * S)], fill=(240, 244, 248, 255), width=max(1, S // 3))
            d.ellipse([x - 1.2 * S, y + 2.4 * S, x + 1.2 * S, y + 4.2 * S], fill=NOIR + (255,))
    t = tuile((min(xs) - m, min(ys) - m - 6, max(xs) + m, max(ys) + m + 6), f)
    return (CU + CV + (RC * (math.cos(a) + math.sin(a)) + 0.45 if face else 3.1 * (math.cos(a) + math.sin(a)) + 0.3), t)


def separe(cl, a, pos):
    """Sépare une vache de ses voisines : ombre de contact (2 px) sur ce qui est déjà dessiné autour de sa silhouette, et liseré sombre sur son propre contour (les corps ne se confondent plus)."""
    al = a[..., 3] > 100; h, w = al.shape; x0, y0 = pos
    anneau = ndi.binary_dilation(al, iterations=3) & ~al
    arr = np.asarray(cl).astype(float); X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(cl.width, x0 + w), min(cl.height, y0 + h)
    if X1 > X0 and Y1 > Y0:
        sub = arr[Y0:Y1, X0:X1]; ring = anneau[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] & (sub[..., 3] > 60); sub[ring, :3] *= 0.5; arr[Y0:Y1, X0:X1] = sub; cl = Image.fromarray(arr.astype('uint8'), 'RGBA')
    bord = al & ~ndi.binary_erosion(al, iterations=1); a[bord, :3] *= 0.45
    return cl


# ---------------------------------------------------------------- composition
def composer6(base, cam, gen, rangees, humains, file_attente, graine=11, hum_E=1.3, E_vache=1.18):
    rnd = random.Random(graine); im = base.convert('RGBA'); W, H = im.size
    arr = np.asarray(im).astype(float); lum = arr[..., :3] @ np.array([0.299, 0.587, 0.114])
    items = []; ombres = Image.new('L', im.size, 0); log = []; ops = []
    def eclairage(x, y):
        loc = lum[max(0, int(y) - 5):int(y) + 5, max(0, int(x) - 12):int(x) + 12]; fl = float(np.median(loc)) if loc.size else 150.0
        return float(np.clip(0.52 + 0.55 * fl / 200.0, 0.62, 1.02))
    def ajoute(spr, anc, u, v, z, nom, th=None, prof=0.0, extra=None):
        x, y = cam.p(u, v, z); x0, y0 = round(x - anc[0]), round(y - anc[1])
        items.append((u + v + prof, spr, (x0, y0), x, y, len(log))); IC.ombre_sol(ombres, x + 3, y, spr.width * 0.7)
        log.append(dict(nom=nom, u=round(u, 2), v=round(v, 2), z=z, th=None if th is None else round(th, 2), bbox=[x0, y0, spr.width, spr.height], **(extra or {})))
    robes = ['holstein'] * 24 + ['pie_rousse'] * 2 + ['rousse_claire']
    for (u, v, th) in rangees:                                                      # rangées face à face
        r = IC.sprite_vache(cam, E_vache, th, rnd, gen, rnd.choice(robes), broute=(u > 44 and abs(math.cos(th)) > 0.9 and math.cos(th) < 0))
        if abs(th) < 1e-6 and u < 49: r = L5.rang_fn_v5(cam, E_vache, u, v, th, r) or r
        if r: ajoute(r[0], r[1], u, v, 0.0, 'vache_rangee', th, extra=dict(type=r[2]))
    nb_claw = 0
    for k in range(NB):                                                             # carrousel : un poste = une vache = une griffe
        if k in VIDES: continue
        a = 2 * math.pi * (k + 0.5) / NB; r = sprite_poste(cam, a, rnd, gen, robe=ROBES[k % len(ROBES)])
        if not r: continue
        ajoute(r[0], r[1], CU + RC * math.cos(a), CV + RC * math.sin(a), HP, 'vache_carrousel', a, extra=dict(type=r[2], poste=k))
        dx, dy = IC.cap_ecran(a); face = (dy > 0 and abs(dx) / math.hypot(dx, dy) < 0.88)
        ops.append(griffe(cam, a, face)); nb_claw += 1
    for (nom, u, v, z, th) in file_attente:                                          # file d'attente : vaches de profil qui marchent vers le carrousel
        r = IC.sprite_vache(cam, 0.95, th, rnd, gen, rnd.choice(robes))
        if r: ajoute(r[0], r[1], u, v, z, 'vache_attente', th, extra=dict(type=r[2]))
    for (nom, u, v, z, th, flip) in humains:
        r = IC.sprite_humain(cam, hum_E, nom, gen, flip)
        if r: ajoute(r[0], r[1], u, v, z, nom, th, prof=1.5)
        else: log.append(dict(nom=nom, manque=True))
    ops += anneau_segments(cam) + conduite_lait(cam) + ecran_moyeu(cam)
    ombres = ombres.filter(ImageFilter.GaussianBlur(1.3)); sm = np.asarray(ombres).astype(float) / 255; al = arr[..., 3] > 128
    arr[..., :3] *= (1 - 0.45 * (sm * al)[..., None]); im = Image.fromarray(arr.astype('uint8'), 'RGBA')
    cl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    liste = [(p, 'spr', s, pos, x, y, log[_i]['nom'] == 'vache_carrousel') for (p, s, pos, x, y, _i) in items] + [(p, 'op', t, None, None, None, False) for (p, t) in ops]
    for (p, typ, s, pos, x, y, carr) in sorted(liste, key=lambda t: t[0]):
        if typ == 'spr':
            a = np.asarray(s).astype(float); a[..., :3] = np.clip(a[..., :3] * eclairage(x, y), 0, 255)
            if carr: cl = separe(cl, a, pos)
            cl.alpha_composite(Image.fromarray(a.astype('uint8'), 'RGBA'), pos)
        else: cl.alpha_composite(s[0], (s[1][0], s[1][1]))
    im.alpha_composite(cl)
    ordre = sorted(items, key=lambda t_: t_[0]); devant = np.zeros((H, W), bool)
    for (p, s, pos, x, y, i) in reversed(ordre):
        mk = np.zeros((H, W), bool); a = np.asarray(s.getchannel('A')) > 90; h, w = a.shape; ys, xs = max(0, pos[1]), max(0, pos[0]); ye, xe = min(H, pos[1] + h), min(W, pos[0] + w)
        if ye > ys and xe > xs: mk[ys:ye, xs:xe] = a[ys - pos[1]:ye - pos[1], xs - pos[0]:xe - pos[0]]
        log[i]['visible'] = round(float((mk & ~devant).sum() / max(1, mk.sum())), 3); devant |= mk
    return im, log, nb_claw


# ---------------------------------------------------------------- plan v6
V_RAC = float(os.environ.get('V_RAC', '27.0'))
HUMAINS = [   # (nom, u, v, z, cap, miroir)
    ('ouvrier_traire', CU - 1.0, CV + 1.15, 0.0, math.pi / 2, False),          # pose un gobelet sur un pis (côté gauche du carrousel)
    ('ouvrier_spray', CU - 1.25, CV - 1.20, 0.0, 5 * math.pi / 4, False),       # trempe les trayons (de dos, côté fond)
    ('ouvrier_tablette', CU + 1.55, CV - 0.55, 0.0, math.pi / 4, False),        # surveille l'écran de traite
    ('ouvrier_racloir', 49.0, V_RAC, 0.0, math.pi / 2, False),                  # racle le lisier dans l'allée
    ('ouvrier_brouette', 49.2, 33.0, 0.0, math.pi / 2, False),                  # pousse le foin vers les auges
]
ATTENTE = [('vache', 41.4, 44.6, 0.0, -math.pi / 2), ('vache', 41.4, 41.9, 0.0, -math.pi / 2), ('vache', 41.4, 39.2, 0.0, -math.pi / 2)]


def plan_rangees(rnd):
    rg = []
    for i in range(16 if SI.V4 else 20):
        v = 14.8 + 1.55 * i
        rg.append((U_FOND, v + rnd.uniform(-0.08, 0.08), 0.0)); rg.append((U_FRONT, v + 0.78 + rnd.uniform(-0.08, 0.08), math.pi))
    return rg


def vide_v6(sd, brut, sortie):
    s, m = SI.interieur_laiterie3(); cam = s.cam_int
    raw = Image.open(brut).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    vide = FP.detoure_interieur(raw, L3.AvecSols(s))
    vide = L5.efface_panneaux(vide); vide, nb = L5.efface_barres_bleues(vide, cam, L5.FLUX_CARR); vide = L5.jauges_cuves(vide)
    return vide, cam, m


def finaliser(sd, brut, sortie, graine=11):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    vide, cam, m = vide_v6(sd, brut, sortie)
    vide = allee_sale_propre(vide, cam, V_RAC); vide = brins_de_foin(vide, cam, V_RAC + 4, 33.0)
    vide.save(os.path.join(sortie, L3.NOM + '_sans_vivants.png'), compress_level=3)
    from choix_laiterie3 import CHOIX
    gen = IC.charge_generes(dict(CHOIX, vache_dos34=['vache_dos34_11']))
    gen.update(charge5(SEED_HUM))
    rnd = random.Random(7); rg = plan_rangees(rnd)
    im, log, nb_claw = composer6(vide, cam, gen, rg, HUMAINS, ATTENTE, graine=graine)
    f = os.path.join(sortie, L3.NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=L3.NOM, seed=sd, canvas=[cam.W, cam.H], kx=cam.kx, log=log, griffes=nb_claw, postes=NB, vides=list(VIDES), carrousel=SI.CARRE, humains=[h[0] for h in HUMAINS], U_FOND=U_FOND, V_RAC=V_RAC),
              open(os.path.join(sortie, '_meta', L3.NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, log


if __name__ == '__main__':
    a = sys.argv[1:]; brut = os.path.join(L3.T4, 'out', 'laiterie_v3_int_704.png')
    for sd in a:
        sortie = os.path.join(L3.T4, 'cand', f'laiterie_v7_int_{sd}'); f, log = finaliser(int(sd), brut, sortie, graine=int(os.environ.get('GI', '11')))
        print(sd, f, 'éléments', len(log), 'visibilité min', min(l.get('visible', 1) for l in log if 'visible' in l), 'manquants', [l['nom'] for l in log if l.get('manque')])
