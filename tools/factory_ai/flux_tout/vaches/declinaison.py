#!/usr/bin/env python3
"""Décliner le HÉROS FLUX de la vache en poses / directions / robes, SANS nouveau FLUX (code seul), comme pour le cochon :
  - détourage guidé par le gabarit (fond FLUX non uni, ombre de contact retirée) -> sprite RGBA recadré, ancre au sol = ancre du gabarit ;
  - 4 caps utiles obtenus par MIROIR (SO = miroir de SE, NO = miroir de NE, O = miroir de E) ; S et N sont rendus par FLUX (symétrie du gabarit) ;
  - robes BICOLORES par RECOLORATION (brun/blanc, acajou/blanc, orangée/blanche, rouan, presque noire : propre sur planche) ; robes UNIES (r03 r07 r10 r12) : le fantôme des taches reste visible -> héros FLUX dédié (jobs optionnels `vache_robe_*`) ;
    (principe repris de `porcs_lib.recolore` : seule la robe change, le grain du poil, l'ombrage, le mufle rose, les sabots et l'oeil sont gardés) ;
  - bibliothèque `bibliotheque.json` : un sprite par (pose, cap, robe) avec ancre et échelle en px/m (même convention que `porcs_lib` / `blender_vaches_v8`).
    python3 declinaison.py bibliotheque --flux flux_choisis --refs refs --sortie biblio [--robes r01,r02,r03,r07,r10,r12]
    python3 declinaison.py essai-robes <sprite_rgba.png> <dossier_sortie>         # planche des robes à partir d'un sprite
Entrée `flux_choisis/` : un PNG par (pose, cap) nommé comme le gabarit : gab_<pose>[f<k>]_<DIR>_r01.png -> remplacer le préfixe `gab_` par `flux_` (voir le README)."""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..'))
import controle_geometrie as CG

MIROIR = {'SO': 'SE', 'NO': 'NE', 'O': 'E'}           # cap -> cap de départ ; l'image est retournée horizontalement
# Robes par recoloration : (couleur sRGB de la zone SOMBRE ou None = inchangée, couleur sRGB de la zone CLAIRE ou None = inchangée). Uniforme : les deux zones prennent la même couleur.
# Valeurs d'après les albédos de blender_vaches_v8.ROBES (NOIR, BRUN, GRIS_BRUN, FAUVE, CREME, SALERS, ACAJOU, ORANGE, ROUGE), arrondies en sRGB d'écran.
ROBES = {
    'r01': (None, None),                                  # Holstein noire et blanche : le héros lui-même
    'r02': ((92, 62, 46), None),                          # brun et blanc
    'r03': ((112, 118, 128), (112, 118, 128)),            # gris ardoise uniforme (LIMITE : garde un fantôme des taches du héros Holstein ; préférer un héros FLUX propre à la robe)
    'r05': ((150, 78, 52), (196, 150, 118)),              # rouan rouge (approché : taches roux, blanc crème)
    'r07': ((184, 132, 84), (184, 132, 84)),              # Jersey fauve uniforme
    'r08': ((38, 34, 32), (74, 70, 66)),                  # presque noire (le blanc devient gris très sombre)
    'r09': ((128, 56, 40), None),                         # pie rouge acajou
    'r10': ((214, 190, 150), (214, 190, 150)),            # blonde crème
    'r11': ((196, 108, 52), None),                        # blanche à larges taches orangées
    'r12': ((104, 52, 38), (104, 52, 38)),                # Salers châtaigne uniforme
}


def _lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055) * 255.0


# ------------------------------------------------------------------------------------------------------------------------------ détourage
_SESSION = {}


def masque_birefnet(flux_rgb):
    """Masque d'objet par BiRefNet (MIT, rembg, poids locaux ~/.rembg) : indépendant du gabarit, exclut l'ombre portée. Plus grande composante seulement."""
    from rembg import new_session, remove
    if 'S' not in _SESSION:
        import onnxruntime as ort           # réglages mémoire : pas d'arène, pas d'optimisation de graphe (pic RAM ~9 Go sinon : le conteneur partage ses 16 Go)
        so = ort.SessionOptions(); so.enable_cpu_mem_arena = False; so.enable_mem_pattern = False; so.intra_op_num_threads = 3; so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
        _SESSION['S'] = new_session('birefnet-general', providers=['CPUExecutionProvider'], sess_opts=so)
    m = np.asarray(remove(flux_rgb.convert('RGB'), session=_SESSION['S'], only_mask=True)) > 127
    lab, n = ndi.label(m)
    if n > 1: m = lab == (1 + np.argmax(np.bincount(lab.ravel())[1:]))
    return m


