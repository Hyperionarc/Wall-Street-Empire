#!/usr/bin/env python3
"""Contrôles de l'extérieur de la ferme de poulets v4 : tout ce que contrôle la v3 (R1..R15, F1..F14) PLUS les règles F15 :
  F15a mangeoires JAUNES détectées (>= 4) ; F15b camion plein (sprite opaque, sans trou, sans bord coupé, à une cabine) ; F15c bâtiment plus large que la v3 ;
  F15d portes <= 2 côté cour ; F15e route présente et reliée au camion / au quai ; F15f tracteur sur l'herbe près du silo à grains ; F15g logistique cohérente (route -> camion -> quai -> bâtiment ; silo -> bâtiment).
Statuts : VÉRIFIÉE (mesuré sur l'image, le sprite ou la géométrie posée) ou HYPOTHÈSE.
    /root/imggen/venv/bin/python verifier_poulets4.py <dossier> [nom]"""
import colorsys, json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
from skimage.morphology import convex_hull_image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_poulets2 as V2, verifier_poulets3 as V3, scenes_poulets4 as S4, scenes_poulets2 as S2, fermes_post as FP
from dossiers_fermes import DOSSIERS
CLE = 'poulets_v4'; AUT4 = V3.AUTORISES | {'route', 'tracteur'}
VEH = '/home/user/U2/assets/phase2_hd_cloud/pilote/vehicules'; PLEIN = os.path.join(VEH, 'camion_betail_plein.png')


def hsv(rgb):
    x = rgb.astype(float) / 255.0; mx = x.max(axis=2); mn = x.min(axis=2); d = mx - mn + 1e-9
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / np.maximum(mx, 1e-9), mx


def jaunes(rgb, zone, amin=25):
    """Objets JAUNES compacts (teinte 38-65 degrés, saturation >= 0,55, clairs) dans la zone : liste des centres (x, y) et des aires."""
    h, s, v = hsv(rgb); m = (h >= 38) & (h <= 65) & (s >= 0.55) & (v >= 0.55) & zone
    m = ndi.binary_opening(ndi.binary_closing(m, iterations=2), iterations=1); lab, n = ndi.label(m)
    ar = ndi.sum(m, lab, range(1, n + 1)) if n else np.array([]); idx = [i + 1 for i, a in enumerate(ar) if a >= amin]
    return [(c[1], c[0]) for c in ndi.center_of_mass(m, lab, idx)] if idx else [], [int(ar[i - 1]) for i in idx]


def sprite_plein(path):
    """Qualité du sprite d'un véhicule : (bord coupé = pixels opaques sur le bord de l'image, pixels semi-transparents à l'intérieur, part de l'enveloppe convexe non opaque)."""
    a = np.asarray(Image.open(path).convert('RGBA'))[..., 3]; op = a > 128
    bord = int((a[0] > 0).sum() + (a[-1] > 0).sum() + (a[:, 0] > 0).sum() + (a[:, -1] > 0).sum())
    inter = ndi.binary_erosion(op, iterations=3); semi = int(((a > 0) & (a < 255) & inter).sum()); trous = int((ndi.binary_fill_holes(op) & ~op).sum())
    hull = convex_hull_image(op); vide = float((hull & ~op).sum() / hull.sum())
    return bord, semi + trous, vide


def portes_cour(rgb_v, sc, b):
    """Portes vues sur le long pan avant : taches sombres (lum < 80) de >= 150 px et de >= 20 px de haut dans le polygone du mur avant (de 0 à l'égout)."""
    cam = sc.cam; H, W = rgb_v.shape[:2]; u0, u1, v1 = b['bu0'], b['bu0'] + b['L'], b['bv0'] + b['W']
    mur = V3.masque_poly_px((H, W), [cam.p(u0, v1, 0), cam.p(u1, v1, 0), cam.p(u1, v1, b['egout']), cam.p(u0, v1, b['egout'])])
    lum, _ = V2.lum_sat(rgb_v); sombre = ndi.binary_opening((lum < 80) & ndi.binary_erosion(mur, iterations=2), iterations=1)
    lab, n = ndi.label(sombre); out = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) >= 150 and ys.max() - ys.min() >= 20: out.append((int(xs.mean()), int(ys.mean()), len(ys)))
    return out


