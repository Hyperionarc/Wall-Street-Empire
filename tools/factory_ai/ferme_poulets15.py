#!/usr/bin/env python3
"""Extérieur poulets v15 = v14 + PLACEMENT PAR CONSTRUCTION des poules aux postes (audit v14 : 7 % à moins de 40 px d'un poste = hasard) : 4-8 poules par mangeoire, 3-5 par abreuvoir, tête baissée tournée vers le poste ; 2 couchées par cuvette ; plaques craquelées marquées de traces de grattage et de plumes.
Rappel v14 : COMPORTEMENTS des poules (audit v13 : poses debout uniformes, peu de groupes) et sol retouché :
  - poses réparties par catégories mesurables : ~30 % groupes mangeoires / abreuvoirs (têtes baissées, tournées vers l'équipement), ~25 % grattage (corps incliné, groupes de 3-4 + quelques-unes qui picorent au pied des abris), ~15 % couchées / en bain de poussière, ~20 % en marche, le reste debout ;
  - bains de poussière = cuvettes de terre fine claire avec projections de poussière et 1-2 poules couchées dedans (plus de « dalles de pierre ») ; flaques séchées adoucies (ocre, craquelures faibles) ;
  - plus aucune touffe d'herbe isolée au milieu : seulement le long des clôtures et au pied des abris.
Reste de la v13 (sol en terre battue demandé par Rémy) :
  - sol brun clair craquelé, traces de grattage, bains de poussière, flaques séchées, zones piétinées plus sombres autour des mangeoires / abreuvoirs / abris ; quelques touffes d'herbe seulement le long des clôtures et au pied des abris ;
  - l'ombre du bâtiment est conservée (luminosité du rendu d'origine) ;
  - POULES plus lisibles : x 1,2, contour sombre fin, poules blanches / rousses / noires, ombre de contact ; groupes à l'abreuvoir et à la mangeoire, grattage en plein sol, repos à l'ombre des abris ;
  - coin de clôture, bâtiment, quai, camion, ouvriers (+10 %) : identiques à v12.
    /root/imggen/venv/bin/python ferme_poulets15.py -> travail/v2/cand/poulets_v15/"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, scenes_poulets2 as S2, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, ferme_poulets7 as F7, ferme_poulets8 as F8, ferme_poulets9 as F9, ferme_poulets10 as F10, humains_acteurs as HA
from scipy import ndimage as ndi
T = FP.T; NOM = 'ferme_poulets_ext_v15'; PIL_D = FP.PIL_D
GRAINE = 115; TAILLES = (0.9, 1.0, 1.1); E_POULE = 1.5                                                      # poules lisibles sur sol brun (v12 : 1,25) ; poules des trappes inchangées (F8.E_POULE)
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


SOL = (152, 120, 84)


def masque_sol(im, cam, P):
    """Tout ce qui est herbe (même claire / jaunie) dans le parc : large, car TOUT le parcours devient terre battue ; équipements (bleu, jaune, gris, bois) exclus."""
    a = np.asarray(im.convert('RGB')).astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pm = Image.new('L', im.size, 0); ImageDraw.Draw(pm).polygon([cam.p(u, v, 0) for (u, v) in P], fill=255); pm = np.asarray(pm) > 0
    m = pm & (g >= r - 4) & (g > b + 16) & (np.asarray(im.getchannel('A')) > 250) & (a.max(axis=2) < 205)
    m = ndi.binary_closing(m, structure=np.ones((3, 3)), iterations=2); m = ndi.binary_opening(m, structure=np.ones((3, 3))); return m


def distance_bord(im, cam, P, occ_masque):
    """Distance (px) à la lisière du parc / aux abris : pour ne laisser des touffes d'herbe que le long des clôtures et au pied des abris."""
    pm = Image.new('L', im.size, 0); ImageDraw.Draw(pm).polygon([cam.p(u, v, 0) for (u, v) in P], fill=255); pm = np.asarray(pm) > 0
    return np.minimum(ndi.distance_transform_edt(pm), ndi.distance_transform_edt(~occ_masque) if occ_masque.any() else 1e3)


