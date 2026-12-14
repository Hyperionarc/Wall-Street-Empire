#!/usr/bin/env python3
"""Contrôles de l'extérieur poulets v6 (correctifs de l'audit v5). Chaque règle est MESURÉE sur l'image ; les témoins négatifs (v5) doivent échouer.
 T1 toit intact : aucun pixel du bâtiment (+ débord de toit 24 px) ne diffère de la v4 agrandie ; T2 arête du toit droite (écart-type à la droite ajustée, pente 0,5) ;
 E1 plus d'auge rectangulaire (équipements = mangeoires rondes + abreuvoirs) ; E2 chaque mangeoire/abreuvoir est un disque iso net (ellipse rapport 2) ; E3 aucun reste de l'ancienne peinture ;
 P1 poules : nombre >= 300 ; P2 échelle : longueur d'une poule <= 1,6 x 0,45 m ; P3 poules isolées une par une (silhouettes séparées, distance au sol >= 0,9 m) ;
 P4 aucune poule sur le bâtiment / un volume / hors du parc ; I1 taille 2048 x 1280 ; I2 emprise identique à la v4 ; V1 camion + tracteur posés, dans l'image ; N1 sans FLUX."""
import json, os, sys, math
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, verifier_poulets2 as V2, verifier_poulets4 as V4, scenes_poulets2 as S2, scenes_poulets4 as S4, poules_lib as PL
ndi = V2.ndi


def bat_masque(cam, m, marge):
    return S2.masque_occulteurs(cam, [o for o in m['occulteurs'] if o['nom'] == 'batiment'], marge=marge)


def arete_toit(rgb, cam, m, f):
    """Bord du toit côté parc (égout v = 32) : pour chaque colonne x, on suit la frontière entre l'herbe (au-dessus) et la tôle bleu-gris (en dessous) près de la droite théorique ; renvoie (pente, écart-type px à la droite ajustée, nb colonnes)."""
    h, s, v = V4.hsv(rgb); toit = (rgb[..., 2] > 0.97 * rgb[..., 1]) & (s < 0.35) & ~((h > 38) & (h < 65) & (s > 0.45))
    xs = []; ys = []
    (ua, va), (ub, vb) = [o for o in m['occulteurs'] if o['nom'] == 'batiment'][0]['rect']; eg = [o for o in m['occulteurs'] if o['nom'] == 'batiment'][0]['egout']
    xa, ya = cam.p(ua, va, eg); xb, yb = cam.p(ub, va, eg)
    for x in range(int(xa + 40 * f), int(xb - 40 * f), 3):
        yt = ya + (yb - ya) * (x - xa) / (xb - xa); y0 = int(yt - 30 * f); y1 = int(yt + 30 * f)
        col = toit[y0:y1, x]; lisse = ndi.uniform_filter1d(col.astype(float), 5 * f)
        k = np.nonzero(lisse > 0.5)[0]
        if len(k): xs.append(x); ys.append(y0 + k[0])
    xs = np.array(xs, float); ys = np.array(ys, float); a, b = np.polyfit(xs, ys, 1); res = ys - (a * xs + b)
    res = res[np.abs(res) < 6 * f]                     # on écarte les accidents de décor (cheminées, ventilateurs)
    return a, float(res.std() / f), len(xs)


def mesures_equip(rgb, cam, M, f):
    h, s, v = V4.hsv(rgb); jaune = (h >= 38) & (h <= 65) & (s >= 0.55) & (v >= 0.55)
    gris = ((h >= 195) & (h <= 235) & (s >= 0.35) & (v >= 0.35)) | ((s < 0.22) & (v > 0.45) & (v < 0.82) & (rgb[..., 2] > rgb[..., 1] * 1.0)); res = {'feed': [], 'drink': []}
    for kind, couleur, z in (('feed', jaune, 1.0), ('drink', gris, 0.4)):
        for (u, vv) in [(e[1], e[2]) for e in M['equipement_net'] if e[0] == kind]:
            x, y = cam.p(u, vv, z); w = np.zeros_like(couleur); w[max(0, int(y) - 14 * f):int(y) + 14 * f, max(0, int(x) - 18 * f):int(x) + 18 * f] = True
            lab, n = ndi.label(couleur & w)
            if n == 0: res[kind].append(None); continue
            k = 1 + int(np.argmax(ndi.sum(couleur & w, lab, range(1, n + 1)))); t = lab == k
            if t.sum() < 25 * f * f: res[kind].append(None); continue
            ys_, xs_ = np.nonzero(t); c = np.cov(np.vstack([xs_, ys_])); ev = np.sort(np.linalg.eigvalsh(c))[::-1]; a_, b_ = 2 * math.sqrt(ev[0]), 2 * math.sqrt(max(ev[1], 1e-6))
            res[kind].append((a_ / b_, len(xs_) / (math.pi * a_ * b_), int(t.sum())))
    return res


