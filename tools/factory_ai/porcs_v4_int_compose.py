#!/usr/bin/env python3
"""Interieur cochons v3 = v2 + retouches CIBLEES de l'audit independant (assets/_apercus/audit/cochons_v3.md), sans FLUX :
  I1 les 2 cadres de portail peints par FLUX a l'ouverture du quai sont effaces (mur de brique, dalle, barriere de tri et muret reconstitues par clonage le long de u, guide par le gabarit) ;
  I2 les paires de porcs identiques sont diversifiees (sprite different de la meme famille de cap, echelle +-7 %, jamais poses_u_3 / poses_v_3) ;
  I6 les 3 caillebotis clones varient (sources differentes + leger jitter de luminosite).
Positions, nombre de porcs (24), ouvriers et le reste de l'image : identiques a v2 (prouve par diff_porcs_v4.py int).
    /root/imggen/venv/bin/python porcs_v4_int_compose.py"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import porcs_v3_int_compose as PI, porcs_lib as PL, scenes_porcs3_int as SI

T3 = PI.T3; NOM = 'ferme_cochons_int_v3'; SEED = 401; GRAINE = 3
CAIL_SRC = {0: 5, 1: 3, 2: 6}; CAIL_GAIN = {0: 1.03, 1: 0.97, 2: 1.0}       # case a reparer <- case saine (decalage en cases de 5 m) ; gain de luminosite
# polygones (px de l'image 1280x800) des 2 cadres de portail + 2 petites traces residuelles
CADRES = [[(1130.0, 556.7), (1146.7, 551.3), (1198.3, 523.3), (1200.0, 630.0), (1190.0, 634.0), (1150.0, 655.0), (1140.0, 652.3), (1132.7, 603.3)],
          [(1055.0, 601.7), (1108.3, 579.3), (1111.7, 675.0), (1068.3, 698.3), (1054.0, 664.3)]]
TRACES = [(1168, 576, 1206, 602), (1076, 634, 1106, 658)]
LIGNE_MURET = (603.0, 1218.0)                                              # y = 603 - 0.5 (x - 1218) : arete avant du sol


def repare_caillebotis_v4(raw, cam):
    """Comme v2 (cases 0-2 peintes en eau par le modele) mais chaque case copie une case saine DIFFERENTE, avec un leger gain de luminosite."""
    a = np.asarray(raw.convert('RGB')).astype(float); H, W = a.shape[:2]; out = a.copy()
    for k, s in CAIL_SRC.items():
        u0, u1 = k * SI.PEN_W + 0.1, (k + 1) * SI.PEN_W - 0.1; dec = (s - k) * SI.PEN_W
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([cam.p(u, v, 0) for (u, v) in ((u0, SI.W - 2.5), (u1, SI.W - 2.5), (u1, SI.W - 0.3), (u0, SI.W - 0.3))], fill=255)
        mk = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
        dx, dy = int(round(dec * cam.kx)), int(round(dec * cam.ky))
        src = np.roll(np.roll(a, -dy, axis=0), -dx, axis=1) * CAIL_GAIN[k]
        out = out * (1 - mk) + src * mk
    return Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGB')


def efface_portails(vide, sc, mes):
    """Retire les 2 cadres : masque = polygones ; remplissage par clonage de pixels de MEME classe (gabarit : mur, muret, sol, barriere) pris le long de u (pas de 3 px, 2:1 exact), sources hors cadres."""
    a = np.asarray(vide.convert('RGBA')).copy(); H, W = a.shape[:2]; rgb = a[..., :3].astype(float)
    gab = np.asarray(sc.rendu(avec_sol=True).convert('RGB')).astype(int); R, G, B = gab[..., 0], gab[..., 1], gab[..., 2]; cg = gab.max(2) - gab.min(2); Lg = gab @ np.array([.299, .587, .114])
    cls = np.zeros((H, W), int); cls[(R - B > 45) & (R > 130)] = 1; cls[(R - B > 25) & (R <= 130)] = 2; cls[(cg < 20) & (Lg > 185)] = 3; cls[(cg < 30) & (Lg <= 185) & (Lg > 60)] = 4
    m = Image.new('L', (W, H), 0)
    for p in CADRES: ImageDraw.Draw(m).polygon(p, fill=255)
    for bx in TRACES: ImageDraw.Draw(m).rectangle(bx, fill=255)
    M = ndi.binary_dilation(np.asarray(m) > 0, iterations=2) & (a[..., 3] > 0); Md = ndi.binary_dilation(M, iterations=4)
    yy, xx = np.mgrid[0:H, 0:W]; KERB = (yy > LIGNE_MURET[0] - 0.5 * (xx - LIGNE_MURET[1]) - 6) & M
    out = rgb.copy(); done = np.zeros((H, W), bool)
    for s_ in [n * sg for n in range(30, 400, 2) for sg in (-1, 1)]:                                  # rebord : UN seul decalage pour toute la bande (pas de rayures)
        dx, dy = 2 * s_, s_; srcm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); srca = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
        if ((~srcm) & (srca > 200))[KERB].mean() > 0.97: out[KERB] = src[KERB]; done |= KERB; break
    order = [n * sg for n in range(18, 400, 3) for sg in (-1, 1)]
    for relax in (False, True):
        for s_ in order:
            dx, dy = 2 * s_, s_; srcm = np.roll(np.roll(Md, dy, axis=0), dx, axis=1); srca = np.roll(np.roll(a[..., 3], dy, axis=0), dx, axis=1); src = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1); srcc = np.roll(np.roll(cls, dy, axis=0), dx, axis=1)
            ok = M & ~done & ~srcm & (srca > 200) & ((srcc == cls) if not relax else ((srcc > 0) == (cls > 0)))
            out[ok] = src[ok]; done |= ok
    w = (~Md & (a[..., 3] > 200)).astype(float); est = np.stack([ndi.gaussian_filter(rgb[..., k] * w, 4) for k in range(3)], -1) / np.maximum(ndi.gaussian_filter(w, 4), 1e-3)[..., None]
    r = M & ~done; out[r] = est[r]; mes['px_non_clones'] = int(r.sum())
    rng = np.random.default_rng(2)
    for (x0, y0, x1, y1) in TRACES:                                                                       # traces : sol uni (mediane voisine + grain), le mur est deja clone
        win = np.zeros((H, W), bool); win[y0 - 40:y1 + 40, x0 - 40:x1 + 40] = True
        cand = win & (cls == 3) & ~Md & (a[..., 3] > 200) & (np.abs(rgb - np.array([200, 198, 190])).max(2) < 60)
        if not cand.any(): continue
        med = np.median(rgb[cand], axis=0); sd = rgb[cand].std(axis=0) * 0.5; fm = np.zeros((H, W), bool); fm[y0:y1, x0:x1] = True; fm &= (cls == 3)
        out[fm] = med + rng.normal(0, 1, (int(fm.sum()), 1)) * sd
    flo = (cls == 3) & (a[..., 3] > 200) & (xx > 1040) & (yy > 500) & (yy < 720) & ~KERB                   # la dalle est lisse : un median retire les traces fines
    zone = flo & ndi.binary_dilation(M, iterations=12); med = np.stack([ndi.median_filter(out[..., k], size=9) for k in range(3)], -1); out[zone] = med[zone]
    mk = ndi.gaussian_filter(M.astype(float), 0.8)[..., None]; res = a.copy(); res[..., :3] = (rgb * (1 - mk) + out * mk).clip(0, 255).astype('uint8')
    import cv2                                                                                           # dernieres traces fines (tirets) : inpainting local
    g = res[..., :3].astype(float) @ np.array([.299, .587, .114]); fin = (np.abs(g - ndi.median_filter(g, size=7)) > 9) & ((ndi.median_filter(g, size=7) - g) > 20 if False else True); tm = np.zeros((H, W), bool)
    for (x0, y0, x1, y1) in [(1180, 579, 1202, 592), (1074, 638, 1098, 660)]: tm[y0:y1, x0:x1] = True
    tm = ndi.binary_dilation(fin & tm & ((ndi.median_filter(g, size=7) - g) > 14), iterations=1) & tm; r8 = cv2.inpaint(res[..., :3], (tm * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA); res[..., :3][tm] = r8[tm]; M = M | tm
    mes['px_portails'] = int(M.sum()); return Image.fromarray(res, 'RGBA'), M


def variantes(pl):
    """(fichier, miroir, echelle) par porc. Le 1er porc a utiliser un sprite garde le choix v2 ; les suivants prennent un autre sprite de la MEME famille de cap
    (meme cap : fichiers *_u + miroir pour +v / *_v + miroir pour -v ; +u / -u idem sans miroir), jamais poses_u_3 / poses_v_3 ; les 'lie' ne changent que d'echelle."""
    used = {}; res = [None] * len(pl); ech_cycle = [1.0, 0.94, 1.07, 0.97, 1.05]
    for i in sorted(range(len(pl)), key=lambda i: pl[i][0] + pl[i][1]):
        u, v, pose, col, th, ph, _ = pl[i]; fn0, mir = PL._choix(pose, th, ph); fam = 'u' if fn0.split('_')[1] == 'u' else 'v'
        cands = [(fn0, mir)]
        if pose in ('stand', 'eat'): cands += [(f'poses_{fam}_{k}.png', mir) for k in (1, 0, 4, 5) if f'poses_{fam}_{k}.png' != fn0] + [(f'marche_{fam}_{k}.png', mir) for k in range(6)]
        if pose == 'lie': cands += [(f'poses_{f2}_2.png', m2) for f2 in ('u', 'v') for m2 in (False, True) if (f'poses_{f2}_2.png', m2) != (fn0, mir)]     # couche : le cap n'a pas d'importance, on peut retourner / changer de famille
        pick = next((c for c in cands if used.get(c, 0) == 0), None)
        if pick is None: pick = min(cands, key=lambda c: used.get(c, 0))
        n = used.get(pick, 0); used[pick] = n + 1
        res[i] = (pick[0], pick[1], ech_cycle[n % len(ech_cycle)] if n else 1.0)
    return res