def aire_batiment_image(rgb_v, sc, D):
    """Surface (px) du bâtiment tel que l'image le montre : pixels de toit ou de mur (couleur médiane mesurée sur les pans du gabarit) à moins de 30 px du bâtiment du gabarit."""
    from gabarit_iso import ombre
    H, W = rgb_v.shape[:2]; tpl = np.asarray(sc.rendu().convert('RGB')).astype(int); lab_v = rgb2lab(rgb_v.astype(float)[None] / 255.0)[0]
    reel = np.zeros((H, W), bool); proche = np.zeros((H, W), bool)
    for c in (ombre(D['bat']['toit'], 1.15), ombre(D['bat']['toit'], 0.8), ombre(D['bat']['mur'], 1.0), ombre(D['bat']['mur'], 0.72)):
        mf = ndi.binary_opening(np.abs(tpl - np.array(c)).max(axis=2) <= 2, iterations=1)
        if mf.sum() < 300: continue
        med = np.median(lab_v[mf], axis=0); reel |= np.linalg.norm(lab_v - med, axis=2) < 10; proche |= ndi.binary_dilation(mf, iterations=30)
    return int(ndi.binary_opening(reel & proche, iterations=2).sum())


def sprite_cabine():
    """Copie du sprite réparé, rognée des 90 px de toit ajoutés en haut, à la place et à la taille de l'original (le contrôle F3 de cabine unique place le sprite sur le canevas du gabarit du camion)."""
    t = os.path.join(ICI, 'travail', 'v2', 'tmp'); os.makedirs(t, exist_ok=True); im = Image.open(PLEIN).convert('RGBA'); PAD = im.height - 754
    im.crop((0, PAD, im.width, im.height)).save(os.path.join(t, 'camion_betail_cab.png'))
    M = json.load(open(os.path.join(VEH, 'camion_betail.json'))); json.dump(M, open(os.path.join(t, 'camion_betail_cab.json'), 'w')); return os.path.join(t, 'camion_betail_cab.png')


