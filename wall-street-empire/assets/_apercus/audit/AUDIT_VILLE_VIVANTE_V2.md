# Audit visuel indépendant n° 2 : « ville vivante » v2 (?vie=1)

Auditeur : second agent, n'ayant rien produit ici. Aucun fichier du jeu modifié, rien poussé, aucun build, aucun navigateur. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux que la v1 ».

Images lues en entier puis recadrées à 100 % et ×3 à ×12 (PIL) : `assets/_apercus/ville_vivante/avant_v2.png`, `apres_v2.png` (1280x900), `apres_zoom100_v2.png` (1280x800), comparées à `avant.png`, `apres.png`, `apres_zoom100.png` (v1). Étiquettes : [MESURE] = calculé (différence de pixels avant/après, comptages), [OEIL] = jugement sur crop, [CODE] = lecture de `game.template.html` (uniquement pour expliquer une cause, rien exécuté).

Limites honnêtes : trois captures fixes. Je ne juge PAS le mouvement (cycles de feux, files d'attente, fondus, croisements) : seul un défaut d'état figé est jugé. Je ne juge pas les bâtiments, seulement la vie posée dessus. Coordonnées en pixels de `apres_v2.png` sauf mention « zoom100 » (= `apres_zoom100_v2.png`).

## Verdict : RETOUCHER (légèrement) ; note globale 6,5 / 10 (v1 : 5,0)

| Axe | v1 | v2 | Commentaire |
|---|---|---|---|
| Global | 5,0 | **6,5** | Net progrès : la ville se lit « habitée » au plan large. Reste sous le seuil AAA d'environ 2 points. |
| Piétons | 5,5 | **6,5** | Plus de lévitation sur toit/façade, ombres présentes, silhouettes correctes ; mais 1 pied posé sur une voiture (zoom 100), clones 3-4 fois, une place encore vide. |
| Voitures garées | 4,5 | **7,0** | Vraie amélioration : places marquées, alignées sur les lignes, 8 gabarits, peu de blanc. Reste : voitures collées, quasi sans ombre portée, rendu « low-poly » plat face aux façades. |
| Mobilier (bancs, corbeilles, feux) | 3,5 | **6,0** | Feux crédibles (boîtier, visière, bonne échelle), 9 bancs et ~6 corbeilles avec ombre. Mobilier posé au milieu de dalles vides, sans usage. |
| Circulation | (V13 : absente) | **6,0** | Environ 8 voitures roulent sur l'asphalte au plan large (zéro en v1), camion de pompiers et voiture de police au zoom 100. Aucune file ni arrêt prouvable sur des vues fixes ; 1 voiture mord un trottoir. |

Selon le § 5 du protocole (≥ 1 critique = REFUSÉ) la v2 reste formellement refusée : il y a 1 défaut critique (Z1, visible seulement au zoom 100). Corrigeable en peu de travail ; je classe donc RETOUCHER, pas REFAIRE.

## Peut-on montrer cela à Rémy ?

- **Oui, comme étape intermédiaire annoncée comme telle**, au plan large : les 3 critiques de la v1 sont partis, l'image « raconte » enfin quelque chose (rues habitées, parkings marqués, feux crédibles).
- **Non, comme « niveau Anno / SimCity »** : au zoom 100 on voit en une seconde une femme debout sur le coffre d'une voiture (Z1), un mât de feu coupé par le camion de pompiers (Z2), trois piétons fondus en une masse noire sur une ombre opaque tandis que les fourgons voisins n'ont presque pas d'ombre (Z8, Z11). Et au plan large un quart de la grande place est toujours exactement aussi vide qu'avant (mesure : 0,0 % de pixels modifiés dans x=700-1000, y=590-800).
- Si on tient à zéro défaut visible avant montre : corriger Z1, Z2, Z3, Z4 d'abord (voir « Corrections »).

## Vérification, défaut par défaut, de l'audit n° 1

| Défaut v1 | État v2 | Preuve |
|---|---|---|
| V1, V2, V3 piétons collés à la façade / sur le toit (critiques) | **CORRIGÉS** à leurs trois positions (1114,558 ; 172,100 ; 1028,3-25) : rien, ni piéton ni fantôme. Sur ~20 piétons de la vue, 17 ont les pieds nets sur trottoir avec ombre. **Reste un cas résiduel** (Z3) | [OEIL] crops ×8 de chaque piéton ; [CODE] `vieOcc` interdit le pied caché mais exempte `rc.k === 'park'` (parking-silo) : c'est la cause de Z3 |
| V4-V8 voitures sur semis, hors emplacement, qui se touchent | **Largement corrigés** : lots à lignes blanches nettes (aucun flou, trait ~1 px au plan large, net au zoom 100), voitures parallèles aux séparatrices, nez vers la chaussée, jamais sur le soubassement d'un immeuble. Restent : voitures serrées pare-chocs contre pare-chocs (Z10), un lot où l'une est désaxée (Z14) | [OEIL] crops ×6-×7 de 6 lots |
| V9 clones de voitures (7 blancs, 2 gabarits) | **CORRIGÉ** : 8 gabarits visibles (berline, break, pick-up, fourgon, camionnette, SUV noir, police, pompiers), blanc ≈ 4 sur ~40 | [OEIL] comptage sur les 3 captures |
| V10 piétons jumeaux côte à côte | **Corrigé au zoom 100** (enfant au cartable, femme en vert, manteau brun, trio différencié). **Persiste au plan large** (Z4) : 2 silhouettes reviennent 3 à 4 fois | [OEIL] planche de 8 crops ×8 |
| V11 têtes de feux démesurées | **CORRIGÉ** : boîtier épais à visières, lentille allumée avec halo, ~1,2 m pour un piéton de 1,75 m au zoom 100 (rapport réaliste) | [OEIL] crop ×6 zoom100 (660,300) |
| V12 grande place vide | **PARTIEL** : 4 bancs, 1 corbeille, 7 piétons ajoutés, mais tous au bord. Zone droite x=700-1000, y=590-800 : 0,0 % de différence avant/après | [MESURE] différence de pixels : place entière 0,15 % → 1,35 % ; moitié droite 0,0 % → 0,0 % (Z5) |
| V13 aucune voiture en circulation | **PARTIEL** : environ 8 voitures sur asphalte au plan large (rouge 630,503 ; argentée 245,620 ; verte 215,120 ; grise 630,297 ; grise 1087,785 ; gris foncé 845,886 ; etc.) ; au zoom 100 : pompiers, police, berline bleue. Réaction aux feux non démontrable sur vue fixe | [OEIL] |
| V14 sprites plus mous que le décor | **NON CORRIGÉ**, et plus gênant avec les nouveaux gabarits : les fourgons gris sont des boîtes lisses à reflets plats (Z9) | [OEIL] crop ×6 zoom100 |
| V15 pas d'ombre sous les piétons au zoom 100 | **CORRIGÉ**, mais maintenant disproportionnée (Z8) | [OEIL] |
| V16 ombre de voiture en ellipse plate | **Ellipse supprimée**, mais les voitures n'ont presque plus d'ombre portée (Z8) | [OEIL] |
| V17 deux directions d'ombre | **Sprites, mobilier, arbres, piétons, mâts de feux : tous vers la droite/bas-droite** (cohérent). Les ombres de bâtiments cuites dans le terrain restent des dégradés violets mous sans direction nette : je ne retrouve pas de contradiction franche, mais deux « régimes » (dur/long vs mou) | [OEIL] crops ×3 sur 6 emplacements |
| V18 mobilier quasi absent | **Amélioré** : 9 bancs (dont 4 sur la place), ~6 corbeilles. Usage nul, voir Z13 | [OEIL] |

## Registre des défauts nouveaux ou persistants (v2)

Gravité selon le protocole : critique = lévitation d'un humain ; majeur = visible sans zoom et dégrade nettement ; mineur = visible seulement en zoom.

| # | gravité | position | description | origine | correction |
|---|---|---|---|---|---|
| Z1 | **critique** (zoom 100) | zoom100 (648,365,672,435) ; voiture bleue (575,415,680,487) | Piétonne en tee-shirt vert au coin du trottoir : ses chaussures (650-667, 426-433) sont peintes SUR le coffre de la berline bleue qui coupe le coin du carrefour. Elle semble debout sur la voiture. | sprite composé / tri de profondeur piéton-voiture | À l'attente de passage : l'arrêter plus en retrait du bord (≥ 1,2 case du bord de chaussée), ou refuser son tracé quand une voiture occupe la case voisine ; trier le piéton avant la voiture dont l'emprise le recouvre. |
| Z2 | majeur (zoom 100) | zoom100 (280,287,468,428) ; mât (285,354,294,424) | Le mât de feu devant le camion de pompiers est coupé : le haut est caché par la caisse du camion, il ne reste qu'un tronçon qui sort du dessous de la carrosserie, sans tête de feu. Camion trié au-dessus d'un objet plus proche de la caméra. | tri de profondeur véhicule-mobilier | Trier par ligne de sol du pied du mât (même règle que pour les piétons) ; les véhicules longs (pompiers, fourgons) ont besoin d'une clé de tri sur leur arrière. |
| Z3 | majeur | (437,681,450,696) | Tête et épaules d'une personne qui dépassent du bord de toit du parking-silo : jambes cachées par la toiture, elle se lit « debout sur le toit, derrière le bord » (même famille que V2). | sprite composé / règle d'occultation | `vieOcc` exempte `rc.k === 'park'` ([CODE] ~l. 22983). Retirer l'exemption, ou masquer tout piéton dont le pied passe derrière le silo. |
| Z4 | majeur | Marcheur bleu marine cheveux blonds ×4 : (242,590), (340,610), (352,590), (597,773). Femme tee-shirt vert ×3 : (1081,227), (560,752), (769,863) | Mêmes silhouettes, même veste, même démarche, dans le même quartier de l'écran : 7 piétons sur ~20 sont des clones. Visible dès le plan large quand on regarde le groupe (242,590) / (340,610) / (352,590) : trois jumeaux en 110 px. La v2 annonce 11 silhouettes ×5 teintes ; le tirage observé ne les montre pas. | sprite composé | Tirage sans remise dans une fenêtre de 200 px ; vérifier que les 11 silhouettes sont toutes réellement tirées. |
| Z5 | majeur | place droite (700,590,1000,800) ; place centre (450,580,1000,800) | Aucun piéton, aucun objet dans plus de 60 000 px² ; les piétons restent sur le liséré du trottoir, personne ne traverse la place, personne assis sur un banc, aucun client à la terrasse du café (350-430,420-450). La place ne « sert » à rien. | simulation | Faire traverser la place (trajets trottoir vers porte de bâtiment), occuper des bancs, clients aux terrasses. |
| Z6 | mineur | (845,886) ; voitures de rue | Voiture gris foncé qui empiète du pare-chocs sur la bordure d'angle, collée à un piéton à l'arrêt (820,877). Circulation : ~8 voitures sur asphalte au plan large, ni file ni arrêt prouvable sur des vues fixes. | simulation | Voir contrôle dynamique (non faisable en vue fixe). |
| Z7 | mineur | (355,640,366,662) | Piéton « fantôme » semi-transparent (veste orange, jambes grisées) sur le passage piéton : capturé en plein fondu. Fondu d'entrée 0,4 s et de sortie 0,25 s, en plein trottoir et en plein champ de vision : l'apparition est visible. | simulation | Apparition/disparition uniquement hors écran ou à une porte (`vieTryLot` fait déjà « entrer » par fondu 0,25 s contre la façade ; à rallonger ou à masquer derrière le montant de porte). |
| Z8 | mineur | zoom100 : ombre du trio (1090,640,1190,670) vs fourgons (1105,485,1280,637) | Ombres incohérentes : celle des piétons est longue, noire, opaque (≈ 1,2 fois leur hauteur), celle des fourgons et des voitures est presque inexistante (≈ 0,1 fois leur hauteur). Au plan large, aucune des voitures n'a d'ombre portée lisible vers la droite, alors que piétons, bancs et corbeilles en ont. | sprite composé | Ombre des véhicules par le même gabarit que celui des piétons et des bancs (+0,1143 case par mètre) ; adoucir celle des piétons (opacité 0,45). |
| Z9 | mineur | zoom100 (1105,485,1280,637) | Deux fourgons gris de même teinte, l'un derrière l'autre, fusionnent en une masse grise sans détail (lisse, reflets plats, feux roses). Rendu « boîte », beaucoup moins fin que les façades à côté (briques, menuiseries) : écart de style nettement plus voyant que dans la v1. | sprite composé | Texturer davantage (jantes, pare-chocs, vitrages, saleté) ; ne pas mettre deux gabarits gris voisins. |
| Z10 | mineur | lot haut gauche (155,5,260,66) ; (709,262,780,312) ; lot (150-250,15-60) | 4 voitures collées sans espace de portière, deux rouges côte à côte (pick-up 198-247,22-53 ; berline 220-258,38-65), croupes qui se recouvrent. Tous les lots se remplissent par une extrémité (voitures à gauche, places vides à droite) : ça se lit « rempli par un script ». | placement | Tirage d'occupation aléatoire par place (65-85 %), pas de voisines de même couleur. |
| Z11 | mineur | zoom100 (1087,592,1132,657) | Trio de piétons qui se chevauchent (3 corps imbriqués, silhouette confuse) sur une seule ombre noire opaque. | sprite composé | Écart minimal entre compagnons de groupe (≥ 12 px) ; 2 plutôt que 3. |
| Z12 | mineur | (362,630,378,655) | Un piéton passe devant une tête de feu : sa tête jaune-vert se confond avec la lentille verte du feu derrière lui (lecture « feu sur la tête »). | tri / sprite | Mineur ; éviter de placer l'attente à l'axe du feu. |
| Z13 | mineur | bancs isolés (373,530), (627,742), (445,665), (140,487) ; corbeille (574,631) | Bancs et corbeille posés en plein milieu de dalles vides, sans lien avec un chemin, un arbre ou une façade, tous orientés pareil. Pas flottants (ombre de contact correcte), mais incohérents : un banc sans personne ni usage, une corbeille loin de tout. | placement | Les aligner le long des cheminements et des arbres. |
| Z14 | mineur | (1164,264,1203,287) | Berline bleue dont l'axe est tourné d'environ 10-15 degrés par rapport aux séparatrices de sa place. | placement | Même lacet pour toutes les voitures d'un lot. |

[MESURE] Densité : pixels modifiés avant/après sur toute la vue 1,89 % (v1) puis 3,16 % (v2) ; la grille AAA (§ F1) vise ≥ 4 % mais en mouvement : sur image fixe c'est indicatif seulement. ~20 piétons, ~40 voitures garées, ~8 voitures sur asphalte, 9 bancs, ~6 corbeilles pour 1,15 Mpx.

## Points vérifiés et jugés bons (v2)

- **Piétons au sol** : pieds visibles, ombre, aucun pied dans un mur ni au-dessus d'une façade, sauf Z1 et Z3. Style des sprites cohérent avec les bâtiments.
- **Une seule direction d'ombre** pour tout ce qui est dessiné par la vie (mobilier, piétons, feux, arbres) : vers la droite et un peu vers le bas. 
- **Têtes de feux** : échelle, boîtier, lentille allumée.
- **Marquages de places** : lignes blanches nettes, séparatrices alignées avec les voitures sur 5 lots sur 6 ; pas de marquage flou.
- **Voitures** : 8 gabarits, couleurs variées, blanc modéré, aucune sur trottoir large hors des lots.
- **Mobilier** : bancs, corbeilles et bornes de feux ont des ombres de contact correctes (aucun objet flottant).

## Corrections qui rapporteraient le plus (par ordre)

1. **Z1 et Z2 (critique + tri de profondeur)** : piéton en retrait du bord, tri par ligne de sol du pied pour les mâts et les piétons contre les véhicules. +0,3.
2. **Z3** (retirer l'exemption silo de `vieOcc`) et **Z4** (tirage sans remise, 11 silhouettes réellement tirées). +0,3.
3. **Z8, Z9** : ombres des véhicules comme celles des piétons (et piétons un peu plus doux), voitures plus détaillées. +0,4.
4. **Z5, Z13** : faire traverser les places, occuper bancs et terrasses, aligner le mobilier. +0,5 : c'est l'écart entre « décor » et « SimCity ».
5. **Z7, Z10, Z11, Z14** : apparitions sans fondu visible, occupation de lots aléatoire, groupes espacés. +0,3.

Estimation après ces cinq lots : 7,5 à 8. Pas encore Anno 1800 (aucun métier lisible, aucune animation de bâtiment, aucune cargaison), mais crédible face à SimCity 2013 pour un jeu de gestion, à condition de re-contrôler le mouvement (files aux feux, fondus) sur une vidéo ou une séquence d'images, ce que cet audit sur vues fixes ne peut pas prouver.
