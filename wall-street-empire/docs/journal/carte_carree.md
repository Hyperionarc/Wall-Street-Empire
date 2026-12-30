# Carte carrée 142 × 142 (30/12)

Demande de Rémy : « double la taille de la carte mais ne modifie pas l'emplacement de la ville et du port : élargir l'espace constructible et là où on trouve des fermes et des mines », puis « agrandir la carte sud et ouest en proportion pour un carré ». Remplace la bande 100 × 200, en ligne quelques heures.

## Principe
- 142 × 142 = 20 164 cases, le double de la carte 100 × 100. Colonnes de `GX0` = −42 à `GX1` − 1 = 99, rangées 0 à 141.
- Ville, port, mer, baie et aéroport gardent leurs coordonnées : la campagne de l'ouest a donc des **x négatifs**. L'indice reste `i = y * N + x` ; `iX(i)` et `iY(i)` redonnent les coordonnées. Ne jamais écrire `i % N` ni `i / N`, ni borner x à 0 : `inb`, `GX0`, `GX1`.
- La rangée 0 n'a pas de partie ouest (indices négatifs) : `gtCoin` la peint en herbe. Les 42 derniers indices sont hors jeu (`ZONE` = 3).
- Coordonnées affichées au joueur : de 1 à 142 (`x + 1 − GX0`).

## Terrain
- `SUD_SITES` et `OUEST_SITES`, posés par `genCampagne` sur les cases libres, identiques pour toutes les parties. Routes de campagne : `RURAL_ROADS`.
- La route de façade de l'aéroport sort de la carte par le nouveau bord ouest.

## Anciennes parties (`migCarre`)
- 96 × 96, 100 × 100 et 100 × 200 : toutes les structures indexées par case sont ré-indexées, les coordonnées ne changent pas.
- 100 × 200 : au-delà de la rangée 141, un bâtiment du joueur est remboursé à son prix investi, une route à son prix de pose.

## Corrigé au passage
- Un logement construit par un joueur non promoteur n'était jamais livré (`proStep` sortait avant `proStepWorks`).

## Contrôles
- `t196_logement_livre.js`, `t195_carte_carree.js` (indices, anciennes parties, pose, minicarte, aller-retour), `t131_carte_100.js` (vraies sauvegardes 96 × 96), `t05_sauvegarde.js`.
- Même site, même ferme de 64 cases, 360 jours : résultats identiques au dollar près entre la version 100 × 200 et la version carrée. Vitesse d'affichage identique.

## Bords et concurrents
- Le sol des blocs à cheval sur les bords ouest et sud est découpé au bord de la carte (`gtBake`), plus de terre au-dessus du vide.
- `farmGrowExec` refuse d'agrandir avec l'argent du joueur une ferme qui ne lui appartient pas (le robot de test le faisait : trois fois moins de valeur en fin de partie). `tools/bot_lib.js` ignore désormais les fermes des concurrents.

## Sol en vue large
- La carte de départ est livrée déjà peinte : `assets/terrain_aaa_v2/ta_sol_large.webp` + `.json` (repère, empreinte de chaque bloc), produits par `tools/cuire_sol_large.js`. À relancer dès que le terrain, les gisements, les routes de campagne ou la ville de départ changent ; `t197_sol_large.js` échoue si on l'oublie.
- `gtLarge` découpe l'image par bloc, seulement si l'empreinte du contenu est identique ; `gtAvance` cuit d'avance les blocs modifiés ; `gtDraw` peint d'abord les blocs qui n'ont rien à montrer.
- `terOver` couvre une case de plus autour du bloc : plus de quadrillage clair entre les blocs.
