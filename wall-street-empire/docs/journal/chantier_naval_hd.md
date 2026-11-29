# Journal du responsable Chantier naval HD (qualité esthétique du chantier de la baie)

## Mission (Rémy)
« Il faut améliorer la qualité esthétique » du chantier naval de la baie. Constat sur sa capture : un cadre jaune, une dalle de béton grise très plate avec un portique
jaune en dessin vectoriel, un conteneur isolé, quelques cases de quai gris uni, de l'eau, un petit navire : pauvre, plat, incohérent avec la 3D du quai, de la plage et du port.
Responsabilité : le chantier de la ville et le chantier du joueur (`shipyd`, 3 × 3) ont la qualité 3D procédurale des bâtiments HD, et la bande du chantier se lit comme
un vrai chantier naval, avec l'avancement des commandes visible. Indicateur : `tools/tests/t137_chantier_naval_hd.js`. Les noms de fonctions font foi (préfixe `cn`).

## Avant
`captures/chantier_hd_avant.jpg` (zone, jour 40, chantier du joueur posé) : hangar en prisme gris lisse, cales en aplat, portique Goliath en deux traits jaunes,
navires vectoriels (`navBoat`), aucun décor de chantier.

## 1. Sprites 3D procéduraux (`tools/sprites_procedural/chantier.js`, 22 images, Three.js 0.160.0, même lumière que les bâtiments : azimut 45°, soleil haut-gauche, GTAO)
- **`chantier_naval`** (3 × 3, mer à l'est = face +X) : terre-plein en dalles de béton (joints, taches de rouille et d'huile, bandes jaunes le long des voies du
  portique, cheminement piéton, zone de levage hachurée), **cale de construction inclinée** (radier qui plonge de 1 m vers la mer, mur bajoyer, coulisses de lancement
  en bois et plat d'acier, tins de quille en piles de bois sur semelle d'acier, tins de bouchain, eau qui remonte dans le bas de la cale avec liseré d'écume),
  **atelier de préfabrication** à charpente métallique (bardage nervuré, poteaux apparents, bandeau de polycarbonate, porte coulissante entrouverte, lanterneau,
  extracteurs de fumées de soudage), pignon côté mer ouvert sur la halle (pont roulant, bloc de coque), **chemin de roulement extérieur avec pont roulant** au-dessus
  du **parc à blocs** (blocs de coque à l'apprêt sur madriers, piles de tôles), **bureaux préfabriqués** R+1 (coursive, escalier, climatiseur), conteneurs d'atelier,
  fourgon de service, profilés, mâts d'éclairage, panneaux d'avertissement sans texte, **clôture** en treillis soudé avec portail et barrière, quai côté mer
  (couronnement, liseré jaune, bittes, pied mouillé), voies du portique, **jambe arrière du portique**, six ouvriers (casque blanc, gilet orange ou jaune).
- **`chantier_portique`** : jambe avant, deux poutres caissons, passerelles, chariot, moufle et palonnier au-dessus de la cale, cabine du grutier ; dessiné APRÈS la
  coque (la poutre passe au-dessus, la jambe avant devant la coque, la jambe arrière derrière).
- **Coques** (`coque_<type>_<étape>`, cadre L + 2 m × largeur + 4 m, quille à Y = 0) : carène lissée par sections (étrave élancée, bouchain, tableau, tonture),
  antifouling, ligne de flottaison, liston ; 4 types (cargo 27 m, pétrolier 28 m, yacht 20 m, voilier 12,5 m à quille à bulbe et safran) × 4 étapes :
  1 **quille posée** (quille, étrave, couples de l'arrière), 2 **assemblage des blocs** (bloc arrière bordé à l'apprêt, couples nus à l'avant, échafaudage),
  3 **coque bordée** (apprêt gris, antifouling rouge, superstructure en cours : niveaux du château et poteaux, flybridge en poteaux, pont sans mât),
  4 **navire achevé** (château à passerelle et ailerons, cheminée à bande unie, canots, conteneurs ; pétrolier à pont rouge, tuyauteries, passerelle, collecteur ;
  yacht à salon vitré, pont supérieur, flybridge, hard-top, plateforme de bain ; voilier à rouf, cockpit, mât, bôme sous taud, génois enroulé, haubans).
- **`chantier_ponton`** : ponton d'armement sur pieux (défenses, bittes, liseré jaune), **grue d'armement à flèche en treillis**, passerelle, mât d'éclairage, ouvriers.
- Décor de zone (1 × 1, dalle inscrite dans la case pour garder le liseré jaune visible) : **`chantier_stock`** (tôles, profilés, conteneur, bobine),
  **`chantier_bloc`** (bloc de double fond et de bouchain, varangues, échafaudage, soudeurs), **`chantier_travelift`** (élévateur à bateaux bleu, yacht dans ses sangles).
- `lib3d.js` : option `yCut` (profondeur gardée sous la dalle) pour la cale qui plonge et l'échafaudage qui descend jusqu'au radier ; `render.js` écrit les
  métadonnées à côté des images quand on rend dans un autre dossier (aperçus).
- Aucun texte, aucune marque ; jaune des engins en ocre industriel (teinte 40°).

## 2. Jeu (`game.template.html`)
- `cnDrawYard` (bâti, case avant) : chantier, coque(s) sur la cale, portique. `cnWater` (avant le bâti) : ponton d'armement, navires à couple (le plus avancé contre
  le ponton), remorqueur (`port_remorqueur_ne`) en poussée. `cnHullAfloat` : coque descendue de son tirant d'eau et coupée à la flottaison (losange de la flottaison),
  liseré d'écume.
- Étapes (`cnStage`) liées à la file de commandes `S.nav.ord` (chantier du joueur) ou au cycle `mpYardState` (chantier de la ville) : < 14 % quille, < 36 % blocs,
  < 60 % coque bordée sur cale, mise à l'eau à 60 % (`NAV_LAUNCH`, inchangé), < 80 % armement à quai (coque à l'apprêt), puis armement final et essais (navire achevé),
  navire livré 6 jours au ponton. Deux petites coques en tandem sur la cale si elles tiennent (deux voiliers).
- Survol du chantier de la ville et carnet de la fiche : l'étape en clair (`cnStageTxt` : quille posée, assemblage des blocs, coque bordée prête au lancement,
  à flot armement à quai, armement final et essais).
