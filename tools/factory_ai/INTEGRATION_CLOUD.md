# Intégration des sprites cloud d'intérieur (lot i1) et des troupeaux (lot f2) — PLAN, rien n'est branché

Rédigé le 2026-12-12. Règle de la mission : `game.template.html` et `dist/` NON modifiés ; les sprites Mac (`assets/factory_hd/`, `assets/phase2_hd/`) NON écrasés. Tout est dans `assets/factory_hd_cloud/` et `assets/phase2_hd_cloud/`. Contrat de sortie inchangé : `<nom>.png` + `ombres/<nom>.png` + `ancres.json`.

Planche avant/après : `assets/factory_hd_cloud/_apercus/interieur_coherence_avant_apres.png`
Démo troupeaux : `assets/phase2_hd_cloud/_apercus/demo_troupeaux.png` (et `demo_troupeau_<espece>.png`).

## 1. Écarts constatés intérieur (Mac) / extérieur (cloud validé)

| Élément | Intérieur Mac | Extérieur cloud (référence) |
|---|---|---|
| Ouvriers | raides, bas-poly, couleurs plates saturées, planche 512×200 | rendu 3D réaliste, matières, ombre douce |
| Convoyeurs | dalle lisse unie, liserés jaunes | rouleaux, châssis, boulons, usure |
| Murs / coins | blocs gris plats | bardage acier nervuré, soubassement béton, bandeau vitré |
| Bureau vitré, mobilier | « jouet » vectoriel, aplats | matières nommées (bois, verre teinté, acier) |
| Sol d'atelier / herbe | herbe verte plate saturée (#67ad45) et dalle claire unie | herbe olive terne texturée (124,147,60), sols à grain |
| Arbres / buissons | vectoriels brillants | feuillage 3D réaliste |
| Lumière | uniforme et claire | chaude, venant du haut-gauche, ombres longues |
| Machines (p4a/p4b cloud) | déjà au style de l'extérieur | — (rien à refaire) |

## 2. Ce qui a été produit

### 2.1 Intérieur — `assets/factory_hd_cloud/` (lot i1)
Tous issus du même prompt de genre + `ref` = sprite Mac du même nom : **toile, ancre et largeur identiques** à l'original, donc remplacement nom pour nom sans recalibrage (échelle : `facSpr` garde (tw/2)/(`echelle_px_par_m` || 80) × k).
- Sols (tuiles losange 256×128, ancre (128,128) = pointe basse, raccord sans couture) : `sol_beton_tuile`, `herbe_tuile` (moyenne 117,146,61, à peu près l'herbe de l'extérieur), `sol_epoxy_gris`, `sol_moquette_bureau`, `sol_parquet_bureau`, `sol_asphalte_tuile`.
- Personnages : `ouvrier_gilet_orange`, `ouvrier_gilet_bleu`, `ouvrier_f1`, `ouvrier_h1` (planches de 4 vignettes 128×200 : marche, porte_carton, machine, debout ; pieds à y=163, ancre par vignette (48,155), hauteur debout 158 px) ; `ingenieur_tablette`, `employe_bureau_1_1`, `employe_bureau_2_1`, `employe_bureau_3_1` (128×200, ancre (64,176)).
- Convoyeurs : `convoyeur_droit`, `convoyeur_coin`, `convoyeur_montee`, `convoyeur_vide_droit_nord_est/sud_est`, `convoyeur_vide_coin_ne/nw/se` (+ `sw` : voir « Limites »).
- Murs : `mur_bas_ne/nw/droite/gauche/ouverture_ne`, `coin_mur_n/s`.
- Bureau / mobilier : `bureau_vitre`, `bureau_double`, `table_reunion`, `planche_dessin_bureau_etudes`, `armoire_classeurs`, `imprimante_plotter`, `casiers_vestiaire`, `plante_bureau`, `armoire_commande_machine`, `caisses_composants`, `arbre`, `buisson` (lot i1c).

### 2.2 Fermes à grande échelle (sans animaux) — `assets/phase2_hd_cloud/`
`fchicken`, `fcattle`, `fpig`, `fsheep` : rendu 1024 px, plan qui remplit le cadre (≈ 800 px de large, 3 à 6 fois plus de matière que les anciennes tuiles) : longs bâtiments, silos, camion, enclos vides, abreuvoirs. Anciennes versions avec bêtes : `assets/phase2_hd_cloud/_versions/` (fchicken) et `travail/prev/`.
Ancres : bas du losange, `ancre_x` = largeur/2 (ex. fchicken 804×817, ancre (402,810)).

### 2.3 Bêtes isolées — `assets/phase2_hd_cloud/`
Une planche de 4 poses par espèce, découpée en `<nom>_1..4.png` (+ `<nom>.png` = planche de contrôle) avec ombre `ombres/<nom>_N.png` et ancre aux pieds. Échelle commune par espèce (`echelle_px_par_m` dans `ancres.json`).

| Espèce | Fichiers | Poses (1 à 4) | Taille ≈ (px) | px/m |
|---|---|---|---|---|
| Poule blanche | `poule_blanche_1..4` | debout, marche, picore, de dos | 145×170 | 284 |
| Poule brune | `poule_brune_1..4` | idem | 145×170 | 284 |
| Coq | `coq_1..4` | idem | 157×209 | 280 |
| Vache | `vache_1..4` | debout, … | 298×202 | 100 |
| Porc | `porc_1..4` | debout, … | 212×156 | 119 |
| Mouton | `mouton_1..4` | debout, … | 197×150 | 142 |

