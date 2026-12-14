# Recherche : élevage industriel de poules pondeuses (intérieur du poulailler)

But : refaire `ferme_poulets_int` comme un VRAI poulailler de pondeuses, à la même échelle que l'extérieur v4 (bâtiment 52 m x 14 m). Les sources sont des constructeurs et des fiches techniques d'universités. Ce qui est mesuré / publié est marqué SOURCE ; ce qui est un choix de dessin est marqué CHOIX ; une valeur non publiée dans les pages lues est marquée HYPOTHÈSE.

## 1. Ce qu'on trouve dans un poulailler moderne de pondeuses

| Poste | Ce que c'est | Source |
|---|---|---|
| Volière à étages (« aviary ») | Grandes structures à plusieurs niveaux ouvertes sur toute la longueur : les poules montent par des marches/passerelles d'un niveau à l'autre ; mangeoires et abreuvoirs sont DANS la structure ; fientes tombées sur des tapis qui les sortent du bâtiment ; allées d'inspection au sol où le personnel marche | Big Dutchman NATURA Step / Step XL ; ThePoultrySite « Modern Aviary Design » |
| Nids de ponte | Nids de groupe automatiques à fond basculant, centraux dans la volière ; ≈ 98 % des poules y pondent | Big Dutchman NATURA Step |
| Tapis à œufs | Tapis large central dans la volière (XL : double tapis) ; les œufs roulent du nid sur le tapis, qui les mène hors de la volière vers la salle d'emballage | Big Dutchman NATURA Step / Step XL ; Big Dutchman « egg collection » |
| Convoyeur transversal | Tapis longitudinaux par rangée -> convoyeur à tiges / élévateur à chaîne -> tapis transversal (« tronc ») jusqu'à la salle de calibrage ; vitesse réglée sur la capacité de la calibreuse | Big Dutchman egg collection (PDF) ; USDA ERS études d'agencement |
| Salle de tri / calibrage / emballage | Calibreuse (pèse, mire, trie par calibre), table d'emballage avec alvéoles de 30 œufs, palettes de cartons | Sanovo « small grading and packing station » ; USDA ERS |
| Alimentation | Chaîne ou assiettes (en volière : lignes de mangeoires dans la structure) ; aliment amené du silo extérieur par vis sans fin | Big Dutchman ; (silo + vis : cohérent avec l'extérieur v4) |
| Abreuvoirs | Lignes d'abreuvoirs à tétines (nipples) dans la structure | Big Dutchman NATURA (équipements dans le système) |
| Ventilation | Ventilation « tunnel » : entrées d'air (panneaux/pads) à un bout et gros extracteurs à l'autre bout ; entrées latérales + ventilateurs par temps froid | U. Kentucky (afs.ca.uky.edu, chap. 9) ; Auburn « tunnel guide » ; Mississippi State Extension |
| Éclairage | Rampes lumineuses (LED) au-dessus des rangées, programme jour/nuit | HYPOTHÈSE (non lu en détail) ; usage courant, dessiné comme rampes au plafond du dessin |

## 2. Chiffres utiles (SOURCE sauf mention)

- Densité : ≈ 18 poules / m² de surface utilisable (Natura 60 et Natura 70) ; maximum ≈ 60 poules par mètre courant de volière ; cloisons tous les 2,41 m (groupes de 130-150 poules).
- Largeur intérieure d'un bâtiment : 4 rangées ≈ 12,25 m ; 5 rangées ≈ 14,85 m ; « Step + Step XL recommandés ensemble dans un bâtiment de 14 m de large » -> notre bâtiment de 14 m de large est cohérent.
- Allées d'inspection libres de poules et de litière ; nids au-dessus des allées ; tapis à œufs longitudinal au niveau haut ; tapis à fientes aux niveaux 1 et 2 ; zone de grattage au sol sous le système.
- Une poule pondeuse : largeur du corps ≈ 15-16 cm (Frontiers Vet. Sci. 2019) ; longueur ≈ 0,40 m (0,45 m avec la queue) = convention du projet (sprites à 284 px/m pour 0,45 m) : HYPOTHÈSE de dessin, cohérente avec la taille des poules de l'extérieur. Un humain mesure 1,75 m : le rapport est donc de 1 à 4,4.
- Hauteurs d'étages et largeurs d'allées : non publiées dans les pages lues ; CHOIX de dessin ci-dessous.

## 3. Choix de dessin (ce que l'image montre)

Bâtiment 52 m (u) x 14 m (v), égout 4,0 m, faîte 6,4 m = le même que l'extérieur v4 (dossier `poulets_v4`).

| Zone | Où | Contenu |
|---|---|---|
| Hall des poules | u 0 à 37 | 2 rangées de volières à 3 étages en gradins (étage bas plus large : on voit le dessus de chaque étage), hauteur 2,0 m ; coupures dans les rangées (passages) ; sol de litière ; allée béton côté coupe |
| Étage 1 | bas | poules + auge jaune (chaîne) |
| Étage 2 | milieu | TAPIS À ŒUFS beige avec œufs, nids derrière (rideaux), poules qui pondent |
| Étage 3 | haut | poules + auge jaune + ligne d'abreuvoirs bleus (tétines) |
| Tapis transversal | u ≈ 38 | rassemble les tapis des rangées et mène à la calibreuse |
| Salle de calibrage | u 40 à 52 | calibreuse, table d'emballage (alvéoles de 30), palettes de cartons, face au quai du bâtiment |
| Bout gauche | u 0 à 5 | trémie jaune alimentée par la vis du silo extérieur, ouvrier avec sac |
| Allée avant | v 11,5 à 14 | ouvrier avec chariot de sacs |
| Murs | v = 0 et u = 0 | ventilation : volets d'entrée d'air au mur du fond, 2 extracteurs ronds au pignon ; rampes LED au-dessus des rangées |

Échelle (point central de la demande) : à l'échelle de l'extérieur (8 px/m) une poule ferait 3 px de long : illisible. L'intérieur est donc dessiné sur une image plus grande (2560 x 1600, fond transparent) avec la MÊME géométrie iso (pente 1/2, rapport vertical 1,225) à ≈ 37 px par mètre : poule 0,40 m ≈ 15 px, humain 1,75 m ≈ 80 px. Même bâtiment, même emprise (52 x 14 m), même échelle métrique poule / humain / bâtiment ; seule la taille en pixels de l'image change (x 4,7 par rapport à l'extérieur) : à dire clairement dans le rapport.

## 4. Sources (URL)

- Big Dutchman NATURA Step / Step XL : https://www.bigdutchmanusa.com/egg-production/products/housing-systems/cage-free-aviary-systems/natura-step-and-step-xl/ (brochure : https://cdn.bigdutchman.com/fileadmin/content/egg/products/en/Egg-production-Aviary-systems-NATURA-Step-_-NATURA-Step-XL-Big-Dutchman-en.pdf)
- Big Dutchman NATURA 70 : https://cdn.bigdutchman.com/fileadmin/content/egg/products/en/Egg-production-Aviary-systems-NATURA-70-Big-Dutchman-en.pdf
- ThePoultrySite, Modern Aviary Design : https://thepoultrysite.com/articles/modern-aviary-design
- Big Dutchman, collecte des œufs : https://www.bigdutchman.com/en/products/egg-production/poultry-cages/egg-collection-systems-for-cage-production/ (PDF : https://bigdutchman.de/fileadmin/content/egg/products/en/egg-production-egg-collection-systems-Big-Dutchman-en.pdf)
- USDA / ageconsearch, agencement d'une station d'emballage : https://ageconsearch.umn.edu/record/312146/files/mrr1112.pdf ; https://ageconsearch.umn.edu/record/312139/files/mrr912.pdf ; https://ageconsearch.umn.edu/record/312143/files/mrr1050.pdf
- Sanovo, station de calibrage et d'emballage : https://www.sanovogroup.com/en/egg/solutions/egg-grading/small-sized-grading-packing-station/
- Ventilation tunnel : https://afs.ca.uky.edu/poultry/chapter-9-tunnel-ventilation-hot-weather ; https://ssl.acesag.auburn.edu/poultryventilation/documents/10ptTunnelGuide.pdf ; https://extension.msstate.edu/publications/publications/evaporative-cooling-systems-how-and-why-they-work
- Taille du corps de la poule : https://www.frontiersin.org/journals/veterinary-science/articles/10.3389/fvets.2019.00231/pdf

## 5. Limites honnêtes

- Aucune des pages lues ne donne la hauteur des étages ni la largeur des allées en mètres : valeurs choisies pour la lisibilité (étages 0,45 / 1,05 / 1,65 m, passerelles 0,6-0,7 m de large).
- Le dessin est schématique (un « jeu », pas un plan d'ingénieur) : trois étages en gradins au lieu de la structure réelle, nids simplifiés en cases de bois.
- La longueur d'une poule (0,40 m) est une convention du projet, pas une mesure citée.
