# Audit visuel indépendant n° 4 : « ville vivante » v4 (?vie=1)

Auditeur : second agent, n'ayant rien produit ici. Aucun fichier du jeu modifié, rien poussé, aucun commit, aucun build. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », à 100 % et 300 %.

Images lues en entier puis recadrées (PIL, ×3 à ×14) : `assets/_apercus/ville_vivante/avant_v4.png`, `apres_v4.png` (1280x900, vue large), `apres_zoom100_v4.png` (1280x800), `apres_zoom_pompiers_v4.png` (1280x900). Coordonnées en pixels de `apres_v4.png` (« plan ») sauf mention « zoom100 » ou « pomp. » (= `apres_zoom_pompiers_v4.png`). Étiquettes : [MESURE] = calculé, [OEIL] = jugement sur crop.

Limites honnêtes : captures fixes. Je ne juge ni le mouvement, ni les cycles de feux, ni les fondus d'apparition. Je n'ai pas de capture réellement à 300 % : « zoom100 » est le plus gros agrandissement fourni, et mes crops ×10-×14 ne valent pas un rendu natif à 300 % (les sprites y sont flous par construction). Le silo de parking (voitures sur le toit et dans les étages) est identique dans `avant_v4.png` : c'est du décor de base, pas de la « vie », et je ne le note pas comme défaut de la vie.

## Verdict : RETOUCHER ; note globale 6,8 / 10 (v1 5,0 ; v2 6,5 ; v3 7,0)

Je ne confirme donc pas la note de 7,0 de la v3 : plusieurs défauts de la v3 sont corrigés, mais cette série de captures expose des défauts qui ne l'étaient pas (mât de feu coupé par le camion, clones plus nombreux qu'annoncé, voitures qui se chevauchent). Appliqué strictement, le § 5 du protocole (3 majeurs, voir plus bas) donnerait « REFUSÉ » pour un statut livrable. Pour « montrer comme candidat à Rémy » : pas encore, un cran de retouche d'abord (deux ou trois correctifs ciblés, tous côté simulation/placement, aucun ne demande de régénérer des images).

| Axe | v3 | v4 | Commentaire |
|---|---|---|---|
| Piétons | 7,0 | **6,5** | Plus propres (pas de fantôme, pieds posés, ombres courtes cohérentes, plus d'ouvriers casqués, plus de piéton sur le toit du silo, plaza mieux peuplée). Mais clones très visibles : le même homme blond en costume marine 3 fois dans le plan + 1 fois assis au zoom100, 3 autres doublons. ~19 piétons au plan, seulement ~11 silhouettes distinctes. Densité faible à 100 % (4 piétons sur l'écran zoom100). |
| Voitures garées | 7,0 | **6,5** | Il y a enfin des places libres, plus de voisines de même couleur. Mais 5 lots sur 6 contiennent encore des voitures qui se chevauchent ou débordent de leur emplacement ; deux fourgons/pickups blancs lisent comme des dalles blanches ; rendu « jouet low-poly » face aux façades. |
| Circulation | 6,0 | **5,5** | Environ 11 véhicules mobiles sur toute la vue large : des tronçons entiers sont vides (route nord-est (880-1280,0-330), rue (700-1000,300-380)). Sens de circulation corrects (circulation à droite respectée, vérifié sur 2 paires), mais un camion de pompiers dont l'ordre de profondeur est faux, un taxi sur le passage piéton. |
| Mobilier | 6,5 | **6,5** | Bancs désormais accolés à un arbre, un lampadaire ou un mur, un banc occupé au zoom100, poubelles plus collées aux mâts, feux avec phases variées. Mais l'erreur de profondeur du mât (Z2) et les arbres « brocoli » en ballon de baudruche (décor de base) jurent avec les piétons réalistes. |
| Cohérence d'ensemble | 7,0 | **6,8** | Une seule direction d'ombre pour piétons, voitures, mobilier. Mais trois styles qui cohabitent : bâtiments texturés, piétons photoréalistes, voitures et arbres aplats low-poly. À 100 % les voitures restent le maillon faible. |
| **Global** | **7,0** | **6,8** | Progrès réel sur la place et sur les défauts bruyants de la v3, mais pas encore le niveau « AAA ». |

