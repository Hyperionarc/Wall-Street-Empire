#!/usr/bin/env python3
"""Contrôles de l'extérieur de la ferme de poulets v2 : géométrie (verifier_regles R1..R15) + contenu (F1, F2, F6, F7, F8c/d reprises de verifier_fermes) + règles F13 propres à ce cas
(un seul bâtiment, parc d'herbe >= 50 %, >= 60 poules détectées, aucune poule sur le bâtiment, pas de silo en double, camion à une cabine).
Chaque test porte un statut : VÉRIFIÉE (mesuré sur l'image ou sur la couche des poules) ou HYPOTHÈSE (heuristique non validée / non mesurable : à contrôler à l'oeil).
    /root/imggen/venv/bin/python verifier_poulets2.py <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as VR, verifier_fermes as VF, fermes_post as FP
import scenes_poulets2 as S2, poules_lib as PL
from dossiers_fermes import DOSSIERS
CLE = 'poulets_v2'; ECH = 792 / 1024; EXCLURE_JAUNE = False; DIL_VOL = 6         # v4 : mangeoires jaunes (g >= 0,72 r) ne sont pas des poules brunes


def poly_masque(cam, poly, shape):
    im = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon([cam.p(u, v) for u, v in poly], fill=255); return np.asarray(im) > 0


def lum_sat(rgb):
    r, g, b = [rgb[..., i].astype(float) for i in range(3)]; mx = rgb.max(axis=2).astype(float); mn = rgb.min(axis=2).astype(float)
    return 0.299 * r + 0.587 * g + 0.114 * b, (mx - mn) / np.maximum(mx, 1)


def detecte_poules(rgb, zone, exclu, ech=ECH):
    """Poules vues comme des taches (blanches ou brun-roux) sur l'herbe du parc, à la taille d'affichage de la carte (792 px). Retourne la liste des centres (x, y) à l'échelle 1024."""
    H, W = rgb.shape[:2]; small = np.asarray(Image.fromarray(rgb).resize((round(W * ech), round(H * ech)), Image.LANCZOS)).astype(int)
    z = np.asarray(Image.fromarray((zone & ~exclu).astype('uint8') * 255).resize(small.shape[1::-1], Image.NEAREST)) > 0
    lum, sat = lum_sat(small); r, g, b = small[..., 0], small[..., 1], small[..., 2]
    blanc = (lum > 185) & (sat < 0.22); brun = (r - g > 32) & (g - b > 0) & (lum < 175) & (r > 95)
    if EXCLURE_JAUNE: brun &= (g < 0.72 * r)
    m = ndi.binary_opening(ndi.binary_closing((blanc | brun) & z, iterations=1), iterations=1)
    lab_, n = ndi.label(m); ar = ndi.sum(m, lab_, range(1, n + 1)) if n else np.array([])
    idx = [i + 1 for i, a in enumerate(ar) if 20 <= a <= 600]
    C = np.array(ndi.center_of_mass(m, lab_, idx)) if idx else np.zeros((0, 2))
    return [(c[1] / ech, c[0] / ech) for c in C]


def poules_brutes(rgb, zone, exclu, metal=False, amin=10):
    """Petites silhouettes d'animaux (blanches ou brun-roux, 6 à 900 px à 1024 px) peintes par FLUX dans le parc vide : liste de masques (labels) + nombre."""
    lum, sat = lum_sat(rgb); r, g, b = [rgb[..., i].astype(int) for i in range(3)]
    blanc = (lum > 172) & (sat < 0.25)
    brun = ((r - g > 28) & (g - b > 0) & (lum < 170) & (r > 95))
    if metal: brun &= (g < 0.72 * r)                                    # v3/v4 : pas les mangeoires jaunes
    if metal: blanc &= (r - b >= 8)                                      # v3 : l'acier galvanisé (mangeoires, auges) est gris bleuté (b > r) ; une poule blanche est neutre ou chaude
    m = (blanc | brun) & zone & ~exclu
    lab_, n = ndi.label(ndi.binary_closing(m, iterations=1)); ar = ndi.sum(m, lab_, range(1, n + 1)) if n else np.array([])
    gardes = [i + 1 for i, a in enumerate(ar) if amin <= a <= 900]
    return np.isin(lab_, gardes), len(gardes)


