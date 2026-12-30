# Audit visuel indépendant : terrain v5 (arbres sur trottoir, terre irrégulière, herbe, pavés, contact, feux)

Auditeur : second agent, n'ayant pas produit les images, aucun fichier du jeu modifié, aucun push. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II », pas « mieux que la v4 ».

Images lues : les 4 captures jeu de `assets/_apercus/terrain_v5/` (jeu_hopital, jeu_herbe_zoom1_4, jeu_ombres_tour, jeu_centre_mall) et les 2 crops du producteur (crop600_arbre_trottoir_voiture, crop400_lot_briques), comparés aux mêmes vues de `terrain_v4/`. Chaque capture lue en entier, puis recadrée à 100 %, x3, x4, x5, x6, x8, x10 (PIL, NEAREST, dans /dev/shm, effacés ensuite). Étiquettes : [MESURE] = chiffre calculé, [OEIL] = jugement sur crop. Limites : captures fixes, jeu non lancé, rien jugé en mouvement ; les bâtiments ne sont pas jugés, seulement leur rapport au sol. Les crops du producteur sont des vues choisies : je n'en tire aucune preuve de livrabilité (j'ai refait mes propres crops sur toutes les captures).

## Verdict : AVEC RETOUCHES (note globale 6,9 / 10) : pas LIVRABLE

Le majeur N1 (arbres dans la chaussée) est corrigé : 0 arbre sur l'asphalte sur 8 examinés dans le Mall, 5 sur 6 sur le trottoir à l'hôpital, 1 cas ambigu (voir N1). Le majeur N2 (semis de plaques de terre) est transformé, pas résolu : on est passé de « tampon répété » à « taches molles irrégulières mais trop nombreuses, de même texture, réparties partout ». Le damier d'herbe est visuellement bien plus discret, mais la mesure d'autocorrélation ne bouge pas. Les pavés sont plus homogènes mais pas plus nets. Face à Anno / CS2 : de loin, le sol de ville passe ; à 100 % et x3, il reste flou et vide (rues sans piéton, parking sans voiture, aucun banc ni poubelle). Écart estimé à un jeu AAA actuel (8,5-9) : environ 1,6 point.

## Les défauts de l'audit v4, un par un

| # | Défaut v4 | Verdict v5 | Preuves |
|---|---|---|---|
| N1 | Arbres d'alignement dans la chaussée | CORRIGÉ (1 cas ambigu, 2 réserves de placement) | Voir tableau N1 ci-dessous. [OEIL] sur crops x6/x8 |
| N2 | Semis régulier de plaques de terre | PARTIEL : majeur ramené à « moyen haut » | Voir section N2 |
| m1 | Damier d'herbe | PARTIEL : atténué à l'œil, inchangé à la mesure | Voir section herbe |
| m2 | Lots de brique : plaques de tons, joints de plaque, flou | PARTIEL | Tons harmonisés ; flou intact ; spectre inchangé |
| m3 | Bord trottoir/herbe en coupe franche | NON CORRIGÉ (liseré vert très discret ajouté) | jeu_herbe_zoom1_4 x880-1060 y250-350 (crop x5) |
| m4 | Ombres de bâtiments/contact | PARTIEL : mesuré mieux, peu visible | Voir section contact |
| m5 | Rues vides | NON CORRIGÉ | Aucun piéton dans les rues de l'hôpital, aucun banc ni poubelle, parking vide |

## N1 : arbres d'alignement hors chaussée (comptage)

Critère : tronc (pied) sur le trottoir ou la bande pavée, pas sur l'asphalte ; pas de voiture traversant la couronne.

| Vue | Arbres de rue examinés (x≈, y≈) | Sur trottoir | Dans la chaussée | Ambigu |
|---|---|---|---|---|
| jeu_centre_mall (v4 : 7 sur 8 dans la voie) | (237,187) (1042,187) (132,367) (1147,367) (197,610) (1085,610) (1040,822) (725,660) | 8 | 0 | 0 |
| jeu_hopital (v4 : 2 sur 2 dans la voie) | (405,92) (350,352) (930,352) (85,775) (880,90) (+ 1 arbre d'angle en bordure haute) | 4 à 5 | 0 certain | 1 : (880,90) |

[OEIL] Le cas (880,90) de jeu_hopital : même rue que l'arbre de la v4 qui était au milieu de la chaussée (x≈875,y≈115). L'arbre a été reculé d'environ 25 px, mais le pied du tronc repose encore sur une surface gris neutre (RVB 105,105,108 [MESURE] sous le tronc, couleur d'asphalte, alors que le trottoir voisin est crème 206,196,177), à ~5 px source (≈ 0,6 m) du bord haut de la chaussée, dans l'ombre d'un immeuble. Je ne peux pas trancher à 100 % : s'il est sur la chaussée, c'est 1 cas sur 14 ; à vérifier par le producteur avec le test automatique sur cette case. Aucune voiture ne passe sous une couronne dans les 6 captures.

