# Audit visuel indépendant : fonction « ville vivante » (?vie=1)

Auditeur : second agent, n'ayant rien produit ici ; aucun fichier du jeu modifié, rien poussé, jeu non lancé. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux que sans la vie ».

Images lues (en entier puis recadrées à 100 %, x3 à x10, PIL) : `assets/_apercus/ville_vivante/avant.png` (1280x900), `apres.png` (1280x900), `apres_zoom100.png` (1280x800, caméra rapprochée, environ x2 par rapport aux deux autres). Étiquettes : [MESURE] = calculé (différence pixel avant/après : 53 zones modifiées, positions ci-dessous), [OEIL] = jugement sur crop. Limites : trois captures fixes, rien jugé en mouvement (déplacement, cycles de feux, croisements), une seule vue de ville ; je ne juge pas les bâtiments, seulement la vie posée dessus. Je n'ai pas relu la grille AAA ligne à ligne ; j'applique ses principes (Anno : vie animée, ouvriers, détails narratifs ; SimCity : la ville vit parce que des gens circulent vers de vraies destinations).

## Verdict : RETOUCHER (note globale 5,0 / 10) : pas LIVRABLE

| Axe | Note /10 |
|---|---|
| Global | **5,0** |
| Piétons | **5,5** (sprites corrects, placement et tri de profondeur fautifs) |
| Voitures garées | **4,5** (placées au hasard sur les places, 7 clones blancs) |
| Mobilier (bancs, corbeilles, feux) | **3,5** (quasi absent, têtes de feux démesurées) |

Un vrai gain existe (voir « Avant / après ») mais il reste en dessous du seuil AAA d'environ 3,5 points : la vie actuelle donne l'impression de figurines posées sur la carte, pas d'habitants qui vont quelque part.

Défauts : 3 critiques (piétons qui lévitent sur un toit ou collés sur une façade), plusieurs majeurs (voitures garées hors de tout emplacement, clones, places désertes). Selon §5 du protocole : REFUSÉ en l'état.

## Avant / après

[MESURE] La différence pixel isole environ 16 piétons, environ 21 voitures, 1 banc, 2 corbeilles, et les ampoules des feux (zones de 10x10 px aux x=877, 806, 291, y=363-419 et 878-899) qui changent d'état. Les poteaux de feux, les lampadaires et le banc du bord gauche existaient déjà dans « avant ».

