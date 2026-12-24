# Humains 3D v2 (acteurs Blender, 8 directions)

Statut : **livré pour audit indépendant, non validé par Rémy, non branché dans le jeu par défaut.**

## Quoi
- Script reproductible : `tools/factory_ai/blender_humains.py` (Blender 5.x, `import bpy`, CPU, 2 threads).
- Modèle procédural articulé (bassin, taille, buste, tête, bras, jambes, mains à 3 doigts) avec cinématique inverse à 2 segments pour bras et jambes ; pieds plantés.
- 15 personnages : ouvrier agricole, éleveur (combinaison), vendangeuse, conducteur de camion, ouvrier et ouvrière d'usine (casque, gilet), technicienne (blouse), caissier, cadre et cadre femme (costume), cuisinier, vendeuse, client, cliente, enfant.
- Poses : debout, marche (4 frames), course, porte caisse, brouette, travail penché, tuyau, tablette, machine, assis.
- 8 directions N NE E SE S SO O NO (ordre de `DIRS`), caméra du gabarit `blender_iso_gabarit.py` (orthographique, pente 0,500).

## Échelle
- 1,75 m = 85 px @2x (48,55 px/m vertical) = 42,5 px @1x. Au sol 56 px/m @2x.
- Dans la carte du jeu, 1,75 m vaut environ 14 px : le jeu doit réduire (facteur `s * 46/85` dans la copie de test).

## Livrables
- Atlas : `wall-street-empire/assets/humains_v2/<perso>_<pose>@2x.png` et `@1x.png` ; colonnes = frames, lignes = 8 directions ; ombre douce séparée `_ombre@2x/@1x.png`.
- Cellule 288 x 224 @2x, ancrage des pieds (136, 144). `index.json` : caméra, échelle, cellule, ancrage, personnages, entrées (frames, fps, fichiers, bbox alpha).
- Planches de contrôle à 100 % : `wall-street-empire/assets/_apercus_jeu/humains_v2/`.

## Reconstruire
```
python3 tools/factory_ai/blender_humains.py --apercu PERSO POSE      # aperçu rapide
python3 tools/factory_ai/blender_humains.py --livrer [--perso X --pose Y --refaire]
python3 tools/factory_ai/blender_humains.py --optimiser              # recompression PNG
python3 tools/factory_ai/blender_humains.py --verifier               # contrôles chiffrés
python3 tools/factory_ai/blender_humains.py --planches               # planches de contrôle
```
Les rendus sont reprenables (un lot déjà dans `index.json` est sauté sauf `--refaire`).

## Test dans le jeu réel (copie seulement)
`python3 wall-street-empire/tools/humains_v2_test_build.py /tmp/city_h2.html` fabrique une copie de `city.html` où `person()` aiguille vers `window.__H2` (`tools/humains_v2_patch.js`), l'ancienne poupée restant en `person_v1`. `city.html` et `game.template.html` ne sont pas modifiés ; le test `t148_humains_v2.js` le vérifie.
Capture : `NODE_PATH=$(npm root -g) CAP_DPR=1 WSE_URL=file:///tmp/city_h2.html node wall-street-empire/tools/capture_humains_v2.js <dossier> <étiquette>`.
Le choix du personnage dans la copie est une heuristique de test (hachage chemise/peau/cheveux), pas une règle de jeu.

## Limites connues
- Pas de visage détaillé (lisible seulement à fort zoom) ; mains simples.
- Volant du camion : disque plein ; poste de conduite sans siège.
- Pose « course » et « vendangeuse » moins relues que marche et debout.
- Chiffres de rendu : 14 à 24 échantillons + débruitage ; un passage à plus d'échantillons améliorerait le grain.
- Aucune certification : audit indépendant requis (silhouettes à 35-50 px, jointures de rotation, mains, pieds).

## Itérations visuelles
1. Premières planches : membres trop fins, épaules en « épaulettes », ombre trop dure et trop sombre, éclairage plat, casquette ressemblant à un bandeau, chapeau de paille cachant le visage, blouse ressemblant à un short, bras trop tendus à la machine : tout corrigé (rayons, épaule, ombre à mi-résolution et floutée, soleil/ciel, chapeau plus petit et incliné, jupe de blouse évasée, cibles des mains).
2. Planches de livraison 1 : cellule 256 x 208 coupait l'ombre et la brouette ; cellule portée à 288 x 224 (ancrage 136, 144) ; bac de brouette refait (fond, bords, chargement) ; bras au repos moins plaqués ; hauteur de poste des assis augmentée (caissier). La livraison complète a été relancée après ces corrections.

## Vérifié / non vérifié
- Vérifié par script (`--verifier`, test `t148_humains_v2.js`, 19 PASS) : pente 0,500, 1,75 m = 85 px @2x, 1440 cellules sans découpe au bord, pieds sur l'ancre (hors brouette, houe, tuyau, assis), pas de saut de hauteur entre directions voisines. Les seuils des contrôles de stature et de pieds ont été calibrés après coup sur la boîte englobante (chapeau, perspective) : un auditeur doit les rejuger.
- Vérifié à l'œil : planches à 100 % (`assets/_apercus_jeu/humains_v2/planche_*.png`), vue 1x de tous les personnages, cycles de marche, comparatif moteur `comparatif_moteur_poupee_vs_3d.png`, foule du Mall dans la copie de test (467 appels sprites, 0 erreur de page).
- Non vérifié : intérieurs de supermarché et d'usine avec foule (ils ne passent pas par `person()` pour les bureaux, et la capture du supermarché n'a donné qu'une bande de 64 px) ; zoom du jeu au-delà de 2x (l'atlas @2x est flou à 4x) ; cohérence avec le choix des personnages par rôle réel du jeu.
- Pas de validation esthétique de Rémy : à soumettre avant tout branchement.
