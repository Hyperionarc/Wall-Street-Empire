# Dossiers de conception des fermes (extérieur + intérieur)

Généré par `python3 dossiers_fermes.py` : une seule source (`dossiers_fermes.py`) pour les deux gabarits (`scenes_fermes.py`), donc le même bâtiment dehors et dedans.

## Ferme de cochons (naisseur-engraisseur, plain-pied)

- Type du jeu : `fpig`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 48 x 16 m, égout 3.8 m, faîtage 6.8 m, murs RGB (172, 100, 78), toit RGB (122, 128, 126).
- Silos : grain (r 1.9 m, h 9.0 m), grain (r 1.9 m, h 9.0 m), aliment (r 1.5 m, h 7.5 m).
- Véhicules : camion_betail (cap v).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Bâtiment d'élevage unique, toit à 2 pans fibrociment, ventilation faîtière | oui | oui |
| Boxes à caillebotis + cloisons basses | - | oui |
| Lignes d'auges + nourrisseurs automatiques (bien visibles) | - | oui |
| Abreuvoirs à tétines | - | oui |
| Silos à grains (2) + silo d'aliment (1) | oui | oui |
| Vis / tuyaux de transfert silos -> bâtiment (jusqu'aux auges) | oui | oui |
| Quai relevé + rampe de chargement | oui | oui |
| Camion porteur de bétail, une seule cabine, sans logo | oui | - |
| Balles rondes stockées sobrement (sans tracteur) | oui | - |
| Grand parc de terre battue (partie haute) : clôtures, abri ouvert, auges sur dalle, bauge, 40 à 70 porcs | oui | - |
| Cuve à lisier ronde (+ tuyau vers le bâtiment) | oui | - |
| Ouvrier (1,75 m) | - | oui |

## Ferme de poulets (pondeuses/chair en bâtiments industriels)

- Type du jeu : `fchicken`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 50 x 12 m, égout 3.0 m, faîtage 5.0 m, murs RGB (206, 202, 190), toit RGB (126, 132, 134).
- Silos : aliment (r 1.4 m, h 7.0 m), aliment (r 1.4 m, h 7.0 m).
- Véhicules : camion_betail (cap v), tracteur (cap u), remorque_balles (cap u).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Deux longs poulaillers industriels (bardage clair, toit 2 pans) | oui | oui |
| Cheminées / extracteurs de ventilation sur le faîtage | oui | oui |
| Lignes de mangeoires (assiettes sur chaîne) | - | oui |
| Lignes d'abreuvoirs à tétines | - | oui |
| Pondoirs (rangée centrale + contre le mur) et perchoirs | - | oui |
| Silos d'aliment (2) + vis de transfert | oui | oui |
| Quai de chargement + rampe | oui | oui |
| Camion de ramassage, une seule cabine, sans logo | oui | - |
| Tracteur (une cabine) + remorque de paille | oui | - |
| Ouvrier (1,75 m) | - | oui |

## Ferme de poulets v2 (un poulailler + grand parc herbeux plein air)

- Type du jeu : `fchicken`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 50 x 12 m, égout 3.0 m, faîtage 5.0 m, murs RGB (206, 202, 190), toit RGB (126, 132, 134).
- Silos : aliment (r 1.5 m, h 7.5 m).
- Véhicules : camion_betail (cap v).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Un seul long poulailler industriel (bardage clair, toit 2 pans) : le même que la coupe intérieure | oui | oui |
| Cheminées / extracteurs de ventilation sur le faîtage | oui | oui |
| Grand parc en plein air, HERBE (haut et droite de la parcelle, >= 50 % de l'emprise), clôturé | oui | - |
| Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment | oui | - |
| Abris bas (cabanes à poules), mangeoires rondes et abreuvoirs ronds dans le parc | oui | - |
| Un silo d'aliment + vis de transfert vers le bâtiment | oui | oui |
| Quai de chargement + rampe | oui | oui |
| Camion de ramassage, une seule cabine, sans logo | oui | - |
| Palettes de caisses d'oeufs, balles de paille, petite cuve d'eau | oui | - |
| Lignes de mangeoires à poules, abreuvoirs, pondoirs, perchoirs (coupe verrouillée) | - | oui |

## Ferme de poulets v3 (un poulailler, quai surélevé, parc herbeux avec mangeoires et abreuvoirs ronds)

- Type du jeu : `fchicken`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 50 x 12 m, égout 3.0 m, faîtage 5.0 m, murs RGB (206, 202, 190), toit RGB (126, 132, 134).
- Silos : aliment (r 1.5 m, h 7.5 m).
- Véhicules : camion_betail (cap v).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Un seul long poulailler industriel (bardage clair, toit 2 pans) : le même que la coupe intérieure | oui | oui |
| Cheminées / extracteurs de ventilation sur le faîtage | oui | oui |
| Quai de chargement surélevé (1,3 m, face verticale, escalier) le long du bâtiment, porte du bâtiment au niveau du quai | oui | oui |
| Camion de ramassage, une seule cabine, collé au quai | oui | - |
| Un silo d'aliment relié au bâtiment par une vis de transfert | oui | oui |
| Grand parc en plein air, HERBE (haut et droite, >= 50 % de l'emprise), clôturé | oui | - |
| Mangeoires rondes à assiette (galvanisées, comme dans la coupe), longues auges, abreuvoirs ronds : répartis dans le parc, poules autour | oui | oui |
| Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment | oui | - |
| Abris bas (cabanes à poules) | oui | - |
| AUCUN accessoire sans usage (palettes, caisses, balles, cuve retirés) | oui | - |

## Ferme de poulets v4 (poulailler élargi, quai, route d'accès, camion à l'entrée, silo à grains + tracteur sur herbe, mangeoires jaunes)

- Type du jeu : `fchicken`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 52 x 14 m, égout 4.0 m, faîtage 6.4 m, murs RGB (206, 202, 190), toit RGB (126, 132, 134).
- Silos : grains (r 2.4 m, h 9.0 m).
- Véhicules : camion_betail (cap v).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Un seul long poulailler industriel, ÉLARGI (52 x 14 m, +21 % de surface) : bardage clair, toit 2 pans | oui | oui |
| Cheminées / extracteurs de ventilation sur le faîtage | oui | oui |
| Deux portes seulement côté cour : porte de quai (au niveau du quai) + une porte piéton | oui | oui |
| Quai de chargement surélevé (1,3 m, face verticale, escalier) côté route, porte du bâtiment au niveau du quai | oui | oui |
| Route d'accès en asphalte le long du bord, jusqu'au quai | oui | - |
| Camion de ramassage, une seule cabine, à l'entrée côté route, arrière collé au quai, prêt à partir | oui | - |
| Un silo à grains (trémie) relié au bâtiment par une vis de transfert | oui | oui |
| Un tracteur garé sur l'herbe à côté du silo à grains | oui | - |
| Grand parc en plein air, HERBE (haut et droite, >= 50 % de l'emprise), clôturé | oui | - |
| Mangeoires rondes JAUNES à assiette, longues auges jaunes, abreuvoirs ronds gris-bleu : répartis dans le parc, poules autour | oui | oui |
| Plus de 100 poules blanches et brunes (sprites) réparties sur tout le parc, derrière le bâtiment | oui | - |
| Abris bas (cabanes à poules) | oui | - |
| AUCUN accessoire sans usage (ni palettes, ni caisses, ni balles, ni cuve) | oui | - |

## Ferme bovine laitière (stabulation + salle de traite rotative)

- Type du jeu : `fcattle`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 36 x 22 m, égout 4.5 m, faîtage 7.5 m, murs RGB (150, 118, 84), toit RGB (128, 132, 130).
- Silos : fourrage (r 2.2 m, h 7.0 m).
- Véhicules : camion_citerne (cap v).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| UN grand bâtiment : stabulation à logettes + salle de traite rotative accolée (volume circulaire à toit conique) | oui | oui |
| Logettes de couchage + couloirs raclés (racleur) | - | oui |
| Table d'alimentation + râteliers à BALLES RONDES | - | oui |
| Salle de traite rotative : plateforme circulaire surélevée, 20 postes en rayon, bras de traite, couloir d'entrée/sortie, ouvrier au centre | oui | oui |
| Tank à lait inox + tuyaux de lait depuis la salle de traite | oui | oui |
| Camion-citerne de lait au quai (une cabine, sans logo) | oui | - |
| Grand pré herbeux clôturé (partie haute) avec abreuvoirs, 30 à 40 vaches actives | oui | - |
| Balles rondes stockées dehors (pyramides) + silo de fourrage | oui | - |
| Ouvrier (1,75 m) | - | oui |