def texturer_terre(im, cam, P, taches, bains, abris_masque, exclu=None, graine=13):
    """Remplace l'herbe du parc par de la terre battue : brun clair, grain, grattages, craquelures (cellules de Voronoï) dans les zones séchées, flaques séchées, bains de poussière, touffes d'herbe aux bords seulement.
    L'ombre portée du bâtiment est conservée (rapport de luminosité entre le rendu d'origine et l'herbe au soleil)."""
    rng = np.random.default_rng(graine); M = masque_sol(im, cam, P); H, W = M.shape
    if exclu is not None: M &= ~exclu                                                      # bâtiment, silo, quai, abris : jamais repeints
    rgb = np.asarray(im.convert('RGB')).astype(float); lum = rgb.mean(axis=2); loc = ndi.gaussian_filter(lum, 5.0); ref = np.percentile(lum[M], 70); ombre = np.clip(loc / ref, 0.40, 1.08)
    ombre = np.where(ombre > 0.93, 1.0, ombre)                                            # au soleil : luminosité normale
    n1 = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 22); n1 /= n1.std(); n2 = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 5); n2 /= n2.std(); n3 = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 1.1); n3 /= n3.std(); n4 = rng.normal(0, 1, (H, W))
    f = 1 + 0.10 * n1 + 0.07 * n2 + 0.055 * n3 + 0.035 * n4
    base = np.array(SOL, float)[None, None, :] * f[..., None]
    base[..., 0] *= 1 + 0.02 * n1; base[..., 2] *= 1 - 0.05 * n1                           # un peu plus ocre / plus gris selon les zones
    # piétinement : plus foncé et plus fin autour des points d'intérêt ; usure en lisière de la zone d'activité
    tr = np.zeros((H, W)); 
    for (u, v, ru, rv, th) in taches:
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(ellipse_monde(cam, u, v, ru * 1.5, rv * 1.5, th), fill=255); tr = np.maximum(tr, ndi.gaussian_filter(np.asarray(mk).astype(float) / 255, 6))
    base *= (1 - 0.20 * tr)[..., None] * np.array([1.0, 0.97, 0.93])[None, None, :] ** tr[..., None]
    # flaques séchées : taches claires grises craquelées, bord plus sombre
    flaques = [(9.5, 17.5, 1.9, 1.2, 0.3), (27.0, 20.5, 2.3, 1.3, 0.1), (45.0, 11.5, 1.6, 1.1, 0.4), (52.0, 26.0, 1.9, 1.2, 0.2), (32.5, 28.0, 1.5, 1.0, 0.0), (21.0, 7.0, 1.4, 0.9, 0.3)]
    fl = np.zeros((H, W))
    for (u, v, ru, rv, th) in flaques:
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(ellipse_monde(cam, u, v, ru, rv, th), fill=255); m_ = ndi.gaussian_filter(np.asarray(mk).astype(float) / 255, 2.0); ns = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 3.0); ns /= ns.std(); fl = np.maximum(fl, np.clip((m_ - 0.35 + 0.12 * ns) * 3.0, 0, 1))
    rim = np.clip(ndi.gaussian_filter(fl, 1.5) - fl, 0, 1) * 0 + np.clip(fl - ndi.binary_erosion(fl > 0.5, iterations=3).astype(float), 0, 1) * (fl > 0.2)
    base = base * (1 - 0.8 * fl[..., None]) + np.array((178, 148, 108), float)[None, None, :] * f[..., None] * 0.8 * fl[..., None]; base *= (1 - 0.22 * rim)[..., None]
    # craquelures (Voronoï) : fortes dans les flaques séchées, légères ailleurs ; cellules de ~11 px / ~26 px
    from scipy.spatial import cKDTree
    def voronoi_aretes(pas, jitter=0.45):
        gx = np.arange(-pas, W + pas, pas); gy = np.arange(-pas, H + pas, pas); pts = np.array([(x + rng.uniform(-jitter, jitter) * pas, y + rng.uniform(-jitter, jitter) * pas) for y in gy for x in gx]); tree = cKDTree(pts)
        yy, xx = np.mgrid[0:H:1, 0:W:1]; d, _ = tree.query(np.stack([xx.ravel(), yy.ravel()], 1), k=2); return (d[:, 1] - d[:, 0]).reshape(H, W)
    ar_f = voronoi_aretes(8); ar_g = voronoi_aretes(23, 0.5)
    fis_f = np.clip(1 - ar_f / 1.15, 0, 1) * fl; fis_g = np.clip(1 - ar_g / 1.05, 0, 1) * (0.55 + 0.45 * (n1 > -0.3))
    base *= (1 - 0.20 * fis_f - 0.20 * fis_g)[..., None]
    out = rgb.copy(); out[M] = (base * ombre[..., None])[M]
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(img); ys, xs = np.nonzero(M)
    # cailloux et grains clairs / sombres
    for i in rng.choice(len(xs), int(len(xs) / 90), replace=False):
        x, y = int(xs[i]), int(ys[i]); k = rng.uniform(0.7, 1.25) * ombre[y, x]; c = tuple(int(np.clip(v * k, 0, 255)) for v in (176, 150, 116)); d.point((x, y), fill=c)
        if rng.random() < 0.25: d.point((x + 1, y), fill=tuple(int(v * 0.7) for v in c))
    for i in rng.choice(len(xs), int(len(xs) / 700), replace=False):                    # galets
        x, y = int(xs[i]), int(ys[i]); k = ombre[y, x]; d.ellipse([x - 1, y - 1, x + 1, y], fill=tuple(int(v * k) for v in (186, 176, 158))); d.point((x + 1, y + 1), fill=tuple(int(v * k * 0.6) for v in (120, 96, 70)))
    # traces de grattage : faisceaux de 3-5 traits courts (creux sombre + bord clair), orientations variées, concentrés autour des points d'activité
    cent = [(t[0], t[1]) for t in taches] + list(bains)
    for i in range(520):
        if rng.random() < 0.55:
            cu, cv = cent[rng.integers(len(cent))]; u, v = cu + rng.normal(0, 2.2), cv + rng.normal(0, 1.7)
        else: u, v = rng.uniform(1, 59), rng.uniform(1, 45)
        if not PL.zone_ok(P, u, v): continue
        x, y = cam.p(u, v, 0); x, y = int(x), int(y)
        if not (0 <= x < W - 12 and 0 <= y < H - 12 and M[y, x]): continue
        a = rng.uniform(0, math.pi); L_ = rng.uniform(3, 7); k = ombre[y, x]
        for j in range(rng.integers(3, 6)):
            ox, oy = j * 1.6 * math.cos(a + math.pi / 2), j * 0.9 * math.sin(a + math.pi / 2); p0 = (x + ox, y + oy); p1 = (x + ox + L_ * math.cos(a), y + oy + L_ * math.sin(a) * 0.5)
            d.line([p0, p1], fill=tuple(int(v * k) for v in (104, 78, 52)), width=1); d.line([(p0[0], p0[1] - 1), (p1[0], p1[1] - 1)], fill=tuple(int(v * k) for v in (190, 160, 122)), width=1)
    # plaques séchées : traces de grattage et plumes (elles ne doivent pas se lire comme de la boue ou une dalle)
    for (fu, fv, fru, frv, fth) in flaques:
        for i in range(34):
            uu = fu + rng.uniform(-1, 1) * fru * 1.15; vv = fv + rng.uniform(-1, 1) * frv * 1.15
            if not PL.zone_ok(P, uu, vv): continue
            x, y = cam.p(uu, vv, 0); x, y = int(x), int(y)
            if not (0 <= x < W - 12 and 0 <= y < H - 12 and M[y, x]): continue
            aa = rng.uniform(0, math.pi); L_ = rng.uniform(3, 6); k = ombre[y, x]
            for j in range(rng.integers(3, 5)):
                ox, oy = j * 1.5 * math.cos(aa + math.pi / 2), j * 0.9 * math.sin(aa + math.pi / 2); p0 = (x + ox, y + oy); p1 = (x + ox + L_ * math.cos(aa), y + oy + L_ * math.sin(aa) * 0.5)
                d.line([p0, p1], fill=tuple(int(v_ * k) for v_ in (96, 72, 48)), width=1); d.line([(p0[0], p0[1] - 1), (p1[0], p1[1] - 1)], fill=tuple(int(v_ * k) for v_ in (206, 178, 138)), width=1)
        for i in range(9):                                                                                                   # plumes : petits traits clairs légèrement courbés
            uu = fu + rng.uniform(-1, 1) * fru; vv = fv + rng.uniform(-1, 1) * frv; x, y = cam.p(uu, vv, 0); x, y = int(x), int(y)
            if not (0 <= x < W - 12 and 0 <= y < H - 12 and M[y, x]): continue
            aa = rng.uniform(-0.6, 0.6); k = max(ombre[y, x], 0.75); L_ = rng.uniform(4, 7)
            d.line([(x, y), (x + L_ * math.cos(aa), y + L_ * math.sin(aa) * 0.6)], fill=tuple(int(v_ * k) for v_ in (238, 232, 218)), width=1); d.point((x + 1, y + 1), fill=tuple(int(v_ * k) for v_ in (176, 168, 150)))
    # bains de poussière : cuvettes de terre fine claire (pas de pavage) : creux ovale, ombre du rebord haut, rebord éclairé côté bas, poussière projetée autour
    for k_, (u, v) in enumerate(bains):
        a_ = np.asarray(img).astype(float); ro = np.random.default_rng(500 + k_)
        def ell(rr_, dv=0.0, du=0.0):
            mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).polygon(ellipse_monde(cam, u + du, v + dv, rr_, rr_ * 0.74, 0.4), fill=255); return np.asarray(mk).astype(float) / 255
        creux = ndi.gaussian_filter(ell(1.30), 1.6) * M; noy = ndi.gaussian_filter(ell(0.95), 2.2) * M
        fin = ndi.gaussian_filter(ro.normal(0, 1, (H, W)), 0.8); fin /= fin.std(); moy = ndi.gaussian_filter(ro.normal(0, 1, (H, W)), 3.0); moy /= moy.std()
        col = np.array((196, 164, 120), float)[None, None, :] * (1 + 0.05 * fin + 0.04 * moy)[..., None]                     # terre fine ocre clair, chaude (pas grise)
        sh_ = np.clip(ndi.gaussian_filter(ell(1.30, -0.32), 2.0) - ndi.gaussian_filter(ell(1.30), 2.0) * 0.55, 0, 1) * M       # ombre du rebord haut (côté -v)
        li_ = np.clip(ndi.gaussian_filter(ell(1.30), 1.8) - ndi.gaussian_filter(ell(1.30, -0.28), 1.8), 0, 1) * M                # rebord éclairé côté bas
        a_ = a_ * (1 - 0.80 * creux[..., None]) + col * np.clip(ombre, 0.55, 1.0)[..., None] * 0.80 * creux[..., None]
        a_ = a_ * (1 - 0.35 * noy[..., None]) + np.array((176, 142, 100), float)[None, None, :] * np.clip(ombre, 0.55, 1.0)[..., None] * 0.35 * noy[..., None]
        a_ *= (1 - 0.30 * sh_ * (creux > 0.2))[..., None]; a_ = a_ + 22 * li_[..., None] * np.array([1.0, 0.9, 0.7])[None, None, :]
        img = Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8), 'RGB'); dd_ = ImageDraw.Draw(img)
        for _ in range(170):                                                                                                  # poussière projetée autour : points clairs et petits traits d'éclaboussure
            ang = ro.uniform(0, 2 * math.pi); rr_ = 1.05 + abs(ro.normal(0, 0.55)); uu, vv = u + rr_ * math.cos(ang), v + rr_ * 0.74 * math.sin(ang)
            if not PL.zone_ok(P, uu, vv): continue
            x, y = cam.p(uu, vv, 0); x, y = int(x), int(y)
            if not (2 <= x < W - 3 and 2 <= y < H - 3 and M[y, x]): continue
            kk = ombre[y, x]; c = tuple(int(np.clip(c_ * kk, 0, 255)) for c_ in (206 - ro.integers(0, 20), 176 - ro.integers(0, 20), 132 - ro.integers(0, 16)))
            if ro.random() < 0.55: dd_.point((x, y), fill=c)
            else: dd_.line([(x, y), (x + ro.uniform(-3, 3), y + ro.uniform(-2, 1))], fill=c, width=1)
        for _ in range(9):                                                                                                    # petites traces de grattage dans la cuvette
            ang = ro.uniform(0, 2 * math.pi); r0 = ro.uniform(0.2, 0.9); x, y = cam.p(u + r0 * math.cos(ang), v + r0 * 0.74 * math.sin(ang), 0); aa = ro.uniform(0, math.pi); kk = ombre[int(y), int(x)]
            dd_.line([(x, y), (x + 4 * math.cos(aa), y + 2 * math.sin(aa))], fill=tuple(int(c_ * kk) for c_ in (150, 118, 80)), width=1)
    d = ImageDraw.Draw(img)
    # touffes d'herbe : seulement à moins de ~1,6 m des clôtures et au pied des abris, plus quelques brins épars
    dist = distance_bord(im, cam, P, abris_masque); herbe_zone = M & (dist < 34); ys2, xs2 = np.nonzero(herbe_zone); nt = 0
    gcol = lambda k: tuple(int(np.clip(v * k, 0, 255)) for v in (92, 112, 48))
    for i in rng.choice(len(xs2), int(len(xs2) / 120 * 1.0), replace=False):
        x, y = int(xs2[i]), int(ys2[i]); p = 1 - dist[y, x] / 34; 
        if rng.random() > 0.15 + 0.85 * p: continue
        k0 = ombre[y, x]; d.ellipse([x - 3, y - 1, x + 3, y + 2], fill=tuple(int(v * 0.55 * k0) for v in (98, 128, 52)))
        for _ in range(rng.integers(5, 11)):
            L_ = rng.uniform(4, 10); dx = rng.uniform(-3.4, 3.4); kk = rng.uniform(0.7, 1.4) * k0; d.line([(x + rng.uniform(-1.6, 1.6), y), (x + dx, y - L_)], fill=gcol(kk), width=1)
        nt += 1
    res = np.asarray(im).copy(); res[..., :3] = np.where(M[..., None], np.asarray(img), res[..., :3]); im.paste(Image.fromarray(res, 'RGBA')); return int(M.sum()), nt, [list(f_) for f_ in flaques]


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
def contour(sp_anc):
    """Fin contour brun foncé (1 px, translucide) autour de la poule : elle reste lisible sur le sol brun ; l'ancre est décalée du pixel ajouté."""
    im, (ax, ay) = sp_anc; a = np.asarray(im); al = a[..., 3] > 40; pad = 1; big = np.pad(al, pad); dil = ndi.binary_dilation(big, structure=np.ones((3, 3))); ring = dil & ~big
    out = np.zeros((big.shape[0], big.shape[1], 4), np.uint8); out[..., :3] = (36, 24, 16); out[..., 3] = np.where(ring, 175, 0); o = Image.fromarray(out, 'RGBA'); body = Image.new('RGBA', o.size, (0, 0, 0, 0)); body.paste(im, (pad, pad)); o.alpha_composite(body); return o, (ax + pad, ay + pad)


