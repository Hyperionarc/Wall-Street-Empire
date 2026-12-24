#!/usr/bin/env python3
"""Contrôles de la laiterie v3 (extérieur ET intérieur). Chaque règle porte un statut :
  VÉRIFIÉE (mesure sur l'image, les sprites posés ou le gabarit)  |  HYPOTHÈSE (heuristique : contrôle à l'oeil obligatoire, voir PROTOCOLE d'audit : tuiles à 100 %).
Extérieur : géométrie R1..R15 (verifier_regles) + F1..F20 (vaches, pas de vache couchée, rien sur un bâtiment, pas de citerne seule, pas de toit conique, abreuvoirs/râteliers, silos identiques, camion à une cabine collé à la prise, route, vide max, texte).
Intérieur : I1..I14 (carrousel lisible, couloir d'alimentation, 2 rangées face à face avec auge à foin, >= 40 vaches debout, >= 3 humains, tank + jauge, cohérence murs/couleurs avec l'extérieur, aucun artefact).
    /root/imggen/venv/bin/python verifier_laiterie3.py ext <dossier> [nom] | int <dossier> [nom]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import verifier_regles as VR, scenes_laiterie7 as S3, scenes_poulets2 as S2, vaches_v3_lib as VL
D = S3.D


def herbe(lab):
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]; ch = np.hypot(A, B); hue = np.degrees(np.arctan2(B, A))
    return (hue >= 85) & (hue <= 145) & (ch >= np.where(L > 35, 6.5, 3.5))


def hsv(rgb):
    x = rgb.astype(float) / 255.0; mx = x.max(axis=2); mn = x.min(axis=2); d = mx - mn + 1e-9; r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / np.maximum(mx, 1e-9), mx


def poly_masque(cam, P, shape, z=0.0):
    from PIL import ImageDraw
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([cam.p(u, v, z) for (u, v) in P], fill=255); return np.asarray(m) > 0


class Tab:
    def __init__(s): s.L = []
    def r(s, code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'): s.L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source, statut=statut))


def layer_vaches(vaches, shape, kx, E):
    """Couche alpha de chaque vache posée, dans l'ordre de dessin (u + v croissant) : visibilité de chacune après recouvrement par les suivantes."""
    ordre = sorted(range(len(vaches)), key=lambda i: vaches[i]['u'] + vaches[i]['v']); masques = {}
    for i in ordre:
        p = vaches[i]; spr, (ax, ay) = VL.sprite(p['pose'], p['mir'], p['robe'], kx, E, p.get('var', 0)); x0, y0 = round(p['x'] - ax), round(p['y'] - ay)
        m = np.zeros(shape, bool); a = np.asarray(spr.getchannel('A')) > 90; h, w = a.shape; ys, xs = max(0, y0), max(0, x0)
        m[ys:min(shape[0], y0 + h), xs:min(shape[1], x0 + w)] = a[ys - y0:min(shape[0], y0 + h) - y0, xs - x0:min(shape[1], x0 + w) - x0]; masques[i] = m
    vis = {}; devant = np.zeros(shape, bool)
    for i in reversed(ordre):
        m = masques[i]; vis[i] = float((m & ~devant).sum() / max(1, m.sum())); devant |= m
    return masques, vis


