# Journal du responsable Carte (100 × 100)

Domaine : la taille de la grille (`N`), la géographie (côte, baie, terres neuves), la sauvegarde `wse-city-v8` d'une ancienne partie 96 × 96, la place de l'aéroport.
Hors domaine : le contenu des bâtiments, l'économie, le dessin des navires et du port (inchangés).

## Demande de Rémy
« 100x100 go » ; « il y a rien comme port de plaisance » (sur sa partie ancienne) ; « c'est un bac à sable, on s'en fout » : en ancienne sauvegarde, on peut effacer
des décors ou des bâtiments PNJ qui gênent, jamais les bâtiments du joueur sauf nécessité absolue (alors remboursés). L'aéroport est dans le coin, point.

## Audit : ce qui dépend de N, ce qui est une coordonnée absolue
- **Dépend de N (rien à changer, tout suit `N`)** : `idx`, `inb`, toutes les boucles `N * N`, minicarte (`mmOff` N × N), vue satellite (`N / 2`), `zoomTo`,
  `macroZ`, `visibleRange`, `rvfSite` (`N - 9`), bords de `cityFocus`, `fdmMap`, champs de valeur du sol, champ de desserte, trafic, couches (`LYR`).
- **Rendu dépendant de N, corrigé** : `SEA.EXT` (mer prolongée en décor) passe de 16 à `112 - N` : la mer s'arrête toujours à x = 112, les couloirs des navires
  (x 94,1 pétrolier, 97,05 escale, 102 / 106 transit, 110,2 plaisance) ne bougent pas ; les colonnes 96 à 99 sont désormais de la mer de la grille (même texture
  d'eau profonde, `gtWaterTex` par distance à la côte). Minicarte : canevas 200 × 200 (2 px par case, au lieu de 192 pour 96).
- **Bornes codées en dur corrigées** : route du sud `RURAL_ROADS [30, 49, 30, 95]` → `N - 1` (elle va au bord de la carte) ; `CITY_MAXB` (blocs 0 à 14) →
  `floor((N - 1) / GRID)` = 16, et un bloc du bord est rogné au bord de la carte au lieu d'être refusé (`cityBlockState`) : la ville peut couvrir les rangées 96 à 99.
- **Coordonnées absolues, gardées telles quelles** (c'est la géographie, pas la taille) : ville `CITY0` 12-48, grand mall 26-35, `PORT` 66-84 × 54-84, côte
  `coastX0` ≈ 88, baie `BAY_X` (lignes 17-23), `BAY_ROADS`, `TOWN_MAR` 79-81, front de mer `FDM_*`, quais et portiques `PY_*`/`PQ` (x 84-97), terminal pétrolier
  `OIL` (x 92,5-94,45, y 87,7-89,3), `START` (74, 63), gisements et forêts fixes (`DEP_SITES`, `DEP_NEW`, disques), `MONU`, `AIR_AT` (repli de l'aéroport).
- Autres 96 du code : `CITY_FTOP = 96` (étages), `Math.min(96, …)` (étages des tours), tailles CSS ou SVG : sans rapport avec la carte.

## Où va la terre utile
Les coordonnées des cases existantes ne bougent pas (une ancienne sauvegarde garde ses bâtiments à leurs coordonnées) : les cases ajoutées sont donc les colonnes
x 96-99 et les rangées y 96-99. La côte est reste à x ≈ 88 (le port, ses quais, le terminal et les couloirs des navires en dépendent) : les colonnes 96-99 sont de
la mer. Les rangées 96-99 (x 0 à ≈ 88) sont **320 cases de campagne** au sud-ouest, desservies par la route du sud prolongée jusqu'au bord ; la ville peut s'y
étendre par blocs (bloc 16 rogné : avenue en 96, lots 97-99) et s'y densifier. Nouvelle partie : mêmes gisements fixes, quelques disques débordent sur les
rangées neuves, le reste est libre.

## Migration d'une sauvegarde 96 × 96 (`mig96`, appelée par `load` quand `d.g.length === 96 × 96`)
Ré-indexation `i → (i / 96 | 0) × 100 + i % 96` de toutes les structures indexées par case : grille `g` (et le lien `ai` des cases d'emprise), gisements `dep`,
parcelles peintes `npcFarm`, terrains achetés `pland` et `plv`, zonage `pzn`, terrains créés `pzm`, lots réservés de la ville `cg.hold`, promoteur `pro.bl`,
`pro.zg`, `pro.mine`, pôle nautique `fdmP` (clés numériques), commandes de navires `nav.ord` (chantier `y`, marina `mr`). Tout ce qui est en (x, y) ne bouge pas
(ville `cty`, `built`, `npcMods`, `npcGrow`, `nown`, fermes des rivaux `rvb`, usines des rivaux, promoteur `hold`, `terr`, `ops`, référencements `bsh`, blocs `cext`).
Clé `wse-city-v8` inchangée ; un seul champ ajouté, facultatif : `airR` (route d'accès de l'aéroport). Après le premier enregistrement, la partie est une
sauvegarde 100 × 100 ordinaire (pas de seconde migration).

## Baie de plaisance pour les anciennes parties (`bayOpen`)
`BAY.on = 1` pour toutes les parties (avant : seulement si la sauvegarde avait `bay`). Ancienne partie sans baie : à l'ouverture,
- cases d'eau (rive reculée jusqu'à `BAY_X`, 41 cases) et port municipal (79-81, 23) : gisements (forêt, hévéas…) et champs peints effacés ; fermes des rivaux et
  immeubles de la ville jamais reposés dans l'eau (`rvbLoad`, `ctyLoad`) ; **un bâtiment du joueur dans l'eau est retiré et remboursé** (investissement total +
  terrain payé), une route du joueur noyée aussi (coût de la route) ; le bilan est écrit au journal au démarrage (« Carte agrandie… baie ouverte… remboursé »).
- chemin d'accès (72, 23-27 et 73-78, 23) : gisements effacés, route PNJ posée ; un bâtiment du joueur sur le chemin reste en place.
- le front de mer de luxe (`fdmV`) reste réservé aux parties qui l'ont (hors demande).
- Fixture d'avant la baie : le logement du joueur posé en (79, 19) est remboursé 77 140 $ (avec ses 5 cases de route), les 31 autres bâtiments restent.

## Aéroport dans l'angle (`airCornerSpot`, `airRoadPath`, `airEnsure`)
> Mis à jour depuis : aéroport collé à l'angle (0, 0), une seule route (façade en vraies routes du bord de la carte, sortie de carte) : voir `aeroport_angle.md`.
- Coin le plus extrême : emprise 6 × 4 avec une case d'herbe de marge, `x + y` minimal dans x ≤ 24, y ≤ 11 (la ville commence à 12) : **(1, 1)** sur une nouvelle
  partie (avant : (10, 7), car la route devait filer tout droit vers l'est et butait sur les gisements).
- Route d'accès : plus court chemin (BFS) depuis la case à l'est du bas de l'aérogare (bout de la voie de dépose) jusqu'à une route existante, à travers la
  campagne libre ; bois et champs non exploités effacés sous la route et l'emprise ; jamais un bâtiment du joueur, une ferme rivale, un champ peint d'un
  exploitant, un gisement minier. La route est sauvegardée (`airR`) et reposée à l'identique au chargement (avant, la route PNJ était recalculée : une extension
  de la ville sur son chemin la faisait changer à l'aller-retour).
- Ancienne partie : l'aéroport (au sud, ou en (10, 7)) est déplacé dans l'angle ; il ne bouge que vers un coin plus proche de l'angle (jamais d'aller-retour).
  Si le coin entier est occupé par le joueur, il reste où il est (repli : l'ancien placement au sud pour une partie sans aéroport).

## Tests
- `tools/tests/t131_carte_100.js` (nouveau) : fixtures `save_v8_96_ancienne.json` (build d'avant la baie, `bbffddf^`, partie avancée : 31 bâtiments, 50 M$, jour 220,
  aéroport au sud) et `save_v8_96_baie.json` (build 96 × 96 d'avant cette passe : baie, front de mer, aéroport (10, 7)), générées par
  `tools/tests/fixtures/gen_save_96.js`. Vérifie : même jour, trésorerie (+ remboursement exact), rivaux identiques, bâtiments aux mêmes coordonnées, baie,
  port municipal et chemin, aéroport d'angle relié, terres neuves et mer, 30 jours sans NaN, réenregistrement 100 × 100, rechargement identique ; nouvelle partie
  (ville, quais, zone portuaire, 400 cases de mer de grille à l'est, baie, aéroport (1, 1), minicarte 200 × 200), 0 erreur de page. Captures : `WSE_SHOTS=dossier`.
- Adaptés : `t05` (`W_N = 100`), `t30` (gisements de la fixture ré-indexés ; ceux que la baie et l'aéroport recouvrent sont exclus de « strictement inchangés »).
  `t124` : une ancienne sauvegarde sans `bay` se recharge désormais AVEC la baie et le port municipal (avant : côte d'origine).
- Passés sur la version finale : t01 t05 t30 t34 t44 t53 t58 t95 t96 t98 t99 t102 t111 t118 t119 t120 t122 t123 t124 t126 t129 t130 t131 (0 échec).
  t50 (3 échecs) et t06 (2 échecs) échouent à l'identique sur le build 96 d'avant cette passe (préexistants).

## Poids
Version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64`) : 16 496 930 octets (avant : 16 486 246 ; limite 16 777 216).

## Reste imparfait
- Les arbres de décor (`makeDecor`, tirés par `hash` de l'index de case) changent de place une fois sur une ancienne partie (l'index change avec N) ; la
  simulation qui tire `hash(i, …)` sur l'index de case suit aussi le nouvel index (déterministe, mais pas identique à la partie 96).
- Un bâtiment du joueur sur le chemin d'accès de la baie coupe ce chemin (on ne le retire pas) ; une route du joueur qui menait dans l'eau garde un bout en cul-de-sac.
- La ligne entre la mer de la grille et la mer prolongée reste visible en vue satellite (déjà le cas en 96, à x = 96 ; désormais à x = 100).
