### Ferme de poulets, extérieur v7 : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v7.png` (2048 x 1280, v6 + ouvriers, quai, groupes de poules).

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| E1 | taille | 2048 x 1280 RGBA | 2048 x 1280 | OUI | VÉRIFIÉE |
| E2 | toit intact (pixels bleu-gris du toit identiques à v6, hors la fenêtre du quai x 880-1150 y 900-1100 où se posent camion, ouvrier et palettes) | < 0,5 % des pixels du toit changés | 0.000 % (0 / 225960) | OUI | VÉRIFIÉE |
| E3 | au moins 3 humains actifs, chacun avec un verbe d'action et un accessoire ou un objet de travail | >= 3 (quai, parc, silo) | 4 : gilet_bleu/marche distribue l'aliment au seau près de la mangeoire ; h1/machine commande la vis / le silo à aliment (coffret de commande) ; f2/porte_carton ramasse les œufs dans l'abri et emporte la caisse jaune ; h3/porte_carton charge les boîtes d'œufs du quai vers le camion | OUI | VÉRIFIÉE (liste) ; verbe = [OEIL] |
| E4 | pieds sur un sol plan sans clôture (quai à z = 1,3 / parc / pied du silo) ; ombre de contact posée | tous OK | 4 / 4 dans une zone de sol valide | OUI | VÉRIFIÉE (position) ; lévitation = [OEIL] crops x10 |
| E5 | camion collé au quai (arrière du camion à moins de 0,6 m de la face du quai v = 49,5, centré sur la porte) | |écart| <= 0,6 m ; u dans la porte 43,4-48,6 | arrière à v = 49.4 (écart +0.1 m) ; u = 46.0 | OUI | VÉRIFIÉE |
| E6 | objet noir de la rampe effacé (pixels très sombres dans la zone ; témoin v6) | v7 < 10 % de v6 | v6 : 626 px sombres ; v7 : 0 | OUI | VÉRIFIÉE |
| E7 | poules en GROUPES : rapport de densité (poules par m2) à moins de 3 m d'une mangeoire / d'un abreuvoir / de l'ombre d'un abri ÷ densité ailleurs ; témoin v6 (confetti uniforme : les poules évitaient les mangeoires) | v7 >= 1,8 ; v6 < 1 | v7 : 2.07 (56 % des poules près des points d'intérêt) ; v6 : 0.53 (24 %) | OUI | VÉRIFIÉE |
| E8 | assez de poules (centaines), taille réaliste | >= 250 ; E <= 1,5 | 251 poules, E = 1.5 | OUI | VÉRIFIÉE |
| E9 | poules qui picorent près des mangeoires (pose 2 = tête baissée) | >= 30 poules en pose 2 | 121 poses 2, dont 81 près des mangeoires | OUI | VÉRIFIÉE |
