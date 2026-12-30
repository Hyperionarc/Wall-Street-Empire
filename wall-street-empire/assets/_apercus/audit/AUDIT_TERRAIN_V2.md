# Audit visuel indépendant : terrain v2 (herbe, esplanade, hôpital, ombres)

Auditeur : second agent, n'ayant pas produit les images. Aucun fichier du jeu modifié. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux que la v1 ».

Images lues (12 sur 12, dans `assets/_apercus/terrain_v2/`) : herbe_v2_crop_100pct, herbe_v2_crop_300pct, herbe_v1_crop_100pct_avant, herbe_v2_6x6_raccords, herbe_v2_6_variantes_396, esplanade_hopital_tuiles_396, ville_avant_haut_apres_bas, jeu_centre_mall, jeu_centre_mall_avant, jeu_hopital, jeu_herbe_zoom1_4, jeu_ombres_tour. Chaque capture lue en entier, puis recadrée à 100 %, x3 et x5 (PIL) sur les zones douteuses. Limites : captures fixes (rien jugé en mouvement) ; je n'ai pas lancé le jeu ; les bâtiments ne sont pas audités ici. Étiquettes : [MESURE] = chiffre calculé, [OEIL] = jugement sur crop.

## Verdict : À REFAIRE (note globale 5,5 / 10)

La tuile d'herbe seule est un vrai progrès et tiendrait « avec retouches ». Mais le terrain tel qu'il apparaît dans le jeu a au moins 5 défauts majeurs visibles à 100 % (taches ovales à bord dur, lisière de trottoir en dents de scie, arbres sans ombre, sols de parcelle flous, ombres en escalier). Le protocole refuse à partir de 3 majeurs. Face à Anno 1800 ou CS2, on voit encore un décor de jeu indépendant : l'herbe est une texture peinte à plat, les surfaces autour sont des aplats, et les éléments posés dessus (arbres, taches) flottent.

## Notes /10