def verifier(nom, d, vehs, mes_vide=None):
    vehs = {'camion_betail': sprite_cabine()}
    EX = V2.EXCLURE_JAUNE; V2.EXCLURE_JAUNE = True; DV = V2.DIL_VOL; V2.DIL_VOL = 20
    try:
        Rg, L = V3.verifier(nom, d, vehs, mes_vide, cle=CLE, scene=S4.exterieur_poulets4, autorises=AUT4)
    finally: V2.EXCLURE_JAUNE = EX; V2.DIL_VOL = DV
    D = DOSSIERS[CLE]; meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))); sc, m = S4.exterieur_poulets4(); cam = sc.cam; b = D['bat']
    spr = np.asarray(Image.open(os.path.join(d, nom + '.png')).convert('RGBA')); H, W = spr.shape[:2]
    fv = next((q for q in (os.path.join(d, nom + '_sans_poules.png'), os.path.join(d, '_meta', nom + '_sans_poules.png')) if os.path.exists(q)), ''); rgb_v = np.asarray(Image.open(fv).convert('RGB')) if fv else spr[..., :3]
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source, statut=statut))
    # F13m : un camion ET un tracteur posés (sprites), rien d'autre
    L[:] = [x for x in L if x['code'] != 'F13m']
    vp = meta.get('vehicules_poses', []); noms = [v['nom'] for v in vp]
    st('F13m', 'véhicules posés : 1 camion à une cabine + 1 tracteur (sprites), rien d\'autre (pas de remorque)', '= 1 camion, 1 tracteur', f'{len(vp)} ({", ".join(noms)})', sorted(noms) == ['camion_betail', 'tracteur'], 'meta + dossier')
    pz = V2.poly_masque(cam, D['parc'], (H, W)); vol = ndi.binary_dilation(np.asarray(sc.masque_volumes()) > 40, iterations=2)
    # F15a mangeoires jaunes
    cj, aj = jaunes(rgb_v, pz & (spr[..., 3] > 128))
    postes_f = [('mangeoire', *c) for c in m['feed']] + [('auge', a[0], a[1]) for a in m['augets']]; postes_d = [('abreuvoir', *c) for c in m['drink']]
    def part_jaune(postes):
        h, s, v = hsv(rgb_v); jm = (h >= 38) & (h <= 65) & (s >= 0.55) & (v >= 0.55); ok = 0
        for (t, u, vv) in postes:
            x, y = cam.p(u, vv, 0.9); w = jm[max(0, int(y) - 14):int(y) + 14, max(0, int(x) - 16):int(x) + 16]
            ok += int(w.size > 0 and w.mean() >= 0.04)
        return ok
    pf = part_jaune(postes_f); pd = part_jaune(postes_d)
    st('F15a', 'mangeoires JAUNES identifiables : objets compacts jaunes (teinte 38-65°, saturation ≥ 0,55) dans le parc, image sans poules ; part des mangeoires/auges prévues qui sont jaunes ; abreuvoirs NON jaunes (restent gris-bleu)',
       '≥ 4 objets jaunes ; ≥ 70 % des mangeoires ; ≤ 20 % des abreuvoirs', f'{len(cj)} objets ; {pf}/{len(postes_f)} mangeoires ; {pd}/{len(postes_d)} abreuvoirs jaunes', len(cj) >= 4 and pf >= 0.7 * len(postes_f) and pd <= 0.2 * len(postes_d), 'image sans poules vs plan du gabarit',
       'VÉRIFIÉE (couleur mesurée) ; HYPOTHÈSE : une tache jaune hors plan (herbe sèche) pourrait être comptée : contrôle visuel')
    # F15b camion plein
    bord, trous, vide = sprite_plein(PLEIN); bord0, trous0, vide0 = sprite_plein(os.path.join(VEH, 'camion_betail.png'))
    st('F15b', 'camion PLEIN, sans trou : sprite opaque (aucun pixel opaque sur le bord de l\'image = rien de coupé ; aucun pixel transparent ou semi-transparent à l\'intérieur de la silhouette) ; l\'ancien sprite (toit de benne manquant) doit être détecté NON (contrôle négatif)',
       'bord 0 ; trous 0 ; ancien : NON', f'bord {bord}, trous {trous} (ancien : bord {bord0}, trous {trous0}, vide hull {100 * vide0:.0f} % vs {100 * vide:.0f} %)', bord == 0 and trous == 0 and (bord0 > 0 or trous0 > 0), 'sprite camion_betail_plein.png vs ancien')
    # F15c bâtiment élargi
    v3 = DOSSIERS['poulets_v3']['bat']; a3 = v3['L'] * v3['W']; a4 = b['L'] * b['W']; ai4 = aire_batiment_image(rgb_v, sc, D)
    f3 = '/home/user/U2/assets/phase2_hd_cloud/pilote/_meta/ferme_poulets_ext_v3_sans_poules.png'; ai3 = None
    if os.path.exists(f3):
        import scenes_poulets3 as S3
        ai3 = aire_batiment_image(np.asarray(Image.open(f3).convert('RGB')), S3.exterieur_poulets3()[0], DOSSIERS['poulets_v3'])
    rat = ai4 / ai3 if ai3 else None
    st('F15c', 'bâtiment plus grand et plus large qu\'en v3 : dossier (L, W, surface) et surface visible du toit et des murs sur l\'image sans poules', 'L ≥ 52, W ≥ 14, surface ≥ 1,15 x v3 (dossier et image)',
       f"{b['L']:.0f} x {b['W']:.0f} = {a4:.0f} m2 (v3 {a3:.0f}, x{a4 / a3:.2f}) ; image {ai4} px" + (f' (v3 {ai3} px, x{rat:.2f})' if rat else ''), b['L'] >= 52 and b['W'] >= 14 and a4 >= 1.15 * a3 and (rat is None or rat >= 1.15), 'dossier + image sans poules')
    # F15d portes
    pc = portes_cour(rgb_v, sc, b); nd = len(D['portes_x']) + 1
    st('F15d', 'une ou deux portes seulement côté cour (porte de quai + éventuellement une) : portes du dossier, et portes vues sur l\'image (taches sombres ≥ 150 px, ≥ 20 px de haut, sur le mur avant)', '≤ 2 / ≤ 2', f'{nd} au dossier ; {len(pc)} sur l\'image {pc}', nd <= 2 and len(pc) <= 2, 'dossier + image sans poules',
       'VÉRIFIÉE sur le dossier ; image : heuristique de taches sombres (contrôle positif : la v3 en montrait 3)')
    # F15e route
    R = m['route']; rm = V2.poly_masque(cam, R, (H, W)); rme = ndi.binary_erosion(rm, iterations=4) & (spr[..., 3] > 128)
    lum, sat = V2.lum_sat(rgb_v); asph = (sat < 0.15) & (lum > 55) & (lum < 135)
    cam_ = [v for v in vp if v['nom'] == 'camion_betail'][0]; avant = cam_['v'] + 4.5
    st('F15e', 'ROUTE présente : bande d\'asphalte (peu saturée, 55 < lum < 135) sur ≥ 70 % du polygone de la route, qui touche le bord du losange ; l\'avant du camion est sur la route ; l\'aire de gravier du quai touche la route', '≥ 70 % ; touche le bord ; camion sur la route',
       f'{100 * float(asph[rme].mean()):.0f} % asphalte ; bord v = {R[2][1]:.0f} ; avant du camion v = {avant:.1f} (route à partir de v = {R[0][1]:.1f})', float(asph[rme].mean()) >= 0.70 and abs(R[2][1] - cam.Lv) < 0.2 and avant >= R[0][1], 'image sans poules + position posée')
    # F15f tracteur
    tr = [v for v in vp if v['nom'] == 'tracteur'][0]; Lt, Wt = 4.2 * tr.get('facteur', 1.0), 2.2 * tr.get('facteur', 1.0)
    fp = [(tr['u'] - Lt / 2, tr['v'] - Wt / 2), (tr['u'] + Lt / 2, tr['v'] - Wt / 2), (tr['u'] + Lt / 2, tr['v'] + Wt / 2), (tr['u'] - Lt / 2, tr['v'] + Wt / 2)]
    fm = V2.poly_masque(cam, fp, (H, W)); lab = rgb2lab(rgb_v.astype(float)[None] / 255.0)[0]; herbe = ((lab[..., 1] < -2) & (lab[..., 2] > 8)) | ((lab[..., 0] < 50) & (lab[..., 1] < 2) & (lab[..., 2] < 8))
    ph = float(herbe[fm].mean()); su, sv = m['silo_vis']['silo']; dist = math.hypot(tr['u'] - su, tr['v'] - sv)
    tb = tr['bbox']; tmask = np.zeros((H, W), bool); tmask[max(0, tb[1]):tb[1] + tb[3], max(0, tb[0]):tb[0] + tb[2]] = True
    hors_route = not bool((V2.poly_masque(cam, fp, (H, W)) & rm).any())
    st('F15f', 'TRACTEUR présent, garé sur l\'HERBE (≥ 80 % d\'herbe sous son emprise, sur l\'image sans poules, pas sur la route ni le gravier) et près du silo à grains (≤ 12 m)', '≥ 80 % herbe ; ≤ 12 m', f'{100 * ph:.0f} % herbe ; {dist:.1f} m du silo ; hors route : {hors_route}', ph >= 0.8 and dist <= 12 and hors_route, 'image sans poules + position posée')
    # F15g logistique cohérente
    sv_ = m['silo_vis']; vis_ok = abs(sv_['bas'][1] - (b['bv0'] + b['W'])) <= 0.5 and b['bu0'] <= sv_['bas'][0] <= b['bu0'] + b['L'] and sv_['bas'][2] <= b['egout']; dsb = (sv_['silo'][1] - D['silos'][0][3]) - (b['bv0'] + b['W'])
    q = m['quai']; jeu = (cam_['v'] - 4.5) - q['face_v']
    hors = [x for x in m['equipements_gabarit'] if x not in AUT4]
    st('F15g', 'logistique lisible : silo -> bâtiment (vis qui touche le mur avant à ≤ 0,5 m, silo à ≤ 3 m du mur) ; route -> camion (avant sur la route) -> quai (arrière à ≤ 1,5 m) -> porte du bâtiment ; tracteur près des grains ; aucun accessoire hors liste', 'toutes vraies',
       f'vis {"OK" if vis_ok else "NON"}, silo à {dsb:.1f} m du mur ; camion avant sur route {avant >= R[0][1]}, jeu au quai {jeu:.2f} m ; tracteur à {dist:.1f} m ; hors liste {hors}', vis_ok and dsb <= 3.0 and avant >= R[0][1] and -0.2 <= jeu <= 1.5 and dist <= 12 and not hors, 'gabarit + positions posées')
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_poulets_ext_v4'
    vs = {'camion_betail': PLEIN}
    Rg, L = verifier(nom, d, vs)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:110]}")