[OEIL] Gain réel mais modeste : dans « avant », les rues sont mortes (rien sur l'asphalte, aucune silhouette sur les trottoirs, place centrale vide), c'était exactement le défaut m5 de l'audit terrain v5 (« rues vides, parking vide, ni banc ni poubelle »). Dans « après », la rue du haut gauche (x=100-300, y=0-60) et le passage piéton du zoom100 (x=630-730, y=330-410) donnent une vraie impression de lieu habité. Les feux qui changent de couleur et les piétons sur les passages donnent le bon signe narratif (Anno : « petits détails qui racontent la vie »). Gain estimé : environ +1,0 point sur la note de la scène. Mais :
- la grande place centrale (x=450-1000, y=580-800) reste vide : 1 seul piéton sur ~200 000 px² de dalles ;
- aucune voiture ne roule sur l'asphalte des rues du plan large : toutes les voitures sont sur des dalles de place ou sur des trottoirs larges ; seules 2 voitures sont sur la chaussée, et seulement dans le zoom100 ;
- le parking-silo (x=145-550, y=660-870) est identique à « avant » (voitures toit existantes), la vie n'y a rien ajouté.

## Registre des défauts

Gravité selon le protocole : critique = lévitation d'un humain ; majeur = visible sans zoom et dégrade nettement.

| # | gravité | position (x,y,x2,y2), apres.png sauf mention | description | [mesure/œil] | origine | correction |
|---|---|---|---|---|---|---|
| V1 | critique | 1114,558,1128,579 | Piéton vert « collé » à la façade d'une maison, à hauteur de fenêtre ; ses pieds sont cachés par le toit de la maison devant lui, il paraît posé sur le rebord de fenêtre. | [OEIL] crop x10 | sprite composé / tri de profondeur | Le piéton marche sur la voie derrière la maison : interdire les cases dont le pied est masqué par un bâtiment, ou le masquer (fondu) quand son pied est derrière un volume plus haut. |
| V2 | critique | 160,85,204,122 (le piéton ~ x=172, y=100) | Piéton à sac jaune qui semble marcher sur l'arête du toit de la petite maison (pied sur la gouttière), lévitation lisible dès le zoom 100 %. | [OEIL] crop x4 | sprite composé / tri | Même cause que V1 : trottoir derrière un bâtiment. |
| V3 | critique | 1019,0,1060,35 (le piéton ~ x=1028, y=3-25) | Piéton accroché à la façade claire du bâtiment du coin haut droit, tête au niveau de la fenêtre du 1er étage, jambes coupées par le toit du bâtiment devant. Il « grimpe » sur le mur. | [OEIL] crop x4 | sprite composé / tri | Idem. |
| V4 | majeur | 709,273,762,309 ; 769,303,822,339 ; 869,273,919,309 | 3 voitures blanches identiques en triangle lâche au milieu d'une place dallée. Ni rue, ni marquage, ni lot proche : ce n'est pas un stationnement, c'est un semis. | [OEIL] crop x4 : même modèle, même teinte (RGB ~ 245,245,245) | sprite composé / placement | Placer les voitures garées seulement sur des cases de stationnement le long du trottoir, orientées dans l'axe de la rue, espacées de 1 emplacement. |
| V5 | majeur | 526,433,604,480 ; 531,484,574,519 (blanche et verte) | Deux voitures garées sur le parvis du café, sans rapport avec un parking ni une rue : l'orientation suit l'axe isométrique mais pas le bord du trottoir ; la blanche touche presque la verte. | [OEIL] crop x5 | placement | Idem V4 ; ajouter des marquages de places si on garde des stationnements sur dalle. |
| V6 | majeur | 918,378,999,437 | Trois voitures (crème, verte, blanche) alignées dans le coin entre deux bâtiments ; la blanche vient toucher le soubassement de l'immeuble en brique et la crème est coupée par le toit de l'immeuble beige devant. Elles se chevauchent presque. | [OEIL] crop x5 | placement / tri | Rejeter les emplacements dont l'emprise chevauche un soubassement ou un bâtiment ; limiter à 2 voitures dans un coin. |
| V7 | majeur | 1170,506,1227,538 ; 1225,531,1277,566 | Voitures verte et blanche plantées sur le trottoir large/dalles devant l'immeuble crème, sans bordure ni bateau de trottoir ; la verte est partiellement sous le feuillage de l'arbre. | [OEIL] crop x3 | placement | Idem. |
| V8 | majeur | 169,3,286,70 | Trois voitures (gris foncé, bleu, gris-bleu) en rang à 45° sur une place, 40 px du bord de chaussée. C'est le meilleur cas, mais sans marquage et avec le même modèle ; elles ont de l'ombre, mais l'espacement est trop régulier (rangée de catalogue). | [OEIL] crop x4 | placement | Marquer des places ou aligner sur le bord du trottoir ; varier le pas. |
| V9 | majeur | 709,273..919,339 et 1092,162,1124,195 ; 1109,176 | Clones : 7 hatchbacks blancs au moins (709,273 ; 769,303 ; 869,273 ; 526,433 ; 1225,531 ; 987,415 ; 1092,162) dans l'écran. 2 gabarits seulement (hatchback, berline) en 6 teintes. | [MESURE] 21 voitures environ, un seul sprite blanc | sprite composé | Au moins 6-8 gabarits (berline, break, SUV, fourgon, taxi, utilitaire) et pondérer le blanc à moins de 20 %. |
| V10 | majeur | zoom100 : 630,335,740,410 | Deux piétons identiques côte à côte sur le passage : même manteau brun, même cartable rouge, même phase de pas, mêmes proportions, décalés de 80 px seulement. Cloné évident. | [OEIL] crop x5 de apres_zoom100 | sprite composé | Au moins 10-12 silhouettes de piétons (sexe, âge, tenue, accessoires) et phase de marche aléatoire ; interdire 2 clones voisins. |
| V11 | majeur | zoom100 : 480,205,540,325 et 680,105,700,230 et 870,205,890,325 | Têtes de feux démesurées : la tête tricolore mesure ~ 20 x 50 px à zoom 1 (jusqu'à 63 x 150 px à zoom 100) pour des piétons d'environ 60 px à zoom 100, soit presque la hauteur d'un piéton. Rectangle plat sans boîtier ni visière, toutes face caméra, mât très fin. Rendu « pictogramme ». | [OEIL] + mesure sur crop x5 | sprite composé | Réduire la tête à ~ 55 % de la taille, ajouter profondeur (boîtier, visière), mât plus épais. |
| V12 | majeur | 450,580,1000,800 (la place) | Densité : sur la grande place centrale (~ 500 x 220 px) il n'y a qu'un seul piéton (636,790) et aucun mobilier. Les voitures sont autour, les piétons restent sur les trottoirs. | [OEIL] | simulation | Piétons traversant la place vers les bâtiments, bancs/corbeilles. |
| V13 | majeur | cadre entier | Aucune voiture ne roule sur les rues du plan large ; elles ne se croisent pas, il n'y a pas de file à l'arrêt devant un feu rouge. Les feux passent au rouge/vert sans que le trafic y réponde. (Les deux voitures du zoom100 sont sur chaussée, ce qui prouve que c'est possible.) | [OEIL] | simulation | Voitures en circulation sur les voies avec arrêt au rouge ; sinon la fonction « feux » est décorative. |
| V14 | mineur | sprites : z_peds, z_cars | Flou différent du décor : à zoom 100 les sprites de voiture et de piéton sont nettement plus mous (rééchantillonnés) que les bâtiments (texture brique/tuile finement détaillée). Écart de style de rendu. | [OEIL] crop x4-x5 | sprite composé | Sprites rendus à 2x et réduits ; contours plus nets. |
| V15 | mineur | zoom100 : 640,360 ; 718,375 | Aucun ombrage lisible sous les piétons en zoom100 (les voitures en ont, plus courtes et molles). Contact au sol moins crédible que les voitures. À 100 % (apres.png) les piétons ont bien une ombre (ex. 540,497 ; 457,540). | [OEIL] | sprite composé | Ombre projetée du piéton dans le zoom ; voir l'incohérence d'orientation ci-dessous. |
| V16 | mineur | 523,455,590,475 | Ombre de voiture en ellipse gris plat centrée sous la caisse (la voiture blanche près du café) : pas dans le sens du soleil, pas plus longue que large ; les voitures de la place du haut ont par contre des ombres orientées vers le bas-droite. Deux logiques d'ombre. | [OEIL] crop x5 | sprite composé | Ombre unique, orientée comme le soleil (0,80 / 0,35 / -0,70), longueur ~ hauteur / 0,7. |
| V17 | mineur | apres.png : ombres de bâtiments (ex. 100-250,260-300 sur la place) vs ombres de props (lampadaire 85,550 ; arbre 433,540 ; piéton 457,540) | Les ombres de bâtiments (teintes violettes cuites dans le terrain) partent vers le bas-gauche, celles des props et des sprites vivants vers le bas-droite. Incohérence de direction dans la même vue. | [OEIL], à confirmer par le producteur sur la carte d'ombres | terrain / sprite | Unifier avec la même direction solaire. |
| V18 | mineur | 232,590 ; 362,75 ; 0,534,19,555 | Mobilier quasi inexistant : une corbeille verte, une autre à peine visible, un banc (bord gauche). Aucun banc ni corbeille sur la grande place, aucun mobilier de terrasse en dehors des cafés d'origine. Pas de borne, pas de vélo, pas de poubelle de rue sur les 3 grands trottoirs. | [OEIL] | simulation | 6-10 bancs sur la place, corbeilles tous les ~ 100 px de trottoir. |

[MESURE] Échelle : un piéton mesure ~ 24 px de haut à zoom 1 (apres.png) pour une porte d'immeuble de ~ 22-25 px (soit ~ 1,75-2 m si la porte vaut 2,1 m) ; une voiture mesure ~ 45-55 px de long. À zoom100, le piéton mesure 57-64 px pour une porte de 80 px : cohérence correcte des piétons avec le décor. [OEIL] Le piéton reste un peu grand face au toit des voitures (rapport ~ 1,4 au lieu de 1,2), et les têtes de feux sont hors d'échelle (V11). Aucune erreur d'échelle bloquante sur les piétons ni sur les voitures.

## Autres points examinés

- **Contact au sol.** Voitures : bon (ombre portée, roues posées, aucune lévitation, sauf V6 où la voiture blanche mord le soubassement). Piétons : bon en vue large (ombres visibles), faible en zoom100 (V15). Corbeille/banc : bons (ombre courte à droite).
- **Tri de profondeur.** Correct pour les voitures (le lampadaire passe devant la voiture noire ; arbre devant voiture à (1190,540) correct). **Faux pour les piétons derrière un bâtiment** (V1-V3) : trois cas sur environ 16 piétons, soit près de 1 sur 5, ce qui est beaucoup.
- **Densité.** Moyenne à faible : ~ 16 piétons + ~ 21 voitures + 1 banc + 2 corbeilles sur 1,15 Mpx. Ni fourmilière ni vide total, mais concentrée dans les coins (haut gauche, haut droit) et rare au centre ; elle semble tirée au hasard, pas liée à des destinations (aucun piéton à une porte de boutique, un arrêt de bus ou le café). L'abribus (585,525) n'a aucun usager.
- **Répétitivité.** Voitures : 2 gabarits, 7 blancs, 3 en triangle : fort. Piétons : environ 5 silhouettes (manteau brun, costume sombre, veste bleue/sac jaune, chemise verte, veste grise) : trop peu, avec clones voisins (V10).
- **Cohérence avec le terrain v5** (rapport AUDIT_TERRAIN_V5.md). Palette et lumière des sprites : cohérentes avec les dalles et la chaussée (teintes neutres, tons sourds). Le défaut m5 (« rues vides ») est en partie traité (piétons dans les rues du haut) mais pas sur la place. Défauts hérités non corrigés : arbre « boule verte lisse » unique (433,540 ; 1017,830), parking-silo vide (inchangé). La vie ne règle pas non plus le flou des dalles relevé en v5.
- **Artefacts.** Aucun halo clair de découpe mesuré autour des sprites. Pas de flottement hors V1-V3. Les sprites sont plus mous que le décor (V14).

## Cinq corrections qui rapporteraient le plus

1. **Supprimer les piétons « sur toit/façade » (V1, V2, V3).** Interdire aux piétons les cases dont le pied est caché par un bâtiment devant eux (ou les faire disparaître en fondu), et trier par ligne de sol du pied. C'est le seul défaut critique et il se voit en 1 seconde. Gain : +0,8 point.
2. **Ne placer les voitures garées que sur des emplacements de stationnement réels (V4-V8)** : le long du trottoir, orientées dans l'axe de la rue, espacées d'une case, jamais sur la place ni contre un soubassement ; ajouter des marquages de places. Gain : +0,8.
3. **Diversité (V9, V10)** : au moins 8 gabarits de voitures et 10-12 piétons, phase de marche aléatoire, pas plus de 20 % de blanc, interdiction de deux clones voisins. Gain : +0,6.
4. **Densité et sens (V12, V13, V18)** : piétons traversant la place et allant aux portes/arrêt de bus/terrasses ; voitures qui roulent dans les voies et s'arrêtent aux feux rouges ; 6-10 bancs et corbeilles sur la place et les trottoirs. Gain : +0,8 (c'est la différence entre « décor » et « ville qui vit » façon SimCity).
5. **Ombres et échelle des feux (V11, V15, V16, V17)** : une seule direction d'ombre (soleil 0,80 / 0,35 / -0,70) pour sprites, mobilier et bâtiments ; ombres des piétons dans le zoom ; réduire de ~ 45 % les têtes de feux et leur donner un boîtier. Gain : +0,5.

Après ces cinq corrections, note estimée 7,5 à 8 : pas encore Anno 1800 (aucun métier visible, aucune animation de bâtiment, aucune cargaison), mais crédible face à SimCity 2013 pour un jeu de gestion.
