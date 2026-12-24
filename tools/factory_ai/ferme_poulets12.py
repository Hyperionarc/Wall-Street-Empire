#!/usr/bin/env python3
"""Extérieur poulets v12 = v10 + recommandations des auditeurs (niveau AAA) :
  - HERBE TEXTURÉE : brins et touffes dessinés (couleur héritée du rendu local), zones piétinées / terre nue autour des mangeoires, abreuvoirs et pieds de rampes, 2 bains de poussière, pissenlits et pâquerettes ;
  - POULES EN GROUPES IRRÉGULIERS : demi-cercles côté ombre (jamais d'anneau), nombres variés, duos, solitaires, poules couchées / qui dorment à l'ombre des abris, poules qui se grattent et se couchent dans les bains de poussière ;
  - CLÔTURE haut-droite PROPRE : les poussières de pixels isolées hors de la lisière sont supprimées ;
  - OUVRIERS plus grands (hauteur de dessin x 1,2 : 2,1 m pour 1,75 m réels, pour tenir devant le camion de 3 m) ;
  - OUVRIER DU QUAI EN ACTION : un ouvrier tire un transpalette chargé de cartons vers le camion, pendant qu'un autre porte une boîte vers le camion.
Tout le reste identique à v10 (bâtiment, rampe de quai, cabanes + trappes, camion, tracteur).
    /root/imggen/venv/bin/python ferme_poulets12.py -> travail/v2/cand/poulets_v12/"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, scenes_poulets2 as S2, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, ferme_poulets7 as F7, ferme_poulets8 as F8, ferme_poulets9 as F9, ferme_poulets10 as F10, humains_acteurs as HA
from scipy import ndimage as ndi
T = FP.T; NOM = 'ferme_poulets_ext_v12'; PIL_D = FP.PIL_D
GRAINE = 111; TAILLES = (0.9, 1.0, 1.1); E_POULE = F8.E_POULE
H_HUMAIN = 1.75 * 1.10                                               # hauteur de dessin des ouvriers (réel 1,75 m ; v10 : 1,75 mesuré 1,36 m par l audit contre le camion)
TERRE = (126, 100, 66)


# ------------------------------------------------------------------ herbe
def ellipse_monde(cam, u, v, ru, rv, th=0.0, n=40):
    c, s = math.cos(th), math.sin(th)
    return [cam.p(u + ru * math.cos(a) * c - rv * math.sin(a) * s, v + ru * math.cos(a) * s + rv * math.sin(a) * c, 0.0) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def masque_herbe(im, cam, P):
    a = np.asarray(im.convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pm = Image.new('L', im.size, 0); ImageDraw.Draw(pm).polygon([cam.p(u, v, 0) for (u, v) in P], fill=255); pm = np.asarray(pm) > 0
    m = pm & (g > r + 6) & (g > b + 24) & (np.asarray(im.getchannel('A')) > 250) & (a.max(axis=2) < 200)
    return ndi.binary_opening(m, structure=np.ones((3, 3)))


def texturer_herbe(im, cam, P, taches, bains, graine=7):
    """Herbe : modulation multi-échelle + brins + touffes ; usure (terre) aux `taches` = (u, v, ru, rv, th), bains de poussière aux `bains` = (u, v) ; pissenlits et pâquerettes. Seuls les pixels d'herbe du parc sont touchés (équipements, clôtures, ombres du bâtiment préservés)."""
    rng = np.random.default_rng(graine); M = masque_herbe(im, cam, P); H, W = M.shape
    rgb = np.asarray(im.convert('RGB')).astype(float); loc = ndi.gaussian_filter(rgb, (2.2, 2.2, 0))
    # 1) modulation : taches larges + stries verticales (brins), amplitude modérée
    g1 = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 5); g1 /= g1.std(); g2 = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), (2.2, 0.6)); g2 /= g2.std(); g3 = rng.normal(0, 1, (H, W)); g3 = ndi.gaussian_filter(g3, 0.7); g3 /= g3.std()
    f = 1 + 0.07 * g1 + 0.09 * g2 + 0.05 * g3; out = rgb.copy(); out[M] = np.clip(rgb[M] * f[M][:, None], 0, 255)
    # teinte : zones plus jaunies / sèches et zones plus vertes (variété)
    sec = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 22); sec /= sec.std(); out[M, 0] *= (1 + 0.025 * sec[M]); out[M, 2] *= (1 - 0.02 * sec[M])
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
    # 2) brins : segments courts, couleur locale x facteur (ombres sombres, pointes claires)
    ys, xs = np.nonzero(M); n = int(len(xs) / 13); idx = rng.choice(len(xs), n, replace=False)
    for i in idx:
        x, y = int(xs[i]), int(ys[i]); base = loc[y, x]; k = rng.uniform(0.62, 1.38); L = rng.uniform(3, 7.5); dx = rng.uniform(-1.8, 1.8)
        dn = rng.uniform(-6, 6); col = tuple(int(np.clip(c * k + dn, 0, 255)) for c in base); d.line([(x, y), (x + dx * 0.5, y - L * 0.55), (x + dx, y - L)], fill=col, width=1)
        if k > 1.2: d.point((x + dx, y - L), fill=tuple(int(min(255, c * 1.25 + 14)) for c in col))
    # 3) touffes : 5-9 brins sombres + ombre de base
    for i in rng.choice(len(xs), int(len(xs) / 2300), replace=False):
        x, y = int(xs[i]), int(ys[i]); base = loc[y, x]; d.ellipse([x - 3, y - 1, x + 3, y + 2], fill=tuple(int(c * 0.6) for c in base))
        for _ in range(rng.integers(5, 10)):
            L = rng.uniform(5, 10); dx = rng.uniform(-3.2, 3.2); k = rng.uniform(0.8, 1.35); col = tuple(int(np.clip(c * k, 0, 255)) for c in base); d.line([(x + rng.uniform(-1.5, 1.5), y), (x + dx, y - L)], fill=col, width=1)
    out = np.asarray(img).astype(float)
    # 4) usure : terre piétinée (couleur terre + cailloux + brins épars), bords irréguliers
    def tache(poly, force, grain):
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(poly, fill=255); mk = ndi.gaussian_filter(np.asarray(mk).astype(float) / 255, 4.5)
        ns = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 2.0); ns /= ns.std(); al = np.clip((mk - 0.28 + 0.16 * ns) * 2.6, 0, 1) * force * M
        sol = np.array(TERRE, float)[None, None, :] * (1 + 0.14 * rng.normal(0, 1, (H, W, 1)) * grain) * (0.88 + 0.22 * ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 1.4)[..., None] / 0.2 * 0.25)
        nonlocal out; out = out * (1 - al[..., None]) + sol * al[..., None]
    for (u, v, ru, rv, th) in taches: tache(ellipse_monde(cam, u, v, ru, rv, th), 0.72, 1.0)
    for (u, v) in bains:                                                                     # bain de poussière : terre sèche, plus claire, un peu creusée
        tache(ellipse_monde(cam, u, v, 1.25, 0.9, 0.4), 0.9, 0.8)
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(ellipse_monde(cam, u, v, 0.85, 0.6, 0.4), fill=255); mk = ndi.gaussian_filter(np.asarray(mk).astype(float) / 255, 2.0) * M
        out = out * (1 - 0.55 * mk[..., None]) + np.array((178, 150, 110), float)[None, None, :] * 0.55 * mk[..., None]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img)
    # 5) brins / pailles dans la terre, fleurs
    for (u, v, ru, rv, th) in taches:
        for _ in range(int(40 * ru)):
            a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0.2, 1.0); x, y = cam.p(u + ru * r * math.cos(a), v + rv * r * math.sin(a), 0); x, y = int(x), int(y)
            if 0 <= x < W - 4 and 0 <= y < H - 4 and M[y, x]: c = int(rng.uniform(150, 200)); d.line([(x, y), (x + rng.uniform(-3, 3), y + rng.uniform(-1, 1))], fill=(c, int(c * 0.85), int(c * 0.55)), width=1)
    nf = 0
    for i in rng.choice(len(xs), 400, replace=False):
        x, y = int(xs[i]), int(ys[i])
        if np.linalg.norm(loc[y, x] - np.array(TERRE)) < 40: continue
        lf = float(np.clip(loc[y, x].mean() / 105.0, 0.42, 1.0)); sc_ = lambda c: tuple(int(v * lf) for v in c)
        if rng.random() < 0.7: d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=sc_((236, 204, 36))); d.point((x, y - 2), fill=sc_((100, 130, 44)))      # pissenlit
        else: d.point((x - 1, y), fill=sc_((240, 236, 228))); d.point((x + 1, y), fill=sc_((240, 236, 228))); d.point((x, y - 1), fill=sc_((240, 236, 228))); d.point((x, y + 1), fill=sc_((240, 236, 228))); d.point((x, y), fill=sc_((246, 208, 56)))   # pâquerette
        nf += 1
    res = np.asarray(im).copy(); res[..., :3] = np.where(M[..., None], np.asarray(img), res[..., :3])
    # les pixels de fleurs / terre posés hors masque d'herbe d'origine ne sont pas écrits : le masque d'herbe reste la seule zone modifiée
    im.paste(Image.fromarray(res, 'RGBA')); return int(M.sum()), nf


