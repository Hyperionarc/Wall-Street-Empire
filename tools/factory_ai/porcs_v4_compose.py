#!/usr/bin/env python3
"""Site porcin ext v4 = v3 + retouches CIBLEES issues de l'audit independant (assets/_apercus/audit/cochons_v3.md), sans FLUX :
  E1 (majeur) cloture filaire peinte par FLUX sur le versant arriere du toit -> effacee (le batiment la cache : ordre de profondeur correct) ;
  E2 blob noir sur la face du quai -> repeint avec le beton voisin ; E3 halos blancs sous les roues -> retires des sprites vehicules ;
  E4 poussiere de detourage (pixels isoles, pointes d'1 px) -> nettoyee sur l'alpha ; E5 porcs en contact -> ecartes ; E6 porcs ~1,4x trop gros -> echelle x0,8.
Les positions, poses, robes et nombre des porcs sont repris de v3 (meta JSON) : rien d'autre ne change (prouve par diff pixel : voir diff_v4.py).
    /root/imggen/venv/bin/python porcs_v4_compose.py composer"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import porcs_v3_compose as PC
import porcs_v2_compose as C2, porcs_v2_equip as EQ, scenes_poulets2 as S2
import dossier_porcs_v3 as D, scenes_porcs3 as S3

T3 = PC.T3; GRAINE_FLUX = 201; ECH_PORC = 0.80           # E_PORC 2.0 -> 1.6 (porc ~ 1,12x la taille reelle au lieu de 1,4x)
V3_META = os.path.join(PC.RACINE, 'assets', 'phase2_hd_cloud', 'pilote', '_meta', 'ferme_cochons_ext_v3.json')
# bande de la cloture peinte sur le toit (px de l'image finale) : parallelogramme le long de l'iso 2:1
BANDE_CLOTURE = [(578, 361), (667, 404), (667, 421), (578, 379)]; LANTERNEAU = (608, 389, 628, 410); SEUIL_CLOTURE = 13
BLOB_QUAI = (512, 500, 538, 522)                        # bbox du blob noir sur la face du quai


def remplit_norm(a, mask, ok, sigma=3.5, graine=11):
    """Remplit `mask` avec la moyenne gaussienne des pixels sains (`ok`) voisins + grain de meme ecart-type (convolution normalisee)."""
    rgb = a[..., :3].astype(float); w = ok.astype(float)
    num = np.stack([ndi.gaussian_filter(rgb[..., k] * w, sigma) for k in range(3)], -1); den = ndi.gaussian_filter(w, sigma)[..., None]
    fill = num / np.maximum(den, 1e-3); g = rgb @ np.array([0.299, 0.587, 0.114]); gs = ndi.gaussian_filter(g * w, sigma) / np.maximum(ndi.gaussian_filter(w, sigma), 1e-3)
    res = (g - gs)[ok]; sd = float(res.std()) if res.size else 4.0
    rng = np.random.default_rng(graine); n = ndi.gaussian_filter(rng.normal(0, 1, g.shape), 0.9); n = n / max(n.std(), 1e-6) * sd * 0.6
    out = fill + n[..., None]; a[..., :3][mask] = out.clip(0, 255).astype('uint8')[mask]
    return a


def retire_cloture_toit(im, cam_, meta, mes):
    a = np.asarray(im.convert('RGBA')).copy(); H, W = a.shape[:2]
    occ = {o['nom']: o for o in meta['occulteurs']}
    toit = S2.masque_occulteurs(cam_, [occ['batiment']], marge=0)
    bande = Image.new('L', (W, H), 0); ImageDraw.Draw(bande).polygon(BANDE_CLOTURE, fill=255); bande = np.asarray(bande) > 0
    prot = np.zeros((H, W), bool); x0, y0, x1, y1 = LANTERNEAU; prot[y0:y1, x0:x1] = True                       # le lanterneau (boite claire) est conserve
    g = a[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114]); bg = ndi.median_filter(g, size=9)
    rgb = a[..., :3].astype(float); gris = (rgb.max(axis=2) - rgb.min(axis=2)) < 26                                     # tole grise (la terre brune et la brique ne sont pas touchees)
    cand = (np.abs(g - bg) > SEUIL_CLOTURE) & bande & gris & ~prot
    cand = ndi.binary_dilation(cand, iterations=1) & bande & gris & ~prot
    mes['px_cloture_efface'] = int(cand.sum())
    ok = ndi.binary_dilation(bande, iterations=8) & gris & ~ndi.binary_dilation(cand, iterations=2) & ~prot
    return Image.fromarray(remplit_norm(a, cand, ok), 'RGBA')


def retire_blob_quai(im, mes):
    import cv2
    a = np.asarray(im.convert('RGBA')).copy(); x0, y0, x1, y1 = BLOB_QUAI
    g = a[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114]); m = np.zeros(g.shape, bool); m[y0:y1, x0:x1] = g[y0:y1, x0:x1] < 52
    m = ndi.binary_dilation(m, iterations=2)
    mes['px_blob_quai'] = int(m.sum())
    rgb = cv2.inpaint(a[..., :3], (m * 255).astype(np.uint8), 6, cv2.INPAINT_TELEA)
    ring = ndi.binary_dilation(m, iterations=10) & ~ndi.binary_dilation(m, iterations=3); sd = float(g[ring].std()) if ring.any() else 6.0
    rng = np.random.default_rng(5); n = ndi.gaussian_filter(rng.normal(0, 1, g.shape), 0.8) * sd * 0.7
    out = rgb.astype(float) + n[..., None] * m[..., None]; a[..., :3][m] = out.clip(0, 255).astype('uint8')[m]
    return Image.fromarray(a, 'RGBA')


def nettoie_alpha(im, mes):
    a = np.asarray(im.convert('RGBA')).copy(); A = a[..., 3]
    lab, n = ndi.label(A > 0, structure=np.ones((3, 3))); sz = ndi.sum(A > 0, lab, range(1, n + 1)); gros = 1 + int(np.argmax(sz))
    iso = (A > 0) & (lab != gros)
    m = A > 128; op = ndi.binary_opening(m, structure=np.ones((2, 2))); pointes = m & ~op
    pointes = pointes & ~ndi.binary_dilation(op, structure=np.ones((3, 3)), iterations=0)    # (rien : les pointes sont les pixels hors ouverture)
    rm = iso | (m & ~op)
    cur = m & ~rm                                                                           # pointes restantes : pixels ayant <= 3 voisins opaques (sur 8), 2 passes
    for _ in range(2):
        nb = ndi.convolve(cur.astype(int), np.ones((3, 3), int), mode='constant') - cur.astype(int); sp = cur & (nb <= 3); rm = rm | sp; cur = cur & ~sp
    mes['px_alpha_retires'] = int(rm.sum()); A[rm] = 0
    return Image.fromarray(a, 'RGBA')


def sans_halo(spr):
    """Retire l'arc clair (halo de detourage) sous les roues : pixels clairs peu satures, proches du bord, situes sous un pneu sombre."""
    a = np.asarray(spr.convert('RGBA')).copy(); A = a[..., 3] > 0; rgb = a[..., :3].astype(float); L = rgb @ np.array([0.299, 0.587, 0.114]); ch = rgb.max(axis=2) - rgb.min(axis=2)
    d = ndi.distance_transform_edt(A); sc = max(1.0, spr.width / 943.0)
    sombre = (L < 55) & A
    sous = ndi.binary_dilation(sombre, structure=np.ones((int(70 * sc), 1)), origin=(-int(35 * sc), 0)) | False         # sombre au-dessus : decalage vers le bas
    sous = np.roll(ndi.binary_dilation(sombre, structure=np.ones((int(60 * sc), int(40 * sc)))), int(25 * sc), axis=0)
    ring = A & (d < 30 * sc) & (L > 105) & (ch < 40) & sous & ~sombre
    ring = ndi.binary_opening(ring, structure=np.ones((2, 2))) | (ring & ndi.binary_dilation(ndi.binary_opening(ring, structure=np.ones((2, 2))), iterations=3))
    ring = ndi.binary_dilation(ring, iterations=2) & A & (d < 36 * sc) & (L > 90) & (ch < 45) & ~sombre
    a[..., 3][ring] = 0
    return Image.fromarray(a, 'RGBA')


