# Audit complet F+1 a F+10 + § 8 AAA : cochons int v9 (726a0db) et ext v10 (72ad80d)

Aucune correction, aucun push. Preuves : `reaudit_cochons_int_v9_ext_v10/{int_v9,ext_v10}/` (composite_gris.jpg, diff.jpg, flux_F9.jpg, defauts/). Mesures independantes du verificateur producteur.

## Mes defauts v8/v9 : etat
| Defaut | Statut | Mesure / lecture |
|---|---|---|
| Quai int 8 m vs ext 4,5 m (majeur v8) | CORRIGE | portique int : poteaux a ≈ 88 px, u ≈ 23 px/m => ≈ 4,3 m [MESURE ±25 %] ; porte ext ≈ 4,5 m |
| Portillons ouverts avec porcs qui les franchissent | CORRIGE (reserve) | portillons agrandis (≈ 1,0 m, lisibles a 100 %) ; 2 verifies a x8 : battants ecartes, porc au droit de l'ouverture (`defauts/gates_open_x8.jpg`, `gate_droite_x8.jpg`) ; le porc passe en partie derriere les barreaux (ordre de calque) |
| Porcs du couloir ext | PARTIEL | plus etires ni lisses, mais 4 petits porcs roses a moitie caches par les lisses semi-transparentes, un coupe au bord ; peu lisibles (`defauts/couloir_porcs_x8.jpg`) : mineur |
| 3e robe, flaques, auges differenciees | CORRIGE | robe pie (creme/noir) visible, 9 flaques gris-bleu, 4 auges (galva, rouille, vert-gris, sombre) ; sol avec relief et plaques de boue (`defauts/parc_x3.jpg`) |
| Plage dynamique >= 0,60 | CORRIGE [MESURE metriques_aaa.py] | int 0,622 ; ext 0,624 (v8/v9 : 0,49 / 0,51) |

## Geometrie du batiment ext apres etalonnage [MESURE]
Silhouette alpha identique a v9 (1 px de difference, bbox (32,130)-(993,617) identique). Correlation des gradients v9/v10 : toit 0,92, facade+murs 0,96, silos+pignon 0,92, parking+route 0,97 (v10 vs rendu avant etalonnage du producteur : 0,96-0,98). Luminance moyenne -15 % (toit 141 -> 120). Diff pixel 34,7 % au seuil 24 = changement colorimetrique global, pas de geometrie deplacee. Le batiment n'est pas altere.

## 1. ferme_cochons_int_v9.png — VERDICT : LIVRABLE (0 critique, 0 majeur)
Geometrie inchangee, portes toutes presentes et lisibles (service, sas, 14 portillons, tri coulissant, quai 4,3 m, rideau du pignon = trappe ext). F+9 PASS ; F+10 PASS (porcs ≈ 1,5 m, humains 1,75 m, quai = ext, batiment ≈ 41 x 15 m = ext) ; F+1 a F+8 PASS.
AAA § 8 [OEIL] : net progres, 4 appliques avec poches de lumiere chaude, ombre froide, ecran/feux/panneau « sortie » emissifs, reflets sur dalle mouillee, vignettage : « acceptable » haut (D3 en B, 0,62 < 0,80 Anno). Mineurs : porcs toujours 22 sprites aux poses voisines ; lumiere post-traitee 2D (poches non liees au mur) ; portiques sans battant.

## 2. ferme_cochons_ext_v10.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; reserves mineures)
Batiment intact (voir ci-dessus), F+9 PASS (portail -> couloir -> trappe), F+10 PASS (porcs ≈ 1,4 m, ouvriers ≈ 1,8 m), 8 robes, parc vivant et varie. Mineurs : porcs du couloir encore peu lisibles ; scene plus sombre (toit gris uni et citerne inox inchanges) ; flaques un peu « decoupees » (bord franc) ; F+8 PARTIEL (peu d'ouvriers hors parc).
AAA § 8 : « acceptable » haut (plage 0,62, halo de la trappe, reflets sur flaques), pas encore Anno (toit plat, pas de calque nuit livre).

## Reco
Ext : regenerer les porcs du couloir plus gros ou elargir le couloir ; int : passer les porcs de portillon devant le battant. Anno : calque nuit pour les appliques/halos, mais rien ne bloque la livraison.
