# Aéroport dans l'angle, une seule route (responsable Aéroport)

Domaine : place de l'aéroport sur la carte 100 × 100, sa route (façade et accès), la circulation qui y passe (dépose, sortie de carte), le dessin de sa façade.

## Retour de Rémy

« L'aéroport, il aurait fallu le mettre vraiment dans l'ANGLE pour utiliser le moins d'espace possible. Et la route qui y amène, il faut qu'elle TRAVERSE
le terrain et qu'elle RESSORTE. […] qu'il n'y ait pas deux routes complètement incohérentes, qui se coupe d'un côté et reprend de l'autre dans le dessin de
l'aéroport. Il faut que tu la supprimes de l'ASSET de l'aéroport, cette route sur la gauche, et qu'elle continue dans le jeu, pour l'animation, en bas. »

Avant (`captures/aeroport_angle_avant.jpg`) : aéroport en (1, 1) avec une case d'herbe tout autour ; une « voie de dépose » peinte dans le dessin
(fond gris foncé, axe pointillé) le long de la face avant, avec ses taxis dessinés à part ; la vraie route du jeu partait de l'angle est de l'aéroport
(case (7, 4)) : la route peinte s'arrêtait net, la vraie reprenait ailleurs.

## Ce qui change

**Placement (`AIR_CORNER`, `airCornerSpot`).** Plus de marge : l'emprise 6 × 4 est collée à l'angle, (0, 0) sur une nouvelle partie (x + y minimal). La
piste longe le bord nord-est de la carte, la façade regarde la ville. Ancienne partie : l'aéroport (au sud, en (10, 7) ou en (1, 1) d'une version récente)
rejoint (0, 0) au chargement (il ne bouge que vers un coin plus proche de l'angle ; mêmes règles qu'avant : jamais un bâtiment du joueur, une ferme rivale,
un champ peint d'un exploitant, un gisement minier).

**Une seule route, vraie (`airFrontCells`, `airRoadPath`, `airRoadBuild`).**
- Route de façade : la rangée de cases devant la face avant (y + 4), du bord de la carte (x = 0) jusqu'à l'angle est, en VRAIES cases de route.
- Route d'accès : de la case qui prolonge la façade (x + 6, y + 4) jusqu'au réseau ; plus court chemin calculé par une carte de distances (BFS depuis toutes
  les routes) puis descente en gardant le cap tant qu'il rapproche du réseau : la façade se prolonge tout droit (7 cases), un seul virage, puis la route
  descend jusqu'à l'avenue de la ville (x = 12, y = 12). Bois et champs non exploités effacés dessous, comme avant.
- La route sort de la carte : la case de bord (0, 4) est dessinée comme une tuile droite (`roadMask` : voisine virtuelle hors carte, `airEdgeY`), plus de bout
  de cul-de-sac.
- Sauvegarde : la façade est reposée par la même règle à chaque chargement ; la route d'accès reste sauvegardée (`airR`, champ facultatif) et reposée à
  l'identique ; une route `airR` d'une version d'avant (départ en (x + 6, y + 3)) est recalculée. Clé `wse-city-v8` inchangée, aucun champ ajouté.

**Dessin (`drawAirport`, `airWalk`).** La voie de dépose peinte (fond `#41464e` et axe pointillé) est supprimée de l'asset. À sa place : trottoir de façade
clair (dalles, bordure côté route) qui rejoint le trottoir de la tuile de route ; entrée du parking (bateau) à l'est des places, de l'allée à la route
(places : 0,26 case, 8 par rangée, inchangées en nombre ; lampadaire déplacé hors de l'entrée). Rien d'embarqué en plus (dessin en primitives).

**Circulation sur la vraie route (`carAirRefresh`, `carAirPick`, `carAirIn`, `carNext`, `updateCars`, `drawCar`).**
- Sortie de carte : un véhicule qui arrive au bord par la route de l'aéroport continue tout droit sur une case virtuelle hors carte, passe le bord (dessin
  découpé au bord et fondu), sort de la circulation quelques secondes (figé, hors des files, hors des relevés `T.cars()`), puis rentre par la même route dans
  l'autre voie sous un autre modèle (taxi, camionnette-navette ou voiture du parc). Plus aucun demi-tour en cul-de-sac sur cette route.
- Dépose : à intervalles irréguliers (hash), au plus 3 voitures de la ville à la fois partent pour l'aéroport (les plus proches parmi quelques-unes, guidage
  par la distance le long des routes) ; hors de la vue, 60 % deviennent des taxis (jamais plus longs que la voiture remplacée). Elles s'arrêtent DANS LEUR
  VOIE, le long du trottoir, devant les portes de l'aérogare (avant la ligne d'arrêt : l'autre voie reste libre, la file se forme derrière), 4 à 9 s, le temps
  que 1 à 3 voyageurs descendent avec leur valise et entrent dans l'aérogare (`airCurb`, dessiné avec l'aéroport), puis repartent tout droit et sortent de la carte.
- Orientation : toujours la tangente de la marche (dessin d'origine de la circulation), jamais de marche arrière, jamais deux véhicules dans la même voie au
  même endroit (files de la circulation : `carGapOf`).
- Déterminisme : choix et durées tirés de `hash` ; état remis à zéro avec la circulation (`spawnCars`) ; rien ne touche la simulation.

## Contrôles

Captures Playwright (deviceScaleFactor 2) : `captures/aeroport_angle_nouvelle_partie.jpg` (route continue du bord de la carte au réseau),
`captures/aeroport_angle_depose.jpg` (voiture arrêtée devant l'aérogare, voyageurs), `captures/aeroport_angle_ancienne_partie.jpg` (fixture
`save_v8_96_ancienne.json` déplacée dans l'angle : taxi à l'arrêt, voiture en file derrière, véhicules dans les deux voies).

Tests :
- `t136_aeroport_angle.js` (nouveau, 14 contrôles) : (0, 0) ; façade en vraies routes du bord à l'angle est, aucune route dans l'emprise ; tout droit ≥ 3 cases
  puis réseau relié au mall ; sortie (0, 4) dessinée comme une tuile droite ; `airR` depuis (6, 4) ; pixels : trottoir clair là où était la chaussée
  peinte, chaussée sombre sur la vraie route ; 300 s de circulation : ≥ 3 déposes toutes dans la bonne voie cap NW et immobiles pendant l'arrêt, ≤ 3 à la
  fois, ≥ 3 sorties et entrées, 0 demi-tour au bord, 0 chevauchement ; ancienne partie : (0, 0), façade, réseau, sortie, même jour, rechargement identique.
- Adaptés : `t131` (angle (0, 0), route lue depuis (x + 6, y + 4) ; rechargement : marque de fixture en localStorage, nouvel onglet, un jour a pu passer —
  le contrôle « rechargée telle quelle » restait intermittent, y compris sur le build d'avant, environ 1 fois sur 5) ; `tools/audit_orientation.js` (t121) :
  les images de l'aéroport font avancer la circulation et relèvent les véhicules de la route de façade (« aéroport : voie de dépose »).

## Reste imparfait
- Les voyageurs sont de petites silhouettes (même dessin qu'avant).
- La route du nord (x = 30) finit toujours au bord de la carte en cul-de-sac (demi-tour) : hors du périmètre de l'aéroport.
- Si le coin est entièrement pris par le joueur (repli au sud), pas de route de façade ni de sortie de carte : l'ancien comportement s'applique.
