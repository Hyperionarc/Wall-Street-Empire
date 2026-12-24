#!/usr/bin/env python3
"""Extérieur poulets v8 = v7 corrigée sur les 2 majeurs du ré-audit tour 2 :
  M1 confetti de poules : ~250 poules uniformes -> ~140 poules en VRAIES GRAPPES : 6-9 serrées autour de chaque mangeoire (becquetage), 4-6 autour de chaque abreuvoir, groupes à l'ombre des abris et à l'ombre portée du bâtiment (zones mesurées sur l'image),
      quelques solitaires qui picorent, ZONES VIDES entre les groupes, 3 tailles et orientations variées, poules à l'échelle réelle (0,25 x un ouvrier au lieu de 0,4).
  M2 rampe du quai fantôme : la face d'extrémité du quai (gris flou) est remplacée par une RAMPE BÉTON dessinée : arêtes franches, dessus strié antidérapant, flanc ombré, ombre portée nette sur le gravier.
Tout le reste identique à v7 (mêmes ouvriers, palettes, camion, objet noir effacé).
    /root/imggen/venv/bin/python ferme_poulets8.py -> travail/v2/cand/poulets_v8/"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, scenes_poulets2 as S2, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, ferme_poulets7 as F7, humains_acteurs as HA
T = FP.T; NOM = 'ferme_poulets_ext_v8'; PIL_D = FP.PIL_D; ndi = F6.ndi
E_POULE = 1.25; GRAINE = 83
TAILLES = (0.9, 1.0, 1.1)


def rampe_beton(im, cam, u0=52.0, u1=55.4, v0=46.0, v1=49.5, z=1.3, graine=5):
    """Rampe béton d'extrémité du quai : dessus incliné (de z = 1,3 m à 0) strié, flanc +v triangulaire ombré, chants clairs, ombre portée sur le gravier. Opaque, arêtes franches ; recouvre l'ancienne face grise floue."""
    rng = np.random.default_rng(graine); W, H = im.size; p = cam.p
    top = [p(u0, v0, z), p(u0, v1, z), p(u1, v1, 0), p(u1, v0, 0)]; flanc = [p(u0, v1, z), p(u0, v1, 0), p(u1, v1, 0)]
    ombre = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ombre)                                         # ombre portée (côté +u / +v, un peu étalée) sous la rampe
    od.polygon([p(u0, v0, 0), p(u1 + 0.5, v0, 0), p(u1 + 0.9, v1 + 0.7, 0), p(u0, v1 + 0.7, 0)], fill=(0, 0, 0, 80)); ombre = ombre.filter(ImageFilter.GaussianBlur(2.2))
    im.alpha_composite(ombre)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(flanc, fill=(128, 126, 120, 255)); d.polygon(top, fill=(184, 182, 174, 255))
    for k in range(1, 9):                                                                                                # stries antidérapantes (perpendiculaires à la pente)
        t = k / 9.0; a = p(u0 + (u1 - u0) * t, v0, z * (1 - t)); b = p(u0 + (u1 - u0) * t, v1, z * (1 - t)); d.line([a, b], fill=(150, 148, 140, 255), width=1)
        a2 = (a[0], a[1] + 1); b2 = (b[0], b[1] + 1); d.line([a2, b2], fill=(206, 204, 196, 255), width=1)
    d.line(top + [top[0]], fill=(96, 94, 88, 255), width=1); d.line(flanc + [flanc[0]], fill=(86, 84, 80, 255), width=1)
    d.line([p(u0, v1, z), p(u1, v1, 0)], fill=(222, 220, 212, 255), width=1)                                               # chant avant clair de la rampe
    m = np.asarray(lay.getchannel('A')) > 0; a = np.asarray(lay).astype(float); n = rng.normal(0, 4.0, a.shape[:2]); n = ndi.gaussian_filter(n, 0.6)
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255); a[..., 3] = np.where(m, 255, 0); lay = Image.fromarray(a.astype(np.uint8), 'RGBA'); im.alpha_composite(lay)
    ys, xs = np.nonzero(m); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def zones_ombre(base, cam2, P, nb=3, dsep=7.0, graine=1):
    """Centres des zones d'ombre portée DANS le parc, mesurés sur l'image : points du parc dont la luminance lissée est dans les 8 % les plus sombres (herbe à l'ombre du bâtiment)."""
    lum = ndi.gaussian_filter(np.asarray(base.convert('RGB')).astype(float).mean(axis=2), 5); rnd = random.Random(graine); pts = []
    for _ in range(6000):
        u = rnd.uniform(2, 58); v = rnd.uniform(2, 45)
        if not PL.zone_ok(P, u, v): continue
        x, y = cam2.p(u, v, 0); x, y = int(x), int(y)
        if 0 <= x < lum.shape[1] and 0 <= y < lum.shape[0]: pts.append((lum[y, x], u, v))
    pts.sort(); seuil = pts[int(0.08 * len(pts))][0]; choisis = []
    for l, u, v in pts:
        if l > seuil: break
        if all((u - a) ** 2 + (v - b) ** 2 > dsep ** 2 for a, b in choisis): choisis.append((u, v))
        if len(choisis) >= nb: break
    return choisis, float(seuil)


def placer_poules8(cam2, m_, eq_dessin, base, humains_zones, graine=GRAINE):
    rnd = random.Random(graine); P = m_['parc']; kx0 = cam2.kx * E_POULE; shape = (cam2.H, cam2.W)
    occ_bat = [o for o in m_['occulteurs'] if o['nom'] == 'batiment']; occ_autres = [o for o in m_['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')]
    mv = S2.masque_occulteurs(cam2, occ_autres, marge=6) | S2.masque_occulteurs(cam2, occ_bat, marge=48)
    for (kind, u, v, th) in eq_dessin:
        cx, cy = cam2.p(u, v, 0); hw, ht = (26, 28) if kind == 'feed' else (24, 24); mv[max(0, int(cy - ht)):int(cy + 10), max(0, int(cx - hw)):int(cx + hw)] = True
    lib = {}
    def spr(esp, pose, e):
        k = (esp, pose, e)
        if k not in lib: lib[k] = PL.charge(esp, pose, kx0 * e)
        return lib[k]
    ombres, seuil = zones_ombre(base, cam2, P)
    groupes = []                                                                       # (u, v, sigma, n, type, dmin)
    def cote(c, n, typ, dm):                                                            # la grappe se forme d'un côté de l'équipement (pas en anneau) : centre à 1,1 m dans une direction tirée au hasard
        a = rnd.uniform(0, 2 * math.pi); return (c[0] + 1.15 * math.cos(a), c[1] + 0.8 * math.sin(a), 0.48, n, typ, dm)
    for c in m_['feed']:
        groupes.append(cote(c, rnd.randint(7, 10), 'feed', 0.36))
        if rnd.random() < 0.5: groupes.append(cote(c, rnd.randint(3, 4), 'feed', 0.36))
    for c in m_.get('augets', []): groupes.append(cote(c, rnd.randint(5, 7), 'feed', 0.36))
    for c in m_['drink']: groupes.append(cote(c, rnd.randint(4, 6), 'drink', 0.36))
    for (u, v, th) in m_['arks']:
        if v < 31: groupes.append((u + 3.0, v + 0.3, 1.0, rnd.randint(7, 9), 'ombre', 0.4))
    for (u, v) in ombres: groupes.append((u, v, 0.9, rnd.randint(8, 10), 'ombre', 0.4))
    for h in humains_zones: groupes.append((h[0] + 0.5, h[1] + 0.3, 0.9, 5, 'suit', 0.42))
    out = []; rects = []; pos = []
    def tente(u, v, typ, dmin):
        if not PL.zone_ok(P, u, v): return False
        if any((u - a) ** 2 + (v - b) ** 2 < dmin ** 2 for a, b in pos): return False
        r = rnd.random(); esp = 'blanche' if r < 0.45 else ('brune' if r < 0.95 else 'coq')
        if typ in ('feed', 'drink', 'suit'): pose = 2 if rnd.random() < 0.6 else rnd.choice([1, 3, 4])
        elif typ == 'ombre': pose = rnd.choice([1, 1, 3, 4])
        else: pose = 2 if rnd.random() < 0.7 else rnd.choice([1, 3])
        e = rnd.choice(TAILLES); im, (ax, ay) = spr(esp, pose, e); mir = rnd.random() < 0.5
        if mir: ax = im.width - ax
        x, y = cam2.p(u, v, 0); x0, y0 = round(x - ax), round(y - ay); x1, y1 = x0 + im.width, y0 + im.height
        if x0 < 2 or y0 < 2 or x1 >= cam2.W - 2 or y1 >= cam2.H - 2 or mv[y0:y1, x0:x1].any(): return False
        rc = (x0 - 1, y0 - 1, x1 + 1, y1 + 1)
        if any(not (rc[2] < b[0] or rc[0] > b[2] or rc[3] < b[1] or rc[1] > b[3]) for b in rects): return False
        rects.append(rc); pos.append((u, v)); out.append(dict(u=round(u, 2), v=round(v, 2), espece=esp, pose=pose, mir=mir, taille=e, type=typ, bbox=[x0, y0, im.width, im.height])); return True
    for (cu, cv, sg, n, typ, dm) in groupes:
        k = 0; essais = 0
        while k < n and essais < 3000:
            essais += 1
            if tente(rnd.gauss(cu, sg), rnd.gauss(cv, sg), typ, dm): k += 1
    cent = [(g[0], g[1]) for g in groupes]; k = 0; essais = 0
    while k < 14 and essais < 20000:                                                   # solitaires qui picorent : à plus de 4,5 m de tout groupe (zones vides entre les groupes)
        essais += 1; u = rnd.uniform(1, 59); v = rnd.uniform(1, 45)
        if any((u - a) ** 2 + (v - b) ** 2 < 4.5 ** 2 for a, b in cent): continue
        if tente(u, v, 'isolee', 1.5): k += 1
    return out, ombres, seuil


def poser8(im, cam, poules):
    """Colle les poules (profondeur u + v croissante) : taille propre à chaque poule, ombre douce vers le bas-droite, très léger écart de luminosité (plumage)."""
    im = im.convert('RGBA'); kx0 = cam.kx * E_POULE; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); pl = Image.new('RGBA', im.size, (0, 0, 0, 0)); cache = {}; rr = random.Random(7)
    for p in sorted(poules, key=lambda p: p['u'] + p['v']):
        k = (p['espece'], p['pose'], p['taille'])
        if k not in cache: cache[k] = PL.charge(p['espece'], p['pose'], kx0 * p['taille'])
        spr, (ax, ay) = cache[k]
        if p['mir']: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        f = rr.uniform(0.93, 1.07)
        if abs(f - 1) > 0.02:
            a = np.asarray(spr).astype(float); a[..., :3] = np.clip(a[..., :3] * f, 0, 255); spr = Image.fromarray(a.astype(np.uint8), 'RGBA')
        x, y = cam.p(p['u'], p['v'], 0); w = spr.width * 0.5
        ImageDraw.Draw(sh).ellipse([x - w * 0.9 + 1, y - w * 0.22 + 1, x + w * 1.0 + 1, y + w * 0.3 + 2], fill=(0, 0, 0, 95)); pl.alpha_composite(spr, (round(x - ax), round(y - ay)))
    sh = sh.filter(ImageFilter.GaussianBlur(0.9)); al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.45 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); im.alpha_composite(pl); return im