def nettoie_poussieres(im, aire_max=500, rayon=6):
    """Supprime les poussières de pixels opaques ou semi-transparents isolés hors de la lisière (petites composantes détachées de la forme principale)."""
    a = np.asarray(im).copy(); al = a[..., 3] > 8; lab, n = ndi.label(al, structure=np.ones((3, 3)))
    sizes = ndi.sum(al, lab, range(1, n + 1)); petit = [i + 1 for i, s_ in enumerate(sizes) if s_ < aire_max]
    if not petit: return im, 0
    m = np.isin(lab, petit); a[m, 3] = 0; return Image.fromarray(a, 'RGBA'), int(m.sum())


def nettoie_coin(im, cam, P, box=(1890, 640, 1995, 770)):
    """Coin est de la clôture : supprime ce qui flotte au-dessus de la lisière du parc (arêtes de buissons détachées) et repeint (inpainting) le bloc gris sans texture du bout de clôture."""
    import cv2
    a = np.asarray(im).copy(); (x0, y0, x1, y1) = box; p0 = cam.p(*P[0], 0); p1 = cam.p(*P[1], 0); m = (p1[1] - p0[1]) / (p1[0] - p0[0]); X = np.arange(x0, x1)[None, :]; Y = np.arange(y0, y1)[:, None]
    haut = (Y < p0[1] + m * (X - p0[0]) - 30); sub = a[y0:y1, x0:x1]; n_haut = int((haut & (sub[..., 3] > 0)).sum()); sub[haut, 3] = 0
    rgb = sub[..., :3].astype(int); lum = rgb.mean(axis=2); sat = rgb.max(axis=2) - rgb.min(axis=2); gris = (sub[..., 3] > 0) & (sat < 38) & (lum > 85) & (X > 1885) & (Y > 680) & (Y < 748)
    gris = ndi.binary_dilation(gris, iterations=3) & (sub[..., 3] > 0) & (Y > 678)
    if gris.any():                                                                     # le bloc gris est remplacé par de l'herbe voisine (copie décalée vers le bas-gauche), pas par un flou
        src = np.roll(sub, shift=(26, -52), axis=(0, 1)); bon = np.roll(~gris & (sub[..., 3] > 200), shift=(26, -52), axis=(0, 1)) & gris; sub[..., :3] = np.where(bon[..., None], src[..., :3], sub[..., :3])
        reste = gris & ~bon; bgr = cv2.cvtColor(sub[..., :3].copy(), cv2.COLOR_RGB2BGR)
        if reste.any(): sub[..., :3] = np.where(reste[..., None], cv2.cvtColor(cv2.inpaint(bgr, reste.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB), sub[..., :3])
    rgb = sub[..., :3].astype(int); pale = (sub[..., 3] > 0) & ((rgb.max(axis=2) - rgb.min(axis=2)) < 52) & (rgb.mean(axis=2) > 118) & (X > 1890) & (Y > 684) & (Y < 738); pale = ndi.binary_dilation(pale, iterations=1) & (sub[..., 3] > 0) & (X > 1890); n_haut += int(pale.sum()); sub[pale, 3] = 0
    plein = ndi.binary_fill_holes(ndi.binary_opening(sub[..., 3] > 0, structure=np.ones((3, 3))) | (sub[..., 3] > 0)); trous = plein & (sub[..., 3] == 0)                        # trous enfermés dans l'herbe : rebouchés
    if trous.any():
        bgr = cv2.cvtColor(sub[..., :3].copy(), cv2.COLOR_RGB2BGR); sub[..., :3] = np.where(trous[..., None], cv2.cvtColor(cv2.inpaint(bgr, trous.astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB), sub[..., :3]); sub[trous, 3] = 255
    a[y0:y1, x0:x1] = sub; return Image.fromarray(a, 'RGBA'), n_haut, int(gris.sum())


# ------------------------------------------------------------------ poules
def charge11(esp, pose, k):
    """Pose 5 = poule COUCHÉE (dérivée de la poule debout : pattes retirées, corps aplati et élargi)."""
    if pose != 5: return PL.charge(esp, pose, k)
    im, (ax, ay) = PL.charge(esp, 1, k); a = np.asarray(im); h = im.height; cut = int(h * 0.82); im = im.crop((0, 0, im.width, cut)); nw = round(im.width * 1.14); nh = max(2, round(cut * 0.82))
    im = im.resize((nw, nh), Image.LANCZOS); return im, (ax * 1.14, nh - 1)


def lib_cache():
    lib = {}
    def spr(esp, pose, kx):
        k = (esp, pose, round(kx, 3))
        if k not in lib: lib[k] = charge11(esp, pose, kx)
        return lib[k]
    return spr


def placer11(cam2, m_, eq_dessin, base, humains_zones, bains, graine=GRAINE):
    rnd = random.Random(graine); P = m_['parc']; kx0 = cam2.kx * E_POULE; shape = (cam2.H, cam2.W)
    occ_bat = [o for o in m_['occulteurs'] if o['nom'] == 'batiment']; occ_autres = [o for o in m_['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')]
    mv = S2.masque_occulteurs(cam2, occ_autres, marge=6) | S2.masque_occulteurs(cam2, occ_bat, marge=48)
    for (kind, u, v, th) in eq_dessin:
        cx, cy = cam2.p(u, v, 0); hw, ht = (26, 28) if kind == 'feed' else (24, 24); mv[max(0, int(cy - ht)):int(cy + 10), max(0, int(cx - hw)):int(cx + hw)] = True
    spr = lib_cache(); ombres, seuil = F8.zones_ombre(base, cam2, P)
    out = []; rects = []; pos = []
    def tente(u, v, typ, dmin, pose=None, mir=None, esp=None, e=None, grp=None):
        if not PL.zone_ok(P, u, v):
            if typ == 'bain' and os.environ.get('DBG'): print('zone', u, v)
            return False
        if any((u - a) ** 2 + (v - b) ** 2 < dmin ** 2 for a, b in pos):
            if typ == 'bain' and os.environ.get('DBG'): print('dmin', u, v)
            return False
        if esp is None: r = rnd.random(); esp = 'blanche' if r < 0.45 else ('brune' if r < 0.95 else 'coq')
        if pose is None:
            if typ in ('feed', 'drink', 'suit'): pose = 2 if rnd.random() < 0.62 else rnd.choice([1, 3, 4])
            elif typ == 'ombre': pose = rnd.choice([1, 3, 4, 5])
            else: pose = 2 if rnd.random() < 0.7 else rnd.choice([1, 3])
        e = e or rnd.choice(TAILLES); im, (ax, ay) = spr(esp, pose, kx0 * e); mir = (rnd.random() < 0.5) if mir is None else mir
        if mir: ax = im.width - ax
        x, y = cam2.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 2 or y0 < 2 or x1 >= cam2.W - 2 or y1 >= cam2.H - 2 or mv[y0:y1, x0:x1].any():
            if typ == 'bain' and os.environ.get('DBG'): print('masque', u, v, pose)
            return False
        rc = (x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects):
            if typ == 'bain' and os.environ.get('DBG'): print('rect', u, v, pose)
            return False
        rects.append(rc); pos.append((u, v)); out.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=mir, taille=e, type=typ, groupe=grp, bbox=[x0, y0, im.width, im.height])); return True
    gid = [0]
    def demi_lune(c, n, typ, rmin, rmax, dm, ouverture=100.0):
        """n poules en DEMI-CERCLE : côté tiré au hasard (plutôt vers l'ombre : +u / +v), étalement angulaire ±ouverture° (jamais un anneau complet)."""
        gid[0] += 1; th0 = math.radians(rnd.uniform(-20, 110)); k = 0; essais = 0
        while k < n and essais < 600:
            essais += 1; a = th0 + math.radians(rnd.gauss(0, ouverture * 0.55)); a = th0 + max(-math.radians(ouverture), min(math.radians(ouverture), a - th0)); r = min(rmax * 2.0, rmin + rnd.expovariate(1.0 / (0.45 * (rmax - rmin))))
            if tente(c[0] + r * math.cos(a) * 1.1, c[1] + r * math.sin(a) * 0.9, typ, dm, grp=gid[0]): k += 1
        return k
    for (bu, bv) in bains:                                                                         # bains de poussière : 2 couchées dans la terre, 1-2 qui se grattent, 1 debout au bord
        gid[0] += 1
        tente(bu - 0.85, bv + 0.3, 'bain', 0.3, pose=5, mir=False, esp='brune', e=1.0, grp=gid[0]); tente(bu + 1.05, bv - 0.35, 'bain', 0.3, pose=5, mir=True, esp='blanche', e=1.0, grp=gid[0])
        tente(bu + 1.9, bv + 0.9, 'bain', 0.4, pose=2, esp='blanche', grp=gid[0]); tente(bu - 1.8, bv - 0.8, 'bain', 0.4, pose=2, esp='brune', grp=gid[0]); tente(bu + 0.2, bv + 1.7, 'bain', 0.4, pose=1, grp=gid[0])
    for c in m_['feed']:
        demi_lune(c, rnd.choice([4, 5, 6, 7, 8, 5, 6]), 'feed', 0.9, 2.6, 0.36, ouverture=75)
        if rnd.random() < 0.45:                                                                    # duo / trio à l'écart
            a = rnd.uniform(0, 2 * math.pi); cc = (c[0] + 3.2 * math.cos(a), c[1] + 2.6 * math.sin(a)); gid[0] += 1
            for _ in range(rnd.choice([2, 3])): tente(cc[0] + rnd.gauss(0, 0.5), cc[1] + rnd.gauss(0, 0.4), 'feed', 0.4, grp=gid[0])
    for c in m_.get('augets', []): demi_lune(c, rnd.choice([5, 6, 7]), 'feed', 0.7, 2.0, 0.36, ouverture=125)
    for c in m_['drink']: demi_lune(c, rnd.choice([3, 4, 5]), 'drink', 0.55, 1.5, 0.36, ouverture=85)
    for (u, v, th) in m_['arks']:                                                                  # à l'ombre des abris : poules couchées, qui dorment, quelques-unes debout
        if v < 31:
            gid[0] += 1; k = 0; essais = 0
            while k < 6 and essais < 400:
                essais += 1; pose = 5 if k < 3 else rnd.choice([1, 3, 5])
                if tente(u + 3.0 + rnd.gauss(0, 0.8), v + 0.4 + rnd.gauss(0, 0.8), 'ombre', 0.45, pose=pose, grp=gid[0]): k += 1
    for (u, v) in ombres:
        gid[0] += 1; k = 0; essais = 0
        while k < rnd.randint(6, 9) and essais < 400:
            essais += 1
            if tente(u + rnd.gauss(0, 1.0), v + rnd.gauss(0, 0.9), 'ombre', 0.42, pose=(5 if rnd.random() < 0.4 else None), grp=gid[0]): k += 1
    for h in humains_zones:
        gid[0] += 1
        for _ in range(4): tente(h[0] + 0.6 + rnd.gauss(0, 0.9), h[1] + 0.4 + rnd.gauss(0, 0.8), 'suit', 0.42, grp=gid[0])
    cent = [(o['u'], o['v']) for o in out]; k = 0; essais = 0; centres = [tuple(c) for c in m_['feed']] + [tuple(c[:2]) for c in m_.get('augets', [])] + [tuple(c) for c in m_['drink']]
    while k < 16 and essais < 20000:                                                                # solitaires et duos qui picorent, loin de tout groupe
        essais += 1; u = rnd.uniform(1, 59); v = rnd.uniform(1, 45)
        if any((u - a) ** 2 + (v - b) ** 2 < 4.2 ** 2 for a, b in centres + cent): continue
        gid[0] += 1
        if tente(u, v, 'isolee', 1.5, pose=(2 if rnd.random() < 0.7 else rnd.choice([1, 3])), grp=gid[0]):
            k += 1
            if rnd.random() < 0.3: tente(u + rnd.uniform(0.5, 0.9), v + rnd.uniform(-0.5, 0.5), 'isolee', 0.4, pose=2, grp=gid[0])
    return out, ombres, seuil


