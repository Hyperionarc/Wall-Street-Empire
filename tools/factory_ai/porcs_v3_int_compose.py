#!/usr/bin/env python3
"""Intérieur cochons v2 : coquille vide peinte par FLUX (travail/v3/out/porcs_v3_int_<seed>.png) -> détourage (fond transparent) -> 22 porcs en sprites isolés propres (pilote/porcs/, poses_u_3 EXCLUE : 2e tête)
-> 2 ouvriers (sprites factory_hd) -> ferme_cochons_int_v2.png.  Règles de pose (mesurées par verifier_porcs_int_v2.py) :
  1 à 2 porcs par case, tous entièrement dans leur case, centre à >= 1,9 m de la cloison côté +u (sinon elle les masquerait) ; jamais dans l'allée ni sous une auge ; pas de recouvrement entre animaux.
    /root/imggen/venv/bin/python porcs_v3_int_compose.py <seed_flux|gabarit> [graine_pose]"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, porcs_lib as PL, scenes_porcs3_int as SI
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
T3 = os.path.join(ICI, 'travail', 'v3'); NOM = 'ferme_cochons_int_v2'
FHD = os.path.join(RACINE, 'assets', 'factory_hd'); LIB = PL.LIB
E_PORC = float(os.environ.get('E_PORC_INT', '1.0'))
ROBES = [(228, 152, 148), (238, 176, 168), (222, 160, 140), (206, 124, 112), (166, 98, 66)]        # rose, rose clair, rose chaud, rose soutenu, Duroc
EXCLUS = {'poses_u_3.png', 'poses_v_3.png'}                                                         # 'sleep' : 2e tête détachée (audit)
OUVRIERS = [('ouvrier_h2_marche', 13.5, 8.0, 0.0), ('ouvrier_gilet_bleu_debout', 41.0, 8.4, 0.0)]    # (sprite, u, v, z) : allée centrale ; aire de chargement (devant la porte du quai)
H_OUVRIER_M = 1.75


def plan_porcs(graine=3, n=21):
    """Liste (u, v, pose, couleur, cap, phase, id_case) : 1-2 porcs par case, règles de dégagement ci-dessus."""
    rnd = random.Random(graine); cs = SI.cases(); idx = list(range(len(cs))); rnd.shuffle(idx)
    deux = set(idx[:n - len(cs)]); out = []; ph = 0.0
    for i, c in enumerate(cs):
        col = rnd.choice(ROBES[:4]) if rnd.random() < 0.8 else ROBES[4]; arr = c['rangee'] == 'arriere'; u0, u1 = c['u0'], c['u1']
        cap_t = math.pi / 2 if arr else -math.pi / 2                                                  # tête vers l'auge (allée)
        v_eat = 5.2 if arr else 10.9; v_fond = 3.3 if arr else 12.7
        if i in deux:
            a = rnd.choice(('gauche', 'droite')); ua = u0 + (1.3 if a == 'gauche' else 2.9); ub = u0 + (3.0 if a == 'gauche' else 1.3)
            out.append((ua + rnd.uniform(-.15, .15), v_eat + rnd.uniform(-.2, .2), 'eat', col, cap_t, 0.0, i))
            pose = rnd.choice(('stand', 'lie', 'stand')); cap = rnd.choice((0.0, math.pi, cap_t))
            out.append((ub + rnd.uniform(-.15, .15), v_fond + rnd.uniform(-.2, .3), pose, col, cap, 0.0, i))
        else:
            pose = rnd.choice(('eat', 'stand', 'eat', 'lie')); cap = cap_t if pose == 'eat' else rnd.choice((0.0, cap_t))
            out.append((u0 + rnd.uniform(1.3, 3.0), (v_eat if pose == 'eat' else v_fond + 0.8) + rnd.uniform(-.2, .2), pose, col, cap, 0.0, i))
    # groupe d'attente de chargement : 3 porcs dans le parc de tri de l'aire de chargement (côté -v, derrière la barrière), la voie vers la porte du quai (côté +v) reste libre
    for (u, v, pose, cap) in ((38.0, 2.9, 'stand', math.pi / 2), (39.9, 5.1, 'eat', 0.0), (41.4, 2.1, 'lie', math.pi)):
        out.append((u + rnd.uniform(-.2, .2), v + rnd.uniform(-.2, .2), pose, rnd.choice(ROBES[:3]), cap, 0.0, -1))
    return out


def place_ouvrier_allee(cam, pl, u_pref=13.5, v=8.0):
    """u de l'ouvrier de l'allée : le plus proche de u_pref tel que sa boîte écran (±11 x 46 px) ne recouvre aucun porc (boîte ±26 x 34 px) ni un autre ouvrier."""
    pts = [cam.p(p[0], p[1], 0) for p in pl]; best = None
    for du in [0.5 * k for k in range(0, 60)]:
        for sg in (1, -1):
            u = u_pref + sg * du; 
            if u < 3 or u > 33: continue
            x, y = cam.p(u, v, 0)
            if all(abs(x - px) > 40 + 14 or (y + 8 < py - 40 or y - 52 > py + 16) for (px, py) in pts): return u
    return u_pref


def poser_ouvriers(im, cam, rnd, pl=()):
    """Sprites d'ouvriers de factory_hd (2 : un dans l'allée, un à l'aire de chargement) : échelle 1,75 m, ombre au sol."""
    anc = json.load(open(os.path.join(FHD, 'ancres.json'))); log = []
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for (nom, u, v, z) in OUVRIERS:
        if nom == 'ouvrier_h2_marche' and pl: u = place_ouvrier_allee(cam, pl, u, v)
        f = os.path.join(FHD, 'poses', nom + '.png'); a = anc['poses/' + nom + '.png']; spr = Image.open(f).convert('RGBA')
        ys = np.nonzero(np.asarray(spr.getchannel('A')) > 40)[0]; haut = a['ancre_y'] - ys.min()                      # hauteur de la silhouette (px sprite) au-dessus des pieds
        k = H_OUVRIER_M * cam.kz / haut; spr = spr.resize((max(1, round(spr.width * k)), max(1, round(spr.height * k))), Image.LANCZOS)
        ax, ay = a['ancre_x'] * k, a['ancre_y'] * k; x, y = cam.p(u, v, z)
        w = spr.width * 0.35; ImageDraw.Draw(sh).ellipse([x - w + 2, y - w * 0.3 + 2, x + w + 2, y + w * 0.3 + 3], fill=(0, 0, 0, 90))
        lay.alpha_composite(spr, (round(x - ax), round(y - ay))); log.append(dict(nom=nom, u=u, v=v, bbox=[round(x - ax), round(y - ay), spr.width, spr.height]))
    sh = sh.filter(ImageFilter.GaussianBlur(1.3)); al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.45 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); im.alpha_composite(lay)
    return im, log