- Mer au sud : même dessin retourné (miroir de l'écran autour du centre de l'emprise) ; mer à l'ouest ou au nord (rive sud de la baie) : dessin vectoriel d'origine.
- Zone du chantier (`CN_DECO`) : aires de stockage sur les cases où un chantier 3 × 3 ne tient pas ((87, 30), (85, 31), (86, 31), (84, 35), (85, 35)) ; elles
  s'effacent sous un bâtiment ; l'aplat, le liseré et le pointillé jaunes restent dessinés (la dalle des aires est inscrite dans la case).
- Décor pur : rien de nouveau dans la sauvegarde `wse-city-v8` ; aucun `rnd()` ; l'économie du chantier (`NAV_*`, appels d'offres, acomptes) n'est pas touchée.

## 3. Poids de la version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 bash tools/build_pub.sh`)
- Avant : 16 657 037 octets. Après : **16 563 888** (−93 ko ; limite 16 777 216, marge 213 ko).
- Coût des 22 sprites du chantier : ≈ 327 ko (230 px par case comme le front de mer, WebP `method=6`) : chantier 40 ko, portique 20 ko, ponton 15 ko, décor 40 ko,
  16 coques de 7 à 24 ko (les membrures nues compressent moins bien que les coques bordées).
- Économie réelle : 28 emplacements du lot 2 des usines (`tools/factory_ai/manifest.json`) étaient embarqués sans jamais être dessinés (bras de robot, six ouvriers
  génériques, cuve inox, presse à injecter, découpe laser, bobines couchées, chariot chargé, transpalette, armoire électrique, extincteur, panneau, murs et coins) :
  ≈ 385 ko. `build.py` n'embarque plus un sprite d'usine que si le jeu cite son nom (ou s'il est construit par motif : `camion_*_face`, `convoyeur_vide_coin_*`) ;
  la liste des noms (`FAC_X`) est inchangée (t15) : un usage futur les réembarque automatiquement.

## Captures (Playwright, deviceScaleFactor 2, `tools/capture_chantier.js <dossier> [préfixe] [--days=N] [--df=J] [--ord=cargo:0.3,…]`)
- Avant : `captures/chantier_hd_avant.jpg`.
- Après (jour 40, chantier du joueur en (86, 27), carnet forcé cargo 30 % et yacht 75 %) : `chantier_hd_zone.jpg` (bande du chantier, deux chantiers, aires de
  stockage, zone jaune), `chantier_hd_ville.jpg` (chantier de la ville, cargo à couple du ponton, remorqueur), `chantier_hd_joueur.jpg`, `chantier_hd_proche.jpg`,
  `chantier_hd_large.jpg` (baie entière : marina, plage, chantier).
- Étapes : `chantier_hd_etape_quille.jpg` (pétrolier 6 % : quille et couples sur les tins), `chantier_hd_etape_bordee.jpg` (pétrolier 50 % : coque bordée à l'apprêt,
  château en cours, sous le portique ; voilier 92 % au ponton).
- Jugement à l'œil : la zone se lit comme un chantier naval réel (cale, portique Goliath, halle, parc à blocs, ponton d'armement, élévateur à bateaux), cohérente
  avec la 3D du quai et du port ; l'avancement se voit d'un coup d'œil (couples rouges → blocs → coque grise → navire peint).

## Tests (lancés un par un, build final)
t137 14 PASS · t01 7 · t05 6 · t44 45 · t99 10 · t124 16 · t125 18 · t126 16 · t129 14 · t130 18 · t135 13 · t15 7 · t119 21 — 0 FAIL.
Adapté : t99 (le chantier naval n'est plus un repli vectoriel toléré ; les coques et le décor du chantier ont leur raison dans l'inventaire `audit_hd.js`).

## Reste imparfait
- Mer à l'ouest ou au nord (un seul emplacement légal au départ : (82, 24), rive sud de la baie) : dessin vectoriel d'origine (pas de vue arrière du chantier).
- Mer au sud : image retournée, la lumière vient alors de la droite (aucun emplacement légal de ce type sur la carte de départ).
- Longueurs stylisées (cargo 27 m, pétrolier 28 m pour tenir sur une cale de 3 cases) ; le portique et les engins ne s'animent pas.
- Une seule cale dessinée : au-delà de deux petites coques en tandem, les autres commandes sur cale ne se voient pas (blocs dans la halle).
- Le gisement de cuivre voisin (rive sud, ligne 26, hors périmètre : géographie de la baie) reste très brillant à côté du chantier du joueur.
