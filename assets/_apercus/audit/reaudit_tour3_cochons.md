# Réaudit tour 3 — cochons ext v7 (commit 2c8f641) et int v6 (commit 2c8f641/9da3715)

Protocole complet + F+1..F+8 + qualité visuelle. Composites gris, crops à 100 % (x4-x7), diffs vs v6/v5. Aucune correction, aucun push.
Preuves : `reaudit_tour3/cochons_ext_v7/` (composite_gris.jpg, diff_v6.jpg, defauts/), `reaudit_tour3/cochons_int_v6/` (composite_gris.jpg, defauts/).

## 1. ferme_cochons_ext_v7.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures)

**Diff vs v6 [MESURE]** brut 3,29 % ; seuil 12 : 2,65 % ; seuil 24 : 2,42 % ; seuil 48 : 2,01 % ; bbox (410,168)-(940,556).
**Bâtiment non modifié [MESURE]** : 0 pixel de différence dans toute la moitié gauche (x<400) ; sur la façade/toit (x200-480, y225-520) les seuls pixels modifiés sont à y<265 = parc ; aucune différence sur le toit/murs. Les zones modifiées (`diff_v6.jpg`) = porcs du parc + quai + zone silo/camion. Le bâtiment n'a pas bougé.

| Mon défaut tour 2 | Statut v7 |
|---|---|
| Flexible non raccordé au silo (majeur) | CORRIGÉ en pratique : 2 ouvriers au pied du silo tiennent le flexible qui part de l'arrière du camion vers la conduite verticale de remplissage du silo (`defauts/camion_silo_x8.jpg`) ; raccord petit et peu lisible à 100 % (mineur) |
| Humains masqués | CORRIGÉ : ouvrier du quai entièrement visible sur le quai, ouvriers du silo dégagés (ceux du parking et du réservoir à lisier : inchangés, un reste à moitié derrière la benne) |
| Échelle ouvriers hétérogène vs bovins | NON CORRIGÉ, admis (x1,2) : ouvriers ≈ hauteur d'une voiture ; bovins ext v5 a des ouvriers ≈ 1,8x plus grands : incohérence entre scènes persiste (mineur à ce stade, à traiter globalement au niveau des sprites ouvriers) |
| Robes séparées par zone | CORRIGÉ en grande partie : porcs roux et roses mélangés dans le parc, groupes autour des auges (`defauts/parc_x4.jpg`) |
| Aucun porc couché | PARTIEL : 3-4 porcs à silhouette basse sous l'abri ; dehors tous marchent/debout (mineur) |

Défauts restants (mineurs) : ouvrier du quai debout bras ballants sans objet (admis, attente de chargement) ; ouvrier à la benne masqué (inchangé) ; citerne très "inox" ; poses de porcs répétées ; toit gris uni et façade peu percée.
F+1 PASS, F+2 PASS, F+3 PASS, F+4 PASS (réserve : 1 ouvrier passif), F+5 PASS (nourrissage), F+6 PASS, F+7 PASS, F+8 PARTIEL.

## 2. ferme_cochons_int_v6.png — VERDICT : À CORRIGER (léger, 0 critique, 2 majeurs locaux)

**Diff vs v5 [MESURE]** brut 10,14 % ; seuil 12 : 8,15 % ; seuil 24 : 7,11 % ; seuil 48 : 5,44 % ; bbox (81,165)-(1168,746) : changement sur tout le bâtiment (enclos, foreground).

| Mon défaut tour 2 | Statut v6 |
|---|---|
| Enclos du fond sans auge/eau (majeur) | CORRIGÉ : 2 auges garnies + abreuvoir, 14 porcs (`defauts/dernier_enclos_x5.jpg`) ; sol nu sans caillebotis (mineur) |
| Bas de l'image vide (majeur) | CORRIGÉ : zone de tri (marquage jaune, balance, chariot de pâtée, palettes, siphon, seaux) |
| Humains sans tâche | CORRIGÉ : ouvrier qui lave un porc au tuyau/enrouleur, ouvrier au seau près d'un porc, vétérinaire avec tablette, + les 5 autres actifs dans les allées |

**Majeurs restants**
- M1 Porc dans la balance (admis) : sprite petit, rose pâle, semi-transparent/fantôme, à peine lisible, alors que c'est le point focal de la zone de tri (`defauts/tri_balance_x5.jpg`). Reco : porc plein cadre, opaque, aux dimensions des autres (≈ 1,0 x).
- M2 Grappes de porcs fusionnés dans les enclos centraux : amas de 5-6 porcs collés sans pattes/têtes séparables (`defauts/enclos_centre_x5.jpg`, bas-centre), en plusieurs enclos denses (bords haut-gauche). Reco : espacer d'1/2 porc ou régénérer les groupes en sprites séparés.

Mineurs : un porc masqué derrière l'ouvrier au seau (ambigu) ; ouvriers du sas passifs hors tâche principale (admis) ; jet d'eau = traits blancs plats ; porcs très uniformes (poses/couleurs) ; enclos du fond sans zone de caillebotis.
F+1 PASS, F+2 PASS, F+3 PASS, F+4 PASS, F+5 PASS, F+6 sans objet, F+7 PARTIEL (M2), F+8 PASS.

## Recommandation
ext v7 : livrer. int v6 : M1 (porc balance) et M2 (amas fusionnés) = corrections locales, un tour.