| Élément | Note | Preuves |
|---|---|---|
| Herbe (tuile seule) | 6,5 | Au crop 100 % (herbe_v2_crop_100pct) : brins fins, tons vert/ocre/brun doux, plus de rayures diagonales ni de « moquette hachée » de la v1 (écart-type de luminance 32,7 en v1, 20,7 en v2 [MESURE]). Mais pas de grande forme (chemins, bosquets, humidité) : seulement des taches ocre de ~40 px qui se ressemblent toutes. Pas de trèfle ni de fleurs lisibles au crop x3 (herbe_v2_crop_300pct) : quelques touches vert clair, rien qui se lise comme fleur. |
| Herbe en jeu (100 %) | 5,5 | jeu_herbe_zoom1_4, zone 120-380 x 120-300 : écart-type de luminance 12,9 [MESURE], basse fréquence 7,4 / haute fréquence 9,4. Le détail 3D de la tuile est écrasé : à l'échelle du jeu c'est une texture peinte, douce, sans relief ni brin lisible. Aucune bande ni damier. Mottling à grande échelle correct. Pas d'herbe haute au pied des arbres, des routes ou des bâtiments. |
| Raccords entre variantes | 7 | herbe_v2_6x6_raccords (36 tuiles) : aucune couture, aucun damier. Réserves : (a) les taches ocre claires reviennent à des positions voisines d'une tuile à l'autre, on devine un motif tous les ~2 tuiles [OEIL] ; (b) liseré clair sur le bord de chaque losange : 2 à 4 px à luminance 128 contre 107 à l'intérieur, soit +20 % [MESURE] (herbe_v2_6_variantes_396, crop x5 : fine ligne vert jaune). Visible en jeu comme filet clair le long de la bordure herbe/trottoir. |
| Routes | 5 | jeu_herbe_zoom1_4, crop x3 : asphalte propre avec quelques taches d'huile, pointillés, passages piétons, bordure en relief. Correct mais stérile : aucun mobilier (lampadaires, panneaux, arbres d'alignement), carrefours copiés-collés (jeu_hopital, jeu_centre_mall), trottoir en dents de scie (voir D2). Anno/CS2 ont lampadaires, usure des bords, vie sur la chaussée. |
| Sols de parcelle | 5 | ville_avant_haut_apres_bas : le patchwork de grandes plages beige/gris est plus chaud que le gris sombre de la v1, mais ce sont des rectangles de couleur uniforme à bord net, sans transition. En jeu (jeu_hopital, lot vide haut droite, crop x5) la texture est floue et fine, avec un effet de trame/moiré à 100 % : elle se lit comme de la moquette ou du parking, pas comme du pavage. Les lots vides gardent leur aspect « dalle posée entre les immeubles ». |
| Esplanade (tuiles) | 6 | esplanade_hopital_tuiles_396 : dalles calepinées, jardinière ronde et carrée, bouche d'égout, ton pierre chaud. Propre et crédible en tuile. Mais jeu_centre_mall : le parvis devant le Mall est une grande dalle blanc-gris quasi unie (x100-560, y380-640), pratiquement identique à l'« avant » ; la finition « esplanade » n'est visible qu'aux abords (parcelles latérales). Ruptures de finition entre parvis lisse et parcelles texturées. |
| Hôpital (sol) | 6 | Parking bleu handicapé, hachures jaunes, lignes blanches lisibles et bien orientées (jeu_hopital). À 100 % le parking est mou (crop h_hop) et la dalle claire autour est un aplat sans joints lisibles. Lisible, pas AAA. |
| Ombres | 5 | Ombres de bâtiments en dégradé lilas : cohérentes de direction (vers le bas-droite) et la silhouette de l'hôpital est reconnaissable (jeu_hopital). Mais : (a) le dégradé est quantifié en gradins losangés, bandes visibles à 100 % (jeu_ombres_tour, x440-640 y440-560, crop x5, dessous du bâtiment gauche) ; (b) les arbres du Mall ont un disque gris uniforme de même taille, pas une ombre de silhouette ; (c) les arbres sur l'herbe n'ont AUCUNE ombre (jeu_herbe_zoom1_4, tous les arbres, crop x3). |
| Cohérence avec les bâtiments | 5,5 | Les bâtiments pastel à aplats lissés reposent sur un sol bien plus bruité que lui (herbe peinte, lots texturés) : deux langages. Pas de flottement net des bâtiments sur la dalle (hôpital et café bien posés) mais pas d'occlusion de contact franche au pied des murs ; les arbres sur herbe, eux, flottent. |
| Palette / lumière | 6,5 | Palette réchauffée cohérente : beige pierre, herbe olive, ombres lilas, lumière chaude. Mieux liée que la v1. Défauts : la frontière ville/herbe est un contraste brutal (jeu_hopital : plaine verte saturée à droite, ville beige à gauche, séparés par une ligne droite) ; contraste d'herbe faible en jeu (écart-type 12,9). |

## Registre de défauts par gravité

### Majeurs (chacun justifie un refus à 100 % d'échelle de jeu)

| # | Défaut | Position / preuve |
|---|---|---|
| M1 | Taches ovales brun-olive à bord dur, translucides, qui se chevauchent : ressemblent à des tampons posés sur l'herbe, pas à du sol usé. Plus des plaques de terre claires à bord net | jeu_hopital, x975-1280 y420-570 (crop x3 : 5 ellipses nettes, deux plaques de terre sèche). [OEIL] |
| M2 | Lisière herbe/trottoir en dents de scie : le bord du trottoir est découpé en escalier irrégulier, avec un filet vert clair qui le suit. Se voit à 100 % le long de toutes les routes bordées d'herbe | jeu_herbe_zoom1_4, x700-1100 y120-420 (crop x3) ; jeu_hopital, x960-1280 y380-480. [OEIL] + liseré +20 % [MESURE] |
| M3 | Arbres sans ombre sur l'herbe : effet autocollant. Les arbres du Mall ont un disque d'ombre, ceux de l'herbe rien | jeu_herbe_zoom1_4 (une quinzaine d'arbres, aucune ombre) ; jeu_hopital, bas droite. [OEIL] |
| M4 | Sols de parcelle : texture floue avec moiré/trame à 100 %, ton uniforme sans usage visible ; grandes plages rectangulaires à bord net (patchwork) | jeu_hopital, lot vide x720-920 y200-320 (crop x5) ; ville_avant_haut_apres_bas, tout le tiers central. [OEIL] |
| M5 | Ombres de bâtiments quantifiées en gradins losangés (banding), plus un dégradé qui bave sur la route | jeu_ombres_tour, x440-640 y440-560 (crop x5) ; jeu_centre_mall, parcelle sous le café. [OEIL] |

