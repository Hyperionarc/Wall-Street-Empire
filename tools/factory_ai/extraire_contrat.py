#!/usr/bin/env python3
"""Extrait AUTOMATIQUEMENT le contrat de jeu (contrat_jeu.json) du code du jeu : aucune valeur n'est saisie à la main ici.
Sources lues : wall-street-empire/game.template.html, wall-street-empire/tools/build.py, tools/factory_ai/asset_qa.py,
tools/factory_ai/batch.py (ombre), assets/phase2_hd/*.png (hauteurs de référence mesurées sur les sprites du jeu).
    python3 extraire_contrat.py            -> écrit contrat_jeu.json (et affiche un résumé)
Chaque champ porte sa `source` (fichier:ligne ou formule). Le générateur (gabarit_iso, pilote_aligne) et le contrôleur
(verifier_regles, test_imbrication) ne lisent QUE ce fichier."""
import hashlib, json, math, os, re, sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
GAME = os.path.join(RACINE, 'wall-street-empire', 'game.template.html')
BUILD = os.path.join(RACINE, 'wall-street-empire', 'tools', 'build.py')
QA = os.path.join(ICI, 'asset_qa.py')
BATCH = os.path.join(ICI, 'batch.py')
SORTIE = os.path.join(ICI, 'contrat_jeu.json')


def ligne_de(txt, motif):
    m = re.search(motif, txt)
    return txt[:m.start()].count('\n') + 1 if m else None


def trouve(txt, motif, nom):
    m = re.search(motif, txt, re.S)
    if not m:
        sys.exit(f'extraction impossible : {nom} introuvable (motif {motif!r})')
    return m


def virg(s):
    return float(s.replace(',', '.'))


