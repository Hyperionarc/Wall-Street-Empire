#!/usr/bin/env python3
"""DOSSIERS DE CONCEPTION des fermes : UNE source de vérité par ferme, lue par les DEUX gabarits (extérieur et coupe intérieure) et par les contrôles.
Chaque équipement a deux drapeaux : visible dehors / visible dedans. Les mesures (m) sont communes aux deux vues, donc c'est le MÊME bâtiment.
Repère bâtiment : x le long du long pan (0 = pignon arrière), y en travers (0 = long pan arrière), cap du bâtiment = axe u du jeu (u = bu0 + x, v = bv0 + y)."""
HERBE = (135, 146, 82)         # moyenne du sol du jeu mesurée sur capture (Lab 58,-14,32) : voir METHODE_ALIGNEE.md
DOSSIERS = {
    'cochons': dict(
        nom='fpig', titre='Ferme de cochons (naisseur-engraisseur, plain-pied)', emprise=(6, 6),
        bat=dict(bu0=6.0, bv0=26.0, L=48.0, W=16.0, egout=3.8, faite=6.8, mur=(172, 100, 78), toit=(122, 128, 126), faitage='u'),
        portes_x=[5.0, 17.0, 29.0],          # portes à double battant sur le long pan avant (+y)
        quai=dict(x0=34.0, x1=44.0, prof=4.0, haut=1.1),    # quai relevé le long du long pan avant, rampe vers +y
        silos=[('grain', 57.8, 27.5, 1.9, 9.0), ('grain', 57.8, 33.5, 1.9, 9.0), ('aliment', 57.8, 39.5, 1.5, 7.5)],
        vehicules=[('camion_betail', 45.0, 52.5, 'v', 1.1)],
        equipements=[
            ('Bâtiment d\'élevage unique, toit à 2 pans fibrociment, ventilation faîtière', True, True),
            ('Boxes à caillebotis + cloisons basses', False, True),
            ('Lignes d\'auges + nourrisseurs automatiques (bien visibles)', False, True),
            ('Abreuvoirs à tétines', False, True),
            ('Silos à grains (2) + silo d\'aliment (1)', True, True),
            ('Vis / tuyaux de transfert silos -> bâtiment (jusqu\'aux auges)', True, True),
            ('Quai relevé + rampe de chargement', True, True),
            ('Camion porteur de bétail, une seule cabine, sans logo', True, False),
            ('Balles rondes stockées sobrement (sans tracteur)', True, False),
            ('Grand parc de terre battue (partie haute) : clôtures, abri ouvert, auges sur dalle, bauge, 40 à 70 porcs', True, False),
            ('Cuve à lisier ronde (+ tuyau vers le bâtiment)', True, False),
            ('Ouvrier (1,75 m)', False, True)],
        betail='porc', n_ext=62, n_int=48, E_porc_ext=1.8, E_porc_int=1.35, graine_gabarit=78),
    'poulets': dict(
        nom='fchicken', titre='Ferme de poulets (pondeuses/chair en bâtiments industriels)', emprise=(6, 6),
        bat=dict(bu0=5.0, bv0=7.0, L=50.0, W=12.0, egout=3.0, faite=5.0, mur=(206, 202, 190), toit=(126, 132, 134), faitage='u'),
        bat2=dict(bu0=5.0, bv0=25.0, L=50.0, W=12.0, egout=3.0, faite=5.0),
        portes_x=[10.0, 38.0],
        quai=dict(x0=20.0, x1=30.0, prof=4.0, haut=1.1),
        silos=[('aliment', 59.0, 12.0, 1.4, 7.0), ('aliment', 59.0, 31.0, 1.4, 7.0)],
        vehicules=[('camion_betail', 30.0, 44.0, 'v'), ('tracteur', 46.0, 50.0, 'u'), ('remorque_balles', 38.0, 50.0, 'u')],
        equipements=[
            ('Deux longs poulaillers industriels (bardage clair, toit 2 pans)', True, True),
            ('Cheminées / extracteurs de ventilation sur le faîtage', True, True),
            ('Lignes de mangeoires (assiettes sur chaîne)', False, True),
            ('Lignes d\'abreuvoirs à tétines', False, True),
            ('Pondoirs (rangée centrale + contre le mur) et perchoirs', False, True),
            ('Silos d\'aliment (2) + vis de transfert', True, True),
            ('Quai de chargement + rampe', True, True),
            ('Camion de ramassage, une seule cabine, sans logo', True, False),
            ('Tracteur (une cabine) + remorque de paille', True, False),
            ('Ouvrier (1,75 m)', False, True)],
        betail='poule', n_ext=0, n_int=150),
    'poulets_v2': dict(
        nom='fchicken', titre='Ferme de poulets v2 (un poulailler + grand parc herbeux plein air)', emprise=(6, 6),
        bat=dict(bu0=2.0, bv0=33.0, L=50.0, W=12.0, egout=3.0, faite=5.0, mur=(206, 202, 190), toit=(126, 132, 134), faitage='u'),       # même bâtiment (50 x 12, murs, toit) que la coupe intérieure verrouillée
        portes_x=[10.0, 38.0],
        quai=dict(x0=20.0, x1=30.0, prof=2.5, haut=1.1, rampe=3.0),
        parc=[(0.8, 0.8), (59.2, 0.8), (59.2, 45.5), (53.5, 45.5), (53.5, 32.2), (0.8, 32.2)],     # polygone (u, v) en m : haut ET droite de la parcelle, derrière le bâtiment
        silos=[('aliment', 5.0, 50.0, 1.5, 7.5)],                                                   # UN seul silo, en bas à gauche (logistique)
        vehicules=[('camion_betail', 28.0, 54.6, 'v', 1.0)],                                         # UNE cabine (sprite déjà contrôlé F3)
        equipements=[
            ('Un seul long poulailler industriel (bardage clair, toit 2 pans) : le même que la coupe intérieure', True, True),
            ('Cheminées / extracteurs de ventilation sur le faîtage', True, True),
            ('Grand parc en plein air, HERBE (haut et droite de la parcelle, >= 50 % de l\'emprise), clôturé', True, False),
            ('Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment', True, False),
            ('Abris bas (cabanes à poules), mangeoires rondes et abreuvoirs ronds dans le parc', True, False),
            ('Un silo d\'aliment + vis de transfert vers le bâtiment', True, True),
            ('Quai de chargement + rampe', True, True),
            ('Camion de ramassage, une seule cabine, sans logo', True, False),
            ('Palettes de caisses d\'oeufs, balles de paille, petite cuve d\'eau', True, False),
            ('Lignes de mangeoires à poules, abreuvoirs, pondoirs, perchoirs (coupe verrouillée)', False, True)],
        betail='poule', n_ext=125, n_int=150, E_poule=4.2),
    'poulets_v3': dict(
        nom='fchicken', titre='Ferme de poulets v3 (un poulailler, quai surélevé, parc herbeux avec mangeoires et abreuvoirs ronds)', emprise=(6, 6),
        bat=dict(bu0=2.0, bv0=33.0, L=50.0, W=12.0, egout=3.0, faite=5.0, mur=(206, 202, 190), toit=(126, 132, 134), faitage='u'),
        portes_x=[10.0, 38.0],
        quai=dict(x0=20.0, x1=30.0, prof=3.5, haut=1.3),                        # QUAI RELEVÉ le long du long pan avant, face verticale, escalier d'un côté ; PAS de rampe (même x0..x1 que la coupe)
        parc=[(0.8, 0.8), (59.2, 0.8), (59.2, 45.5), (53.5, 45.5), (53.5, 32.2), (0.8, 32.2)],
        silos=[('aliment', 5.0, 50.0, 1.5, 7.5)],
        vehicules=[('camion_betail', 27.0, 53.4, 'v', 1.0)],                    # arrière du camion collé à la face du quai (v = 48,5)
        equipements=[
            ('Un seul long poulailler industriel (bardage clair, toit 2 pans) : le même que la coupe intérieure', True, True),
            ('Cheminées / extracteurs de ventilation sur le faîtage', True, True),
            ('Quai de chargement surélevé (1,3 m, face verticale, escalier) le long du bâtiment, porte du bâtiment au niveau du quai', True, True),
            ('Camion de ramassage, une seule cabine, collé au quai', True, False),
            ('Un silo d\'aliment relié au bâtiment par une vis de transfert', True, True),
            ('Grand parc en plein air, HERBE (haut et droite, >= 50 % de l\'emprise), clôturé', True, False),
            ('Mangeoires rondes à assiette (galvanisées, comme dans la coupe), longues auges, abreuvoirs ronds : répartis dans le parc, poules autour', True, True),
            ('Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment', True, False),
            ('Abris bas (cabanes à poules)', True, False),
            ('AUCUN accessoire sans usage (palettes, caisses, balles, cuve retirés)', True, False)],
        betail='poule', n_ext=125, n_int=150, E_poule=4.2),
    'poulets_v4': dict(
        nom='fchicken', titre='Ferme de poulets v4 (poulailler élargi, quai, route d\'accès, camion à l\'entrée, silo à grains + tracteur sur herbe, mangeoires jaunes)', emprise=(6, 6),
        bat=dict(bu0=2.0, bv0=32.0, L=52.0, W=14.0, egout=4.0, faite=6.4, mur=(206, 202, 190), toit=(126, 132, 134), faitage='u'),
        portes_x=[12.0],                                                         # UNE porte piéton ; avec la porte de quai : 2 portes côté cour
        quai=dict(x0=38.0, x1=50.0, prof=3.5, haut=1.3),                         # quai côté route (à droite), face verticale ; PAS de rampe
        parc=[(0.8, 0.8), (59.2, 0.8), (59.2, 46.7), (54.8, 46.7), (54.8, 31.2), (0.8, 31.2)],
        silos=[('grains', 6.5, 49.8, 2.4, 9.0)],                                 # silo-trémie à grains relié au bâtiment par une vis de transfert
        route=[(0.0, 55.5), (60.0, 55.5), (60.0, 60.0), (0.0, 60.0)],            # route d'accès le long du bord (bas), asphalte, mène au quai / au camion
        tracteur=('tracteur', 15.0, 51.5, 'u', 1.15),                            # sur l'herbe, à côté du silo à grains
        vehicules=[('camion_betail', 46.0, 54.4, 'v', 1.0)],                     # tout à l'entrée, côté route, arrière collé à la face du quai (v = 49,5), cabine vers la route
        equipements=[
            ('Un seul long poulailler industriel, ÉLARGI (52 x 14 m, +21 % de surface) : bardage clair, toit 2 pans', True, True),
            ('Cheminées / extracteurs de ventilation sur le faîtage', True, True),
            ('Deux portes seulement côté cour : porte de quai (au niveau du quai) + une porte piéton', True, True),
            ('Quai de chargement surélevé (1,3 m, face verticale, escalier) côté route, porte du bâtiment au niveau du quai', True, True),
            ('Route d\'accès en asphalte le long du bord, jusqu\'au quai', True, False),
            ('Camion de ramassage, une seule cabine, à l\'entrée côté route, arrière collé au quai, prêt à partir', True, False),
            ('Un silo à grains (trémie) relié au bâtiment par une vis de transfert', True, True),
            ('Un tracteur garé sur l\'herbe à côté du silo à grains', True, False),
            ('Grand parc en plein air, HERBE (haut et droite, >= 50 % de l\'emprise), clôturé', True, False),
            ('Mangeoires rondes JAUNES à assiette, longues auges jaunes, abreuvoirs ronds gris-bleu : répartis dans le parc, poules autour', True, True),
            ('Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment', True, False),
            ('Abris bas (cabanes à poules)', True, False),
            ('AUCUN accessoire sans usage (ni palettes, ni caisses, ni balles, ni cuve)', True, False)],
        betail='poule', n_ext=125, n_int=150, E_poule=4.2),
    'bovins': dict(
        nom='fcattle', titre='Ferme bovine laitière (stabulation + salle de traite rotative)', emprise=(6, 6),
        bat=dict(bu0=4.0, bv0=25.0, L=36.0, W=22.0, egout=4.5, faite=7.5, mur=(150, 118, 84), toit=(128, 132, 130), faitage='u'),
        parloir=dict(r=9.5, nb=20, r_plateau=7.7, r_postes=5.6, h_plateau=0.9, egout=4.5, faite=12.5, mur=(214, 208, 196), toit=(110, 116, 118)),     # salle de traite ROTATIVE (rotolactor) accolée au pignon droit : cylindre + toit conique
        portes_x=[8.0, 24.0],
        quai=dict(x0=42.0, x1=50.0, prof=4.0, haut=1.1, y=14.0),      # (inutilisé pour les bovins : quai de lait dessiné dans scenes_fermes)
        silos=[('fourrage', 8.0, 51.0, 2.2, 7.0)],
        vehicules=[('camion_citerne', 50.0, 55.3, 'v', 1.0)],
        equipements=[
            ('UN grand bâtiment : stabulation à logettes + salle de traite rotative accolée (volume circulaire à toit conique)', True, True),
            ('Logettes de couchage + couloirs raclés (racleur)', False, True),
            ('Table d\'alimentation + râteliers à BALLES RONDES', False, True),
            ('Salle de traite rotative : plateforme circulaire surélevée, 20 postes en rayon, bras de traite, couloir d\'entrée/sortie, ouvrier au centre', True, True),
            ('Tank à lait inox + tuyaux de lait depuis la salle de traite', True, True),
            ('Camion-citerne de lait au quai (une cabine, sans logo)', True, False),
            ('Grand pré herbeux clôturé (partie haute) avec abreuvoirs, 30 à 40 vaches actives', True, False),
            ('Balles rondes stockées dehors (pyramides) + silo de fourrage', True, False),
            ('Ouvrier (1,75 m)', False, True)],
        betail='vache', n_ext=52, n_int=56, E_vache=1.5, E_porc_ext=2.0)       # E_vache = facteur de lisibilité des vaches dehors ; E_porc_ext = longueur de référence pour normaliser les distances du test de répartition
}


