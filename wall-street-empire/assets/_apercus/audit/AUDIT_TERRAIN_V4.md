# Audit visuel indépendant : terrain v4 (briques, trottoir, terre, ombres d'arbres, herbe, mobilier de rue)

Auditeur : second agent, n'ayant pas produit les images, aucun fichier du jeu modifié, aucun push. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux que la v3 ».

Images lues : les 4 captures jeu de `assets/_apercus/terrain_v4/` (jeu_hopital, jeu_herbe_zoom1_4, jeu_ombres_tour, jeu_centre_mall) et les 2 crops du producteur (crop400_lot_briques_x730_y205, crop300_trottoir_arbres_feux), comparés aux mêmes vues de `terrain_v3/`. Chaque capture lue en entier puis recadrée à 100 %, x3, x4, x5, x6, x8 (PIL, NEAREST, dans /dev/shm, effacés ensuite). Étiquettes : [MESURE] = chiffre calculé, [OEIL] = jugement sur crop. Limites : captures fixes, jeu non lancé, rien jugé en mouvement ; les bâtiments ne sont pas jugés, seulement leur rapport au sol. Les crops du producteur sont des vues choisies : je n'en tire aucune preuve de livrabilité.

## Verdict : AVEC RETOUCHES (note globale 6,6 / 10) : pas LIVRABLE

Les deux majeurs de la v3 (moiré des briques, trottoir ondulé) sont réellement corrigés, et c'est visible sans zoom. Mais la v4 introduit deux nouveaux majeurs : des arbres d'alignement plantés au milieu de la chaussée (voitures qui roulent dedans), et la terre de la plaine transformée en semis régulier de plaques identiques. Le damier d'herbe est atténué, pas cassé. Face à CS2 / Anno : le sol de ville tient désormais la comparaison de loin, il ne la tient pas de près (pavés flous, joints de plaques visibles, rues presque vides). 2 majeurs : sous le seuil de rejet (3), mais la v3 n'était pas non plus livrable et on a déplacé le problème autant qu'on l'a résolu.

## Les 6 défauts de l'audit v3, un par un

| # | Défaut v3 | Verdict | Preuves |
|---|---|---|---|
| 1 | Moiré des pavés de brique + voile prune | CORRIGÉ à l'œil, mesure ambiguë | [OEIL] jeu_hopital x730-900 y205-300 (crop x5) et x520-780 y60-200 (x3) : la trame croisée « grillage » a disparu, on lit de vrais pavés rectangulaires de 2-3 teintes ; le voile prune a disparu (voir mesure ci-dessous). Reste : pavés flous (look sous-échantillonné, sans arêtes nettes ni joints), grandes plaques de tons très différents (gris-bleu à gauche, beige à droite) et joints de plaques en lignes sombres droites qui traversent le lot (crop producteur x190-420 y180-290 et x430-700 y290-440). Ça se lit « sol de brique » mais pas « Anno ». |
| 2 | Trottoir ondulé | CORRIGÉ | [MESURE] bord trottoir/herbe de la route haute de jeu_herbe_zoom1_4 (x780-1050, 270 colonnes, ajustement linéaire) : écart-type résiduel 2,9 px en v3 (crête à crête 15 px) contre 1,1 px en v4 (crête à crête 5,6 px, le reste = brins d'herbe sur le seuil de détection). [OEIL] bord rectiligne, largeur constante, dalles 2 teintes qui suivent l'axe iso (crop x6 de x880-1040 y260-350 ; jeu_hopital x600-960 y400-700). Réserve : transition herbe/trottoir en coupe franche, sans bordure en relief, sans bande de terre ni brins qui mordent : ça fait « décalque posé sur la texture ». Dalles floues à 100 %. |
| 3 | Arêtes de terre droites + ellipse verte du gisement | PARTIEL : les deux défauts nommés corrigés, remplacés par pire | Arêtes : les grandes plaques à arête rectiligne (x960-1130 y530-540, etc.) n'existent plus. Ellipse verte (x395-422 y365-408 de jeu_herbe_zoom1_4) : disparue (crop x3). MAIS jeu_hopital x1030-1280 y440-600 : la terre est devenue 6 à 7 plaques séparées, même gabarit, même strie oblique, posées en réseau régulier (distances au plus proche voisin 63-78 px, corrélation croisée de forme 0,3-0,6 [MESURE]). Se lit « pois » / tampon répété, pas friche ni chemin de terre. Voir N2. |
| 4 | Ombres d'arbres (rubans horizontaux, décollés) | CORRIGÉ (une réserve mineure) | [OEIL] jeu_herbe_zoom1_4 x680-940 y230-500 (crop x4) et jeu_hopital x620-900 y590-780 (x4) : l'ombre part du pied du tronc, tombe en diagonale vers le bas-droite à environ 26° (mesuré sur le crop : dx 390 / dy 190), forme de couronne au bout, opacité plus douce en s'éloignant. Plus de vide sous le tronc. Réserves : toutes les ombres ont le même gabarit (même sprite) ; halo vert clair carré autour du pied de l'arbre x810-930 y830-870 du crop x4 (arbre de droite, x≈880-910 y≈435-450 de la capture) ; ombres très faibles sous les arbres de l'esplanade. |
| 5 | Damier de taches d'herbe, saturation, plage claire du parking | PARTIEL | Damier : [MESURE] sur jeu_herbe_zoom1_4 x75-350 y110-330 : écart-type basse fréquence 9,4 → 7,5 (-21 %), mais le pic d'autocorrélation basse fréquence 0,317 → 0,351 : la grille est toujours là, au même endroit (les mêmes taches sombres aux mêmes positions, crop x2 + carte basse fréquence contrastée) : texture atténuée, pas cassée. Visible à 100 % en regardant l'ensemble. Saturation HSV moyenne 0,508 → 0,467, RVB 118/141/69 → 115/135/72 : mieux, reste un vert franc (la plaine reste plus saturée que la ville), plus de « tapis fluo ». Plage claire du parking : corrigée, plus de carrés blancs à bord franc ni voile prune (jeu_hopital x500-760 y500-620, crop x4) ; reste un patchwork de carrés de gris de 3-4 teintes, parking vide sans voiture. |
| 6 | Mobilier de route (stérile) | PARTIEL : ajouté, mal placé | Ajoutés : lampadaires, feux tricolores (2 par carrefour, diagonale), arbres d'alignement. Lampadaires et feux : propres, lisibles à 100 % (jeu_hopital x560-780 y180-300 crop x5). Arbres d'alignement : défaut majeur, voir N1. |

## Mesure du moiré (lots de brique)

Mesure avec le même opérateur que l'audit v3 (écart-type de l'image moins son flou gaussien 2 px), zone x730-900 y205-300 de jeu_hopital : v3 17,4 → v4 17,8 [MESURE]. Cette zone contient des bords de bâtiments et le contour cyan, donc je l'ai refaite sur 6 fenêtres purement dans le lot (x755-800 y235-262 ; x770-820 y262-285 ; x570-640 y95-125 ; x690-740 y120-150 ; x1000-1060 y320-350 ; x1060-1120 y300-330) :

