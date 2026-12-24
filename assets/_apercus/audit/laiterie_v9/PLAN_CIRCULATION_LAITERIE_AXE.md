# Plan de circulation de la laiterie « dans l'axe » (ext v8 / int v9) — écrit AVANT de dessiner

Source unique : `scenes_laiterie_axe.py` (parcelle 60 x 60 m). Schéma annoté : `travail/v8/schema_circulation.png` (copie livrée : `assets/_apercus/audit/laiterie_v9/schema_circulation.png`).
Correction de Rémy appliquée : UN seul grand bâtiment long ; la salle de traite est dans la continuité de l'étable (bas-gauche à l'écran) ; **pas d'aire d'attente** ; aucun équipement dans un couloir ; aile perpendiculaire = tank à lait.

## Le bâtiment (même plan dedans et dehors)
- Un seul rectangle : 25,8 m x 52,8 m (u 20..45,8 ; v 3..55,8). Haut (v 3..37,8) = étable à 4 rangs de logettes (3 blocs de 7 = **84 logettes**) ; bas (v 37,8..55,8) = salle de traite avec le carrousel de 16 postes.
- Rangs : R1 | A1 (raclage) | R2 | F2 (alimentation centrale) | R3 | A2 (raclage) | R4, avec F1 et F3 le long des murs. Chaque vache : tête au cornadis, arrière vers A1/A2.
- 2 passages transversaux de 3,2 m (abreuvoirs collés au bord nord, 2,5 m libres) + 1 allée de bout de 3,2 m.
- **A1 et A2 se prolongent** (allée de bout) en un corridor en entonnoir (de 16,6 m à 2,6 m) qui débouche sur le portillon du carrousel : c'est le seul « tampon », c'est un corridor, pas une aire.
- Carrousel (centre 32,9 ; 50,8), rayon 4,5 m, 16 postes, entrée au nord, sortie à l'ouest. Fosse avec 3 ouvriers.
- Couloir de retour (3,6 m) le long du mur ouest, porte de tri bleue, qui remonte vers l'allée de bout puis F1 / passages -> cornadis. Second sens : porte est -> couloir clôturé -> paddock.
- Aile perpendiculaire (ouest) : salle du tank (2 cuves inox, local technique), cloison vitrée basse sur la salle de traite ; camion citerne sur l'aire de collecte, flexible de la prise au camion.
- Zone calme (est du carrousel) : 2 boxes de soins / vêlage, hors circulation.

## La boucle
1. La vache RECULE de sa logette dans A1 ou A2. 2. Elle descend jusqu'à l'allée de bout. 3. Elle entre dans l'entonnoir (file naturelle, tête vers le portillon) : **un ouvrier au portillon** repousse la file et branche. 4. Un tour de carrousel (griffes). 5. Sortie ouest : couloir de retour, **un ouvrier à la porte de tri**. 6. Retour vers F1 / passages / cornadis (elle mange) OU porte est -> couloir clôturé -> paddock.

## Preuve
`scenes_laiterie_axe.verifier_circulation()` : grille 25 cm, chemins « aller » (sans le couloir de retour) et « retour » (sans l'entonnoir) pour CHACUNE des 84 logettes + sortie -> paddock -> étable : 0 rupture. Flèches projetées sur l'image : `laiterie_v9/flux_interieur_v9.jpg`.

## Échelle commune
Vache E = 0,86 (2,45 m), ouvrier 1,75 m, camion rigide 7,6 m (facteur 0,85), tracteur 4,2 m : intérieur ≈ 14,2 px/m, extérieur 8 px/m, mêmes cotes (bâtiment 52,8 x 25,8 m, aile 14 x 9,5 m).