Réserves (moyennes, pas majeures) :
1. (1147,367) jeu_centre_mall : tronc à ~10 px (≈ 1,2 m) du début du passage piéton, il barre l'arrivée du passage (crop x8). (132,367) : tronc posé pile à l'angle du trottoir, couronne au-dessus de la chaussée.
2. Un seul sprite d'arbre « boule verte lisse » pour toute la voirie, sans fosse ni grille : pied de tronc posé sur le dallage. Le 3e langage d'arbres (brocoli) de la v4 subsiste, et côtoie les arbres de l'esplanade (bruns, plus détaillés) dans la même vue du Mall.

## N2 : terre de la plaine

[OEIL] jeu_herbe_zoom1_4 (crop x2 de x70-700 y250-650) et jeu_hopital x960-1280 y590-790 (crop x3) : les plaques n'ont plus le même gabarit ni la même position régulière ; elles fusionnent en grandes taches à bord doux, certaines très grandes (hôpital : une tache continue de ~290 x 150 px). C'est un vrai progrès sur le tampon de la v4.

Ce qui reste, sans zoom : 
- environ 18 à 22 taches réparties sur tout le champ de jeu_herbe_zoom1_4, espacées de 70 à 100 px (distance médiane au plus proche voisin ≈ 96 px, 71 px en v4 [MESURE approximative, segmentation par couleur bruitée par les routes] ), ce qui garde un effet de semis, ici « terrain pelé / teigneux ». 
- même texture dans toutes : stries obliques sombres identiques et fissures en étoile (crop x3 hôpital), pâte uniforme beige-rose, très floue.
- le gisement (sprite avec étincelles) a toujours un contour net de « sticker » à côté de taches à bord mou : deux langages.
- part du champ occupée par de la terre : très supérieure à la v4 dans cette vue (la plaine paraît malade).

Note terre : 6,0 (v4 : 5,0). Ce n'est plus un majeur « bug visuel », c'est un défaut de direction artistique (trop de terre, trop uniforme). Je le garde en défaut moyen haut ; si le producteur réduit la couverture de moitié et varie la texture (cailloux, herbe sèche, boue), il disparaît.

## Herbe et damier

[MESURE] Zone grass pure de jeu_herbe_zoom1_4 x75-350 y110-330, passe-bas gaussienne puis autocorrélation 2D normalisée, pic hors lobe central (rayon 60 à 140 px, qui exclut le flou du filtre). Je n'ai pas pu reproduire exactement l'opérateur de l'audit v4 (le « 0,351 » n'est pas documenté : selon le réglage, mon opérateur donne 0,27 à 0,36 sur la v4) ; la comparaison v4/v5 ci-dessous est faite avec le même opérateur.

| Opérateur (zone x75-350 y110-330) | v4 pic hors lobe central | v5 | Écart-type basse fréquence v4 → v5 |
|---|---|---|---|
| luminance, σ=3 | 0,299 | 0,261 | 10,8 → 7,7 (-29 %) |
| luminance, σ=6 | 0,267 | 0,243 | 8,6 → 6,3 (-27 %) |
| canal vert, σ=3 | 0,359 | 0,372 | 11,0 → 7,0 (-37 %) |
| canal vert, σ=6 | 0,353 | 0,313 | 8,7 → 5,2 (-41 %) |

Lecture honnête : le pic d'autocorrélation (la périodicité, au décalage iso (92, 46) px = période de tuile) n'a pas disparu : 0,24-0,37 en v5 contre 0,27-0,36 en v4. Ce qui a baissé, c'est l'amplitude du motif (-27 à -41 %). [OEIL] sur la carte basse fréquence contrastée : les grosses taches sombres périodiques de la v4 (4 grosses taches noires aux coins) ont disparu, il reste un mouchetis diffus avec une trace de losanges ; à 100 % le damier n'est plus lisible, à x2 on devine encore des losanges clairs/sombres. Aucune régression de détail fin (écart-type haute fréquence 8,7 → 8,4 [MESURE], saturation 0,469 inchangée, RVB moyen 115/134/72 inchangé) mais l'herbe reste un aplat « pelouse » sans herbe haute au pied des objets, sans fleurs lisibles.

