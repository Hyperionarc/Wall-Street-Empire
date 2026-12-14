#!/usr/bin/env python3
"""Site porcin ext v5 = v3 (base FLUX 201 + sprites) corrigé des REGRESSIONS de v4 relevées par l'audit independant (assets/_apercus/audit/cochons_v4.md) :
  E1 critique : porc brun du trio decapite -> v4 l'avait deplace DANS le masque du batiment (le sprite etait efface la-bas). v5 : le porc reste entier (reduction x0,8 sur le sprite ISOLE, jamais sur l'image),
                les deplacements anti-contact sont refuses s'ils rapprochent un porc du batiment ; verification : aucun porc cache a plus de 3 % par le toit sauf ceux deja caches en v3.
  E2/E3 majeur/mineur : toits de cabine mordus -> `sans_halo` reecrit (ne touche que les 45 % bas du sprite, pres des pneus sombres).
  E4 ombres des porcs reduites avec les porcs ; porcs legerement reaffutes (le sprite est sous-echantillonne x0,8).
  E5 poussiere de detourage : alpha regularise (ouverture + pointes) le long des clotures.   E6 patch de toit : texture de tole TRANSPLANTEE (haute frequence d'une zone saine decalee le long de l'iso).
  E7 tache sur la face du quai : recopie de la face voisine (translation le long de u, meme geometrie).   E8 pixels verts sur la citerne : repeints en metal.
    /root/imggen/venv/bin/python porcs_v5_compose.py"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import porcs_v3_compose as PC, porcs_v4_compose as P4
import porcs_v2_compose as C2, porcs_v2_equip as EQ, scenes_poulets2 as S2
import dossier_porcs_v3 as D, scenes_porcs3 as S3

T3 = PC.T3; GRAINE_FLUX = 201; ECH_PORC = 0.80
V3_META = P4.V3_META; BANDE_CLOTURE = P4.BANDE_CLOTURE; LANTERNEAU = P4.LANTERNEAU; SEUIL_CLOTURE = P4.SEUIL_CLOTURE; BLOB_QUAI = P4.BLOB_QUAI
NOM = 'ferme_cochons_ext_v5'
LUM = np.array([0.299, 0.587, 0.114])


# ------------------------------------------------------------------ E6 : toit
def retire_cloture_toit(im, cam_, meta, mes):
    """Efface la cloture peinte sur le versant arriere (comme v4) puis remet la TEXTURE de tole : basse frequence = moyenne voisine, haute frequence = copie d'une zone saine decalee le long de u ou de v."""
    a = np.asarray(im.convert('RGBA')).copy(); H, W = a.shape[:2]
    bande = Image.new('L', (W, H), 0); ImageDraw.Draw(bande).polygon(BANDE_CLOTURE, fill=255); bande = np.asarray(bande) > 0
    prot = np.zeros((H, W), bool); x0, y0, x1, y1 = LANTERNEAU; prot[y0:y1, x0:x1] = True; prot[352:384, 536:570] = True        # lanterneau + 1er lanterneau (boites claires)
    rgb = a[..., :3].astype(float); g = rgb @ LUM; bg = ndi.median_filter(g, size=9); gris = (rgb.max(axis=2) - rgb.min(axis=2)) < 26
    cand = (np.abs(g - bg) > SEUIL_CLOTURE) & bande & gris & ~prot
    cand = ndi.binary_dilation(cand, iterations=1) & bande & gris & ~prot
    mes['px_cloture_efface'] = int(cand.sum())
    zone = ndi.binary_dilation(cand, iterations=2)                                                                       # tout ce qui est repeint (cloture + 2 px)
    ok = ndi.binary_dilation(bande, iterations=8) & gris & ~ndi.binary_dilation(cand, iterations=2) & ~prot
    low = P4.remplit_norm(a.copy(), zone, ok)[..., :3].astype(float)                                                     # plat + grain (v4)
    # --- texture : haute frequence de la tole saine
    gl = g - ndi.gaussian_filter(g, 2.0); sain = gris & ~ndi.binary_dilation(cand, iterations=4) & ~prot & ~ndi.binary_dilation(prot, iterations=3)
    lf_t = ndi.gaussian_filter(np.where(ok, g, 0), 4) / np.maximum(ndi.gaussian_filter(ok.astype(float), 4), 1e-3)         # luminance basse frequence locale (cible, voisinage sain)
    lf_s = ndi.gaussian_filter(np.where(sain, g, 0), 4) / np.maximum(ndi.gaussian_filter(sain.astype(float), 4), 1e-3)     # idem pour les sources
    ys, xs = np.nonzero(zone); best = None; cands = []
    for kind in ('u', 'v'):
        for n in range(6, 80):
            for sg in (1, -1):
                dx, dy = (2 * n * sg, n * sg) if kind == 'u' else (-2 * n * sg, n * sg)
                sx, sy = xs + dx, ys + dy
                if sx.min() < 0 or sy.min() < 0 or sx.max() >= W or sy.max() >= H: continue
                if sain[sy, sx].mean() < 0.93: continue
                err = float(np.abs(lf_s[sy, sx] - lf_t[ys, xs]).mean())                                     # meme luminance moyenne que la cible
                tex = float(gl[sy, sx].std()); mx = float(np.abs(gl[sy, sx]).max())
                cands.append((kind, n, sg, round(err, 1), round(tex, 1), round(mx, 1)))
                if err > 6: continue                                                                           # source sans objet (boite, vis, bord) et de meme niveau
                sc = -tex + 0.002 * mx                                                                                    # parmi elles, la plus texturee (peu d'objets)
                if best is None or sc < best[0]: best = (sc, dx, dy, err, tex)
    if os.environ.get('DBG'): print(sorted(cands, key=lambda c: c[3])[:15], len(cands))
    if best is None:
        mes['toit_texture'] = 'aucune source saine : plat (v4)'; hp = np.zeros_like(g)
    else:
        _, dx, dy, err, tex = best; mes['toit_texture'] = dict(dx=dx, dy=dy, ecart_lum=round(err, 2), ecart_type=round(tex, 2))
        feat = ndi.binary_dilation(np.abs(g - lf_s) > 14, iterations=2) | ~sain; hp = np.zeros_like(g); hp[ys, xs] = np.where(feat[ys + dy, xs + dx], 0, np.clip(gl[ys + dy, xs + dx], -9, 9))
    mflat = low.copy(); gflat = mflat @ LUM
    # basse frequence propre (sans le grain v4) + haute freq transplantee
    lowclean = P4.remplit_norm(a.copy(), zone, ok, graine=11)[..., :3].astype(float); lowclean = np.stack([ndi.gaussian_filter(lowclean[..., k], 1.2) for k in range(3)], -1)
    out = lowclean + hp[..., None] * 1.25
    m = ndi.gaussian_filter(zone.astype(float), 0.8)[..., None]
    res = a.copy(); res[..., :3] = (rgb * (1 - m) + out * m).clip(0, 255).astype('uint8')
    return Image.fromarray(res, 'RGBA')


