# Contrôles de l'intérieur laiterie v8

| Code | Règle | Seuil | Mesure | Résultat | Statut |
|---|---|---|---|---|---|
| I1 | silhouette de la coupe = silhouette du gabarit intérieur (IoU) : même emprise, mêmes murs | >= 0,90 | 0.963 | OUI | VÉRIFIÉE |
| I2 | rien de coupé par le bord ; fond transparent | aucun pixel opaque au bord | coupé = False | OUI | VÉRIFIÉE |
| I3 | QUATRE rangs de logettes, chaque vache TÊTE au cornadis et ARRIÈRE vers l'allée de raclage (cap du sprite = cap du rang) | 4 rangs >= 20 vaches chacun ; 100 % bien orientées | {'R1': 24, 'R2': 23, 'R3': 21, 'R4': 22} ; orientées True | OUI | VÉRIFIÉE |
| I4 | CIRCULATION : pour chacune des 104 logettes un chemin logette -> allée -> aire d'attente -> carrousel -> sortie -> couloir de retour -> logette existe (aucune vache dos à un mur, aucune impasse) | 0 rupture | 104 logettes, 0 rupture(s) | OUI | VÉRIFIÉE |
| I5 | carrousel : une vache par poste, une griffe par vache, la sortie et l'entrée libres | >= 12 vaches ; griffes = vaches | 14 vaches ; 14 griffes | OUI | VÉRIFIÉE |
| I6 | vaches debout (aucune couchée), >= 100 ; aucune fusionnée (silhouette visible >= 55 % — rangs serrés par nature, 1,2 m de pas) | >= 100 ; 0 sous 55 % | 135 ; visibilité min 61 % ; 0 sous 55 % | OUI | VÉRIFIÉE |
| I7 | vaches vues de profil, de face et de dos | >= 1 de chaque | {'profil': 124, 'dos': 6, 'face': 2, '3q_face': 1, '3q_dos': 2} | OUI | VÉRIFIÉE |
| I8 | humains occupés (verbe : traire, tremper, surveiller, racler, pousser le foin, pousser les vaches), >= 5 poses, visibles >= 85 % | >= 6 humains ; >= 5 poses ; visibilité >= 85 % | 7 humains ; ['ouvrier_berger', 'ouvrier_brouette', 'ouvrier_racloir', 'ouvrier_spray', 'ouvrier_tablette', 'ouvrier_traire'] ; min 100 % | OUI | VÉRIFIÉE |
| I9 | laiterie : tanks à lait inox visibles | inox >= 1500 px | 3727 px | OUI | VÉRIFIÉE |
| I10 | murs : même couleur dedans et dehors (écart de teinte a*b*) | <= 10 | 3.1 | OUI | VÉRIFIÉE |
| I11 | aucun texte ni logo lisible (OCR) | 0 | aucun | OUI | VÉRIFIÉE |
| I12 | peinture vide : très peu de pixels noirs hors lisier peint par le code (aucun vivant peint par FLUX) | <= 1,5 % | 0.43 % | OUI | HYPOTHÈSE |
| I13 | MÊME bâtiment dedans et dehors : étable 42 x 25,8 m, 4 rangs, même carrousel et mêmes tanks (source unique scenes_laiterie7), vache de profil ≈ 2,4 à 3,0 m sur l'image | étable >= 40 x >= 20 m ; 4 rangs ; vache 2,2 à 3,2 m | 42 x 25.8 m ; 4 rangs ; vache 2.93 m (largeur écran / kx) | OUI | VÉRIFIÉE |
| I14 | portail et couloir de sortie visibles (ouvertures du mur ouest, portail sud) : présents dans le gabarit et reliés au schéma de circulation | ouvertures >= 2 ; portail sud | allée de bout (41.5, 44.7), retour (29.7, 33.1), portail F2 | OUI | HYPOTHÈSE |
