# Plan de circulation de la laiterie (ext v7 / int v8) — écrit AVANT de dessiner

Source unique : `scenes_laiterie7.py` (plan en mètres, parcelle 60 x 60 m). Schéma annoté : `travail/v7/schema_circulation.png` (copie livrée : `assets/_apercus/audit/laiterie_v8/schema_circulation.png`).
Principes tirés de `RECHERCHE_LAITERIE.md` § 6 (OMAFRA, Wisconsin, Kansas State, Lactanet).

## Le bâtiment (même plan dedans et dehors)
- Étable à logettes : 25,8 m x 42 m (u 31..56,8 ; v 3..45), 4 rangs de logettes de 1,2 m = **104 logettes** (3 blocs par rang, 11 + 8 + 7).
- De gauche à droite : allée d'alimentation F1 (2,5 m) | rang R1 | allée de raclage A1 (3,2 m) | rang R2 | allée d'alimentation F2 centrale (3,8 m) | rang R3 | allée de raclage A2 (3,2 m) | rang R4 | allée d'alimentation F3 (2,5 m).
- Cornadis verts (têtes) : lignes u = 33,8 ; 42,0 ; 45,8 ; 54,0. **Chaque vache a la TÊTE au cornadis et l'ARRIÈRE vers l'allée de raclage** : aucune vache dos à un mur plein.
- 2 passages transversaux de 3,4 m (v 16,7–20,1 et 29,7–33,1) et 1 allée de bout de 3,2 m (v 41,5–44,7) : toutes les allées se rejoignent, aucune impasse.
- Bloc de traite à l'ouest (u 8..31, v 29..45) : aire d'attente 10 x 11 m, entrée unique de 1,3 m, carrousel de 16 postes (R 5,2 m), sortie du carrousel, **couloir de retour de 3,2 m** (sol béton rainuré, barrières tubulaires, porte de tri bleue), laiterie (2 tanks) à l'extrémité ouest.
- Dehors : couloir clôturé du pignon sud (porte centrale de l'étable, 3,2 m) -> portail vert à deux battants -> paddock en terre battue (abreuvoirs, râteliers).

## La boucle (une vache de n'importe quelle logette)
1. Elle **recule** de la logette dans l'allée de raclage (A1 ou A2).
2. Elle descend l'allée (vers +v) jusqu'à l'**allée de bout**.
3. Elle tourne vers l'ouest et sort par l'**ouverture du mur ouest** (v 41,5–44,7) : elle est dans l'**aire d'attente**.
4. Elle suit le **couloir d'entrée** (1,3 m) et monte sur le **carrousel** (un poste = une vache, une griffe).
5. Elle fait un tour (traite) et descend à la **sortie** du carrousel.
6. **Couloir de retour** (v 29,6–32,8) vers l'est, **porte de tri**, puis l'ouverture du mur ouest du passage transversal 2.
7. Passage 2 -> allée d'alimentation (F1, F2 ou F3) -> cornadis (elle mange) -> sa logette.
Pas d'impasse, pas de croisement entre « vaches à traire » (aller) et « vaches traites » (retour) : l'aller passe par l'allée de bout (sud), le retour par le passage 2 (centre).

## Preuve (code)
`scenes_laiterie7.verifier_circulation()` : grille de marche à 25 cm ; pour CHAQUE logette (104) un chemin existe (arrière de la vache -> aire d'attente -> entrée du carrousel) ET (sortie du carrousel -> retour -> la même logette) ; la case derrière chaque vache est praticable ; le paddock est joint à l'étable par le portail. Résultat : 104/104, 0 rupture (affiché sur le schéma). `laiterie8_int.preuve_flux` projette ces chemins sur l'image finale.

## Échelle commune dedans / dehors (mètres)
Vache 2,4 m (sprite E = 1,0), humain 1,75 m, camion-citerne 9 m x 2,6 m, tracteur 4,2 m, remorque 6 m : même échelle sur l'image extérieure (8 px/m) et intérieure (≈ 13,3 px/m) ; mêmes dimensions du bâtiment, même nombre de rangs, même carrousel, mêmes tanks.