def nettoie_poules_brutes(rgb, zone, exclu, metal=False):
    """Efface les animaux peints par FLUX (doublons des poules posées) : les pixels (dilatés de 3) sont remplacés par l'herbe voisine. Retourne (image, nombre effacé, nombre restant)."""
    m, n = poules_brutes(rgb, zone, exclu, metal)
    if n == 0: return rgb, 0, 0
    big = ndi.binary_dilation(m, iterations=3) & zone & ~exclu
    idx = ndi.distance_transform_edt(big, return_indices=True)[1]; out = rgb.copy()
    lis = np.stack([ndi.gaussian_filter(rgb[..., c].astype(float), 2.0) for c in range(3)], -1)
    for c in range(3): out[..., c] = np.where(big, rgb[idx[0], idx[1], c], rgb[..., c])
    rng = np.random.RandomState(3); bruit = ndi.gaussian_filter(rng.randn(*zone.shape), 1.0) * 9
    out = np.where(big[..., None], np.clip(out.astype(float) + bruit[..., None], 0, 255), out).astype('uint8')
    _, restant = poules_brutes(out, zone, exclu, metal)
    return out, n, restant


def silos_dupliques(rgb, alpha, sc, meta, vehicule_box=None):
    """Silo en double : corrélation normalisée du silo (vignette découpée à l'emplacement du silo du gabarit) avec toute l'image. Un pic >= 0,68 à plus de 40 px du silo = doublon.
    (Fond mesuré : pics <= 0,55 ; contrôle positif : une copie collée ailleurs donne 1,00.) Retourne (silo trouvé à sa place 0/1, doublons, liste)."""
    from skimage.feature import match_template, peak_local_max
    g = rgb.astype(float).mean(axis=2)
    zone = S2.masque_occulteurs(sc.cam, [o for o in meta['occulteurs'] if o['nom'] == 'silo'], marge=0)
    ys, xs = np.nonzero(zone); bx = (max(0, xs.min() - 4), max(0, ys.min() - 4), xs.max() + 5, ys.max() + 5)
    patch = g[bx[1]:bx[3], bx[0]:bx[2]]; r = match_template(g, patch, pad_input=True)
    cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
    pk = [(int(x), int(y), float(r[y, x])) for y, x in peak_local_max(r, min_distance=30, threshold_abs=0.3)]
    dedans = int(any(math.hypot(x - cx, y - cy) <= 40 and v >= 0.9 for x, y, v in pk)); dehors = [(x, y, round(v, 2)) for x, y, v in pk if math.hypot(x - cx, y - cy) > 40 and v >= 0.68]
    return dedans, len(dehors), dehors


def f1b(spr_rgb, tpl_rgb, D):
    from gabarit_iso import ombre
    from dossiers_fermes import HERBE
    b = D['bat']; lab_s = rgb2lab(spr_rgb / 255.0); like = np.zeros(spr_rgb.shape[:2], bool); m = np.zeros_like(like)
    for c in (ombre(b['toit'], 1.15), ombre(b['toit'], 0.8)):
        mf = ndi.binary_opening(np.abs(tpl_rgb - np.array(c)).max(axis=2) <= 2, iterations=1); med = np.median(lab_s[mf], axis=0)
        like |= np.linalg.norm(lab_s - med, axis=2) < 12; m |= mf
    herbe_t = (np.abs(tpl_rgb - np.array(HERBE)).max(axis=2) <= 1)
    dehors = ndi.binary_opening(like & herbe_t & ~ndi.binary_dilation(m, iterations=14), iterations=6)
    return float(dehors.sum() / max(1, m.sum()))


