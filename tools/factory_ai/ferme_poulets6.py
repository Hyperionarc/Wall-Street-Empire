#!/usr/bin/env python3
"""Extérieur poulets v6 (correctif de l'audit v5) :
 1. TOIT : les masques d'effacement des mangeoires ne touchent plus le bâtiment (zone du toit exclue) -> arête du toit droite et nette comme en v4 ;
 2. les 2 longues augets rectangulaires sont remplacées par des mangeoires rondes jaunes (comme les 8 autres) ;
 3. image à 2048 x 1280 (x2 ; objets et poules redessinés nets à cette taille, l'herbe de fond reste douce) ;
 4. poules à l'échelle (E = 1,5 au lieu de 4,2 : 0,675 m au lieu de 1,9 m), ~400 poules, placées une par une avec distance minimale (pas de grappes soudées).
Pas de FLUX. /root/imggen/venv/bin/python ferme_poulets6.py -> travail/v2/cand/poulets_v6/"""
import json, os, sys, math, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets2 as S2, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets2 as V2, verifier_poulets4 as V4, objets_nets as ON, objets_nets6 as ON6
from dossiers_fermes import DOSSIERS
T = FP.T; NOM = 'ferme_poulets_ext_v6'; PIL_D = FP.PIL_D; D = DOSSIERS['poulets_v4']
ndi = V2.ndi; G_ = ndi.gaussian_filter


def hull_mask(shape, pts):
    from scipy.spatial import ConvexHull
    P = np.array(pts, float); hp = P[ConvexHull(P).vertices]
    im = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(q) for q in hp], fill=255)
    return np.asarray(im) > 0


def masque_objet(cam, kind, u, v, th, shape):
    """Zone à effacer autour d'un objet du plan : enveloppe du volume (sol -> sommet) + 1 m de marge + ombre vers le bas-droite (+u,+v)."""
    pts = []
    if kind == 'auge':
        L, W = (5.2, 1.0) if th == 0 else (1.0, 5.2)
        zs = (0.0, 1.1)
        for z in zs:
            for du, dv in ((-L / 2 - 0.5, -W / 2 - 0.5), (L / 2 + 0.5, -W / 2 - 0.5), (L / 2 + 0.5, W / 2 + 0.5), (-L / 2 - 0.5, W / 2 + 0.5)): pts.append(cam.p(u + du, v + dv, z))
    else:
        r = 1.5 if kind == 'feed' else 1.3; zmax = 2.3 if kind == 'feed' else 1.3
        for z in (0.0, zmax):
            for a in range(0, 360, 20):
                pts.append(cam.p(u + r * math.cos(math.radians(a)), v + r * math.sin(math.radians(a)), z))      # +0.8 : ombre portée
    m = hull_mask(shape, pts)
    return m


