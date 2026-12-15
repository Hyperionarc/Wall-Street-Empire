#!/usr/bin/env python3
"""Génère DOSSIER_LAITERIE_V3.md : dossier de conception de la laiterie v3 (plan 6 x 6 cases, case par case, équipements dehors / dedans, règles F et I vérifiables, références de Rémy reprises).
Source unique : scenes_laiterie3.D (extérieur) et scenes_laiterie3_int (intérieur). Aucune valeur écrite à la main ici pour la géométrie.   /root/imggen/venv/bin/python dossier_laiterie3.py"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie3 as S3, scenes_laiterie3_int as SI
D = S3.D


def rect(u0, v0, u1, v1): return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


OBJ = [('Stabulation (toit gris, murs crème)', rect(D['stab']['u0'], D['stab']['v0'], D['stab']['u1'], D['stab']['v1'])),
       ('Salle de traite rotative DANS son bâtiment (toit 2 pans)', rect(D['traite']['u0'], D['traite']['v0'], D['traite']['u1'], D['traite']['v1'])),
       ('Laiterie blanche (tank, prise de transfert)', rect(D['laiterie']['u0'], D['laiterie']['v0'], D['laiterie']['u1'], D['laiterie']['v1'])),
       ('Aire de collecte béton + camion-citerne', D['aire_collecte']),
       ('Route d\'accès (asphalte)', D['route']),
       ('3 silos couloirs identiques (bâche)', rect(D['silos']['u0'], D['silos']['v0'], D['silos']['u0'] + 3 * D['silos']['larg'] + 2 * D['silos']['mur'], D['silos']['v1'])),
       ('Tracteur + remorque à balles', rect(7.5, 37.0, 11.5, 48.5)),
       ('Hangar à matériel', rect(D['hangar']['u0'], D['hangar']['v0'], D['hangar']['u1'], D['hangar']['v1'])),
       ('Pyramide de balles rondes 5-4-3', rect(D['balles']['u0'], D['balles']['v'] - 0.7, D['balles']['u0'] + 6.5, D['balles']['v'] + 0.7)),
       ('6 niches à veaux blanches', rect(D['niches']['u0'], D['niches']['v'] - 0.9, D['niches']['u0'] + D['niches']['n'] * D['niches']['pas'] + 0.2, D['niches']['v'] + 0.9)),
       ('Fosse à lisier clôturée', rect(D['fosse']['u0'], D['fosse']['v0'], D['fosse']['u1'], D['fosse']['v1'])),
       ('Pré clos (herbe, vaches debout / broutant)', D['parc']),
       ('Parc d\'attente béton clôturé', D['aire_attente'])]
PTS = [('3 abreuvoirs', [(a[0], a[1]) for a in D['abreuvoirs']]), ('3 râteliers à balle ronde', list(D['rateliers'])), ('Ouvriers (3)', [(22.6, 47.6), (12.6, 43.6), (36.6, 31.0)])]


def dans(P, u, v): return S3.dans_poly(P, u, v)


def contenu_case(i, j):
    u0, v0 = i * 10, j * 10; out = []
    for nom, P in OBJ:
        n = sum(dans(P, u0 + a * 1.0 + 0.5, v0 + b * 1.0 + 0.5) for a in range(10) for b in range(10))
        if n >= 10: out.append(nom)
    for nom, pts in PTS:
        k = [p for p in pts if u0 <= p[0] < u0 + 10 and v0 <= p[1] < v0 + 10]
        if k: out.append(f'{nom} ({len(k)})')
    return out or ['herbe nue ou gravier (sans objet)']


def main():
    L = []; A = L.append
    A('# Dossier de conception : laiterie v3 (bovins)\n')
    A('Produit par `dossier_laiterie3.py` à partir de `scenes_laiterie3.py` (extérieur) et `scenes_laiterie3_int.py` (intérieur). Recherche : `RECHERCHE_LAITERIE.md`. Références de Rémy : `references_remy/`.')
    A('Plan : 60 x 60 m = 6 x 6 cases de 10 m. u va vers le bas-droite de l\'écran, v vers le bas-gauche. Projection du jeu : losange 2:1 de 960 px de large dans une image de 1024 x 640 px, pente 0,5 (arêtes de 26,57°), sol plat sans épaisseur.\n')
    A('## 1. Ce que Rémy a demandé (v2 -> v3) et la réponse du dossier\n')
    A('| Défaut de la v2 | Réponse v3 |\n|---|---|')
    for a, b in [('Artefacts nombreux', 'Aucun animal, véhicule ni humain dans la peinture FLUX : tous posés ensuite en sprites isolés propres ; audit par tuiles à 100 % (PROTOCOLE_AUDIT.md).'),
                 ('Auges / mangeoires pas finies', '3 abreuvoirs complets (bac, eau, tuyau + flotteur) et 3 râteliers à balle ronde dans le pré ; dedans : 2 auges à foin avec foin visible derrière 2 barrières vertes.'),
                 ('Vaches « mortes », couchées à plat', 'Pose couchée interdite (sprite « tête au sol » écarté) : vaches debout ou broutant seulement.'),
                 ('Citerne à lait seule au sol', 'Aucune citerne dehors : le tank est dans la laiterie (bâtiment), le camion se branche sur la prise du mur.'),
                 ('Salle de traite ronde à toit conique (« yourte »)', 'Salle de traite = bâtiment rectangulaire à toit 2 pans collé à la stabulation (L) ; le carrousel n\'existe qu\'à l\'intérieur.'),
                 ('Pas une vraie laiterie, vue de dessus, qui ait du sens', 'Plan issu de la recherche (flux : herbe/ensilage -> table d\'alimentation ; vaches -> attente -> traite -> pré ; lait -> prise -> camion ; lisier -> fosse loin de la route).')]:
        A(f'| {a} | {b} |')
    A('\n## 2. Références de Rémy reprises (`references_remy/`)\n')
    A('| Référence | Ce qui est repris | Où |\n|---|---|---|')
    for a, b, c in [('1 : stabulation (aire d\'alimentation)', 'bâtiment TRÈS long, couloir d\'alimentation central en terre, barrières vertes (cornadis), vaches alignées tête à l\'auge de chaque côté, charpente métallique', 'intérieur : 2 rangées face à face de 22 vaches, barrières vertes à barreaux, auges à foin ; extérieur : stabulation 34 x 14 m'),
                    ('2 : salle de traite rotative', 'carrousel dans un grand bâtiment à toit de charpente, ~20 vaches la tête vers l\'extérieur, garde-corps, bras bleus, sol clair', 'intérieur : carrousel de 18 postes, bras bleus, garde-corps inox, fosse centrale, griffes branchées sous le pis ; extérieur : bâtiment à toit 2 pans (jamais un cône)'),
                    ('3 : vue aérienne d\'une vraie laiterie', 'grand bâtiment gris + petit bâtiment de traite en L, cour d\'herbe, 3 silos couloirs bâchés parallèles avec tracteur, niches blanches alignées, hangar, route', 'extérieur : L stabulation + traite, pré au centre, 3 silos identiques + tracteur et remorque, 6 niches, hangar, route')]:
        A(f'| {a} | {b} | {c} |')
    A('\n## 3. Plan 6 x 6 case par case (extérieur)\n')
    A('Colonnes = u (0 à 60 m, vers le bas-droite), lignes = v (0 à 60 m, vers le bas-gauche). Un objet est cité dans une case s\'il en couvre au moins 10 % (10 m²).\n')
    A('| v \\ u | ' + ' | '.join(f'u {i * 10}-{i * 10 + 10}' for i in range(6)) + ' |\n|---|' + '---|' * 6)
    for j in range(6):
        A(f'| v {j * 10}-{j * 10 + 10} | ' + ' | '.join('<br>'.join(contenu_case(i, j)) for i in range(6)) + ' |')
    A('\n## 4. Coordonnées exactes (mètres)\n')
    A('| Élément | Position / taille | Remarque |\n|---|---|---|')
    s_, t_, l_ = D['stab'], D['traite'], D['laiterie']
    rows = [('Stabulation', f"u {s_['u0']}-{s_['u1']}, v {s_['v0']}-{s_['v1']} ; égout {s_['egout']} m, faîtage {s_['faite']} m ; axe v", '2 portes seulement (grande porte centrale + porte piéton) sur le pignon côté cour'),
            ('Bâtiment de traite', f"u {t_['u0']}-{t_['u1']}, v {t_['v0']}-{t_['v1']} ; égout {t_['egout']} m, faîtage {t_['faite']} m ; axe u", 'même toit et murs que la stabulation ; forme un L ; porte de sortie des vaches + bandeau vitré'),
            ('Laiterie', f"u {l_['u0']}-{l_['u1']}, v {l_['v0']}-{l_['v1']} ; égout {l_['egout']} m, faîtage {l_['faite']} m", f"blanche ; prise de transfert du lait à {D['port_lait']} ; cheminée inox"),
            ('Aire de collecte', f"{D['aire_collecte']}", 'béton ; camion-citerne (UNE cabine) l\'arrière collé à la prise, cabine vers +u'),
            ('Route', 'v 56-60, toute la largeur', 'asphalte, ligne d\'axe pointillée'),
            ('Silos couloirs', f"3 identiques : largeur {D['silos']['larg']} m, murs {D['silos']['h_mur']} m, ensilage {D['silos']['h_ens']} m, u0 {D['silos']['u0']}, v {D['silos']['v0']}-{D['silos']['v1']}", 'bâche sombre, face d\'attaque jaune vers +v'),
            ('Tracteur + remorque', f"{D['tracteur'][1:3]} et {D['remorque'][1:3]}, cap +v", 'attelés devant les silos (gravier)'),
            ('Pré clos', f"{D['parc']}", '30 % du losange ; chemin de vaches vers le parc d\'attente'),
            ('Abreuvoirs', f"{[a[:2] for a in D['abreuvoirs']]}", 'bac béton, eau bleue, tuyau + flotteur'),
            ('Râteliers', f"{D['rateliers']}", 'balle ronde dans un anneau galvanisé')]
    for r in rows: A(f'| {r[0]} | {r[1]} | {r[2]} |')
    A('\n## 5. Équipements : dehors / dedans (cohérence)\n')
    A('| Équipement | Dehors | Dedans |\n|---|---|---|')
    for lab, o, i in S3.EQUIPEMENTS: A(f"| {lab} | {'oui' if o else '-'} | {'oui' if i else '-'} |")
    A('\n## 6. Règles vérifiables (verifier_laiterie3.py)\n')
    A('Statut : **VÉRIFIÉE** = mesurée sur l\'image, les sprites posés ou le gabarit ; **HYPOTHÈSE** = heuristique, contrôle à l\'oeil obligatoire (PROTOCOLE_AUDIT.md).\n')
    A('| Code | Règle | Seuil | Statut |\n|---|---|---|---|')
    for r in [('R1-R15', 'géométrie du jeu : pente 2:1, largeur 960 px, sol plat sans épaisseur, centrage, silhouette = gabarit (IoU >= 0,9), lumière haut-gauche, losange plein', 'voir verifier_regles.py', 'VÉRIFIÉE'),
              ('F1', 'vaches posées', '30 à 40', 'VÉRIFIÉE'), ('F2', 'vaches debout / broutant ; couchées = 0', '>= 80 % ; 0', 'VÉRIFIÉE'), ('F3', 'aucune vache fusionnée ou cachée à plus de 25 %', '0', 'VÉRIFIÉE'),
              ('F4', 'aucune vache sur un bâtiment, un abreuvoir, un râtelier, une clôture, hors du pré', '0', 'VÉRIFIÉE'), ('F5', 'aucun animal peint par FLUX (taches non herbeuses dans le pré)', '0', 'VÉRIFIÉE'),
              ('F6', 'aucune citerne seule au sol', '0', 'VÉRIFIÉE (gabarit)'), ('F7', 'aucun toit conique ni bâtiment rond', '0', 'VÉRIFIÉE sur le gabarit ; HYPOTHÈSE sur l\'image'),
              ('F8', 'abreuvoirs complets et râteliers détectés', '>= 3 + >= 3', 'VÉRIFIÉE (couleur) ; HYPOTHÈSE (achèvement)'), ('F9', '3 silos identiques', 'DeltaE <= 9', 'VÉRIFIÉE'),
              ('F10', 'camion-citerne unique, une cabine, collé à la prise (<= 2 m) sur l\'aire', '<= 2 m', 'VÉRIFIÉE'), ('F11', 'tracteur attelé à la remorque', 'jeu <= 0,8 m', 'VÉRIFIÉE'),
              ('F12', 'ouvriers posés dehors', '>= 2', 'VÉRIFIÉE'), ('F13', 'route d\'asphalte au bord', '>= 70 %', 'VÉRIFIÉE'), ('F14', 'pas de grand vide : plus grand disque d\'herbe libre', '<= 8 m', 'VÉRIFIÉE'),
              ('F15', 'couleur de l\'herbe = sol du jeu', 'DeltaE <= 6', 'VÉRIFIÉE'), ('F16', 'aucun texte / logo (OCR)', '0', 'VÉRIFIÉE'), ('F17', 'pré = 20 à 40 % du losange', '20..40 %', 'VÉRIFIÉE'),
              ('I1-I14', 'intérieur : voir verifier_laiterie3.py (carrousel, 2 rangées face à face avec foin, >= 40 vaches debout, >= 3 humains, tank + jauge, couleurs des murs = extérieur, aucune fusion)', 'voir tableau', 'VÉRIFIÉE / HYPOTHÈSE')]:
        A(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} |')
    A('\n## 7. Intérieur (coupe isométrique assumée)\n')
    c = SI.CARRE
    A(f"- Même repère (u, v) et mêmes murs que l'extérieur ; toit et murs avant retirés (soubassement 0,5 m), murs arrière pleine hauteur ; fiche 1280 x 800, fond transparent.\n"
      f"- Stabulation : couloir d'alimentation central en terre (u {SI.BARR_U[0]}-{SI.BARR_U[1]}), 2 barrières vertes à barreaux, 2 auges à foin ({SI.AUGES}), 2 rangées de 22 vaches face à face (la tête à la barrière), logettes vides derrière (aucune vache couchée), 2 abreuvoirs.\n"
      f"- Salle de traite : carrousel dans le bâtiment de traite, centre ({c['cu']}, {c['cv']}), rayon {c['R']} m, {c['nb']} postes (2 vides à l'entrée), fosse du trayeur au centre, anneau de lait inox, bras bleus, garde-corps ; vaches tête vers l'extérieur, griffes bleues branchées sous le pis.\n"
      f"- Laiterie : 2 tanks à lait inox horizontaux (axes u {SI.TANKS}) avec jauge de niveau, tuyaux de lait depuis le carrousel, sortie vers la prise du mur extérieur.\n"
      "- Humains (sprites propres) : 1 trayeur qui pose une griffe, 1 qui contrôle sur tablette (dans la fosse), 1 à la jauge du tank, 1 qui marche dans la stabulation.\n"
      "- FLUX ne peint que le lieu VIDE ; vaches et humains sont des sprites posés : aucune fusion possible.")
    open(os.path.join(ICI, 'DOSSIER_LAITERIE_V3.md'), 'w').write('\n'.join(L) + '\n'); print('ok')


if __name__ == '__main__': main()
