# AUDIT FLUX - COMMERCES (famille `commerces`, `final_hd/`)

Auditeur independant, critere unique : « credible face a un jeu AAA actuel (Anno 1800, Cities: Skylines II) », ville COHERENTE.
Aucun fichier du jeu ni du lot modifie, aucun push. Planches de travail (hors depot) :
`/tmp/claude-0/s/008671911035/scratchpad/planche_audit_commerces_vert.png` et `..._sombre.png` (3 references acceptees + 10 commerces, meme echelle), comparatifs gabarit/sprite dans `/tmp/claude-0/s/008671911035/scratchpad/c/`.

## 0. Methode et limites

- Source : snapshot du depot dans le conteneur (`tools/factory_ai/flux_tout/travail/final_hd/`). device-110 (qui fait tourner le lot) n'etait pas joignable : tout ce qui a ete accepte apres ce snapshot n'est pas audite. `etat_familles.txt` : commerces = 10 ok / 4 a_revoir (bou3_a, bou3_b, eq_marche_a, eq_marche_b : absents de `final_hd/`, donc non audites) / 1 a_faire.
- Les 10 « ok » sont : aaa_bou3_c, aaa_bou3_d, aaa_eq_agence_a, aaa_eq_agence_b, aaa_eq_hyper_a, aaa_eq_hyper_b, aaa_eq_mall_a, aaa_eq_super_a, aaa_eq_super_b, aaa_rap4_co_a. (Pas d'`aaa_eq_marche*` ni d'`aaa_bou*` autre que c/d en `final_hd/`.)
- Chaque sprite : lu a 100 % cote a cote avec son gabarit Blender (`gabarits/*_gab.png`), compose sur vert herbe, puis zooms x1,5-x2,5 sur devantures/parkings ; planche d'ensemble sur vert ET gris sombre (~45 % = lecture « echelle jeu »). [OEIL] sauf mention [MESURE].
- Ce n'est PAS la lecture tuile par tuile de `auditer_tuiles.py` : audit visuel cible severe, pas validation LIVRABLE au sens du protocole.
- Le QC automatique du lot (`etat.json`) a valide tous ces sprites (iou 0,97-0,99, texte_n = 0). Ses mesures ne voient pas les defauts ci-dessous : voitures fondues en blocs, vitrines perdues, devanture non lisible. Il faut un QC « fonction/objet » en plus.

## 1. Defauts transversaux a la famille

