# Journal du responsable Abords du Mall central

Domaine : ce qu'on voit AUTOUR du Mall central sur la carte : esplanade et foule, petit marché et terrasse, arbres, tour de parking, voirie des quatre côtés.
Hors domaine : le bâtiment « Guggenheim » et son enseigne (inchangés), l'intérieur du hall (`journal/mall.md`), les sprites et la conduite des voitures (`vvCar`, `drawCar` : agent Véhicules), le port.

## Retour de Rémy (point de départ)
« Un centre commercial, et je vois que des OUVRIERS qui entrent et sortent. […] Là où tu as mis des PARASOLS et un petit MARCHÉ, améliorer le rendu en HD, ne pas laisser des VOITURES en plein milieu, et si tu mets des ARBRES, les mettre de manière COHÉRENTE. Sur le PARKING, une voiture avec DEUX BOUTS, à la perpendiculaire, et le panneau P : sur la TRANCHE, pas au milieu d'une place. À GAUCHE du mall, DEUX ROUTES CÔTE À CÔTE avec des carrés de carrefour qui n'ont aucun sens. FLUIDIFIER. »

## Diagnostic (captures « avant », `docs/journal/captures/abords_avant_*.jpg`)
- **Foule** : les passants utilisaient `poses/ouvrier_{h,f}{1,2,3}_{marche,debout}` : les seuls personnages HD livrés étaient des ouvriers (casque, gilet jaune / orange fluo). Une seule vue de face, retournée en miroir : de profil ou à reculons en s'éloignant (l'audit d'orientation comptait 2 605 pas « en crabe » sur 3 509).
- **Marché** : 60 cases tirées au hasard (`hash`) entre étal, parasol, scooter, « tuk-tuk » ; toiles rouge / jaune / bleu / violet vifs, marchandises néon (`MB_NEON`), scooters néon, fanions multicolores ; les « tuk-tuk » avaient été remplacés en passe 99 par de **vraies voitures HD garées au milieu du marché**. Arbres : un arbre sur trois cases de bord, au hasard, dans des bacs gris.
- **Parking** : le panneau P était posé sur le toit à (u1 − 0,3 ; v1 − 0,3), dans la rangée de places de devant. Les voitures des niveaux, vues de face (axe perpendiculaire à la façade) dans des ouvertures de 13 px, étaient plus hautes que l'ouverture : la découpe (`clip`) n'en laissait voir que le nez et un morceau d'aile, deux bouts à angle droit. La face droite de la tour était à 0,35 case de l'avenue : une voiture de la ville sur l'avenue (dessinée avant les bâtiments) était coupée par l'arête de la tour.
- **Voirie** : l'anneau du grand mall (passe 45) collait à l'emprise (voies 25 et 36). Les avenues sont tous les 6 cases depuis 12 : 24, 30, 36. À l'est et au sud l'anneau tombait sur l'avenue 36 ; à l'ouest et au nord il doublait l'avenue 24 : deux chaussées côte à côte (24 et 25) sur onze cases, et à chaque croisement (24-25 × 24-25, × 30, × 36) un damier de 2 × 2 cases de chaussée avec passages piétons dans tous les sens : les « carrés de carrefour ».