def nettoyer_masque(m, rgb0, bg):
    """Audit lot 1 : (a) trous INTÉRIEURS qui sont du fond gris (boucle de queue, entre les pattes) : laissés transparents, les autres trous sont comblés ; (b) brindilles / échardes (< 5 px de large) retirées par ouverture 5x5
    (reconstruction bornée à 2 px) ; (c) composantes isolées grises ou < 0,5 % de la silhouette retirées."""
    chroma = rgb0.max(-1) - rgb0.min(-1); lum = rgb0.mean(-1); fond = (chroma < 16) & (np.abs(lum - bg) < 30)
    pleins = ndi.binary_fill_holes(m); trous = pleins & ~m; lab, n = ndi.label(trous)
    for i in range(1, n + 1):
        z = lab == i
        if z.sum() < 15 or fond[z].mean() < 0.6: m = m | z
    o = ndi.binary_opening(m, structure=np.ones((5, 5)))
    m = m & ndi.binary_dilation(o, iterations=2) if o.sum() > 0.5 * m.sum() else m
    lab, n = ndi.label(m)
    if n > 1:
        aires = np.bincount(lab.ravel())[1:]; gros = aires.max()
        for i in range(n):
            z = lab == i + 1
            if aires[i] < 0.005 * gros or (aires[i] < 0.2 * gros and fond[z].mean() > 0.5): m = m & ~z
    return m


def detourer(flux_rgb, gab_alpha_rgba, marge=3):
    """RGBA du sprite : masque guidé par le gabarit (CG.masque_sortie) BORNÉ au gabarit dilaté de `marge` px (la silhouette du gabarit fait foi : le fond, l'ombre de contact et les panneaux que FLUX
    peint entre les pieds d'une grue ou autour des sabots sont ainsi exclus), liseré gris clair de fond retiré hors du gabarit, bord adouci d'un demi-pixel. Renvoie (RGBA, masque bool)."""
    ga = np.asarray(gab_alpha_rgba)[..., 3] > 127
    rgb0 = np.asarray(flux_rgb.convert('RGB')).astype(float)
    if marge > 10:                       # poses libres (la silhouette FLUX s'écarte du gabarit) : masque d'objet BiRefNet, sans borne gabarit
        m = masque_birefnet(flux_rgb); bg0 = float(np.median(rgb0[~ndi.binary_dilation(m, iterations=25)].mean(-1))); m = nettoyer_masque(m, rgb0, bg0); m = ndi.binary_erosion(m, iterations=1)
        rgb = rgb0.copy(); inner = ndi.binary_erosion(m, iterations=3); bord = m & ~inner
        if bord.any():
            idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True); rgb[bord] = rgb[idx[0][bord], idx[1][bord]]
        al = ndi.gaussian_filter(m.astype(float), 0.7)
        return Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), m
    m = CG.masque_sortie(rgb0.astype('uint8'), ga)
    ring = ndi.binary_dilation(ga, iterations=marge)
    m = m & ring
    # liseré de fond : pixels de la couronne (hors gabarit) peu colorés et proches du gris de fond local
    couronne = m & ~ga
    if couronne.any():
        bg = np.median(rgb0[~ndi.binary_dilation(ga, iterations=25)], axis=0)
        chroma = rgb0.max(-1) - rgb0.min(-1); lum = rgb0.mean(-1)
        bleute = (rgb0[..., 2] > rgb0[..., 0] + 5) & (chroma < 45) & (lum > 90)          # reste d'ombre/ciel bleuté sur le bord
        fond_like = couronne & (((chroma < 14) & (np.abs(lum - bg.mean()) < (22 if marge > 10 else 38))) | bleute)
        m = m & ~fond_like
    m = ndi.binary_opening(m, structure=np.ones((2, 2)))
    m |= ndi.binary_erosion(ga, iterations=2)          # l'intérieur du gabarit fait foi (pas de trou)
    m = nettoyer_masque(m, rgb0, float(np.median(rgb0[~ndi.binary_dilation(ga, iterations=25)].mean(-1)))) if marge <= 2 else m
    m = ndi.binary_erosion(m, iterations=1) | ndi.binary_erosion(ga, iterations=3)          # audit : érosion de 1 px du liseré, l'intérieur sûr est gardé
    al = ndi.gaussian_filter(m.astype(float), 0.7)
    rgb = rgb0.copy()
    # décontamination du liseré gris de fond sur le bord : on remplace la couleur des pixels de bord par celle de l'intérieur proche
    inner = ndi.binary_erosion(m, iterations=3); bord = m & ~inner
    if bord.any():
        idx = ndi.distance_transform_edt(~inner, return_distances=False, return_indices=True)
        rgb[bord] = rgb[idx[0][bord], idx[1][bord]]
    return Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), m