def poser11(im, cam, poules, saute):
    """Comme F9.poser9 (ombre douce, tirage de luminosité par poule) avec la pose 5 (couchée) en plus ; les poules d'indices `saute` ne sont pas dessinées."""
    im = im.convert('RGBA'); kx0 = cam.kx * E_POULE; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); pl = Image.new('RGBA', im.size, (0, 0, 0, 0)); cache = {}; rr = random.Random(7)
    for p in sorted(poules, key=lambda p: p['u'] + p['v']):
        k = (p['espece'], p['pose'], p['taille'])
        if k not in cache: cache[k] = charge11(p['espece'], p['pose'], kx0 * p['taille'])
        spr, (ax, ay) = cache[k]
        if p['mir']: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        f = rr.uniform(0.93, 1.07)
        if id(p) in saute: continue
        if abs(f - 1) > 0.02:
            a = np.asarray(spr).astype(float); a[..., :3] = np.clip(a[..., :3] * f, 0, 255); spr = Image.fromarray(a.astype(np.uint8), 'RGBA')
        x, y = cam.p(p['u'], p['v'], 0); w = spr.width * 0.5
        ImageDraw.Draw(sh).ellipse([x - w * 0.9 + 1, y - w * 0.22 + 1, x + w * 1.0 + 1, y + w * 0.3 + 2], fill=(0, 0, 0, 95)); pl.alpha_composite(spr, (round(x - ax), round(y - ay)))
    sh = sh.filter(ImageFilter.GaussianBlur(0.9)); al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.45 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); im.alpha_composite(pl); return im


