# Audit complet F+1 a F+10 + qualite AAA : bovins ext v7 et int v8 (commit 362d4dd)

Aucune correction, aucun push. Preuves : `reaudit_laiterie_v7_v8/{ext_v7,int_v8}/` (composite_gris.jpg, flux_F9.jpg, defauts/) ; preuves du producteur relues : `laiterie_v8/` (flux, schema, plan).
Diffs : les deux scenes sont **entierement nouvelles** (ext v7 vs v6 : 98 % des pixels differents au seuil 24 ; int v8 1440 x 720 contre 1280 x 800 en v7, diff impossible) : pas de diff utile ; comparaison par rapport a mes defauts du tour 3.

## 1. ferme_bovins_ext_v7.png — VERDICT : LIVRABLE (0 critique, 0 majeur ; reserves mineures)
- F+9 PASS : couloir cloture du pignon sud depuis la porte de l'etable vers un paddock avec portail a deux battants, abreuvoirs, vaches dedans ; grandes portes de l'etable visibles sur la facade ; camion-citerne a la salle de lait ; veaux presents dans et devant les 6 niches (reco tour 3 faite).
- F+10 PASS limite [MESURE approchee +-25 %, u ≈ 8 px/m d'apres les vaches] : etable ≈ 47 x 28 m contre 42 x 26 m annonce (≈ +12 %) ; camion ≈ 1,35 x trop grand vs les vaches (u camion ≈ 10,8) ; ouvriers ≈ 1,5 m (x0,85).
- Recos du tour 3 : fosse sans reflet FAIT (bassin sombre uni, un peu plat) ; cloture plus homogene (lisses metal grises) FAIT ; niches avec veaux FAIT.
- Mineurs AAA : frange de pixels/trous blancs sur le bord droit de la parcelle (decoupe, `flux_F9.jpg` croix 1) ; pre du haut vide (aucune vache hors du paddock) ; toit gris uni tres grand, facade peu animee.

## 2. ferme_bovins_int_v8.png — VERDICT : A CORRIGER (3 critiques, 2 majeurs)
**Progres reels** (mes priorites v7) : 104 logettes sur 4 rangs, tetes au cornadis et arrieres vers des allees de raclage claires (aucune vache dos au mur plein), allee de bout et passages transversaux, aire d'attente 10 x 11 m avec entree unique, carrousel, couloir de retour, portails ; flux de bout en bout lisible (aller par le sud, retour par le haut) : F+9 sur la **circulation** PASS. Etable ≈ 37-41 x 19-21 m (u ≈ 15-17 d'apres les humains).
**CRITIQUES** (`flux_F9.jpg`, `defauts/`) :
1. Ouvrier debout sur le linteau du portique bleu a l'entree du couloir de retour (~(613,235)) : levitation (F+2) (`portique_ouvrier_x6.jpg`).
2. Vache a cheval sur le portique, pattes dans le vide (~(630,262)) (idem).
3. Amas de 4-6 vaches aux corps fusionnes dans les blocs de logettes (~(585,360), ~(705,440)), tetes/pattes non separables ; densite deja forte et sprites qui se chevauchent a 50 % (`amas_vaches_x6.jpg`). Le carrousel desserre n'est que partiellement obtenu (vaches de gauche encore en contact).
**MAJEURS** : (a) taches brunes pixellisees a bords en escalier (dithering) sur la paille et les allees, ~(900,415), ~(760,490) (`brun_pixel_x6.jpg`) ; (b) F+10 : vaches ≈ 1,3-1,6 x trop grandes par rapport aux ouvriers (vache dx ≈ 43 px => u ≈ 20, humain 27 px => u ≈ 15) ; a l'echelle des vaches l'etable ne ferait que ≈ 31 x 16 m contre ≈ 47 x 28 m a l'exterieur : l'interieur « parait » encore 35-45 % plus petit (plus etroit) que l'exterieur, ce que Remy relevait.
**Mineurs** : troupeau tres dense (aucune vache couchee dans les logettes), poses repetees, cuves de lait OK, jauges nettes.
F+1 PASS ; F+2 FAIL (critique) ; F+3 PASS ; F+4 PASS ; F+5 PASS ; F+6 PASS ; F+7 PARTIEL ; F+8 PARTIEL ; F+9 PASS (circulation) ; F+10 FAIL.

## Reco pour le tour suivant
Deplacer l'ouvrier du linteau (ou le sortir du portique) et poser la vache clairement dans le couloir ; desserrer chaque bloc (retirer ≈ 20 % des vaches ou re-composer en sprites separes avec un tri de profondeur) ; remplacer les taches brunes par un masque net ; reduire les vaches de ≈ 20 % ou agrandir les humains pour un seul u (≈ 13 px/m comme annonce).
