#!/usr/bin/env python3
"""Interieur cochons v4 : comme int v3 (memes porcs, ouvriers, caillebotis) mais l'extremite sud-est est reconstruite proprement apres la suppression des 2 cadres de portail (audit cochons_v4.md, N1) :
  - bande du rebord (dalle + muret de brique + rive) : recopiee COLONNE PAR COLONNE depuis le rebord sain voisin, le long de l'arete (direction -v, 2:1 exacte) ;
  - sol : clone de beton sain pris le long de u ; mur : clone de brique le long de u ; barriere de tri : seuls les barreaux (fins) sont retires, la face galvanisee est prolongee par clonage le long de u.
Le reste de l'image est identique a v3 (donc a v2) : diff pixel dans diff_porcs_v4.py.
    /root/imggen/venv/bin/python porcs_v5_int_compose.py"""
import json, os, sys, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import porcs_v3_int_compose as PI, porcs_v4_int_compose as P4, scenes_porcs3_int as SI

T3 = PI.T3; NOM = 'ferme_cochons_int_v4'; CADRES = P4.CADRES
BANDE_X = (1050, 1216); EPAIS_BANDE = 24


def classes_gabarit(sc, H, W):
    gab = np.asarray(sc.rendu(avec_sol=True).convert('RGB')).astype(int); R, G, B = gab[..., 0], gab[..., 1], gab[..., 2]; cg = gab.max(2) - gab.min(2); Lg = gab @ np.array([.299, .587, .114])
    cls = np.zeros((H, W), int); cls[(R - B > 45) & (R > 130)] = 1; cls[(R - B > 25) & (R <= 130)] = 2; cls[(cg < 20) & (Lg > 185)] = 3; cls[(cg < 30) & (Lg <= 185) & (Lg > 60)] = 4
    return cls


