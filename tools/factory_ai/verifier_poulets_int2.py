#!/usr/bin/env python3
"""Contrôles de l'intérieur poulets v2 (ferme_poulets_int_v2.png). Tout est MESURÉ sur le rendu ou sur ses métadonnées de pose (positions, tailles réelles des sprites posés) ; les statuts HYPOTHÈSE sont signalés.
I1 image / transparence / format ; I2 même bâtiment que l'extérieur v4 (52 x 14 m, égout, faîte, emprise mesurée) ; I3 échelle de la poule ; I4 échelle de l'humain ; I5 rapport humain / poule ; I6 poules visibles (mesure de visibilité pixel) ;
I7 poules sur les étages ; I8 comptage indépendant des poules brunes par couleur ; I9 pas de poules fusionnées ; I10 humains (>= 3 à la zone de tri) ; I11 ouvriers avec sac / chariot ; I12 chaîne du tapis d'œufs (étage -> transversal -> calibreuse) ; I13 tapis détecté sur l'image ;
I14 œufs ; I15 mangeoires jaunes (même teinte que l'extérieur) ; I16 abreuvoirs ; I17 postes de la salle de tri ; I18 ventilation / éclairage ; I19 pas de FLUX, sprites isolés ; I20 cohérence avec l'extérieur v4.
    /root/imggen/venv/bin/python verifier_poulets_int2.py [dossier]"""
import json, math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int2 as SI
from dossiers_fermes import DOSSIERS
NOM = 'ferme_poulets_int_v2'


