### Ferme cochons : règles mesurées

| # | Règle | Seuil | Mesure | Verdict | Source |
|---|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.499 | OUI | sprite final |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 960 px / 960 px attendus | OUI | sprite final |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.996 | OUI | sprite final |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 1.5 px, 0 colonnes | OUI | sprite final |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 | OUI | sprite final |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False | OUI | sprite final |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0 | OUI | sprite final |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=136 vs 136 | OUI | sprite final |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | -0.003 | OUI | sprite final |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.99 | OUI | sprite final |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 2.827 | OUI | sprite final |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 99.95 % (trous comblés 123 px) | OUI | sprite final |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.03 % (conforme brut) | OUI | sprite final |
| R14 | poids du PNG (INFO, non bloquant : phase créative sans limite de poids, ordre du patron ; l'optimisation viendra plus tard) | info (limite future 170 Ko) | 1071.6 | OUI | sprite final |
| R15 | PNG : palette 256 couleurs (INFO, non bloquant : qualité maximale = PNG pleine couleur autorisé) | info | mode RGBA (pleine couleur) | OUI | sprite final |
| F1a | un vrai toit à pans sur le bâtiment d'élevage (pixels de la couleur du toit sur l'emprise du toit du gabarit) | ≥ 55 % | 95 % | OUI | sprite vs gabarit |
| F1b | pas de second toit / bâtiment d'élevage supplémentaire (pixels de couleur de toit sur l'herbe du gabarit) | ≤ 4 % de l'aire des toits | 2.0 % | OUI | sprite vs gabarit |
| F1c | nombre de toits distincts = dossier (cochons 1, poulets 2, bovins 1 à 2 avec l'aile laiterie) | = 1 | 1 | OUI | sprite vs gabarit |
| F5a | régularité du bétail posé par le code : coefficient de variation de la distance au plus proche voisin (grille régulière ≈ 0) | ≥ 0,35 | 0.46 | OUI | positions du gabarit |
| F5b | groupes ET isolés : au moins 40 % du bétail en grappe serrée et au moins 1 individu isolé | ≥ 40 % groupés, ≥ 1 isolé | 77 % groupés, 2 isolé(s) | OUI | positions du gabarit |
| F5c | régularité mesurée sur les porcs rendus (taches roses détectées, CV du plus proche voisin) | ≥ 0,30 | 0.82 (7 taches) | OUI | sprite final |
| F6 | chemin d'accès continu : une même zone revêtue couvre ≥ 60 % de la bande d'entrée au bord du losange ET ≥ 40 % de la cour | ≥ 60 % / ≥ 40 % | 99 % / 90 % | OUI | sprite final |
| F10a | aucun porc hors des zones autorisées : 0 tache « couleur de porc » (≥ 70 px) sur la cour de gravier, le quai ou sous l'auvent | 0 tache | 0 tache(s) | OUI | sprite final, zones du gabarit |
| F10b | mêmes races dehors/dedans : aucun porc pie noir et blanc dehors (fenêtres noir ET blanc sur les porcs du gabarit) | 0 fenêtre pie | 0 / 13 | OUI | sprite final (proxy couleur) |
| F7 | écart de couleur de l'herbe avec le sol du jeu (Delta E76, Lab), après calage | ≤ 6 | 4.9 (avant calage 27.97) | OUI | sprite final vs capture du jeu |
| F8a | équilibre (sprite) : chaque quart du losange (haut/bas/gauche/droite) est utilisé (non-herbe) entre 10 et 92 % | 10 – 92 % | haut 74 % / bas 89 % / gauche 71 % / droite 71 % | OUI | sprite final |
| F8c | emprise au sol des constructions et installations (bâtiment, quai, silos, auvent, cuve, courettes) ≥ 30 % du losange (le bâtiment seul faisait 14 %) | ≥ 30 % | 36 % | OUI | dossier (emprises du gabarit) |
| F8d | répartition des constructions : chaque quart du losange contient ≥ 8 % d'emprise bâtie | ≥ 8 % par quart | haut 47 % / bas 9 % / gauche 37 % / droite 52 % | OUI | dossier (emprises du gabarit) |
| F8b | équilibre : centre de masse de l'occupation proche du centre du losange | ≤ 0,25 demi-diagonale | 0.04 | OUI | sprite final |
| F9 | même bâtiment dehors / dedans : écart de teinte (a*, b*) des murs entre la vue extérieure et la coupe | ≤ 14 | 5.0 | OUI | sprite ext vs coupe |
| F10c | mêmes races dedans : aucun porc pie noir et blanc dans la coupe (même proxy que dehors) | 0 fenêtre pie | 0 / 51 | OUI | coupe finale (proxy couleur) |
| F11a | quai : même extrémité du bâtiment dehors et dedans (position de son centre le long du long pan / longueur) | écart ≤ 2 % | ext 81 % / int 81 % | OUI | dossier : le même x0..x1 sert aux deux gabarits |
| F11b | quai : la rampe de béton clair est présente à l'emplacement prévu dehors ET dedans, et la porte de quai est sombre dehors | rampe ≥ 40 % clair (2 vues), porte ≥ 35 % sombre (ext) | ext_rampe 82 % / int_rampe 100 % / ext_porte 100 % / int_porte 56 % | OUI | sprites ext + coupe (proxy couleur) |
| F9b | même bâtiment : la coupe est au format fiche 16:10 | 1,6 ± 0,02 | 1.6 | OUI | image coupe |
| F3-camion_betail | camion_betail : une seule cabine (aucune surface vitrée sombre hors de la zone cabine du gabarit ; au moins une dans la cabine) | 0 hors zone, ≥ 1 dans la zone | 2 dans, 0 hors | OUI | sprite véhicule, heuristique vitrage |
| F2-camion_betail | camion_betail : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | OCR sur sprite véhicule |
| F3-tracteur | tracteur : une seule cabine (aucune surface vitrée sombre hors de la zone cabine du gabarit ; au moins une dans la cabine) | 0 hors zone, ≥ 1 dans la zone | 2 dans, 0 hors | OUI | sprite véhicule, heuristique vitrage |
| F2-tracteur | tracteur : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | OCR sur sprite véhicule |
| F2-remorque_balles | remorque_balles : aucun texte / logo lisible (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OUI | OCR sur sprite véhicule |

Non mesurables automatiquement (candidats à montrer au patron) :
- Cohérence fine des équipements entre dehors et dedans (silos/vis/auges/quai identiques) : proxy couleur non fiable (FLUX recolore) : montrer les 2 candidats ext et int au patron
- Plausibilité de détail : portes, rampes, tuyaux, étanchéité des raccords : jugement visuel
- Qualité artistique (patine des briques, variété du bardage) : jugement visuel
- Détail d'une 2e cabine DESSINÉE sans vitre sombre (cabine peinte) : détecté par heuristique vitrage seulement : 2 candidats par véhicule
- Logo stylisé sans lettres (OCR aveugle) : jugement visuel sur la planche des candidats
