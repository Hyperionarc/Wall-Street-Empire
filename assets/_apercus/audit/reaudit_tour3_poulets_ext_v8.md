# Réaudit tour 3 — ferme_poulets_ext_v8.png (commit 5ca6d84)

Protocole complet + F+1..F+8 + qualité visuelle. Composite gris, crops 100 % (x2-x4), diff vs v7. Aucune correction, aucun push.
Preuves : `reaudit_tour3/poulets_ext_v8/` (composite_gris.jpg, defauts/).

## VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures)

**Diff vs v7 [MESURE]** brut 2,91 % ; seuil 12 : 2,17 % ; seuil 24 : 1,86 % ; seuil 48 : 1,41 % ; bbox (742,306)-(1848,1128). Colonne de gauche (x<742) et façade/toit sur la bande testée : 0 pixel modifié ; modifications = parc (poules) + rampe du quai. Les 134 + 14 poules et la rampe sont bien les seules zones touchées [MESURE sur zones testées].

| Mon défaut v7 | Statut v8 |
|---|---|
| M1 Confetti de poules (majeur) | CORRIGÉ : poules en grappes de 5-12 autour des nourrisseurs jaunes, des abreuvoirs bleus et à l'ombre des cabanes, grandes zones vides, quelques solitaires (`defauts/parc_gauche_x2.jpg`, `parc_droite_x2.jpg`). Les poules se regroupent aussi autour de l'ouvrier au seau (bien vu) |
| M2 Rampe du quai fantôme (majeur) | CORRIGÉ : rampe béton opaque, arêtes franches, dessus strié (`defauts/quai_rampe_x5.jpg`) |

**Crédibilité des grappes** : plausible, sauf que plusieurs grappes se disposent en anneau régulier autour des nourrisseurs (poules équidistantes, effet "halo") : légèrement artificiel (mineur). Pas de bain de poussière ni de poule couchée.
**Échelle** : poule ≈ 8 px vs ouvrier ≈ 28 px = ≈ 0,28 [MESURE approchée] ; réel ≈ 0,45 m / 1,75 m = 0,26 : plausible, et très proche de l'annonce. Compromis : à ce rapport, les poules deviennent des petits points à zoom 1 ; lisible seulement avec zoom de jeu (mineur).
**Herbe floue** : texture toujours lisse/empâtée (typique FLUX), surtout zone gauche et centre ; pas de piétinement ni de terre nue autour des nourrisseurs (F+8 mineur). Franges de pixels flottants le long de la clôture haut-droit et au coin droit (`parc_droite_x2.jpg`) : pixels parasites hors lisière (mineur, contredit le "0 pixel hors parc" au sens esthétique).
**Autres mineurs** : rampe en rendu 3D propre mais sans texture ni ombre portée marquée (style un peu plus lisse que le reste, et un léger vide entre rampe et quai) ; ouvriers : quai (carton), parc (seau), silo (bac) toujours actifs, pieds au sol.

F+1 PASS, F+2 PASS, F+3 PASS, F+4 PASS, F+5 sans objet, F+6 PASS, F+7 PASS, F+8 PARTIEL.

## Recommandation
Livrer. Pour un niveau AAA : casser les anneaux (grappes asymétriques), ajouter 2-3 poules couchées/bain de poussière, usure de l'herbe autour des nourrisseurs, nettoyer la frange de pixels de la clôture.