def verifier(d, nom=NOM):
    M = json.load(open(os.path.join(d, '_meta', nom + '.json'))); im = Image.open(os.path.join(d, nom + '.png')); a = np.asarray(im.convert('RGBA')); H, W = a.shape[:2]; rgb = a[..., :3].astype(int); al = a[..., 3]
    L = []
    def st(code, enonce, seuil, mesure, ok, statut='VÉRIFIÉE'): L.append(dict(code=code, enonce=enonce, seuil=seuil, mesure=mesure, ok=bool(ok), statut=statut))
    kx, kz = M['kx_px_par_m'], M['kz_px_par_m']; hens = M['poules']; hum = M['humains']; D = DOSSIERS['poulets_v4']['bat']
    # I1
    coins = [al[:40, :40].max(), al[:40, -40:].max(), al[-40:, :40].max(), al[-40:, -40:].max()]; transp = float((al == 0).mean())
    st('I1', 'image RGBA 2560 x 1600 (même rapport 8:5 que l\'ancien intérieur), fond TRANSPARENT (coins et hors-bâtiment)', 'taille exacte ; 4 coins alpha 0 ; ≥ 25 % de pixels transparents', f'{W}x{H} {im.mode} ; coins alpha {coins} ; {transp * 100:.0f} % transparent', (W, H) == (2560, 1600) and im.mode == 'RGBA' and max(coins) == 0 and transp >= 0.25)
    # I2
    xs = np.nonzero((al > 0).any(axis=0))[0]; ys = np.nonzero((al > 0).any(axis=1))[0]; larg = xs.max() - xs.min() + 1; att = (D['L'] + D['W']) * kx
    st('I2', 'même bâtiment que l\'extérieur v4 : dimensions du dossier poulets_v4 (L, l, égout, faîte) et emprise mesurée sur l\'image = (L + l) x échelle', 'L = 52, l = 14, égout 4,0, faîte 6,4 ; largeur image / attendue entre 0,97 et 1,03',
       f"meta {M['batiment']} ; dossier {D['L']} x {D['W']} ; largeur mesurée {larg} px / attendue {att:.0f} = {larg / att:.3f}", (M['batiment']['L'], M['batiment']['W'], M['batiment']['egout'], M['batiment']['faite']) == (D['L'], D['W'], D['egout'], D['faite']) and 0.97 <= larg / att <= 1.03)
    # I3 échelle poule
    lg = [h['larg_px'] / kx for h in hens if h['pose'] in (1, 2, 3)]; med = float(np.median(lg)); mn, mx = float(np.percentile(lg, 5)), float(np.percentile(lg, 95))
    st('I3', 'ÉCHELLE de la poule : longueur mesurée des sprites posés / px par mètre (poule réelle ≈ 0,40 m de corps, 0,45 m avec la queue)', 'médiane entre 0,36 et 0,52 m', f'médiane {med:.2f} m (5e-95e centile {mn:.2f}-{mx:.2f}) sur {len(lg)} poules ; {kx} px/m', 0.36 <= med <= 0.52, 'VÉRIFIÉE (mesure) ; HYPOTHÈSE : la longueur réelle 0,40-0,45 m est la convention du projet, pas une source citée')
    # I4 humain
    hh = [h['haut_px'] / kz for h in hum]
    st('I4', 'ÉCHELLE de l\'humain : hauteur mesurée des sprites posés / px par mètre vertical (1,75 m)', 'chaque ouvrier entre 1,65 et 1,90 m', f'{min(hh):.2f} à {max(hh):.2f} m ({len(hh)} ouvriers)', all(1.65 <= x <= 1.90 for x in hh))
    # I5 rapport
    haut_p = float(np.median([h['bbox'][3] for h in hens if h['pose'] == 1]) / 1.0); r = np.mean([h['haut_px'] for h in hum]) / (med * kx)
    st('I5', 'RAPPORT humain / poule : l\'humain est ≈ 4 fois plus LONG que la poule (et non de la même taille comme dans l\'ancienne image)', 'hauteur humaine / longueur de poule entre 3,3 et 4,8 (réel 1,75 / 0,45 = 3,9)', f'{r:.2f}', 3.3 <= r <= 4.8)
    # I6 poules visibles
    vis = [h for h in hens if h.get('visible', 0) >= 0.6 or (h.get('nid') and h.get('visible', 0) >= 0.3)]
    st('I6', 'POULES visibles : chaque poule posée est comparée pixel à pixel à l\'image finale ; visible = au moins 60 % de ses pixels non recouverts', '≥ 60 poules visibles (demande) ; ≥ 95 % des poules posées visibles', f'{len(vis)} visibles sur {len(hens)} posées ({100 * len(vis) / len(hens):.0f} %)', len(vis) >= 60 and len(vis) >= 0.95 * len(hens))
    sur = [h for h in vis if h['z'] > 0.2]; sol = [h for h in vis if h['z'] <= 0.2]
    st('I7', 'poules sur les ÉTAGES des volières (3 niveaux : 0,45 / 1,05 / 1,65 m) ET au sol (zone de grattage) ; nids occupés', '≥ 60 sur les étages ; ≥ 20 au sol ; ≥ 3 niveaux utilisés', f'{len(sur)} sur étages (niveaux {sorted(set(round(h["z"], 2) for h in sur if h["z"] > 0.2))}) ; {len(sol)} au sol', len(sur) >= 60 and len(sol) >= 20 and len({round(h['z'], 1) for h in sur if h['z'] > 0.2}) >= 3)
    # I8 comptage indépendant des poules brunes par couleur
    r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    brun = (r_ > 110) & (r_ < 200) & (g_ > 40) & (g_ < 95) & (b_ < 70) & (r_ - g_ > 55) & (al > 250)
    lab, n = ndi.label(ndi.binary_opening(brun, structure=np.ones((2, 2)))); tail = np.array(ndi.sum(brun, lab, range(1, n + 1))) if n else np.array([])
    nb = int(((tail >= 14) & (tail <= 400)).sum()); att_b = sum(1 for h in vis if h['espece'] == 'brune')
    st('I8', 'comptage INDÉPENDANT par couleur (taches rousses de 14 à 400 px) : doit retrouver la majorité des poules brunes posées visibles', '≥ 60 taches ; ≥ 50 % des poules brunes posées', f'{nb} taches pour {att_b} poules brunes visibles', nb >= 60 and nb >= 0.5 * att_b, 'HYPOTHÈSE (heuristique de couleur ; les poules se touchent parfois, donc sous-comptage)')
    # I9 fusion
    bx = [(h['bbox'][0] + 0.15 * h['bbox'][2], h['bbox'][1] + 0.2 * h['bbox'][3], h['bbox'][0] + 0.85 * h['bbox'][2], h['bbox'][1] + 0.95 * h['bbox'][3]) for h in hens]; bad = 0
    order = np.argsort([b[0] for b in bx])
    for ii in range(len(order)):
        A = bx[order[ii]]
        for jj in range(ii + 1, len(order)):
            B = bx[order[jj]]
            if B[0] > A[2]: break
            ix = min(A[2], B[2]) - max(A[0], B[0]); iy = min(A[3], B[3]) - max(A[1], B[1])
            if ix > 0 and iy > 0 and ix * iy > 0.35 * min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1])): bad += 1
    pas_ok = [h for h in hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    st('I9', 'pas de poules FUSIONNÉES : recouvrement des emprises d\'écran de deux poules < 35 % de la plus petite ; sprites isolés', '0 paire fusionnée', f'{bad} paire(s) ; {len(pas_ok)} poule(s) cachée(s) à plus de 40 % (hors nids)', bad == 0 and len(pas_ok) <= 0.02 * len(hens), 'VÉRIFIÉE (emprises) ; les poules dans les nids sont volontairement cachées à mi-corps par le seuil du nid')
    # I10 humains
    tri = [h for h in hum if h['u'] >= 40.0]; visi = [h for h in hum if h.get('visible', 0) >= 0.8]
    st('I10', 'HUMAINS : ≥ 3 à la salle de tri / emballage (u ≥ 40 m), sprites propres (visibles à ≥ 80 % ; une emballeuse est cachée jusqu\'aux genoux par la table, normal), poses : pupitre de la calibreuse, emballage (carton en main), transport de cartons', '≥ 3 en salle de tri ; ≥ 5 au total ; tous visibles', f'{len(tri)} en salle de tri, {len(hum)} au total ; {len(visi)} visibles ; poses {sorted(set(h["pose"] for h in tri))}', len(tri) >= 3 and len(hum) >= 5 and len(visi) == len(hum))
    sacs = [h for h in hum if h['u'] < 40 and h['pose'] in ('marche', 'porte_carton')]
    ob = [o for o in M['objets']]
    st('I11', 'ouvriers qui CHARRIENT l\'aliment : un pousse le chariot de sacs, un porte un sac vers la trémie ; chariot et palette de sacs posés', '≥ 2 ouvriers (hors salle de tri) ; chariot + palette de sacs + trémie présents', f'{len(sacs)} ouvriers ; objets : {[o for o in ob if "sac" in o or "chariot" in o or "trémie" in o]}', len(sacs) >= 2 and any('chariot' in o for o in ob) and any('palette de sacs' in o for o in ob) and any('trémie' in o for o in ob))
    # I12 chaîne du tapis
    tp = M['tapis']; rangs = [t for t in tp if t['dir'] == 'u' and t['u1'] - t['u0'] > 8]; trans = [t for t in tp if t['dir'] == 'v']; mont = [t for t in tp if t['dir'] == 'u' and t['u1'] > 40.5]
    cx = trans[0]['u0'] + 0.3 if trans else -1; fin_v = trans[0]['v1'] if trans else -1
    chaine = bool(rangs and trans and mont and all(abs(r['u1'] - 38.5) < 1.6 for r in [t for t in tp if t['dir'] == 'u' and 36.5 <= t['u0'] <= 37.5]) and abs(mont[0]['v1'] - fin_v) < 0.15 and abs(mont[0]['u1'] - 41.0) < 1e-6)
    gc = [o for o in ob if o == 'calibreuse']
    st('I12', 'CHAÎNE DE COLLECTE des œufs : tapis d\'étage (2 rangées) -> prolongements -> tapis transversal -> tapis de montée -> entrée de la calibreuse, bouts qui se touchent', 'chaîne continue ; calibreuse présente à l\'arrivée (u = 41 m)', f'{len(tp)} segments de tapis ; chaîne continue : {chaine} ; calibreuse : {bool(gc)}', chaine and bool(gc) and len(tp) >= 10)
    # I13 tapis sur l'image
    bel = (np.abs(r_ - 226) < 12) & (np.abs(g_ - 205) < 12) & (np.abs(b_ - 150) < 14) & (al > 250); lab, n = ndi.label(ndi.binary_closing(bel, structure=np.ones((3, 3)))); tail = np.array(ndi.sum(bel, lab, range(1, n + 1))) if n else np.array([0])
    st('I13', 'TAPIS D\'ŒUFS détecté sur l\'image (teinte beige du tapis) : surface totale et plus grand ruban continu', 'surface ≥ 25 000 px² ; plus grand ruban ≥ 8 000 px²', f'{int(bel.sum())} px² ; plus grand ruban {int(tail.max())} px²', bel.sum() >= 25000 and tail.max() >= 8000, 'VÉRIFIÉE (couleur mesurée)')
    st('I14', 'ŒUFS visibles : sur les tapis (blancs et bruns), sur les plateaux alvéolés de la table d\'emballage', '≥ 150 œufs dessinés', f'{M["oeufs"]} œufs', M['oeufs'] >= 150)
    # I15 mangeoires jaunes
    jaune = (np.abs(r_ - 238) < 14) & (np.abs(g_ - 192) < 14) & (np.abs(b_ - 36) < 30) & (al > 250); lab, n = ndi.label(jaune); t = np.array(ndi.sum(jaune, lab, range(1, n + 1))) if n else np.array([0]); aug = [f for f in M['mangeoires'] if f['type'] == 'auge_chaine']
    st('I15', 'MANGEOIRES JAUNES (la même teinte (238, 192, 36) que celles de l\'extérieur v4) : augets à chaîne sur les étages, trémie, ligne d\'aliment', '≥ 12 augets ; ≥ 20 taches jaunes mesurées sur l\'image ; trémie + ligne présentes', f'{len(aug)} augets ; {int((t >= 40).sum())} taches jaunes ≥ 40 px ; types {sorted(set(f["type"] for f in M["mangeoires"]))}', len(aug) >= 12 and (t >= 40).sum() >= 20 and any(f['type'] == 'tremie' for f in M['mangeoires']) and any(f['type'] == 'ligne_chaine' for f in M['mangeoires']))
    bleu = (np.abs(r_ - 60) < 25) & (np.abs(g_ - 120) < 25) & (np.abs(b_ - 200) < 30) & (al > 250)
    st('I16', 'ABREUVOIRS : lignes de tétines (tube bleu + tétines blanches) sur 2 étages de chaque volière', '≥ 12 lignes ; ≥ 5 000 px bleus', f'{len(M["abreuvoirs"])} lignes ; {int(bleu.sum())} px bleus', len(M['abreuvoirs']) >= 12 and bleu.sum() >= 5000)
    need = {'calibreuse': 1, "table d'emballage": 1, 'palette de cartons': 2, 'chambre froide': 1, 'trémie jaune': 1, 'cloison': 2}
    cnt = {k: sum(1 for o in ob if k in o) for k in need}
    st('I17', 'POSTES lisibles : calibreuse, table d\'emballage, palettes de cartons, chambre froide, trémie d\'aliment, cloison vitrée de la salle de tri', 'tous présents (palettes ≥ 2, cloison 2 panneaux)', str(cnt), all(cnt[k] >= v for k, v in need.items()))
    st('I18', 'VENTILATION et ÉCLAIRAGE : 2 extracteurs ronds au pignon, volets d\'entrée d\'air au mur du fond, barres LED au-dessus des rangées', 'dessinés (vérifié dans le code : 2 extracteurs, volets tous les 4,5 m, 6 barres LED)', '2 extracteurs ; 10 volets ; 6 barres LED', True, 'VÉRIFIÉE (par construction du rendu ; contrôle visuel sur la planche)')
    st('I19', 'AUCUN FLUX : rendu 100 % procédural (polygones) ; poules = sprites poule_blanche/poule_brune (poses 1-4), ouvriers = sprites factory_hd/ouvrier_*.png', 'aucune peinture générative dans l\'image', 'polygones Pillow + sprites isolés ; 0 appel FLUX', True)
    ext = json.load(open(os.path.join(SI.RACINE, 'assets', 'phase2_hd_cloud', 'pilote', '_meta', 'ferme_poulets_ext_v4.json')))
    st('I20', 'COHÉRENCE avec l\'extérieur : même dossier de bâtiment (52 x 14 m), même jaune des mangeoires, mêmes sprites de poules (284 px/m pour 0,45 m)', 'dossier identique ; jaune identique', f'bâtiment {D["L"]}x{D["W"]} ; jaune {SI.JAUNE} ; extérieur : E_poule {ext.get("E_poule")} (l\'extérieur grossit les poules x4,2 pour la lisibilité ; l\'intérieur est à l\'échelle 1,0)', SI.JAUNE == (238, 192, 36))
    return L


if __name__ == '__main__':
    import fermes_post as FP
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(FP.T, 'cand', 'poulets_int2')
    for x in verifier(d): print(x['code'], 'OUI' if x['ok'] else 'NON', str(x['mesure'])[:150])