## Décisions et ce qui est livré
### Voirie (`MRING`, `mallRingBox`, `isRoadPos`)
- **Anneau v2** : chaque côté de l'anneau EST l'avenue la plus proche (24 à l'ouest et au nord, 36 à l'est et au sud). Les avenues 30 s'arrêtent en T sur l'anneau ; aucune voie ne double une avenue ; aucun carré 2 × 2 de chaussée autour du mall. La bande d'une case entre l'avenue 24 et le mall (colonne 25, ligne 25) devient une rangée de **lots desservis** par l'avenue (boutiques du joueur au contact du mall : +20 % du bonus du mall comme avant). L'emprise du barème (10 × 10) ne change pas.
- **Sauvegardes** : champ facultatif `mrg` (= 2) dans `wse-city-v8`, posé par les nouvelles parties. Une sauvegarde sans ce champ (toutes les parties d'avant) charge l'anneau d'avant à l'identique (voie 25 conservée) : aucune route du joueur ni aucun bâtiment n'est déplacé. Les routes PNJ ne sont pas sauvegardées (régénérées par `genRoads` selon `MRING`), les routes du joueur le sont et restent valides dans les deux cas.
- Abords : plus d'arbre de décor (`makeDecor`) posé au hasard sur les lots à moins de 3 cases de l'emprise (lots réservés aux boutiques).

### Foule (atlas `foule_atlas`, `mbFoule`, `mbPerson`, `mbSpr`)
- **Personnages rendus en 3D procédurale** (`tools/sprites_procedural/foule.js`, `render_foule.js`, même lumière et même projection 2:1 que les bâtiments) : homme et femme en manteau de laine, en veste, retraité à casquette, retraitée, étudiant et étudiante à sac à dos, parent à poussette, enfant, commerçant et commerçante en tablier. Teintes sobres (marine, camel, anthracite, olive, bordeaux, ardoise ; jeans, cuir) ; aucun fluo, aucun casque. Chaque silhouette existe de face (marche vers +x) et de dos (vers −x), en trois poses (pas gauche, passage, pas droit) ; les deux autres sens sont obtenus par miroir (le miroir de l'écran échange x et y) : quatre directions, la proue toujours dans le sens de marche. Variante « avec sacs de courses » (kraft, papier blanc, toile, cuir ; jamais d'inscription).
- **Flux** : 53 itinéraires à angles droits, déterministes (`hash`) : porte sud depuis le trottoir, porte est depuis l'avenue, sortie de la station (passerelle sud), promenade le long du marché, du marché à la porte est, traversées du marché, familles. Chacun entre sans sac, reste 6 à 20 s « dans le mall », ressort **avec ses sacs** ; apparition et disparition en fondu au bord du trottoir.
- **Densité** = fréquentation réelle : activité = moyenne de `trafficAt` aux quatre bords du mall (`mhTraffic`, qui suit `MALL_TRF` et le pôle) × (0,55 + 0,45 × taille de la ville), recalculée au plus une fois par seconde (même règle que le grand hall). Passants actifs = 22 % à 100 % des itinéraires ; clients arrêtés devant les étals : probabilité 0,2 + 0,55 × activité, renouvelés toutes les 9 s. Environ 30 personnes à faible fréquentation, 75 au maximum.
- **Commerçants** derrière chaque comptoir, tournés vers les clients ; clients arrêtés face à l'étal (vue de dos), parfois déjà chargés de sacs.

### Marché, terrasse, arbres (`mbLayout`, `MB_MKT`)
- **Marché** regroupé dans le coin avant (sud-est), le plus visible : 3 rangées de 4 étals en bois (comptoir, caisses inclinées de pommes, oranges, salades, pains, raisin…, cagettes empilées) sous des toiles rayées **écrues** et sauge, terre cuite, bleu ardoise ou ocre ; allée devant chaque rangée ; sol de grès en bandes. Rendus HD dans l'atlas.
- **Terrasse de café** (6 tables) entre la porte sud et le marché : parasols carrés vert sombre ou taupe, tables rondes, chaises bistrot.
- **Arbres d'alignement** : fosses à grille de fonte au ras du trottoir le long de la bordure sud (côté ouest de l'esplanade et terrasse) et de la bordure est (à droite du marché), jardinières de pierre régulières (pas de 0,9 case) le long des deux faces arrière ; aucun arbre dans un passage (contrôlé par le test) ni sur un lot. Arbres rendus avec le houppier de `lib3d.tree` (verts désaturés de la charte), réduits à 0,8 sur les bordures pour ne pas masquer le marché.
- 4 lampadaires aux angles des deux parvis, 3 bancs. **Supprimés** : scooters, voitures et « tuk-tuk » du marché, fanions, marchandises néon. Plus aucune voiture sur l'esplanade (test : toutes les voitures dessinées par le mall sont dans l'emprise de la tour).

