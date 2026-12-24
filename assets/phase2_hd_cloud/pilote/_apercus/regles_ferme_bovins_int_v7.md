# Contrôles de l'intérieur laiterie v3

| Code | Règle | Seuil | Mesure | Résultat | Statut |
|---|---|---|---|---|---|
| I1 | silhouette de la coupe = silhouette du gabarit intérieur (IoU) : même emprise, mêmes murs | >= 0,90 | 0.95 | OUI | VÉRIFIÉE |
| I2 | rien de coupé par le bord de l'image ; fond transparent (alpha 0 hors coupe) | aucun pixel opaque sur le bord | coupé = False ; fond transparent 72 % | OUI | VÉRIFIÉE |
| I3 | DEUX rangées de vaches face à face (têtes vers le couloir d'alimentation), chacune devant sa barrière et son auge | >= 15 + >= 15 (v4 : pas 1,9 m, vaches espacées) | 16 (cap +u) + 16 (cap -u) | OUI | VÉRIFIÉE |
| I4 | chaque rangée a SON auge à foin : foin jaune visible le long de l'auge (part des points d'échantillonnage jaunes) et sa barrière VERTE | foin >= 50 % ; vert >= 50 % | foin [1.0, 1.0] ; barrières vertes [0.07, 0.75] | NON | VÉRIFIÉE (couleur) ; HYPOTHÈSE : « foin » = jaune |
| I5 | carrousel LISIBLE : plateforme annulaire, bras de traite bleus (taches bleues dans la zone), vaches sur la plateforme la tête vers l'extérieur avec griffes branchées | >= 8 vaches radiales (faces et dos) ; <= 2 barres bleues dans le décor vide ; >= 4 griffes bleues dessinées sous des pis | 14 vaches ; 0 taches bleues dans le décor vide ; 11 griffes dans l'image finale | OUI | VÉRIFIÉE |
| I6 | vaches debout (aucune couchée) : au moins 40 ; aucune fusionnée / empilée (silhouette visible >= 70 %) | >= 40 ; 0 cachée à > 30 % | 49 ; plus petite visibilité 75 % ; 0 cachées | OUI | VÉRIFIÉE |
| I7 | vaches vues de PROFIL, de FACE (tête visible) et de DOS | >= 1 de chaque | {'trois_quarts_tete_basse': 16, 'profil': 26, 'face': 2, '3q_face': 1, '3q_dos': 2, 'dos': 2} | OUI | VÉRIFIÉE |
| I8 | au moins 3 humains propres et occupés, de poses différentes (griffe / tablette / jauge / marche), entièrement visibles | >= 3 humains, >= 3 poses, visibles >= 85 % | 5 humains ; poses ['ouvrier_brouette', 'ouvrier_racloir', 'ouvrier_spray', 'ouvrier_tablette', 'ouvrier_traire'] ; visibilité min 96 % | OUI | VÉRIFIÉE (présence) ; HYPOTHÈSE : propreté et gestes : à l'oeil |
| I9 | laiterie : tanks à lait inox visibles (grandes surfaces inox claires) avec leur jauge de niveau | inox >= 1500 px ; blanc de jauge >= 30 px | inox 5050 px ; blanc 180 px | OUI | VÉRIFIÉE (surface) ; HYPOTHÈSE : lecture du niveau à l'oeil |
| I10 | murs : même couleur dedans et dehors (écart de teinte a*b*, Lab, entre les murs de l'intérieur et ceux de l'extérieur) | DeltaE(a*b*) <= 10 | extérieur non fourni | NON | VÉRIFIÉE |
| I11 | aucun texte ni logo lisible (OCR) | 0 | aucun | OUI | VÉRIFIÉE |
| I12 | peinture vide : très peu de pixels noirs (pas de vache ni d'homme peints par FLUX dans l'image sans vivants) | <= 1,5 % de la coupe | 0.98 % | OUI | HYPOTHÈSE (heuristique de couleur) : lecture à l'oeil des tuiles |