Ces sprites sont à grande échelle (source) : le jeu les réduit à la taille voulue sur la parcelle (démo : poule 17 px de large sur une parcelle de 804 px, vache 52, porc 36, mouton 34).

## 3. Combien de bêtes afficher (plan HERD, à brancher plus tard)

Le jeu garde l'effectif réel (gameplay) ; l'écran n'en montre qu'une fraction lisible, tirée au hasard puis stable (graine = id de la parcelle), triée par profondeur (y croissant), distance mini entre bêtes, hors bâtiments (polygones « sol libre » et « exclus » de `demo_troupeau.py`, à refaire si le sprite de parcelle change).

| Espèce | Effectif réel (TYPES / moteur) | Règle d'affichage | Résultat |
|---|---|---|---|
| Poules (`fchicken`) | 1000 à 2000 | `min(300, round(effectif × 0,28))` | 1000 → 280 ; plafond 300 |
| Vaches (`fcattle`) | 8 (moteur : jusqu'à ~2100) | `min(40, effectif)` puis `25 + 15 × log` au-delà | 8 → 8 ; démo 32 |
| Porcs (`fpig`) | 300 | `min(80, round(effectif × 0,25))` | 300 → 75 ; démo 65 |
| Moutons (`fsheep`) | 90 | `min(100, round(effectif × 0,9))` | 90 → 81 ; démo 80 |

Poses : 30 % debout, 35 % marche, 20 % picore/broute, 15 % de dos ; 55 % poules blanches, 40 % brunes, 5 % coqs.
Le branchement (`HERD` dans le gabarit, ligne ~26036 : `fcattle:['vache',20,6,…]` etc.) est HORS mission : à faire par l'équipe jeu en remplaçant le dessin vectoriel par ces sprites avec les règles ci-dessus.

## 4. Plan d'intégration (proposé, non appliqué)

1. Test sans risque : `python3 tools/factory_ai/apercu_interieur.py <dossier_temp>` construit `city_avant.html` / `city_apres.html` hors prod (copie de l'arbre, liens symboliques, `WSE_HD_DIR` fusionné). Ne touche jamais `wall-street-empire/city.html`.
2. Remplacement nom pour nom : copier `assets/factory_hd_cloud/*.png` (+ `ombres/`, `ancres.json`) par-dessus un dossier fusionné `factory_hd` (le build `tools/build.py` lit `WSE_HD_DIR`). Aucun recalibrage : même toile, mêmes ancres, même échelle que le Mac. Sprites jugés moins bons que le Mac : ne pas copier (voir « Limites »).
3. Nouveaux noms à brancher dans `FAC_NAMES` / `facSpr` (ils n'existent pas côté Mac) : sols `sol_*`, `herbe_tuile`, `arbre`, `buisson`, feuilles d'ouvriers supplémentaires (`ouvrier_f1`, `ouvrier_h1`), `convoyeur_montee`. Le build supprime les sprites non cités dans le gabarit : il faut les citer dans `FAC_NAMES`.
4. Sols : dans la page d'aperçu, `herbe_tuile` est déjà prise en compte par le gabarit actuel (la pelouse devient olive texturée, voir la planche) ; les `sol_*` (béton, époxy, moquette, parquet, asphalte) restent à citer dans `FAC_NAMES` / `facTile` (losange 256×128, ancre (128,128)).
5. Lumière (proposition, à tester sur la page d'aperçu) : léger filtre de teinte chaude sur `#bscene` (`sepia(.08) saturate(.9) contrast(1.04)`) pour rapprocher la lumière uniforme de la lumière chaude haut-gauche de l'extérieur ; ombres douces déjà dans `ombres/`.
6. Fermes : les 4 tuiles `f*` (sans bêtes) remplacent les anciennes ; ajouter la couche troupeau (section 3). `fchicken` : mettre à jour la boîte de clic (le sprite est 3× plus grand).
7. Contrôle : le contrôle grep convenu sur `dist`, `assets/glb` et `engine` doit rester vide ; `python3 asset_qa.py` ; poids < 150 Ko (exceptions notées ci-dessous).

## 5. Limites / à savoir
- Poids : `fchicken` 129 Ko ; `fpig` ≈ 156 Ko, `fsheep` ≈ 168 Ko, `fcattle` ≈ 160 Ko (tuiles de ferme à 1024 px, comme d'autres : à signaler, pas de recompression qui dégraderait le rendu).
- `armoire_electrique` : raté (objet coupé par le bord sur les 3 seeds) : on garde celui du Mac, nom non copié.
- `convoyeur_vide_coin_sw` (coin à sommet en haut) : le modèle ne le dessine pas de façon fiable ; le tour 1 donne un coin en « ^ » exploitable mais moins net que les autres : à vérifier en jeu, sinon garder celui du Mac.
- `fchicken` et `fsheep` : tour 2 retenu (deux longs poulaillers + silo + grand enclos vide ; pâture sans aucun mouton peint), meilleurs que le tour 1 (un seul bâtiment ; 2 à 3 moutons peints). Anciennes versions dans `travail/prev/`.
- Les polygones de `demo_troupeau.py` sont repérés à la main sur le sprite retenu.