def poser_porcs(im, cam, pl, var, E):
    """PL.poser avec un sprite et une echelle choisis par porc (meme ombre, meme tri par profondeur)."""
    meta = json.load(open(os.path.join(PL.LIB, 'bibliotheque.json'))); im = im.convert('RGBA'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); couches = []
    for i in sorted(range(len(pl)), key=lambda i: pl[i][0] + pl[i][1]):
        (u, v, pose, col, th, ph, _), (fn, mir, k) = pl[i], var[i]
        spr = Image.open(os.path.join(PL.LIB, fn)).convert('RGBA'); m = meta[fn]; spr = PL.recolore(spr, col); ech = cam.kx * E * k / m['kx_gen']
        spr = spr.resize((max(1, round(spr.width * ech)), max(1, round(spr.height * ech))), Image.LANCZOS); ax, ay = m['ancre_sol'][0] * ech, m['ancre_sol'][1] * ech
        if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = cam.p(u, v, 0); w = spr.width * 0.42; ImageDraw.Draw(sh).ellipse([x - w + 2, y - w * 0.28 + 2, x + w + 2, y + w * 0.28 + 3], fill=(0, 0, 0, 80))
        couches.append((spr, (round(x - ax), round(y - ay)))); var[i] = (fn, mir, k, [round(x - ax), round(y - ay), spr.width, spr.height])
    sh = sh.filter(ImageFilter.GaussianBlur(1.2)); al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.4 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); pl_ = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for spr, pos in couches: pl_.alpha_composite(spr, pos)
    im.alpha_composite(pl_); return im


