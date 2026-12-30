# Audit visuel indépendant n° 3 : « ville vivante » v3 (?vie=1)

Auditeur : second agent, n'ayant rien produit ici. Aucun fichier du jeu modifié, rien poussé, aucun build, aucun navigateur. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 ».

Images lues en entier puis recadrées à 100 % et ×3 à ×14 (PIL) : `assets/_apercus/ville_vivante/avant_v3.png`, `apres_v3.png` (1280x900), `apres_zoom100_v3.png` (1280x800), comparées aux v2. Étiquettes : [MESURE] = calculé, [OEIL] = jugement sur crop. Coordonnées en pixels de `apres_v3.png` sauf mention « zoom100 » (= `apres_zoom100_v3.png`).

Limites honnêtes : trois captures fixes. Je ne juge pas le mouvement (cycles de feux, files, fondus d'apparition, croisements) : je ne peux donc ni confirmer ni infirmer « apparition/disparition » des piétons assis ou marcheurs. La capture zoom100 v3 est cadrée sur le même carrefour que la v2 mais décalée (autre coin du carrefour, plus de camion de pompiers) : certains défauts de la v2 ne sont donc plus ni prouvables ni réfutables sur cette image (précisé plus bas).

## Verdict : RETOUCHER (léger) ; note globale 7,0 / 10 (v1 : 5,0 ; v2 : 6,5)

| Axe | v2 | v3 | Commentaire |
|---|---|---|---|
| Global | 6,5 | **7,0** | Progrès net et visible : plus de défaut critique, ombres adoucies et cohérentes, véhicules plus fins, place centrale animée. Restent 2 défauts majeurs et un rendu « boîte » des voitures face aux façades. |
| Piétons | 6,5 | **7,0** | Ombres douces et courtes (plus de silhouette noire), pieds posés, pas de piéton sur voiture. Clones réduits (3 paires sur ~18, contre 7 sur 20), mais un piéton « tête au-dessus du toit » persiste (Z3). |
| Voitures garées | 7,0 | **7,0** | Meilleur détail (phares, plaques, jantes, ombre portée douce visible), plus aucune voisine de même couleur. Mais lots pleins à ras bord (zéro place libre) et voitures pare-chocs contre pare-chocs : effet « concession ». |
| Mobilier | 6,0 | **6,5** | Moins de bancs mais mieux placés (le long des lampadaires et des bords de place), 1 banc occupé. Un banc reste au milieu de dalles vides, ombres de mobilier en parallélogrammes plats. |
| Circulation | 6,0 | **6,0** | Inchangée : ~8 voitures sur asphalte, rien de prouvable sur vues fixes ; une voiture arrêtée au feu rouge avec le nez sur le passage piéton. |

Selon le § 5 du protocole : 0 critique, 2 majeurs (Z3, Z5) : pas de refus automatique. LIVRABLE strict ne serait atteint qu'après correction de Z3 et Z5.

## Peut-on montrer cela à Rémy ?

**Oui, comme version candidate** (plan large et zoom 100 %), en disant honnêtement : « mieux, encore un cran à finir ». À 100 % il n'y a plus d'erreur qui saute aux yeux en une seconde (plus de piétonne sur un coffre, plus de silhouette noire géante). Les deux points qu'un joueur de SimCity remarquerait : la moitié droite de la place toujours vide, et la tête d'un passant qui dépasse du toit du parking-silo. À corriger avant de qualifier « niveau Anno ».

## Vérification, défaut par défaut, de l'audit n° 2

| Défaut v2 | État v3 | Preuve |
|---|---|---|
| **Z1** piétonne sur le coffre d'une berline (critique) | **CORRIGÉ**. Dans le même carrefour, la piétonne en tee-shirt vert attend sur le trottoir, chaussures à (770-790,483-490) zoom100, à ≥ 40 px de la berline grise (805-900,345-415) qui est sur la chaussée. Le mât de feu les sépare. | [OEIL] crops ×5 et ×8 ; aucun pied sur un véhicule, 0 autre cas sur ~18 piétons |
| **Z2** mât de feu coupé par le camion de pompiers | **NON VÉRIFIABLE** : pas de camion de pompiers sur la capture v3. Les 7 mâts visibles (zoom100 : (410,365-480), (605,265-385), (605,460-580), (800,365-480) ; plan : feux (297,590), (366,632), (227,628), etc.) sont tous entiers, tête visible, pas d'occultation par un véhicule. Le tri véhicule long / mobilier reste à contrôler sur une séquence avec le camion. | [OEIL] |
| **Z3** piéton dépassant du toit du parking-silo | **NON CORRIGÉ** (nouvelle occurrence, autre personne). Passant en chemise blanche, cheveux noirs, à (472-478,696-707) : tête et torse au-dessus du bord de toit du silo, jambes cachées par la toiture. Même défaut, même cause probable (exemption `park` de `vieOcc`). Voir Z3 ci-dessous. | [OEIL] crop ×14 (`d_head`) |
| **Z4** clones de piétons | **AMÉLIORÉ, pas éliminé** : 3 paires identiques sur ~18 (voir N2). Le groupe de 3 jumeaux serrés de la v2 a disparu. | [OEIL] |
| Demi-place droite vide (Z5) | **NON CORRIGÉ** (majeur). Mesure ci-dessous. Un seul piéton (773,755) dans x=700-1000. | [MESURE] |
| Bancs au milieu de dalles vides (Z13) | **PARTIEL** : 5 bancs au lieu de 9, deux sont collés à un lampadaire ou au bord de la place, mais (901,293) et (525,598) restent isolés sur de la dalle nue. | [OEIL] crops ×7 et ×9 |
| Ombres de piétons trop longues/noires (Z8) | **CORRIGÉ** : ombres courtes, grises, transparentes, dans la même direction que mobilier et arbres (vers le bas-droite). Le trio opaque (Z11) a disparu. | [OEIL] |
| Ombres de voitures presque nulles (Z8) | **CORRIGÉ** : chaque voiture porte une ombre douce sous la carrosserie (lots haut-gauche, haut-droit, silo, SUV noir zoom100). Reste un peu plus claire que celle des piétons, acceptable. | [OEIL] crops ×5 |
| Lots de voitures collés / 2 rouges voisines (Z10) | **PARTIEL** : plus aucune voisine de même couleur (lot haut-gauche : noire, jaune, rouge, blanc, bleue ; lot haut-droit : bleue, police, argent, verte, rouge, argent). Mais les lots sont toujours pleins et les voitures se touchent (voir N4). | [OEIL] |
| Z7 piéton « fantôme » semi-transparent | **Non revu** : aucun piéton semi-transparent sur les trois captures (≈ 18 passés au crop). Dépend du mouvement. | [OEIL] |
| Z9 fourgons gris « boîte » | **AMÉLIORÉ** (plus de jumeaux gris), le fourgon sombre (445-495,390-420 plan) reste un parallélépipède lisse. | [OEIL] |
| Z12 tête jaune devant lentille verte | **Non revu** : pas de cas dans le cadre v3 (sans valeur de preuve). | [OEIL] |
| Z14 berline désaxée | **Non retrouvée** : toutes les voitures des lots sont parallèles aux séparatrices (lots haut-gauche, haut-droit, zoom100). | [OEIL] |

[MESURE] Pixels modifiés avant/après (seuil 24/255), v1 → v2 → v3 : vue entière 1,77 % → 2,95 % → **3,84 %** ; place centre (450,580,1000,800) 0,14 → 1,27 → **1,61 %** ; place droite (700,590,1000,800) 0,0 → 0,0 → **0,31 %** ; place gauche (0,430,560,680) 1,73 → 5,06 → 6,28 %. Autrement dit la densité globale monte vers la cible AAA (≥ 4 %), mais la moitié droite de la place est encore pratiquement vierge.

## Registre des défauts (v3)

Gravité : critique = lévitation/aberration visible à l'échelle du jeu ; majeur = visible sans zoom, dégrade nettement ; mineur = visible seulement au crop ou au zoom.

| # | gravité | position | description | origine | correction |
|---|---|---|---|---|---|
| Z3 | **majeur** (persistant) | (466,692,484,712) | Passant en chemise blanche : seuls tête et haut du torse dépassent du bord de toit du parking-silo, bas du corps caché. Il se lit « debout sur le toit, derrière le bord ». Même défaut que dans la v2 (437,681), autre personne : le correctif n'a pas porté. | sprite composé / règle d'occultation (`vieOcc`, exemption `park`) | Interdire tout piéton dont le pied passe sous le polygone du silo, ou le faire disparaître avant (pas de piéton à moins de 1 case du pied de mur nord du silo). |
| Z5 | **majeur** (persistant) | place droite (800,590,1000,800) ; zoom plan large | Aucun piéton et aucun objet nouveau sur plus de 40 000 px² : la place « sert » à gauche (6 piétons) et reste vide à droite. Les jardinières rondes sont du décor ancien. | simulation | Étendre les trajets trottoir vers porte à la moitié droite ; placer 1 ou 2 bancs ou terrasses côté Boulangerie/Mode. |
| N2 | mineur | ouvriers à casque et gilet orange (602,640) et (529,667) ; cadres à mallette jaune (648,737) et (773,755) ; costume bleu marine cheveux blonds (553,493) et (803,873) | 3 paires de clones, à 70, 125 et 330 px l'une de l'autre. Les ouvriers casqués en gilet orange sont en outre déroutants sur une place civile (aucun chantier proche). | sprite composé | Interdire la même silhouette dans une fenêtre de 250 px ; si les ouvriers restent, les mettre près du chantier (grue à gauche du zoom100). |
| N3 | mineur | banc occupé (1015,848,1042,872) | Piéton assis : échelle et posture cohérentes avec le banc (jambes droites, buste dos au dossier, pieds au sol), orientation plausible vers la chaussée. Défauts légers : l'ombre du banc et celle du personnage fusionnent en deux parallélogrammes gris plats (à droite et en dessous du banc) au lieu d'une silhouette ; un seul banc occupé sur 5 (les autres, dont (901,293) et (580,455), restent vides). | sprite composé | Dessiner une ombre de silhouette (même méthode que pour les piétons debout) ; occuper 2 ou 3 bancs. |
| N4 | mineur | lot haut-gauche (150,5,262,66) ; lot haut-droit (1000,170,1280,290) ; zoom100 (580,618,760,712) | Lots remplis à 100 % sans une seule place libre, voitures pare-chocs contre pare-chocs (pickup rouge qui chevauche le fourgon blanc et la jaune). Dans le zoom100, deux pickups (noir et rouge) se recouvrent en partie et leur emplacement ne porte aucune ligne : à l'œil ce sont deux voitures « posées » plutôt que garées. Les lots sont tous remplis de la gauche vers la droite (place libre en fin de rangée uniquement dans le lot (680,265,810,330)). | placement | Occupation aléatoire 65-85 % par place, avec trous au milieu ; ne placer une voiture que dans un emplacement marqué. |
| N5 | mineur | zoom100 berline verte, plan (228,632) | Voiture arrêtée au feu rouge avec le pare-chocs avant sur les premières bandes du passage piéton. | simulation | Arrêt à 0,5 case de la ligne de passage. |
| N6 | mineur | zoom100 (590,285,615,325) ; poubelle contre le mât de feu (605,290-390) | La poubelle verte est collée au mât de feu (superposition partielle) : agglutinement d'objets, pas de défaut de profondeur. | placement | Écarter la poubelle d'au moins 1 case du mât. |
| N7 | mineur | zoom100 (160,235,245,280) | Tache de goudron + plaque d'égout + dalle sombre qui forme un motif « tête de souris » et coupe un trait de marquage. Décor de route (pas de la « vie »), déjà visible en v2, devenu plus voyant car la vie est plus propre. | décor | Hors périmètre de cet audit ; à signaler à l'équipe terrain. |
| N8 | mineur | ensemble des voitures | Rendu « low-poly » plat face aux façades riches (briques, menuiseries) : même après amélioration (phares, plaques, jantes), le décalage de finition subsiste. À 100 %, les surfaces sont encore des aplats avec un seul reflet. | sprite composé | Texturer davantage (pare-brise à reflet, bavolets, saleté) si on vise le niveau Anno. |

Aucun défaut critique. Pas de nouvelle aberration d'ombre (double ombre de piéton, ombre dans l'autre sens) : un seul régime d'ombre, vers le bas-droite, pour piétons, voitures, mobilier, arbres, mâts.