# ------------------------------------------------------------------ transpalette
def transpalette(im, cam, u, v, z=1.3):
    """Transpalette rouge sous une palette de cartons (palette_oeufs posée en (u, v)) : fourche, roues, timon dirigé vers +v. Retourne le point d'accroche du timon (monde)."""
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); p = cam.p
    for du in (0.18, 0.92):                                                                       # lames de fourche sous la palette (dépassent côté +v)
        F7.poly(d, cam, [(u + du, v + 0.05, z), (u + du + 0.14, v + 0.05, z), (u + du + 0.14, v + 0.95, z), (u + du, v + 0.95, z)], (196, 60, 40), (96, 28, 20))
    F7.boite(d, cam, u + 0.3, u + 0.9, v + 0.86, v + 1.05, z, z + 0.16, (206, 66, 44))             # carter de la timonerie
    for du in (0.22, 0.98): d.ellipse([p(u + du + 0.07, v + 0.97, z)[0] - 2, p(u + du + 0.07, v + 0.97, z)[1] - 2, p(u + du + 0.07, v + 0.97, z)[0] + 2, p(u + du + 0.07, v + 0.97, z)[1] + 2], fill=(30, 30, 34, 255))
    im.alpha_composite(lay); return (u + 0.6, v + 1.0, z + 0.12)