| Indicateur (6 fenêtres de lot, moyenne) | v3 | v4 | Variation |
|---|---|---|---|
| écart au flou gaussien 2 px (écart-type) | 11,96 | 12,05 | +1 % |
| part de l'énergie spectrale à période < 5 px (> 0,2 cycle/px) | 20,0 % | 12,2 % | -39 % |
| énergie spectrale absolue, période 2-6 px (> 0,16 cycle/px) | 138 | 126 | -9 % |
| énergie spectrale absolue, période 6-12 px (0,08-0,16) | 157 | 186 | +18 % |

Lecture honnête : la mesure d'énergie haute fréquence « brute » ne baisse pas (+1 %) : on n'a pas lissé le lot, on a déplacé l'énergie des motifs fins (trame croisée à 2-4 px, c'était le moiré) vers des motifs de 6-12 px (pavés lisibles). Le moiré est éteint parce que sa fréquence a quitté la zone problématique (la part de fréquences fines chute de 39 %), pas parce que le contraste a baissé. C'est une vraie correction (visible à l'œil), mais le lot reste très contrasté (écart-type de luminance du lot ≈ 24-25) et se lit en patchwork de plaques. Voile prune : composante rouge-moins-vert de la zone x520-700 y70-120 : +6,0 → +2,8 ; zone x840-1000 y300-330 : +14,2 → +11,9 ; teinte lilas disparue à l'œil.

## Notes /10

| Élément | v3 | v4 | Preuves |
|---|---|---|---|
| Pavés de brique (lots) | 4,0 | 6,0 | Moiré éteint, voile prune éteint ; pavés flous, plaques de tons trop différents, joints de plaques visibles |
| Trottoir | 4,5 | 7,0 | Rectiligne (écart résiduel 2,9 → 1,1 px), dalles propres ; bord herbe en coupe franche, sans bordure |
| Herbe de plaine | 6,5 | 6,8 | Moins saturée (S 0,51 → 0,47), moins contrastée (-21 %), damier toujours là au même endroit ; pas de relief, pas d'herbe haute au pied des objets ; fleurs invisibles |
| Terre / gisement | 5,5 | 5,0 | Ellipse verte et arêtes de tuile corrigées ; semis de plaques identiques en réseau (N2) ; gisement lui-même correct mais contour toujours « sticker » |
| Ombres d'arbres | 5,5 | 7,0 | Diagonale ~26°, raccordées au tronc ; même gabarit partout, halo au pied d'un arbre |
| Ombres de bâtiments / voile | 4,5 | 6,0 | Voile prune éteint ; mais ombres portées de bâtiments quasi absentes (façade gauche du café sans ombre, lavis lilas à droite) : pas d'occlusion au pied des murs |
| Parking hôpital | 6,5 | 6,5 | Plage claire corrigée ; patchwork de carrés gris, aucun véhicule, béton sans joints |
| Mobilier de rue | 3,0 | 4,5 | Lampadaires et feux OK ; arbres d'alignement dans la chaussée (N1) ; 1 arbre de rue par tronçon, une seule diagonale de feux par carrefour |
| Esplanade (Mall) | 7,0 | 7,0 | Inchangée sur le fond ; arbres de rue en plus (dont le problème N1) ; voile prune du pied des bâtiments disparu |
| Cohérence palette / lumière | 6,5 | 6,8 | Plaine moins criarde, ville/plaine mieux raccordées ; trois « langages d'arbres » (peints de plaine, lisses d'esplanade, boule verte « brocoli » d'alignement) |

