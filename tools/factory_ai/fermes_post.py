#!/usr/bin/env python3
"""Post-traitements des fermes : (1) calage de la couleur du sol sur le sol du jeu (mesure + correction Lab), (2) détourage des sprites de véhicules,
(3) pose des véhicules (sprites séparés, à l'échelle métrique) avec ombre portée. Tourne avec /root/imggen/venv/bin/python (scipy, skimage)."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
from skimage.color import rgb2lab, lab2rgb
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import contrat as K
from dossiers_fermes import HERBE
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
PIL_D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
VEH_D = os.path.join(PIL_D, 'vehicules')
T = os.path.join(ICI, 'travail', 'v2')
SOL_JEU_LAB = (58.3, -14.5, 32.4)       # moyenne Lab du sol herbeux du jeu, mesurée sur capture Playwright (patch 190x90 px sans objet), voir METHODE_ALIGNEE.md
DIMS = {'camion_betail': (9.0, 2.6), 'camion_citerne': (9.0, 2.6), 'tracteur': (4.2, 2.2), 'remorque_balles': (6.0, 2.4)}
KX_GEN = {'camion_betail': 80, 'camion_citerne': 80, 'tracteur': 120, 'remorque_balles': 95}


# ------------------------------------------------------------------ sol
def masque_herbe(sc):
    """Zones du gabarit qui sont de l'herbe (couleur exacte du gabarit) -> masque dans le sprite."""
    g = np.asarray(sc.rendu().convert('RGB')).astype(int)
    m = (np.abs(g - np.array(HERBE)).max(axis=2) <= 1)
    return ndi.binary_erosion(m, iterations=3)


def lab_herbe(rgb, m):
    return rgb2lab(rgb[m][None] / 255.0)[0].mean(axis=0)


def delta_e(a, b):
    return float(np.linalg.norm(np.array(a) - np.array(b)))


def corrige_sol(im, sc, mesures=None):
    """Mesure l'écart (Delta E76) entre l'herbe du sprite et celle du jeu, puis décale L*, a*, b* des pixels d'herbe (masque doux) pour le réduire."""
    rgb = np.asarray(im.convert('RGB')).astype(float); m = masque_herbe(sc)
    ok = m & (rgb[..., 1] > rgb[..., 2] + 8)                      # herbe réellement verte dans le sprite (pas d'ombre, pas de bâtiment)
    if ok.sum() < 500: return im
    avant = lab_herbe(rgb, ok); d = np.array(SOL_JEU_LAB) - avant
    lab = rgb2lab(rgb / 255.0)
    w = ndi.gaussian_filter(m.astype(float), 3) * np.clip((rgb[..., 1] - rgb[..., 2] - 4) / 20.0, 0, 1)      # poids doux : surtout l'herbe, jamais les murs
    lab2 = lab + w[..., None] * d[None, None, :]
    out = np.clip(lab2rgb(lab2) * 255, 0, 255)
    res = np.dstack([out, np.asarray(im.getchannel('A'))]).astype('uint8')
    if mesures is not None:
        ap = lab_herbe(out, ok)
        mesures.update(dict(sol_jeu_lab=list(SOL_JEU_LAB), sprite_avant_lab=[round(float(x), 1) for x in avant], sprite_apres_lab=[round(float(x), 1) for x in ap],
                            de_avant=round(delta_e(avant, SOL_JEU_LAB), 2), de_apres=round(delta_e(ap, SOL_JEU_LAB), 2), px_herbe=int(ok.sum())))
    return Image.fromarray(res, 'RGBA')