def source_propre(rgb, m, interdit, rng, essais=400, frac=0.985, tol=0.06):
    """Cherche un décalage (dx, dy) tel que la zone décalée est de l'herbe pure (verte, sans jaune ni gris), hors zones interdites, avec une couleur de bord proche."""
    ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; H, W = m.shape
    ring = ndi.binary_dilation(m, iterations=5) & ~m; meil = (1e9, None)
    h, s, v = FP_hsv(rgb); herbe = ~((rgb[..., 2] > 0.97 * rgb[..., 1]) | ((h > 38) & (h < 65) & (s > 0.45)))
    mauvais = (rgb[..., 2] > 0.95 * rgb[..., 1]) | ((h > 38) & (h < 65) & (s > 0.45))
    for _ in range(essais):
        dx = int(rng.integers(-260, 261)); dy = int(rng.integers(-200, 201))
        if abs(dx) < 20 and abs(dy) < 20: continue
        if y0 + dy < 0 or y1 + dy > H or x0 + dx < 0 or x1 + dx > W: continue
        ms = np.zeros_like(m); ms[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = m[y0:y1, x0:x1]
        if interdit[ms].any() or not herbe[ms].mean() > frac: continue
        rs = np.zeros_like(m); rs[y0 + dy:y1 + dy, x0 + dx:x1 + dx] = ring[y0:y1, x0:x1]
        if interdit[rs].mean() > tol: continue
        a = rgb[ring].mean(axis=0); b = rgb[rs].mean(axis=0) if rs.any() else a; sc_ = np.abs(a - b).sum()
        if sc_ < meil[0]: meil = (sc_, (dx, dy))
    return meil[1]


def FP_hsv(rgb):
    return V4.hsv(rgb)


def efface(im, sc, m_, equip, parc_mask):
    cam = sc.cam; a = np.asarray(im.convert('RGBA')).copy(); rgb = a[..., :3].astype(float); shape = a.shape[:2]; rng = np.random.default_rng(5)
    ark_m0 = np.zeros(shape, bool)
    for (au, av, th) in S4.equipements_parc()[0]:
        L, W = (4.6, 2.8) if abs(math.sin(th)) < 0.5 else (2.8, 4.6); ark_m0 |= hull_mask(shape, [cam.p(au + du, av + dv, z) for z in (0, 1.9) for du, dv in ((-L / 2 - 0.3, -W / 2 - 0.3), (L / 2 + 0.3, -W / 2 - 0.3), (L / 2 + 0.3, W / 2 + 0.3), (-L / 2 - 0.3, W / 2 + 0.3))])
    masques = []; h_, s_, v_ = FP_hsv(rgb); lum = rgb @ np.array([0.299, 0.587, 0.114]); herbe = ~((rgb[..., 2] > 0.97 * rgb[..., 1]) | ((h_ > 38) & (h_ < 65) & (s_ > 0.45)))
    for (kind, u, v, th) in equip:
        hull = ndi.binary_dilation(masque_objet(cam, kind, u, v, th, shape), iterations=5); ring = ndi.binary_dilation(hull, iterations=4) & ~hull
        ref = np.median(lum[ring & herbe]) if (ring & herbe).any() else 90
        med = np.median(rgb[ring], axis=0); dist = np.abs(rgb - med).sum(axis=2); obj = hull & ((dist > 62) | (rgb[..., 2] > 0.9 * rgb[..., 1]) | ((h_ > 38) & (h_ < 65) & (s_ > 0.45)))           # objet = tout ce qui n'est pas de l'herbe claire dans l'enveloppe (jaune, gris, ombre sombre)
        lab, n = ndi.label(ndi.binary_dilation(obj, iterations=3))
        if n > 1: obj = np.isin(lab, [1 + int(np.argmax(ndi.sum(obj, lab, range(1, n + 1))))]) & ndi.binary_dilation(obj, iterations=3)
        masques.append(ndi.binary_fill_holes(ndi.binary_dilation(obj, iterations=3)) & ndi.binary_dilation(hull, iterations=3) & ~ark_m0)
    bat22 = S2.masque_occulteurs(cam, [o for o in m_['occulteurs'] if o['nom'] == 'batiment'], marge=24)
    masques = [m & ~bat22 for m in masques]                                        # CORRECTIF V6 : jamais d'effacement sur le bâtiment ni sur son débord de toit
    tous = np.zeros(shape, bool)
    for m in masques: tous |= m
    ark_m = np.zeros(shape, bool)
    for (au, av, th) in S4.equipements_parc()[0]:
        L, W = (5.0, 3.6) if abs(math.sin(th)) < 0.5 else (3.6, 5.0); pts = [cam.p(au + du, av + dv, z) for z in (0, 2.6) for du, dv in ((-L / 2 - 1.5, -W / 2 - 1.5), (L / 2 + 2.5, -W / 2 - 1.5), (L / 2 + 2.5, W / 2 + 2.5), (-L / 2 - 1.5, W / 2 + 2.5))]
        ark_m |= hull_mask(shape, pts)
    interdit = ark_m | bat22 | ~ndi.binary_erosion(parc_mask, iterations=10) | S2.masque_occulteurs(cam, m_['occulteurs'], marge=6) | ndi.binary_dilation(tous, iterations=3) | (a[..., 3] < 250)
    n = 0; G = ndi.gaussian_filter; bon = herbe & ~interdit & ~tous; moy = rgb[bon].mean(axis=0); SG = 12; etat = {'rgb': rgb, 'inp': 0}

    def lp(img, w):
        d = G(w, SG)[..., None]; num = np.stack([G(img[..., c] * w, SG) for c in range(3)], -1)
        return np.where(d > 0.06, num / np.maximum(d, 1e-3), moy)                  # basses fréquences (couleur locale de l'herbe) ; moyenne générale si pas de voisinage sûr

    def source(m):
        for kw in (dict(essais=400), dict(essais=6000), dict(essais=20000, frac=0.96, tol=1.0)):
            dec = source_propre(etat['rgb'], m, interdit, rng, **kw)
            if dec is not None: return dec
        return None

    def traite(m, k_):
        """Efface le masque m en clonant de l'herbe propre ; si aucune source ne convient, coupe le masque en deux et recommence (petits morceaux = sources plus faciles à trouver) ; en dernier recours, retouche locale."""
        rgb = etat['rgb']; ys, xs = np.nonzero(m)
        if len(ys) == 0: return
        dec = source(m)
        if dec is None and max(ys.max() - ys.min(), xs.max() - xs.min()) > 18:
            if ys.max() - ys.min() >= xs.max() - xs.min(): cut = (ys.min() + ys.max()) // 2; m1 = m & (np.arange(shape[0])[:, None] <= cut)
            else: cut = (xs.min() + xs.max()) // 2; m1 = m & (np.arange(shape[1])[None, :] <= cut)
            traite(m1, k_); traite(m & ~m1, k_); return
        if dec is None:
            import cv2
            mm = ndi.binary_dilation(m, iterations=2); u8 = np.clip(rgb, 0, 255).astype('uint8'); ink = cv2.inpaint(u8, mm.astype('uint8') * 255, 6, cv2.INPAINT_TELEA).astype(float)
            ink += (G(np.random.default_rng(7 + k_).normal(0, 1, shape), 0.9) * 22)[..., None]
            al = np.clip(G(mm.astype(float), 1.5) * 1.5, 0, 1)[..., None]; etat['rgb'] = rgb * (1 - al) + ink * al; etat['inp'] += 1; return
        dx, dy = dec; dec_img = np.roll(np.roll(rgb, -dy, 0), -dx, 1)                # en (y, x) on lit l'herbe de (y+dy, x+dx)
        connu = (bon & ~ndi.binary_dilation(m, iterations=4)).astype(float); bon_s = np.roll(np.roll(bon, -dy, 0), -dx, 1).astype(float)
        neuf = dec_img - lp(dec_img, bon_s) + lp(rgb, connu)                          # texture de l'herbe source, couleur locale du site : pas de raccord visible
        al = np.clip(G(m.astype(float), 3.0) * 1.8, 0, 1)[..., None]; etat['rgb'] = rgb * (1 - al) + neuf * al

    for k_, m in enumerate(masques): traite(m, k_); n += int(m.sum())
    rgb = etat['rgb']; print('  morceaux retouchés localement :', etat['inp'])
    a[..., :3] = np.clip(rgb, 0, 255).astype('uint8')
    return Image.fromarray(a, 'RGBA'), n


F = 2                                      # échelle de l'image v6 par rapport au gabarit 1024 x 640
ECH_EQ = 0.75                              # mangeoires / abreuvoirs à 75 % de v5 : proportion cohérente avec des poules 3 fois plus petites
E_POULE = 1.5; N_POULES = 420; DMIN = 0.95  # facteur de lisibilité (v4 : 4,2) ; nombre de poules ; distance mini entre deux poules au sol (m)


class Cam2:
    """Caméra du gabarit agrandie F fois (mêmes mètres, F fois plus de pixels par mètre) ; tout le reste est lu sur la caméra d'origine."""
    def __init__(self, cam, f=F):
        self._c = cam; self.f = f; self.kx = cam.kx * f; self.ky = cam.ky * f; self.kz = cam.kz * f; self.ox = cam.ox * f; self.oy = cam.oy * f; self.W = cam.W * f; self.H = cam.H * f

    def p(self, u, v, z=0.0):
        x, y = self._c.p(u, v, z); return (x * self.f, y * self.f)

    def __getattr__(self, k):
        return getattr(self._c, k)


class ScG:
    def __init__(self, cam): self.cam = cam


def equipements():
    """(kind, u, v, th) pour l'EFFACEMENT (les augets y sont) ; le dessin remplace les augets par des mangeoires rondes."""
    return F5_equipements()


def F5_equipements():
    arks, feed, augets, drink = S4.equipements_parc()
    return [('feed', u, v, 0.0) for (u, v) in feed] + [('auge', u, v, th) for (u, v, th) in augets] + [('drink', u, v, 0.0) for (u, v) in drink]


def a_dessiner(eq):
    return [('feed' if k == 'auge' else k, u, v, 0.0) for (k, u, v, th) in eq]


def dessine(im, cam, eq):
    for (kind, u, v, th) in sorted(eq, key=lambda e: e[1] + e[2]):
        R = {'feed': lambda: ON6.mangeoire_ech(cam, u, v, ECH_EQ), 'drink': lambda: ON6.abreuvoir_ech(cam, u, v, ECH_EQ)}[kind]()
        im = ON6.pose(im, R, cam, u, v, f=F, ech=ECH_EQ)
    return im


def agrandit(im, f=F):
    """RGBA x f : Lanczos sur la couleur, alpha propre ; léger renforcement des détails (le fond FLUX reste doux, honnête)."""
    rgb = im.convert('RGB').resize((im.width * f, im.height * f), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=3))
    al = im.getchannel('A').resize((im.width * f, im.height * f), Image.BILINEAR)
    out = rgb.convert('RGBA'); out.putalpha(al); return out


