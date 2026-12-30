# Audit visuel indépendant : terrain v3 (herbe, lisière, lots, esplanade, hôpital, ombres)

Auditeur : second agent, n'ayant pas produit les images, aucun fichier du jeu modifié. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux que la v2 ».

Images lues (8 sur 8, `assets/_apercus/terrain_v3/`) : jeu_hopital, jeu_herbe_zoom1_4, jeu_ombres_tour, jeu_centre_mall, herbe_v3_6_variantes_396, herbe_v3_crop_100pct, herbe_v3_crop_300pct, lots_v3_tuiles_396. Comparées aux mêmes vues de `terrain_v2/` (jeu_hopital, jeu_herbe_zoom1_4, jeu_ombres_tour, jeu_centre_mall, herbe_v2_6_variantes_396). Chaque capture lue en entier, puis recadrée à 100 %, x3, x4, x5, x6 (PIL, NEAREST, dans /dev/shm, effacés ensuite). Limites : captures fixes, jeu non lancé, rien jugé en mouvement. Les bâtiments ont aussi changé entre v2 et v3 (commit « Batiments AAA v4 ») : je ne les juge pas, je ne juge que leur rapport au sol. Étiquettes : [MESURE] = chiffre calculé, [OEIL] = jugement sur crop.

## Verdict : AVEC RETOUCHES (note globale 6,2 / 10) : pas LIVRABLE