def composer_v4(sortie=None):
    sc, meta = S3.exterieur_porcs3(); cam_ = sc.cam; mes = {}
    base_png = os.path.join(T3, 'base', f'{PC.NOM}_base_{GRAINE_FLUX}.png')
    bim = PC.retire_parasites(Image.open(base_png).convert('RGBA'), GRAINE_FLUX, cam_)       # identique a v3
    bim = retire_cloture_toit(bim, cam_, meta, mes); bim = retire_blob_quai(bim, mes); bim = nettoie_alpha(bim, mes)
    M = PC.masques(cam_, meta); C2.E_PORC = 2.0 * ECH_PORC
    v3 = json.load(open(V3_META)); pigs = [dict(p) for p in v3['porcs']]; eq = v3['equipements']
    pigs = ecarte(pigs, cam_, M, mes)
    im, couche_p, couche_e = PC.poser_parc(bim, cam_, M, pigs, eq)
    # --- logistique (identique v3, sprites nettoyes du halo)
    items = []; manquants = []
    def add(nom_spr, u, v, cap, fk, **kw):
        spr = PC.sprite_vehicule(nom_spr)
        if nom_spr not in PC.OUVRIER_SPR: spr = (sans_halo(spr[0]), spr[1])
        items.append(dict(nom=nom_spr, u=u, v=v, cap=cap, facteur=PC.FACT[fk], spr=spr, **kw))
    for (nom, u, v, cap, f) in D.VEHICULES:
        if nom == 'tracteur_tonne': PC.combo_tracteur_tonne(); add('tracteur_tonne', u, v, cap, 'tracteur_tonne')
        else: add(nom, u, v, cap, nom)
    for (nom, u, v, cap) in D.VOITURES: add(nom, u, v, cap, 'voiture')
    for (nom, u, v) in D.BACS: add(nom, u, v, 'v', 'bac_equarrissage')
    for (nom, u, v, z, role) in D.OUVRIERS: add(nom, u, v, 'v', 'ouvrier', z=z, ordre=u + v + 0.5)
    vc = [x for x in D.VEHICULES if x[0] == 'camion_citerne'][0]; sl = D.SILOS[-1]
    im = PC.tuyau_souple(im, cam_, (vc[1] - 0.6, vc[2] - 4.4, 1.3), (sl[1] + 1.1, sl[2] + 1.8, 0.9))
    im, items = PC.poser_sprites(im, cam_, items)
    sortie = sortie or os.path.join(T3, 'v4'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    f = os.path.join(sortie, 'ferme_cochons_ext_v4.png'); im.save(f, compress_level=3)
    mb = dict(v3); mb.update(scene='ferme_cochons_ext_v4', E_porc=C2.E_PORC, porcs=pigs, retouches=mes,
                              sprites=[{k: v for k, v in it.items() if k in ('nom', 'u', 'v', 'cap', 'facteur', 'z', 'bbox')} for it in items])
    json.dump(mb, open(os.path.join(sortie, '_meta', 'ferme_cochons_ext_v4.json'), 'w'), indent=1)
    couche_p.save(os.path.join(sortie, '_meta', 'couche_animaux.png')); couche_e.save(os.path.join(sortie, '_meta', 'couche_equipements.png'))
    ab = json.load(open(os.path.join(T3, 'base', 'ancres.json'))); json.dump({'ferme_cochons_ext_v4.png': ab[f'{PC.NOM}_base_{GRAINE_FLUX}.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    bim.save(os.path.join(sortie, '_meta', 'sans_vivants.png')); mb['base'] = os.path.relpath(os.path.join(sortie, '_meta', 'sans_vivants.png'), PC.RACINE)
    json.dump(mb, open(os.path.join(sortie, '_meta', 'ferme_cochons_ext_v4.json'), 'w'), indent=1)
    return f, pigs, mes


def masque_porc(p):
    im, (ax, ay) = C2.sprite_porc(p['pose'], p['mir'], p['ech'], C2.ROBES[p['robe']]); return np.asarray(im.getchannel('A')) > 90, round(p['x'] - ax), round(p['y'] - ay)


def ecarte(pigs, cam_, M, mes, marge=3):
    """Pousse a l'ecart les porcs dont les silhouettes (dilatees de `marge` px) se touchent : petit deplacement radial, reste dans le parc, hors equipements."""
    H, W = M['parc'].shape; parc = ndi.binary_erosion(M['parc'], iterations=4); EQs = EQ.sprites()
    eq = json.load(open(V3_META))['equipements']; obst = np.zeros((H, W), bool)
    for e in eq:
        im, (ax, ay) = EQs[e['nom']]; x0, y0 = round(e['x'] - ax), round(e['y'] - ay); al = np.asarray(im.getchannel('A')) > 40
        yc0, xc0 = max(0, y0), max(0, x0); yc1, xc1 = min(H, y0 + im.height), min(W, x0 + im.width); obst[yc0:yc1, xc0:xc1] |= al[yc0 - y0:yc1 - y0, xc0 - x0:xc1 - x0]
    obst = ndi.binary_dilation(obst | M['fixes'], iterations=3)
    def plein(p):
        m, x0, y0 = masque_porc(p); full = np.zeros((H, W), bool); yc0, xc0 = max(0, y0), max(0, x0); yc1, xc1 = min(H, y0 + m.shape[0]), min(W, x0 + m.shape[1])
        full[yc0:yc1, xc0:xc1] = m[yc0 - y0:yc1 - y0, xc0 - x0:xc1 - x0]; return full
    def touche(p, q):
        if abs(p['x'] - q['x']) > 70 or abs(p['y'] - q['y']) > 40: return False
        a = ndi.binary_dilation(plein(p), iterations=marge); return bool((a & plein(q)).any())
    nb = 0
    for _ in range(14):
        bouge = False
        for i, p in enumerate(pigs):
            for j, q in enumerate(pigs):
                if j <= i or not touche(p, q): continue
                dx, dy = q['x'] - p['x'], q['y'] - p['y']; n = math.hypot(dx, dy) or 1.0; ux, uy = dx / n, dy / n
                for k, who in ((1, q), (1, p)):                                              # on tente de deplacer q puis p, de 2 px par pas, jusqu'a 14 px
                    sgn = 1 if who is q else -1; ok = False
                    for step in range(2, 16, 2):
                        t = dict(who); t['x'] = int(round(who['x'] + sgn * ux * step)); t['y'] = int(round(who['y'] + sgn * uy * step * 0.8))
                        if not parc[t['y'], t['x']] or obst[t['y'], t['x']]: continue
                        mm = plein(t)
                        if (mm & obst).any() or (mm & ~M['parc'] & ~M['bat']).sum() > 3: continue
                        if any(o is not who and touche(t, o) for o in pigs): continue
                        who['x'], who['y'] = t['x'], t['y']; ok = True; nb += 1; bouge = True; break
                    if ok: break
        if not bouge: break
    for p in pigs:
        sx = (p['x'] - cam_.ox) / cam_.kx; sy = (p['y'] - cam_.oy) / cam_.ky; p['u'] = round((sy + sx) / 2, 2); p['v'] = round((sy - sx) / 2, 2)
        m, x0, y0 = masque_porc(p); p['bbox'] = [x0, y0, m.shape[1], m.shape[0]]
    mes['porcs_deplaces'] = nb; mes['paires_en_contact_restantes'] = sum(1 for i, p in enumerate(pigs) for q in pigs[i + 1:] if touche(p, q))
    return pigs


if __name__ == '__main__':
    f, pigs, mes = composer_v4(); print(f, len(pigs), 'porcs', mes)