# ------------------------------------------------------------------ E7 : quai
def retire_blob_quai(im, mes):
    """Le blob noir est sur la face (ombree) du quai : on la reconstruit par translation le long de u de la face saine voisine (la face est invariante le long de u)."""
    a = np.asarray(im.convert('RGBA')).copy(); H, W = a.shape[:2]; x0, y0, x1, y1 = BLOB_QUAI
    rgb = a[..., :3].astype(float); g = rgb @ LUM; m = np.zeros(g.shape, bool); m[y0:y1, x0:x1] = g[y0:y1, x0:x1] < 70
    m = ndi.binary_dilation(m, iterations=3); mes['px_blob_quai'] = int(m.sum())
    import cv2
    ys, xs = np.nonzero(m); sain = ~ndi.binary_dilation(m, iterations=4); best = None
    est = cv2.inpaint(a[..., :3], (m * 255).astype(np.uint8), 6, cv2.INPAINT_TELEA).astype(float)                     # estimation floue (couleur attendue)
    for n in range(8, 30):
        dx, dy = -2 * n, -n; sx, sy = xs + dx, ys + dy                                                                # vers la gauche le long de u : meme face
        if sx.min() < 0 or sy.min() < 0 or not sain[sy, sx].all(): continue
        err = float(np.abs(rgb[sy, sx] - est[ys, xs]).mean())
        if best is None or err < best[0]: best = (err, dx, dy)
    mes['quai_decalage'] = None if best is None else dict(dx=best[1], dy=best[2], ecart=round(best[0], 1))
    if best is None: return P4.retire_blob_quai(im, mes)
    _, dx, dy = best; res = a.astype(float); mk = ndi.gaussian_filter(m.astype(float), 0.7)[..., None]
    src = np.roll(np.roll(res[..., :3], -dy, axis=0), -dx, axis=1); res[..., :3] = res[..., :3] * (1 - mk) + src * mk
    return Image.fromarray(res.clip(0, 255).astype('uint8'), 'RGBA')