def placer_poules(cam2, m_, eq_dessin, E=E_POULE, n=N_POULES, graine=23, dmin=DMIN):
    """Poules posées UNE PAR UNE : jamais sur un volume ni sur le toit (+24 px) ni sur un équipement, distance au sol >= dmin, boîtes d'écran séparées (>= 3 px)."""
    import random
    rnd = random.Random(graine); P = m_['parc']; kx = cam2.kx * E; shape = (cam2.H, cam2.W)
    occ_bat = [o for o in m_['occulteurs'] if o['nom'] == 'batiment']; occ_autres = [o for o in m_['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')]
    mv = S2.masque_occulteurs(cam2, occ_autres, marge=6) | S2.masque_occulteurs(cam2, occ_bat, marge=48)
    for (kind, u, v, th) in eq_dessin: mv |= ndi.binary_dilation(masque_objet(cam2, kind, u, v, 0.0, shape), iterations=6)
    lib = {}

    def spr(esp, pose):
        if (esp, pose) not in lib: lib[(esp, pose)] = PL.charge(esp, pose, kx)
        return lib[(esp, pose)]
    centres = [(c[0], c[1], 'feed') for c in m_['feed']] + [(c[0], c[1], 'feed') for c in m_.get('augets', [])] + [(c[0], c[1], 'drink') for c in m_['drink']]
    prairies = []
    while len(prairies) < 14:
        u, v = rnd.uniform(1, 59), rnd.uniform(1, 45)
        if PL.zone_ok(P, u, v): prairies.append((u, v, 'prairie'))
    out = []; rects = []; pos = []; essais = 0
    while len(out) < n and essais < 200000:
        essais += 1
        if rnd.random() < 0.55:
            cu, cv, typ = rnd.choice(centres) if rnd.random() < 0.5 else rnd.choice(prairies)
            sg = {'feed': 2.6, 'drink': 2.4, 'prairie': 3.4}[typ]; u, v = rnd.gauss(cu, sg), rnd.gauss(cv, sg)
        else: typ = 'isolee'; u, v = rnd.uniform(1, 59), rnd.uniform(1, 45)
        if not PL.zone_ok(P, u, v): continue
        if any((u - a) ** 2 + (v - b) ** 2 < dmin ** 2 for a, b in pos): continue
        r = rnd.random(); esp = 'blanche' if r < 0.47 else ('brune' if r < 0.94 else 'coq')
        pose = 2 if (typ in ('feed', 'drink') and rnd.random() < 0.6) else rnd.choice([1, 1, 3, 3, 2, 4])
        im, (ax, ay) = spr(esp, pose); mir = rnd.random() < 0.5
        if mir: ax = im.width - ax
        x, y = cam2.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 2 or y0 < 2 or x1 >= cam2.W - 2 or y1 >= cam2.H - 2: continue
        if mv[y0:y1, x0:x1].any(): continue
        rc = (x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): continue
        rects.append(rc); pos.append((u, v)); out.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=mir, type=typ, bbox=[x0, y0, im.width, im.height]))
    return out


