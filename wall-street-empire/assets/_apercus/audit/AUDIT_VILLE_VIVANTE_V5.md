# Audit visuel indépendant n° 5 : « ville vivante » v5 (?vie=1)

Auditeur : second agent, n'ayant rien produit ici. Aucun fichier du jeu modifié, aucun commit, aucun push. Seul fichier écrit : ce rapport. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », à 100 % et 300 %.

Images lues en entier puis recadrées (PIL, ×3 à ×12, temporaires dans /dev/shm, supprimés) : `assets/_apercus/ville_vivante/avant_v5.png`, `apres_v5.png` (1280x900, vue large), `apres_zoom100_v5.png` (1280x800), `apres_zoom_pompiers_v5.png` (1280x900). Coordonnées en pixels de `apres_v5.png` (« plan ») sauf « zoom100 » / « pomp. ». Étiquettes : [MESURE] = calculé, [OEIL] = jugement sur crop, [TEST] = résultat que j'ai relancé moi-même.

Limites honnêtes : captures fixes, donc ni mouvement ni cycles de feux jugés. Pas de vraie capture à 300 % : `zoom100` est environ ×2 par rapport au plan (arbre de 90 px contre ~45) ; mes crops ×10-×12 ne remplacent pas un rendu natif.

**Capture « pompiers » = MISE EN SCÈNE.** Le camion est forcé près d'un mât, la caméra est recentrée sur lui. Je la juge comme telle : elle ne prouve pas la qualité du comportement normal. Et elle ne prouve pas non plus la correction du défaut qu'elle devait illustrer (voir D1 ci-dessous : le camion ne chevauche pas le mât sur cette image).

## Verdict : RETOUCHER ; note globale 7,0 / 10 (v4 6,8)

Progrès réel et visible sur la vue large (parkings propres, plus de variété de tenues, circulation plus dense, mât devant les véhicules). Mais deux défauts majeurs subsistent, dont un dans la capture « zoom100 » elle-même (piéton qui marche sur un banc), et le test de feux du producteur est rouge chez moi à deux reprises sur deux. Pas « MONTRER comme candidat » : un dernier cran de retouche (3 correctifs ciblés), puis ré-audit.

| Axe | v4 | v5 | Commentaire |
|---|---|---|---|
| Piétons | 6,5 | **7,0** | Clones du plan largement résolus ([TEST] 238 apparences pour 240 piétons, 0 doublon visible sur 40 cadres ; [OEIL] ~22 piétons au plan, une vingtaine de silhouettes lisibles). Teintes de peau variées, pieds posés, ombres courtes cohérentes. Reste : le vert domine (3 t-shirts verts au plan, 3 olive en pomp.), manteau blanc en double, piéton qui marche SUR un banc au zoom100, tête dans une frondaison, densité à 100 % toujours faible (3 piétons sur tout le zoom100). |
| Voitures garées | 6,5 | **7,0** | Gros progrès : lot haut-droit (1000-1130,190-280) = 7 voitures chacune dans sa place, sans recouvrement ; lots haut-gauche et centre propres. Reste un lot qui se touche, des voitures à cheval sur un trait, et le rendu « jouet ». |
| Circulation | 5,5 | **6,0** | ~16 véhicules mobiles au plan (11 en v4), rues moins vides, feux et ligne d'arrêt visibles. Mais des voitures s'arrêtent encore sur les bandes de passage piéton (test rouge, voir § code), le camion blanc est une dalle, et le zoom100 n'a AUCUN véhicule sur la chaussée. |
| Mobilier | 6,5 | **7,0** | Mât de feu dessiné devant les véhicules (visible : fourgon argent (330-372,599-633), le mât du feu rouge passe devant son arrière ; [TEST] « 0 mâts masqués »). Bancs, corbeilles bien posés. Défauts : piéton sur le banc, arbre dont la couronne est coupée par une dalle (zoom100, décor de base, déjà en v4). |
| Cohérence | 6,8 | **7,0** | Une seule direction d'ombre. Trois styles toujours juxtaposés (bâtiments texturés, piétons réalistes, voitures et arbres en aplats « ballon »). |
| **Global** | **6,8** | **7,0** | Mon estimation (+0,2 seulement) : le producteur a corrigé la plupart des défauts « code » de la v4, pas ceux de « finition » (D6) ni la densité à 100 %. |

## Vérification, défaut par défaut, de l'audit n° 4