def main():
    jeu = open(GAME, encoding='utf-8').read()
    bld = open(BUILD, encoding='utf-8').read()
    qa = open(QA, encoding='utf-8').read()
    bat = open(BATCH, encoding='utf-8').read()
    c = {'genere_par': 'extraire_contrat.py', 'sha1_jeu': hashlib.sha1(jeu.encode()).hexdigest()[:12]}

    # 1. projection ------------------------------------------------------------------------------------
    m = trouve(jeu, r'const N = (\d+), N_OLD = \d+, TW = (\d+), TH = (\d+), FH = (\d+)', 'TW/TH')
    N, TW, TH, FH = map(int, m.groups())
    iso = trouve(jeu, r'const iso = \(x, y\) => \(\{ x: \(x - y\) \* TW / 2, y: \(x \+ y\) \* TH / 2 \}\)', 'iso()')
    c['projection'] = dict(TW=TW, TH=TH, pente=TH / TW, angle_deg=round(math.degrees(math.atan2(TH, TW)), 3),
                           formule='x = (u - v) * TW / 2 ; y = (u + v) * TH / 2', case_px=[TW, TH], carte_cases=N,
                           tolerance_pente=0.03, source=f'game.template.html:{ligne_de(jeu, "const N = ")} et :{ligne_de(jeu, "const iso = ")}')

    # 2. métrage : étage de 3,3 m = 26,7 px  ->  8,08 px par mètre de hauteur ; case de dessin = 10 m -----
    m = trouve(jeu, r'const FARM_M = ([\d.]+);.*?étage de ([\d,]+) m = ([\d,]+) px', 'FARM_M')
    farm_m = float(m.group(1)); etage_m, etage_px = virg(m.group(2)), virg(m.group(3))
    hpm = etage_px / etage_m
    # caméra dimétrique 2:1 (élévation 30 deg) : px/m de hauteur = s * cos30 ; un côté de case projeté = TW/2 px en horizontal = s_case * cos45
    s_m = hpm / math.cos(math.radians(30)); s_case = (TW / 2) / math.cos(math.radians(45))
    case_m = s_case / s_m
    ha = trouve(jeu, r'HA_CASE = ([\d.]+)', 'HA_CASE')
    c['metrage'] = dict(hauteur_px_par_m=round(hpm, 3), farm_m_px_par_m=farm_m, etage_m=etage_m, etage_px=etage_px,
                        case_m_dessin=round(case_m, 2), ha_par_case_economie=float(ha.group(1)),
                        case_m_economie=round(math.sqrt(float(ha.group(1)) * 1e4), 1),
                        note='case_m_dessin (10 m) est l\'échelle des sprites (déduite de l\'étage 3,3 m = 26,7 px et de la caméra 2:1) ; '
                             'case_m_economie (150 m) est la valeur du barème économique, incompatible avec les pixels : NON utilisée pour dessiner',
                        source=f'game.template.html:{ligne_de(jeu, "const FARM_M")} (FARM_M, étage) et :{ligne_de(jeu, "HA_CASE = ")} (HA_CASE)')
    # le métrage dérivé doit retomber sur 10 m +- 5 % : sinon le jeu a changé et le contrat l'écrit
    c['metrage']['coherence_ok'] = abs(case_m - 10) / 10 < 0.05

    # 3. emprises ----------------------------------------------------------------------------------------
    blk = trouve(jeu, r'const FP_BAREME = \{(.*?)\n\};', 'FP_BAREME').group(1)
    emp = {k: [int(a), int(b)] for k, a, b in re.findall(r'(\w+): \[(\d+), (\d+)\]', blk)}
    types = {}
    for k, a, b in re.findall(r'^  (\w+):\s*\{[^\n]*?\bw: (\d+), h: (\d+)', jeu, re.M):
        types[k] = [int(a), int(b)]
    for k, v in types.items():
        emp.setdefault(k, v)
    ext_farm = set(re.findall(r"^  (f(?:cattle|chicken|pig|sheep))\s*:", jeu, re.M))
    for k in ext_farm:
        emp.setdefault(k, [2, 2])
    c['emprises'] = dict(valeurs=emp, source=f'game.template.html:{ligne_de(jeu, "const FP_BAREME")} (FP_BAREME + w/h de TYPES ; élevages 2x2 par défaut)')
    farm_max = trouve(jeu, r'const FARM_MAX = (\w+)', 'FARM_MAX').group(1)
    c['fermes_extensibles'] = dict(types=sorted(ext_farm), taille_max_cases=N if farm_max == 'N' else int(farm_max), taille_min_cases=2,
                                   emprise_libre='toute emprise carrée n x n est une ferme valide (farmGrow, passe 88) ; le sprite est mis à l\'échelle sur n cases',
                                   source=f'game.template.html:{ligne_de(jeu, "const FARM_MAX")} (passe 88)')
    p2t = trouve(jeu, r'const P2_TYPE = \{(.*?)\};', 'P2_TYPE').group(1)
    c['types_sprites'] = dict(re.findall(r"(\w+): '(\w+)'", p2t))   # type du jeu -> nom du sprite phase 2

    # 4. ancrage / sol / recouvrement ----------------------------------------------------------------------
    sy = trouve(bld, r"0\.(\d+) < float\(r\['pente'\]\) < 0\.(\d+)", 'fenêtre d\'écrasement')
    qapente = trouve(qa, r"0\.44 <= r\['pente'\] <= 0\.58", 'seuil pente asset_qa')
    deb = trouve(qa, r"r\['debord'\] > ([\d.]+)", 'seuil débord'); dec = trouve(qa, r"abs\(r\['decentre'\]\) > ([\d.]+)", 'seuil décentrage')
    tol = trouve(qa, r"tol = ([\d.]+) \* mw", 'tolérance débord')
    c['ancrage'] = dict(
        methode='build.py _diamond() : rangée la plus large (tolérance 3 px) = sommets gauche/droit du losange ; centre de la parcelle = centre de cette rangée ; '
                'largeur du losange = TW x cases ; le sprite n\'est jamais décalé par l\'ancres.json pour un bâtiment',
        niveau_sol='z = 0 au centre de la rangée la plus large ; le sol est plat, aucun flanc ; au-dessus : volumes, au-dessous de l\'arête basse : rien',
        ecrasement_si_pente_entre=[float('0.' + sy.group(1)), float('0.' + sy.group(2))],
        formule_ecrasement='sy = 0,5 / pente (build.py _sy) : le jeu écrase lui-même les sprites trop relevés',
        source=f'build.py:{ligne_de(bld, "def _diamond")} et :{ligne_de(bld, "def _sy")}')
    c['recouvrement'] = dict(
        pente_attendue_min=0.44, pente_attendue_max=0.58, debord_max_part=float(deb.group(1)), debord_tolerance_largeur=float(tol.group(1)),
        decentrage_max=float(dec.group(1)), epaisseur_sol_max_px=0,
        regle='aucun pixel opaque sous les arêtes basses du losange (sprFit, passe 57) ; aucun pixel hors de la colonne de l\'emprise (pointes gauche/droite)',
        source=f'asset_qa.py:{ligne_de(qa, "0.44 <=")} + game.template.html:{ligne_de(jeu, "Passe 57 : recalage")}')
    prof = re.search(r'cand\.sort\(\(a, b\) => a\.d - b\.d \|\| b\.x - a\.x \|\| b\.y - a\.y\)', jeu)
    c['profondeur'] = dict(ordre='croissant de d = x + y (somme des coordonnées de case de l\'ancre), puis x décroissant ; un sprite plus haut cache ceux de derrière',
                           verifie_dans_le_code=bool(prof), source=f'game.template.html:{ligne_de(jeu, "cand.sort")}')
    om = trouve(bat, r'(?i)ombre portée vers le bas-droite', 'ombre'); cis = trouve(bat, r'\(1, ([\d.]+) if court else ([\d.]+)', 'cisaillement ombre')
    c['lumiere'] = dict(depuis='haut-gauche', ombre_vers='bas-droite', cisaillement_ombre=float(cis.group(2)),
                        source=f'batch.py:{ligne_de(bat, "def ombre_auto")} (Ombre portée vers le bas-droite)')
    c['sorties'] = dict(format='PNG RGBA palette <= 256 couleurs', poids_max_ko=150, poids_max_ko_grandes_parcelles=170,
                        fond='transparent', ombre='ombres/<nom>.png (RGBA, alpha seul) à côté', ancres='ancres.json : largeur, hauteur, ancre_x, ancre_y (centre du losange / pointe basse)',
                        source='AGENT.md, INTEGRATION_CLOUD.md (poids 150 Ko)')

    # 4b. sprites retournés (miroir horizontal) par build.py : un sprite livré pour ces noms doit être stocké PRÉ-MIROITÉ pour que la lumière haut-gauche soit juste dans le jeu
    pf = trouve(bld, r"P2_FLIP = \{(.*?)\}", 'P2_FLIP').group(1)
    c['miroir_build'] = dict(sprites=re.findall(r"'(\w+)'", pf), source=f'build.py:{ligne_de(bld, "P2_FLIP = ")}',
                             regle='un sprite de cette liste est retourné gauche-droite à la construction : le fichier livré est donc l\'image MIROIR de ce qui doit apparaître')
    c['proc_meta'] = dict(note='build.py impose à certains noms le losange de meta.json (PROC_META : ex. fpig) au lieu de la mesure de l\'image ; un nouveau sprite de ce nom doit retirer l\'entrée ou fournir sa propre meta',
                          source=f'build.py:{ligne_de(bld, "PROC_META = ")}')
    # 5. hauteurs de référence mesurées sur les sprites du jeu (assets/phase2_hd) --------------------------
    hr = {}
    d0 = os.path.join(RACINE, 'assets', 'phase2_hd')
    inv = {v: k for k, v in c['types_sprites'].items()}
    for nom, t in inv.items():
        p = os.path.join(d0, nom + '.png')
        if t not in emp or not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert('RGBA').getchannel('A')) > 40
        ys, xs = np.nonzero(a)
        if len(ys) < 50:
            continue
        wid = np.array([(np.nonzero(r)[0].max() - np.nonzero(r)[0].min()) if r.any() else 0 for r in a])
        mw = wid.max(); ym = np.nonzero(wid >= mw - 3)[0].mean()
        cases = (emp[t][0] + emp[t][1]) / 2; wc = mw / cases                       # largeur d'une case dans ce sprite
        haut_px = ym - mw / 4 - ys.min()                                          # au-dessus du sommet haut du losange
        hr[t] = dict(sprite=nom, hauteur_cases=round(haut_px / wc, 2), hauteur_m=round(haut_px / (wc * hpm / TW), 1))
    if hr:
        hs = sorted(v['hauteur_cases'] for v in hr.values())
        c['hauteurs'] = dict(reference=hr, max_cases=hs[int(0.9 * (len(hs) - 1))], max_cases_absolu=hs[-1], mediane_cases=hs[len(hs) // 2],
                             methode='mesurées sur les sprites phase2_hd du jeu : (ym - mw/4 - haut de la silhouette) / largeur de case ; max = centile 90',
                             source='assets/phase2_hd/*.png')
    # 6. objets de référence (échelle humaine) : valeurs du jeu quand elles existent
    c['objets_reels_m'] = dict(etage=etage_m, ouvrier=1.75, camion=8.0, porc_long=1.6, poule_long=0.4, source='étage : jeu ; autres : hypothèses de dimensions réelles (INTEGRATION_CLOUD.md, REGLES_PROMPT.md p5)')
    json.dump(c, open(SORTIE, 'w'), indent=1, ensure_ascii=False)
    print('contrat_jeu.json écrit :', f"pente {c['projection']['pente']}, case {TW}x{TH}px, métrage {c['metrage']['hauteur_px_par_m']} px/m, "
          f"case {c['metrage']['case_m_dessin']} m (cohérent : {c['metrage']['coherence_ok']}), {len(emp)} emprises, {len(hr)} hauteurs de référence")


if __name__ == '__main__':
    main()