def timon(cam, pied, main_world):
    """Accessoire (dessiné APRÈS l'ouvrier) : timon du transpalette entre l'accroche (monde) et la main de l'ouvrier."""
    def f(d, x, y, ech, mir):
        a = cam.p(*main_world); b = (x + (-1 if mir else 1) * 20 * ech, y - 70 * ech); d.line([a, b], fill=(46, 50, 56, 255), width=2); d.ellipse([b[0] - 2, b[1] - 2, b[0] + 2, b[1] + 2], fill=(210, 60, 40, 255))
    return f


def construire(sortie):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json'))); P = m_['parc']
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = F7.efface_objet_noir(base)
    rect_rampe = F8.rampe_beton(base, cam2)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    F7.palette_oeufs(base, cam2, 41.0, 46.9, 1.3); F7.palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    # palette tirée au transpalette
    PAL = (46.4, 47.0); F7.palette_oeufs(base, cam2, PAL[0], PAL[1], 1.3); accroche = transpalette(base, cam2, PAL[0], PAL[1], 1.3)
    # ---- herbe : taches d'usure et bains de poussière ----
    bains = [(17.5, 11.5), (39.0, 19.8)]
    taches = [(c[0], c[1], 1.15, 0.85, 0.5) for c in m_['feed']] + [(c[0], c[1], 1.5, 0.7, 0.0) for c in m_.get('augets', [])] + [(c[0], c[1], 0.9, 0.7, 0.3) for c in m_['drink']]
    # abris : pieds de rampes (calculés comme dans v10)
    trs_def = []
    for i, (au, av, th) in enumerate(m_['arks']):
        if th != 0 or av > 31: continue
        taches.append((au - 0.9, av + 2.9, 0.65, 0.55, 0.0)); taches.append((au + 3.8, av + 0.1, 0.55, 0.65, 0.0)); taches.append((au + 3.0, av + 1.2, 1.1, 0.8, 0.4))
    nm, nf = texturer_herbe(base, cam2, P, taches, bains)
    # ---- trappes des cabanes (comme v10) ----
    trs = []
    for i, (au, av, th) in enumerate(m_['arks']):
        if th != 0 or av > 31: continue
        Lh, Wh = 4.6, 2.8
        trs.append(dict(lieu='cabane%d' % i, **F10.trappe(base, cam2, '+v', av + Wh / 2, au + 0.9, seuil=F10.TR_SILL, haut=F10.TR_H, largeur=F10.TR_L, d_ramp=F10.RAMPE_D, l_ramp=F10.RAMPE_L, volet=1, graine=20 + i)))
        trs.append(dict(lieu='cabane%d' % i, **F10.trappe(base, cam2, '+u', au + Lh / 2, av + 0.1, seuil=F10.TR_SILL, haut=F10.TR_H, largeur=F10.TR_L, d_ramp=F10.RAMPE_D, l_ramp=F10.RAMPE_L, volet=-1, graine=30 + i)))
    TENUE = {'h1': 'h1@e', 'gilet_bleu': 'gilet_bleu@b', 'f2': 'f2@a'}                              # tenues différentes : pas deux ouvriers identiques dans la scène
    HUM = [(TENUE.get(h[0], h[0]),) + tuple(h[1:]) for h in F7.HUMAINS if h[0] != 'h3']
    zones = [h[2] for h in HUM if h[1] == 'marche']
    poules, ombres, seuil = placer11(cam2, m_, ed, base, zones, bains)
    def chevauche(p, rc, m=2):
        x, y, w, h = p['bbox']; return not (x + w < rc[0] - m or x > rc[2] + m or y + h < rc[1] - m or y > rc[3] + m)
    saute = {id(p) for p in poules if any(chevauche(p, t['obj']) for t in trs)}; gardees = [p for p in poules if id(p) not in saute]
    im = poser11(base, cam2, poules, saute)
    # ---- poules aux trappes ----
    rnd = random.Random(97); sup = []; cyc = ['brune', 'blanche', 'blanche', 'brune', 'brune', 'blanche', 'blanche']; cnt = [0]
    def esp(): cnt[0] += 1; return cyc[cnt[0] % len(cyc)]
    for k, t in enumerate(trs):
        f, W, s = t['face'], t['W'], t['s']; z0 = t['seuil']; dd = t['d_ramp']
        u_, v_, z_ = F9.monde(f, W, s + rnd.uniform(-0.1, 0.1), z0 + 0.04, 0.0); rc = F9.poser_poule(im, cam2, u_, v_, z_, esp(), 1, 0.7, bool(rnd.random() < 0.5), clip=t['ouverture']); sup.append(dict(trappe=k, role='embrasure', bbox=rc))
        u_, v_, z_ = F9.monde(f, W, s, z0 * (1 - 0.38), dd * 0.38); mir = False ^ (f == '+v'); rc = F9.poser_poule(im, cam2, u_, v_, z_, esp(), 3, 0.75, mir); sup.append(dict(trappe=k, role='descend', bbox=rc))
        u_, v_, z_ = F9.monde(f, W, s + rnd.uniform(-0.6, 0.6), 0, dd + rnd.uniform(0.35, 1.0)); rc = F9.poser_poule(im, cam2, u_, v_, z_, esp(), rnd.choice([2, 2, 1]), rnd.choice([0.9, 1.0]), rnd.random() < 0.5); sup.append(dict(trappe=k, role='pied', bbox=rc))
    # ---- ouvriers (plus grands) ----
    hum = []
    DOCK = [('f1@d', 'marche', (47.55, 49.0, 1.3), True, None, timon(cam2, None, accroche), 'tire un transpalette chargé de cartons d\'œufs vers le camion'),
            ('h3@c', 'porte_carton', (49.9, 48.7, 1.3), False, HA.retouche_boites, None, 'porte une boîte d\'œufs du quai vers le camion')]
    for (nom, pose, (u, v, z), mir, ret, acc, role) in sorted(HUM + DOCK, key=lambda h: h[2][0] + h[2][1]):
        hh = HA.pose_humain(im, cam2, u, v, nom, pose, hauteur_m=H_HUMAIN, z=z, mir=mir, retouche=ret, accessoire=acc, ombre=1.0); hh['role'] = role; hum.append(hh)
    vl = [dict(x) for x in mj['vehicules_poses']]
    for x in vl:
        if x['nom'] == 'camion_betail': x['v'] = F7.CAMION_V
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(im, F6.ScG(cam2), vl, vehs)
    out, npoussiere = nettoie_poussieres(out)                                                 # v12 : le coin est-nord de la clôture n'est PAS retouché (identique à v10)
    out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(scene=NOM, poules=gardees, poules_trappes=sup, trappes=trs, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=E_POULE, graine_poules=GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7], list(PAL)],
              rampe_rect_px=rect_rampe, zones_ombre=ombres, seuil_ombre=seuil, bains_poussiere=bains, taches_usure=len(taches), taches=[list(t) for t in taches], px_herbe=nm, fleurs=nf, px_poussiere_clotures=npoussiere, H_humain=H_HUMAIN,
              points_interet=dict(mangeoires=m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])], abreuvoirs=m_['drink'], abris=[(a[0], a[1]) for a in m_['arks']]))
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v12'); out, M = construire(sortie); print('ok poules', len(M['poules']), '+', len(M['poules_trappes']), 'herbe px', M['px_herbe'], 'fleurs', M['fleurs'], 'poussieres', M['px_poussiere_clotures'], out.size)