def charge11(esp, pose, k):
    """Pose 5 = poule COUCHÉE (dérivée de la poule debout : pattes retirées, corps aplati et élargi)."""
    if pose != 5 and esp != 'noire': return contour(PL.charge(esp, pose, k))
    if esp == 'noire':                                                                 # poule noire : poule rousse assombrie et désaturée (bon contraste sur sol clair)
        im0, anc0 = charge11('brune', pose, k); a = np.asarray(im0).astype(float); lu = a[..., :3].mean(axis=2, keepdims=True); a[..., :3] = np.clip((0.35 * lu + 0.15 * a[..., :3]) * np.array([1.0, 1.0, 1.12]) * 0.9, 0, 255); return Image.fromarray(a.astype(np.uint8), 'RGBA'), anc0
    im, (ax, ay) = PL.charge(esp, 1, k); a = np.asarray(im); h = im.height; cut = int(h * 0.82); im = im.crop((0, 0, im.width, cut)); nw = round(im.width * 1.14); nh = max(2, round(cut * 0.82))
    im = im.resize((nw, nh), Image.LANCZOS); return contour((im, (ax * 1.14, nh - 1)))


def lib_cache():
    lib = {}
    def spr(esp, pose, kx):
        k = (esp, pose, round(kx, 3))
        if k not in lib: lib[k] = charge11(esp, pose, kx)
        return lib[k]
    return spr