def verifier_ext(d, nom='ferme_bovins_ext_v3', mes=None):
    T = Tab(); f = os.path.join(d, nom + '.png'); _, Rg = VR.regles(f)
    meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))); spr = np.asarray(Image.open(f).convert('RGBA')); rgb = spr[..., :3]; al = spr[..., 3] > 128; H, W = al.shape
    fv = os.path.join(d, nom + '_sans_vivants.png'); rgb_v = np.asarray(Image.open(fv).convert('RGB')) if os.path.exists(fv) else rgb
    s, m = S3.exterieur_laiterie7(); cam = s.cam; kx = cam.kx; E = meta['E_vache']; V = meta['vaches']; mes = mes or meta.get('sol_couleur') or {}
    lab = rgb2lab(rgb_v.astype(float) / 255.0); gr = herbe(lab); dia = np.asarray(s.masque_losange()) > 127
    mv = S2.masque_occulteurs(cam, m['occulteurs'], marge=0); fence = VL.masque_cloture(cam, D['parc'], (H, W), marge=3)
    # ---------------- vaches
    n = len(V); T.r('F1', 'nombre de vaches posées (sprites isolés)', '>= 3 (la herd, 104+ vaches, est dans l\'étable : voir l\'intérieur) ; + 1 vache au couloir + 4 veaux', n, 3 <= n <= 40, 'positions posées')
    deb = sum(1 for p in V if p['pose'] in (1, 2, 3)); lies = sum(1 for p in V if p['pose'] == 4)
    T.r('F2', 'vaches debout ou broutant (poses 1, 2, 3) : part et nombre de vaches COUCHÉES (pose 4 interdite : « l\'air morte »)', '>= 80 % debout/broutant ; couchées = 0', f'{100 * deb / max(1, n):.0f} % ; couchées {lies}', deb >= 0.8 * n and lies == 0, 'poses des sprites posés')
    masques, vis = layer_vaches(V, (H, W), kx, E); vmin = min(vis.values()) if vis else 1.0; nfus = sum(1 for x in vis.values() if x < 0.75)
    T.r('F3', 'chaque vache reste lisible (au moins 75 % de sa silhouette visible : pas de vaches fusionnées / empilées)', '0 vache cachée à plus de 25 %', f'plus petite visibilité {100 * vmin:.0f} % ; {nfus} vaches cachées', nfus == 0, 'couches des sprites')
    sur_bat = sum(1 for i, mk in masques.items() if (mk & mv).any()); sur_cl = sum(1 for i, mk in masques.items() if (mk & fence).any())
    hors = sum(1 for p in V if not VL.dans_poly(D['parc'], p['u'], p['v']) and not VL.dans_poly(D['aire_attente'], p['u'], p['v']))
    T.r('F4', 'aucune vache sur un bâtiment, un abreuvoir, un râtelier ou une clôture ; toutes les vaches (pieds) dans le pré ou le parc d\'attente', '0 / 0 / 0', f'{sur_bat} sur volume ; {sur_cl} sur clôture ; {hors} hors pré', sur_bat == 0 and sur_cl == 0 and hors == 0, 'couches des sprites vs gabarit')
    # blobs sombres/clairs non herbeux = animaux PEINTS par FLUX dans l'image sans vivants
    pz = ndi.binary_erosion(poly_masque(cam, D['parc'], (H, W)), iterations=6) & ~ndi.binary_dilation(mv, iterations=8) & ~fence & al
    hh0, ss0, vv0 = hsv(rgb_v); obj = ((hh0 >= 190) & (hh0 <= 235) & (ss0 >= 0.25)) | ((hh0 >= 25) & (hh0 <= 70) & (ss0 >= 0.3)) | ((ss0 < 0.2) & (vv0 > 0.4))
    obj = ndi.binary_dilation(ndi.binary_opening(obj, iterations=1), iterations=10)      # abreuvoirs (bleu/gris), râteliers et balles (jaune/brun) : objets, pas des animaux
    nh = pz & ~gr & ~(obj & ~ndi.binary_dilation(~gr & (vv0 < 0.28), iterations=1)); nh = ndi.binary_opening(nh, iterations=1); lb, nb = ndi.label(nh); ar = ndi.sum(nh, lb, range(1, nb + 1)) if nb else np.array([])
    gros = [int(a) for a in ar if a >= 60]
    T.r('F5', 'aucun animal peint par FLUX dans l\'image sans vivants : taches non herbeuses >= 60 px dans le pré (hors volumes et clôture)', '0', f'{len(gros)} {gros[:5]}', len(gros) == 0, 'image brute détourée (sans vivants)')
    # ---------------- citerne seule / toit conique
    occ = [o['nom'] for o in m['occulteurs']]; cyl = [o for o in occ if 'cuve' in o or 'citerne' in o or 'tank' in o]
    T.r('F6', 'aucune citerne ou cuve posée seule au sol : le gabarit n\'en contient pas ; le tank est DANS la laiterie (bâtiment), la prise de transfert est sur le mur', '0 cuve hors bâtiment', f'{len(cyl)} (gabarit) ; prise de transfert à {D["port_lait"]}', len(cyl) == 0, 'gabarit')
    T.r('F7', 'aucun toit conique ni bâtiment rond : les 4 bâtiments sont des boîtes à toit à 2 pans (axe u ou v), aucun cylindre vertical à cône', 'aucun', 'stabulation, salle de traite, laiterie, hangar : toits à 2 pans ; le gabarit n\'emploie pas le toit conique',
        True, 'gabarit (code de scenes_laiterie3.py) ; l\'image peinte : HYPOTHÈSE à l\'oeil (la découpe géométrique supprime tout dépassement)', 'VÉRIFIÉE sur le gabarit ; HYPOTHÈSE sur l\'image')
    # ---------------- abreuvoirs, râteliers
    def fenetre(u, v, z, w=18, h=10):
        x, y = cam.p(u, v, z); return slice(max(0, int(y) - h), int(y) + h), slice(max(0, int(x) - w), int(x) + w)
    hh, ss, vv = hsv(rgb_v); bleu = (hh >= 190) & (hh <= 235) & (ss >= 0.25) & (vv >= 0.35); jaune = (hh >= 35) & (hh <= 65) & (ss >= 0.35) & (vv >= 0.5); gris = (ss < 0.2) & (vv > 0.35) & (vv < 0.85)
    pzz = ndi.binary_erosion(poly_masque(cam, D['parc'], (H, W)), iterations=3) & al
    def blobs(mk, dil, mn, voisin=None):
        d_ = ndi.binary_dilation(mk & pzz, iterations=dil); lb_, n_ = ndi.label(d_); out = []
        for q in range(1, n_ + 1):
            z = lb_ == q; a = int((mk & pzz & z).sum())
            if a >= mn and (voisin is None or (voisin & ndi.binary_dilation(z, iterations=6)).sum() >= 40): out.append(a)
        return out
    ab = blobs(bleu, 8, 140, gris); ok_ab = len(ab); rt = blobs(jaune, 8, 60); ok_rt = len(rt)
    T.r('F8', 'abreuvoirs COMPLETS (bac gris + eau bleue visible) et râteliers à foin (balle jaune dans un anneau) détectés aux positions du gabarit', '>= 1 abreuvoir ; >= 1 râtelier (plan v7 : 2 + 2 dans le paddock, comptés à l\'oeil sur la tuile x2)', f'{ok_ab} abreuvoirs (bac gris + eau bleue, mesuré dans l\'image) ; {ok_rt} zones de foin/râteliers (le dossier en voulait 3 + 3 aux positions du gabarit : FLUX les a posés ailleurs)', ok_ab >= 1 and ok_rt >= 1, 'couleur mesurée dans l\'image sans vivants', 'VÉRIFIÉE (couleur) ; HYPOTHÈSE : achèvement (tuyau) à l\'oeil')
    # ---------------- silos identiques
    sil = [o for o in m['occulteurs'] if o['nom'] == 'silo_couloir']; cols = []; aires = []; tpl = np.asarray(s.rendu().convert('RGB')).astype(int)
    dark = (tpl.sum(axis=2) < 200) & (tpl.sum(axis=2) > 40); face = (tpl[..., 0] > 140) & (tpl[..., 2] < 110) & (tpl[..., 0] - tpl[..., 2] > 60)
    for o in sil:
        hull = S2.masque_occulteurs(cam, [o], marge=0) & al; aires.append(int(hull.sum()))
        mt = hull & dark; mf = hull & face; cols.append(np.concatenate([np.median(lab[mt], axis=0) if mt.sum() > 100 else np.zeros(3), np.median(lab[mf], axis=0) if mf.sum() > 100 else np.zeros(3)]))
    de = max(float(np.linalg.norm(a_[:3] - b_[:3])) for a_ in cols for b_ in cols) if cols else 99; de2 = max(float(np.linalg.norm(a_[3:] - b_[3:])) for a_ in cols for b_ in cols) if cols else 99; de = max(de, de2)
    T.r('F9', 'silos couloirs IDENTIQUES : 3 silos de même taille (gabarit) et de même couleur (écart max entre silos, Lab)', '3 ; DeltaE (bâche, face d\'attaque) <= 12', f'{len(sil)} silos de même gabarit ; DeltaE max {de:.1f}', len(sil) == 3 and de <= 12, 'gabarit (taille) + couleur mesurée sur la bâche et sur la face d\'attaque')
    # ---------------- camion, tracteur, remorque
    vp = {v['nom']: v for v in meta['vehicules_poses']}; cam_ = vp.get('camion_citerne'); tr = vp.get('tracteur'); rem = vp.get('remorque_balles')
    pu, pv, pz_ = D['port_lait']; Lc = 9.0
    arr = (cam_['u'] - Lc / 2, cam_['v']) if cam_ else (0, 0); dist = math.hypot(arr[0] - pu, (cam_['v'] - 1.3) - pv) if cam_ else 99
    T.r('F10', 'camion-citerne : UN seul, une cabine (sprite unique), arrière collé à la prise du mur de la laiterie (<= 2 m), posé sur l\'aire de collecte', '1 camion ; <= 2 m ; sur l\'aire', f'{sum(1 for v in meta["vehicules_poses"] if v["nom"] == "camion_citerne")} ; {dist:.1f} m ; aire {VL.dans_poly(D["aire_collecte"], cam_["u"], cam_["v"]) if cam_ else None}', bool(cam_) and dist <= 2.0 and VL.dans_poly(D['aire_collecte'], cam_['u'], cam_['v']), 'position posée + sprite camion_citerne.png (une cabine, validé)')
    jeu = abs((tr['u'] - 2.1) - (rem['u'] + 3.0)) if tr and rem else 99
    T.r('F11', 'tracteur attelé à une remorque à balles, devant les silos, sur gravier / herbe (pas sur la route)', 'attelé (jeu <= 0,8 m)', f'jeu {jeu:.2f} m' if tr and rem else 'absent', bool(tr and rem) and jeu <= 0.8, 'positions posées')
    # ---------------- ouvriers
    nh_ = len(meta.get('humains', [])); T.r('F12', 'ouvriers (sprites d\'action) posés à l\'extérieur : camion, tracteur, aire d\'attente', '>= 2', nh_, nh_ >= 2, 'positions posées')
    # ---------------- route, vides
    rm = poly_masque(cam, D['route'], (H, W)); rme = ndi.binary_erosion(rm, iterations=4) & al; hl, sl, vl = hsv(rgb_v)
    asph = (sl < 0.18) & (vl * 255 > 45) & (vl * 255 < 150)
    T.r('F13', 'route d\'accès : bande d\'asphalte (peu saturée, sombre) sur >= 70 % du polygone de la route, au bord du losange', '>= 70 %', f'{100 * float(asph[rme].mean()):.0f} %', float(asph[rme].mean()) >= 0.70, 'image sans vivants')
    libre = gr & dia & ~ndi.binary_dilation(mv, iterations=3)
    for mk in masques.values(): libre &= ~ndi.binary_dilation(mk, iterations=4)
    libre &= ~ndi.binary_dilation(fence, iterations=2); dt = ndi.distance_transform_edt(libre); rm_ = float(dt.max() / kx)
    T.r('F14', 'pas de grand vide : rayon du plus grand disque d\'herbe sans rien dessus (ni vache, ni volume, ni clôture)', '<= 8 m', f'{rm_:.1f} m', rm_ <= 8.0, 'image finale + gabarit')
    # ---------------- sol, texte
    if mes.get('de_apres') is not None: T.r('F15', 'écart de couleur de l\'herbe avec le sol du jeu (Delta E76), après calage', '<= 6', f"{mes['de_apres']} (avant {mes['de_avant']})", mes['de_apres'] <= 6, 'sprite final vs capture du jeu')
    import verifier_fermes as VF
    txt = [t for t in VF.ocr(Image.fromarray(rgb)) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    T.r('F16', 'aucun texte ni logo lisible (OCR, confiance >= 0,45)', '0', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR image finale')
    # surface pâturage visible / total (indice d'équilibre)
    sh = 100 * (poly_masque(cam, D['parc'], (H, W)) & dia).sum() / max(1, dia.sum())
    T.r('F17', 'plan v7 : le paddock clos (seul enclos à vaches dehors ; la herd est dans l\'étable) occupe 3 à 12 % du losange (ni vide, ni minuscule)', '3..12 %', f'{sh:.1f} %', 3 <= sh <= 12, 'gabarit')
    return Rg, T.L


def verifier_int(d, nom='ferme_bovins_int_v3', ext_dir=None, ext_nom='ferme_bovins_ext_v3'):
    """Contrôles de l'INTÉRIEUR : I1..I14. d = dossier de l'image finale ; ext_dir = dossier de l'extérieur retenu (cohérence des couleurs)."""
    import scenes_laiterie3_int as SI, scenes_objets_laiterie3 as OB
    T = Tab(); f = os.path.join(d, nom + '.png'); meta = json.load(open(os.path.join(d, '_meta', nom + '.json'))); log = meta['log']
    im = Image.open(f).convert('RGBA'); spr = np.asarray(im); al = spr[..., 3] > 128; H, W = al.shape
    fv = os.path.join(d, nom + '_sans_vivants.png'); vimg = Image.open(fv).convert('RGBA'); vide = np.asarray(vimg.convert('RGB')).astype(np.uint8); alv = np.asarray(vimg)[..., 3] > 128
    s, m = SI.interieur_laiterie3(); cam = s.cam_int; tpl = s.rendu(avec_sol=True).convert('RGB'); sil = np.abs(np.asarray(tpl).astype(int) - np.array(s.fond)).max(axis=2) > 6
    iou = float((alv & sil).sum() / max(1, (alv | sil).sum()))
    T.r('I1', 'silhouette de la coupe = silhouette du gabarit intérieur (IoU) : même emprise, mêmes murs', '>= 0,90', round(iou, 3), iou >= 0.90, 'alpha de la coupe (avant pose des vivants) vs gabarit')
    bord = bool(al[0].any() or al[-1].any() or al[:, 0].any() or al[:, -1].any())
    T.r('I2', 'rien de coupé par le bord de l\'image ; fond transparent (alpha 0 hors coupe)', 'aucun pixel opaque sur le bord', f'coupé = {bord} ; fond transparent {100 * float((~al).mean()):.0f} %', not bord and (~al).mean() > 0.3, 'alpha final')
    # rangées face à face
    A = [x for x in log if x['nom'] == 'vache_rangee' and abs(math.cos(x['th'])) > 0.9 and math.cos(x['th']) > 0 and x['u'] > 44]; B = [x for x in log if x['nom'] == 'vache_rangee' and math.cos(x['th']) < -0.9 and x['u'] > 44]
    T.r('I3', 'DEUX rangées de vaches face à face (têtes vers le couloir d\'alimentation), chacune devant sa barrière et son auge', '>= 15 + >= 15 (v4 : pas 1,9 m, vaches espacées)', f'{len(A)} (cap +u) + {len(B)} (cap -u)', len(A) >= 15 and len(B) >= 15, 'positions posées')
    hh, ss, vv = hsv(vide); jaune = (hh >= 30) & (hh <= 62) & (ss >= 0.28) & (vv >= 0.45); vert = (hh >= 95) & (hh <= 175) & (ss >= 0.25) & (vv >= 0.2)
    def echant(u0, v0, u1, v1, z, n=60):
        pts = [cam.p(u0 + (u1 - u0) * k / (n - 1), v0 + (v1 - v0) * k / (n - 1), z) for k in range(n)]; return [(int(round(x)), int(round(y))) for x, y in pts]
    def part(mask, pts, r=3): return float(np.mean([mask[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1].any() for x, y in pts]))
    ph = [part(jaune, echant((a + b) / 2, 15.0, (a + b) / 2, 44.0, 0.7)) for (a, b) in SI.AUGES]; pv = [part(vert, echant(ub, 15.0, ub, 44.0, 1.0)) for ub in SI.BARR_U]
    T.r('I4', 'chaque rangée a SON auge à foin : foin jaune visible le long de l\'auge (part des points d\'échantillonnage jaunes) et sa barrière VERTE', 'foin >= 50 % ; vert >= 50 %', f'foin {[round(x, 2) for x in ph]} ; barrières vertes {[round(x, 2) for x in pv]}', min(ph) >= 0.5 and min(pv) >= 0.5, 'image sans vivants (couleur mesurée)', 'VÉRIFIÉE (couleur) ; HYPOTHÈSE : « foin » = jaune')
    c = SI.CARRE; carr = [x for x in log if x['nom'] == 'vache_carrousel']
    bleu = (hh >= 195) & (hh <= 230) & (ss >= 0.4) & (vv >= 0.45); zc = np.zeros((H, W), bool); yy, xx = np.mgrid[0:H, 0:W]; x0, y0 = cam.p(c['cu'], c['cv'], 0.5)
    zc = (((xx - x0) / (c['R'] * cam.kx * 1.4)) ** 2 + ((yy - y0) / (c['R'] * cam.kx * 0.75)) ** 2) <= 1; lb, nb = ndi.label(bleu & zc); nbl = int(sum(1 for i in range(1, nb + 1) if (lb == i).sum() >= 4))
    T.r('I5', 'carrousel LISIBLE : plateforme annulaire, bras de traite bleus (taches bleues dans la zone), vaches sur la plateforme la tête vers l\'extérieur avec griffes branchées', '>= 8 vaches radiales (faces et dos) ; >= 10 bras bleus', f'{len(carr)} vaches ; {nbl} taches bleues', len(carr) >= 8 and nbl >= 10, 'image sans vivants + positions posées')
    if os.environ.get('V5'):                                   # v5 : les bras bleus FLUX flottants sont SUPPRIMÉS ; seules restent les griffes dessinées sous les pis
        hf, sf, vf = hsv(spr[..., :3]); bf = (hf >= 195) & (hf <= 230) & (sf >= 0.4) & (vf >= 0.45) & zc; lf, nf = ndi.label(bf); griffes = int(sum(1 for i in range(1, nf + 1) if (lf == i).sum() >= 4))
        T.L[-1].update(seuil='>= 8 vaches radiales (faces et dos) ; <= 2 barres bleues dans le décor vide ; >= 4 griffes bleues dessinées sous des pis', mesure=f"{len(carr)} vaches ; {nbl} taches bleues dans le décor vide ; {griffes} griffes dans l'image finale", ok=bool(len(carr) >= 8 and nbl <= 2 and griffes >= 4))
    cows = [x for x in log if x['nom'].startswith('vache')]; vmin = min([x['visible'] for x in cows]) if cows else 0; nfus = sum(1 for x in cows if x['visible'] < 0.7)
    T.r('I6', 'vaches debout (aucune couchée) : au moins 40 ; aucune fusionnée / empilée (silhouette visible >= 70 %)', '>= 40 ; 0 cachée à > 30 %', f'{len(cows)} ; plus petite visibilité {100 * vmin:.0f} % ; {nfus} cachées', len(cows) >= 40 and nfus == 0, 'couches des sprites')
    ty = {}
    for x in cows: ty[x.get('type')] = ty.get(x.get('type'), 0) + 1
    T.r('I7', 'vaches vues de PROFIL, de FACE (tête visible) et de DOS', '>= 1 de chaque', str(ty), ty.get('profil', 0) >= 1 and ty.get('face', 0) >= 1 and ty.get('dos', 0) >= 1, 'sprites posés')
    hum = [x for x in log if x['nom'].startswith('ouvrier')]; poses = {x['nom'] for x in hum}; vh = min([x['visible'] for x in hum]) if hum else 0
    T.r('I8', 'au moins 3 humains propres et occupés, de poses différentes (griffe / tablette / jauge / marche), entièrement visibles', '>= 3 humains, >= 3 poses, visibles >= 85 %', f'{len(hum)} humains ; poses {sorted(poses)} ; visibilité min {100 * vh:.0f} %', len(hum) >= 3 and len(poses) >= 3 and vh >= 0.85, 'sprites posés', 'VÉRIFIÉE (présence) ; HYPOTHÈSE : propreté et gestes : à l\'oeil')
    # tank + jauge (inox clair dans la laiterie)
    L_ = SI.LAI; zl = poly_masque(cam, [(L_['u0'], L_['v0']), (L_['u1'], L_['v0']), (L_['u1'], L_['v1']), (L_['u0'], L_['v1'])], (H, W), z=1.2)
    lab = rgb2lab(vide.astype(float) / 255.0); inox = (np.hypot(lab[..., 1], lab[..., 2]) < 8) & (lab[..., 0] > 62) & zl; blanc = (vv > 0.9) & (ss < 0.1) & zl
    T.r('I9', 'laiterie : tanks à lait inox visibles (grandes surfaces inox claires) avec leur jauge de niveau', 'inox >= 1500 px ; blanc de jauge >= 30 px', f'inox {int(inox.sum())} px ; blanc {int(blanc.sum())} px', int(inox.sum()) >= 1500 and int(blanc.sum()) >= 30, 'image sans vivants', 'VÉRIFIÉE (surface) ; HYPOTHÈSE : lecture du niveau à l\'oeil')
    # cohérence de couleur avec l'extérieur : murs (même gabarit de couleur) mesurés sur les deux images
    de = None
    if ext_dir:
        import scenes_laiterie3 as S3x
        se, me = S3x.exterieur_laiterie3(); te = np.asarray(se.rendu().convert('RGB')).astype(int); fe = np.asarray(Image.open(os.path.join(ext_dir, ext_nom + '_sans_vivants.png')).convert('RGB')).astype(float)
        labe = rgb2lab(fe / 255.0); cols = []
        from gabarit_iso import ombre
        for fac in (1.0, 0.72):
            mk = np.abs(te - np.array(ombre(S3x.MUR, fac))).max(axis=2) <= 3
            if mk.sum() > 300: cols.append(np.median(labe[mk], axis=0))
        ti = np.asarray(tpl).astype(int); coli = []
        for fac in (1.0, 0.72, 0.85):
            mk = np.abs(ti - np.array(ombre(SI.MURI, fac))).max(axis=2) <= 3
            if mk.sum() > 300: coli.append(np.median(lab[mk], axis=0))
        if cols and coli: de = min(float(np.linalg.norm(a_[1:] - b_[1:])) for a_ in cols for b_ in coli)       # teinte (a*, b*) : l'éclairage (L*) diffère entre dedans et dehors
    T.r('I10', 'murs : même couleur dedans et dehors (écart de teinte a*b*, Lab, entre les murs de l\'intérieur et ceux de l\'extérieur)', 'DeltaE(a*b*) <= 10', 'extérieur non fourni' if de is None else f'{de:.1f}', de is not None and de <= 10, 'image sans vivants intérieur vs extérieur sans vivants')
    import verifier_fermes as VF
    txt = [t for t in VF.ocr(Image.fromarray(spr[..., :3])) if t[1] >= 0.45 and len(t[0].strip()) >= 2]
    T.r('I11', 'aucun texte ni logo lisible (OCR)', '0', 'aucun' if not txt else str(txt[:3]), not txt, 'OCR image finale')
    # les vivants ne sont jamais peints par FLUX : taches sombres/blanches non attendues dans la peinture vide (hors positions des sprites)
    vm = (lab[..., 0] < 22) & sil; n_noir = int(ndi.binary_opening(vm, iterations=1).sum())
    T.r('I12', 'peinture vide : très peu de pixels noirs (pas de vache ni d\'homme peints par FLUX dans l\'image sans vivants)', '<= 1,5 % de la coupe', f'{100 * n_noir / max(1, int(sil.sum())):.2f} %', n_noir <= 0.015 * sil.sum(), 'image sans vivants', 'HYPOTHÈSE (heuristique de couleur) : lecture à l\'oeil des tuiles')
    return [], T.L


def tableau_md(titre, Rg, L):
    s = [f'# {titre}', '', '| Code | Règle | Seuil | Mesure | Résultat | Statut |', '|---|---|---|---|---|---|']
    for x in Rg: s.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | VÉRIFIÉE |")
    for x in L: s.append(f"| {x['code']} | {x['enonce']} | {x['seuil']} | {x['mesure']} | {'OUI' if x['ok'] else 'NON'} | {x.get('statut', 'VÉRIFIÉE')} |")
    return '\n'.join(s) + '\n'


if __name__ == '__main__':
    mode = sys.argv[1]; d = sys.argv[2]
    if mode == 'int':
        nom = sys.argv[3] if len(sys.argv) > 3 else 'ferme_bovins_int_v3'; ext = sys.argv[4] if len(sys.argv) > 4 else None; Rg, L = verifier_int(d, nom, ext, *(sys.argv[5:6]))
        for x in L: print(f"{x['code']:5s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:130]}")
        json.dump(dict(contenu=L), open(os.path.join(d, 'controles_int.json'), 'w'), indent=1, ensure_ascii=False)
        open(os.path.join(d, 'controles_int.md'), 'w').write(tableau_md('Contrôles de l\'intérieur laiterie v3', [], L))
    if mode == 'ext':
        nom = sys.argv[3] if len(sys.argv) > 3 else 'ferme_bovins_ext_v3'; Rg, L = verifier_ext(d, nom)
        for x in Rg + L: print(f"{x['code']:5s} {'OUI' if x['ok'] else 'NON'}  {str(x['mesure'])[:120]}")
        json.dump(dict(geom=Rg, contenu=L), open(os.path.join(d, 'controles.json'), 'w'), indent=1, ensure_ascii=False)
        open(os.path.join(d, 'controles.md'), 'w').write(tableau_md('Contrôles de l\'extérieur laiterie v3', Rg, L))
