### eolienne

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5  | OUI |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 420 px / 420 px attendus  | OUI |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.991  | OUI |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 0.5 px, 0 colonnes  | OUI |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 px | OUI |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False  | OUI |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0  | OUI |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=34 vs 34  | OUI |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 1.38 cases | OUI |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.943  | OUI |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 99.89 % (trous comblés 48 px)  | OUI |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 1.62 % (corrigé par recadrage)  | OUI |
| R14 | poids du PNG | ≤ 150 Ko | 29.3 Ko | OUI |
| R15 | PNG palette ≤ 256 couleurs | ≤ 256 | 228  | OUI |

### fpig_6x6

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5  | OUI |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 959 px / 960 px attendus  | OUI |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.998  | OUI |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 0.5 px, 0 colonnes  | OUI |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 px | OUI |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False  | OUI |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.5, dy 0.0  | OUI |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=129 vs 129  | OUI |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.045 cases | OUI |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.995  | OUI |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 2.769  | OUI |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 100.00 % (trous comblés 0 px)  | OUI |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.00 % (conforme brut)  | OUI |
| R14 | poids du PNG | ≤ 170 Ko | 132.2 Ko | OUI |
| R15 | PNG palette ≤ 256 couleurs | ≤ 256 | 251  | OUI |

### fpig_6x6_sans_porcs

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5  | OUI |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 959 px / 960 px attendus  | OUI |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.998  | OUI |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 0.5 px, 0 colonnes  | OUI |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 px | OUI |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False  | OUI |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.5, dy 0.0  | OUI |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=129 vs 129  | OUI |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.045 cases | OUI |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.995  | OUI |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 2.761  | OUI |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 100.00 % (trous comblés 0 px)  | OUI |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.00 % (conforme brut)  | OUI |
| R14 | poids du PNG | ≤ 170 Ko | 133.5 Ko | OUI |
| R15 | PNG palette ≤ 256 couleurs | ≤ 256 | 256  | OUI |

### usine_petite_f1

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.5  | OUI |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 704 px / 704 px attendus  | OUI |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.994  | OUI |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 0.5 px, 0 colonnes  | OUI |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 px | OUI |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False  | OUI |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0  | OUI |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=46 vs 46  | OUI |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.4 cases | OUI |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.989  | OUI |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 1.95  | OUI |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 99.99 % (trous comblés 18 px)  | OUI |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.89 % (corrigé par recadrage)  | OUI |
| R14 | poids du PNG | ≤ 150 Ko | 64.2 Ko | OUI |
| R15 | PNG palette ≤ 256 couleurs | ≤ 256 | 214  | OUI |

### porcs

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| P1 | échelle des porcs : longueur 1,6 m x px par mètre de hauteur du contrat | ± 15 % | 17.1 px / 15.7 px attendus  | OUI |
| P2 | aucun chevauchement visible entre porcs (boîtes qui se recouvrent de plus de la moitié de leur hauteur) | 0 paire | 0 paire(s)  | OUI |
| P3 | distance minimale entre porcs (mètres, sol) | ≥ 1.6 m (longueur d'un porc) | 2.71 m  | OUI |
| P4 | effectif affiché | 65 à 100 porcs | 69  | OUI |

### imbrication

| # | Règle | Seuil | Mesure | Verdict |
|---|---|---|---|---|
| I1 | trou de sol (px du losange théorique non couverts) | ≤ 0.5 % | 0.029 %  | OUI |
| I2 | recouvrement de sol entre sprites voisins | ≤ 0 px | 0.0 px  | OUI |
| I3 | fpig_6x6 : débord sous les arêtes basses | ≤ 1.5 % | 0.0 %  | OUI |
| I4 | fpig_6x6 : niveau du sol (sommet bas vs théorique) | ± 2.0 px | -0.02 px  | OUI |
| I5 | fpig_6x6 : centre du losange vs centre de case | ± 2.0 px | [0.25, -0.27] px  | OUI |
| I6 | usine_petite_f1 : débord sous les arêtes basses | ≤ 1.5 % | 0.0 %  | OUI |
| I7 | usine_petite_f1 : niveau du sol (sommet bas vs théorique) | ± 2.0 px | -0.52 px  | OUI |
| I8 | usine_petite_f1 : centre du losange vs centre de case | ± 2.0 px | [0.0, -0.27] px  | OUI |
| I9 | eolienne : débord sous les arêtes basses | ≤ 1.5 % | 0.0 %  | OUI |
| I10 | eolienne : niveau du sol (sommet bas vs théorique) | ± 2.0 px | -0.52 px  | OUI |
| I11 | eolienne : centre du losange vs centre de case | ± 2.0 px | [0.0, -0.27] px  | OUI |
