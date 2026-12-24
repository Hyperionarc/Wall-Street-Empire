# Plan de circulation de la laiterie « dans l'axe » v2 (ext v8 / int v9), corrigé après le ré-audit ee67321

Source unique : `scenes_laiterie_axe.py` (parcelle 60 x 60 m, mètres, u vers le bas-droite, v vers le bas-gauche). Schéma : `travail/v8/schema_circulation.png` (copie : `assets/_apercus/audit/laiterie_v9/schema_circulation.png`).
Rendu : Blender direct (plan B), jamais FLUX. Même plan dehors et dedans, échelle unique (vache 2,4 x 1,45 m, humain 1,75 m, camion citerne rigide 7,6 m).

## Ce qui a changé (réponse à l'audit)
| Audit | Correction |
|---|---|
| C1 abreuvoirs sur l'embouchure de A1/A2 | **Plus aucun équipement dans un couloir.** 4 alcôves de 2 logettes (auge 2,4 x 0,5 m au fond de chaque alcôve), creusées dans les blocs côté rangs R2/R3, jamais sur A1/A2 ni dans le passage : une vache qui boit reste dans son alcôve, le passage de 3,2 m reste libre sans slalom. 76 logettes. Portes fourrage nord : 3,0 m, centrées sur les bandes F1/F2/F3. |
| M1 entonnoir de 79 m2 | **Deux couloirs de 3,2 m** = prolongement exact de A1 et A2, qui se rejoignent en un **goulot de 1,4 m** (portillon bleu) devant le carrousel. Zone de fusion 3,8 m2, plus grand disque 3,3 m. Aucune aire d'attente. |
| M2/M4 largeurs | Tous les couloirs mesurés ≥ 3,0 m (A1, A2, passages, allée de bout, couloir ouest, couloir sud, sortie carrousel, couloir de soins, couloir clôturé, portails 3,2 m) ; F1/F3 à 3,0 m (bâtiment 26,8 m) ; goulot 1,4 m. |
| M3 croisement | **Le flux post-traite vers le paddock a son propre couloir** : sortie ouest du carrousel -> porte de tri -> bras sud du couloir ouest -> couloir sud (sous le carrousel) -> porte sud-est -> couloir clôturé -> portail du paddock. Surface commune avec le flux d'entrée : environ 3 m2, uniquement aux jonctions du couloir ouest (mesure avec tolérance 0,3 m), pas sur un tronçon. Au retour vers l'étable (bras nord du couloir ouest), la rotation se fait par blocs : bloc 1 vers A1, puis bloc 2 et 3 vers A2 selon l'état des logettes libres, sans croiser la file d'entrée. Le bras nord du couloir ouest ramène à l'étable. Une 2e porte libre (passage 2 -> paddock) permet l'aller-retour paddock/étable hors traite. |
| m1 carrousel / mur | Carrousel R 4,4 m à 3,9 m du mur sud, avec le couloir sud entre les deux. |
| m2 triangles morts | Local vétérinaire (ouest), réserve de produits de traite (îlot entre les couloirs), boxes de soins + couloir de soins (est). |
| m3 cuves | 2 cuves Ø1,2 x 3,0 m = 2 x 3,4 m3 = 6,8 m3 (3 jours de lait de 80 vaches). |
| m6 clé `aire_attente` | renommée `paddock`. |
| m7 fourrage | portes nord sur F1/F2/F3 (3,0 / 3,8 / 3,0 m, côté silos) + grande porte est dans le passage 1 (tracteur). |

## Le bâtiment (un seul toit, 26,8 x 52,8 m, u 20..46,8 ; v 3..55,8)
- Étable (v 3,3..38,1) : bandes F1 3,0 | R1 2,5 | A1 3,2 | R2 2,5 | F2 3,8 | R3 2,5 | A2 3,2 | R4 2,5 | F3 3,0 ; 3 blocs de 7 logettes de 1,2 m, 2 passages de 3,2 m, allée de bout 3,2 m. La vache recule de sa logette dans A1/A2.
- Salle de traite (v 38,1..55,5), même bâtiment : cloison basse à v 38,1 ouverte seulement sur A1, A2 et le couloir ouest ; carrousel 16 postes (centre 33,4 ; 47,2), entrée au nord, sortie à l'ouest ; un ouvrier au portillon d'entrée, un à la porte de tri.
- Aile perpendiculaire (ouest, 14 x 9,5 m) : 2 cuves inox + local technique ; camion citerne (une cabine) sur l'aire de collecte, flexible de la prise au camion.

## La boucle
1. Logette -> la vache recule dans A1 ou A2 -> descend (flèches rouges) -> allée de bout -> couloir de 3,2 m -> goulot -> portillon -> carrousel (270 degrés de tour).
2. Sortie ouest -> porte de tri : bras nord (retour étable : allée de bout -> A1/A2 -> sa logette, cornadis), ou bras sud (couloir sud -> porte sud-est -> couloir clôturé -> paddock), ou couloir de soins.
3. Paddock <-> étable hors traite : porte du passage 2 (couloir 3,2 m, portail), sans toucher aux couloirs de traite.

## Preuve (`python scenes_laiterie_axe.py`)
`verifier_circulation()` : logettes **fermées**, allées d'alimentation F non marchables (sauf là où elles coupent un passage), grille 10 cm, **4-connexité** (scipy.ndimage.label), **érosion 0,3 m**, ALLER (logette -> entrée du carrousel) et RETOUR (sortie -> logette) pour CHACUNE des 76 logettes, tour du carrousel, sortie -> paddock, paddock -> étable par le passage 2. Résultat : **76/76, 0 rupture**.
`contre_epreuve()` : les abreuvoirs remis à l'ancienne place (3,0 x 0,7 m sur l'embouchure de A1/A2) -> **101 ruptures** : le contrôle détecte bien le défaut de l'audit.
`largeurs()` : largeur libre = 2 x distance à l'obstacle (transformée de distance) le long de chaque axe. `mesures_plan()` : surfaces, équipement dans un couloir (0 m2), croisement (environ 3 m2 aux jonctions), cuves, dégagement du carrousel.