### Moyens

| # | Défaut | Preuve |
|---|---|---|
| m1 | Parvis du Mall = grande dalle lisse sans joints lisibles, ne porte pas le look « esplanade » des tuiles livrées | jeu_centre_mall x100-560 y380-640 vs esplanade_hopital_tuiles_396 |
| m2 | Pas de trèfle ni de fleurs lisibles ni en tuile (crop x3) ni en jeu : l'annonce n'est pas tenue à l'écran | herbe_v2_crop_300pct, jeu_herbe_zoom1_4 |
| m3 | Brins 3D invisibles à l'échelle du jeu : l'herbe se lit comme une texture plate | jeu_herbe_zoom1_4, crop x3 |
| m4 | Répétition douce des taches ocre d'une variante à l'autre, pas de grandes formes (chemin, clairière, humidité) | herbe_v2_6x6_raccords |
| m5 | Liseré clair de 2 à 4 px au bord de chaque losange | herbe_v2_6_variantes_396, crop x5 |
| m6 | Plaque de terre claire entourée d'un halo jaune brillant et d'étoiles (probablement l'overlay de gisement) : bord net, trop lumineux, hors style | jeu_herbe_zoom1_4, x370-720 y330-540 |
| m7 | Ligne de séparation ville/plaine rectiligne, saturation brutale du vert | jeu_hopital, droite |
| m8 | Routes stériles : pas de mobilier ni d'arbres d'alignement, carrefours clonés | jeu_hopital, jeu_centre_mall |

### Mineurs

- Parking de l'hôpital et hachures jaunes un peu molles à 100 %.
- Liseré clair du trottoir uniforme, sans usure ni joints cassés.
- Contraste d'herbe faible (écart-type 12,9) : la plaine manque de relief à grande échelle.

## Comparaison avec l'audit précédent (indicatif, pas un critère)

Terrain 5 → 6 (tuile) mais 5,5 en jeu ; routes 4 → 5 ; sols de parcelle 4 → 5 ; ombres 4,5 → 5. Le gain est réel sur la tuile d'herbe seule. Le reste est un décalage de palette, pas un changement de niveau.

## Ce qu'il faut corriger avant de remontrer (priorité)

1. Supprimer ou refondre les ellipses brunes (M1) : bords dégradés, formes irrégulières, intégrées à la texture et non en overlay.
2. Refaire la lisière trottoir/herbe (M2) : transition par bande de terre ou bordure, sans dents de scie ni filet clair ; retirer le liseré de bord des tuiles d'herbe (m5).
3. Poser une ombre de contact sur chaque arbre et mettre les ombres d'arbres du Mall en silhouette (M3).
4. Texturer les lots avec un pavage net (joints visibles, 2 à 3 teintes par lot, pas de grandes plages de couleur) ; supprimer le moiré (M4).
5. Lisser le dégradé d'ombre (dither ou plus d'étapes) pour casser le banding (M5).
6. Appliquer la finition esplanade au parvis du Mall (m1), vérifier que trèfle et fleurs sont visibles à l'échelle du jeu ou cesser de les annoncer (m2).