## Points vérifiés et jugés bons (v3)

- **Z1 corrigé** : aucune chaussure sur un véhicule sur ~18 piétons, y compris au coin du carrefour (zoom100 (770-790,483-490)).
- **Ombres** : piétons doux et courts, voitures avec ombre visible, une direction commune pour tout.
- **Piétons** : ~18 visibles, pieds nets, aucun fantôme, aucune lévitation, activité plausible (mallette, enfant à cartable, couple, femme en manteau).
- **Voitures** : plus aucune paire de même couleur voisine, gabarits variés (berline, break, pickup ×3, fourgon, SUV, police, taxi jaune).
- **Banc occupé** : échelle (buste ≈ 14 px pour un debout ≈ 28 px), orientation vers la chaussée, pieds au sol.
- **Feux** : têtes à bonne échelle, mât entier, lentilles allumées avec halo (zoom100).
- **Piétons contre mobilier** : le piéton attend à côté du mât de feu, sans chevauchement fautif.

## Corrections qui rapporteraient le plus (par ordre)

1. **Z3** : retirer l'exemption `park` de `vieOcc` (ou masquer les piétons dont le pied est sous le polygone du silo). +0,2.
2. **Z5** : faire vivre la moitié droite de la place (trajets, 1 à 2 bancs occupés, terrasse). +0,4.
3. **N4** : occupation aléatoire des lots (65-85 %), pas de voitures sans emplacement marqué. +0,2.
4. **N2** : une fenêtre anti-clones plus large ; ouvriers près du chantier uniquement. +0,1.
5. **N3, N5, N6, N8** : ombres de silhouette pour les assis, arrêt avant le passage, écarter la corbeille du mât, finition des véhicules. +0,3.

Estimation après ces cinq lots : 7,8 à 8,0. Le mouvement (apparitions des piétons, files aux feux, croisement sur le passage, occultation du camion de pompiers par le mât) reste à contrôler sur séquence, ce que cet audit sur images fixes ne démontre pas.