Note herbe : 7,0 (v4 : 6,8). Le chiffre « 0,351 → autre » ne se montre pas : je ne valide pas l'affirmation « herbe sans damier de tuile » du commit ; je valide « damier fortement atténué ».

## Pavés

[MESURE] Même protocole que l'audit v4 (6 fenêtres de lot de jeu_hopital, fenêtrage de Hann, part de l'énergie spectrale à période < 5 px, fréquence > 0,2 cycle/px). Mon opérateur reproduit la v4 : 12,4 % (audit v4 : 12,2 %).

| | v4 | v5 |
|---|---|---|
| 6 fenêtres | 12,4 % | 14,6 % |
| sans la fenêtre 1 (un lampadaire a été planté dedans en v5, 23 % artificiel) | 12,1 % | 12,9 % |

Aucun gain mesuré : l'énergie fine n'est pas plus basse, et les « pavés nets » ne sont pas confirmés par le spectre. [OEIL] (crop x5 de x700-860 y230-320) : les tons des plaques sont harmonisés (fini le gris-bleu à gauche / beige à droite), le grain est plus fin et plus uniforme ; mais les pavés restent flous, sans arêtes ni joints lisibles, et le lot est maintenant un gris-beige désaturé plus fade que la v4 (qui avait au moins une zone chaude). Nouveau défaut : sur le lot, l'ombre portée d'un immeuble est un aplat sombre à bord droit dur qui coupe le lot en deux tons (crop400_lot_briques x230-1070 y230-370 ; jeu_hopital x700-900 y205-300).

Note pavés : 6,3 (v4 : 6,0).

## Ombres de contact

[MESURE] Profil vertical de luminance moyenné sur 75 colonnes le long du bord du trottoir du café (jeu_ombres_tour x850-925, aligné sur le contraste de bord) : zone 2-7 px sous le bord vs 14-26 px plus loin : pied plus sombre de 18,2 % en v4, 30,1 % en v5 (seuil A de la grille D2 : ≥ 12 %). [OEIL] crop x4 : un liseré sombre violet de 2-3 px apparaît au pied du trottoir, bien posé. Mais au pied des murs eux-mêmes (hôpital, maisons, jeu_hopital x200-400 y470-560 et x560-760 y380-500, crops x4 v4/v5 côte à côte), je ne vois pas de différence : pas de dégradé d'occlusion visible à 100 %. Les ombres portées de bâtiments restent des aplats bleutés à bord dur ; le coin sombre du café (ombre de table/auvent) vu en v4 a même disparu en v5.

Note ombres de bâtiments / contact : 6,5 (v4 : 6,0).

## Mobilier de rue (feux x4)

[OEIL] jeu_hopital, 3 carrefours examinés à 100 % et x4 : 4 feux par carrefour, un par angle, aucune diagonale manquante, 4 passages piétons ; propres, lisibles, pied au sol. Réserves : 
- phases : sur le carrefour x560-740 y170-300, haut = vert, bas = rouge, gauche = rouge, droite = vert : deux feux opposés sont de phases différentes, incohérent pour qui regarde (mineur).
- aucun feu ni lampadaire ne projette d'ombre lisible, alors que les arbres en ont (mineur).
- un arbre de rue au bord d'un passage piéton (voir N1).
- toujours aucun banc, poubelle, borne, boîte aux lettres, vélo. Parking de l'hôpital inchangé : patchwork de carrés gris, aucun véhicule (crop x3 v4/v5 identique).

Note mobilier : 6,0 (v4 : 4,5).

## Notes /10

| Élément | v4 | v5 | Preuves |
|---|---|---|---|
| Arbres d'alignement (placement) | 3,0 | 7,0 | 0/8 dans la route au Mall, 5/6 à l'hôpital + 1 ambigu ; sprite unique, tronc collé aux passages |
| Terre / amas | 5,0 | 6,0 | Irrégulier, mais ~20 taches de même texture, trop de couverture, gisement toujours « sticker » |
| Herbe de plaine | 6,8 | 7,0 | Amplitude du damier -27 à -41 %, périodicité mesurée inchangée |
| Pavés / lots | 6,0 | 6,3 | Tons harmonisés ; spectre inchangé (12,9 % vs 12,1 %) ; flou ; ombre dure |
| Trottoir | 7,0 | 7,0 | Inchangé, bord toujours en coupe franche |
| Ombres d'arbres | 7,0 | 7,0 | Même gabarit ; tombent maintenant sur des trottoirs, pas sur l'asphalte |
| Ombres de bâtiments / contact | 6,0 | 6,5 | D2 18 % → 30 % au bord de trottoir ; invisible au pied des murs |
| Parking hôpital | 6,5 | 6,5 | Strictement inchangé |
| Mobilier de rue | 4,5 | 6,0 | 4 feux par carrefour, phases incohérentes, rues vides |
| Esplanade (Mall) | 7,0 | 7,3 | Arbres hors chaussée ; une seule famille de mobilier |
| Cohérence palette / lumière | 6,8 | 7,0 | Sols plus homogènes, trois langages d'arbres restants |

