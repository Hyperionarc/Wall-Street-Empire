# Réaudit tour 2 — ferme_poulets_ext_v7.png (commit b7b85d2)

Protocole : PROTOCOLE_AUDIT.md (forme + F+1..F+8). 6 tuiles à 100 %, composite gris, détecteurs, crops. Aucune correction, aucun push.
Preuves : `reaudit_tour2/poulets_ext_v7/` (composite_gris.jpg, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : À CORRIGER (0 critique, 2 majeurs, mineurs)

## Diff vs v6 [MESURE]
brut 5,19 % ; seuil 12 : 3,75 % ; seuil 24 : 3,22 % ; seuil 48 : 2,48 % ; bbox (372,306)-(1888,1135) ; alpha 0. Changement modeste (le % annoncé = seuil 24-48).

## Mes défauts précédents
| Défaut | Statut v7 |
|---|---|
| Humains absents / figés | CORRIGÉ en partie : 4 humains actifs : ouvrier au quai tenant un carton (`defauts/quai_camion_palettes_x4.jpg`), ouvrier marchant avec seau dans le parc au milieu des poules (`ouvrier_parc_x8.jpg`), ouvrier au pied du silo avec bac devant le tracteur (`ouvrier_silo_x8.jpg`) ; pieds au sol, ombres (F+2 PASS) |
| Palettes d'œufs | CORRIGÉ : 3 palettes de cartons bleu/blanc sur le quai, camion collé au quai |
| Rampe noire parasite | CORRIGÉ (objet supprimé) |
| Confetti de poules | NON CORRIGÉ (voir M1) |
| Litière uniforme | sans objet à l'extérieur ; herbe uniforme (voir m2) |
| Look inox | OK |

## Défauts (classés)
**MAJEUR**
- M1 F+3/F+7 [OEIL] Confetti de poules : ~250 poules de taille identique (≈ 11 px), réparties selon une grille aléatoire quasi uniforme sur tout le parc, sans grappes, sans rassemblement près des 3 cabanes, des abreuvoirs jaunes/bleus ou des nourrisseurs, sans bain de poussière ni ombre (`defauts/poules_groupes_x3.jpg`). 2 couleurs de sprites seulement, poses répétées (doublons détectés : 8). Reco : 8-12 grappes (3-15 poules) autour des 6 nourrisseurs, 3 cabanes (poules à l'ombre devant la trappe), 3-4 bains de poussière avec poules couchées, bordure de clôture ; poules d'échelle 0,22 x ouvrier ; ≈ 120-150 poules suffisent.
- M2 [OEIL] Rampe du quai fantôme : au bout du quai, la rampe est une forme grise semi-transparente et floue qui se fond dans le gravier (crop `quai_camion_palettes_x4.jpg`, bas-droite) : collage/artefact visible. Reco : rampe béton opaque avec arêtes franches et ombre.

**MINEUR**
- m1 Échelle : poule ≈ 0,4 x ouvrier (réel ≈ 0,23) : poules surdimensionnées vs humains ; ouvriers ≈ 1,3x trop grands vs cabine camion du quai.
- m2 Parc : herbe haute parfaitement uniforme et floue (texture lissée par FLUX), aucune usure/boue autour des abreuvoirs/cabanes (F+8) ; cabanes sans trappe/échelle d'accès visibles.
- m3 Ouvrier au silo : bac gris collé contre le garde-boue du tracteur (superposition de sprites, ce qui lit comme un seau flottant) ; silo/goulotte plutôt flous (zone molle).
- m4 Palette de cartons du coin haut gauche du quai posée sur le bord du quai en limite du camion.

## Checklist F+
F+1 PASS (rien sur les toits ; candidats détecteur = 0) ; F+2 PASS ; F+3 FAIL (M1) ; F+4 PASS ; F+5 sans objet ; F+6 PASS (camion de transport collé au quai) ; F+7 PARTIEL (M1) ; F+8 PARTIEL (m2). Palette OK (max 4 familles, pas d'alerte). Blocs mous 13 (herbe), doublons 8 (poules).

## Recommandation tour 3
M1 (régénérer la distribution des poules) et M2 (rampe) suffisent à passer LIVRABLE.
