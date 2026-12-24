# Réaudit tour 2 — ferme_bovins_int_v6.png (commit 17e1623)

Protocole : PROTOCOLE_AUDIT.md (forme + F+1..F+8). Tuiles 100 % (x2), composite gris, détecteurs. Aucune correction, aucun push.
Preuves : `reaudit_tour2/bovins_int_v6/` (composite_gris.jpg, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : À CORRIGER (1 critique, 3 majeurs, mineurs)

## Diff vs v5 [MESURE]
brut 11,09 % ; seuil 12 : 9,67 % ; seuil 24 : 9,05 % ; seuil 48 : 7,83 % ; bbox (148,247)-(1115,606) ; alpha 170 px. Chantier réel : carrousel, fosse, 3 ouvriers, couloir.

## Progrès constatés (vs mes défauts précédents)
Carrousel de traite avec ~14 vaches en rayon + griffes/tuyaux ; 3 ouvriers actifs dans la fosse (attache des griffes, tablette, écran central) ; file d'attente de 3 vaches qui marchent ; rangée du fond reculée, deux rangées face à l'allée avec foin ; allée avec zone sale (brun) et zone propre ; ouvrier à la brouette de foin et ouvrier au racloir à lisier ; 3 cuves avec jauge de niveau ; conduite de lait cuve-carrousel. Les sprites ouvriers FLUX sont propres (détourage net, style bleu cohérent, bottes blanches) ; échelle intérieure plausible (ouvrier ≈ 55 px, vache ≈ 40 px). F+4 et F+5 passent dans l'ensemble.

## Défauts (classés)
**CRITIQUE**
- C1 [OEIL] Fusion de vaches dans le carrousel : pile gauche d'environ 4 vaches en (400-530, 380-520) et pile droite d'environ 3 vaches en (700-850, 370-500) : corps imbriqués sans pattes ni têtes séparables, certaines têtes/croupes dépassent le rail extérieur. Crop `defauts/carrousel_gauche_x8.jpg`, `defauts/carrousel_x5.jpg`. Reco : espacer les 14 postes (angle régulier 360/16 = 22,5°), 1 vache par poste, tête vers l'extérieur, croupe vers le centre, ré-générer individuellement chaque vache puis compositer ; ordre de profondeur strict (y croissant).

**MAJEUR**
- M1 F+4 partiel : seules les vaches du haut montrent des griffes ; les 2 vaches du bas de face (~(595,500), (660,510)) n'ont aucune griffe visible. Reco : griffes + 4 trayons sur CHAQUE vache en poste.
- M2 Qualité : zone sale de l'allée = tache brune floue/étalée avec points "dithering" pixellisés (gravier) sur les bordures, en (540-880, 380-600). Crop `defauts/allee_sale_floue_x4.jpg`. Reco : remplacer par masque de lisier net (bords francs, reflets humides, traînée du racloir) en vecteur/rendu 3D.
- M3 Chevauchements : vaches de la file d'attente couchées sur le rail du carrousel (~(1040-1250, 590-700) dans `carrousel_x5.jpg`) ; pattes avant des vaches du rang proche qui pendent au-delà du rail vert sur le sol de l'allée (~(700-800, 650-770) tuile L1_C2) ; chevauchement brun/noir ~(590-740, 700-790) (`rang_proche_chevauch_x6.jpg`). Reco : recaler les ancrages pieds/ombre, décaler la file d'attente d'une vache de largeur.

**MINEUR**
- m1 Jauges des cuves = plaques collées, pas d'animation de remplissage lisible (`cuves_x4.jpg`) ; reco : niveau coloré + pastille de remplissage.
- m2 Racloir = plaque plate sans volume ; particules de foin "collées".
- m3 Les 3 cuves identiques (style) ; carrousel un peu sombre.

## Checklist F+
F+1 PASS ; F+2 PASS partiel (pattes pendantes M3) ; F+3 PASS ; F+4 PARTIEL (M1) ; F+5 PASS (foin + brouette + racloir, propre/sale) ; F+6 sans objet ; F+7 FAIL à cause de la fusion C1 (densité du carrousel) ; F+8 PASS. Palette OK (3 familles max). Blocs mous 25 (la plupart = tache brune M2 et textures de sol), doublons 0.

## Recommandation tour 3
Corriger C1 d'abord (bloquant), puis M1/M3 (mêmes sprites vaches), puis M2.
