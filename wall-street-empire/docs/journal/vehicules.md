# Journal du Responsable Véhicules

Responsabilité : tout véhicule dessiné dans le jeu est joli, cohérent avec le réalisme des bâtiments, toujours correctement orienté, entier et posé sur sa voie.
Indicateurs : `tools/audit_vehicules_visuel.js` (mesures sur les PIXELS du canevas, tableau en bas de ce journal) et le test `t127_vehicules.js` ; en complément, l'audit logique `tools/audit_orientation.js` (t121).

Verdict de Rémy à l'origine : « Tu m'as livré des voitures dégueulasses qui vont dans le bon sens, qui ressemblent à des voitures en CARTON. Et les voitures qui restent roulent SUR LE CÔTÉ, ou en MARCHE ARRIÈRE, ou encore avec DEUX MOITIÉS DE VOITURE. » L'audit logique précédent concluait « zéro défaut » : il comparait le cap au sens *déclaré* par le code, jamais à ce que l'image montre.

## 1. Constat visuel (avant correction)

Méthode : partie « round » moyenne, menu masqué, vitesse 2, rafales de captures (deviceScaleFactor 2, 400-450 ms) sur trois carrefours du centre, une avenue, le parking du Mall et l'aéroport, au zoom maximal du jeu (1,3) et au palier suivant (0,68). Captures : `docs/journal/captures/vehicules/avant_*.jpg` (même cadrage que `apres_*.jpg`). Puis audit visuel sur l'ancienne version (`WSE_URL=… tools/audit_vehicules_visuel.js`), qui découpe chaque voiture dans l'image (rendu avec et sans voitures) et garde des vignettes des cas signalés.

Défauts vus, et leur cause dans le code :