# ------------------------------------------------------------------ E5 : alpha
def nettoie_alpha(im, mes):
    """Poussiere de detourage : composantes isolees, pointes, puis regularisation du bord haut (croute sale au-dessus des clotures) : ouverture 5x5 dans la bande de 12 px sous le bord."""
    a = np.asarray(im.convert('RGBA')).copy(); A = a[..., 3]
    lab, n = ndi.label(A > 0, structure=np.ones((3, 3))); sz = ndi.sum(A > 0, lab, range(1, n + 1)); gros = 1 + int(np.argmax(sz))
    iso = (A > 0) & (lab != gros)
    m = A > 128; op = ndi.binary_opening(m, structure=np.ones((2, 2))); rm = iso | (m & ~op)
    cur = m & ~rm
    for _ in range(3):
        nb = ndi.convolve(cur.astype(int), np.ones((3, 3), int), mode='constant') - cur.astype(int); sp = cur & (nb <= 4); rm = rm | sp; cur = cur & ~sp
    # bord haut (iso 2:1 du losange) : on retire les bosses de moins de 6 px de large dans les 12 px sous le bord, hors zones deja saines
    big = ndi.binary_opening(cur, structure=np.ones((6, 6))); big = ndi.binary_closing(big, structure=np.ones((3, 3)))
    d = ndi.distance_transform_edt(cur); bande = cur & (d <= 12)
    rm2 = bande & ~big & ~ndi.binary_dilation(rm, iterations=0)
    # on ne coupe que les parties du bord situees au nord (y < 0.7*H) : haut-gauche et haut-droit
    H, W = A.shape; nord = np.zeros_like(cur); nord[:int(0.65 * H)] = True; rm2 &= nord
    # les sprites (pieds) et clotures qui touchent le bord : on ne retire que les petits fragments (composantes < 60 px)
    lab2, n2 = ndi.label(rm2, structure=np.ones((3, 3))); sz2 = ndi.sum(rm2, lab2, range(1, n2 + 1)); petit = np.isin(lab2, 1 + np.nonzero(sz2 < 90)[0]) if n2 else rm2
    rm = rm | (rm2 & petit)
    # bord haut-gauche : la croute de terre au-dessus de la cloture est decoupee selon la droite iso du bord (y + 0,5 x = k, comme le bord haut-droit qui est rectiligne) ; k = 75e percentile du bord mesure
    xs = np.arange(300, 545); top = np.array([np.argmax(A[:, x] > 128) if (A[:, x] > 128).any() else 10 ** 4 for x in xs]); kk = float(np.percentile((top + 0.5 * xs)[top < 10 ** 4], 75))
    yy, xx = np.mgrid[0:A.shape[0], 0:A.shape[1]]; coupe = (yy + 0.5 * xx < kk - 0.5) & (xx >= 290) & (xx < 548) & (A > 0) & ((a[..., 0].astype(int) - a[..., 2].astype(int)) > 10); rm = rm | coupe        # terre/clôture seulement (la tôle grise du bâtiment est conservée); mes['bord_haut_gauche_k'] = round(kk, 1)
    mes['px_alpha_retires'] = int(rm.sum()); A[rm] = 0
    return Image.fromarray(a, 'RGBA')


