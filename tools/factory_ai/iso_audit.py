#!/usr/bin/env python3
"""Audit isométrique des sprites de bâtiments utilisés par le jeu.

Pour chaque couple (type du jeu, sprite) : pente de dalle, flanc de terre, hauteur en mètres (actuelle à l'écran, implicite du sprite, après iso v2, cible),
surface à l'écran, impact visuel = surface à l'écran × écart. Sorties : un CSV complet et une liste priorisée (Markdown).

Usage : python3 tools/factory_ai/iso_audit.py [--out wall-street-empire/docs/journal] [--csv fichier] [--top 40]
Lecture seule : aucun sprite ni fichier du jeu n'est modifié. Sources : game.template.html (tables P2_TYPE, P2_EXT, VV_MON, ...), contrat_jeu.json (emprises), build.py (P2_FLIP),
assets/phase2_hd (sprites). Modèle de mesure et limites : voir iso_geom.py (projection orthographique, azimut 45°, pente = sin élévation).

Définitions (échelle de dessin : 1 case = 10 m ; 8,091 px de jeu par mètre de hauteur ; le jeu dessine un sprite à k = 132 × min(l, p) / largeur de dalle) :
  h_actuelle_m  : hauteur du volume telle que le jeu l'affiche AUJOURD'HUI (écrasement uniforme sy = 0,5 / pente) ;
  h_sprite_m    : hauteur que le sprite représente réellement (modèle orthographique, volume de 0,55 du côté de la dalle) ;
  h_v2_m        : hauteur affichée avec ?iso=v2 ;
  h_cible_m     : hauteur proposée (table CIBLES_H ci-dessous, à valider par Rémy : loi d'échelle 10 m par case).
"""
import argparse, csv, json, math, os, re, sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.abspath(os.path.join(ICI, '..', '..'))
sys.path.insert(0, ICI)
import iso_geom as G
import blender_iso_gabarit as BG

