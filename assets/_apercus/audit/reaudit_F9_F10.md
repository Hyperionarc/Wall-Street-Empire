# Application rétroactive F+9 (circulation) et F+10 (proportions intérieur/extérieur)

Règles ajoutées à `tools/factory_ai/PROTOCOLE_AUDIT.md` §7 (lignes F+9, F+10, verdict F+1 à F+10) et à `tools/factory_ai/auditer_tuiles.py` (`d_proportions`, option `--echelle`, checklist F+9/F+10). Images auditées : dernières versions de chaque ferme. Aucune correction, aucun push.
Preuves : `reaudit_F9_F10/<image>/flux_F9.jpg` (flèches de flux : vert = chemin lisible, rouge = rupture numérotée, légende sous l'image).

## Tableau

| Image | F+9 circulation | F+10 proportions | Justification |
|---|---|---|---|
| bovins ext v6 | **FAIL (majeur)** | **FAIL (majeur)** | F+9 : pré entièrement clôturé, aucun portail ni couloir vers le bâtiment ; liaison étable <-> salle de traite non visible. F+10 [MESURE approchée] : échelle interne cohérente (u ≈ 10,4 px/m : humain 1,8 m, camion 9,7 m, vache 2,4 m) mais étable ≈ 29 × 12 m, étroite pour une ferme annoncée « grande » (30-40 m de large) |
| bovins int v7 | **FAIL (majeur)** | **FAIL (majeur)** | F+9 (5 ruptures sur `flux_F9.jpg`) : rangée du fond dos au mur plein sans allée arrière (sortie impossible) ; rangée proche dos au bord, idem ; allée centrale fermée par un rail, aucun couloir de liaison étable -> aire d'attente -> carrousel ; file de 3 vaches tête vers le bas-gauche, pas vers l'entrée du carrousel ; aucun couloir de retour. F+10 : intérieur ≈ 23 × 9 m (u ≈ 27 px/m) contre ≈ 29 × 12 m à l'extérieur (≈ 0,75 × en longueur et en largeur, ≈ 40 % d'aire en moins) ; 2 rangées + allée de 9 m ne tiennent pas (vaches 2,4 m x2 + allée + stalles) |
| cochons ext v7 | **FAIL (majeur, preuve absente)** | **FAIL (majeur)** | F+9 : parc clôturé en continu, aucun portail, trappe ni couloir parc <-> bâtiment/quai visible (mur côté parc caché par le toit) ; camion -> quai lisible. F+10 : bâtiment 41 × ≈ 15 m cohérent avec l'intérieur (46 × 15 m) mais porcs ≈ 2,5 m de long (x1,7), plus gros qu'une vache à l'échelle bovins ; ouvriers 1,45 m (x0,83) |
| cochons int v7 | **PASS (réserves mineures)** | **PASS** | F+9 : couloir central libre enclos -> zone de tri/pesée, sens cohérent ; réserves : portillons d'enclos et porte du fond/quai non visibles. F+10 : u ≈ 22 px/m ; humain 1,8 m, porc 1,4 m ; bâtiment ≈ 46 × 15 m contre ≈ 41 × 15 m à l'extérieur (écart ≤ 12 %) |
| poulets ext v8 | **FAIL (majeur)** | **PASS (réserve mineure)** | F+9 : aucune trappe, rampe ni porte visible sur les 3 cabanes ni sur le pignon vers le parcours ; camion -> quai lisible. F+10 : u ≈ 20,6 px/m ; camion 9,5 m, poule 0,43 m ; bâtiment ≈ 44 × 12 m contre ≈ 41 × 13,5 m à l'intérieur (cohérent) ; réserve : ouvriers ≈ 1,36 m (x0,78) |
| poulets int v6 | **FAIL (majeur)** | **PASS** | F+9 : mur du fond plein (aération seule), aucune trappe vers le parcours alors que l'extérieur montre du plein air ; flux des œufs (tapis -> emballage) et circulation humaine lisibles. F+10 : u ≈ 51 px/m (humain) ; ≈ 41 × 13,5 m ; poule ≈ 0,55 m (x1,2) |

## Notes de méthode et corrections de mes propres audits
- Pourquoi F+9/F+10 ont été ratées : le protocole demandait « que fait chaque animal ? » mais jamais « par où va-t-il ? » ni « le même bâtiment fait-il la même taille dedans et dehors ? » ; j'ai validé la laiterie à l'œil, tuile par tuile, sans aucune mesure inter-images ni tracé de flux.
- Révision : à l'extérieur des bovins, ma mesure du tour 2 (ouvriers ≈ 1,3-1,5 x trop grands) reposait sur une cabine de camion supposée à 2,5-3 m ; avec l'échelle commune u (longueur du camion, vaches, humain) l'humain fait ≈ 1,8 m : cohérent. Le vrai écart d'échelle est ailleurs : porcs de cochons ext (x1,7) et bâtiment de bovins (étroit).
- Limites : relevés à l'œil, ± 25 % ; la largeur d'un bâtiment extérieur dépend de la pente de toit supposée (hauteur de faîtage 3,5 m). Les écarts retenus (≥ 25 % ou x1,4 sur un animal) dépassent cette marge.
- F+9 sur les extérieurs : les murs côté parc/pré sont cachés par les toits, donc la présence de trappes/portails n'est pas démontrable ; c'est classé majeur parce que l'image doit permettre de lire le chemin (ajouter un portail, une trappe + rampe sur un pignon visible, ou un couloir de liaison apparent).

## Recommandations (sans correction faite)
1. Laiterie : refaire le plan avec une allée arrière par rangée, un couloir de liaison étable -> aire d'attente -> carrousel -> retour, élargir l'étable (≥ 4 rangées ou 20 m de large) et reprendre le gabarit ext/int. 2. Cochons ext : réduire les porcs à ≈ 0,6 x, ajouter portail/trappe visible. 3. Poulets : trappes (pop-holes) avec rampe sur les cabanes et le pignon ; ajouter une trappe visible dans l'intérieur.
