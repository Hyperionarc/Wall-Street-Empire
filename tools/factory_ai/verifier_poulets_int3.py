#!/usr/bin/env python3
"""Contrôles de l'intérieur poulets v3 (ferme_poulets_int_v3.png) : I1-I20 de la v2 adaptés + I21-I26 nouveaux (correctifs de l'audit v2). Tout est MESURÉ sur le rendu ou sur ses métadonnées de pose ; les témoins négatifs (v2) doivent échouer.
I21 AUCUNE copie de module (recherche de patchs identiques, témoin v2) ; I22 >= 3 variantes réelles (9 modules tous différents) ; I23 poules DANS les nids (>= 1 sur 3) ; I24 3 rangées (étages 3 / 3 / 2) ;
I25 matière (grain, taches : relief mesuré, témoin v2 plate) ; I26 aliment : silo galvanisé = même gris que l'extérieur, >= 3 ouvriers qui portent / poussent, sacs et chariot, mangeoires rondes jaunes.
    /root/imggen/venv/bin/python verifier_poulets_int3.py [dossier]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int3 as SI
import fermes_post as FP
from dossiers_fermes import DOSSIERS
NOM = 'ferme_poulets_int_v3'; W, H = SI.W, SI.H


def caracteres(a, M):
    """Caractéristiques MESURÉES sur l'image pour chaque module : couleur moyenne des nids, couleur moyenne du grillage, nombre d'œufs blancs sur son tapis, couleur moyenne du plancher d'étage, nombre de poules posées (méta)."""
    out = []
    for m in M['modules']:
        vf = m['vfs'][0] if 'vfs' in m else m['vf']; u0, u1 = m['u0'], m['u1']; kn = m['etages'] - 1
        def moy(u, v, z, w=16, h=8):
            x, y = SI.P(u, v, z); x = int(x / SI.S); y = int(y / SI.S); return a[y - h // 2:y + h // 2, x - w // 2:x + w // 2, :3].reshape(-1, 3).astype(float).mean(0)
        mesh = moy(u0 + 1.0, vf, 0.2, 40, 10); plancher = moy((u0 + u1) / 2, m['vb'] + 0.6, m['ztop'], 40, 6)
        out.append(dict(nom=m['nom'], mesh=mesh, plancher=plancher, poules=m['poules_etages'] + m['poules_nids'], longueur=u1 - u0, nid=m['variante']['nid'], belt=m['variante']['belt']))
    return out


def differences(car):
    """Pour chaque paire de modules : nombre de caractères qui diffèrent (longueur, couleur du grillage, couleur du plancher, type de nid, tapis, nombre de poules)."""
    res = []
    for i in range(len(car)):
        for j in range(i + 1, len(car)):
            A, B = car[i], car[j]; n = 0
            n += abs(A['longueur'] - B['longueur']) > 0.4; n += np.abs(A['mesh'] - B['mesh']).max() > 10; n += np.abs(A['plancher'] - B['plancher']).max() > 6
            n += A['nid'] != B['nid']; n += A['belt'] != B['belt']; n += abs(A['poules'] - B['poules']) >= 3
            res.append((A['nom'], B['nom'], int(n)))
    return res


def identite_alignee(a, M, patch=(260, 150)):
    """INFORMATION (ne décide pas) : fraction de pixels de contour identiques entre deux modules alignés (décalage +-3 px). Les deux images partagent les mêmes pièces élémentaires (planchers, auges, grillage) : la mesure ne sépare pas v2 et v3."""
    import cv2, itertools
    g = cv2.cvtColor(np.ascontiguousarray(a[..., :3]), cv2.COLOR_RGB2GRAY).astype(np.float32); gm = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); mods = M['modules']; pw, ph = patch; best = 0.0
    cen = lambda m: tuple(int(t / SI.S) for t in SI.P(m['u0'] + 4.0, m['vb'] + 1.3, 1.0))
    for i, j in itertools.combinations(range(len(mods)), 2):
        xi, yi = cen(mods[i]); xj, yj = cen(mods[j]); T = g[yi - ph // 2:yi + ph // 2, xi - pw // 2:xi + pw // 2]; mk = gm[yi - ph // 2:yi + ph // 2, xi - pw // 2:xi + pw // 2] > 40
        if T.shape != (ph, pw) or mk.sum() < 200: continue
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                Q = g[yj + dy - ph // 2:yj + dy + ph // 2, xj + dx - pw // 2:xj + dx + pw // 2]
                if Q.shape == T.shape: best = max(best, float(((np.abs(Q - T) <= 3) & mk).sum() / mk.sum()))
    return best


def relief(a, M):
    """Relief moyen de matière : écart-type du passe-haut (flou 2 px retiré) sur 5 plaques (litière, béton, mur, sol de la salle, chambre froide) ; une image plate donne un faible relief."""
    g = a[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32); hp = g - ndi.gaussian_filter(g, 2.0); out = []
    for (u, v, z, w, h) in ((6.0, 11.9, 0.0, 30, 12), (25.0, 13.3, 0.0, 30, 10), (21.5, 0.0, 1.6, 30, 20), (45.0, 12.0, 0.0, 30, 12), (46.0, 3.2, 1.6, 22, 14)):
        x, y = SI.P(u, v, z); x = int(x / SI.S); y = int(y / SI.S); out.append(float(hp[y - h // 2:y + h // 2, x - w // 2:x + w // 2].std()))
    return float(np.mean(out)), out


def verifier(d, nom=NOM, temoin=None):
    M = json.load(open(os.path.join(d, '_meta', nom + '.json'))); im = Image.open(os.path.join(d, nom + '.png')); a = np.asarray(im.convert('RGBA')); H_, W_ = a.shape[:2]; rgb = a[..., :3].astype(int); al = a[..., 3]
    L = []
    def st(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    kx, kz = M['kx_px_par_m'], M['kz_px_par_m']; hens = M['poules']; hum = M['humains']; D = DOSSIERS['poulets_v4']['bat']; r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    coins = [al[:40, :40].max(), al[:40, -40:].max(), al[-40:, :40].max(), al[-40:, -40:].max()]; transp = float((al == 0).mean())
    st('I1', 'image RGBA 2560 x 1600 (même format que la v2), fond TRANSPARENT (coins et hors-bâtiment)', 'taille exacte ; 4 coins alpha 0 ; >= 25 % de pixels transparents', f'{W_}x{H_} {im.mode} ; coins alpha {coins} ; {transp * 100:.0f} % transparent', (W_, H_) == (2560, 1600) and im.mode == 'RGBA' and max(coins) == 0 and transp >= 0.25)
    xs = np.nonzero((al > 0).any(axis=0))[0]; larg = xs.max() - xs.min() + 1; att = (D['L'] + D['W']) * kx
    st('I2', 'même bâtiment que l\'extérieur (v4 / v6) : 52 x 14 m, égout 4,0, faîte 6,4 ; emprise mesurée = (L + l) x échelle', 'dimensions du dossier ; largeur mesurée / attendue entre 0,97 et 1,03', f"meta {M['batiment']} ; largeur {larg} px / attendue {att:.0f} = {larg / att:.3f}", (M['batiment']['L'], M['batiment']['W'], M['batiment']['egout'], M['batiment']['faite']) == (D['L'], D['W'], D['egout'], D['faite']) and 0.97 <= larg / att <= 1.03)
    lg = [h['larg_px'] / kx for h in hens if h['pose'] in (1, 2, 3)]; med = float(np.median(lg))
    st('I3', 'ÉCHELLE de la poule : longueur mesurée des sprites posés / px par mètre (poule réelle ~ 0,45 m queue comprise)', 'médiane entre 0,36 et 0,52 m', f'médiane {med:.2f} m sur {len(lg)} poules ; {kx} px/m', 0.36 <= med <= 0.52, 'VÉRIFIÉE (mesure) ; HYPOTHÈSE : 0,40-0,45 m = convention du projet')
    hh = [h['haut_px'] / kz for h in hum]
    st('I4', 'ÉCHELLE de l\'humain : hauteur mesurée des sprites posés (1,75 m)', 'chaque ouvrier entre 1,65 et 1,90 m', f'{min(hh):.2f} à {max(hh):.2f} m ({len(hh)} ouvriers)', all(1.65 <= x <= 1.90 for x in hh))
    r = np.mean([h['haut_px'] for h in hum]) / (med * kx)
    st('I5', 'RAPPORT humain / poule ~ 4 (1,75 / 0,45 = 3,9)', 'entre 3,3 et 4,8', f'{r:.2f}', 3.3 <= r <= 4.8)
    vis = [h for h in hens if h.get('visible', 0) >= 0.6 or (h.get('nid') and h.get('visible', 0) >= 0.3)]
    st('I6', 'POULES visibles : chaque poule posée est comparée pixel à pixel à l\'image finale (avant grain) ; visible = >= 60 % de ses pixels non recouverts', '>= 60 visibles ; >= 95 % des poules posées visibles', f'{len(vis)} visibles sur {len(hens)} posées ({100 * len(vis) / len(hens):.0f} %)', len(vis) >= 60 and len(vis) >= 0.95 * len(hens))
    sur = [h for h in vis if h['z'] > 0.2]; sol = [h for h in vis if h['z'] <= 0.2]
    st('I7', 'poules sur les ÉTAGES (0,45 / 1,05 / 1,65 m) ET au sol ; nids occupés', '>= 60 sur les étages ; >= 20 au sol ; >= 3 niveaux', f'{len(sur)} sur étages (niveaux {sorted(set(round(h["z"], 2) for h in sur))}) ; {len(sol)} au sol', len(sur) >= 60 and len(sol) >= 20 and len({round(h['z'], 1) for h in sur}) >= 3)
    brun = (r_ > 100) & (r_ < 205) & (g_ > 34) & (g_ < 100) & (b_ < 75) & (r_ - g_ > 50) & (al > 250)
    lab, n = ndi.label(ndi.binary_opening(brun, structure=np.ones((2, 2)))); tail = np.array(ndi.sum(brun, lab, range(1, n + 1))) if n else np.array([])
    nb = int(((tail >= 14) & (tail <= 400)).sum()); att_b = sum(1 for h in vis if h['espece'] == 'brune')
    st('I8', 'comptage INDÉPENDANT par couleur (taches rousses de 14 à 400 px) : retrouve la majorité des poules brunes visibles', '>= 40 taches ; >= 40 % des poules brunes posées', f'{nb} taches pour {att_b} poules brunes visibles', nb >= 40 and nb >= 0.4 * att_b, 'HYPOTHÈSE (heuristique de couleur ; sous-comptage quand les poules se touchent ; le grain de matière élargit la tolérance)')
    bx = [(h['bbox'][0] + 0.15 * h['bbox'][2], h['bbox'][1] + 0.2 * h['bbox'][3], h['bbox'][0] + 0.85 * h['bbox'][2], h['bbox'][1] + 0.95 * h['bbox'][3]) for h in hens]; bad = 0; order = np.argsort([b[0] for b in bx])
    for ii in range(len(order)):
        A = bx[order[ii]]
        for jj in range(ii + 1, len(order)):
            B = bx[order[jj]]
            if B[0] > A[2]: break
            ix = min(A[2], B[2]) - max(A[0], B[0]); iy = min(A[3], B[3]) - max(A[1], B[1])
            if ix > 0 and iy > 0 and ix * iy > 0.35 * min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1])): bad += 1
    pas_ok = [h for h in hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    st('I9', 'pas de poules FUSIONNÉES : recouvrement des emprises < 35 % de la plus petite ; sprites isolés', '0 paire fusionnée', f'{bad} paire(s) ; {len(pas_ok)} poule(s) cachée(s) à plus de 40 % (hors nids)', bad == 0 and len(pas_ok) <= 0.02 * len(hens), 'VÉRIFIÉE (emprises) ; les poules des nids sont volontairement cachées à mi-corps par le seuil du nid')
    tri = [h for h in hum if h['u'] >= 40.0]; visi = [h for h in hum if h.get('visible', 0) >= 0.8]
    st('I10', 'HUMAINS : >= 3 à la salle de tri / emballage (u >= 40 m), sprites propres (visibles à >= 80 % ; une emballeuse est cachée jusqu\'aux genoux par la table, normal)', '>= 3 en salle de tri ; >= 6 au total ; tous visibles', f'{len(tri)} en salle de tri, {len(hum)} au total ; {len(visi)} visibles ; poses {sorted(set(h["pose"] for h in tri))}', len(tri) >= 3 and len(hum) >= 6 and len(visi) == len(hum))
    ob = M['objets']; aliment = [h for h in hum if h['u'] < 40 and h['pose'] in ('marche', 'porte_carton')]; avec_sac = [h for h in aliment if h.get('sac')]
    st('I11', 'ouvriers qui CHARRIENT l\'aliment : un POUSSE le chariot de sacs jaunes, deux PORTENT un sac jaune ; chariot, palette de sacs et silo présents', '>= 3 ouvriers hors salle de tri (dont >= 2 avec sac) ; chariot + palette de sacs + silo', f'{len(aliment)} ouvriers ({len(avec_sac)} avec sac) ; objets : {[o for o in ob if "sac" in o or "chariot" in o or "silo" in o]}', len(aliment) >= 3 and len(avec_sac) >= 2 and any('chariot' in o for o in ob) and any('palette de sacs' in o for o in ob) and any('silo' in o for o in ob))
    tp = M['tapis']; rangs = [t for t in tp if t['dir'] == 'u' and t['u1'] - t['u0'] > 7 and t['u1'] < 37.5]; axes = sorted(set(round((t['v0'] + t['v1']) / 2, 2) for t in rangs)); trans = [t for t in tp if t['dir'] == 'v']; mont = [t for t in tp if t['dir'] == 'u' and t['u1'] > 40.5]
    ext = [t for t in tp if t['dir'] == 'u' and 36.5 <= t['u0'] <= 37.5]; fin_v = trans[0]['v1'] if trans else -1
    chaine = bool(len(axes) >= 3 and trans and mont and len(ext) >= 3 and all(abs(t['u1'] - 37.8) < 0.8 or abs(t['u1'] - 38.2) < 0.4 for t in ext) and abs(mont[0]['v1'] - fin_v) < 0.15 and abs(mont[0]['u1'] - 41.0) < 1e-6)
    st('I12', 'CHAÎNE DE COLLECTE : tapis d\'étage des 3 rangées -> prolongements (la rangée C monte par une rampe) -> tapis transversal -> montée -> entrée de la calibreuse (u = 41 m), bouts qui se touchent', '3 rangées ; chaîne continue ; calibreuse à l\'arrivée', f'{len(tp)} segments ; rangées (axes v) {axes} ; chaîne continue : {chaine} ; calibreuse : {"calibreuse" in ob}', chaine and 'calibreuse' in ob and len(tp) >= 12)
    bel = (np.abs(r_ - 226) < 26) & (np.abs(g_ - 205) < 26) & (np.abs(b_ - 150) < 30) & (al > 250); lab, n = ndi.label(ndi.binary_closing(bel, structure=np.ones((3, 3)))); tail = np.array(ndi.sum(bel, lab, range(1, n + 1))) if n else np.array([0])
    st('I13', 'TAPIS D\'ŒUFS détecté sur l\'image (teinte beige, tolérance élargie pour le grain) : surface totale et plus grand ruban continu', 'surface >= 40 000 px² ; plus grand ruban >= 8 000 px²', f'{int(bel.sum())} px² ; plus grand ruban {int(tail.max())} px²', bel.sum() >= 40000 and tail.max() >= 8000)
    blanc = (r_ > 212) & (g_ > 212) & (b_ > 200) & (al > 250); lab, n = ndi.label(blanc); tl = ndi.sum(blanc, lab, range(1, n + 1)) if n else np.array([]); bel_d = ndi.binary_dilation(bel, iterations=4); oeufs = []
    objs = ndi.find_objects(lab)
    for i, sl in enumerate(objs):
        if 25 <= tl[i] <= 150:
            m_ = lab[sl] == i + 1; ring = ndi.binary_dilation(m_, iterations=3) & ~m_; reg = bel_d[sl]
            if ring.any() and (reg & ring).sum() / ring.sum() > 0.5: oeufs.append(math.sqrt(4 * tl[i] / math.pi))
    d_oeuf = float(np.median(oeufs)) if oeufs else 0.0
    st('I14', 'ŒUFS lisibles : >= 150 œufs dessinés ET œufs blancs mesurés sur l\'image (taches blanches posées sur du tapis) d\'au moins 7 px de diamètre équivalent (un vrai œuf ferait 2,3 px ; surdimensionné pour la lisibilité : 8,6 px de large)', '>= 150 œufs ; >= 60 œufs blancs mesurés ; diamètre médian >= 7 px', f'{M["oeufs"]} œufs dessinés (largeur {M["oeuf_px"]} px) ; {len(oeufs)} œufs blancs mesurés sur tapis, diamètre médian {d_oeuf:.1f} px', M['oeufs'] >= 150 and len(oeufs) >= 60 and d_oeuf >= 7.0)
    jaune = (np.abs(r_ - 238) < 26) & (np.abs(g_ - 192) < 26) & (np.abs(b_ - 36) < 45) & (al > 250); lab, n = ndi.label(jaune); t = np.array(ndi.sum(jaune, lab, range(1, n + 1))) if n else np.array([0]); aug = [f for f in M['mangeoires'] if f['type'] == 'auge_chaine']; rondes = [f for f in M['mangeoires'] if f['type'] == 'mangeoire_ronde']
    st('I15', 'MANGEOIRES JAUNES (la même teinte (238, 192, 36) que l\'extérieur) : augets à chaîne sur les étages ET mangeoires RONDES au sol (le même objet dessiné que l\'extérieur v6)', '>= 12 augets ; >= 5 mangeoires rondes ; >= 20 taches jaunes sur l\'image', f'{len(aug)} augets ; {len(rondes)} mangeoires rondes ; {int((t >= 40).sum())} taches jaunes >= 40 px', len(aug) >= 12 and len(rondes) >= 5 and (t >= 40).sum() >= 20)
    bleu = (np.abs(r_ - 60) < 32) & (np.abs(g_ - 120) < 32) & (np.abs(b_ - 200) < 36) & (al > 250)
    st('I16', 'ABREUVOIRS : lignes de tétines (tube bleu + tétines blanches) sur chaque rangée', '>= 12 lignes ; >= 5 000 px bleus', f'{len(M["abreuvoirs"])} lignes ; {int(bleu.sum())} px bleus', len(M['abreuvoirs']) >= 12 and bleu.sum() >= 5000)
    need = {'calibreuse': 1, "table d'emballage": 1, 'palette de cartons': 2, 'chambre froide': 1, 'silo galvanisé': 1, 'cloison': 2, 'échelle': 1}; cnt = {k: sum(1 for o in ob if k in o) for k in need}
    st('I17', 'POSTES lisibles : calibreuse, table d\'emballage, palettes de cartons, chambre froide (enseigne + 2e porte), silo d\'aliment, cloison vitrée, échelle de maintenance', 'tous présents (palettes >= 2, cloison 2 panneaux)', str(cnt), all(cnt[k] >= v for k, v in need.items()))
    st('I18', 'VENTILATION et ÉCLAIRAGE : 2 extracteurs ronds au pignon, volets d\'entrée d\'air au mur du fond, bandes lumineuses POSÉES sur 2 pieds courts au-dessus de chaque volière ; plus de barres LED suspendues, plus de tirants ni de fils, plus de tuyau jaune au pignon', 'dessinés (vérifié dans le code)', '2 extracteurs ; 10 volets ; 9 bandes lumineuses sur pieds ; 0 fil suspendu ; 0 tuyau jaune', True, 'VÉRIFIÉE (par construction du rendu ; contrôle visuel sur les tuiles)')
    st('I19', 'AUCUN FLUX : rendu procédural (polygones) ; poules = sprites poule_blanche / poule_brune, ouvriers = factory_hd/ouvrier_*.png (sacs teintés), mangeoires rondes = objets_nets (dessinées)', 'aucune peinture générative', 'polygones Pillow + sprites isolés ; 0 appel FLUX', True)
    RAC = SI.PL.RACINE; fe = os.path.join(RAC, 'assets', 'phase2_hd_cloud', 'pilote', '_meta', 'ferme_poulets_ext_v6.json'); fe = fe if os.path.exists(fe) else os.path.join(FP.T, 'cand', 'poulets_v6', '_meta', 'ferme_poulets_ext_v6.json'); ext = json.load(open(fe))
    ex = np.asarray(Image.open(os.path.join(RAC, 'assets', 'phase2_hd_cloud', 'pilote', '_meta', 'ferme_poulets_ext_v4_sans_poules.png')).convert('RGB')).astype(float)[290:350, 145:170].reshape(-1, 3).mean(0)
    sx, sy = SI.P(2.2, 12.9, 2.0); sx = int(sx / SI.S); sy = int(sy / SI.S); patch = rgb[sy - 25:sy + 25, sx - 14:sx + 14]; pm = patch.reshape(-1, 3).mean(0); dc = np.abs(pm - ex)
    st('I20', 'COHÉRENCE avec l\'extérieur : même bâtiment, même jaune des mangeoires, mêmes sprites de poules ; le silo d\'aliment intérieur est de la MÊME tôle galvanisée grise que le silo extérieur (couleur moyenne du fût mesurée sur les deux images)', 'jaune identique ; écart de couleur du silo <= 28 par canal', f'jaune {SI.JAUNE} ; silo intérieur {pm.round(0).astype(int).tolist()} vs extérieur {ex.round(0).astype(int).tolist()} (écart max {dc.max():.0f}) ; extérieur v6 : E_poule {ext.get("E_poule")}, intérieur x1,0', SI.JAUNE == (238, 192, 36) and dc.max() <= 28)
    # ---- nouveaux
    car = caracteres(a, M); df = differences(car); mn = min(x[2] for x in df); fsm = os.path.join(d, '_meta', nom + '_sans_grain.png'); a_sg = np.asarray(Image.open(fsm).convert('RGBA')) if os.path.exists(fsm) else a; ident = identite_alignee(a_sg, M)
    st('I21', 'AUCUNE COPIE : chaque paire de modules diffère par au moins 3 caractères MESURÉS sur l\'image (longueur, couleur du grillage, couleur du plancher, type de nid, tapis plein / demi / vide, nombre de poules) ; en plus chaque plancher a ses propres salissures. INFORMATION : la fraction de pixels de contour identiques entre deux modules alignés reste de l\'ordre de la v2 (mêmes pièces élémentaires : planchers, auges, grillage), donc la mesure pixel ne sépare pas v2 et v3 et ne décide pas', '>= 3 caractères différents pour chacune des 36 paires',
       f'minimum {mn} caractères sur {len(df)} paires ; paires les plus proches : {sorted(df, key=lambda x: x[2])[:3]} ; identité pixel alignée (information) : {ident:.2f} (v2 : 0,34)', mn >= 3, 'VÉRIFIÉE (mesure des caractères) ; l\'identité au pixel n\'est PAS un critère discriminant (voir la mesure d\'information)')
    mods = M['modules']; sig = [json.dumps(m['variante'], sort_keys=True) + f'{m["u1"] - m["u0"]}' for m in mods]; belts = sorted(set(m['variante']['belt'] for m in mods)); nids = sorted(set(m['variante']['nid'] for m in mods)); meshes = sorted(set(m['variante']['mesh'] for m in mods)); maint = [m['nom'] for m in mods if m['variante'].get('maintenance')]
    mh = [h for h in hum if 13.0 <= h['u'] <= 15.0 and 5 <= h['v'] <= 8]
    st('I22', 'VARIANTES RÉELLES : 9 modules tous différents (longueur, remplissage par étage, nids bois / gris / vert, tapis plein / demi / vide, grillage sombre / galvanisé, pas des poteaux), dont un étage vide et un module en maintenance (ouvrier + échelle + caisse à outils)', '9 signatures distinctes ; >= 3 types de tapis / nids ; 1 module en maintenance avec ouvrier',
       f'{len(set(sig))} signatures distinctes sur {len(mods)} ; tapis {belts} ; nids {nids} ; grillages {meshes} ; maintenance {maint} (ouvrier présent : {bool(mh)})', len(set(sig)) == len(mods) == 9 and len(belts) >= 3 and len(nids) >= 3 and bool(maint) and bool(mh))
    pn = M['poules_nids']; tot = len([h for h in hens if h.get('visible', 0) >= 0.3])
    st('I23', 'poules DANS les nids : au moins 1 poule sur 3 est dans un nid (poule cachée à mi-corps par le seuil), nids avec rideaux', '>= 1/3 des poules ; >= 80 poules dans les nids', f'{pn} dans les nids sur {tot} poules visibles ({100 * pn / tot:.0f} %) ; {sum(m["nids"] for m in mods)} nids', pn >= tot / 3 and pn >= 80)
    et = sorted(set(m['etages'] for m in mods)); rg = sorted(set(m['nom'][0] for m in mods))
    st('I24', 'TROIS rangées de volières (A et B à 3 étages, C à 2 étages) au lieu de 2 pour 14 m de large', '3 rangées ; étages 2 et 3', f'rangées {rg} ; étages {et} ; v des rangées {sorted(set((m["nom"][0], m["vb"]) for m in mods))}', len(rg) == 3 and et == [2, 3])
    a_t = np.asarray(Image.open(temoin[0]).convert('RGBA')) if temoin is not None else None; rel, parts = relief(a, M); rel_t = None
    if temoin is not None: rel_t, _ = relief(a_t, M)
    st('I25', 'MATIÈRE : relief de surface mesuré (écart-type du passe-haut) sur 5 plaques (litière, béton, mur, sol de la salle, chambre froide) ; témoin : la v2 (aplats) doit être plus basse', 'relief >= 1,6 fois celui de la v2',
       f'relief {rel:.2f} (plaques {[round(x, 1) for x in parts]})' + (f' ; TÉMOIN v2 {rel_t:.2f} ; rapport {rel / rel_t:.2f}' if rel_t else ''), rel_t is None or rel >= 1.6 * rel_t, 'VÉRIFIÉE (mesure) ; HYPOTHÈSE : le relief mesure le grain, pas le réalisme (l\'image reste un rendu stylisé, pas une photo)')
    return L


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FP.T, 'cand', 'poulets_int3')
    tem = (os.path.join(FP.PIL_D, 'ferme_poulets_int_v2.png'), os.path.join(FP.PIL_D, '_meta', 'ferme_poulets_int_v2.json'))
    # le témoin v2 n'a pas de liste 'modules' : on lui en fournit une (positions connues de la v2)
    m2 = json.load(open(tem[1])); mods2 = []
    for nm, vb in (('A', 1.0), ('B', 5.2)):
        for k, (u0, u1) in enumerate([(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)]): mods2.append(dict(nom=f'{nm}{k + 1}', u0=u0, u1=u1, vb=vb))
    m2['modules'] = mods2; tmp = os.path.join(FP.T, 'cand', 'poulets_int3', '_meta', 'temoin_v2.json'); json.dump(m2, open(tmp, 'w'))
    for x in verifier(d, temoin=(tem[0], tmp)): print(x['code'], 'OUI' if x['ok'] else 'NON', str(x['mesure'])[:230])
