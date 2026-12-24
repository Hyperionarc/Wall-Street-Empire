# Audit complet F+1 a F+10 + § 8 AAA : poulets ext v11 et int v8 (commit bfd8af3)

Aucune correction, aucun push. Preuves : `reaudit_poulets_ext_v11_int_v8/{ext_v11,int_v8}/` (composite_gris.jpg, diff.jpg, defauts/ : paires v10|v11 et v7|v8). Mesures personnelles, rien repris du producteur.

## Diffs [MESURE]
- **ext v11 vs v10** : 12,0 % brut, 8,4 % au seuil 24, bbox (371,286)-(1985,1112) = **toute la pelouse retexturee** ; `diff.jpg` : toit, murs, facade, silo, route, parking intacts (0 pixel modifie sur le toit et les murs). Les 3 cabanes et leurs **6 trappes** sont identiques (cadres et rampes superposables, `defauts/cabane1_v10_v11_x4.jpg`, `cabane3_...`) ; seuls l'herbe et les poules autour changent. Autres changements reels : ouvrier de quai (transpalette), ouvriers du parc, tracteur/silo. **Silhouette alpha modifiee de 1 126 px = coin haut-droit** (voir defaut 1).
- **int v8 vs v7** : 0,39 % au seuil 24, alpha identique ; changements = oeufs des 8 tapis, tenues/casques, poule du rateau, ouvrier d'emballage ; structure, trappes du mur du fond, murs, nids et salle d'emballage inchanges.

## 1. ferme_poulets_ext_v11.png — VERDICT : A CORRIGER LEGER (0 critique, 1 majeur leger)
**Majeur** : coin haut-droit du parc, (1880-1980, 685-750) : la cloture s'arrete et est remplacee par une masse vert sombre floue au contour irregulier (silhouette modifiee, `defauts/coin_haut_droit_v10_v11_x4.jpg`) ; en v10 la cloture etait presente (avec quelques pixels de frange). Le producteur parle de « flou », c'est un morceau de cloture manquant (« cloture propre » non atteinte sur ce coin ; le reste de la cloture est propre, `cloture_v10_v11_100pct.jpg`).
Recos de mon audit v10 :
- herbe texturee : FAIT (brins, fleurs jaunes/blanches, plaques de terre sous les nourrisseurs, `herbe_v10_v11_x4.jpg`) ; la teinte n'est pas plus jaune [MESURE : teinte moyenne 85,5 -> 83,4 deg, saturation 0,276 -> 0,272, luminosite 0,661 -> 0,649]; reserve : grain « stries verticales » un peu pixelise a 400 %, lisible comme herbe a 100 % ;
- groupes de poules irreguliers : FAIT (plus d'anneaux autour des nourrisseurs, poules dispersees) ;
- ouvriers 1,75 m varies : PARTIEL. Ils sont plus grands et plus varies (gilets bleu / orange / vert, casques blanc/jaune) mais [MESURE u ≈ 21,8 px/m d'apres le camion de 9,5 m] ≈ 42-47 px soit ≈ 1,9-2,2 m (x1,1-1,25 trop grands) : mineur ;
- ouvrier de quai actif : FAIT (tire un transpalette charge a la porte, second ouvrier tient un carton, `quai_v10_v11_x3.jpg`) ;
- ouvriers en double : FAIT (sprites differents partout).
F+9 PASS (6 trappes / rampes inchangees) ; F+10 PASS (batiment inchange, poules ≈ 0,4-0,5 m) hors ouvriers (mineur). F+1 a F+8 PASS (F+8 partiel : peu de details de vie en facade). AAA § 8 [OEIL] : net progres sur la pelouse (G3, C2), « acceptable » ; toit gris uni et facade sobre inchanges.

## 2. ferme_poulets_int_v8.png — VERDICT : LIVRABLE (0 critique, 0 majeur)
Recos de mon audit int v7 : poule sur le rateau retiree FAIT (le rateau repose sur la brouette, `rateau_v7_v8_x3.jpg`) ; oeufs plus petits FAIT (≈ 7 px au lieu de ≈ 11, `oeufs_tapis_v7_v8_x4.jpg`) ; reserve mineure : encore ≈ 3x la taille reelle, choix de lisibilite ; tenues differentes FAIT (casques blanc, bleu, jaune ; gilets vert, orange, bleu ; pantalons noir, kaki, bleu ; `emballage_v7_v8_x3.jpg`, `ouvrier_gauche_v7_v8_x4.jpg`). Trappes du mur du fond, murs, nids : identiques a v7. F+9 / F+10 PASS comme v7 (coherent avec l'ext). F+1 a F+8 PASS. AAA : acceptable haut, pas de regression ; mineur : lumiere interieure toujours plate, quelques ouvriers encore proches (orange + casque jaune).

## Reco
Ext : restaurer la cloture du coin haut-droit (copier la v10) ; reduire les ouvriers de ≈ 12 % (≈ 38 px).
