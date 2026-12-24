# Audit F+1 a F+10 : ferme_poulets_ext_v10.png (commit 96694c6)

Aucune correction, aucun push. Preuves : `reaudit_poulets_ext_v10/` (composite_gris.jpg, diff_v8.jpg, diff_v9.jpg, defauts/).

## VERDICT : LIVRABLE (0 critique, 0 majeur ; reserves mineures)

**Diff [MESURE]** vs v8 : brut 0,23 % ; seuil 24 : 0,19 % ; seuil 48 : 0,16 % ; bbox (778,480)-(1559,825) = uniquement les 3 cabanes et leurs rampes ; le pignon emballage, le quai, la rampe de quai, le batiment, le parc, les poules et les ouvriers sont identiques a v8 (aucun pixel modifie sous y = 825). vs v9 : 0,53 % au seuil 24, ecart = disparition des 3 trappes/rampes du pignon et retaillage des trappes de cabanes.

**F+9** : les 3 cabanes ont chacune 2 trappes (≈ 0,40 x 0,45 m, tete de poule qui depasse) avec rampes de ≈ 1,5 m, poules dessus (`defauts/cabane_x6.jpg`, `cabane3_x6.jpg`) : lisible, PASS. Le pignon emballage ne montre plus de trappes : plus d'incoherence avec l'interieur (salle d'emballage). **Coherence ext/int** : OUI, coherente. Les trappes d'elevage de l'int v7 (≈ 1,4 x 0,8 m sur le mur du fond) sont sur un mur cache a l'exterieur par le toit ; les cabanes exterieures sont des abris separes du parcours et n'ont pas a les reproduire ; le trajet poulailler -> parcours est demontre par l'int v7 (3 trappes visibles avec rampe et poules) et le parcours est peuple a l'exterieur. **Un int v8 n'est pas necessaire.** Reserve mineure : la face du batiment cote parc etant cachee, les trappes de l'elevage ne se voient pas de l'exterieur (a montrer si une vue du mur cote parc est un jour produite).
**F+10** : batiment inchange (≈ 44 x 12 m, u ≈ 20,6 px/m), trappes de cabane a l'echelle poule (≈ 0,4 m), rampes ≈ 1,5 m : PASS (corrige les ≈ 3,5 m de v9).
**Qualite AAA** : cabanes bien detaillees (bois, volets, ombre, poules sur les rampes), pas de regression ; mineurs v8 inchanges (herbe lisse/floue, grappes en anneau autour des nourrisseurs, frange de pixels de cloture, ouvriers ≈ 1,36 m). F+1 a F+8 : PASS comme v8 (F+8 partiel).