def composer_v4(sortie=None):
    sc, meta = SI.interieur_porcs3(); cam = sc.cam_int; sortie = sortie or os.path.join(T3, 'int_v3'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True); mes = {}
    raw = Image.open(os.path.join(T3, 'out', f'porcs_v3_int_{SEED}.png')).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    raw = repare_caillebotis_v4(raw, cam); vide = PI.detoure(raw, sc); vide, M = efface_portails(vide, sc, mes)
    vide.save(os.path.join(sortie, NOM + '_sans_vivants.png'), compress_level=3)
    pl = PI.plan_porcs(GRAINE); var = variantes(pl)
    im = poser_porcs(vide, cam, pl, var, PI.E_PORC)
    im, lo = PI.poser_ouvriers(im, cam, __import__('random').Random(GRAINE), pl)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=NOM, seed=SEED, graine_pose=GRAINE, canvas=[cam.W, cam.H], kx=cam.kx, E_porc=PI.E_PORC, retouches=mes,
                   porcs=[dict(u=round(p[0], 2), v=round(p[1], 2), pose=p[2], col=list(p[3]), cap=round(p[4], 2), case=p[6], sprite=var[i][0], miroir=bool(var[i][1]), echelle=var[i][2], bbox=var[i][3]) for i, p in enumerate(pl)],
                   ouvriers=lo, cases=meta['cases']), open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, pl, var, mes


if __name__ == '__main__':
    f, pl, var, mes = composer_v4(); print(f, len(pl), 'porcs', mes)
    from collections import Counter
    c = Counter((v[0], v[1]) for v in var); print('sprites distincts', len(c), 'sur', len(var), '; max reutilisation', max(c.values()), c.most_common(3))
