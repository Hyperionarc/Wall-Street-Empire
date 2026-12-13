# Assets à revoir (liste ciblée, rien n'est refait sans accord de Rémy)

Base : mesures de pente et d'épaisseur de sol sur les 208 sprites cloud (script de mesure), recoupées avec ce qui a été vu sur les planches. Les mesures seules donnent des faux positifs (ombres, caisses) : la liste ci-dessous est celle qui a été recoupée à l'œil.

## A. Terrain « diorama » : flanc de terre sous le sprite + pente ≠ 0,5 (défauts 1 et 2 de Rémy)
Pente mesurée 0,6 à 0,8 au lieu de 0,5, épaisseur de terre 35 à 180 px.
- Pétrole et gaz (5) : puits_petrole, puits_petrole_pompe, puits_gaz, gisement_petrole, gisement_gaz
- Gisements (14) : argile, bauxite, charbon, cuivre, fer, graphite, lithium, nickel_chrome, or, phosphate, potasse, sel, silice, zinc
- Mines (14) : bauxite, charbon, cuivre, cuivre_niveau3, fer, graphite, lithium, nickel_chrome, or, phosphate, potasse, sel, zinc, + camp_bucherons
- Carrières (3) : carriere, carriere_argile, carriere_silice
- Énergie (4) : centrale_solaire, centrale_charbon, centrale_nucleaire, eolienne
- Industrie (6) : usine_petite_f1, usine_moyenne_f2, usine_grande_f3, usine_f4_mega, fonderie, entrepot
- Tertiaire et services (7) : data_center, data_center_campus, centre_rd, banque, agence_immo, station_tv, stade_sport, yacht_club
- Chantiers (7) : chantier_petit, moyen, bloc, naval, ponton, portique, stock, travelift
- Port (4) : terminal_portuaire, grue_portique, port_porte_conteneurs, navire_cargo
- Élevages (4) : fcattle, fchicken, fpig (essai en cours), fsheep
Total : environ 70 sprites.

## B. Défauts de contenu connus (à corriger quel que soit le diorama)
- puits_gaz : petits objets sur grande dalle ; eolienne trop petite ; centrale_nucleaire (un réacteur de forme étrange) ; centrale_charbon trop petite ; grue_portique isolée.
- Véhicules et personnages : contrôler que chaque camion/tracteur/chariot n'a qu'une seule cabine et aucun logo (le camion de la ferme de cochons en avait deux).
- Petits objets minuscules sur leur case : plaques_acier, peaux_cuir, palette_vide, extincteur, panneau_securite (échelle à recaler).
- table_de_coupe_tissu : encore chargée.
- Intérieur du mall (centre commercial) : manque de détails et de beauté (signalé par Rémy) : à produire/améliorer, hors lots de la nuit.
- fcattle, fsheep, fchicken : refaire dans la méthode alignée (en cours pour les cochons).

## C. À ne PAS refaire sans nouveau retour de Rémy
- Annexes de ferme (bat_ferme_*, chais), machines et intérieur (presse, fours, robot, laser, machines à coudre, convoyeurs, murs, sols, mobilier, ouvriers), bacs, palettes, racks, chariots, animaux isolés.
- Ville (style maquette actuel) : décision de style en attente.
- Sprites du Mac : intacts.

## D. Point de méthode
Pour tout sprite refait : gabarit à la projection du jeu, sol plat, règles mesurées (verifier_regles.py) ET contrôles de contenu (une cabine, pas de logo, accès, équilibre). Aucun push sans accord.