def construire(sortie):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = F7.efface_objet_noir(base)
    rect_rampe = rampe_beton(base, cam2)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    F7.palette_oeufs(base, cam2, 41.0, 46.9, 1.3); F7.palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    zones = [h[2] for h in F7.HUMAINS if h[1] == 'marche']
    poules, ombres, seuil = placer_poules8(cam2, m_, ed, base, zones); im = poser8(base, cam2, poules)
    hum = []
    for (nom, pose, (u, v, z), mir, ret, acc, role) in sorted(F7.HUMAINS, key=lambda h: h[2][0] + h[2][1]):
        hh = HA.pose_humain(im, cam2, u, v, nom, pose, z=z, mir=mir, retouche=ret, accessoire=acc, ombre=1.0); hh['role'] = role; hum.append(hh)
    vl = [dict(x) for x in mj['vehicules_poses']]
    for x in vl:
        if x['nom'] == 'camion_betail': x['v'] = F7.CAMION_V
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(im, F6.ScG(cam2), vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(scene=NOM, poules=poules, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=E_POULE, graine_poules=GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7]], rampe_rect_px=rect_rampe, zones_ombre=ombres, seuil_ombre=seuil,
              points_interet=dict(mangeoires=m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])], abreuvoirs=m_['drink'], abris=[(a[0], a[1]) for a in m_['arks']]))
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v8'); out, M = construire(sortie); print('ok poules', len(M['poules']), 'humains', len(M['humains']), out.size, 'ombres', M['zones_ombre'])
