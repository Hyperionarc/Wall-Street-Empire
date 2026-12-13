### Ferme de poulets v2 (extérieur) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v2.png` (graine FLUX 301). Statut : VÉRIFIÉE = mesuré ; HYPOTHÈSE = heuristique non validée ou non mesurable.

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
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.978 | OUI | VÉRIFIÉE |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 1.994 | OUI | VÉRIFIÉE |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 100.00 % (trous comblés 0 px) | OUI | VÉRIFIÉE |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.42 % (conforme brut) | OUI | VÉRIFIÉE |
| R14 | poids du PNG (INFO, non bloquant : phase créative sans limite de poids, ordre du patron ; l'optimisation viendra plus tard) | info (limite future 170 Ko) | 862.7 | OUI | VÉRIFIÉE |
| R15 | PNG : palette 256 couleurs (INFO, non bloquant : qualité maximale = PNG pleine couleur autorisé) | info | mode RGBA (pleine couleur) | OUI | VÉRIFIÉE |
| F1a | un vrai toit à pans sur le bâtiment d'élevage (pixels de la couleur du toit sur l'emprise du toit du gabarit) | ≥ 55 % | 80 % | OUI | VÉRIFIÉE |
| F1c | nombre de toits distincts = dossier (cochons 1, poulets 2, bovins 1 à 2 avec l'aile laiterie) | = 1 | 1 | OUI | VÉRIFIÉE |
| F1b | pas de second toit / second bâtiment : pixels de la couleur du toit sur l'herbe du gabarit, hors liseré de décalage du toit (bandes de moins de 13 px ignorées), en % de l'aire du toit | ≤ 4 % | 0.0 % | OUI | VÉRIFIÉE |
| F6 | chemin d'accès continu : une même zone revêtue couvre ≥ 60 % de la bande d'entrée au bord du losange ET ≥ 40 % de la cour | ≥ 60 % / ≥ 40 % | 99 % / 65 % | OUI | VÉRIFIÉE |
| F7 | écart de couleur de l'herbe avec le sol du jeu (Delta E76, Lab), après calage | ≤ 6 | 1.32 (avant calage 16.04) | OUI | VÉRIFIÉE |
| F2 | aucun texte ni logo lisible sur l'image finale (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | VÉRIFIÉE |
| F13a | le parc (polygone clôturé, haut et droite de la parcelle) fait au moins 50 % de l'emprise 6x6 | ≥ 50 % | 53.1 % | OUI | VÉRIFIÉE |
| F13b | le parc est de l'HERBE : part des pixels d'herbe (ou d'herbe à l'ombre) dans le parc ; part de pixels de gravier ou de terre nue | ≥ 90 % herbe, ≤ 5 % gravier/terre nue | 99 % herbe, 0.3 % gravier/terre | OUI | VÉRIFIÉE |
| F13c | surface du parc réellement visible (herbe, poules dessus comprises ; sans ce que le bâtiment et les volumes cachent) / losange | ≥ 30 % | 37 % | OUI | VÉRIFIÉE |
| F13d | nombre de poules posées dans le parc (sprites) | ≥ 100 | 125 | OUI | VÉRIFIÉE |
| F13e | poules DÉTECTÉES sur l'image finale à la taille d'affichage de la carte (792 px) : taches blanches ou brun-roux dans le parc, ≥ 20 px | ≥ 60 | 103 | OUI | VÉRIFIÉE |
| F13f | la détection est fiable : part des taches détectées qui sont de vraies poules posées / part des poules posées retrouvées | ≥ 90 % / ≥ 60 % | 100 % / 94 % | OUI | VÉRIFIÉE |
| F13g | aucun animal peint par FLUX dans le parc (doublon des poules posées) : silhouettes détectées dans l'image brute, effacées, puis nouveau comptage | 0 restant (effacées : informatif, ≤ 15 pour un bon candidat) | 0 restant, 1 effacée(s) | OUI | VÉRIFIÉE |
| F13h | poules réparties sur tout le parc : cases de 15 m x 15 m du parc contenant ≥ 2 poules, part max d'une case, CV de la distance au plus proche voisin | ≥ 85 % des cases, ≤ 20 % dans une case, CV ≥ 0,25 (grille ≈ 0) | 100 % (8/8), max 15 %, CV 0.35 | OUI | VÉRIFIÉE |
| F13i | poules blanches ET brunes (≥ 30 % chacune), ≥ 3 poses différentes | ≥ 30 % / ≥ 30 % / ≥ 3 | 52 % / 42 % / 4 | OUI | VÉRIFIÉE |
| F13j | aucune poule sur le bâtiment, un silo, une cabane ou une mangeoire (pixels de la couche des poules sur les volumes du gabarit) ; aucune poule dans la cour de gravier ; aucune poule devant la façade | 0 px / 0 px / 0 poule | 0 px / 0 px / 0 poule(s) | OUI | VÉRIFIÉE |
| F13o | aucune poule sur le bâtiment tel que FLUX l'a rendu (pixels de toit ou de mur de l'image sans poules, à moins de 30 px du bâtiment du gabarit, sous la couche des poules) | 0 px | 0 px | OUI | VÉRIFIÉE |
| F13k | lisibilité : largeur moyenne d'une poule à la taille d'affichage de la carte (x4,2 de l'échelle réelle, décision documentée) | ≥ 12 px | 13 px | OUI | VÉRIFIÉE |
| F13l | un seul silo : aucune seconde forme de silo dans l'image (corrélation avec la vignette du silo ≥ 0,68 ailleurs que sur le silo) | silo à sa place, 0 doublon | 1 à sa place, 0 doublon [] | OUI | VÉRIFIÉE sur contrôle positif (copie collée = 1,00) ; HYPOTHÈSE pour un vrai doublon FLUX (jamais observé ici) |
| F13m | un seul véhicule posé : un camion (sprite) ; pas de tracteur ni de remorque dans le dossier | = 1 camion, 0 tracteur | 1 (camion_betail) | OUI | VÉRIFIÉE |
| F3-camion_betail | camion_betail : une seule cabine (aucune surface vitrée sombre hors de la zone cabine du gabarit ; au moins une dans la cabine) | 0 hors zone, ≥ 1 dans la zone | 2 dans, 0 hors | OUI | VÉRIFIÉE (sur le sprite du camion, avant pose) |
| F2-camion_betail | camion_betail : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | VÉRIFIÉE |
| F13n | pas de second camion ni de tracteur peint par FLUX dans la cour (non mesurable automatiquement) | contrôle visuel | voir planche | OUI | HYPOTHÈSE (non mesuré) |