NATIF_DROITE = {1: False, 2: True, 3: False, 5: False}                                     # sens natif du sprite (tête vers la droite ou la gauche de l'écran)
QUOTAS = dict(mange_boit=0.30, gratte=0.25, couchee=0.15, marche=0.20)                    # cibles de l'audit v13 (le reste = debout)


def categorie(p):
    """Catégorie de comportement d'une poule du parcours (mesurée dans le livrable)."""
    if p['pose'] == 5: return 'couchee'
    if p['pose'] == 3: return 'marche'
    if p['pose'] == 2: return 'mange_boit' if p['type'] in ('feed', 'drink') else 'gratte'
    return 'debout'


def placer15(cam2, m_, eq_dessin, base, humains_zones, bains, graine=GRAINE):
    """v15 : placement PAR CONSTRUCTION (audit v14 : poules réparties comme au hasard, 7 % à moins de 40 px d'un poste pour 10 % attendus).
    Pour CHAQUE mangeoire (4-8 poules) et CHAQUE abreuvoir (3-5 poules) : poules explicitement posées à 14-38 px du pied du poste (distance elliptique du sol), tête baissée (pose 2) tournée VERS le poste, en arc (jamais un anneau).
    Puis : 2 poules couchées par cuvette de poussière, poules couchées à l'ombre des abris, grattage, marche, quelques debout."""
    rnd = random.Random(graine); P = m_['parc']; kx0 = cam2.kx * E_POULE
    occ_bat = [o for o in m_['occulteurs'] if o['nom'] == 'batiment']; occ_autres = [o for o in m_['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')]
    mv = S2.masque_occulteurs(cam2, occ_autres, marge=6) | S2.masque_occulteurs(cam2, occ_bat, marge=14)
    boites = []
    for (kind, u, v, th) in eq_dessin:
        cx, cy = cam2.p(u, v, 0); hw, ht = (20, 28) if kind == 'feed' else (16, 24); boites.append((cx, cy, hw, ht))          # emprise du poste : une poule peut le recouvrir en bas (elle est DEVANT) mais jamais le derrière
    o0 = np.array(cam2.p(0, 0, 0)); A = np.array(cam2.p(1, 0, 0)) - o0; B = np.array(cam2.p(0, 1, 0)) - o0; INV = np.linalg.inv(np.array([[A[0], B[0]], [A[1], B[1]]]))
    spr = lib_cache(); ombres, seuil = F8.zones_ombre(base, cam2, P)
    out = []; rects = []; pos = []
    def tente(u, v, typ, dmin, pose, vers=None, mir=None, esp=None, e=None, grp=None):
        if not PL.zone_ok(P, u, v): return False
        if any((u - a) ** 2 + (v - b) ** 2 < dmin ** 2 for a, b in pos): return False
        if esp is None: r = rnd.random(); esp = 'blanche' if r < 0.40 else ('brune' if r < 0.82 else ('noire' if r < 0.94 else 'coq'))
        e = e or rnd.choice(TAILLES); im, (ax, ay) = spr(esp, pose, kx0 * e); x, y = cam2.p(u, v, 0)
        if mir is None:
            nat = NATIF_DROITE.get(pose)
            if vers is not None and nat is not None: mir = ((cam2.p(vers[0], vers[1], 0)[0] > x) != nat)
            else: mir = rnd.random() < 0.5
        if mir: ax = im.width - ax
        x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 2 or y0 < 2 or x1 >= cam2.W - 2 or y1 >= cam2.H - 2 or mv[y0:y1, x0:x1].any(): return False
        for (cx, cy, hw, ht) in boites:
            if not (x1 < cx - hw or x0 > cx + hw or y1 < cy - ht or y0 > cy + 2) and y < cy + 5: return False             # recouvrirait le poste par derrière
        rc = (x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): return False
        rects.append(rc); pos.append((u, v)); out.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=bool(mir), taille=e, type=typ, groupe=grp, bbox=[x0, y0, im.width, im.height])); return True
    gid = [0]
    def annule(n0): del out[n0:]; del rects[n0:]; del pos[n0:]
    def poste(c, n, typ, pose_f, rmin=15.0, rmax=46.0, ouverture=88.0, nmin=None):
        """n poules en arc autour du poste c (u, v) : décalage ÉCRAN (dx, dy = 0,5 x) puis conversion en monde ; têtes tournées vers le poste."""
        gid[0] += 1; cx, cy = cam2.p(c[0], c[1], 0); n0 = len(out); k = 0; th0 = math.radians(rnd.choice([rnd.uniform(20, 160), rnd.uniform(-20, 200)])); essais = 0
        while k < n and essais < 4000:
            essais += 1; r = rmin + (rmax - rmin) * min(1.0, (essais / 4000) ** 0.5 * 0.7 + rnd.random() * 0.5); a = th0 + math.radians(rnd.uniform(-ouverture, ouverture))
            dx, dy = r * math.cos(a), 0.5 * r * math.sin(a) + 2; uv = INV @ np.array([dx - 0.0 + (cx - cx), dy])                         # (cx, cy) est le pied du poste
            if tente(c[0] + uv[0], c[1] + uv[1], typ, 0.12, pose_f(), vers=c, grp=gid[0]): k += 1
        if nmin and k < nmin: annule(n0); return 0
        return k
    # 1) postes : 4-8 poules par mangeoire, 3-5 par abreuvoir (tête baissée, face au poste)
    pts = [('feed', tuple(c)) for c in m_['feed']] + [('feed', tuple(c[:2])) for c in m_.get('augets', [])] + [('drink', tuple(c)) for c in m_['drink']]
    for (typ, c) in pts:
        n = rnd.choice([4, 5, 6, 6, 7, 8]) if typ == 'feed' else rnd.choice([3, 4, 4, 5])
        k = poste(c, n, typ, lambda: 2 if rnd.random() < 0.94 else rnd.choice([1, 4]), ouverture=(96.0 if n >= 6 else 86.0), nmin=(4 if typ == 'feed' else 3))
        if k == 0: poste(c, n, typ, lambda: 2, rmin=12.0, rmax=46.0, ouverture=100.0, nmin=3)
    # 2) bains de poussière : 2 couchées DANS la cuvette, 1 qui gratte au bord, 1 debout à côté
    for (bu, bv) in bains:
        gid[0] += 1
        tente(bu - 0.75, bv + 0.2, 'bain', 0.3, 5, mir=False, esp='brune', e=1.0, grp=gid[0]); tente(bu + 0.8, bv - 0.25, 'bain', 0.3, 5, mir=True, esp='blanche', e=1.0, grp=gid[0])
        tente(bu + 1.6, bv + 0.7, 'bain', 0.4, 2, vers=(bu, bv), esp='blanche', grp=gid[0]); tente(bu - 1.7, bv - 0.5, 'bain', 0.4, 1, grp=gid[0])
    # 3) abris : poules qui picorent au pied, couchées à l'ombre
    for (u, v, th) in m_['arks']:
        if v >= 31: continue
        for (cu, cv) in ((u - 1.3, v + 4.3), (u + 1.2, v + 4.6), (u + 5.4, v + 0.4), (u + 5.0, v + 2.4)):
            gid[0] += 1
            for _ in range(2): tente(cu + rnd.gauss(0, 0.8), cv + rnd.gauss(0, 0.7), 'abri', 0.4, 2, grp=gid[0])
        gid[0] += 1; k = 0; essais = 0
        while k < 6 and essais < 400:
            essais += 1; pose = 5 if k < 3 else rnd.choice([1, 3, 1])
            if tente(u + 3.0 + rnd.gauss(0, 0.8), v + 0.4 + rnd.gauss(0, 0.8), 'ombre', 0.45, pose, grp=gid[0]): k += 1
    for (u, v) in ombres:
        gid[0] += 1; k = 0; essais = 0; nmax = rnd.randint(4, 6)
        while k < nmax and essais < 300:
            essais += 1; r = rnd.random(); pose = 5 if r < 0.6 else (1 if r < 0.85 else 3)
            if tente(u + rnd.gauss(0, 1.0), v + rnd.gauss(0, 0.9), 'ombre', 0.45, pose, grp=gid[0]): k += 1
    centres = [c for _, c in pts]
    # 4) marche : suiveuses des ouvriers, files vers un poste
    for h in humains_zones:
        gid[0] += 1
        for _ in range(4): tente(h[0] + 0.6 + rnd.gauss(0, 0.9), h[1] + 0.4 + rnd.gauss(0, 0.8), 'suit', 0.5, 3, vers=h[:2], grp=gid[0])
    nfile = 0
    for essai in range(3000):
        if nfile >= 7: break
        u = rnd.uniform(3, 57); v = rnd.uniform(3, 43); c = min(centres, key=lambda c: (c[0] - u) ** 2 + (c[1] - v) ** 2); dist = math.hypot(c[0] - u, c[1] - v)
        if dist < 5.0 or dist > 12.0 or any((u - a) ** 2 + (v - b) ** 2 < 2.2 ** 2 for a, b in pos): continue
        gid[0] += 1; ux, uy = (c[0] - u) / dist, (c[1] - v) / dist; k = 0; n0 = len(out)
        for j in range(rnd.choice([3, 3, 4])):
            if tente(u + ux * j * 1.2 + rnd.gauss(0, 0.3), v + uy * j * 1.2 + rnd.gauss(0, 0.3), 'file', 0.7, 3, vers=c, grp=gid[0]): k += 1
        if k >= 3: nfile += 1
        else: annule(n0)
    # 5) grattage en plein sol : groupes de 3-4
    cent = [(o['u'], o['v']) for o in out]; ng = 0
    for essai in range(4000):
        if ng >= 5: break
        u = rnd.uniform(3, 57); v = rnd.uniform(3, 43)
        if any((u - a) ** 2 + (v - b) ** 2 < 3.0 ** 2 for a, b in cent): continue
        gid[0] += 1; k = 0; mir0 = rnd.random() < 0.5; n0 = len(out)
        for _j in range(rnd.choice([3, 4, 4])):
            if tente(u + rnd.gauss(0, 0.8), v + rnd.gauss(0, 0.6), 'gratte', 0.75, 2, mir=(mir0 if rnd.random() < 0.75 else not mir0), grp=gid[0]): k += 1
        if k >= 3: ng += 1; cent = [(o['u'], o['v']) for o in out]
        else: annule(n0)
    # 6) quatre solitaires
    k = 0; essais = 0
    while k < 4 and essais < 20000:
        essais += 1; u = rnd.uniform(1, 59); v = rnd.uniform(1, 45)
        if any((u - a) ** 2 + (v - b) ** 2 < 3.0 ** 2 for a, b in [(o['u'], o['v']) for o in out]): continue
        gid[0] += 1
        if tente(u, v, 'isolee', 1.5, [2, 2, 1, 4][k], grp=gid[0]): k += 1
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
        if p['type'] == 'bain' and p['pose'] == 5:                                                                           # nuage de poussière projetée autour de la poule couchée
            for _ in range(26):
                pt = (round(x + rr.gauss(0, 7.5)), round(y - 4 + rr.gauss(0, 3.8))); ImageDraw.Draw(pl).point(pt, fill=(214 - rr.randint(0, 18), 184 - rr.randint(0, 18), 142 - rr.randint(0, 14), rr.randint(150, 235)))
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