Le gros du travail demandé est fait : les 4 défauts les plus voyants de la v2 (ellipses brunes, dents de scie, arbres sans ombre, gradins d'ombre) sont corrigés, la plaine est enfin un sol et non plus un tampon. Mais face à CS2 / Anno, deux choses crèvent encore l'écran à 100 % : les lots en pavés de brique ont un moiré inchangé, et le trottoir des routes de campagne ondule comme une rivière (la correction de la dent de scie a créé un autre défaut). La plaine en jeu reste une texture peinte saturée avec un damier de taches sombres répétées. Net progrès, mais encore 1 majeur confirmé + 1 majeur nouveau (donc < 3 majeurs : pas de REJET par le protocole), et loin de « wow ».

## Les 5 défauts majeurs de la v2, un par un

| # | Défaut v2 | Verdict | Preuves |
|---|---|---|---|
| M1 | Taches ovales brunes à bord dur | CORRIGÉ pour les ellipses, avec défaut résiduel | jeu_hopital, x960-1280 y400-600 (crop x3) : les 5 ellipses translucides ont disparu. Remplacées par de la terre craquelée à bords doux, bien intégrée. Résiduel : à x960-1130 y530-540 et x1080-1130 y538-573, la terre rencontre un losange d'herbe par une arête droite parfaitement rectiligne (limite de tuile visible) ; idem x1160-1213 y477-497. Les stries sombres obliques (« traces de pneus ») sont trop régulières. Gisement (jeu_herbe_zoom1_4) : halo jaune disparu, contour organique, mais une ellipse vert clair à bord net traîne en haut à gauche, x395-422 y365-408 (crop x3 de x370 y330). [OEIL] |
| M2 | Lisière en dents de scie + liseré clair | CORRIGÉ au sens strict, REMPLACÉ par un défaut plus discret | Plus de dents de scie ni de filet vert clair (jeu_hopital x940-1100 y380-480, crop x5 ; jeu_herbe_zoom1_4 x700-1100 y120-330, crop x3). MAIS le trottoir lui-même ondule sur toute la longueur des routes de campagne (amplitude ~8-10 px à 100 %, largeur du trottoir qui varie du simple au double) : un trottoir pavé est une structure dure, ici il serpente comme un cours d'eau. Visible aussi jeu_hopital x600-900 y600-700 et des deux côtés de la route du bas de jeu_herbe_zoom1_4. Se lit « organique » en vue d'ensemble, « faux » dès qu'on regarde. Liseré clair des tuiles d'herbe : toujours présent dans la tuile, anneau externe (d < 12 % du rayon) L = 140-144 contre 126,5 au centre, soit +13 % [MESURE] ; pas de couture visible en jeu. |
| M3 | Arbres sans ombre | CORRIGÉ (partiel sur la qualité) | Les ~15 arbres de jeu_herbe_zoom1_4 et ceux de jeu_hopital (x640-860 y610-760) ont maintenant une ombre ; ceux de l'esplanade du Mall aussi (jeu_centre_mall x100-360 y380-540, silhouette de couronne + tronc). Défauts : sur l'herbe les ombres sont de longs rubans sombres quasi horizontaux, tous du même gabarit, orientés ~10° sous l'horizontale alors que les bâtiments projettent le long de l'axe iso (~26°) ; sur plusieurs arbres l'ombre démarre 20-30 px à droite du pied et laisse un vide sous le tronc (arbre rouge de jeu_hopital x655-690 y600-640, crop x3 ; arbre central de jeu_herbe_zoom1_4 x740-770 y400-470) : effet « flottant » atténué mais pas éteint. [OEIL] |
| M4 | Sols de parcelle moirés / aplats | PARTIEL : bon pour dalles, parking, parcs ; NON pour les lots en pavés de brique | Bien : lots à dalles (jeu_ombres_tour x440-640 y440-560, crop x5 : joints nets, 3 teintes, plus de patchwork), parking et hachures (jeu_hopital x500-700 y520-600), petit parc avec allées et haies (jeu_hopital x1080-1280 y270-350, crop x5). Mal : les lots en pavés de brique restent en moiré / trame croisée à 100 % : jeu_hopital lot x730-900 y205-300 et lot x520-780 y60-200 (crops x4/x5). Énergie haute fréquence (écart à un flou gaussien 2 px) 16,9 en v2 contre 17,4 en v3 [MESURE] : strictement inchangé. Cause probable : la tuile de pavés (lots_v3_tuiles_396, 3e et 4e losanges) est trop fine, sous-échantillonnée à l'échelle de jeu. Aplats : mieux, mais ces mêmes lots se lisent « grillage ». |
| M5 | Ombres en gradins losangés | CORRIGÉ | jeu_ombres_tour x440-640 y440-560 (crop x5) : le dégradé est continu, plus de bandes. Réserve : l'ombre est devenue très faible et brumeuse (un voile lilas), elle ne dessine plus de silhouette de bâtiment. Sur les lots de brique elle se transforme en gros voile prune (jeu_hopital x840-1000 y300-330 ; x520-700 y60-120) qui assombrit le lot sur 100-150 px : trop lourd. |

Bilan : 3 corrigés (M1 avec réserve, M3, M5), 1 corrigé mais remplacé par un nouveau défaut (M2), 1 partiel (M4).

## Notes /10

| Élément | v2 | v3 | Preuves |
|---|---|---|---|
| Herbe en jeu | 5,5 | 6,5 | Beaucoup plus riche : mottling vert/ocre/olive, brins visibles, touches lilas. Écart-type basse fréquence 11,6 contre 7,6 [MESURE] (jeu_herbe_zoom1_4, x75-350 y110-330). Défauts : saturation élevée (vert vif), et des taches sombres répétées en damier tous les ~180 px, nettes en vue x2 (x120 y120, x195 y175, x305 y160 de la zone x70-620 y90-420). Pas de relief de grande échelle (chemin, clairière, humidité). Fleurs réduites à 2 px lilas : invisibles en jeu (elles sont belles dans herbe_v3_crop_300pct mais n'arrivent pas à l'écran). Anno/CS2 : on reste sous eux (texture peinte plate, sans herbe haute au pied des objets). |
| Raccords | 7 | 6,5 | 6 variantes : pas de couture, pas de damier de luminosité visible en jeu. Mais la répétition des taches sombres (voir ci-dessus) trahit la grille ; anneau de bord +13 % de luminance dans la tuile ; franges de brins qui dépassent du losange (herbe_v3_6_variantes_396). |
| Routes | 5 | 5,5 | Asphalte plus doux (haute fréquence 11,1 contre 16,7 [MESURE], jeu_hopital x700-850 y330-380), toujours propre, pointillés et passages piétons corrects, usure discrète. Toujours stérile : aucun lampadaire, panneau, arbre d'alignement, carrefours clonés. Le trottoir ondulé des routes de campagne (voir M2) dégrade l'ensemble. |
| Sols de parcelle | 5 | 6 | Dalles, parking, parc : bons. Pavés de brique : moiré inchangé (M4). Parc à allées et haies : le meilleur élément nouveau. |
| Esplanade (Mall) | 6 | 7 | jeu_centre_mall : le parvis n'est plus une dalle blanche lisse, il est calepiné avec joints et 3 teintes, traces de calepinage dorées, arbres avec ombre cohérente, étals et passants posés dessus (crops x3/x4). Raccord correct avec les lots voisins. Plus de rupture de finition. Reste un peu « patchwork » de carrés de ton. |
| Hôpital (sol) | 6 | 6,5 | Parking bleu handicapé, places, hachures jaunes lisibles et nettes (jeu_hopital x500-700 y520-620). Défaut : plage claire à droite du parking, en carrés à bord franc, x640-700 y560-590, qui contraste avec le gris voisin ; voile prune qui salit le coin haut-droit du parking. Aplat de béton sans joints autour. |
| Ombres | 5 | 6 | Banding disparu, arbres ombrés. Mais ombres de bâtiments trop faibles et sans silhouette, ombres d'arbres en rubans parallèles incohérents avec l'axe iso, voile prune trop lourd sur les lots de brique. |
| Cohérence avec les bâtiments | 5,5 | 6 | Les bâtiments v4 sont plus riches et le sol suit (pavage, parc, mobilier). Mais les arbres de la plaine sont peints, ceux de l'esplanade sont low-poly lisses à aplats : deux langages d'arbres. L'herbe très saturée détache encore la plaine de la ville. Pas de contact (occlusion) net au pied des murs côté lots de brique. |
| Palette / lumière | 6,5 | 6,5 | Beige pierre / olive / ombres lilas toujours cohérents. Ligne ville/plaine moins brutale (trottoir ondulé + terre), mais vert saturé de la plaine toujours trop franc face à une ville beige (jeu_hopital moitié droite). |

Note globale pondérée : 6,2 / 10 (v2 : 5,5).

## Registre des défauts restants

### Majeurs (visibles à 100 %)

| # | Défaut | Position / preuve |
|---|---|---|
| N1 (ex-M4) | Lots en pavés de brique : moiré / trame croisée, haute fréquence inchangée (16,9 → 17,4), voile prune lourd par-dessus | jeu_hopital x730-900 y205-300 et x520-780 y60-200 ; crop x4/x5. [OEIL] + [MESURE] |
| N2 (nouveau, ex-M2) | Trottoir ondulé le long des routes bordées d'herbe : une structure dure qui serpente, largeur variable | jeu_herbe_zoom1_4 x700-1100 y120-330 (crop x3) et route basse x640-1280 y560-800 ; jeu_hopital x600-960 y400-700. [OEIL] |

### Moyens

| # | Défaut | Position / preuve |
|---|---|---|
| m1 | Taches de terre qui rejoignent un losange d'herbe par une arête droite (limites de tuile visibles) | jeu_hopital x960-1130 y530-540 ; x1080-1130 y538-573 ; x1160-1213 y477-497 (crop x3) |
| m2 | Ombres d'arbres : rubans sombres identiques, orientation ~10° au lieu de ~26°, parfois décollés du tronc | jeu_hopital x655-690 y600-640 ; jeu_herbe_zoom1_4 x740-770 y400-470 |
| m3 | Taches sombres en damier, répétition visible de la tuile d'herbe tous les ~180 px | jeu_herbe_zoom1_4 x75-350 y110-330 (écart-type basse fréquence 11,6 [MESURE]) |
| m4 | Ellipse vert clair à bord net sur le bord du gisement | jeu_herbe_zoom1_4 x395-422 y365-408 |
| m5 | Plage claire en carrés à bord franc dans le parking de l'hôpital | jeu_hopital x640-700 y560-590 |
| m6 | Routes toujours stériles (pas de lampadaires, d'arbres d'alignement, de panneaux), carrefours clonés | jeu_hopital, jeu_centre_mall |
| m7 | Fleurs et trèfle annoncés mais invisibles à l'échelle du jeu (2 px) ; ombres de bâtiments sans silhouette | jeu_herbe_zoom1_4 ; jeu_ombres_tour |
| m8 | Saturation du vert de plaine, contraste fort avec la ville | jeu_hopital moitié droite |

### Mineurs

- Anneau de bord +13 % de luminance dans les tuiles d'herbe et franges de brins qui dépassent du losange (herbe_v3_6_variantes_396) : invisible en jeu, à nettoyer par hygiène.
- Béton du parking un peu mou, sans joints, à 100 %.
- Deux langages d'arbres (peints en plaine, lisses sur l'esplanade).

