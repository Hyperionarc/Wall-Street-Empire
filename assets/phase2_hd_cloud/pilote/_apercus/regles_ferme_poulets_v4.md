### Ferme de poulets v4 (extérieur) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v4.png` (graine FLUX 501). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée ou non mesurable.

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5 | OUI | VÉRIFIÉE |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 960 px / 960 px attendus | OUI | VÉRIFIÉE |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.996 | OUI | VÉRIFIÉE |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 1.5 px, 0 colonnes | OUI | VÉRIFIÉE |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 | OUI | VÉRIFIÉE |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False | OUI | VÉRIFIÉE |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0 | OUI | VÉRIFIÉE |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=129 vs 129 | OUI | VÉRIFIÉE |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.041 | OUI | VÉRIFIÉE |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.981 | OUI | VÉRIFIÉE |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 1.323 | OUI | VÉRIFIÉE |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 99.99 % (trous comblés 16 px) | OUI | VÉRIFIÉE |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.00 % (conforme brut) | OUI | VÉRIFIÉE |
| R14 | poids du PNG (INFO, non bloquant : phase créative sans limite de poids, ordre du patron ; l'optimisation viendra plus tard) | info (limite future 170 Ko) | 1093.3 | OUI | VÉRIFIÉE |
| R15 | PNG : palette 256 couleurs (INFO, non bloquant : qualité maximale = PNG pleine couleur autorisé) | info | mode RGBA (pleine couleur) | OUI | VÉRIFIÉE |
| F1a | un vrai toit à pans sur le bâtiment d'élevage (pixels de la couleur du toit sur l'emprise du toit du gabarit) | ≥ 55 % | 86 % | OUI | VÉRIFIÉE |
| F1c | nombre de toits distincts = dossier (cochons 1, poulets 2, bovins 1 à 2 avec l'aile laiterie) | = 1 | 1 | OUI | VÉRIFIÉE |
| F1b | pas de second toit / second bâtiment : pixels de la couleur du toit sur l'herbe du gabarit, hors liseré de décalage du toit (bandes de moins de 13 px ignorées), en % de l'aire du toit | ≤ 4 % | 0.0 % | OUI | VÉRIFIÉE |
| F6 | chemin d'accès continu : une même zone revêtue couvre ≥ 60 % de la bande d'entrée au bord du losange ET ≥ 40 % de la cour | ≥ 60 % / ≥ 40 % | 96 % / 87 % | OUI | VÉRIFIÉE |
| F7 | écart de couleur de l'herbe avec le sol du jeu (Delta E76, Lab), après calage | ≤ 6 | 1.02 (avant calage 14.89) | OUI | VÉRIFIÉE |
| F2 | aucun texte ni logo lisible sur l'image finale (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | VÉRIFIÉE |
| F13a | le parc (polygone clôturé, haut et droite de la parcelle) fait au moins 50 % de l'emprise 6x6 | ≥ 50 % | 51.3 % | OUI | VÉRIFIÉE |
| F13b | le parc est de l'HERBE : part des pixels d'herbe (ou d'herbe à l'ombre) dans le parc ; part de pixels de gravier ou de terre nue | ≥ 90 % herbe, ≤ 5 % gravier/terre nue | 100 % herbe, 0.0 % gravier/terre | OUI | VÉRIFIÉE |
| F13c | surface du parc réellement visible (herbe, poules dessus comprises ; sans ce que le bâtiment et les volumes cachent) / losange | ≥ 30 % | 31 % | OUI | VÉRIFIÉE |
| F13d | nombre de poules posées dans le parc (sprites) | ≥ 100 | 125 | OUI | VÉRIFIÉE |
| F13e | poules DÉTECTÉES sur l'image finale à la taille d'affichage de la carte (792 px) : taches blanches ou brun-roux dans le parc, ≥ 20 px | ≥ 60 | 92 | OUI | VÉRIFIÉE |
| F13f | la détection est fiable : part des taches détectées qui sont de vraies poules posées / part des poules posées retrouvées | ≥ 90 % / ≥ 60 % | 100 % / 90 % | OUI | VÉRIFIÉE |
| F13g | aucun animal peint par FLUX dans le parc (doublon des poules posées) : silhouettes détectées dans l'image brute, effacées, puis nouveau comptage | 0 restant (effacées : informatif, ≤ 15 pour un bon candidat) | 0 restant, 0 effacée(s) | OUI | VÉRIFIÉE |
| F13h | poules réparties sur tout le parc : cases de 15 m x 15 m du parc contenant ≥ 2 poules, part max d'une case, CV de la distance au plus proche voisin | ≥ 85 % des cases, ≤ 20 % dans une case, CV ≥ 0,25 (grille ≈ 0) | 100 % (8/8), max 18 %, CV 0.41 | OUI | VÉRIFIÉE |
| F13i | poules blanches ET brunes (≥ 30 % chacune), ≥ 3 poses différentes | ≥ 30 % / ≥ 30 % / ≥ 3 | 49 % / 50 % / 4 | OUI | VÉRIFIÉE |
| F13j | aucune poule sur le bâtiment, un silo, une cabane ou une mangeoire (pixels de la couche des poules sur les volumes du gabarit) ; aucune poule dans la cour de gravier ; aucune poule devant la façade | 0 px / 0 px / 0 poule | 0 px / 0 px / 0 poule(s) | OUI | VÉRIFIÉE |
| F13o | aucune poule sur le bâtiment tel que FLUX l'a rendu (pixels de toit ou de mur de l'image sans poules, à moins de 30 px du bâtiment du gabarit, sous la couche des poules) | 0 px | 0 px | OUI | VÉRIFIÉE |
| F13k | lisibilité : largeur moyenne d'une poule à la taille d'affichage de la carte (x4,2 de l'échelle réelle, décision documentée) | ≥ 12 px | 13 px | OUI | VÉRIFIÉE |
| F13l | un seul silo : aucune seconde forme de silo dans l'image (corrélation avec la vignette du silo ≥ 0,68 ailleurs que sur le silo) | silo à sa place, 0 doublon | 1 à sa place, 0 doublon [] | OUI | VÉRIFIÉE sur contrôle positif (copie collée = 1,00) ; HYPOTHÈSE pour un vrai doublon FLUX (jamais observé ici) |
| F3-camion_betail | camion_betail : une seule cabine (aucune surface vitrée sombre hors de la zone cabine du gabarit ; au moins une dans la cabine) | 0 hors zone, ≥ 1 dans la zone | 2 dans, 0 hors | OUI | VÉRIFIÉE (sur le sprite du camion, avant pose) |
| F2-camion_betail | camion_betail : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | VÉRIFIÉE |
| F13n | pas de second camion ni de tracteur peint par FLUX dans la cour (non mesurable automatiquement) | contrôle visuel | voir planche | OUI | HYPOTHÈSE (non mesuré) |
| F14a | quai surélevé présent : le dessus du quai est clair (≥ 60 % des pixels > 150) et la face verticale est plus sombre que le dessus (≤ 0,90 x) ; le gabarit n'a aucune rampe (le dossier n'en définit pas) | dessus clair ≥ 60 %, face ≤ 0,90 x dessus | dessus clair 96 %, face/dessus 0.76 | OUI | VÉRIFIÉE (dessus/face) ; HYPOTHÈSE si FLUX invente une rampe ailleurs : contrôle visuel |
| F14b | camion à une cabine collé au quai : arrière du camion à moins de 1,5 m de la face du quai (et pas dedans), centré sur le quai (u dans l'étendue du quai) | -0,2 m ≤ jeu ≤ 1,5 m, u dans le quai | jeu 0.40 m, u 46.0 | OUI | VÉRIFIÉE |
| F14c | la porte du bâtiment est au niveau du quai : bas de la porte = hauteur du quai (à 0,05 m), porte dans l'étendue du quai | |bas - hauteur| ≤ 0,05 m | bas 1.30 m, quai 1.30 m | OUI | VÉRIFIÉE |
| F14d1 | mangeoires, auges et abreuvoirs VISIBLES : objets compacts non-herbe détectés dans le parc (image sans poules, indépendant du plan) ; et part des emplacements prévus où la fenêtre n'est pas de l'herbe | ≥ 4 objets détectés ; ≥ 70 % des emplacements | 23 objets détectés ; 17/17 emplacements | OUI | VÉRIFIÉE pour le comptage et la présence aux emplacements ; HYPOTHÈSE sur la nature des objets (mangeoire ou cabane ou autre objet : contrôle à l'oeil sur la planche) |
| F14d2 | des poules AUTOUR des mangeoires, auges et abreuvoirs : part des postes avec ≥ 3 poules à moins de 5 m | ≥ 80 % | 100 % (17/17) | OUI | VÉRIFIÉE |
| F14d3 | équipement du parc dans le plan : mangeoires rondes + auges + abreuvoirs ronds, répartis (au moins 5 cases de 15 m différentes) | ≥ 4 mangeoires, ≥ 4 abreuvoirs, ≥ 5 cases | 8 mangeoires, 2 auges, 7 abreuvoirs, 8 cases | OUI | VÉRIFIÉE |
| F14e1 | aucun accessoire sans usage dans le gabarit : tout élément dessiné est dans la liste (bâtiment, quai, escalier, butoirs, silo + vis, clôture, cabanes, mangeoires, auges, abreuvoirs, camion) ; pas de palettes, caisses, balles, cuve | 0 élément hors liste | 0 hors liste [] | OUI | VÉRIFIÉE |
| F14e2 | aucune palette, caisse ou balle dans la cour : taches paille / bois compactes (≥ 120 px) dans la cour de service, hors camion, quai et silo, sur l'image sans poules | 0 tache | 0 tache(s) [] | OUI | VÉRIFIÉE sur les teintes paille ; HYPOTHÈSE pour une caisse grise : contrôle visuel |
| F13m | véhicules posés : 1 camion à une cabine + 1 tracteur (sprites), rien d'autre (pas de remorque) | = 1 camion, 1 tracteur | 2 (camion_betail, tracteur) | OUI | VÉRIFIÉE |
| F15a | mangeoires JAUNES identifiables : objets compacts jaunes (teinte 38-65°, saturation ≥ 0,55) dans le parc, image sans poules ; part des mangeoires/auges prévues qui sont jaunes ; abreuvoirs NON jaunes (restent gris-bleu) | ≥ 4 objets jaunes ; ≥ 70 % des mangeoires ; ≤ 20 % des abreuvoirs | 10 objets ; 10/10 mangeoires ; 0/7 abreuvoirs jaunes | OUI | VÉRIFIÉE (couleur mesurée) ; HYPOTHÈSE : une tache jaune hors plan (herbe sèche) pourrait être comptée : contrôle visuel |
| F15b | camion PLEIN, sans trou : sprite opaque (aucun pixel opaque sur le bord de l'image = rien de coupé ; aucun pixel transparent ou semi-transparent à l'intérieur de la silhouette) ; l'ancien sprite (toit de benne manquant) doit être détecté NON (contrôle négatif) | bord 0 ; trous 0 ; ancien : NON | bord 0, trous 0 (ancien : bord 47, trous 5655, vide hull 30 % vs 10 %) | OUI | VÉRIFIÉE |
| F15c | bâtiment plus grand et plus large qu'en v3 : dossier (L, W, surface) et surface visible du toit et des murs sur l'image sans poules | L ≥ 52, W ≥ 14, surface ≥ 1,15 x v3 (dossier et image) | 52 x 14 = 728 m2 (v3 600, x1.21) ; image 63003 px (v3 44660 px, x1.41) | OUI | VÉRIFIÉE |
| F15d | une ou deux portes seulement côté cour (porte de quai + éventuellement une) : portes du dossier, et portes vues sur l'image (taches sombres ≥ 150 px, ≥ 20 px de haut, sur le mur avant) | ≤ 2 / ≤ 2 | 2 au dossier ; 2 sur l'image [(260, 366, 222), (511, 479, 1048)] | OUI | VÉRIFIÉE sur le dossier ; image : heuristique de taches sombres (contrôle positif : la v3 en montrait 3) |
| F15e | ROUTE présente : bande d'asphalte (peu saturée, 55 < lum < 135) sur ≥ 70 % du polygone de la route, qui touche le bord du losange ; l'avant du camion est sur la route ; l'aire de gravier du quai touche la route | ≥ 70 % ; touche le bord ; camion sur la route | 93 % asphalte ; bord v = 60 ; avant du camion v = 58.9 (route à partir de v = 55.5) | OUI | VÉRIFIÉE |
| F15f | TRACTEUR présent, garé sur l'HERBE (≥ 80 % d'herbe sous son emprise, sur l'image sans poules, pas sur la route ni le gravier) et près du silo à grains (≤ 12 m) | ≥ 80 % herbe ; ≤ 12 m | 88 % herbe ; 8.7 m du silo ; hors route : True | OUI | VÉRIFIÉE |
| F15g | logistique lisible : silo -> bâtiment (vis qui touche le mur avant à ≤ 0,5 m, silo à ≤ 3 m du mur) ; route -> camion (avant sur la route) -> quai (arrière à ≤ 1,5 m) -> porte du bâtiment ; tracteur près des grains ; aucun accessoire hors liste | toutes vraies | vis OK, silo à 1.4 m du mur ; camion avant sur route True, jeu au quai 0.40 m ; tracteur à 8.7 m ; hors liste [] | OUI | VÉRIFIÉE |