def construire(sortie, equipement=True):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam = sc.cam; cam2 = Cam2(cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v4.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v4_sans_poules.png')).convert('RGBA'); eq = equipements(); mes = {}
    parc = V2.poly_masque(cam, m_['parc'], base.size[::-1]); parc = ndi.binary_erosion(parc, iterations=4)
    im1, n = efface(base, sc, m_, eq, parc); mes['px_effaces'] = n
    im1.save(os.path.join(sortie, NOM + '_effacee_1x.png'))
    im = agrandit(im1); ed = a_dessiner(eq)
    im = dessine(im, cam2, ed)
    # le toit n'est jamais recouvert : on remet les pixels d'origine (agrandis) dans la zone du bâtiment
    bat = S2.masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] == 'batiment'], marge=14); orig = agrandit(base)
    a = np.asarray(im).copy(); o = np.asarray(orig); roof = bat & (o[..., 2] > 0.9 * o[..., 1]); a[roof] = o[roof]; im = Image.fromarray(a, 'RGBA')
    im.save(os.path.join(sortie, NOM + '_sans_poules.png')); shutil.copy(os.path.join(sortie, NOM + '_sans_poules.png'), os.path.join(sortie, '_meta', NOM + '_sans_poules.png'))
    poules = placer_poules(cam2, m_, ed); out = PL.poser(im, cam2, poules, E_POULE)
    vl = [dict(v) for v in mj['vehicules_poses']]; vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(out, ScG(cam2), vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(vehicules_poses=vl, poules=poules, E_poule=E_POULE, echelle_image=F, canvas=[cam2.W, cam2.H], kx_px_m=cam2.kx, sol_couleur=dict(mj.get('sol_couleur', {}), **mes), equipement_net=[list(e) for e in ed], augets_remplaces=[list(e[1:3]) for e in eq if e[0] == 'auge'], scene=NOM)
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1)
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v6')
    out, M = construire(sortie); print('ok', M['sol_couleur'].get('px_effaces'), 'poules', len(M['poules']), out.size)
