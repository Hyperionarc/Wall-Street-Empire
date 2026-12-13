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
    'bovins': dict(
        nom='fcattle', titre='Ferme bovine laitière (stabulation + laiterie)', emprise=(6, 6),
        bat=dict(bu0=4.0, bv0=6.0, L=40.0, W=22.0, egout=4.5, faite=7.5, mur=(150, 118, 84), toit=(128, 132, 130), faitage='u'),
        laiterie=dict(x0=40.0, x1=52.0, y0=2.0, y1=14.0, egout=3.6, faite=4.6),
        portes_x=[8.0, 24.0],
        quai=dict(x0=42.0, x1=50.0, prof=4.0, haut=1.1, y=14.0),      # quai de la laiterie (camion de lait)
        silos=[('fourrage', 58.0, 40.0, 2.2, 7.0)],
        vehicules=[('camion_citerne', 53.0, 30.0, 'v'), ('tracteur', 57.5, 52.0, 'u'), ('remorque_balles', 49.5, 52.0, 'u')],
        equipements=[
            ('Grande stabulation + aile laiterie (salle de traite)', True, True),
            ('Logettes de couchage + couloirs raclés (racleur)', False, True),
            ('Table d\'alimentation + râteliers à BALLES RONDES', False, True),
            ('Quai de traite, postes, tank à lait inox', True, True),
            ('Camion-citerne de lait au quai (une cabine, sans logo)', True, False),
            ('Aire d\'exercice bétonnée clôturée', True, False),
            ('Balles rondes stockées dehors (pyramides)', True, True),
            ('Silo-couloir / fourrage', True, False),
            ('Tracteur (une cabine) + remorque de balles', True, False),
            ('Ouvrier (1,75 m)', False, True)],
        betail='vache', n_ext=11, n_int=26, E_porc_ext=2.0)       # E_porc_ext = longueur de référence pour normaliser les distances du test de répartition (vache ~ 2,4 m),
}


def markdown():
    L = ['# Dossiers de conception des fermes (extérieur + intérieur)', '',
         'Généré par `python3 dossiers_fermes.py` : une seule source (`dossiers_fermes.py`) pour les deux gabarits (`scenes_fermes.py`), donc le même bâtiment dehors et dedans.', '']
    for cle, D in DOSSIERS.items():
        b = D['bat']
        L += [f'## {D["titre"]}', '', f'- Type du jeu : `{D["nom"]}`, emprise {D["emprise"][0]}x{D["emprise"][1]} cases (1 case = 10 m, soit {D["emprise"][0] * 10} x {D["emprise"][1] * 10} m).',
              f'- Bâtiment d\'élevage : {b["L"]:.0f} x {b["W"]:.0f} m, égout {b["egout"]} m, faîtage {b["faite"]} m, murs RGB {b["mur"]}, toit RGB {b["toit"]}.',
              f'- Silos : ' + ', '.join(f'{t} (r {r} m, h {h} m)' for t, _u, _v, r, h in D['silos']) + '.',
              f'- Véhicules : ' + ', '.join(f'{n} (cap {a})' for n, _u, _v, a in D['vehicules']) + '.', '',
              '| Équipement | Visible dehors | Visible dedans |', '|---|---|---|']
        L += [f'| {n} | {"oui" if e else "-"} | {"oui" if i else "-"} |' for n, e, i in D['equipements']] + ['']
    return '\n'.join(L)


if __name__ == '__main__':
    import os
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'DOSSIERS_FERMES.md'), 'w').write(markdown()); print('ok')
