# Réaudit tour 4 — ferme_cochons_int_v7.png (commit 14cb8b7)

Protocole complet + F+1..F+8 + qualité visuelle. Composite gris, crops à 100 % (x3-x4), diff vs v6. Aucune correction, aucun push.
Preuves : `reaudit_tour4/cochons_int_v7/` (composite_gris.jpg, diff_v6.jpg, defauts/).

## VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures)

**Diff vs v6 [MESURE]** brut 9,38 % ; seuil 12 : 8,34 % ; seuil 24 : 7,74 % ; seuil 48 : 6,60 % ; bbox (81,166)-(1173,693). `diff_v6.jpg` : les zones modifiées = uniquement les porcs (tous les enclos + zone de tri) ; murs, enclos, ouvriers et décor inchangés.

| Mon majeur v6 | Statut v7 |
|---|---|
| M1 Porc de la balance fantôme | CORRIGÉ : porc rose opaque, taille normale, entier dans la cage de pesée, nez sur le garde-corps ; second porc debout derrière l'ouvrier au seau, porc lavé au tuyau (`defauts/tri_balance_x4.jpg`) |
| M2 Amas de porcs fusionnés | CORRIGÉ : porcs individualisés dans les enclos centraux, haut-gauche et fond (`enclos_centre_x4.jpg`, `enclos_hautgauche_x4.jpg`, `enclos_droite_x4.jpg`) : têtes, pattes, croupes séparables ; quelques contacts flanc-museau mais aucune fusion |

**Mineurs restants (finition AAA)** : contacts serrés museau-flanc dans 2-3 enclos (haut-gauche, haut-centre) ; porcs encore très uniformes (rose dominant, poses voisines, textures douces à 100 %) ; enclos du fond sans caillebotis (sol nu) ; jet d'eau = traits blancs plats ; vétérinaire statique (tablette, action de lecture acceptable) ; sprites ouvriers répétés (casque/gilet).

**F+** : F+1 PASS, F+2 PASS, F+3 PASS, F+4 PASS, F+5 PASS (auges garnies, humains nourrissant et nettoyant, enclos propres/sales), F+6 sans objet, F+7 PASS, F+8 PASS. Pas d'arc-en-ciel, pas de collage visible, style homogène.