# ------------------------------------------------------------------ véhicules
def finalise_objet(nom, seed, brut=None, sortie=None):
    """FLUX brut (fond gris) -> sprite détouré RGBA recadré, avec ancre (point sol du centre du véhicule) en pixels du sprite."""
    from scenes_objets import gabarit_objet
    s = gabarit_objet(nom); cam = s.cam
    tpl = np.asarray(s.masque_volumes()) > 40
    br = Image.open(brut or os.path.join(T, 'out', f'{nom}_{seed}.png')).convert('RGB')
    if br.size != (cam.W, cam.H): br = br.resize((cam.W, cam.H), Image.LANCZOS)
    a = np.asarray(br).astype(int)
    bordure = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]); bg = np.median(bordure, axis=0)
    dist = np.abs(a - bg).max(axis=2)
    fg = (dist > 22) & ndi.binary_dilation(tpl, iterations=14)
    lab, n = ndi.label(fg)
    if n == 0: return None
    tailles = ndi.sum(fg, lab, range(1, n + 1)); fg = lab == (1 + int(np.argmax(tailles)))
    fg = ndi.binary_fill_holes(fg); fg = ndi.binary_opening(fg, iterations=1)
    al = ndi.gaussian_filter(fg.astype(float), 0.8)
    ys, xs = np.nonzero(fg); box = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(cam.W, xs.max() + 5), min(cam.H, ys.max() + 5))
    rgba = np.dstack([a, al * 255]).astype('uint8'); im = Image.fromarray(rgba, 'RGBA').crop(box)
    anc = (cam.ox - box[0], cam.oy - box[1])
    meta = dict(nom=nom, seed=seed, taille=list(im.size), ancre_sol=[round(anc[0], 1), round(anc[1], 1)], kx_gen=KX_GEN[nom], px_par_m_gen=KX_GEN[nom], dims_m=list(DIMS[nom]),
                gabarit_box=[int(x) for x in box], cabine_template=None)
    if sortie:
        os.makedirs(os.path.dirname(sortie), exist_ok=True); im.save(sortie); json.dump(meta, open(sortie[:-4] + '.json', 'w'), indent=1)
    return im, meta, tpl, box


def pose_vehicules(im, sc, vehicules, choix, mesures=None):
    """Colle les sprites de véhicules choisis (choix[nom] = chemin PNG) à l'échelle métrique de la scène (cam.kx px par mètre), ombre portée vers le bas-droite."""
    cam = sc.cam; im = im.convert('RGBA'); ombres = Image.new('RGBA', im.size, (0, 0, 0, 0)); couches = []
    for v in sorted(vehicules, key=lambda v: v['u'] + v['v']):
        f = choix.get(v['nom'])
        if not f: continue
        spr = Image.open(f).convert('RGBA'); meta = json.load(open(f[:-4] + '.json'))
        ech = cam.kx / meta['kx_gen'] * v.get('facteur', 1.0)          # facteur de lisibilité (documenté) : véhicules/animaux un peu plus grands que le métrage strict, pour être lisibles à 8 px par mètre
        spr = spr.resize((max(1, round(spr.width * ech)), max(1, round(spr.height * ech))), Image.LANCZOS)
        ax, ay = meta['ancre_sol'][0] * ech, meta['ancre_sol'][1] * ech
        if v['axe'] == 'u':          # sprite généré cap +v ; le miroir horizontal donne le cap +u
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = cam.p(v['u'], v['v'], 0)
        L, W = [x * v.get('facteur', 1.0) for x in meta['dims_m']]; th = math.pi / 2 if v['axe'] == 'v' else 0.0
        pts = []
        for (a, b) in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)):
            du = a * math.cos(th) - b * math.sin(th) + 1.3; dv = a * math.sin(th) + b * math.cos(th) + 0.4
            pts.append(cam.p(v['u'] + du, v['v'] + dv, 0))
        ImageDraw.Draw(ombres).polygon(pts, fill=(0, 0, 0, 90))
        couches.append((spr, (round(x - ax), round(y - ay))))
        v['bbox'] = [round(x - ax), round(y - ay), spr.width, spr.height]
    ombres = ombres.filter(ImageFilter.GaussianBlur(1.6))
    al = np.asarray(im.getchannel('A')).astype(float) / 255; sh = np.asarray(ombres.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.35 * sh[..., None] * 1.0)
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA')
    for spr, pos in couches: im.alpha_composite(spr, pos)
    return im