Note globale pondérée : 6,6 / 10 (v3 : 6,2). Un AAA actuel (Anno, CS2) serait 8,5-9 : l'écart reste de ~2 points.

## Registre des défauts restants

### Majeurs

| # | Défaut | Position / preuve |
|---|---|---|
| N1 (nouveau) | Arbres d'alignement plantés dans la chaussée : le tronc est sur l'asphalte, sur le trait pointillé du milieu, et les voitures passent sous la couronne ou la traversent. 7 des 8 arbres de rue examinés dans jeu_centre_mall sont dans la voie ; 2 sur 2 dans jeu_hopital | jeu_hopital x≈330-375 y≈365-395 (crop x6 : voiture beige coupée par la couronne) et x≈915-945 y≈370-395 (crop x6 : couronne coupant la voiture, tronc sur la ligne centrale) ; jeu_centre_mall x≈240 y≈210, x≈1040 y≈210, x≈555 y≈685, x≈725 y≈685, x≈195 y≈632, x≈1085 y≈632 (planche de 8 crops x4). Ce n'est pas du mobilier, c'est une erreur de placement : le joueur la voit à 100 % et elle ne passe dans aucun jeu de gestion. [OEIL] |
| N2 (nouveau) | Terre de la plaine en semis régulier de plaques au même gabarit, strie oblique identique, distances 63-78 px, corrélation de forme 0,3-0,6 | jeu_hopital x1030-1280 y440-600 (crop x3 de x940 y380, 6-7 plaques) ; se voit aussi en vue d'ensemble. [OEIL] + [MESURE] |

### Moyens

| # | Défaut | Position / preuve |
|---|---|---|
| m1 | Damier d'herbe encore présent (mêmes taches, contraste -21 %) | jeu_herbe_zoom1_4 x75-350 y110-330 ; jeu_hopital x900-1200 y640-780. Autocorrélation 0,317 → 0,351 [MESURE] |
| m2 | Lots de brique : plaques de tons trop différents, joints de plaque sombres et droits, pavés flous sans arêtes | jeu_hopital x520-780 y60-200, x730-900 y205-300 ; crop producteur |
| m3 | Bord trottoir/herbe sans transition (ni bordure en relief, ni terre, ni brins) | jeu_herbe_zoom1_4 x880-1040 y260-350 ; jeu_hopital x600-960 y400-700 |
| m4 | Ombres de bâtiments quasi absentes, pas d'occlusion au contact mur/sol | jeu_ombres_tour x560-1000 y380-600 |
| m5 | Rues encore vides : pas de passants, pas de mobilier urbain (bancs, poubelles, bornes), parking sans voiture, carrefours clonés | jeu_hopital, jeu_centre_mall |

### Mineurs

- Halo vert clair carré au pied d'un arbre (jeu_herbe_zoom1_4 x≈880-910 y≈435-450).
- Ombres d'arbres toutes au même gabarit ; trois familles d'arbres.
- Parking : patchwork de carrés gris (3-4 teintes), béton sans joints.
- Fleurs et trèfle toujours invisibles à l'échelle du jeu.

## Nouveaux défauts introduits par la v4

1. N1 : arbres dans la route.
2. N2 : semis régulier de plaques de terre.
3. m3 : le trottoir rectiligne a perdu la « douceur » mais n'a pas gagné de bordure : coupe nette sur le vert.
4. Mobilier : 2 feux par carrefour sur une seule diagonale, pas de passage piéton côté non équipé.

## Ce qu'il faut corriger avant de remontrer (priorité)

1. Décaler tous les arbres d'alignement sur le trottoir (ou la bande verte), à ≥ 1 case de la voie ; vérifier les 10 premiers sur capture à 100 %, pas sur un crop choisi.
2. Remplacer le semis de terre par 1 ou 2 grandes taches irrégulières (bruit à grande échelle) ou un chemin de terre, avec une bordure d'herbe haute.
3. Casser la grille de taches d'herbe par la position (décalage aléatoire, rotation, bruit de grande échelle), pas seulement par le contraste.
4. Briques : harmoniser les tons de plaques, ajouter des joints fins et des bords nets ; sinon passer à des dalles comme les autres lots.
5. Trottoir : bordure en relief ou bande de terre/gravier entre trottoir et herbe ; ombre de contact au pied des murs.

Verdict final : AVEC RETOUCHES. Re-contrôle requis après N1 et N2 (règle du protocole : refaire l'audit sur l'image entière).