def recadrer(rgba, ancre, marge=4):
    a = np.asarray(rgba)[..., 3] > 8; ys, xs = np.nonzero(a)
    box = (max(0, xs.min() - marge), max(0, ys.min() - marge), min(rgba.width, xs.max() + marge + 1), min(rgba.height, ys.max() + marge + 1))
    return rgba.crop(box), (ancre[0] - box[0], ancre[1] - box[1])


def miroir(rgba, ancre):
    return rgba.transpose(Image.FLIP_LEFT_RIGHT), (rgba.width - ancre[0], ancre[1])


# ------------------------------------------------------------------------------------------------------------------------------ robes
def zones(rgba):
    """Poids de la zone SOMBRE (1 = tache / robe sombre) et masque de protection (peau rose du mufle et du pis, sabots, oeil, noirs très profonds).
    Révision 29/12 (audit vaches v3) : frontière tache/blanc plus NETTE (plus de liseré orange), protection des seuls tons rosés/bruns (a* > 6 : les reflets olive/kaki de la lumière chaude sur le noir ne sont plus protégés, donc recolorés),
    sabots = petites composantes sombres isolées, conservées telles quelles."""
    a = np.asarray(rgba).astype(float); rgb = a[..., :3]; m = a[..., 3] > 127
    lin = _lin(rgb); L = lin @ np.array([0.2126, 0.7152, 0.0722]); Lb = ndi.gaussian_filter(L, 0.9)
    sombre = 1 - np.clip((Lb - 0.10) / (0.22 - 0.10), 0, 1); sombre = sombre * sombre * (3 - 2 * sombre)
    lab = CG.srgb_lab(rgb); chroma = np.hypot(lab[..., 1], lab[..., 2])
    rose = np.clip((chroma - 14) / 10.0, 0, 1) * np.clip((lab[..., 1] - 3) / 5.0, 0, 1)            # peau rose / sabot brun (a* positif) : intact
    profond = np.clip((0.012 - L) / 0.006, 0, 1)                   # noirs profonds (oeil, narines, creux d'ombre) : intacts
    lab_c, n = ndi.label((sombre > 0.5) & m); sabots = np.zeros(m.shape, float)
    if n:
        t = np.bincount(lab_c.ravel()); petit = np.nonzero((t < 2600) & (np.arange(len(t)) > 0))[0]
        if len(petit): sabots = np.isin(lab_c, petit).astype(float); sabots = ndi.binary_dilation(sabots > 0, iterations=3).astype(float)
    protege = np.clip(np.maximum(np.maximum(rose, profond), sabots), 0, 1) * m
    return sombre, protege, m


