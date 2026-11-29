# Journal : visuels des produits Immobilier (maisons)

Responsable : visuels de `house_wood` (« Maison à ossature bois ») et `house_concrete` (« Maison en béton »).
Demande de Rémy : « maison ossature bois : fais-la ressembler à quelque chose de vrai » ; « maison en béton banché mais design ».

## Constat (avant)

- Les deux produits étaient dessinés partout par la photo du Guide `assets/guide_hd/house_*.jpg` (fiche, carte du Guide, rayons, fournisseurs, bulles et panneau de recette de la halle, révélation du produit), le pictogramme vectoriel `houseSVG` ne servant que de repli.
- Ces photos montraient des **maquettes** sur fond de studio gris : une ossature en baguettes façon jeu de construction et une maisonnette grise à toit à deux pans (captures `docs/journal/captures/maisons_avant_house_wood.jpg`, `maisons_avant_house_concrete.jpg`). Pas de visuel 16:9 pour la révélation : la vignette carrée de la maquette.

## Ce qui a été fait

1. **Rendu procédural 3D** (Three.js 0.160.0 dans Chromium headless, déterministe, sans texte ni marque) : `tools/sprites_procedural/maisons.js` (scènes, textures générées, éclairage) et `render_maisons.js` (écriture des images).
   - **Ossature bois** : vrai chantier. Dalle béton sur terre battue (traces de pneus, cailloux, fondu dans le pré), lisses basses, poteaux 16 × 16, montants à 60 cm avec baies (linteaux, appuis), deux pans de murs en madriers pleins, sablières, solives et plancher partiel des combles, charpente à 48° : pannes faîtière et intermédiaires débordant aux pignons, poinçons, entraits, chevrons débordant en égout, liteaux en cours de pose. Bois lamellé blond (texture générée : fil ondulé, joints de lamelles, nœuds rares, bois de bout distinct), échafaudage galvanisé avec platelages et plinthes, échelle, piles de planches sur cales, bastaings, camionnette bleue (modèle de `vehicules.js`, plaques vierges), lisière d'arbres, ciel bleu, ombres nettes.
   - **Béton banché design** : villa d'architecte à deux volumes décalés ; étage en porte-à-faux de 4,5 m, toit plat à acrotère fin. Béton gris clair avec banches de 0,9 × 1,65 m (joints, nuances par banche, coulures) et 6 trous de tirants par banche (texture + relief), grandes baies à menuiseries noires fines (verre réfléchissant le ciel, intérieurs éclairés chaud : parquet, canapé, table, lit), mur de clôture banché, terrasse en dalles de béton à joints engazonnés, bassin miroir, rochers, graminées à épis clairs, pelouse tondue, arbres. Lumière de fin de journée (soleil bas, chaud), ciel et reflets par environnement en dégradé.
   - Cohérence avec le jeu : azimut 45° des sprites isométriques, soleil haut-gauche (flanc avant-gauche éclairé, avant-droit à l'ombre), tone mapping ACES, occlusion ambiante GTAO, comme `lib3d.js`. Caméra en perspective à longue focale et élévation 15-16° (vue « photo de drone ») pour montrer du ciel.
2. **Branchement** (aucune ligne de jeu propre aux maisons n'était nécessaire : tout passe par `GUIDEHD` / `PRODHD`) :
   - `assets/guide_hd/house_*.jpg` (512 px, embarqués en 288 px par `build.py`), copies tenues à jour dans `assets/guide_hd_256` et `assets/phase2_hd/guide` : Guide du fabricant, fiche, rayons et fournisseurs (`compIcon`), halle (`drawProd`, `goodImg`), vignettes `productSVG` des trois gammes.
   - `wall-street-empire/assets/products_hd/house_*.jpg` (960 × 540) : visuel 16:9 de la **révélation du produit** (avant : vignette carrée).
   - `tools/audit_produits_verdicts.json` : verdict « fidèle » pour les deux maisons.
3. **Poids** : la version publiable passe de 16 486 246 à **16 364 259 octets** (−122 Ko, marge 413 Ko sous 16 777 216) malgré les deux nouveaux visuels de révélation :
   - photos du Guide partagées (`GUIDE_SUBST`, `GUIDE_FILL`, compositions animales identiques) embarquées **une seule fois**, alias résolus par le jeu (`__GUIDEALIAS_JSON__`, −44 Ko) ;
   - dans la version publiable seulement (`build_pub.sh`, `WSE_PUB_HERO=960`), visuels de révélation ramenés à 960 px de large (ils s'affichent au plus à 580 px CSS) ; `city.html` garde les originaux.
4. **Test** `tools/tests/t131_maisons_produits.js` (19 vérifications) : présence des sources et des images, photos embarquées et utilisées par les icônes, plus de fond de studio gris (< 15 %), contraste, végétation, bois blond + ciel bleu pour l'ossature, gris neutre au centre pour le béton, révélation en visuel HD, aucune erreur de page.
5. **Captures** (deviceScaleFactor 2, `tools/capture_maisons.js`) dans `docs/journal/captures/` : `maisons_guide_house_wood.jpg`, `maisons_guide_house_concrete.jpg`, `maisons_revelation_house_wood.jpg`, `maisons_revelation_house_concrete.jpg`, `maisons_vignettes.jpg` (trois gammes et icônes 48/32 px), et les anciennes images `maisons_avant_*.jpg`.

## Refaire les images

```
(cd wall-street-empire/tools/sprites_procedural && npm install)     # three@0.160.0 (ou THREE_DIR=…)
NODE_PATH=$(npm root -g) node wall-street-empire/tools/sprites_procedural/render_maisons.js [wood|concrete] [--out dossier]
python3 wall-street-empire/tools/build.py
NODE_PATH=$(npm root -g) node wall-street-empire/tools/capture_maisons.js
```
Environ 1 à 2 minutes par maison sous SwiftShader. `SHOT=guide|hero` limite à un cadrage, `DBG=1` affiche le cadrage projeté.

## Limites

- Rendu de synthèse, pas une photographie : feuillage en cartes de feuilles (bon à distance, un peu régulier de près), pelouse et terre en textures générées, pas de flou de profondeur ni d'aberrations d'objectif.
- Le ciel de l'ossature est bleu clair près de l'horizon plutôt que « bleu profond » (la vue plongeante n'en montre que le bas).
- Dans la carte du Guide (288 px embarqués), l'ossature fine reste un peu chargée à 120 px ; lisible à la fiche.
- Les trois gammes (premier prix, premium, haut de gamme) partagent la même photo ; seul le cadre change (comme pour les autres produits photographiés).
- Le pictogramme vectoriel `houseSVG` (repli si la photo manque) n'a pas été retravaillé.
- Déterminisme : la scène (géométrie, textures, hasard à graine fixe) est identique d'un rendu à l'autre ; deux rendus successifs sous SwiftShader diffèrent au plus de 8/255 sur ~10 % des pixels (occlusion ambiante GTAO), invisible. Le jeu, lui, embarque des fichiers figés.
- Tests liés : t01, t44, t99, t37, t131 au vert ; t29 (exception « click »), t59 (`porkmeat` dans la liste des replis) et t108 (nom des services de quartier) échouent à l'identique sur la version d'avant ce travail (vérifié sur le `city.html` de 6b9fb6e).