| Ce que voit le joueur | Où (captures) | Cause |
|---|---|---|
| **Voitures « en carton »** : boîtes rouges, bleues, blanches à facettes plates, à côté de voitures photo-réalistes | `avant_carrefour_a_00.jpg` (deux boîtes rouges), `avant_carrefour_b_*`, `avant_carrefour_c_*` | Il n'existait que des sprites de trois quarts AVANT (`veh_*`, `voiture_ville_*`, `camion_ville`). Toute voiture qui s'éloigne (sens NW, NE : la moitié du trafic) était dessinée par `vvRear`/`vvMeshDraw`, un modèle vectoriel de 5 pavés en aplats. Même voiture : photo quand elle descend, boîte quand elle remonte. |
| **Voitures sur le côté** (de profil, en travers de la rue) | vignettes de l'audit, taxi jaune, fourgonnette, citadine orange | Un seul sprite par modèle, réutilisé en miroir horizontal pour l'autre axe, avec un drapeau « avant vers le bas à gauche / à droite » (`VV_CARS[i][1]`) faux pour plusieurs images (`veh_jaune`, `veh_orange`, `veh_camionnette`) : la caisse était dessinée dans l'axe perpendiculaire à la rue. L'audit logique ne pouvait pas le voir (il lit le drapeau, pas l'image). Mesuré sur l'image : 292 vues dont l'axe de la silhouette contredit l'axe de la rue. |
| **Deux moitiés de voiture / voiture coupée** | `avant_carrefour_c_*`, vignettes `tronque` | Toutes les voitures étaient dessinées d'un bloc AVANT le bâti (passe 1) : l'immeuble situé DERRIÈRE la rue (en haut de l'écran) recouvrait le haut de la voiture, qui apparaissait tranchée ; le modèle à facettes, peint face par face sans tampon de profondeur, laissait aussi voir des pans de l'autre côté. 76 vues tronquées sans rien devant. |
| **Voitures l'une sur l'autre** | `avant_carrefour_a_00.jpg` (fourgon et citadine soudés) | (1) Les rues de l'axe v roulaient à GAUCHE (`CAR_LANE` SW `[9, 4]`, NE `[−9, −4]`) et celles de l'axe u à droite : aux carrefours, les virages coupaient la voie d'en face. (2) La réservation du carrefour était recalculée à chaque image et pouvait avoir deux « propriétaires ». (3) Une voiture bloquée 6 s repartait « quand même », à travers la voiture de devant. (4) Attente au carrefour avec le nez déjà dans la voie transversale (ligne d'arrêt à 0,8). Mesuré : 228 paires de véhicules qui se chevauchent au sol en 6 min de trafic. |
| Marche arrière | aucune vue mesurée | Le sens était juste depuis la passe 121 ; c'est le sprite de PROFIL qui donnait l'impression d'une voiture qui recule en crabe. |
| Glissement de côté au démarrage | — | Une voiture apparue au centre d'une case partait vers sa voie en glissant latéralement. |
| Parking du Mall, concession | `avant_carrefour_c_*` | Mêmes sprites avant + miroir ; tailles différentes de la rue. |

## 2. Jeu de véhicules unifié

Outil : `tools/sprites_procedural/vehicules.js` (modèles) et `render_vehicules.js` (rendu et atlas), même Three.js 0.160.0, **même caméra orthographique (azimut 45°, élévation 30°, losange 2:1 exact), même soleil haut-gauche, même ciel et même tone mapping ACES** que les bâtiments HD (`lib3d.js`).

- Carrosserie : profil latéral extrudé (bas de caisse, passages de roue en arc, nez et coffre arrondis), biseaux à 4 segments, normales lissées par pli (`toCreasedNormals`), peinture métallisée vernie (`MeshPhysicalMaterial`, clearcoat, environnement `RoomEnvironment` discret) ; habitacle à toit bombé et vitres latérales en retrait (tumblehome) ; montants à la teinte.
- Vitrage sombre avec reflets (pare-brise, lunette, vitres latérales séparées par le montant central), phares, calandre, feux arrière, plaques VIERGES, rétroviseurs, bas de caisse noir, roues (pneu torique, jante à cinq branches, moyeu), ombre portée douce (carte d'ombre PCF) et ombre de contact.
- 12 modèles : citadine, berline, SUV/break, pick-up (benne ouverte), camionnette, fourgon (porte latérale, portes arrière vitrées), camion porteur (cabine avancée, caisse à nervures, roues jumelées), autobus urbain (bandeau vitré, portes, jupe bleu pétrole), taxi (berline jaune ocre + lanterne vierge), police (berline blanche, bande bleue, rampe bleue), ambulance (fourgon blanc, bandes bleu/jaune sans emblème, feux bleus), pompiers (porteur rouge, coffres à rideaux, échelle, bande blanche). Aucun texte, aucun logo, aucun emblème réel.
- Teintes réalistes : blanc, noir, anthracite, argent, bleu nuit, rouge sombre, vert anglais, beige, bleu-gris (9 pour les voitures, 2 à 5 pour les utilitaires).
- **Quatre sens rendus séparément** (SE, SW vers la caméra : on voit l'avant ; NW, NE : on voit l'arrière) — jamais de miroir, jamais de vue réutilisée : 45 variantes × 4 = 180 vues dans un atlas unique `assets/phase2_hd/vehicules_atlas.png` (1024 × 1283), cadres et ancres dans `tools/sprites_procedural/vehicules.json`.
- Échelle : véhicules à 0,78 de l'échelle du bâti (citadine 0,31 case, berline 0,37, bus 0,83) : « une voiture ≈ 1/3 de la largeur d'une case de rue » ; c'est aussi ce qui laisse deux voies et des carrefours praticables dans une case de 10 m. Même échelle partout : rue, aéroport, toit-parking du Mall, concession.
- Build : `tools/build.py` encode l'atlas en un seul WebP (qualité `WSE_VEH_Q`, 70 par défaut, alpha sans perte) et le méta (`__VEHATLAS_DATA__`, `__VEHMETA_JSON__`). Les 13 anciens sprites (`veh_*`, `voiture_ville_*`, `camion_ville`) ne sont plus embarqués (`P2_REPLACED`) : −254 Ko de base64, +212 Ko pour l'atlas.

Commande : `cd wall-street-empire/tools/sprites_procedural && npm install` puis `NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_vehicules.js [--dirs 8] [--s 2.3] [--k 0.78]` (≈ 75 s).

## 3. Logique d'affichage

- **Une voiture = un sprite entier, dessiné une fois** (`vehDraw`), au centre du véhicule posé au sol, sens choisi par la TANGENTE de sa trajectoire (`carGeom().hd`) : en ligne droite le sens de la rue ; dans un virage (arc de Bézier de 80 % de la rue d'arrivée à 20 % de la suivante) le sprite change quand la tangente passe 45°, au milieu de l'arc.
- **Tri de profondeur avec le bâti** (`carDepthItems`) : chaque voiture visible est un élément de la file de la passe 2, placé après la diagonale de la case qui porte son centre, après tout grand bâtiment situé derrière elle (cases de gauche et du haut de sa caisse) et avant tout grand bâtiment situé devant (jusqu'à 3 cases) : un immeuble derrière ne la tranche plus, un immeuble devant la masque.
- **Circulation à droite dans les deux axes** (`CAR_LANE`).
- **Carrefours à propriété persistante** (`carOwn`) : on ne franchit sa ligne d'arrêt qu'en devenant propriétaire du carrefour et si le début de la rue suivante est libre ; ligne d'arrêt = l'avant à 0,31 case du centre (hors des voies transversales), libération quand l'arrière est à 0,22 case ; un poids lourd qui tourne fait reculer la ligne d'arrêt des autres rues (balayage de sa caisse) ; deux véhicules qui se croisent sur la même rue entre deux carrefours ne se bloquent plus (tout droit, ou à droite pour un véhicule court, n'interfère pas avec la voie d'en face).
- **Distances réelles** : file d'attente à demi-longueurs + 0,12 case, y compris à travers le carrefour (véhicule de devant déjà dans la rue que l'on va prendre) ; poids lourds et bus plus lents.
- **Jamais de passage en force** : l'ancienne règle « bloqué 6 s : repart quand même » est supprimée ; un blocage en boucle (rare) fait quitter la circulation au véhicule, et seulement hors de la vue du joueur.
- **Apparition dans la voie**, au milieu d'une rue libre (plus de glissement latéral depuis le centre de la case).
- Aéroport (voie de dépose, parking), toit-parking et niveaux du Mall, concession et voitures devant les grandes surfaces : mêmes modèles 3D, dans l'axe de leur place (`vvVeh`, `mbCar`, `spCar` passent par `vehDraw`).
- Performance : un `drawImage` par véhicule depuis un atlas déjà décodé ; le tri ajoute un élément par voiture visible.

## 4. Audit visuel automatisé

`tools/audit_vehicules_visuel.js` : simulation déterministe (pas de 50 ms, 120 s par zoom), zooms = les trois paliers les plus proches du jeu (1,3, 0,68, 0,36 : le zoom maximal du jeu est 1,3, les « zooms 2 et 3 » demandés n'existent pas). Toutes les 1,25 s de simulation : rendu réel, puis même instant sans voitures ; la différence donne les pixels de chaque véhicule (carrosserie d'après l'alpha du sprite, ombre exclue). Mesures : axe de la silhouette dessinée contre l'axe du déplacement (« sur le côté »), feux rouges du côté de l'avant (« marche arrière »), dessin double d'un même véhicule, silhouette en morceaux, silhouette visible < 60 % sans bâtiment ni arbre devant (« tronquée »), et au sol : chevauchement de deux véhicules (rectangles orientés aux dimensions réelles), recul, crabe, pivot sur place, saut. `--crops=<dossier>` écrit une vignette de chaque cas signalé. `--md` / `--avant` remplissent le tableau ci-dessous.

| Version | Zooms (paliers) | Échantillon | Sur le côté (axe) | Marche arrière (feux) | Dessin double | En morceaux | Tronquée | Chevauchements au sol (paires) | Recul / crabe / pivot / saut | Erreurs de page |
|---|---|---|---|---|---|---|---|---|---|---|
<!-- AVANT:debut -->
| Avant (version livrée précédente) | 1, 2, 3 | 288 images, 7077 véhicules vus | 291 | 0 | 0 | 2 | 76 | 228 (1993 pas) | 0 / 0 / 0 / 0 | 0 |
<!-- AVANT:fin -->
<!-- APRES:debut -->
| Après (cette version) | 1, 2, 3 | 288 images, 7278 véhicules vus | 0 | 0 | 0 | 0 | 0 | 0 (0 pas) | 0 / 0 / 0 / 0 | 0 |
<!-- APRES:fin -->

Captures après, même cadrage que avant : `docs/journal/captures/vehicules/apres_*.jpg` ; vignettes des défauts mesurés sur l'ancienne version : `avant_vignettes_sur_le_cote.jpg`, `avant_vignettes_morceaux.jpg` ; qualité à côté du toit-parking du Mall et d'une tour HD : `apres_qualite_parking_mall_tour.jpg`.

Version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 tools/build_pub.sh`) : 16 705 041 octets (limite 16 777 216 ; avant cette passe : 16 647 769).

Tests : t127 14/14 ; t121 12/12 ; t80 7/7 ; t99 10/10 (audit_hd : l'atlas compte comme sprite HD, les 13 anciens PNG ont leur raison) ; t94 24/24 ; t50 20/20 (adapté : les anciens sprites de voitures ne sont plus attendus) ; t01 7/7 ; t05 6/6 ; t44 45/45 ; t100 24/24 ; t125 18/18. t48 : 2 échecs déjà présents sur la version d'avant (valeur résidentielle vue mer, noms de quartiers), sans rapport avec les véhicules.

## 5. Ce qui reste imparfait

- **Quatre sens** : dans un virage, la vue passe d'un sens à l'autre au milieu de l'arc (quart de tour d'un coup, au bon moment). Huit sens (`render_vehicules.js --dirs 8`) adouciraient le virage mais coûtent ≈ 180 Ko de plus dans la version publiable, dont la marge n'est que de 72 Ko.
- **Définition** : 2,3 px d'atlas par px monde ; au zoom maximal sur écran Retina (2,6 px physiques par px monde) l'image est agrandie de 1,13. Modèles propres mais simples (pas de poignées ni de joints de portes, jantes à cinq branches).
- **Engins des vues intérieures** (camions à quai des usines, tracteurs des fermes, engins du port, avions) : non remplacés ; ils gardent leurs sprites et dessins propres (domaine des vues intérieures et du port).
- **Blocage en boucle** : très rare (aucun sur 6 min d'audit) ; s'il arrive, le véhicule bloqué quitte la circulation et réapparaît ailleurs, uniquement hors de la vue du joueur.
- **Fluidité** : les véhicules attendent plus loin du carrefour (ligne d'arrêt hors des voies transversales) : ≈ 8 % de déplacements en moins à densité égale.
- **Audit** : les zooms « 2 et 3 » n'existent pas (zoom maximal du jeu 1,3) : l'audit prend les trois paliers les plus proches (1,3, 0,68, 0,36). Les bâtiments, arbres et étiquettes d'enseigne sont les seuls masquants admis pour une voiture partiellement cachée.
- Les anciens replis (`vvRear`, `vvMeshDraw`, sprites `veh_*` dans `assets/factory_hd`) restent dans le code et le dépôt pour le cas où l'atlas manque ; ils ne sont plus embarqués ni dessinés.
- Le journal `mouvements.md` (Responsable Mouvements) n'a pas été régénéré ; `audit_orientation.js` passe (t121) avec les nouvelles voies.

## Emprunté comme principe, conçu de manière originale
Principe emprunté aux jeux de gestion urbaine isométriques : véhicules pré-rendus en 3D sous plusieurs angles, réservation des carrefours. Conçu pour ce jeu : modèles et teintes européens rendus avec la lumière exacte de nos bâtiments, tri de profondeur des véhicules dans la file des grands bâtiments, propriété persistante des carrefours avec ligne d'arrêt et libération calculées sur la longueur réelle, audit qui juge l'IMAGE (silhouette, feux, morceaux) et non le cap déclaré par le code.