def reconstruit_coin(vide, sc, mes):
    a = np.asarray(vide.convert('RGBA')).copy(); H, W = a.shape[:2]; rgb = a[..., :3].astype(float); al = a[..., 3] > 200; cls = classes_gabarit(sc, H, W)
    yy, xx = np.mgrid[0:H, 0:W]
    mur_ou_sol = (cls == 1) | (cls == 3); cls = np.where((xx >= 1000) & mur_ou_sol & (yy > 400), np.where(yy <= 0.5 * xx - 5.6, 1, 3), cls)   # frontiere mur/sol mesuree sur le FLUX (y = 0.5 x - 6.6), pas celle du gabarit (decalee de 3-5 px au coin)
    m = Image.new('L', (W, H), 0)
    for p in CADRES: ImageDraw.Draw(m).polygon(p, fill=255)
    for bx in P4.TRACES: ImageDraw.Draw(m).rectangle(bx, fill=255)
    Z = ndi.binary_dilation(np.asarray(m) > 0, iterations=3) & al                                  # zone des cadres (+ traces)
    T = np.zeros((H, W), bool); T[566:604, 1160:1216] = True; Z = Z | (T & al)                       # tirets residuels au pied du mur : zone a recloner aussi
    # --- 1. bande du rebord (rive grise, brique, levre de dalle) : on ne retire que les montants / lisses (fins) et on recopie le rebord sain voisin le long de l'arete (remap par distance a l'arete)
    yb = np.full(W, -1)
    for x in range(W):
        ys = np.nonzero(a[:, x, 3] > 128)[0]
        if len(ys): yb[x] = ys.max()
    g0 = rgb @ np.array([.299, .587, .114]); ch0 = rgb.max(2) - rgb.min(2); dd = yb[None, :] - yy                       # distance verticale a l'arete basse
    xs_ok = (xx >= BANDE_X[0]) & (xx < BANDE_X[1]); B = xs_ok & (dd >= 0) & (dd < EPAIS_BANDE) & Z
    brique = B & (dd >= 3) & (dd <= 17); levre = B & (dd > 17)
    mb = (brique & (ch0 < 34) & (g0 > 105)) | (levre & (np.abs(g0 - ndi.median_filter(g0, size=7)) > 3.0)) | (B & (dd < 3) & (np.abs(g0 - ndi.median_filter(g0, size=7)) > 6))
    for (cx, cy) in ((1064, 690), (1143, 649), (1189, 627)): mb[cy - 6:cy + 6, cx - 7:cx + 7] |= B[cy - 6:cy + 6, cx - 7:cx + 7] & (g0[cy - 6:cy + 6, cx - 7:cx + 7] < 120)   # pieds sombres des cadres
    mb = ndi.binary_dilation(mb, iterations=2) & B; out = rgb.copy(); doneb = np.zeros((H, W), bool); mbd = ndi.binary_dilation(mb, iterations=4)
    for n in [k * sg for k in range(5, 40) for sg in (1, -1)]:                                                           # decalage le long de l'arete : dx = 2n (pente 2:1 exacte)
        dx = 2 * n
        for x in range(BANDE_X[0], BANDE_X[1]):
            xs_ = x - dx
            if xs_ < 0 or xs_ >= W or yb[xs_] < 0: continue
            col = np.nonzero(mb[:, x] & ~doneb[:, x])[0]
            for y in col:
                d = yb[x] - y; ys_ = yb[xs_] - d
                if ys_ < 0 or mbd[ys_, xs_] or a[ys_, xs_, 3] < 200 or not (Z[ys_, xs_] == False): continue
                out[y, x] = rgb[ys_, xs_]; doneb[y, x] = True
    # --- 2. sol / mur / barriere dans la zone, hors bande
    M = Z & ~B; Md = ndi.binary_dilation(Z, iterations=14)
    g = rgb @ np.array([.299, .587, .114]); ch = rgb.max(2) - rgb.min(2)
    thin = (np.abs(g - ndi.median_filter(g, size=9)) > 5) & (ch < 40)
    Mbar = ndi.binary_dilation(thin & (cls == 4) & M, iterations=3) & (cls == 4) & M                  # barriere : seulement les barreaux
    Mbar_all = M & (cls == 4)
    Mfill = (M & (cls != 4)) | Mbar
    gm = ndi.median_filter(g0, size=7)
    Mfill = Mfill | ndi.binary_dilation(T & Z & (((ch0 < 34) & (g0 > 125)) | ((gm - g0) > 16)), iterations=2) & T & Z
    done = np.zeros((H, W), bool); BAR = Mfill & (cls == 4)
    for s_ in [n * sg for n in range(30, 300, 2) for sg in (1, -1)]:                                  # barriere : UN seul decalage pour tout le tronçon (arete haute continue)
        dx, dy = 2 * s_, s_; sm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); sa = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); sc_ = np.roll(np.roll(cls, dy, axis=0), dx, axis=1)
        if BAR.any() and (((~sm) & (sa > 200) & (sc_ == 4))[BAR].mean() > 0.9):
            src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1); BARx = ndi.binary_dilation(BAR, structure=np.ones((3, 3)), iterations=4) & Z & ~B & (cls != 1) & al      # + 4 px : la lisse (arete claire) n'est plus coupee par le bord du masque
            out[BARx] = src[BARx]; done |= BAR; mes['decalage_barriere_px'] = s_; break
    mu = ndi.uniform_filter(g, 7); lisse = (ndi.uniform_filter(g * g, 7) - mu * mu) < 9.0             # source de sol = zone lisse (sans barreau ni arete)
    # mur (brique) : recouvrement glouton par BLOCS : a chaque tour on prend le decalage le long de u (2n, n) dont la source saine couvre le plus de pixels restants -> peu de raccords, joints de mortier continus
    W1 = Mfill & (cls == 1); mes['decalages_mur'] = []; cand = [n * sg for n in range(12, 420, 1) for sg in (-1, 1)]
    xw = np.nonzero(W1.any(axis=0))[0]; cuts = np.quantile(xw, [0, 1 / 3, 2 / 3, 1.0]); cuts[-1] += 1; pris = []
    for k in range(3):                                                                             # 3 bandes verticales, chacune avec SON decalage (>= 20 px d'ecart avec les precedents) : pas de grand motif recopie en un seul bloc
        reste = W1 & ~done & (xx >= cuts[k]) & (xx < cuts[k + 1]); best = None
        if reste.sum() < 20: continue
        for s_ in cand:
            if any(abs(s_ - p) < 20 for p in pris): continue
            dx, dy = 2 * s_, s_; sm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); sa = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); sc_ = np.roll(np.roll(cls, dy, axis=0), dx, axis=1); sx = np.roll(np.roll(xx, dy, axis=0), dx, axis=1)
            ok = reste & ~sm & (sx < 1170) & (sa > 200) & (sc_ == 1); n_ = int(ok.sum())
            if best is None or n_ > best[0]: best = (n_, s_, ok)
        if best is None or best[0] < 10: continue
        n_, s_, ok = best; dx, dy = 2 * s_, s_; src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1); out[ok] = src[ok]; done |= ok; pris.append(s_); mes['decalages_mur'].append([s_, n_, int(reste.sum())])
    reste = W1 & ~done
    for s_ in cand:                                                                                 # ce qui reste : balayage (le moins de pixels possible)
        if not reste.any(): break
        dx, dy = 2 * s_, s_; sm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); sa = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); sc_ = np.roll(np.roll(cls, dy, axis=0), dx, axis=1); sx = np.roll(np.roll(xx, dy, axis=0), dx, axis=1)
        ok = reste & ~sm & (sx < 1170) & (sa > 200) & (sc_ == 1)
        if ok.any(): src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1); out[ok] = src[ok]; done |= ok; reste = reste & ~ok
    for s_ in [n * sg for n in range(18, 420, 3) for sg in (-1, 1)]:
        dx, dy = 2 * s_, s_; sm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); sa = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1); sc_ = np.roll(np.roll(cls, dy, axis=0), dx, axis=1); sl = np.roll(np.roll(lisse, dy, axis=0), dx, axis=1); sx = np.roll(np.roll(xx, dy, axis=0), dx, axis=1)
        ok = Mfill & ~done & ~sm & (sx < 1170) & (sa > 200) & (sc_ == cls) & ((cls != 3) | sl)
        out[ok] = src[ok]; done |= ok
    # le mur clone : gain de luminosite lent (+-3 %) et grain fin, pour que les copies ne soient ni identiques au bit ni trop reconnaissables (annonce dans le registre)
    rng = np.random.default_rng(17); gain = 1 + 0.03 * np.clip(ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 10) * 14, -1, 1); grain = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 0.7) * 2.2
    wm = W1 & done; out[wm] = np.clip(out[wm] * gain[wm][:, None] + grain[wm][:, None], 0, 255)
    # ce qui reste (rien de masque n'a de source de meme classe) : voisinage lisse
    w = (~Md & al).astype(float); est = np.stack([ndi.gaussian_filter(rgb[..., k] * w, 5) for k in range(3)], -1) / np.maximum(ndi.gaussian_filter(w, 5), 1e-3)[..., None]
    r = Mfill & ~done; mes['px_non_clones'] = int(r.sum()); import cv2
    cur = out.clip(0, 255).astype('uint8'); inp = cv2.inpaint(cur, (r | (mb & ~doneb)).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA); out[r | (mb & ~doneb)] = inp[r | (mb & ~doneb)]
    # --- bout de la barriere de tri : coupe nette (verticale) a l'abscisse du bout de la lisse (x = 1092) ; ce qui depasse (face fondue par le clonage) redevient du sol
    pend = Image.new('L', (W, H), 0); ImageDraw.Draw(pend).polygon([(1093, 628), (1116, 640), (1116, 676), (1093, 676)], fill=255); pend = np.asarray(pend) > 0
    cur = out.clip(0, 255); br = ndi.gaussian_filter(cur[..., 2] - cur[..., 0], 1.0); facep = pend & (br > -2.2) & Mfill
    facep = ndi.binary_dilation(facep, iterations=1) & pend & Mfill; mes['px_bout_barriere'] = int(facep.sum())
    inp2 = cv2.inpaint(cur.astype('uint8'), (facep * 255).astype(np.uint8), 6, cv2.INPAINT_TELEA); out[facep] = inp2[facep]
    cap = np.zeros((H, W), bool); cap[642:663, 1091:1093] = True; out[cap] = np.clip(out[cap] + 12, 0, 255); Mfill = Mfill | cap                                    # arete verticale du bout (leger eclat, continue)
    Mall = Mfill | mb | facep
    mk = ndi.gaussian_filter(Mall.astype(float), 0.7)[..., None]; res = a.copy(); res[..., :3] = (rgb * (1 - mk) + out * mk).clip(0, 255).astype('uint8')
    mes['px_coin'] = int(Mall.sum()); return Image.fromarray(res, 'RGBA'), Mall