## Peut-on le montrer ?

Pas comme « candidat » sans réserve. Si Rémy doit voir quelque chose : la vue large est présentable, le zoom100 sur le silo est correct (banc occupé, voiture verte, arbre). La capture « pompiers » est celle qui trahit le système (mât coupé par le camion). À corriger avant de montrer : Z2 (profondeur), clones, voitures qui se chevauchent. Ce sont trois correctifs de code simples ; avec eux je vois 7,5.

## Vérification, défaut par défaut, de l'audit n° 3

| Défaut v3 | État v4 | Preuve |
|---|---|---|
| **Z3** piéton dépassant du toit du silo | **CORRIGÉ**. Aucun piéton sur ou derrière le silo. La zone (430-520,670-730) ne contient que le lampadaire (472-482,690-725). Le piéton le plus proche (381,632) est sur le trottoir devant le mât de feu, à 25 px du silo, entier. Le piéton en blouse blanche (562,884), au pied du mur sud du silo, est entier et ombré. | [OEIL] crops ×12 |
| **Z5** moitié droite de la place vide | **PARTIELLEMENT / en grande partie corrigé**. 7 piétons dans la place basse (540-1000,700-900) dont un enfant (736,797) et deux marcheurs (677,748), (878,820). [MESURE] densité de pixels modifiés dans le rectangle de la v3 (700,590,1000,800) : 0,04 % (v3 : 0,31 %), car ce rectangle est surtout occupé par le bloc Boulangerie, mais la place libre (550-1000,740-900) est désormais vivante. En revanche l'espace dallé au zoom100 (640-1280,0-250) est quasi vide (2 piétons sur ~800 000 px²). | [MESURE] + [OEIL] |
| Clones de piétons | **NON CORRIGÉ, aggravé** : voir D2. | [OEIL] montage ×5 |
| Parkings pleins à 100 % | **PARTIEL**. Places libres visibles dans le lot haut-gauche (150-260,5-66) et haut-droit (1000-1280,170-290). Mais voitures qui se touchent ou se recouvrent dans les lots (voir D3). | [OEIL] |
| Voitures collées pare-chocs contre pare-chocs | **NON CORRIGÉ** : D3. | [OEIL] |
| Ouvriers casqués sur place civile | **CORRIGÉ**. Aucun ouvrier à casque ni gilet orange sur les 4 captures. | [OEIL] |
| Bancs isolés au milieu de dalles vides | **CORRIGÉ**. Les 5 bancs du plan sont tous accolés : (410,540) arbre+piéton, (10,543) lampadaire, (582,855) arbre, (1038,852) arbre+poubelle, (846,700) mur de la Boulangerie. Banc occupé au zoom100 (735-800,325-395). | [OEIL] |
| Poubelle collée à un mât | **CORRIGÉ**. Les poubelles vues ((525,597), (686,320 zoom100), (938,275 pomp.)) sont à ≥ 30 px d'un mât ; les deux au bord d'un mur sont à leur place. | [OEIL] |
| Arrêt de voiture au feu rouge sur le passage piéton | **PARTIEL**. Berline bleue au feu rouge (202-240,101-126 ; nez vers (240,121)) : arrêtée à ~12 px des premières bandes, acceptable. Mais le taxi jaune (735-778,403-430) a son arrière sur les bandes du passage (h2 ×6) pendant que le feu du carrefour est rouge ; à confirmer en mouvement. | [OEIL] |
| Z2 (v2) mât de feu coupé par le camion de pompiers | **NON CORRIGÉ** : D1. La capture « pompiers » existe de nouveau et prouve le défaut. | [OEIL] crop ×8 |
| N6 poubelle contre un mât | idem ci-dessus, corrigé. | |
| N8 voitures « low-poly » | **NON CORRIGÉ** (inchangé), voir D6. | |

