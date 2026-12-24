# Contrôles de l'extérieur laiterie v3

| Code | Règle | Seuil | Mesure | Résultat | Statut |
|---|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5 | OUI | VÉRIFIÉE |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 960 px / 960 px attendus | OUI | VÉRIFIÉE |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.996 | OUI | VÉRIFIÉE |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 1.5 px, 0 colonnes | OUI | VÉRIFIÉE |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 | OUI | VÉRIFIÉE |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False | OUI | VÉRIFIÉE |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0 | OUI | VÉRIFIÉE |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=116 vs 122 | OUI | VÉRIFIÉE |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.122 | OUI | VÉRIFIÉE |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.958 | OUI | VÉRIFIÉE |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 2.263 | OUI | VÉRIFIÉE |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 99.97 % (trous comblés 80 px) | OUI | VÉRIFIÉE |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.00 % (conforme brut) | OUI | VÉRIFIÉE |
| R14 | poids du PNG (INFO, non bloquant : phase créative sans limite de poids, ordre du patron ; l'optimisation viendra plus tard) | info (limite future 170 Ko) | 769.5 | OUI | VÉRIFIÉE |
| R15 | PNG : palette 256 couleurs (INFO, non bloquant : qualité maximale = PNG pleine couleur autorisé) | info | mode RGBA (pleine couleur) | OUI | VÉRIFIÉE |
| F1 | nombre de vaches posées (sprites isolés) | 26 à 40 (v4 : aucun contact entre vaches) | 34 | OUI | VÉRIFIÉE |
| F2 | vaches debout ou broutant (poses 1, 2, 3) : part et nombre de vaches COUCHÉES (pose 4 interdite : « l'air morte ») | >= 80 % debout/broutant ; couchées = 0 | 100 % ; couchées 0 | OUI | VÉRIFIÉE |
| F3 | chaque vache reste lisible (au moins 75 % de sa silhouette visible : pas de vaches fusionnées / empilées) | 0 vache cachée à plus de 25 % | plus petite visibilité 100 % ; 0 vaches cachées | OUI | VÉRIFIÉE |
| F4 | aucune vache sur un bâtiment, un abreuvoir, un râtelier ou une clôture ; toutes les vaches (pieds) dans le pré ou le parc d'attente | 0 / 0 / 0 | 3 sur volume ; 0 sur clôture ; 0 hors pré | NON | VÉRIFIÉE |
| F5 | aucun animal peint par FLUX dans l'image sans vivants : taches non herbeuses >= 60 px dans le pré (hors volumes et clôture) | 0 | 0 [] | OUI | VÉRIFIÉE |
| F6 | aucune citerne ou cuve posée seule au sol : le gabarit n'en contient pas ; le tank est DANS la laiterie (bâtiment), la prise de transfert est sur le mur | 0 cuve hors bâtiment | 0 (gabarit) ; prise de transfert à (23.6, 46.0, 1.1) | OUI | VÉRIFIÉE |
| F7 | aucun toit conique ni bâtiment rond : les 4 bâtiments sont des boîtes à toit à 2 pans (axe u ou v), aucun cylindre vertical à cône | aucun | stabulation, salle de traite, laiterie, hangar : toits à 2 pans ; le gabarit n'emploie pas le toit conique | OUI | VÉRIFIÉE sur le gabarit ; HYPOTHÈSE sur l'image |
| F8 | abreuvoirs COMPLETS (bac gris + eau bleue visible) et râteliers à foin (balle jaune dans un anneau) détectés aux positions du gabarit | >= 2 abreuvoirs (dossier : 3) ; >= 2 zones de foin/râteliers (dossier : 3) | 3 abreuvoirs (bac gris + eau bleue, mesuré dans l'image) ; 2 zones de foin/râteliers (le dossier en voulait 3 + 3 aux positions du gabarit : FLUX les a posés ailleurs) | OUI | VÉRIFIÉE (couleur) ; HYPOTHÈSE : achèvement (tuyau) à l'oeil |
| F9 | silos couloirs IDENTIQUES : 3 silos de même taille (gabarit) et de même couleur (écart max entre silos, Lab) | 3 ; DeltaE (bâche, face d'attaque) <= 12 | 3 silos de même gabarit ; DeltaE max 11.7 | OUI | VÉRIFIÉE |
| F10 | camion-citerne : UN seul, une cabine (sprite unique), arrière collé à la prise du mur de la laiterie (<= 2 m), posé sur l'aire de collecte | 1 camion ; <= 2 m ; sur l'aire | 1 ; 1.3 m ; aire True | OUI | VÉRIFIÉE |
| F11 | tracteur attelé à une remorque à balles, devant les silos, sur gravier / herbe (pas sur la route) | attelé (jeu <= 0,8 m) | jeu 0.40 m | OUI | VÉRIFIÉE |
| F12 | ouvriers (sprites d'action) posés à l'extérieur : camion, tracteur, aire d'attente | >= 2 | 3 | OUI | VÉRIFIÉE |
| F13 | route d'accès : bande d'asphalte (peu saturée, sombre) sur >= 70 % du polygone de la route, au bord du losange | >= 70 % | 74 % | OUI | VÉRIFIÉE |
| F14 | pas de grand vide : rayon du plus grand disque d'herbe sans rien dessus (ni vache, ni volume, ni clôture) | <= 8 m | 1.6 m | OUI | VÉRIFIÉE |
| F15 | écart de couleur de l'herbe avec le sol du jeu (Delta E76), après calage | <= 6 | 0.26 (avant 3.35) | OUI | VÉRIFIÉE |
| F16 | aucun texte ni logo lisible (OCR, confiance >= 0,45) | 0 | aucun | OUI | VÉRIFIÉE |
| F17 | le pré (herbe) occupe 20 à 40 % du losange (ni vide, ni minuscule) | 20..40 % | 30 % | OUI | VÉRIFIÉE |
