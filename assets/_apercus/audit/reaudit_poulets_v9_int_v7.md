# Audit complet F+1 a F+10 : poulets ext v9 et int v7 (commit b0b5e8e)

Aucune correction, aucun push. Preuves : `reaudit_poulets_v9_int_v7/ext_v9/` et `int_v7/` (composite_gris.jpg, diff.jpg, flux_F9.jpg, defauts/).

## 1. ferme_poulets_ext_v9.png — VERDICT : A CORRIGER (0 critique, 1 majeur de coherence ext/int ; reste LIVRABLE-proche)

**Diff vs v8 [MESURE]** brut 0,66 % ; seuil 12 : 0,61 % ; seuil 24 : 0,57 % ; seuil 48 : 0,52 % ; bbox (772,474)-(1567,1069). `diff.jpg` : seul changent les 3 cabanes (2 trappes + 2 rampes chacune) et 3 rampes du pignon ; batiment, parc, camion et poules inchanges.

**F+9** : 3 cabanes avec 2 trappes et rampes en bois chacune, poules qui montent/descendent (`defauts/cabane_x6.jpg`) : PASS pour les cabanes. 3 trappes + rampes en bois sur le pignon cote emballage, poules dessus (`defauts/pignon_trappes_x4.jpg`) : lisibles, mais voir coherence.
**MAJEUR coherence ext/int (reponse a la question du producteur : OUI, c'est un defaut)** : le pignon visible a l'exterieur est le pignon du cote emballage ; a l'interieur cette extremite est occupee par la salle d'emballage et la chambre froide sur toute la largeur du batiment (`int_v7/flux_F9.jpg`). Les 3 trappes du pignon donneraient donc dans une salle d'emballage (poules a cote de la calibreuse et des cartons : absurde sanitairement) et n'ont aucun equivalent a l'interieur ; les trappes interieures sont sur le mur du fond, qui est cache a l'exterieur par le toit. Reco : soit deplacer les 3 trappes sur le mur cote parc (et les montrer via un pignon/toit en cutaway ou une vue du mur), soit reserver au pignon une travee poules (cloison, couloir de 3-4 m) dans le plan interieur, soit retirer ces trappes du pignon et ne garder que les cabanes.
**F+10** : meme batiment que v8 (≈ 44 x 12 m, u ≈ 20,6 px/m, poule ≈ 0,43 m) : PASS. Mineurs : rampes ≈ 3,5 m de long (ordre de grandeur x2 vs une rampe de trappe, ≈ 1-2 m) et trappes ext ≈ 1,15 m de large contre ≈ 1,6 m a l'interieur (x1,4, +-25 %).
**Qualite AAA** : trappes et rampes detaillees (volets, bois, ombre), poules reparties sur les rampes ; restent les mineurs du v8 (herbe lisse/floue, anneaux de poules, frange de pixels de cloture, ouvriers ≈ 1,36 m).

## 2. ferme_poulets_int_v7.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; reserves mineures)

**Diff vs v6 [MESURE]** brut 0,52 % ; seuil 12 : 0,38 % ; seuil 24 : 0,34 % ; seuil 48 : 0,30 % ; bbox (717,309)-(2049,1031). `diff.jpg` : seules changent 3 zones du mur du fond (les 3 trappes) ; rangees, ouvriers, emballage inchanges.
**F+9** : mon majeur v6 (aucune trappe vers le parcours) est CORRIGE : 3 trappes visibles dans le mur du fond (cadre bois, volet gris, exterieur vert visible, rampe interieure en bois) avec 1 a 2 poules sur chaque rampe (`int_v7/defauts/trappe1_x2.jpg`, `trappe3_x2.jpg`) ; flux d'oeufs tapis -> emballage et circulation humaine inchanges. Reserves mineures : les 3 autres trappes annoncees (6 au total) ne se voient pas (masquees par les rangees) donc la correspondance 6 ext / 6 int n'est pas verifiable ; la 3e trappe est collee a la cloison de la salle d'emballage ; l'ouverture de ≈ 1,6 m est large pour une trappe.
**F+10** : batiment ≈ 41 x 13,5 m (u ≈ 51 px/m, humain 90 px) cohérent avec l'exterieur ≈ 44 x 12 m : PASS.
**Qualite AAA** : style homogene, trappes bien integrees (ombre, bois), aucune regression ; mineurs v6 inchanges (poule sur le rateau, sprites repetes, oeufs gros).

F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS ; F+5 PASS ; F+6 PASS ; F+7 PASS ; F+8 PARTIEL ; F+9 PASS (int) / majeur coherence (ext) ; F+10 PASS.