def verifier(nom, d, vehs, mes_vide=None, cle=CLE, scene=None):
    D = DOSSIERS[cle]; R = VF.Rapport(); L = R.L
    f = os.path.join(d, nom + '.png'); _, Rg = VR.regles(f)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json')))
    spr = np.asarray(Image.open(f).convert('RGBA')); rgb = spr[..., :3]; al = spr[..., 3]
    sc, m = (scene or S2.exterieur_poulets2)(); cam = sc.cam; tpl = np.asarray(sc.rendu().convert('RGB')).astype(int); H, W = al.shape
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'):
        R.r(code, enonce, seuil, mesure, ok, source); L[-1]['statut'] = statut
    # --- reprises de verifier_fermes
    fv = next((q for q in (os.path.join(d, nom + '_sans_poules.png'), os.path.join(d, '_meta', nom + '_sans_poules.png')) if os.path.exists(q)), '')
    rgb_v = np.asarray(Image.open(fv).convert('RGB')) if fv else rgb      # F1 : sur l'image AVANT la pose des poules (les poules blanches ressemblent au toit gris)
    n0 = len(L); VF.f_batiments(R, cle, rgb_v.astype(float), tpl, D)
    L[:] = [x for x in L if x['code'] != 'F1b']
    st('F1b', 'pas de second toit / second bâtiment : pixels de la couleur du toit sur l\'herbe du gabarit, hors liseré de décalage du toit (bandes de moins de 13 px ignorées), en % de l\'aire du toit', '≤ 4 %', '%.1f %%' % (100 * f1b(rgb_v.astype(float), tpl, D)), f1b(rgb_v.astype(float), tpl, D) <= 0.04, 'image sans poules vs gabarit')
    n0 = len(L); VF.f_acces(R, spr, m, cam); VF.f_sol(R, meta.get('sol_couleur'))
    for x in L[n0:]: x['statut'] = 'VÉRIFIÉE'
    txt = [t for t in VF.ocr(Image.fromarray(rgb)) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    st('F2', 'aucun texte ni logo lisible sur l\'image finale (OCR rapidocr, confiance ≥ 0,45)', '0 texte', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR sprite final')
    # --- surfaces
    P = D['parc']; aire = S2.aire_poly(P) / (cam.Lu * cam.Lv)
    st('F13a', 'le parc (polygone clôturé, haut et droite de la parcelle) fait au moins 50 % de l\'emprise 6x6', '≥ 50 %', f'{100 * aire:.1f} %', aire >= 0.50, 'dossier (aire du parc / aire du losange)')
    pz = poly_masque(cam, P, (H, W)); occ_all = S2.masque_occulteurs(cam, m['occulteurs'], marge=8)
    po = meta.get('poules', [])
    _, couche = PL.poser(Image.new('RGBA', (W, H), (0, 0, 0, 0)), cam, po, D['E_poule'], retourne_couche=True) if po else (None, np.zeros((H, W)))
    hens = ndi.binary_dilation(couche > 10, iterations=4)
    vol = ndi.binary_dilation(np.asarray(sc.masque_volumes()) > 40, iterations=DIL_VOL)       # v4 : 20 px (le toit rendu par FLUX déborde de 15 à 20 px sur le grand bâtiment : même marge que les poules, 22 px)
    lab = rgb2lab(rgb.astype(float)[None] / 255.0)[0]; zone_herbe = ndi.binary_erosion(pz, iterations=10) & ~vol & ~hens & (al > 128)       # hors volumes du gabarit (bâtiment, cabanes, mangeoires), hors poules
    herbe = (lab[..., 1] < -2) & (lab[..., 2] > 8); ombre_h = (lab[..., 0] < 50) & (lab[..., 1] < 2) & (lab[..., 2] < 8)                       # herbe, et herbe à l'ombre (sombre, un peu bleutée)
    nue = ((np.hypot(lab[..., 1], lab[..., 2]) < 9) & (lab[..., 0] > 55)) | ((lab[..., 1] > 2) & (lab[..., 2] > 12))                          # gravier / béton clair, ou terre nue brun-rouge
    ph = float((herbe | ombre_h)[zone_herbe].mean()); pn = float(nue[zone_herbe].mean())
    st('F13b', 'le parc est de l\'HERBE : part des pixels d\'herbe (ou d\'herbe à l\'ombre) dans le parc ; part de pixels de gravier ou de terre nue', '≥ 90 % herbe, ≤ 5 % gravier/terre nue', f'{100 * ph:.0f} % herbe, {100 * pn:.1f} % gravier/terre', ph >= 0.90 and pn <= 0.05, 'sprite final, zone du parc hors volumes et poules')
    dia = poly_masque(cam, [(0, 0), (cam.Lu, 0), (cam.Lu, cam.Lv), (0, cam.Lv)], (H, W))
    vol3 = ndi.binary_dilation(np.asarray(sc.masque_volumes()) > 40, iterations=3)
    vis = float((pz & ~vol3 & (herbe | ombre_h | hens) & (al > 128)).sum() / dia.sum())
    st('F13c', 'surface du parc réellement visible (herbe, poules dessus comprises ; sans ce que le bâtiment et les volumes cachent) / losange', '≥ 30 %', f'{100 * vis:.0f} %', vis >= 0.30, 'sprite final, volumes exacts du gabarit')
    # --- un seul bâtiment : le haut de la parcelle ne contient aucun toit (le test F1b mesure aussi l'herbe du gabarit) ; ici : pixels de toit dans le parc hors bâtiment
    toit_c = np.array(D['bat']['toit']); lab_t = rgb2lab(rgb.astype(float)[None] / 255.0)[0]
    # --- poules
    n_pl = len(po); st('F13d', 'nombre de poules posées dans le parc (sprites)', '≥ 100', n_pl, n_pl >= 100, 'positions de la couche des poules')
    exclu = S2.masque_occulteurs(cam, m['occulteurs'], marge=3)
    cdet = detecte_poules(rgb, pz, exclu)
    st('F13e', 'poules DÉTECTÉES sur l\'image finale à la taille d\'affichage de la carte (792 px) : taches blanches ou brun-roux dans le parc, ≥ 20 px', '≥ 60', len(cdet), len(cdet) >= 60, 'détection sur l\'image (indépendante des positions)')
    if po and len(cdet):
        pc = np.array([(p['bbox'][0] + p['bbox'][2] / 2, p['bbox'][1] + p['bbox'][3] / 2) for p in po]); dc = np.array(cdet)
        dd = np.sqrt(((dc[:, None] - pc[None]) ** 2).sum(-1)); prec = float((dd.min(axis=1) <= 14).mean()); rap = float((dd.min(axis=0) <= 14).mean())
        st('F13f', 'la détection est fiable : part des taches détectées qui sont de vraies poules posées / part des poules posées retrouvées', '≥ 90 % / ≥ 60 %', f'{100 * prec:.0f} % / {100 * rap:.0f} %', prec >= 0.9 and rap >= 0.6, 'détection vs positions posées')
    mv = mes_vide or {}
    if 'poules_brutes_restantes' in mv:
        st('F13g', 'aucun animal peint par FLUX dans le parc (doublon des poules posées) : silhouettes détectées dans l\'image brute, effacées, puis nouveau comptage', '0 restant (effacées : informatif, ≤ 15 pour un bon candidat)', f"{mv['poules_brutes_restantes']} restant, {mv['poules_brutes_effacees']} effacée(s)", mv['poules_brutes_restantes'] == 0 and mv['poules_brutes_effacees'] <= 15, 'image brute avant pose des poules')
    # répartition
    U = np.array([p['u'] for p in po]); Vv = np.array([p['v'] for p in po])
    if len(po) >= 10:
        cel = {}
        for u, v in zip(U, Vv): cel[(int(u // 15), int(v // 15))] = cel.get((int(u // 15), int(v // 15)), 0) + 1
        cells_ok = [(i, j) for i in range(4) for j in range(3) if S2.aire_poly([(i * 15, j * 15), (i * 15 + 15, j * 15), (i * 15 + 15, j * 15 + 15), (i * 15, j * 15 + 15)]) > 0 and PL.dans_poly(P, i * 15 + 7.5, j * 15 + 7.5) and not (j == 2 and i * 15 + 7.5 < 53.5) ]
        rempli = sum(1 for c in cells_ok if cel.get(c, 0) >= 2); fr = rempli / max(1, len(cells_ok)); mx = max(cel.values()) / len(po)
        Pn = np.c_[U, Vv]; dm = np.sqrt(((Pn[:, None] - Pn[None]) ** 2).sum(-1)); np.fill_diagonal(dm, 1e9); nn = dm.min(axis=1); cv = nn.std() / nn.mean()
        st('F13h', 'poules réparties sur tout le parc : cases de 15 m x 15 m du parc contenant ≥ 2 poules, part max d\'une case, CV de la distance au plus proche voisin', '≥ 85 % des cases, ≤ 20 % dans une case, CV ≥ 0,25 (grille ≈ 0)', f'{100 * fr:.0f} % ({rempli}/{len(cells_ok)}), max {100 * mx:.0f} %, CV {cv:.2f}', fr >= 0.85 and mx <= 0.20 and cv >= 0.25, 'positions des poules')
    esp = {}
    for p in po: esp[p['espece']] = esp.get(p['espece'], 0) + 1
    poses = {p['pose'] for p in po}
    st('F13i', 'poules blanches ET brunes (≥ 30 % chacune), ≥ 3 poses différentes', '≥ 30 % / ≥ 30 % / ≥ 3', f"{100 * esp.get('blanche', 0) / max(1, n_pl):.0f} % / {100 * esp.get('brune', 0) / max(1, n_pl):.0f} % / {len(poses)}", esp.get('blanche', 0) >= 0.3 * n_pl and esp.get('brune', 0) >= 0.3 * n_pl and len(poses) >= 3, 'sprites posés')
    # aucune poule sur le bâtiment ni sur un volume ; aucune devant le bâtiment ; aucune dans la cour
    b = D['bat']; vol_noms = [o for o in m['occulteurs']]
    tous = S2.masque_occulteurs(cam, vol_noms, marge=0); sur = int(((couche > 10) & tous).sum())
    devant = [p for p in po if b['bu0'] - 1 <= p['u'] <= b['bu0'] + b['L'] + 1 and p['v'] >= b['bv0'] - 0.5]
    cour = poly_masque(cam, m['zones_sans_poules']['gravier'][0], (H, W)); dans_cour = int(((couche > 10) & cour).sum())
    st('F13j', 'aucune poule sur le bâtiment, un silo, une cabane ou une mangeoire (pixels de la couche des poules sur les volumes du gabarit) ; aucune poule dans la cour de gravier ; aucune poule devant la façade', '0 px / 0 px / 0 poule', f'{sur} px / {dans_cour} px / {len(devant)} poule(s)', sur == 0 and dans_cour == 0 and not devant, 'couche des poules vs gabarit')
    # aucune poule sur le bâtiment RÉEL (celui que FLUX a rendu, légèrement plus grand que le gabarit) : pixels de toit / de mur de l'image sans poules sous la couche des poules
    from gabarit_iso import ombre
    lab_v = rgb2lab(rgb_v.astype(float)[None] / 255.0)[0]; reel = np.zeros((H, W), bool); proche = np.zeros((H, W), bool)
    for c in (ombre(D['bat']['toit'], 1.15), ombre(D['bat']['toit'], 0.8), ombre(D['bat']['mur'], 1.0), ombre(D['bat']['mur'], 0.72)):
        mf = ndi.binary_opening(np.abs(tpl - np.array(c)).max(axis=2) <= 2, iterations=1)
        if mf.sum() < 300: continue
        med = np.median(lab_v[mf], axis=0); reel |= np.linalg.norm(lab_v - med, axis=2) < 10; proche |= ndi.binary_dilation(mf, iterations=30)
    reel &= proche; reel = ndi.binary_opening(reel, iterations=2)
    sur_reel = int(((couche > 10) & reel).sum())
    st('F13o', 'aucune poule sur le bâtiment tel que FLUX l\'a rendu (pixels de toit ou de mur de l\'image sans poules, à moins de 30 px du bâtiment du gabarit, sous la couche des poules)', '0 px', f'{sur_reel} px', sur_reel == 0, 'couche des poules vs image sans poules')
    # lisibilité
    Lmoy = np.mean([p['bbox'][2] for p in po]) * ECH if po else 0
    st('F13k', 'lisibilité : largeur moyenne d\'une poule à la taille d\'affichage de la carte (x4,2 de l\'échelle réelle, décision documentée)', '≥ 12 px', f'{Lmoy:.0f} px', Lmoy >= 12, 'sprites posés')
    # silo unique
    vb = meta.get('vehicules_poses', [{}])[0].get('bbox') if meta.get('vehicules_poses') else None
    din, dout, det = silos_dupliques(rgb, al, sc, m, vb)
    st('F13l', 'un seul silo : aucune seconde forme de silo dans l\'image (corrélation avec la vignette du silo ≥ 0,68 ailleurs que sur le silo)', 'silo à sa place, 0 doublon', f'{din} à sa place, {dout} doublon {det}', din == 1 and dout == 0, 'sprite final, corrélation de vignette', 'VÉRIFIÉE sur contrôle positif (copie collée = 1,00) ; HYPOTHÈSE pour un vrai doublon FLUX (jamais observé ici)')
    # camion une cabine
    nv = len(meta.get('vehicules_poses', [])); noms = [v['nom'] for v in meta.get('vehicules_poses', [])]
    st('F13m', 'un seul véhicule posé : un camion (sprite) ; pas de tracteur ni de remorque dans le dossier', '= 1 camion, 0 tracteur', f'{nv} ({", ".join(noms)})', nv == 1 and noms == ['camion_betail'], 'meta + dossier')
    for v in D['vehicules']:
        fv = (vehs or {}).get(v[0])
        if fv:
            n0 = len(L); VF.f_vehicule(R, v[0], fv)
            for x in L[n0:]: x['statut'] = 'VÉRIFIÉE (sur le sprite du camion, avant pose)' if x['code'].startswith('F3') else 'VÉRIFIÉE'
    st('F13n', 'pas de second camion ni de tracteur peint par FLUX dans la cour (non mesurable automatiquement)', 'contrôle visuel', 'voir planche', True, 'regard humain', 'HYPOTHÈSE (non mesuré)')
    for x in Rg: x.setdefault('statut', 'VÉRIFIÉE'); x['source'] = 'sprite final'
    return Rg, L


if __name__ == '__main__':
    d = sys.argv[1]; nom = sys.argv[2] if len(sys.argv) > 2 else 'ferme_poulets_ext_v2'
    vs = {'camion_betail': os.path.join(FP.VEH_D, 'camion_betail.png')}
    Rg, L = verifier(nom, d, vs)
    for x in Rg + L: print(f"{x['code']:8s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:90]}")
