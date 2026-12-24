# Réaudit tour 3 — laiterie : bovins ext v6 et int v7 (commit b2f57d3)

Protocole complet + F+1..F+8 + qualité visuelle. Composites gris, crops à 100 % (x4-x9), diffs vs v5/v6. Aucune correction, aucun push.
Preuves : `reaudit_tour3/bovins_ext_v6/` et `reaudit_tour3/bovins_int_v7/` (composite_gris.jpg, diff.jpg, defauts/).

## 1. ferme_bovins_ext_v6.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures)

**Diff vs v5 [MESURE]** brut 1,12 % ; seuil 12 : 0,94 % ; seuil 24 : 0,89 % ; seuil 48 : 0,82 % ; bbox (230,245)-(680,435). `diff.jpg` : seuls changent la pile de balles/silo, 3 ouvriers (cour, parking du camion, parc) ; tout le reste (bâtiments, vaches, fosse) inchangé.

| Mon défaut tour 2 | Statut v6 |
|---|---|
| N1 Pile de balles sur perches (majeur) | CORRIGÉ : 5 balles rondes sur la remorque du tracteur, pyramide de 7 balles posée au sol sur gravier avec ombre, plus de pile en l'air (`defauts/balles_ouvriers_x6.jpg`). Reste un tas de balles brunes/sombres derrière la remorque (ambigu, ressemble à des pierres) : mineur |
| N2 Ouvriers 1,8x trop grands (majeur) | AMÉLIORÉ [MESURE approchée] : ouvrier ≈ 18-21 px, cabine tracteur ≈ 30 px (ratio 0,6 = correct), cabine du camion ≈ 24 px (ratio 0,9 vs 0,58 réel ≈ x1,5), vache ≈ 13 px de haut (ratio 1,6 vs 1,2 réel ≈ x1,3). Ouvriers encore ≈ 1,3-1,5x trop grands, mais plus de rupture visible (mineur) |
| N3 Ouvrier chevauchant une vache | CORRIGÉ : ouvrier du parc debout entre les vaches, sans superposition, pieds au sol (`ouvriers_parc_x8.jpg`) ; reste passif (bras ballants) : mineur |
| N4 Tuyau du camion-citerne non raccordé | AMÉLIORÉ : tuyau noir raccordé en haut de la citerne (trou d'homme) et l'ouvrier tient la lance (`camion_x6.jpg`) |

**Points signalés non traités par le producteur** :
- 3 vaches sur le volume du silo (F+4) : je ne les reproduis pas : les vaches du coin silo (`vaches_silo_x8.jpg`) sont sur l'herbe, derrière le mur de l'ensilage, pas sur le volume ; quelques micro-taches sombres sur la bande d'herbe au bord gauche (375-440, 150-170) à surveiller (mineur).
- Barrière du fond grise : confirmée, section de clôture grise plus sombre dans la parcelle de droite près du bâtiment (`bord_droit_x6.jpg`) vs clôture bois claire ailleurs : incohérence de matériau (mineur).
- Bandes sombres/frange de la clôture : confirmées, pixels sombres parasites le long de la clôture du haut (`cloture_fond_x4.jpg`) et en bordure de parcelle (mineur).
- Veaux/niches : 5 niches blanches vides, floues, sans veau (`veaux_fosse_x5.jpg`) : mineur non traité.
- Fosse à lisier : bassin brun avec reflet incohérent (ombre de poteau et panneau sombre sur l'eau, aspect "miroir" glitché), personne ne s'en occupe : mineur non traité.

F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS (réserve : ouvriers passifs au camion et au parc) ; F+5 sans objet ; F+6 PASS ; F+7 PASS ; F+8 PARTIEL (niches, fosse, pas de boue).

## 2. ferme_bovins_int_v7.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures élevées)

**Diff vs v6 [MESURE]** brut 7,86 % ; seuil 12 : 6,22 % ; seuil 24 : 5,34 % ; seuil 48 : 4,15 % ; bbox (266,280)-(1126,593). `diff.jpg` : carrousel, file de 3 vaches, rang proche et allée centrale ; rang du fond, cuves et bâtiment inchangés.

| Mon défaut tour 2 | Statut v7 |
|---|---|
| C1 CRITIQUE vaches du carrousel fusionnées | CORRIGÉ : 1 vache par poste, rayonnantes, têtes/pattes séparables (`defauts/carrousel_x6.jpg`). Reste des contacts de corps : pile de 3-4 vaches à gauche et paire à droite qui se touchent/se recouvrent à 20-40 % (mineur élevé, lisible) |
| M1 Griffes absentes | CORRIGÉ : griffes visibles sur les vaches du haut ET les 2 vaches de face du bas (griffes blanches/inox sous le pis) ; à gauche une vache dont les griffes sont masquées par l'ouvrier |
| M2 Allée sale floue | CORRIGÉ : zone sale = lisier brun net avec bord franc, traînée du racloir, flaques grises ; reste une tache grise molle en bas à gauche (`allee_x5.jpg`) : mineur |
| M3 Vaches de file/pattes sur le rail | CORRIGÉ : 3 vaches de la file marchent hors du rail, rang proche aligné aux postes, pattes dans les couloirs ; un chevauchement tête-contre-tête d'une paire du rang proche vers (985-1020, 377-400) (`rang_proche_x5.jpg`) : mineur |

**Qualité AAA** : 3 ouvriers actifs au carrousel (attache des griffes, tablette, écran), 2 dans l'allée (brouette de foin, racloir), propre/sale lisible, style homogène, échelle humain/vache correcte à l'intérieur. Mineurs : les 3 cuves restent des plaques collées sans niveau animé ; contacts serrés dans le carrousel ; foin/particules un peu "collés" ; vaches du rang proche toutes dans la même pose.
F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS ; F+5 PASS ; F+6 sans objet ; F+7 PASS ; F+8 PASS.

## Recommandation
ext v6 et int v7 livrables. Pour monter en AAA : niches avec veaux, fosse sans reflet parasite, clôture homogène, desserrer légèrement le carrousel.