def repare_caillebotis(raw, cam, cases_defaut=(0, 1, 2), decal_m=15.0):
    """Le modèle a peint le caillebotis des 3 premières cases avant (côté +v) comme une nappe d'eau sombre : on y clone le caillebotis des cases voisines (même gabarit, +15 m en u), bords fondus."""
    a = np.asarray(raw.convert('RGB')).astype(float); H, W = a.shape[:2]; out = a.copy()
    dx, dy = decal_m * cam.kx, decal_m * cam.ky
    for k in cases_defaut:
        u0, u1 = k * SI.PEN_W + 0.1, (k + 1) * SI.PEN_W - 0.1
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([cam.p(u, v, 0) for (u, v) in ((u0, SI.W - 2.5), (u1, SI.W - 2.5), (u1, SI.W - 0.3), (u0, SI.W - 0.3))], fill=255)
        mk = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2))).astype(float)[..., None] / 255
        src = np.roll(np.roll(a, -int(round(dy)), axis=0), -int(round(dx)), axis=1)         # pixel (x, y) <- pixel (x + dx, y + dy)
        out = out * (1 - mk) + src * mk
    return Image.fromarray(out.clip(0, 255).astype('uint8'), 'RGB')


def detoure(raw, sc):
    """Fond et ombre portée retirés : silhouette = gabarit COMPLET (sols compris), +3 px ; dans cette bande on retire ce qui est fond plat ; fond transparent, bord adouci."""
    a = np.asarray(raw.convert('RGB')).astype(int); tpl = np.asarray(sc.rendu(avec_sol=True).convert('RGB')).astype(int)
    sil = np.abs(tpl - np.array(sc.fond)).max(axis=2) > 6; sil = ndi.binary_fill_holes(ndi.binary_closing(sil, iterations=2))
    bord = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]); bg = np.median(bord, axis=0)
    plat = np.abs(a - bg).max(axis=2) <= 14
    garde = sil | (ndi.binary_dilation(sil, iterations=3) & ~plat)
    lab, n = ndi.label(garde)
    if n > 1: garde = lab == (1 + int(np.argmax(ndi.sum(garde, lab, range(1, n + 1)))))
    al = ndi.gaussian_filter(ndi.binary_erosion(garde, iterations=1).astype(float), 0.8)
    return Image.fromarray(np.dstack([a, al * 255]).clip(0, 255).astype('uint8'), 'RGBA')


def composer(seed, graine=3, sortie=None):
    sc, meta = SI.interieur_porcs3(); cam = sc.cam_int; sortie = sortie or os.path.join(T3, 'int'); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    if str(seed) == 'gabarit': raw = sc.rendu().convert('RGB')
    else: raw = Image.open(os.path.join(T3, 'out', f'porcs_v3_int_{seed}.png')).convert('RGB')
    if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
    if os.environ.get('REPARE_CAILLEBOTIS', '1') == '1' and str(seed) != 'gabarit': raw = repare_caillebotis(raw, cam)
    vide = detoure(raw, sc); vide.save(os.path.join(sortie, NOM + '_sans_vivants.png'), compress_level=3)
    pl = plan_porcs(graine)
    im = PL.poser(vide, cam, [p[:6] for p in pl], E_PORC)
    im, lo = poser_ouvriers(im, cam, random.Random(graine), pl)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    json.dump(dict(scene=NOM, seed=seed, graine_pose=graine, canvas=[cam.W, cam.H], kx=cam.kx, E_porc=E_PORC,
                   porcs=[dict(u=round(p[0], 2), v=round(p[1], 2), pose=p[2], col=list(p[3]), cap=round(p[4], 2), case=p[6]) for p in pl], ouvriers=lo, cases=meta['cases']),
              open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, pl


if __name__ == '__main__':
    sd = sys.argv[1] if len(sys.argv) > 1 else 'gabarit'; gp = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    f, pl = composer(sd, gp); print(f, len(pl), 'porcs')