# ------------------------------------------------------------------ E2/E3 : vehicules
def sans_halo(spr):
    """Retire l'arc clair (halo de detourage FLUX) autour des roues sans toucher aux toits : seuls sont retires les pixels clairs peu satures, a moins de 10 px du bord,
    dont le fond transparent le plus proche est en BAS ou a DROITE (le halo entoure le pneu par le bas et la droite ; le toit des cabines n'est expose qu'en haut/gauche), a proximite d'un pneu sombre."""
    a = np.asarray(spr.convert('RGBA')).copy(); A = a[..., 3] > 0; rgb = a[..., :3].astype(float); L = rgb @ LUM; ch = rgb.max(axis=2) - rgb.min(axis=2)
    H, W = A.shape; sc = max(1.0, W / 943.0)
    d, (iy, ix) = ndi.distance_transform_edt(A, return_indices=True)
    yy, xx = np.mgrid[0:H, 0:W]; vy = (iy - yy).astype(float); vx = (ix - xx).astype(float); nrm = np.maximum(np.hypot(vx, vy), 1e-6)
    bas_droite = (vx + vy) / nrm > 0.35                                                             # le fond le plus proche est vers le bas et/ou la droite
    sombre = ndi.binary_opening((L < 55) & A, structure=np.ones((int(14 * sc), int(14 * sc))))                     # pneus seulement (les bandes noires de la caisse sont trop fines)
    pres = ndi.binary_dilation(sombre, structure=np.ones((int(30 * sc), int(30 * sc))))
    ring = A & (d < 10 * sc) & bas_droite & pres & (ch < 18) & (L > 95) & ~sombre
    ring = ndi.binary_dilation(ring, iterations=2) & A & bas_droite & (ch < 22) & (L > 90) & (d < 12 * sc) & ~sombre
    a[..., 3][ring] = 0; return Image.fromarray(a, 'RGBA')