| Défaut v4 | État v5 | Preuve |
|---|---|---|
| **D1** mât coupé par le camion de pompiers | **CORRIGÉ selon le code, NON DÉMONTRÉ par la capture « pompiers »**. [OEIL] Sur `apres_zoom_pompiers_v5.png`, le mât (640,497-558 pomp.) est entier mais le camion (650-745,497-565) est À CÔTÉ de lui, à ~4 px : aucun recouvrement, donc rien à corriger ni à prouver sur cette image (la mise en scène n'a pas atteint son but). Preuve indirecte réelle : (a) [OEIL] plan (330-372,599-633), le fourgon argent passe derrière le mât du feu rouge (930-950 dans mon crop ×5), mât et lentille entiers devant la carrosserie ; (b) [TEST] « profondeur : camion dont le pied est derrière le pied d'un mât ne le cache pas » PASS aux deux relances (4 configurations, 0 mât masqué). | crops ×4 et ×5 |
| **D2** clones | **CORRIGÉ en grande partie, PARTIEL sur 2 points**. Homme blond costume marine : 1 seul exemplaire entier au plan (722,382) (un second blond à demi caché derrière une femme à (377,505), pas lisible comme doublon). Manteau marron : (353,515) marron et (782,182) beige, deux teintes. Casquette rouge/pull gris/sac jaune : 1 seul au plan (895,261) ; en pomp., la silhouette revient recolorée (haut gris, pantalon violet, sac vert, (373,125)) : lecture = autre personne, acceptable. Femme haut vert : voir D12 (dominante verte). Manteau blanc : en double au plan, voir D13. | montage ×6 de 24 piétons |
| **D3** voitures qui se chevauchent / débordent | **CORRIGÉ sur 4 lots sur 5, PARTIEL sur 1**. Lot (940-1130,170-280) : 7 voitures chacune dans sa place, sans contact. Lot (150-320,5-120) et (420-566,462-575) : sans chevauchement. Lot (638-757,483-548) : berline gris-bleu, pickup bleu, break beige en file serrée, les trois carrosseries se touchent (le break est coupé par le toit du bâtiment devant, occultation correcte). [TEST] « deux voitures à ≥ 0,3 case » PASS, 481 voitures dans 211 cases. | crops ×4 |
| **D4** arrêt sur passage piéton | **NON CORRIGÉ / PARTIEL**, voir D1 de cette série (D-A) et § code. | plan + [TEST] |
| **D5** deux berlines pare-chocs contre coin | **Non reproduit** sur cette capture (rue (641-717,450-483) : plus de file collée). Le fourgon blanc touche le coin du fourgon sombre à (535-541,505-515) : contact léger. | crop ×10 |
| **D6** voitures « jouet », pickup blanc dalle blanche | **NON CORRIGÉ**. Le pickup blanc a disparu mais le camion de livraison blanc (476-541,505-555) est une dalle blanche pure (cabine et caisse sans texture), et le fourgon argent (330-372,599-633) est presque aussi plat. Mêmes aplats, un reflet, roues plates. | crop ×10 |
| **D7** circulation clairsemée | **PARTIEL**. ~16 véhicules mobiles au plan (11 en v4). Il reste des tronçons nus : route sud (560-860,860-900) ; zoom100 : aucun véhicule sur toute la chaussée (680-1280,150-500). | [OEIL] |
| **D8** piétons rares au zoom100 | **NON CORRIGÉ**. 3 piétons sur zoom100 (1113,20-85), (1153,45-105), (787-805,299-368) contre 4 en v4 ; la plaza (640-1280,0-250) n'a que ces deux. | [OEIL] |
| **D9** tête dans l'arbre / dans la jardinière | **NON CORRIGÉ**, deux cas : zoom100 (790-800,298-312) tête dans la frondaison ; pomp. (526,130-165) une femme en blouse blanche dont la tête disparaît derrière le tronc et la haie, l'arbre lit comme poussant de sa tête. | crops ×10 et ×3 |
| **D10** banc occupé | **Remplacé par pire** : le banc n'est plus occupé, le piéton marche DESSUS (voir D-B). | crop ×10 |
| **D11** décor de base | Inchangé (hors périmètre) : arbres « brocoli/ballon », ondulation de dalles. Ajout : couronne d'arbre coupée par une dalle (zoom100 (820-880,680-735)), présente aussi en v4 (je ne l'avais pas notée). | crops ×6 |
| Rues/plaza vides | **PARTIEL** : plaza ouest (30-300,380-520) : 3 piétons ; plaza centre (430-1000,590-870) : ~8 ; mais [TEST] « moitié droite de la plaza ≥ 1 piéton en moyenne » donne 2,00 (1re relance) puis **0,00 (2e relance)** : non fiable. | [TEST] |

## Registre des défauts restants (v5), par priorité

Gravité : critique = aberration visible à l'échelle du jeu ; majeur = visible sans zoom, dégrade nettement ; mineur = visible seulement au crop ou au zoom.