def recolore_robe(rgba, robe):
    """Recolore le sprite vers la robe `robe` (clé de ROBES). Méthode : dans la lumière linéaire, nouvelle couleur de zone x (luminance du pixel / luminance moyenne de la zone) :
    l'ombrage, le grain du poil et la lumière haut-gauche sont conservés ; seule la teinte de base change."""
    cs, cc = ROBES[robe]
    if cs is None and cc is None: return rgba
    a = np.asarray(rgba).astype(float); rgb = a[..., :3]; lin = _lin(rgb); L = lin @ np.array([0.2126, 0.7152, 0.0722])
    sombre, protege, m = zones(rgba); clair = 1 - sombre
    sel_s = (sombre > 0.5) & m & (protege < 0.3); sel_c = (clair > 0.5) & m & (protege < 0.3)
    out = lin.copy()
    Lm_s = float(np.median(L[sel_s])) if sel_s.sum() >= 50 else None; Lm_c = float(np.median(L[sel_c])) if sel_c.sum() >= 50 else None
    if cs is not None and cs == cc and Lm_s and Lm_c:        # robe UNIE : référence de luminance continue entre zone sombre et claire (aucun liseré à la frontière des anciennes taches)
        ref = np.maximum(sombre * Lm_s + clair * Lm_c, 1e-4); k = np.clip(L / ref, 0.0, 3.5)[..., None]
        out = _lin(cs)[None, None, :] * k
    else:
        for cible, sel, w in ((cs, sel_s, sombre), (cc, sel_c, clair)):
            if cible is None or sel.sum() < 50: continue
            Lm = float(np.median(L[sel])); k = np.clip(L / max(Lm, 1e-4), 0.0, 3.5)
            k = np.where(k > 1, 1 + 0.55 * np.log1p(k - 1), k)[..., None]            # reflets du poil adoucis (le noir brillant donnait un cuivre métallique)
            nouv = _lin(cible)[None, None, :] * k
            out = out * (1 - w[..., None]) + nouv * w[..., None]
    out = out * (1 - protege[..., None]) + lin * protege[..., None]
    res = np.dstack([_srgb(out), a[..., 3]])
    return Image.fromarray(np.where(m[..., None], res, a).clip(0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------------------------------------------------------------------ bibliothèque
def construire_final(dossier_final_hd, dossier_refs, sortie, robes=('r01',), dirs_miroir=True):
    """Bibliothèque à partir des sprites DÉJÀ détourés et contrôlés par l'orchestrateur (travail/final_hd/vache_<pose>[f<k>]_<CAP>.png + vache_heros_s11 = debout_SE) : miroirs SO/NO/O, robes par recoloration,
    ancre au sol = ancre du gabarit décalée du déplacement de l'emprise du sprite (FLUX peut déplacer les pieds de quelques dizaines de px sur les poses libres). Écrit sortie/<pose>_<cap>_<robe>.png + bibliotheque.json."""
    os.makedirs(sortie, exist_ok=True); idx = json.load(open(os.path.join(dossier_refs, 'index.json'))); meta = {}
    for f in sorted(os.listdir(dossier_final_hd)):
        if not f.startswith('vache_') or not f.endswith('.png'): continue
        b = f[:-4]
        if b.startswith('vache_heros'): pose, cap = 'debout', 'SE'
        elif b.startswith('vache_robe_'): continue
        else:
            p = b.split('_'); pose, cap = p[1], p[2]
        gname = f'gab_{pose}_{cap}_r01.png'; g = idx.get(gname)
        if g is None: print('pas de gabarit pour', f); continue
        spr = Image.open(os.path.join(dossier_final_hd, f)).convert('RGBA'); ga = Image.open(os.path.join(dossier_refs, gname.replace('.png', '_alpha.png'))).convert('RGBA')
        a_s = np.asarray(spr)[..., 3] > 127; a_g = np.asarray(ga)[..., 3] > 127; ys, xs = np.nonzero(a_s); yg, xg = np.nonzero(a_g)
        anc = (g['ancre_px'][0] + (xs.mean() - xg.mean()), g['ancre_px'][1] + (ys.max() - yg.max()))
        variantes = [(cap, spr, anc)]
        if dirs_miroir:
            for c2, src in MIROIR.items():
                if src == cap: variantes.append((c2, *miroir(spr, anc)))
        for c, im, an0 in variantes:
            for r in robes:
                s = recolore_robe(im, r); sc, an = recadrer(s, an0)
                nom = f'{pose}_{c}_{r}.png'; sc.save(os.path.join(sortie, nom), optimize=True)
                meta[nom] = dict(pose=pose, cap=c, robe=r, ancre_sol=[round(an[0], 1), round(an[1], 1)], taille=list(sc.size), px_par_m_sol=g['px_par_m_sol'], px_par_m_vertical=g['px_par_m_vertical'], miroir=(c in MIROIR), source=f)
    json.dump(meta, open(os.path.join(sortie, 'bibliotheque.json'), 'w'), indent=1)
    return meta


def caps_de(nom_gab):
    """gab_<pose>[f<k>]_<DIR>_<robe>.png -> (pose_complete, DIR, robe)"""
    b = os.path.basename(nom_gab).replace('.png', ''); p = b.split('_'); return p[1], p[2], p[3]


def construire(dossier_flux, dossier_refs, sortie, robes=('r01',), dirs_miroir=True):
    """Pour chaque `flux_<...>.png` retenu : détourage, ancre, caps miroirs, robes. Écrit biblio/<pose>_<cap>_<robe>.png + bibliotheque.json."""
    os.makedirs(sortie, exist_ok=True); idx = json.load(open(os.path.join(dossier_refs, 'index.json'))); meta = {}
    for f in sorted(os.listdir(dossier_flux)):
        if not f.startswith('flux_') or not f.endswith('.png'): continue
        gname = 'gab_' + f[5:]; g = idx.get(gname)
        gp = os.path.join(dossier_refs, gname.replace('.png', '_alpha.png'))
        if g is None: print('pas de gabarit pour', f); continue
        # le gabarit de contrôle (alpha) : on le reconstruit depuis le rendu gris si le PNG alpha manque
        gri = Image.open(os.path.join(dossier_refs, gname)).convert('RGB')
        ga = Image.open(gp).convert('RGBA') if os.path.exists(gp) else Image.fromarray(np.dstack([np.asarray(gri), (CG.masque_fond(np.asarray(gri)) * 255).astype(np.uint8)]), 'RGBA')
        spr, _m = detourer(Image.open(os.path.join(dossier_flux, f)), ga)
        pose, cap, _robe = caps_de(f)
        variantes = [(cap, spr, tuple(g['ancre_px']))]
        if dirs_miroir:
            for c2, src in MIROIR.items():
                if src == cap: variantes.append((c2, *miroir(spr, tuple(g['ancre_px']))))
        for c, im, anc in variantes:
            for r in robes:
                s = recolore_robe(im, r); sc, an = recadrer(s, anc)
                nom = f'{pose}_{c}_{r}.png'; sc.save(os.path.join(sortie, nom), optimize=True)
                meta[nom] = dict(pose=pose, cap=c, robe=r, ancre_sol=[round(an[0], 1), round(an[1], 1)], taille=list(sc.size), px_par_m_sol=g['px_par_m_sol'], px_par_m_vertical=g['px_par_m_vertical'],
                                 miroir=(c in MIROIR), source=f)
    json.dump(meta, open(os.path.join(sortie, 'bibliotheque.json'), 'w'), indent=1)
    return meta


def planche_robes(sprite_png, dossier):
    os.makedirs(dossier, exist_ok=True); im = Image.open(sprite_png).convert('RGBA'); cols = []
    for r in ROBES:
        cols.append(recolore_robe(im, r))
    w, h = im.size; n = len(cols); nc = 5; nl = -(-n // nc)
    pl = Image.new('RGB', (nc * w, nl * h), (205, 205, 205))
    for i, c in enumerate(cols): pl.paste(c, ((i % nc) * w, (i // nc) * h), c)
    p = os.path.join(dossier, 'planche_robes.png'); pl.save(p); return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd')
    b = sp.add_parser('bibliotheque'); b.add_argument('--flux', required=True); b.add_argument('--refs', required=True); b.add_argument('--sortie', required=True); b.add_argument('--robes', default='r01')
    f_ = sp.add_parser('bibliotheque-finale'); f_.add_argument('--final-hd', required=True); f_.add_argument('--refs', required=True); f_.add_argument('--sortie', required=True); f_.add_argument('--robes', default='r01,r02,r05,r09,r11')
    e = sp.add_parser('essai-robes'); e.add_argument('sprite'); e.add_argument('dossier')
    a = ap.parse_args()
    if a.cmd == 'bibliotheque': print(len(construire(a.flux, a.refs, a.sortie, a.robes.split(','))), 'sprites')
    elif a.cmd == 'bibliotheque-finale': print(len(construire_final(a.final_hd, a.refs, a.sortie, a.robes.split(','))), 'sprites')
    elif a.cmd == 'essai-robes': print(planche_robes(a.sprite, a.dossier))
    else: print(__doc__)