[MESURE] Pixels modifiés avant/après (seuil 24/255) : vue entière **4,05 %** (4,02 % sans la minicarte), v3 3,84 % ; place gauche (0,430,560,680) 5,8 % ; place centre (450,580,1000,800) 0,57 % (v3 1,61 %, car le rectangle contient surtout le bloc Boulangerie et des dalles, la vie s'y trouve au sud). La densité globale atteint la cible (≥ 4 %), mais elle est très mal répartie : ~60 % des modifications sont des lots de voitures et la minicarte, les piétons ne pèsent que ~1 % de l'image.

## Registre des défauts (v4)

Gravité : critique = aberration visible à l'échelle du jeu ; majeur = visible sans zoom, dégrade nettement ; mineur = visible seulement au crop ou au zoom.

| # | gravité | position | description | origine | correction |
|---|---|---|---|---|---|
| D1 (Z2) | **majeur** | pomp. (615-630,325-410), camion (595-700,335-392) | Le mât de feu au coin sud-ouest du carrefour : sa base est à (621,408), donc plus proche de la caméra que le camion (dessous du camion ~y 392). Pourtant le camion le cache entre y 335 et 392, et le mât ne réapparaît qu'en dessous. Le mât devrait passer devant. Deux objets, un seul des deux s'affiche, et c'est le mauvais. Le même défaut avait été signalé en v2. | profondeur (z-ordre des véhicules longs vs mobilier) | Trier véhicule long par son pied avant (ou par l'arrière), ou dessiner tout mobilier vertical après les véhicules dont le pied est plus haut à l'écran. |
| D2 | **majeur** | clones : homme blond costume marine (381,632), (899,236), (691,785) ; assis au zoom100 (735-790,325-395) ; manteau marron (271,527) et (677,748) ; casquette rouge/pull gris/sac jaune (283,550) et (655,397) ; femme en haut vert (546,590) et (1068,863) | Dans le seul plan large, 4 doublons sur ~19 piétons, dont un triplé. L'homme blond (cheveux jaunes, col blanc) est reconnaissable à 3 endroits en une seconde. Seulement ~11 silhouettes distinctes. Dans `apres_zoom_pompiers_v4.png`, deux fois le même homme blond : (487,65) et (1072,613). | sprite composé | Banque d'au moins 24 silhouettes, ou recolorisation (veste, cheveux) par instance ; interdire le même sprite dans un rayon de 400 px. |
| D3 | **majeur** | lot (470-545,460-510) : fourgon gris, berline noire, pickup rouge ; lot (945-1040,215-270) : pickup bleu, fourgon argent, berline rouge ; lot (242-307,54-86) : monospace bleu + break noir ; lot (649-745,490-540) : break crème, pickup blanc, fourgon sombre | Dans 4 lots sur 6, deux ou trois voitures se recouvrent en partie (le break noir passe derrière le monospace bleu ; le pickup rouge colle au flanc du fourgon ; le pickup blanc masque le fourgon sombre). Plusieurs véhicules n'ont aucune place peinte sous eux ou chevauchent le trait (break noir (262-307,56-86), fourgon gris (471-525,460-506)). Ce n'est pas du « garé », c'est du placé. | placement | Une voiture par emplacement tracé et interdire les chevauchements de bbox (marge ≥ 2 px entre voitures). |
| D4 | mineur | taxi jaune (735-778,403-430) ; zoom100 berline verte (925-1050,310-385) | Le taxi a son arrière sur les bandes du passage pendant que le feu est rouge. La berline verte du zoom100 a son arrière sur la dernière bande. Au mieux une voiture qui franchit ; au pire un arrêt sur le passage piéton. | simulation | Distance d'arrêt = longueur de la voiture + 1 case avant le passage. |
| D5 | mineur | rue (641-717,450-483) : bleue + grise | Deux berlines en file, pare-chocs de l'une contre le coin de l'autre, quinconce : on dirait un accrochage. | simulation | Distance de sécurité ≥ 1/2 voiture. |
| D6 | mineur | ensemble des voitures (zoom100 (925-1050,310-385), (275-370,75-140)) | Rendu « jouet » : aplats, un seul reflet, roues à jantes plates, face à des façades fines et à des piétons texturés. Le pickup blanc (671-712,508-530) est une dalle blanche sans lisibilité. Les ombres des voitures du toit du silo sont des disques gris plats. | sprite composé | Texturer (pare-brise reflet, pare-chocs, ombre de contact) si on vise l'Anno. |
| D7 | mineur | circulation générale | ~11 véhicules mobiles sur 1280x900. Les rues nord-est (880-1280,0-330), centre (700-1000,300-380) et sud (560-860,860-900) sont vides. À 100 %, le zoom100 compte 3 véhicules sur la route. Un joueur de Cities: Skylines verrait une ville « calme », pas une ville en activité. | simulation | Doubler la densité (cible 20-25 véhicules à la vue large). |
| D8 | mineur | zoom100 piétons (1010,15) et (1250,180) ; plaza dallée (640-1280,0-250) | Seulement 4 piétons sur l'écran zoom100 ; une plaza entière de 800 000 px² avec 2 piétons. | simulation | Doubler la densité de piétons au zoom 100 %. |
| D9 | mineur | enfant (736,797) ; piéton planteur pomp. (609,124) | L'enfant n'a pas d'ombre lisible au zoom100 ; l'enfant du pompiers se tient au coin d'une jardinière, la tête dans le massif (il lit « dans » le planteur). Le piéton qui marche vers l'arbre (pomp. (1068-1080,594-630)) a la tête dans la frondaison. | placement | Garder 1 case de dégagement autour des plantations et des arbres. |
| D10 | mineur | banc occupé, zoom100 (735-790,325-395) | L'homme assis a les mains en peau (mains + avant-bras clairs) sur les genoux alors que les poignets sont foncés, bras trop longs, pas d'ombre propre (seulement l'ombre du banc). Lisible, mais « poupée ». | sprite composé | Poser une ombre de silhouette. |
| D11 | mineur (décor de base) | trottoir (557-640,577-618) ; place gauche (290-310,480-500) ; café (650,230) | Hors périmètre « vie », mais visibles en gros plan : trace d'ondulation sur les dalles (557-640,577-618), mobilier de terrasse du café réduit à des poteaux noirs sans parasol, arbres en « brocoli ». À signaler à l'équipe terrain. | décor | Hors périmètre. |

Compte final : 0 critique, 3 majeurs (D1, D2, D3), 8 mineurs. Selon le § 5 du protocole : REFUSÉ à 3 majeurs. Je recommande RETOUCHER plutôt que REFAIRE, car les trois sont des défauts de code (tri, banque de sprites, placement), pas des défauts de peinture.

## Points vérifiés et jugés bons (v4)

- **Z3 résolu** et plus de piéton « sur le toit » : aucune des ~19 silhouettes du plan n'est dans le polygone du silo.
- **Pas de piéton sur un véhicule, pas de lévitation** : tous les pieds posés sur trottoir ou dalle, avec une ombre grise courte vers le bas-droite.
- **Une seule direction d'ombre** pour piétons, voitures, bancs, arbres, mâts : cohérent avec les ombres de bâtiments.
- **Circulation à droite respectée** : au carrefour (735-830,380-470), le taxi qui descend vers le bas-gauche est dans la voie haute, la berline crème qui monte vers le haut-droit dans la voie basse ; les deux berlines bleue et grise en file dans la voie haute descendent bien.
- **Feux tricolores** : têtes à bonne échelle, lentille allumée avec halo, phases variées (rouge, vert, et un orange en plan (297,78)).
- **Banc occupé** : échelle, orientation, pieds au sol OK.
- **Échelle** : adulte ≈ 22-31 px, porte du magasin MODE ≈ 23 px, voiture ≈ 45 px de long ; cohérent.
- **Occultation du camion de pompiers par le toit du silo** : correcte (le toit est plus haut, il cache bien la route qui passe derrière).

## Corrections qui rapporteraient le plus (par ordre)

1. **D1** : z-ordre mât/camion. +0,2.
2. **D3** : une voiture par place peinte, pas de chevauchement. +0,3.
3. **D2** : banque de silhouettes plus large ou recolorisation, fenêtre anti-clones de 400 px. +0,3.
4. **D7/D8** : doubler la densité de véhicules (vue large) et de piétons (zoom 100 %). +0,3.
5. **D4/D5** : distances d'arrêt, distances de sécurité. +0,1.
6. **D6** : finition des voitures. +0,3 mais coûteux.

Estimation après 1 à 4 : ~7,6 / 10. Atteindre le niveau « AAA » (8,5+) demande D6 et un rendu de véhicules au niveau des bâtiments.