### Parking (`mbItem` 'tower', `mbRoofPark`, `mbPSign`)
- Tour ramenée à u1 = 9,3 (0,7 case de trottoir devant l'avenue) : plus de voiture de la ville coupée par l'arête.
- **Entrée** au rez-de-chaussée sur la face droite (côté avenue est) : bouche de rampe, chaussée d'accès traversant le trottoir jusqu'à l'avenue, barrière levante.
- **Panneau P sur la tranche** : plaque bleue fixée sur la face droite au dernier niveau, juste au-dessus de l'entrée ; lettre écrite par le code dans le plan de la façade (transformation affine). Plus rien sur le toit.
- **Toit** : deux rangées de places le long de v, allée centrale, une voiture entière par place occupée, toutes dans l'axe de leur place (vue choisie par `mbCar`, sprites inchangés : domaine Véhicules).
- **Niveaux** : ouvertures de 16 px, voitures réduites (19 px) pour tenir **entières** dans l'ouverture, perpendiculaires à la façade ; plus de « voiture en deux bouts ». Rampes intérieures en or éteint au lieu du jaune vif.

## Captures (deviceScaleFactor 2, ramenées à 1280 × 900, `docs/journal/captures/`)
Outil : `NODE_PATH=/opt/node22/lib/node_modules node wall-street-empire/tools/capture_mall.js <dossier> <préfixe>` (partie « round », ville de départ, vitesse 2 ; `CAP_EXTRA="nom:zoom:x:y"` pour un cadrage de plus).
- `abords_avant_large.jpg` / `abords_apres_large.jpg` (zoom 0,55) : avant, doubles chaussées et damiers en haut à gauche et en haut à droite du mall, marché multicolore ; après, une seule avenue de chaque côté, rangée de lots entre l'avenue et le mall à l'ouest et au nord, marché ordonné au coin avant, arbres alignés.
- `abords_avant_marche.jpg` / `abords_apres_marche.jpg` et `abords_apres_foule_proche.jpg` : avant, ouvriers en gilet et casque, parasols violets et bleus, scooters néon, trois voitures garées dans le marché ; après, clients en manteaux et vestes, sacs de courses, poussettes, commerçants derrière les étals de bois, terrasse, arbres en fosses le long du trottoir.
- `abords_avant_esplanade_sud.jpg`, `abords_avant_esplanade_est.jpg` / `abords_apres_*` : flux vers les deux portes (entrées sans sac, sorties avec sacs), sortie de la station.
- `abords_avant_parking.jpg`, `abords_avant_parking_proche.jpg` / `abords_apres_parking.jpg`, `abords_apres_parking_proche.jpg` : avant, P sur une place du toit, voitures tronquées dans les ouvertures, utilitaire coupé par l'arête ; après, P sur la tranche au-dessus de l'entrée et de la barrière, places du toit alignées, voitures entières aux niveaux.
- `abords_avant_voirie_{ouest,nord,est,sud}.jpg` / `abords_apres_voirie_*` : les quatre côtés ; à l'ouest et au nord, la double chaussée et ses carrés ont disparu ; est et sud inchangés (déjà une seule avenue).

Comparaison de style : étals et terrasse ont la lumière, la saturation et la définition des commerces de quartier procéduraux voisins (`cafe_quartier`, `boulangerie_quartier`) ; les arbres reprennent l'arbre de `lib3d` des écoles et équipements.

## Tests
- Nouveau `t128_abords_mall.js` (20 contrôles) : anneau v2 ; aucun carré 2 × 2 de chaussée autour du mall ; sur chacun des quatre côtés une seule avenue, jamais deux chaussées côte à côte ; lots de la bande desservis ; panneau P sur la façade côté avenue et hors de toute place du toit ; toutes les voitures du mall dans la tour (relevé du dessin réel) ; ni voiture, ni scooter, ni tuk-tuk, ni parasol de l'ancien marché ; étals avec commerçants ; arbres dans l'emprise et hors des itinéraires ; aucune silhouette « ouvrier », toutes dans l'atlas ; sorties avec sacs ; passants jamais en crabe (audit d'orientation activé pendant 3,5 s) ; palette de la foule sans fluo (0 pixel sur 139 576) ; sauvegarde (v2 conservé, sauvegarde sans `mrg` = anneau d'avant) ; 0 erreur de page.
- Adaptés (changement voulu de la voirie) : `t44_mall` (l'anneau contrôlé est `W.mall.ring()` : avenues 24 et 36 dans les nouvelles parties ; la case libre proposée doit toucher une route de cet anneau) ; `t53_aeroport` (la route de l'aéroport doit rejoindre le coin de cet anneau).
- Lancés un par un après le dernier lot : t128 20/20, t44 45/45, t01 7/7, t05 6/6, t50 20/20, t96 19/19, t98 30/30, t100 24/24, t122 20/20, t121 12/12, t53 26/26, t52 20/20, t49 8/8, t118 10/10, t123 22/22, t58 28/28, t125 18/18.
- t57 : 15/16, échec étranger aux abords (« data_center_campus » mord 9,9 % sur une case voisine) : le même échec existe sur la branche de départ (city.html d'origine lancé avec `WSE_URL`).
- Version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 tools/build_pub.sh`) : 16 719 599 octets (avant : 16 649 244), sous la limite de 16 777 216.

## Emprunts et conception propre
Principes empruntés à l'urbanisme réel : parvis piétons dégagés devant les entrées, marché de plein air sur une place, alignements d'arbres en fosses sur trottoir, signalétique de parking sur la façade au-dessus de l'entrée, voirie hiérarchisée (pas de contre-allée qui double une avenue). Conçus pour ce jeu : agencement, itinéraires, règle de densité, modèles 3D, atlas.

## Ce qui reste imparfait
- Pas de personnes assises aux terrasses ni sur les bancs (aucune pose assise dans l'atlas).
- Animation de marche à trois poses (jambes raides) ; à zoom maximal les silhouettes restent petites (≈ 21 px monde).
- Voitures des niveaux du parking : sprites de face génériques (domaine Véhicules) ; aucune voiture n'entre ni ne sort par la rampe.
- Les panneaux « BTS » / « MRT » des deux pavillons de station (passe 45) sont conservés : c'est une enseigne écrite par le code, mais leur nom évoque un réseau étranger ; un nom neutre (« M », « Métro ») serait plus cohérent avec une ville européenne (non changé : décision à prendre).
- Une partie existante (sauvegarde d'avant) garde ses doubles chaussées à l'ouest et au nord : la voirie ne change que pour les nouvelles parties.
- Taille : l'atlas (131 cellules, 1024 × 1573) pèse ≈ 115 Ko dans la version publiable ; les poses d'ouvriers (≈ 90 Ko) ne sont plus embarquées.
