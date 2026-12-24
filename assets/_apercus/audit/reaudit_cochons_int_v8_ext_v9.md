# Audit complet F+1 a F+10 + § 8 AAA : cochons int v8 (46d5bdb) et ext v9 (0575074)

Aucune correction, aucun push. Preuves : `reaudit_cochons_int_v8_ext_v9/{int_v8,ext_v9}/` (composite_gris.jpg, diff, flux_F9.jpg dessine par moi, defauts/). Verificateur du producteur NON utilise.

## Verification du verificateur v9 [MESURE]
`verifier_porcs_v9.py` = v8 + `blobs_porcs` reecrit avec des seuils plus larges (rose L>62 -> 50, a*>12 -> 10 ; brun a*>22 -> 14, L<52 -> 50). La terre du parc a a*≈10 : le risque de faux « porcs » existe, donc le 39/39 ne prouve rien. Mon comptage independant (seuils teinte/saturation sur le PNG, blobs >= 12 px) donne ≈ 50-55 taches de porc dans le parc, coherent avec les 57 annonces et sans declenchement par la terre. Pas de fraude constatee, mais la preuve du producteur est non probante ; mes mesures ci-dessous la remplacent.

## 1. ferme_cochons_int_v8.png — VERDICT : A CORRIGER LEGER (0 critique, 1 majeur leger ; reste tres bon)
Diff vs v7 [MESURE] : 12,3 % brut, 10,0 % au seuil 24, bbox (79,161)-(1215,755) : tous les porcs sont regeneres + portes ajoutees ; murs, enclos, ouvriers inchanges.
**Portes (priorite de Remy) : PASS, bien lisibles a 100 %** (`defauts/porte_service_sas_x4.jpg`, `tri_quai_x3.jpg`, `rideau_pignon_x6.jpg`, `parc_fond_couloir_x4.jpg`) : double porte de service au fond avec hublots, barres et bloc « sortie » ; sas avec pediluve vert, marquage jaune et portique ; 14 portillons barreaudes a loquet jaune sur l'allee ; porte de tri coulissante sur rail a l'entree du parc paille ; portique de quai (feux, butoirs, pont) ; rideau a lanieres dans le pignon, meme coin et meme largeur (≈ 1,5 m) que la trappe ext v9 (porte alignee OK a +-25 %). Defauts : portillons petits (≈ 0,9 m) et presque tous fermes (1 porc seulement franchit une porte) ; portique du sas = cadre sans battant.
- F+9 PASS (`flux_F9.jpg`) : portillon -> allee pleine largeur sans impasse -> sas / tri / quai -> rideau du pignon ; 2 porcs vers le rideau.
- F+10 [MESURE +-25 %, u ≈ 23 px/m d'apres vet/ouvriers 39-41 px = 1,75 m] : porcs ≈ 1,5 m (OK), humains 1,75 m (OK), batiment ≈ 41 x 15 m (= ext). **MAJEUR leger** : ouverture du quai ≈ 8 m de large dedans (posts 721-897) contre ≈ 4,3-4,6 m pour la porte du quai de l'ext (x 1,8) ; position approximativement coherente (a 1,6-9,5 m du pignon dedans, 4-8,5 m dehors).
- Recos de mes audits v7/v8 : porcs nets et varies FAIT (10 robes, tetes/oreilles/pattes lisibles, aucune fusion ; poses repetees visibles mais mineures) ; sol nu du fond FAIT (paille) ; jet d'eau FAIT (filet, eclaboussures, flaque) ; enclos propres/sales, auges garnies, 6 humains actifs : OK.
- AAA § 8 [OEIL + MESURE grossiere sur fond gris, a calibrer] : A/B/C bons ; C sur D3 (plage dynamique 0,49 < 0,60) et J1 (neutres 75 % car fond) ; pas de calque d'emission, lumiere interieure plate (D5), aucun reflet sur la dalle humide hors flaques : « acceptable », pas encore Anno.
Mineurs : 22 sprites de porc recycles (pas de doublon exact, poses voisines), enclos du fond tous a robe claire, jet et tuyau sur le mur un peu raides.
F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS ; F+5 PASS ; F+6 sans objet ; F+7 PASS ; F+8 PASS ; F+9 PASS ; F+10 FAIL leger (quai).

## 2. ferme_cochons_ext_v9.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; reserves mineures)
Diff vs v8 [MESURE] : 2,0 % au seuil 24, 12 730 px ; **batiment inchange** (toit : 867 px = porcs de l'abri ; facade 232 px = ouvriers) ; changements reels = porcs du parc, ouvriers, trappe et flexible (`diff_v8.jpg`).
- Recos de mon audit v8 : porcs plus nets FAIT en grande partie (15 x 12 px, oreilles/pattes visibles, 4 poses, couches hors abri) ; ouvriers -20 % FAIT (≈ 20 px = 1,75-1,85 m a u ≈ 11) ; trappe lisible FAIT (12 x 24 px, cadre clair, panneau bleu a fleche, rampe, 1,5 x 2,4 m) ; flexible : arche au-dessus de la cloture FAIT (mais s'arrete sur un petit coffret au pied du silo : raccord a peine lisible, mineur) ; ouvrier du quai a la planchette, ouvrier de benne pieds visibles FAIT.
- F+9 PASS (`flux_F9.jpg`) : parc -> portail -> couloir clos -> rampe -> trappe ; aligne avec le rideau de l'int v8. **Defaut de finition** : les 3 porcs du couloir sont etires horizontalement, sans pattes lisibles (`defauts/couloir_porcs_x8.jpg`), nettement moins bien que ceux du parc (mineur eleve).
- F+10 PASS [+-25 %, u ≈ 11] : porcs ≈ 1,4 m (0,95 x), ouvriers ≈ 1,8 m, rapport porc/humain ≈ 0,8 (corrige : v8 etait 0,45-0,5), batiment ≈ 41 x 15 m = int.
- AAA § 8 : porcs de parc OK mais 2 robes seulement (rose, roux) ; 4 auges identiques copiees (doublons exacts) ; toit gris uni, citerne tres inox, parc tres plat (aucune flaque, peu d'herbe) ; plage dynamique 0,51 (C sur D3) : « acceptable ».
F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS ; F+5 PASS ; F+6 PASS ; F+7 PASS ; F+8 PARTIEL ; F+9 PASS ; F+10 PASS.

## Reco pour le tour suivant
1. Int : reduire l'ouverture du quai a ≈ 4,5 m (ou elargir la porte ext) pour que les deux soient le meme objet ; montrer 3-4 portillons ouverts avec porcs qui les franchissent.
2. Ext : regenerer les 3 porcs du couloir (memes sprites HD que le parc), ajouter une 3e robe, quelques flaques dans le parc.
3. Anno : lumiere chaude/ombre froide a l'interieur, reflets sur la dalle mouillee, calque d'emission.