Note globale pondérée : 6,9 / 10 (v4 : 6,6). Un AAA actuel (Anno, CS2) serait 8,5-9.

## Registre des défauts restants

### Majeurs : 0 certain, 1 à lever

| # | Défaut | Position / preuve |
|---|---|---|
| N1b | (à confirmer) Arbre dont le tronc est encore sur une surface d'asphalte, 25 px plus loin que la v4 mais pas hors voie | jeu_hopital x≈878 y≈107 ; crop x6 de x800-960 y50-150 + RVB sous tronc 105/105/108. [OEIL] + [MESURE] |

### Moyens

| # | Défaut | Position / preuve |
|---|---|---|
| N2r | Terre : ~20 taches de même texture réparties sur tout le champ, couverture excessive, pâte floue, gisement en « sticker » | jeu_herbe_zoom1_4 x70-1280 y150-780 ; jeu_hopital x960-1280 y590-790 |
| m1r | Périodicité de l'herbe inchangée à la mesure (pic 0,24-0,37), amplitude réduite | jeu_herbe_zoom1_4 x75-350 y110-330 |
| m2r | Pavés toujours flous (12,9 % d'énergie fine), lot désaturé, ombre portée en aplat dur coupant le lot | crop400_lot_briques ; jeu_hopital x700-900 y205-300 |
| m3 | Bord trottoir/herbe : coupe franche | jeu_herbe_zoom1_4 x880-1060 y250-350 |
| m4r | Contact mur/sol invisible à 100 % (mesuré mieux seulement au bord du trottoir) | jeu_hopital x200-400 y470-560 ; x560-760 y380-500 |
| m5 | Rues vides : 0 piéton en rue à l'hôpital, aucun banc/poubelle, parking sans voiture, carrefours clonés | jeu_hopital, jeu_centre_mall |

### Mineurs

- Arbre au bord d'un passage piéton (jeu_centre_mall x≈1147 y≈367) ; arbre posé sur l'angle de trottoir (x≈132 y≈367).
- Phases de feux incohérentes entre feux opposés ; pas d'ombre de mât.
- Sprite d'arbre de rue unique, sans fosse ; trois langages d'arbres (peints de plaine, lisses d'esplanade, boule verte de voirie).
- Étiquette « CAFÉ » superposée à un arbre dans jeu_centre_mall x≈1085 y≈610 : c'est l'interface (étiquette de bâtiment), pas le terrain, signalé pour mémoire.
- Parking : patchwork de carrés gris, hachures décalées.

## Nouveaux défauts introduits par la v5

1. Lampadaire repositionné sur un lot de pavés (jeu_hopital x≈795 y≈300) : pied sans ombre ni embase, posé sur la dalle.
2. Couverture de terre bien plus grande en vue plaine (la plaine paraît malade) : trop de taches de même texture.
3. Ombre portée d'immeuble en aplat dur coupant les lots.
4. Lot de pavés plus fade (perte de la zone chaude de la v4).

## Ce qu'il faut corriger avant de remontrer (priorité)

1. Vérifier avec le test automatique l'arbre (878,107) de jeu_hopital et le décaler de ≥ 1 case si besoin ; décaler les deux arbres du Mall qui touchent un passage ou un angle.
2. Terre : diviser la couverture par 2, 3 à 4 grandes taches maximum par écran, varier la texture (cailloux, herbe sèche, boue), ne pas la placer à intervalles réguliers ; donner au gisement un contour mou.
3. Herbe : casser la périodicité à la source (décalage ou rotation aléatoire des tuiles), pas seulement l'amplitude ; refaire la mesure à 0,15 maximum.
4. Pavés : arêtes et joints visibles à 100 % (à vérifier par l'énergie fine, visée ≥ 20 %), garder une zone chaude, adoucir le bord de l'ombre d'immeuble.
5. Vie : 1 piéton et 1 voiture garée par îlot, bancs, poubelles ; parking avec des véhicules.

Verdict final : AVEC RETOUCHES (6,9 / 10). N1 est corrigé ; N2 ne l'est qu'à moitié. Re-contrôle requis sur l'image entière après retouches (règle du protocole).