1. **Voitures du parking = blocs/escaliers en beton** (hyper_a, hyper_b, mall_a, super_a ; en partie super_b). Le gabarit contient des voitures low-poly ; FLUX les rend en marches de beton gris/blanc/bleu a angles vifs, sans roues ni vitres. Visible des 45 %. Defaut le plus voyant de la famille, et incoherent avec la future « ville vivante » qui dessine de vraies voitures.
2. **Devantures non lisibles quand le gabarit n'a pas de vitrine** : agence_a, agence_b (rez-de-chaussee en panneaux/briques aveugles), super_a (vitrines a lames verticales devenues mur). Un commerce AAA se reconnait a ses vitrines et a son enseigne ; ici on lit « immeuble avec rez aveugle ». Le gabarit lui-meme est pauvre : le defaut est autant en amont (Blender) que FLUX.
3. **Pseudo-texte** (bou3_d) : enseigne doree avec lettres inventees (« IIIIII / GYEK:OMMNA »). Pas lisible, pas de marque, mais lit comme du faux texte a x2,5. Bou3_c : bandeau avec traces illisibles, inoffensif.
4. **Derive de couleur par rapport au gabarit** : bou3_d (stuc bleu-gris + store jaune -> creme/vert menthe + store vert rouille), agence_a (creme -> turquoise delave), rap4_co_a (mur droit brique brune -> brique gris anthracite), hyper_a/super_a bandeaux bleu/rose delaves. Le gabarit est le contrat de palette ; le lot l'a rompu plusieurs fois (le QC `teinte_conservee` a passe a 0,68-0,85).
5. **Patine uniforme « tampon »** (taches de rouille/coulures blanchatres repetees) : meme famille que sur maison/bureaux/tour, donc coherent, mais sur les grandes surfaces (murs aveugles des grandes surfaces, toits plats) elle devient un bruit sale tres « IA ». Les toits plats sont tres propres comme texture mais ternes (gris beton), sans vie.
6. **Taches/flaques rectangulaires** sur les parkings (hyper_b, super_b) : rectangles plus clairs/sombres qui lisent comme un patch de texture, pas une flaque.
7. **Alpha / detourage** [OEIL] : propre sur vert et sur gris sombre, pas de halo gris, pas de panneau de fond (progres net vs vaches). Seuls defauts : bords de trottoir legerement frises/escalier (bas droit de bou3_c, bord droit des grandes surfaces), invisibles a l'echelle jeu. Pas d'ombre au sol dans l'alpha (a fournir a part).
8. **Lisibilite a ~792 px / 45 %** : les petits immeubles de coin (bou3_c, rap4_co_a) restent lisibles et identifiables (store + cagettes de fruits). Les grandes surfaces deviennent des boites grises : seule l'enseigne sur mat (rose/bleu/ocre) et l'auvent les distinguent, et ce sont justement ces elements qui ont ete delaves.
9. **Fonction** : aucun logo de marque, aucun texte lisible (conforme). Mais aussi aucun element de fonction fort (pas de caddies, pas d'etals, pas de clients, pas de livraison), a part les cagettes des immeubles de coin.

## 2. Notes par sprite

### aaa_bou3_c - 7,5/10 - GARDER
Immeuble de brique 3 etages, toit tuiles, store vert a bandes, deux cagettes de fruits, arbuste. Fidele au gabarit (forme, baies, store, cagettes), palette tres proche des references (soleil chaud de gauche, ombres a droite, meme trottoir). Matiere brique/pierre/tuile credible a 300 %, reflets de vitres plausibles, patine mesuree. Fonction lisible grace au store et aux fruits ; la vitrine est en fait un panneau brun avec petite baie a rideau (vitrine sous-dimensionnee), la porte est peu lisible. Defauts mineurs : fenetre de la face gauche sans verre reflechissant, bords de trottoir frises. C'est le meilleur commerce, au niveau de la maison (8) a peine en dessous.

### aaa_rap4_co_a - 7/10 - GARDER (reserve)
Immeuble 4 etages, toit pyramidal ardoise, balcons, clim, store rouge a bandes, cagettes, 1-2 fenetres allumees : narration la plus riche du lot (cote bureaux 7,5). Defaut : le mur de droite est devenu brique gris anthracite alors que la gauche reste brune (gabarit brun partout) ; effet « deux batiments colles » = patchwork, atenue par l'ombre mais visible sur la planche. Parapet blanc tres sale (taches rouille uniformes). Devanture lisible (store, vitrine, cagettes). Une passe de teinte sur le mur droit (retouche locale) suffirait.

### aaa_bou3_d - 6,5/10 - RETOUCHER
Meme famille que bou3_c en facade creme/menthe, balcons filants, clim, toit-terrasse avec grosse boite et cheminee. Bien fait, mais : enseigne avec pseudo-lettres inventees (a masquer/rendre vide), store jaune du gabarit devenu vert rouille tres sale (le rez parait abandonne, vitrine sombre), mur gauche creme / droit menthe (changement de teinte au coin, accepte car lumiere, mais appuye), grosse boite blanche de toiture sans rapport avec un commerce, ~11 ouvertures inventees (QC : 22 %). Credible, mais « fonctionnellement » moins un commerce que bou3_c.

### aaa_eq_mall_a - 6,5/10 - RETOUCHER
Le plus architectural des grands formats : double hauteur vitree, pilastres en pierre, vitrage sombre reflechissant correct, arbres, file de places de parking. Qualite matiere bonne, pierre fissuree plausible. Defauts : 4 voitures = blocs bleus/gris en escalier (voir transversal 1), deux grands panneaux lavande (hors palette de la ville, a reteinter en neutre/ocre), panneau lavande en saillie sur toit sans lecture d'enseigne, face droite = vitrages quasi noirs, un peu « bureau ». Lit comme « centre commercial/ bureaux modernes », acceptable.

### aaa_eq_super_b - 5,5/10 - RETOUCHER
Hall vitre en entree sous petit toit pointe, shed-roof en gradins, pylone d'enseigne, quai a gauche. Fidele au gabarit, glace credible. Defauts : voitures en pavés gris-vert (4 blocs, une disparue : la rouge du gabarit), grande masse de mur blanc/gris aveugle cote droit, porte de service minuscule, flaque rectangulaire, pylone d'enseigne vide, bandeau turquoise faible. Lit « entrepot avec entree vitree » plus que « supermarche ».

### aaa_eq_hyper_b - 5/10 - RETOUCHER (lourd)
Meme volume que super_b en blanc casse, plus grand. Entree vitree lisible, sheds, parking marque. Defauts : 4 voitures = blocs d'escalier blancs colles au mur (illisibles, ils semblent faire partie du batiment), tache sombre rectangulaire sur le parking, mur aveugle immense et plat, bandeau ocre decoratif sans fonction, pylone beige vide. Fonction hypermarche peu convaincante.

### aaa_eq_agence_b - 5/10 - REGENERER (apres correction du gabarit)
Immeuble brique, toit ardoise a quatre pans, 3 cheminees, auvent rose sur poteaux. Haut du batiment tres bon (matiere brique/ardoise, cheminees). Mais : rez-de-chaussee en briques sans aucune vitrine (le gabarit n'en avait pas), un seul vantail beige, auvent sans devanture derriere : on lit « passage couvert », pas « agence » ; mur gauche partiellement crepi blanc (bande creme sur 2 etages, aspect patchwork) ; auvent rose tres plat. A refaire avec un rez vitre dans le gabarit.

### aaa_eq_super_a - 4,5/10 - REGENERER
Boite blanche, bandeau rose/rouge, grand auvent, parking. Bonne lumiere et matiere de toit, mais : trois voitures = blocs beton blancs fissures (une sous l'auvent, blocs en escalier devant le pylone), vitrines a lames du gabarit devenues mur plat beige, bandeau rose lave/violace, mur droit tres sale, enseigne en pylone vide. Pas un supermarche lisible ; la plus proche de la maquette d'architecte.

### aaa_eq_agence_a - 4,5/10 - REGENERER (apres correction du gabarit)
Immeuble creme/turquoise a toit-terrasse bordé. Haut propre. Mais le rez entier est une suite de panneaux turquoise sans verre ni porte, aucune enseigne ni auvent : l'immeuble n'a pas de commerce. Teinte creme -> turquoise delave, rouille repetee « en tampon » sur tout le mur, aucune fenetre allumee. Palette plus pale que les references. Fonction illisible.

### aaa_eq_hyper_a - 4/10 - REGENERER
Plus grand format du lot (1204 px). Le gabarit a un bandeau bleu, une facade vitree a lames et 10 voitures colorees ; le sprite : facade presque entierement beton, vitrine quasi absente, bandeau bleu pale reduit, voitures = marches d'escalier gris beton (cote gauche), une seule voiture lisible sous l'auvent, tres peu de differenciation par rapport a un entrepot ou une usine. Texture de beton tres reussie en soi, mais aspect « bunker industriel » qui contredit la fonction. Le moins lisible comme commerce.

## 3. Synthese

| id | note /10 | verdict |
|---|---|---|
| aaa_bou3_c | 7,5 | GARDER |
| aaa_rap4_co_a | 7 | GARDER (reserve : teinte mur droit) |
| aaa_bou3_d | 6,5 | RETOUCHER (enseigne, store, boite de toit) |
| aaa_eq_mall_a | 6,5 | RETOUCHER (voitures, lavande) |
| aaa_eq_super_b | 5,5 | RETOUCHER |
| aaa_eq_hyper_b | 5 | RETOUCHER (lourd) |
| aaa_eq_agence_b | 5 | REGENERER (gabarit : rez vitre) |
| aaa_eq_super_a | 4,5 | REGENERER |
| aaa_eq_agence_a | 4,5 | REGENERER (gabarit : rez vitre + enseigne) |
| aaa_eq_hyper_a | 4 | REGENERER |

Aucun sprite ABANDONNE. Moyenne famille : 5,6/10 (immeubles de coin 7,0 ; grandes surfaces/agences 4,9).

## 4. Note globale de la famille : 5,5/10

- **Deux populations** : les immeubles de coin avec commerce au rez (bou3_c, bou3_d, rap4_co_a) sont au niveau de la maison/bureaux (7-7,5) ; les « equipements » (agences, supermarches, hyper, mall) sont a 4-6,5 : forme conforme au gabarit mais fonction non lisible et voitures degenerees.
- **Cause racine double** : (a) gabarits Blender des commerces equipements trop pauvres (rez aveugles, pas d'enseigne, vitrines en lames), FLUX ne peut pas inventer une devanture sans casser le QC « ouvertures inventees » ; (b) prompt/denoise qui detruit les petits objets (voitures) en les confondant avec du beton. Remarque : les voitures du gabarit ne devraient pas etre cuites dans le sprite si la ville dessine ses propres voitures (`?vie=1`) ; mieux vaut les retirer du gabarit et laisser un parking vide marque.
- **Coherence avec le reste de la ville** : lumiere (soleil bas chaud de gauche, ombres a droite), trottoir granit, patine : COHERENTS avec maison/bureaux/tour. Palette : les immeubles de coin s'integrent (brique/creme/menthe, meme famille que hab_an/police). Les grandes surfaces sont plus ternes, tres grises/blanches, avec des accents delaves (rose, lavande, turquoise) : elles font « zone commerciale generique » et jurent legerement par leur desaturation face a la maison terracotta ; elles ne sont pas contradictoires mais restent le maillon faible. L'empreinte est aussi differente (1100-1200 px de large contre 888) : a verifier cote jeu (taille de tuile).
- **Face a l'AAA** : bou3_c / rap4_co_a pourraient figurer dans un Anno 1800 a zoom moyen ; aucun grand magasin ne le pourrait en l'etat (aucune vie : pas de clients, de caddies, de vehicules lisibles, de livraisons ; pas de calque d'emission pour la nuit ; devantures vides).

## 5. Actions recommandees (ordre de priorite)

1. Retirer les voitures du gabarit des grandes surfaces (parking vide marque) ou leur donner un rendu proprement separe ; regenerer hyper_a/b, super_a/b, mall_a.
2. Refaire les gabarits agence_a/agence_b (et super_a) avec rez entierement vitre, porte, bandeau d'enseigne vide mais sculpte ; puis regenerer.
3. bou3_d : vider l'enseigne (aplat), reteinter le store (jaune du gabarit) ; rap4_co_a : retoucher la teinte du mur droit (brun comme a gauche).
4. Ajouter au QC : detection de « bloc beton » dans les zones voitures, et ouvertures de rez perdues au-dela de 15 % (rejeter), plus ecart de teinte par face.
5. Garder bou3_c tel quel ; fournir ombre au sol et calque nuit a part.