def construire(sortie, sans_poules=False):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json'))); P = m_['parc']
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = F7.efface_objet_noir(base)
    rect_rampe = F8.rampe_beton(base, cam2)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    F7.palette_oeufs(base, cam2, 41.0, 46.9, 1.3); F7.palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    # palette tirée au transpalette
    PAL = (46.4, 47.0); F7.palette_oeufs(base, cam2, PAL[0], PAL[1], 1.3); accroche = transpalette(base, cam2, PAL[0], PAL[1], 1.3)
    # ---- herbe : taches d'usure et bains de poussière ----
    bains = [(17.5, 11.5), (39.0, 19.8), (15.0, 19.5), (32.0, 18.0)]
    taches = [(c[0], c[1], 1.15, 0.85, 0.5) for c in m_['feed']] + [(c[0], c[1], 1.5, 0.7, 0.0) for c in m_.get('augets', [])] + [(c[0], c[1], 0.9, 0.7, 0.3) for c in m_['drink']]
    # abris : pieds de rampes (calculés comme dans v10)
    trs_def = []
    for i, (au, av, th) in enumerate(m_['arks']):
        if th != 0 or av > 31: continue
        taches.append((au - 0.9, av + 2.9, 0.65, 0.55, 0.0)); taches.append((au + 3.8, av + 0.1, 0.55, 0.65, 0.0)); taches.append((au + 3.0, av + 1.2, 1.1, 0.8, 0.4))
    occ = S2.masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] == 'cabane'], marge=6)
    exclu = ndi.binary_dilation(S2.masque_occulteurs(cam2, [o for o in m_['occulteurs'] if o['nom'] != 'batiment'], marge=2), iterations=2)
    nm, nt, flaques = texturer_terre(base, cam2, P, taches, bains, occ, None)
    nf = nt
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
    poules, ombres, seuil = placer15(cam2, m_, ed, base, zones, bains)
    if sans_poules: poules = []
    def chevauche(p, rc, m=2):
        x, y, w, h = p['bbox']; return not (x + w < rc[0] - m or x > rc[2] + m or y + h < rc[1] - m or y > rc[3] + m)
    saute = {id(p) for p in poules if any(chevauche(p, t['obj']) for t in trs)}; gardees = [p for p in poules if id(p) not in saute]
    im = poser11(base, cam2, poules, saute)
    # ---- poules aux trappes ----
    rnd = random.Random(97); sup = []; cyc = ['brune', 'blanche', 'blanche', 'brune', 'brune', 'blanche', 'blanche']; cnt = [0]
    def esp(): cnt[0] += 1; return cyc[cnt[0] % len(cyc)]
    for k, t in enumerate([] if sans_poules else trs):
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
    out.save(os.path.join(sortie, NOM + ('_sans_poules' if sans_poules else '') + '.png'))
    if sans_poules: return out, None
    M = dict(mj); M.update(scene=NOM, poules=gardees, poules_trappes=sup, trappes=trs, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=E_POULE, graine_poules=GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7], list(PAL)],
              rampe_rect_px=rect_rampe, zones_ombre=ombres, seuil_ombre=seuil, bains_poussiere=bains, taches_usure=len(taches), taches=[list(t) for t in taches], px_sol=nm, touffes=nf, flaques_sechees=flaques, px_poussiere_clotures=npoussiere, H_humain=H_HUMAIN,
              points_interet=dict(mangeoires=m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])], abreuvoirs=m_['drink'], abris=[(a[0], a[1]) for a in m_['arks']]))
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v15'); out, M = construire(sortie); print('ok poules', len(M['poules']), '+', len(M['poules_trappes']), 'sol px', M['px_sol'], 'touffes', M['touffes'], 'poussieres', M['px_poussiere_clotures'], out.size)