def markdown():
    L = ['# Dossiers de conception des fermes (extérieur + intérieur)', '',
         'Généré par `python3 dossiers_fermes.py` : une seule source (`dossiers_fermes.py`) pour les deux gabarits (`scenes_fermes.py`), donc le même bâtiment dehors et dedans.', '']
    for cle, D in DOSSIERS.items():
        b = D['bat']
        L += [f'## {D["titre"]}', '', f'- Type du jeu : `{D["nom"]}`, emprise {D["emprise"][0]}x{D["emprise"][1]} cases (1 case = 10 m, soit {D["emprise"][0] * 10} x {D["emprise"][1] * 10} m).',
              f'- Bâtiment d\'élevage : {b["L"]:.0f} x {b["W"]:.0f} m, égout {b["egout"]} m, faîtage {b["faite"]} m, murs RGB {b["mur"]}, toit RGB {b["toit"]}.',
              f'- Silos : ' + ', '.join(f'{t} (r {r} m, h {h} m)' for t, _u, _v, r, h in D['silos']) + '.',
              f'- Véhicules : ' + ', '.join(f'{n} (cap {a})' for n, _u, _v, a, *_f in D['vehicules']) + '.', '',
              '| Équipement | Visible dehors | Visible dedans |', '|---|---|---|']
        L += [f'| {n} | {"oui" if e else "-"} | {"oui" if i else "-"} |' for n, e, i in D['equipements']] + ['']
    return '\n'.join(L)


if __name__ == '__main__':
    import os
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'DOSSIERS_FERMES.md'), 'w').write(markdown()); print('ok')