def ferme_trous_citerne(spr):
    """E8 : le sprite de la citerne a des trous transparents entre la rambarde et le haut de la cuve (l'herbe se voit au travers = pixels verts). On les comble (fermeture de l'alpha, zone du trou d'homme) avec le metal voisin."""
    import cv2
    a = np.asarray(spr.convert('RGBA')).copy(); A = a[..., 3] > 128; box = np.zeros_like(A); box[40:130, 560:720] = True
    fill = ndi.binary_closing(A, structure=np.ones((19, 19))) & ~A & box
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), (fill * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
    a[..., :3][fill] = rgb[fill]; a[..., 3][fill] = 255
    return Image.fromarray(a, 'RGBA')


# ------------------------------------------------------------------ porcs
def masque_porc(p):
    im, (ax, ay) = C2.sprite_porc(p['pose'], p['mir'], p['ech'], C2.ROBES[p['robe']]); return np.asarray(im.getchannel('A')) > 90, round(p['x'] - ax), round(p['y'] - ay)


def ecarte(pigs, cam_, M, mes, marge=3, portee=70):
    """v5 : (1) tout porc coupe par le masque du batiment (v3 : jusqu'a 33 %, coupure rectiligne sur la terre, 12 px avant le toit) est RELOGE hors masque ;
    (2) toute paire en contact (silhouettes dilatees de `marge` px) est separee. Recherche en grille (+-`portee` px), le plus petit deplacement valide ; les sprites ne sont JAMAIS modifies (echelle sur le sprite isole)."""
    H, W = M['parc'].shape; parc = ndi.binary_erosion(M['parc'], iterations=4); EQs = EQ.sprites()
    eq = json.load(open(V3_META))['equipements']; obst = np.zeros((H, W), bool)
    for e in eq:
        im, (ax, ay) = EQs[e['nom']]; x0, y0 = round(e['x'] - ax), round(e['y'] - ay); al = np.asarray(im.getchannel('A')) > 40
        yc0, xc0 = max(0, y0), max(0, x0); yc1, xc1 = min(H, y0 + im.height), min(W, x0 + im.width); obst[yc0:yc1, xc0:xc1] |= al[yc0 - y0:yc1 - y0, xc0 - x0:xc1 - x0]
    obst = ndi.binary_dilation(obst | M['fixes'], iterations=3)
    def plein(p):
        m, x0, y0 = masque_porc(p); full = np.zeros((H, W), bool); yc0, xc0 = max(0, y0), max(0, x0); yc1, xc1 = min(H, y0 + m.shape[0]), min(W, x0 + m.shape[1])
        full[yc0:yc1, xc0:xc1] = m[yc0 - y0:yc1 - y0, xc0 - x0:xc1 - x0]; return full
    cacheb = lambda p: int((plein(p) & M['bat']).sum())
    def touche(p, q):
        if abs(p['x'] - q['x']) > 70 or abs(p['y'] - q['y']) > 40: return False
        a = ndi.binary_dilation(plein(p), iterations=marge); return bool((a & plein(q)).any())
    offs = sorted(((dx, dy) for dx in range(-portee, portee + 1, 2) for dy in range(-portee // 2, portee // 2 + 1, 2)), key=lambda t: t[0] ** 2 + 4 * t[1] ** 2)
    def valide(t, who):
        if not (0 <= t['x'] < W and 0 <= t['y'] < H) or not parc[t['y'], t['x']] or obst[t['y'], t['x']]: return False
        mm = plein(t)
        if (mm & obst).any() or (mm & M['bat']).any() or (mm & ~M['parc'] & ~M['bat']).sum() > 3: return False
        return not any(o is not who and touche(t, o) for o in pigs)
    nb = 0; echecs = []
    for tour in range(3):
        for p in pigs:
            if cacheb(p) == 0 and not any(touche(p, q) for q in pigs if q is not p): continue
            for (dx, dy) in offs:
                t = dict(p); t['x'] = p['x'] + dx; t['y'] = p['y'] + dy
                if valide(t, p): p['x'], p['y'] = t['x'], t['y']; nb += 1; break
    for p in pigs:
        sx = (p['x'] - cam_.ox) / cam_.kx; sy = (p['y'] - cam_.oy) / cam_.ky; p['u'] = round((sy + sx) / 2, 2); p['v'] = round((sy - sx) / 2, 2)
        m, x0, y0 = masque_porc(p); p['bbox'] = [x0, y0, m.shape[1], m.shape[0]]; p['cache'] = round(cacheb(p) / max(1, int(m.sum())), 3)
    mes['porcs_deplaces'] = nb; mes['paires_en_contact_restantes'] = sum(1 for i, p in enumerate(pigs) for q in pigs[i + 1:] if touche(p, q))
    mes['porcs_encore_caches_par_le_toit'] = sum(1 for p in pigs if p['cache'] > 0)
    return pigs


def affute(im, mult=0.9):
    """Leger reaffutage des sprites reduits (LANCZOS x0,8) : masque flou sur les couleurs seulement."""
    a = np.asarray(im.convert('RGBA')).copy(); rgb = Image.fromarray(a[..., :3]).filter(ImageFilter.UnsharpMask(radius=0.9, percent=int(70 * mult), threshold=2)); a[..., :3] = np.asarray(rgb); return Image.fromarray(a, 'RGBA')


_sprite_porc_orig = C2.sprite_porc


def sprite_porc_net(pose, mir, ech, col=None):
    im, anc = _sprite_porc_orig(pose, mir, ech, col); return affute(im), anc


def poser_parc(im, cam_, M, pigs, eq):
    """= PC.poser_parc, mais l'ombre des porcs est reduite avec eux (decalages x0,8, ellipse plus serree et plus pres des pieds) ; la couche animaux est identique en methode."""
    im = im.convert('RGBA'); base = np.asarray(im).copy(); EQs = EQ.sprites()
    items = [('eq', e['y'], e) for e in eq] + [('pig', p['y'], p) for p in pigs]
    ombres = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ombres)
    for kind, _y, e in items:
        if kind == 'pig':
            imp, _a = C2.sprite_porc(e['pose'], e['mir'], e['ech'], C2.ROBES[e['robe']]); w = imp.width * 0.40
            dr.ellipse([e['x'] - w * 0.85 + 2.0, e['y'] - w * 0.26 + 0.8, e['x'] + w * 0.95 + 2.0, e['y'] + w * 0.22 + 2.2], fill=150 if e['pose'] != 4 else 165)
        else:
            imp, _a = EQs[e['nom']]; w = imp.width * 0.5
            dr.polygon([(e['x'] - w * 0.8, e['y'] + 1), (e['x'] + w * 0.9, e['y'] + 1 + w * 0.45), (e['x'] + w * 1.0 + 6, e['y'] + w * 0.5 + 5), (e['x'] - w * 0.6 + 6, e['y'] + 6)], fill=90)
    sh = np.asarray(ombres.filter(ImageFilter.GaussianBlur(1.1))).astype(float) / 255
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


def composer_v5(sortie=None):
    sc, meta = S3.exterieur_porcs3(); cam_ = sc.cam; mes = {}
    base_png = os.path.join(T3, 'base', f'{PC.NOM}_base_{GRAINE_FLUX}.png')
    bim = PC.retire_parasites(Image.open(base_png).convert('RGBA'), GRAINE_FLUX, cam_)       # identique a v3
    bim = retire_cloture_toit(bim, cam_, meta, mes); bim = retire_blob_quai(bim, mes); bim = nettoie_alpha(bim, mes)
    M = PC.masques(cam_, meta); C2.E_PORC = 2.0 * ECH_PORC; C2.sprite_porc = sprite_porc_net
    v3 = json.load(open(V3_META)); pigs = [dict(p) for p in v3['porcs']]
    pigs = ecarte(pigs, cam_, M, mes)
    im, couche_p, couche_e = poser_parc(bim, cam_, M, pigs, v3['equipements'])
    items = []
    def add(nom_spr, u, v, cap, fk, **kw):
        spr = PC.sprite_vehicule(nom_spr)
        if nom_spr not in PC.OUVRIER_SPR: spr = (sans_halo(spr[0]), spr[1])
        if nom_spr == 'camion_citerne': spr = (ferme_trous_citerne(spr[0]), spr[1])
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
    sortie = sortie or os.path.join(T3, 'v5'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    mb = dict(v3); mb.update(scene=NOM, E_porc=C2.E_PORC, porcs=pigs, retouches=mes,
                              sprites=[{k: v for k, v in it.items() if k in ('nom', 'u', 'v', 'cap', 'facteur', 'z', 'bbox')} for it in items])
    couche_p.save(os.path.join(sortie, '_meta', 'couche_animaux.png')); couche_e.save(os.path.join(sortie, '_meta', 'couche_equipements.png'))
    ab = json.load(open(os.path.join(T3, 'base', 'ancres.json'))); json.dump({NOM + '.png': ab[f'{PC.NOM}_base_{GRAINE_FLUX}.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    bim.save(os.path.join(sortie, '_meta', 'sans_vivants.png')); mb['base'] = os.path.relpath(os.path.join(sortie, '_meta', 'sans_vivants.png'), PC.RACINE)
    json.dump(mb, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1)
    return f, pigs, mes


if __name__ == '__main__':
    f, pigs, mes = composer_v5(); print(f, len(pigs), 'porcs', mes)