| # | gravité | position | description | origine | correction |
|---|---|---|---|---|---|
| D-A | **majeur** | plan : berline rouge (741-779,427-449) nez contre les bandes du passage (772-792,421-433) ; berline noire (750-794,395-421) nez au-dessus des bandes, dans le carrefour ; fourgon argent (330-372,599-633) nez à ~3 px des bandes. [TEST] 218 puis 124 relevés de 0,25 s de voitures arrêtées > 1,5 s sur les bandes d'arrivée (cases (17,18), (18,19), (23,24), (30,37)) | Des voitures s'arrêtent encore sur ou contre les bandes du passage au rouge. Sur le plan on le voit à 3 voitures de 3 carrefours : ce n'est pas anecdotique. | simulation | Distance d'arrêt = longueur du véhicule + 1 case avant les bandes pour TOUS les rangs de la file, pas seulement le premier ; voir § code. |
| D-B | **majeur** (à 200 % +) | zoom100 : piéton (787-805,299-368), pieds (791-802,359-368) | L'homme en costume gris-vert marche sur l'extrémité du banc : ses pieds sont posés sur l'assise, sa jambe passe devant le dossier, sa tête (790-800,298-312) est dans la couronne de l'arbre contigu. Dans la capture de démonstration. | placement | Interdire les piétons dans l'emprise banc + 0,5 case ; dégagement autour des arbres. |
| D-C | mineur | plan (476-541,505-555) ; (330-372,599-633) | Camion blanc et fourgon argent : aplats quasi sans texture, un seul reflet, roues plates ; le camion fait « dalle ». Style jouet face aux façades et aux piétons texturés. | sprite composé | Ombres de contact, bandes, plaque, reflet de pare-brise ; hors-blanc pur (230-240). |
| D-D | mineur | vert dominant : plan (230-245,504-540), (889-903,236-267), (369-385,494-531) ; pomp. (600-615,222-260), (120-135,805-840), (230-245,840-870) | Trois t-shirts verts dans le plan, trois olive en pomp. : même silhouette recolorée à chaque fois, la teinte la plus fréquente de la ville. | sprite composé | Tirage de teinte pondéré contre la dernière teinte vue, ou palette moins verte. |
| D-E | mineur | manteau blanc : plan (112-142,395-428) et (621-640,682-720) ; pomp. (850-865,398-440) et (325-340,877-900) | Même silhouette en blouse/manteau blanc deux fois par capture. | sprite composé | Fenêtre anti-clone par silhouette en plus de par apparence. |
| D-F | mineur | lot (638-757,483-548) | Trois voitures en file serrée, carrosseries en contact ; deux voitures à cheval sur un trait : berline noire (166-210,14-37), pickup bleu (252-291,59-81) ; fourgon blanc contre le coin du fourgon sombre (535-541,505-515). | placement | Marge 3-4 px entre carrosseries ; centrer sur l'emplacement tracé. |
| D-G | mineur | zoom100 (680-1280,150-500) | Aucun véhicule, 3 piétons sur tout l'écran : à 100 % la ville est calme, pas vivante. Aucun piéton ne traverse le passage visible (860-1000,265-340). | simulation | Densité par rayon de caméra, pas par ville entière. |
| D-H | mineur | pomp. (526,130-165) | Femme à demi cachée derrière tronc et haie, lit comme tête dans l'arbre. | placement | Dégagement 1 case autour des arbres. |
| D-I | mineur | zoom100 (820-880,680-735) | Couronne de l'arbre coupée net par une dalle claire (bord franc de (820,740) à (880,700)) : arbre-tronc seul. Présent en v4. | décor / z-ordre de dalle | À signaler à l'équipe terrain. |
| D-J | mineur | visage : zoom100 (1105-1120,15-40) | L'homme en costume bordeaux à col blanc a un visage rosé-saumon (échantillon (155,125,124), teinte 0,01, saturation 0,2, valeur 0,63) et des mains roses. Je n'ai pas pu identifier de façon sûre le modèle « client » ; ce modèle bordeaux (aussi pomp. (415-445,305-340)) est le plus rosé que j'ai vu. À 100 % ce n'est pas lisible, à 300 % ça fait « poupée », pas « rougeâtre » alarmant. Autres teintes (brun, ébène, beige) normales. | sprite composé | Désaturer le rose de ce modèle ; ne pas bloquer. |
| D-K | mineur | décor de base | Arbres en « ballon », ondulation de dalles (557-640,577-618), mobilier de terrasse en poteaux (650,230). Hors périmètre vie. | décor | Hors périmètre. |

Compte : 0 critique, 2 majeurs (D-A, D-B), 9 mineurs. Selon le § 5 du protocole : ACCEPTÉ SOUS RÉSERVE (1-2 majeurs), ce qui n'est pas « crédible AAA ». RETOUCHER, pas REFAIRE : tout est code (arrêt, placement, tirage de teinte).

## Vérification de code : le seuil « arrêts > 1,5 s sur les bandes d'arrivée » relevé à 120

