# Dossiers de conception des fermes (extérieur + intérieur)

Généré par `python3 dossiers_fermes.py` : une seule source (`dossiers_fermes.py`) pour les deux gabarits (`scenes_fermes.py`), donc le même bâtiment dehors et dedans.

## Ferme de cochons (naisseur-engraisseur, plain-pied)

- Type du jeu : `fpig`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 40 x 13 m, égout 3.6 m, faîtage 6.0 m, murs RGB (172, 100, 78), toit RGB (122, 128, 126).
- Silos : grain (r 1.9 m, h 9.0 m), grain (r 1.9 m, h 9.0 m), aliment (r 1.5 m, h 7.5 m).
- Véhicules : camion_betail (cap v), tracteur (cap u), remorque_balles (cap u).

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
| Tracteur (une cabine) + remorque de balles de paille | oui | - |
| Auvent à balles de paille | oui | - |
| Fosse à lisier / cuve | oui | - |
| Courettes bétonnées irrégulières près des portes | oui | - |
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

## Ferme bovine laitière (stabulation + laiterie)

- Type du jeu : `fcattle`, emprise 6x6 cases (1 case = 10 m, soit 60 x 60 m).
- Bâtiment d'élevage : 40 x 22 m, égout 4.5 m, faîtage 7.5 m, murs RGB (150, 118, 84), toit RGB (128, 132, 130).
- Silos : fourrage (r 2.2 m, h 7.0 m).
- Véhicules : camion_citerne (cap v), tracteur (cap u), remorque_balles (cap u).

| Équipement | Visible dehors | Visible dedans |
|---|---|---|
| Grande stabulation + aile laiterie (salle de traite) | oui | oui |
| Logettes de couchage + couloirs raclés (racleur) | - | oui |
| Table d'alimentation + râteliers à BALLES RONDES | - | oui |
| Quai de traite, postes, tank à lait inox | oui | oui |
| Camion-citerne de lait au quai (une cabine, sans logo) | oui | - |
| Aire d'exercice bétonnée clôturée | oui | - |
| Balles rondes stockées dehors (pyramides) | oui | oui |
| Silo-couloir / fourrage | oui | - |
| Tracteur (une cabine) + remorque de balles | oui | - |
| Ouvrier (1,75 m) | - | oui |