JEU = os.path.join(RACINE, 'wall-street-empire')
TEMPLATE = os.path.join(JEU, 'game.template.html')
BUILD = os.path.join(JEU, 'tools', 'build.py')
DOSSIERS = [os.path.join(RACINE, 'assets', 'phase2_hd'), os.path.join(RACINE, 'assets', 'factory_hd'), os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')]

# Hauteurs cibles proposées (m) à 10 m par case : (clé de type ou nom de sprite) -> (mètres, raison). Les clés de type l'emportent sur les noms de sprite.
CIBLES_H = {
    'wh': (7, 'entrepôt de 10 x 10 m : hangar de 6-8 m'), 'ewh': (10, 'plateforme logistique 2 x 2 : 9-11 m'),
    'f1': (6, 'atelier : 5-7 m'), 'f2': (9, 'usine moyenne : 8-10 m'), 'f3': (11, 'grande usine : 10-12 m (au moins f2)'), 'f4': (20, 'méga-usine : 15-25 m'),
    'foundry': (10, 'fonderie : halle de 9-11 m'), 'plant': (24, 'centrale charbon : chaudière 22 m, cheminée à 35 m'), 'nuclear': (40, 'bâtiment réacteur 40 m (tours de refroidissement hors emprise)'),
    'solar': (4, 'panneaux et onduleurs : 3-5 m'), 'wind': (35, 'mât 30 m + pale : le jeu ne peut pas montrer 100 m à 10 m par case'), 'pylon': (25, 'pylône 25-30 m'),
    'rd': (14, 'immeuble de labos : 3-4 niveaux'), 'dc': (12, 'campus de 8-12 m (hall + groupes froids)'), 'btp': (7, 'dépôt et bureaux : 6-8 m'), 'immo': (9, 'agence en pied d\'immeuble : 3 niveaux'),
    's1': (5, 'supérette : 4-5 m'), 's2': (7, 'supermarché : 6-8 m'), 's3': (9, 'hypermarché : 8-10 m'), 's4': (14, 'méga-centre sur plusieurs niveaux : 12-15 m'),
    'port': (20, 'terminal : portiques de 20-30 m'), 'tv': (25, 'station média : immeuble + antenne'), 'sport': (14, 'gymnase de quartier : 10-14 m'),
    'falgae': (8, 'hall technique et cuves'), 'bank': (14, 'banque : 3-4 niveaux + péristyle'),
    'miron': (20, 'chevalement de mine : 18-25 m'), 'mcoal': (18, 'chevalement : 15-20 m'), 'mcopper': (18, 'chevalement : 15-20 m'), 'mgold': (18, 'chevalement : 15-20 m'),
    'well': (25, 'derrick : 25-35 m'), 'gwell': (8, 'tête de puits et séparateur : 6-10 m'), 'logging': (6, 'camp : cabanes de 4-6 m'), 'qgravel': (10, 'concasseur : 8-12 m'),
    'hospital': (20, 'hôpital 3 x 3 : 5-6 niveaux'), 'lycee': (14, 'lycée : 4 niveaux'), 'college': (12, 'collège : 3 niveaux'), 'hall': (18, 'hôtel de ville : 15-20 m'),
    'maternelle': (6, 'école de plain-pied'), 'garderie': (6, 'crèche de plain-pied'), 'police': (10, 'commissariat : 3 niveaux'), 'fire': (10, 'caserne : remise + tour d\'exercice'),
    'telecom': (30, 'tour de télécommunications'),
}
# sprites sans type du joueur (ville vivante) : (sprite, cases, hauteur cible)
SPRITES_VILLE = {'banque': ('bank', (1, 1)), 'station_service': ('sfuel', (1, 1)), 'station_recharge_electrique': ('scharge', (1, 1)),
                 'pharmacie_quartier': (None, (1, 1)), 'cafe_quartier': (None, (1, 1)), 'restaurant_quartier': (None, (1, 1)), 'boulangerie_quartier': (None, (1, 1)), 'boutique_quartier': (None, (1, 1)),
                 'data_center_campus': ('dc', (5, 4)), 'aeroport_terminal': (None, (6, 4)), 'siege_hq_n2': (None, (2, 2)), 'siege_hq_n3': (None, (2, 2))}
HAUT_VILLE = {'pharmacie_quartier': 12, 'cafe_quartier': 12, 'restaurant_quartier': 12, 'boulangerie_quartier': 12, 'boutique_quartier': 12, 'aeroport_terminal': 15, 'siege_hq_n2': 40, 'siege_hq_n3': 60,
              'station_service': 6, 'station_recharge_electrique': 5, 'banque': 14, 'data_center_campus': 12}
SPEC_SPR = {'sauto': ['concession_auto'], 'stech': ['boutique_high_tech'], 'slux': ['boutique_luxe'], 'smode': ['boutique_mode_luxe', 'boutique_mode'], 'spharma': ['pharmacie_quartier', 'pharmacie'],
            'shome': ['maison_deco'], 'ssport': ['sport_loisirs'], 'sbrico': ['brico_outillage']}
MON_FP = {'hospital': (3, 3), 'lycee': (3, 2), 'college': (2, 2), 'hall': (2, 2), 'stadium': (2, 2), 'stadium2': (2, 2)}


def lire_obj(t, nom):
    m = re.search(r'const ' + nom + r'\s*=\s*\{(.*?)\}', t, re.S)
    return dict(re.findall(r"(\w+):\s*'([^']+)'", m.group(1))) if m else {}


def chercher(nom):
    for d in DOSSIERS:
        f = os.path.join(d, nom + '.png')
        if os.path.exists(f):
            return f
    return None


def lister():
    """Couples (type, sprite, emprise (l, p), mode) utilisés par le jeu, d'après le gabarit du jeu et le contrat."""
    t = open(TEMPLATE, encoding='utf-8').read()
    contrat = json.load(open(os.path.join(ICI, 'contrat_jeu.json'), encoding='utf-8'))
    emp = contrat['emprises']['valeurs']
    ptype, pext, vvmon = lire_obj(t, 'P2_TYPE'), lire_obj(t, 'P2_EXT'), lire_obj(t, 'VV_MON')
    vbox = set(re.findall(r'(\w+): 1', re.search(r'const VV_BOX\s*=\s*\{(.*?)\}', t, re.S).group(1)))
    out = []
    ptype = dict(ptype)
    ptype['bank'] = 'banque'; ptype['sfuel'] = 'station_service'; ptype['scharge'] = 'station_recharge_electrique'
    for k, lst in SPEC_SPR.items():
        for n in lst:
            if chercher(n):
                ptype[k] = n; break
    for typ, spr in ptype.items():
        out.append((typ, spr, tuple(emp.get(typ, (1, 1)))))
    for typ, spr in pext.items():
        out.append((typ, spr, tuple(emp.get(typ, (1, 1)))))
    for mon, spr in vvmon.items():
        out.append((mon, spr, MON_FP.get(mon, (1, 1))))
    vus = {(a, b) for a, b, _ in out}
    for spr, (typ, fp) in SPRITES_VILLE.items():
        if chercher(spr) and (typ or spr, spr) not in vus:
            out.append((typ or spr, spr, fp))
    return out, vbox


def flip_set():
    s = open(BUILD, encoding='utf-8').read()
    m = re.search(r'P2_FLIP = \{(.*?)\}', s, re.S)
    return set(re.findall(r"'(\w+)'", m.group(1))) if m else set()


def charger(nom, flips):
    f = chercher(nom)
    if not f:
        return None
    im = Image.open(f).convert('RGBA')
    if nom in flips:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


def mesurer(typ, spr, fp, im, boite):
    g = G.geometrie(im, spr)
    if not g:
        return None
    cases = min(fp)   # le jeu dessine le sprite à TW × min(l, p) / largeur de dalle (p2Draw, game.template.html)
    k = G.TW * cases / g['mw']
    r = dict(type=typ, sprite=spr, emprise='%dx%d' % fp, cases_surface=fp[0] * fp[1], mode='boite' if boite else 'dalle')
    p = g.get('pente')
    sans_dalle = boite or spr in G.OBJETS or p is None or p > 0.9 or p < 0.3
    r['mode'] = 'boite' if boite else ('sans_dalle' if sans_dalle else 'dalle')
    r['pente'] = None if p is None else round(p, 3)
    a = g['a']
    if sans_dalle:
        sy = 1.0; su = 1.0
        r.update(sy_actuel=1.0, su_v2=1.0, flanc_px=0, flanc_rel=0.0, flanc_terre=0.0, dalle_incertaine='', h_actuelle_m=None, h_sprite_m=None, h_v2_m=None)
        haut_px = (g['y1'] - g['y0']) * k
        r['h_actuelle_m'] = r['h_sprite_m'] = r['h_v2_m'] = round(haut_px / G.PX_PAR_M_V, 1)   # hauteur totale du sprite (objet sans dalle : mât, boîte)
        larg = (g['xr'] - g['xl']) * k; surf = larg * haut_px
        r['ecart_pente'] = 0.0; r['ecart_flanc'] = 0.0
    else:
        sy = 0.5 / p if 0.52 < p < 0.9 else 1.0
        phi = G.FOND_PHI
        R = (g['yc'] - g['y0']) / a
        su = G.su_formule(p, R) if sy < 1 else 1.0
        terre = G.part_terre(im, g)
        r.update(sy_actuel=round(sy, 3), su_v2=round(su, 3), flanc_px=int(round(g['flanc_px'])), flanc_rel=round(g['flanc_rel'], 3), flanc_terre=round(terre, 2),
                 dalle_incertaine='oui' if g['dalle_incertaine'] else '')
        h_act = ((g['yc'] - g['y0']) * sy - 0.5 * phi * a) * k / G.PX_PAR_M_V
        h_v2 = ((g['yc'] - g['y0']) * su - 0.5 * phi * a) * k / G.PX_PAR_M_V
        cos_s = math.sqrt(max(1e-6, 1 - p * p)) if p < 1 else 1.0
        px_par_m_src = g['mw'] / (cases * G.CASE_M * math.sqrt(2))   # px source horizontaux par mètre
        h_spr = ((g['yc'] - g['y0']) - p * phi * a) / (px_par_m_src * cos_s)
        r.update(h_actuelle_m=round(h_act, 1), h_sprite_m=round(h_spr, 1), h_v2_m=round(h_v2, 1))
        larg = (g['xr'] - g['xl']) * k; surf = larg * (g['y1'] - g['y0']) * k * sy
        r['ecart_pente'] = round(min(1.0, max(0.0, abs(p - 0.5) - 0.03) / 0.30), 3)
        r['ecart_flanc'] = round(min(1.0, (g['flanc_rel'] / 0.05) if terre >= 0.5 else 0.0), 3)
    r['larg_ecran_px'] = int(round(larg)); r['surface_px2'] = int(round(surf))
    cible = CIBLES_H.get(typ) or CIBLES_H.get(spr)
    hc = cible[0] if cible else HAUT_VILLE.get(spr)
    r['h_cible_m'] = hc
    if hc and r.get('h_actuelle_m') is not None:
        r['ecart_hauteur_pct'] = round(100.0 * (r['h_actuelle_m'] - hc) / hc)
        r['ecart_hauteur'] = round(min(1.0, abs(r['h_actuelle_m'] - hc) / hc), 3)
    else:
        r['ecart_hauteur_pct'] = None; r['ecart_hauteur'] = 0.0
    r['ecart'] = round(0.4 * r['ecart_pente'] + 0.2 * r['ecart_flanc'] + 0.4 * r['ecart_hauteur'], 3)
    r['impact'] = round(r['surface_px2'] / 1e4 * r['ecart'], 2)
    # action recommandée : le correctif logiciel ne peut ni grandir un volume trop bas (au-delà de la hauteur que le sprite représente) ni redessiner un sprite
    deficit = (hc - r['h_v2_m']) / hc if (hc and r.get('h_v2_m') is not None) else 0.0
    if r['mode'] == 'dalle' and deficit > 0.30:
        act = 'rerendu_blender'            # volume trop bas même après iso v2
    elif r['mode'] == 'dalle' and (r['ecart_pente'] > 0 or r['ecart_flanc'] > 0):
        act = 'iso_v2' + (' (flanc de terre masqué)' if r['ecart_flanc'] > 0 else '')
    elif r['mode'] != 'dalle' and deficit > 0.30:
        act = 'rerendu_blender'
    else:
        act = 'ok' if r['ecart'] == 0 or r['ecart_hauteur'] == 0 else 'ok (trop haut : à surveiller)' if (hc and r['h_actuelle_m'] > hc) else 'ok'
    if spr in G.EXCLUS_V2:
        act = 'hors perimetre iso_v2 (le jeu lit ce sprite en pixels)' + (' ; flanc de terre à traiter au rendu' if r['ecart_flanc'] > 0 else '')
    r['action'] = act
    r['k_jeu'] = round(k, 4)
    return r


COLONNES = ['rang', 'type', 'sprite', 'emprise', 'cases_surface', 'mode', 'pente', 'sy_actuel', 'su_v2', 'flanc_px', 'flanc_rel', 'flanc_terre', 'dalle_incertaine', 'larg_ecran_px', 'surface_px2',
            'h_actuelle_m', 'h_sprite_m', 'h_v2_m', 'h_cible_m', 'ecart_hauteur_pct', 'ecart_pente', 'ecart_flanc', 'ecart_hauteur', 'ecart', 'impact', 'action', 'k_jeu']


def auditer():
    paires, vbox = lister(); flips = flip_set(); lignes = []; cache = {}
    for typ, spr, fp in paires:
        if spr not in cache:
            cache[spr] = charger(spr, flips)
        im = cache[spr]
        if im is None:
            continue
        r = mesurer(typ, spr, fp, im, spr in vbox)
        if r:
            lignes.append(r)
    lignes.sort(key=lambda r: -r['impact'])
    for i, r in enumerate(lignes, 1):
        r['rang'] = i
    return lignes


def ecrire(lignes, csv_path, md_path, top):
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLONNES, extrasaction='ignore'); w.writeheader()
        for r in lignes:
            w.writerow(r)
    n = len(lignes); dal = [r for r in lignes if r['mode'] == 'dalle']
    hors = [r for r in dal if r['pente'] is not None and not (0.44 <= r['pente'] <= 0.58)]
    terre = [r for r in dal if r['flanc_terre'] >= 0.5 and r['flanc_rel'] >= 0.02]
    L = ['# Audit isométrique des sprites de bâtiments (généré par tools/factory_ai/iso_audit.py)', '',
         f'{n} couples (type, sprite) mesurés ; {len(dal)} sont posés sur une dalle ; **{len(hors)} ont une pente hors 0,44-0,58** ; {len(terre)} gardent un flanc de terre visible (≥ 2 % de la largeur).', '',
         'Impact = surface à l\'écran (px² à zoom 1, en dizaines de milliers) × écart (0,4 pente + 0,2 flanc de terre + 0,4 hauteur vs cible). Hauteurs en mètres à 10 m par case. `iso_v2` = ce que le correctif logiciel `?iso=v2` récupère ; `rerendu_blender` = à refaire (voir RERENDU_BLENDER_ISO.md).', '',
         '| # | type | sprite | emprise | pente | h actuelle | h sprite | h iso v2 | h cible | flanc terre | impact | action |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in lignes[:top]:
        ft = ('%d px' % r['flanc_px']) if r['flanc_terre'] >= 0.5 and r['flanc_rel'] >= 0.02 else '-'
        L.append('| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (r['rang'], r['type'], r['sprite'], r['emprise'], r['pente'] if r['pente'] is not None else '-', r['h_actuelle_m'], r['h_sprite_m'], r['h_v2_m'], r['h_cible_m'] or '?', ft, r['impact'], r['action']))
    L += ['', f'CSV complet ({n} lignes) : `{os.path.basename(csv_path)}`. Limites : modèle orthographique (azimut 45°), hauteurs cibles = propositions à valider, flanc de terre = teinte ocre/brun sous l\'arête basse de la dalle ; pour les sprites dont la rangée la plus large est un toit en surplomb (`dalle_incertaine`), le centre de dalle est déduit du bas de la silhouette (règle du jeu).']
    open(md_path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def par_sprite(lignes):
    """Une ligne par sprite (la plus impactante), avec la liste des types qui l'utilisent."""
    d = {}
    for r in lignes:
        d.setdefault(r['sprite'], []).append(r)
    out = []
    for spr, rs in d.items():
        m = max(rs, key=lambda r: r['impact']); m = dict(m); m['types'] = ', '.join(sorted({r['type'] for r in rs})); m['impact_total'] = round(sum(r['impact'] for r in rs), 2); out.append(m)
    out.sort(key=lambda r: -r['impact_total'])
    return out


def ecrire_rerendu(lignes, chemin):
    sp = [r for r in par_sprite(lignes) if r['sprite'] not in G.EXCLUS_V2]
    prio = [r for r in sp if r['action'] == 'rerendu_blender']
    sec = [r for r in sp if r['action'].startswith('iso_v2') and r['sprite'] not in {x['sprite'] for x in prio} and r['pente'] is not None and not (0.44 <= r['pente'] <= 0.58)]
    cam = BG.camera((1, 1), 396, 10.0)
    L = ['# Re-rendu Blender des sprites de bâtiments : projection isométrique exacte (pente 0,500)', '',
         'Généré par `tools/factory_ai/iso_audit.py --rerendu` à partir de `iso_audit.csv` ; ne pas éditer à la main (relancer l\'outil). Aucun sprite existant n\'est remplacé : chaque sortie prend le suffixe `_v2` (règle de `ASSETS_VERROUILLES.md`).', '',
         '## 1. Pourquoi', '',
         'Le jeu dessine la grille à la pente 0,500 (case 132 × 66 px). Les sprites actuels sont rendus avec une caméra plus haute (pente 0,60 à 0,79) : le build les écrase de 0,5 / pente, ce qui rend la dalle juste mais raccourcit les volumes de 20 à 38 %. '
         'Un rendu à la bonne caméra supprime le problème à la source, sans écrasement (`sy = 1`) et sans flanc de terre. Le correctif logiciel `?iso=v2` (voir `docs/journal/iso_audit.md`) récupère une partie de la hauteur perdue ; ce qu\'il ne peut pas faire (hauteur cible, matière, flanc réel) passe par ce re-rendu.', '',
         '## 2. Gabarit de caméra (testé : `python3 tools/factory_ai/blender_iso_gabarit.py --sans-blender`, test `t146_iso_v2.js`)', '',
         '| Réglage | Valeur |', '|---|---|',
         '| Type de caméra | Orthographique |', '| Rotation (X, Y, Z) | 60°, 0°, 45° (élévation 30° : pente de dalle = sin 30° = 0,500) |',
         '| Position (cible à l\'origine) | (%.4f ; %.4f ; %.1f) m, soit 100 m × (0,6124 ; −0,6124 ; 0,5) |' % tuple(cam['location']),
         '| Pixels par mètre de sol (écran) | ppc / (10 m × √2) = **%.2f** pour ppc = 396 (3 px par px du jeu ; ppc = pixels par case) |' % cam['px_par_m'],
         '| Pixels par mètre de hauteur | 8,091 × ppc / 132 = **24,27** pour ppc = 396 (étage de 3,3 m = 80 px) |',
         '| Échelle orthographique | max(largeur_px, hauteur_px) / px_par_m (ex. 1 × 1 case, 444 × 489 px : %.4f m) |' % cam['ortho_scale'],
         '| Décalage vertical (`shift_y`) | calculé pour que le centre de dalle soit à la rangée `yc` ; le script le vérifie par projection (signe corrigé automatiquement) |',
         '| Axes | case du jeu (u, v) = (X Blender, −Y Blender) ; écran-droite = (X + Y)/√2 |',
         '| Soleil | direction de propagation (0,80 ; 0,35 ; −0,70) : flanc gauche clair, flanc droit sombre, ombre vers le bas-droite |',
         '| Sol | plan de la dalle sans épaisseur (aucun flanc de terre), fond transparent, couleur « Standard » |',
         '| Largeur de dalle | (l + p) / 2 × ppc ; hauteur de l\'image : marge + hauteur cible × 24,27 + dalle (colonne « Rendu conseillé ») |', '',
         'Sur le Mac (Blender installé) : `blender -b -P tools/factory_ai/blender_iso_gabarit.py -- --cases 2x2 --ppc 396 --haut-m 12 --rendre --out /tmp/gabarit` crée la scène de test (dalle + cube de 10 m), vérifie par projection puis sur l\'image rendue la pente (0,500 ± 0,005), la largeur du losange et les 24,27 px par mètre vertical, et sort en code 1 sinon. **Non exécuté ici** (Blender n\'est pas installé dans le conteneur) : le même calcul est testé en numpy, la partie `bpy` reste à lancer une fois sur le Mac.', '',
         '## 3. Contrôles de livraison (avant de brancher)', '',
         '- `python3 tools/factory_ai/asset_qa.py <dossier>` : pente 0,50 ± 0,03, aucun flanc (colonnes sous l\'arête basse), image non coupée, dalle centrée ;',
         '- `python3 tools/factory_ai/iso_audit.py` : hauteur affichée à ± 15 % de la cible, `flanc_px` = 0 ;',
         '- relecture indépendante (leçon 7) avec diff pixel contre l\'ancienne version (leçon 9) ; rien n\'est branché dans le jeu sans la validation de Rémy.', '',
         'Question ouverte : pour les emprises rectangulaires (2 × 1, 3 × 2…) le jeu dessine aujourd\'hui le sprite à `min(l, p)` cases de large (`p2Draw`, `Math.min(a.w, a.h)`), alors que la méthode alignée (`METHODE_ALIGNEE.md` R2) demande (l + p) / 2 cases. À trancher avant de re-rendre les usines moyennes et les centrales (colonne « Emprise »).', '',
         '## 4. À re-rendre en priorité (volume trop bas même après `?iso=v2`)', '',
         '| Prio | Sprite actuel | Sortie | Types | Emprise | Pente actuelle | h actuelle (m) | h après v2 (m) | h cible (m) | Rendu conseillé (px, ppc 396) | Notes |', '|---|---|---|---|---|---|---|---|---|---|---|']
    def ligne(i, r):
        l_, p_ = [int(x) for x in r['emprise'].split('x')]; hc = r['h_cible_m'] or 10
        c = BG.camera((l_, p_), 396, hc)
        notes = []
        if r['flanc_terre'] >= 0.5 and r['flanc_rel'] >= 0.02: notes.append('flanc de terre %d px : sol plat sans flanc' % r['flanc_px'])
        if r['dalle_incertaine']: notes.append('dalle mal détectée (toit en surplomb) : cadrer la dalle visible')
        if r['mode'] == 'sans_dalle': notes.append('objet sans dalle')
        if r['h_cible_m'] and r['h_v2_m'] and r['h_v2_m'] > 1.3 * r['h_cible_m']: notes.append('volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise')
        return '| %d | `%s` | `%s_v2.png` | %s | %s | %s | %s | %s | %s | %d × %d | %s |' % (i, r['sprite'], r['sprite'], r['types'], r['emprise'], r['pente'] if r['pente'] is not None else '-', r['h_actuelle_m'], r['h_v2_m'], r['h_cible_m'] or '?', c['res'][0], c['res'][1], ' ; '.join(notes) or '-')
    for i, r in enumerate(prio, 1): L.append(ligne(i, r))
    L += ['', '## 5. À re-rendre ensuite (pente hors 0,44-0,58, hauteur correcte après `?iso=v2`)', '', '| Prio | Sprite actuel | Sortie | Types | Emprise | Pente actuelle | h actuelle (m) | h après v2 (m) | h cible (m) | Rendu conseillé (px, ppc 396) | Notes |', '|---|---|---|---|---|---|---|---|---|---|---|']
    for i, r in enumerate(sec, len(prio) + 1): L.append(ligne(i, r))
    L += ['', 'Hors liste : les fermes (cultures, élevages 6 × 6, algues), l\'aéroport et les enseignes de façade sont lus en pixels par le code du jeu et suivent leurs propres consignes (`CONSIGNES_FERMES.md`) ; les sprites verrouillés de `ASSETS_VERROUILLES.md` ne sont jamais écrasés. Les hauteurs cibles sont des propositions (table `CIBLES_H` de `iso_audit.py`, 10 m par case) à faire valider par Rémy.']
    open(chemin, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.join(JEU, 'docs', 'journal')); ap.add_argument('--top', type=int, default=60)
    ap.add_argument('--csv'); ap.add_argument('--md'); ap.add_argument('--rerendu', nargs='?', const=os.path.join(ICI, 'RERENDU_BLENDER_ISO.md'))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    lignes = auditer()
    ecrire(lignes, a.csv or os.path.join(a.out, 'iso_audit.csv'), a.md or os.path.join(a.out, 'iso_audit.md'), a.top)
    if a.rerendu: ecrire_rerendu(lignes, a.rerendu)
    print(len(lignes), 'lignes ;', sum(1 for r in lignes if r['action'].startswith('rerendu')), 'à re-rendre ;', sum(1 for r in lignes if r['action'].startswith('iso_v2')), 'iso_v2')