Fichiers lus : `wall-street-empire/tools/tests/t191_ville_vivante.js` (lignes 29, 53-55, 70), `git log -p -3 -- ...t191_ville_vivante.js` : le contrôle `zebraStop` apparaît dans le seul commit `9e74b5c` (round 5), avec `<= 120` d'emblée ; il n'y a pas d'historique intermédiaire dans git (le « 1525 » de la version de départ n'est pas dans le dépôt, je le prends sur parole).

Je l'ai relancé moi-même, deux fois : `nice -n 10 node tools/tests/run.js t191` (94 s et 106 s, TMPDIR=/dev/shm, aucun fichier écrit sur disque, charge de la machine ~3-5 à cause du batch FLUX) :

| Relance | zebraStop (seuil 120) | zebraExit (informatif) | autres FAIL |
|---|---|---|---|
| 1 | **218 : FAIL** | 430 | déterminisme 90/100 |
| 2 | **124 : FAIL** | 574 | parvis moitié droite 0,00 piéton (1re : 2,00) |

Producteur : 43 à 76. Mes 2 relances : 218 et 124. Le test est donc bruité d'un facteur ≥ 4 d'une exécution à l'autre, et d'autres contrôles clignotent aussi (déterminisme, parvis). [Hypothèse] la simulation dépend du cadencement réel (charge machine) ; je ne l'ai pas vérifié dans le code de `tick`.

**Mon avis : le seuil de 120 n'est pas raisonnable, il masque un défaut.**
1. Libellé et seuil se contredisent : le test s'appelle « aucune voiture arrêtée plus de 1,5 s sur les bandes » mais tolère 120. Chaque relevé = 0,25 s ; 120 relevés = 30 s·voiture cumulées sur 120 s de jeu, soit plusieurs arrêts complets de feux au rouge sur les bandes. Ce n'est pas « aucune ».
2. Le chiffre a été choisi par rapport à une mesure (43-76 × ~1,6), pas par principe. Il est à l'intérieur de la bande de bruit (43-218), donc ni protecteur ni informatif : il passe ou échoue au hasard de la machine.
3. Mes captures confirment le défaut visuellement (D-A) : 3 voitures de 3 carrefours différents sont à ≤ 3 px ou sur les bandes.
4. Le test exclut déjà beaucoup : (a) `jn(...)` ignore les cases dont la case de départ est un carrefour (« carrefours contigus ») ; (b) `zebraExit` (file qui déborde sur le passage de SORTIE du carrefour précédent, 430-574 relevés, 2 à 5 fois plus que le compteur bloquant) est « informatif, non bloquant ». Le comptage réel de voitures sur des bandes est donc supérieur à celui qui est seuillé.
5. L'exemple répété dans les relevés montre la même voiture comptée plusieurs fois à `t = 0,5` : le métrique mesure du temps cumulé, pas des événements, ce qui gonfle un cas et en cache d'autres.

À faire à la place : compter des événements (voiture × arrêt > 1,5 s), seuil 0 pour la voiture de tête, borne explicite (par exemple ≤ 1 pour les files serrées), tirage déterministe (pas de dépendance au temps réel) et le retirer de la zone d'exclusion « carrefours contigus » ou le déclarer comme défaut connu.

## Points vérifiés et jugés bons (v5)

- Aucun piéton sur ou derrière le silo, aucun ouvrier à casque, aucun piéton dans l'emprise d'une voiture ([TEST] 0, [OEIL] OK).
- Pieds posés sur trottoir ou dalle, ombre courte vers le bas-droite pour piétons, voitures, bancs, arbres, mâts.
- Échelle : adulte ~28-33 px, voiture ~45 px, porte du magasin MODE ~23 px : cohérent.
- Teintes de peau variées (ébène, brun, beige), pas de couleur criarde (le jaune du sac et le rouge de la casquette sont de petits accents).
- Feux : têtes lisibles, phases variées (rouge/vert à des carrefours différents), mât devant les véhicules.
- Parkings : 22 cases pleines au maximum, remplissage 76 %, blanc 11,6 %, aucun clone voisin ([TEST] PASS).
- Pas de piéton sur la chaussée hors traversée sur les captures ; un piéton à la sortie du passage (638-671,838-872) marche naturellement.

## Corrections qui rapporteraient le plus (par ordre)

1. **D-A** : distance d'arrêt pour tous les rangs de la file + test d'événements déterministe. +0,3.
2. **D-B / D-H** : interdire les piétons dans l'emprise des bancs et la couronne des arbres. +0,2.
3. **D-C** : finition des véhicules blancs et du camion. +0,2.
4. **D-G** : densité autour de la caméra (zoom 100 %). +0,2.
5. **D-D / D-E** : anti-clone par silhouette et teinte. +0,1.

Estimation après 1 à 4 : ~7,7 / 10. Atteindre 8,5+ demande un rendu des véhicules au niveau des bâtiments (hors périmètre simple).