def composer_v5(sortie=None):
    sc, meta = SI.interieur_porcs3(); cam = sc.cam_int; sortie = sortie or os.path.join(T3, 'int_v4'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True); mes = {}
    raw = Image.open(os.path.join(T3, 'out', f'porcs_v3_int_{P4.SEED}.png')).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    raw = P4.repare_caillebotis_v4(raw, cam); vide = PI.detoure(raw, sc); vide, M = reconstruit_coin(vide, sc, mes)
    vide.save(os.path.join(sortie, NOM + '_sans_vivants.png'), compress_level=3)
    pl = PI.plan_porcs(P4.GRAINE); var = P4.variantes(pl); im = P4.poser_porcs(vide, cam, pl, var, PI.E_PORC)
    im, lo = PI.poser_ouvriers(im, cam, random.Random(P4.GRAINE), pl)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=NOM, seed=P4.SEED, graine_pose=P4.GRAINE, canvas=[cam.W, cam.H], kx=cam.kx, E_porc=PI.E_PORC, retouches=mes,
                   porcs=[dict(u=round(p[0], 2), v=round(p[1], 2), pose=p[2], col=list(p[3]), cap=round(p[4], 2), case=p[6], sprite=var[i][0], miroir=bool(var[i][1]), echelle=var[i][2], bbox=var[i][3]) for i, p in enumerate(pl)],
                   ouvriers=lo, cases=meta['cases']), open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    np.save(os.path.join(sortie, '_meta', 'masque_coin.npy'), M)
    return f, mes


if __name__ == '__main__':
    f, mes = composer_v5(); print(f, mes)