def detoure_interieur(img_rgb, sc_int):
    """Coupe intérieure : fond gris + ombre portée au sol de la scène retirés (alpha). Garde tout l'intérieur de la silhouette du gabarit (+3 px) ;
    dans la bande de 14 px autour, ne garde que ce qui n'est ni fond plat ni ombre (même teinte que le fond, plus sombre)."""
    a = np.asarray(img_rgb.convert('RGB')).astype(int); H, W = a.shape[:2]
    tpl = np.asarray(sc_int.rendu(avec_sol=False).convert('RGB')).astype(int)
    sil = np.abs(tpl - np.array(sc_int.fond)).max(axis=2) > 6
    bordure = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]); bg = np.median(bordure, axis=0)
    zone = ndi.binary_dilation(sil, iterations=14)
    plat = np.abs(a - bg).max(axis=2) <= 16
    ch = a / np.maximum(1, a.sum(axis=2, keepdims=True)); cb = bg / bg.sum()
    ombre = (np.abs(ch - cb).sum(axis=2) < 0.07) & (a.sum(axis=2) < bg.sum() - 12)
    garde = ndi.binary_dilation(sil, iterations=1) | (zone & ~plat & ~ombre)
    garde = ndi.binary_fill_holes(garde); garde = ndi.binary_erosion(ndi.binary_opening(garde, iterations=1), iterations=1)
    lab, n = ndi.label(garde)
    if n > 1: garde = lab == (1 + int(np.argmax(ndi.sum(garde, lab, range(1, n + 1)))))
    al = ndi.gaussian_filter(garde.astype(float), 0.8)
    return Image.fromarray(np.dstack([a, al * 255]).clip(0, 255).astype('uint8'), 'RGBA')


def forcer_acces(im, sc, meta, decalage_m=14.0):
    """Garantit la bande d'accès route -> cour : le modèle ferme parfois le portail (clôture, herbe). La bande `meta['acces']` (polygone u,v du gabarit) est recouverte par la texture
    de la cour (clonée à `decalage_m` mètres en arrière le long de u), fondue sur 2 px. La mesure F6 est faite APRÈS cette correction ; la couverture brute est notée dans meta."""
    from PIL import ImageDraw
    cam = sc.cam; arr = np.asarray(im.convert('RGBA')).copy(); H, W = arr.shape[:2]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([cam.p(u, v) for u, v in meta['acces']], fill=255)
    mk = ndi.gaussian_filter(np.asarray(m).astype(float) / 255, 1.2); mk = np.where(np.asarray(m) > 0, np.maximum(mk, 0.0) * 0 + 1.0, mk)
    dx, dy = -decalage_m * cam.kx, -decalage_m * cam.ky * 1.0
    src = np.roll(np.roll(arr[..., :3].astype(float), int(round(dy)), axis=0), int(round(dx)), axis=1)
    out = arr.copy(); out[..., :3] = np.clip(arr[..., :3] * (1 - mk[..., None]) + src * mk[..., None], 0, 255).astype('uint8')
    meta['acces_force_par_code'] = True
    return Image.fromarray(out, 'RGBA')


def peindre_porte_quai(im, cam, poly3):
    """Porte de quai : FLUX l'oublie parfois (le mur de briques passe au-dessus du quai). On la peint à l'endroit EXACT du gabarit : vantail acier sombre à nervures, cadre clair, ombre intérieure en haut (la même porte est dans la coupe)."""
    im = im.convert('RGBA'); pts = [cam.p(*p) for p in poly3]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts          # bas-gauche, bas-droit, haut-droit, haut-gauche
    H, W = im.height, im.width; yy, xx = np.mgrid[0:H, 0:W]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255); mm = np.asarray(m) > 0
    t = np.clip((xx - x0) / max(1.0, x1 - x0), 0, 1); haut = (y3 - y0) + (y2 - y3 - (y1 - y0)) * t * 0       # coordonnées normalisées le long de la porte
    ybas = y0 + (y1 - y0) * t; yhaut = y3 + (y2 - y3) * t; h = np.clip((yy - yhaut) / np.maximum(ybas - yhaut, 1), 0, 1)
    base = np.stack([48 + 14 * h, 47 + 14 * h, 46 + 14 * h], -1)
    base = base * (0.82 + 0.18 * (np.sin(t * 2 * np.pi * 7) > 0))[..., None]                                  # nervures verticales
    a = np.asarray(im).astype(float); a[mm, :3] = base[mm]
    cad = np.asarray(Image.fromarray((mm * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))) > 0; cad &= ~mm
    a[cad, :3] = a[cad, :3] * 0.4 + np.array([190, 188, 182]) * 0.6
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')