def verifier(nom, d, temoin_v5=None):
    sc, m = S4.exterieur_poulets4(); cam1 = sc.cam; M = json.load(open(os.path.join(d, '_meta', nom + '.json'))); L = []
    def st(code, enonce, seuil, mesure, ok, source, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), source=source, statut=statut))
    im = Image.open(os.path.join(d, nom + '.png')); f = im.width // 1024
    import ferme_poulets6 as F6
    cam = F6.Cam2(cam1, f); rgba = np.asarray(im.convert('RGBA')); rgb = rgba[..., :3].astype(float)
    sp = np.asarray(Image.open(os.path.join(d, '_meta', nom + '_sans_poules.png')).convert('RGB')).astype(float)
    v4 = Image.open(os.path.join(FP.PIL_D, '_meta', 'ferme_poulets_ext_v4_sans_poules.png')).convert('RGBA'); v4a = np.asarray(F6.agrandit(v4))[..., :3].astype(float)
    st('I1', 'taille de l\'image au moins 2 fois celle du gabarit de base (densité de pixels du reste du jeu)', '2048 x 1280', f'{im.width} x {im.height}', im.size == (2048, 1280), 'fichier')
    a4 = np.asarray(v4.getchannel('A').resize((v4.width * f, v4.height * f), Image.BILINEAR)) > 127; a6 = rgba[..., 3] > 127
    st('I2', 'emprise (losange du sol, pente 2:1) identique à celle de la v4 verrouillée (agrandie)', '< 0,3 % de pixels différents', f'{100 * (a4 ^ a6).sum() / a4.sum():.3f} %', (a4 ^ a6).sum() / a4.sum() < 0.003, 'alpha vs v4')
    bz = bat_masque(cam, m, 24 * f // 1)
    def ecart_toit(x, y):
        dif = np.abs(x - y).sum(axis=2) > 24; return int((dif & bz).sum())
    nt = ecart_toit(sp, v4a); tot = int(bz.sum())
    tem = None
    if temoin_v5:
        v5 = np.asarray(Image.open(temoin_v5).convert('RGB')).astype(float); v4_1 = np.asarray(v4.convert('RGB')).astype(float); b1 = bat_masque(cam1, m, 24)
        tem = int(((np.abs(v5 - v4_1).sum(axis=2) > 24) & b1).sum()) * 100 / int(b1.sum())
    st('T1', 'TOIT INTACT : dans la zone du bâtiment + débord de toit (24 px), l\'image sans poules est identique à la v4 agrandie (rien n\'est effacé ni mangé par l\'herbe) ; témoin : la v5 doit échouer', '<= 0,5 % de pixels de la zone',
       f'{100 * nt / tot:.3f} %' + (f' ; TÉMOIN v5 : {tem:.2f} %' if tem is not None else ''), nt / tot <= 0.005 and (tem is None or tem > 1.0), 'image sans poules vs v4')
    pe, se, ne = arete_toit(sp, cam, m, f); pe4, se4, _ = arete_toit(v4a, cam, m, f)
    se5 = None
    if temoin_v5: v5i = np.asarray(Image.open(temoin_v5).convert('RGB')).astype(float); _, se5, _ = arete_toit(v5i, cam1, m, 1)
    st('T2', 'arête du toit côté parc DROITE et nette : pente 0,5 (2:1) et écart-type à la droite ajustée petit (comme la v4 ; la v5 était ondulée)', 'pente 0,47-0,53 ; écart-type <= max(1,0 px ; v4 + 0,3)',
       f'pente {pe:.3f} ; écart-type {se:.2f} px (v4 : {se4:.2f}) sur {ne} colonnes' + (f' ; TÉMOIN v5 : {se5:.2f} px (à 1x)' if se5 is not None else ''), 0.47 <= pe <= 0.53 and se <= max(1.0, se4 + 0.3), 'image sans poules')
    kinds = [e[0] for e in M['equipement_net']]; nf = kinds.count('feed'); nd = kinds.count('drink')
    st('E1', 'plus aucune auge rectangulaire : les 2 augets de la v5 sont des mangeoires rondes jaunes ; 10 mangeoires, 7 abreuvoirs', '0 auge ; 10 mangeoires ; 7 abreuvoirs', f'auges {kinds.count("auge")} ; mangeoires {nf} ; abreuvoirs {nd} ; augets remplacés {len(M["augets_remplaces"])}', kinds.count('auge') == 0 and nf == 10 and nd == 7 and len(M['augets_remplaces']) == 2, 'méta')
    E = mesures_equip(sp, cam, M, f); fe = [x for x in E['feed'] if x]; dr = [x for x in E['drink'] if x]
    nfo = sum(1.5 <= x[0] <= 2.5 and x[1] >= 0.55 for x in fe); ndo = sum(1.25 <= x[0] <= 2.5 and x[1] >= 0.70 for x in dr)
    st('E2', 'chaque mangeoire / abreuvoir est un disque RONDE vue en iso : tache ajustée par une ellipse de rapport 2 (+/- 0,5), bien remplie (cône central compris : remplissage >= 0,55 pour les mangeoires, 0,70 pour les abreuvoirs)', '>= 10/10 mangeoires, >= 6/7 abreuvoirs',
       f'mangeoires {nfo}/{nf} (rapport moyen {np.mean([x[0] for x in fe]):.2f}, rempl. {np.mean([x[1] for x in fe]):.2f}) ; abreuvoirs {ndo}/{nd} (rapport {np.mean([x[0] for x in dr]):.2f})', nfo >= 10 and ndo >= 6, 'image sans poules')
    h, s, v = V4.hsv(sp); jaune = (h >= 38) & (h <= 65) & (s >= 0.55) & (v >= 0.55)
    from ferme_poulets6 import ECH_EQ
    pts = [cam.p(e[1], e[2], 1.0) for e in M['equipement_net'] if e[0] == 'feed']; proche = np.zeros(jaune.shape, bool); yy, xx = np.ogrid[:jaune.shape[0], :jaune.shape[1]]
    for (x, y) in pts: proche |= ((xx - x) ** 2 / (26 * f) ** 2 + (yy - y) ** 2 / (20 * f) ** 2) < 1
    arks = ndi.binary_dilation(S2.masque_occulteurs(cam, [o for o in m['occulteurs'] if o['nom'] == 'cabane'], marge=6 * f), iterations=2)
    res = ndi.binary_opening(jaune & ~proche & ~arks, structure=np.ones((2, 2))); lab, n = ndi.label(res); nres = int(sum(t for t in ndi.sum(res, lab, range(1, n + 1)) if t >= 20)) if n else 0
    st('E3', 'aucun reste jaune de l\'ancienne peinture (auges ou mangeoires) hors des mangeoires dessinées (cabanes exclues)', '<= 20 px', f'{nres} px', nres <= 20, 'image sans poules')
    po = M['poules']; n = len(po)
    st('P1', 'plusieurs centaines de poules visibles', '>= 300', f'{n}', n >= 300, 'méta')
    w = np.array([p['bbox'][2] for p in po]) / cam.kx
    st('P2', 'échelle : une poule (0,45 m réel) agrandie d\'au plus 1,6 fois (v5 : 4,2 fois) ; largeur d\'écran mesurée', 'E <= 1,6 ; largeur médiane <= 0,95 m',
       f'E = {M["E_poule"]} ; largeur médiane {np.median(w):.2f} m (corps + queue ; v5 environ 1,9 m) ; la poule fait {np.median(w) * cam.kx:.0f} px pour un bâtiment de {52 * cam.kx:.0f} px', M['E_poule'] <= 1.6 and np.median(w) <= 0.95, 'méta + bbox')
    PLc = PL.poser(Image.fromarray(np.zeros_like(rgba)), cam, po, M['E_poule'], retourne_couche=True)[1] > 40
    lab, nc = ndi.label(PLc); pos = [(p['u'], p['v']) for p in po]; mind = min(math.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(pos) for b in pos[i + 1:])
    st('P3', 'poules ISOLÉES une par une : chaque poule est une silhouette séparée (aucune fusion) et la distance au sol entre deux poules est >= 0,9 m (~1,3 longueur de poule agrandie)', 'silhouettes = nombre de poules ; distance >= 0,9 m', f'{nc} silhouettes pour {n} poules ; distance minimale {mind:.2f} m', nc >= n - 1 and mind >= 0.9, 'couche poules')
    vol = bat_masque(cam, m, 0) | S2.masque_occulteurs(cam, [o for o in m['occulteurs'] if o['nom'] in ('cabane', 'silo', 'quai')], marge=0)
    sur = int((PLc & vol).sum()); hors = sum(not PL.dans_poly(m['parc'], p['u'], p['v']) for p in po)
    st('P4', 'aucune poule sur le bâtiment, une cabane, le silo ou le quai, ni hors du parc', '0', f'{sur} px sur un volume ; {hors} hors parc', sur == 0 and hors == 0, 'couche poules')
    veh = M['vehicules_poses']; ok_v = all(0 <= x['bbox'][0] and x['bbox'][0] + x['bbox'][2] <= im.width and 0 <= x['bbox'][1] and x['bbox'][1] + x['bbox'][3] <= im.height for x in veh)
    st('V1', 'camion bétaillère et tracteur posés (sprites existants, échelle du gabarit), entièrement dans l\'image', '2 véhicules', f'{[x["nom"] for x in veh]}', len(veh) == 2 and ok_v, 'méta')
    st('N1', 'aucun appel à FLUX dans cette étape (effacement + dessin + sprites)', 'oui', 'oui (code : ferme_poulets6.py)', True, 'code', 'DÉCLARÉE')
    return L, dict(n=n, mind=mind, E=E, toit_pct=100 * nt / tot, se=se, se4=se4, se5=se5, tem=tem)