## Nouveaux défauts introduits par la v3 (récapitulatif)

1. Trottoir ondulé (N2) : conséquence directe de la « lisière organique ».
2. Arêtes droites de plaques de terre (m1) et ellipse verte du gisement (m4).
3. Voile prune lourd sur les lots (ombre adoucie → trop diffuse et trop large).
4. Taches sombres d'herbe en damier (m3), liées au contraste d'herbe renforcé.

## Ce qu'il faut corriger avant de remontrer (priorité)

1. Pavés de brique : refaire la tuile en grosses briques lisibles ou la filtrer (mipmap / flou léger avant décimation) pour supprimer le moiré ; vérifier à 100 % en capture jeu, pas seulement en tuile 396 px.
2. Trottoir : bord net rectiligne, ou bande de terre / bordure en relief entre trottoir et herbe, au lieu d'onduler le trottoir. Garder l'organique côté herbe uniquement.
3. Plaques de terre : fondre les arêtes de tuile (masque en bruit) et retirer l'ellipse verte du gisement.
4. Ombres d'arbres : aligner sur l'axe iso (~26°), raccorder au pied du tronc, varier la longueur et l'opacité ; réduire le voile prune sur les lots et lui redonner une silhouette de bâtiment.
5. Casser la grille de taches sombres de l'herbe (plus de variantes, rotations, décalage aléatoire) et baisser la saturation du vert.
6. Mobilier de route (lampadaires, arbres d'alignement) : c'est ce qui fera passer les routes à ~7.

Verdict final : AVEC RETOUCHES. Un nouveau contrôle est requis après correction de N1 et N2 (règle du protocole : refaire l'audit sur l'image entière, pas seulement sur la zone corrigée).
