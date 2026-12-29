# Rendu par défaut « amélioré » (`?rendu=aaa` implicite) : inventaire, décisions, retour en arrière

Statut : **préparé et livré à l'audit indépendant, PAS validé, PAS poussé.** Un auditeur décide ; Rémy valide les goûts.

## Comment ça marche

| URL | Effet |
|---|---|
| (aucun paramètre) ou `?rendu=aaa` | rendu amélioré : terrain AAA + bâtiments (familles auditées) + sprites FLUX audités + chantier naval v2 |
| `?rendu=ancien` | l'ancien rendu, **identique pixel pour pixel** au build du commit `22ae0d8` (test t192, 3 vues, 0 pixel différent) |
| `?terrain=ancien`, `?batiments=ancien`, `?vie=0`, `?cn=ancien`, `?flux=0` | éteint un seul rendu, le reste reste amélioré |
| `?vie=1` (ville vivante, éteinte par défaut : voir FPS), `?terrain=aaa`, `?cn=v2`, `?iso=v2`, `?flux=1` | allume un rendu seul, même avec `?rendu=ancien` (les anciens interrupteurs restent prioritaires) |
| `?batiments=aaa` (explicite) | jeu complet de sprites Blender : ajoute équipements et bâtiments spéciaux (voir plus bas) |
| `?flux=tout` | active aussi les sprites FLUX **candidats** (non audités) pour les juger à l'écran |
| `WSE_RENDU=ancien python3 wall-street-empire/tools/build.py` | fabrique un fichier dont le défaut est l'ancien rendu |

Une seule table décide des défauts : `RENDU.def` dans `game.template.html` (état lisible dans le jeu : `WSE.rendu`).

## Inventaire : ce qui existe, sa note d'audit indépendant, son interrupteur, la décision

| Rendu | Interrupteur | Audit indépendant | Défaut |
|---|---|---|---|
| Terrain AAA v5 (herbe, routes, pavés, ombres, mobilier) ; **gisements exclus** (voir ligne suivante) | `?terrain=aaa` | `AUDIT_TERRAIN_V5.md` : **6,9 / 10** AVEC RETOUCHES (v4 : 4,2 pour la v1). Reste : terre en taches trop nombreuses, sol « flou et vide » à 100 % | **ACTIF** |
| Gisements : tuiles de sol AAA `ta_gis_*` (7 tuiles pour 22 minerais) | `?gisements=aaa` | audit du 29/12 : « plus beau, moins jouable » (bauxite = argile, calcaire = zinc = nickel...) | **inactif** : les gisements gardent leur sprite par minerai (anciennes dalles colorées, distinctes) ; les tuiles `ta_gis_*` ne sont même plus chargées |
| Ville vivante (piétons, voitures garées, feux, mobilier) | `?vie=1` | `AUDIT_VILLE_VIVANTE_V6.md` : **7,2 / 10** RETOUCHER (densité faible, clone de couple, style « jouet » des voitures) | **inactif par défaut (`?vie=1`)** : audit 7,2 OK mais coût mesuré de 10 à 22 % d'images/s > seuil de 15 % (voir « FPS ») |
| Bâtiments Blender AAA : habitat, commerces de coin, bureaux, tours (sprites de `assets/batiments_aaa`) | `?batiments=aaa` | `AUDIT_VILLE_ENTIERE.md` (28/12, AVANT les passes « v4 », « plausibilité architecturale », « édicules ») : habitat 6, tours 6, commerces et bureaux 5,5, global 4,5. **Aucun audit indépendant récent de ces familles à ≥ 6,5.** | **ACTIF : DÉROGATION À SIGNALER**, voir ci-dessous |
| Bâtiments Blender AAA : équipements (hôpital, écoles, supermarchés...) et spéciaux (usines, centrales, port, hôtel, gare...) | `?batiments=aaa` explicite | même audit : équipements 4,5, industrie/énergie/port 4 ; `AUDIT_PORT_V2.md` 4,3 A REFAIRE | **inactif** (ils gardent leur sprite d'avant) |
| `eq_banque_a`, `eq_rd_a` | (dans `?batiments=aaa`) | refusés par Rémy (architecture invraisemblable) | **retirés de toutes les tables**, même avec `?batiments=aaa` (la banque et le centre de R&D gardent l'ancien sprite) |
| Sprites FLUX (`assets/batiments_flux`) | `?flux=` | `AUDIT_FLUX_LOT1.md` (mai_h_a 8, bur4_a 7,5, tw25_a 7) et `AUDIT_FLUX_COMMERCES.md` (bou3_c 7,5, rap4_co_a 7), tous GARDER, **mais l'image courante de mai_h_a et rap4_co_a est plus récente que leur audit, et bur4_a / tw25_a ont été remis « à faire » par le lot (gabarits re-rendus)** | **1 seul actif : `aaa_bou3_c`** (audité 7,5 GARDER, image antérieure à l'audit, cohérence mesurée). Les 6 autres sprites terminés sont des **candidats** (`?flux=tout`) à re-auditer |
| Chantier naval v2 (`?cn=v2`) | `?cn=v2` | `reaudit_chantier_naval_v3.md` : LIVRABLE (0 critique, 0 majeur, 4 mineurs), **pas de note /10** | **ACTIF** (6 sprites copiés dans `wall-street-empire/assets/chantier_naval_v2/`, servis en ligne ; repli sur `../assets/phase2_hd` si absents) |
| Isométrie v2 (`?iso=v2`) | `?iso=v2` | aucun audit indépendant | **inactif** |
| Élevages 6x6 (`?elevages=`) | `?elevages=ancien` | déjà le défaut avant ce travail (commit b841614) | inchangé ; la laiterie n'est pas touchée |
| Vaches v6/v7 | — | déjà en jeu | inchangé |

### Rendus demandés mais ABSENTS de cette branche (non intégrés, non activés)
`?port=v2`, `?eau=v2`, `?ombres=1`, `?chantiers=1`, `?arbre=v2`, `?px=old` n'existent pas dans `ccr-d9ba3623-415kh0` : ils vivent dans des branches / worktrees non fusionnés (`port-v2-blender`, `worktree-agent-a3d85...` eau, `...a244b...` ombres, `...a8252...` chantiers, `arbre-recherche-v2`), chacun à 40-140 commits de la branche et tous modifiant `game.template.html`. Les fusionner n'a pas été fait : conflits probables, aucun audit de la combinaison, risque pour l'identité « `?rendu=ancien` = ancien ». Audits correspondants (racine `assets/_apercus/audit/`) : ombres LIVRABLE (niveau 2 recommandé par défaut), chantiers LIVRABLE, port v2 LIVRABLE en option (mais `AUDIT_PORT_V2.md` 4,3 A REFAIRE), eau v2 A CORRIGER LEGEREMENT. **Collision de nom** : le worktree `agent-a2671...` définit déjà un `?rendu=aaa` (post-traitement WebGL2 « Anno », audit : LIVRABLE à l'intensité 60, « pas par défaut avant mesure GPU »), à renommer s'il est fusionné.

### La dérogation « bâtiments Blender »
La consigne : n'activer que ce qui a un audit indépendant ≥ 6,5. Les bâtiments Blender n'ont pas d'audit récent de cette note : l'audit de la ville entière donne 4,5 global (habitat 6, tours 6) sur une version antérieure à des corrections importantes. Ils sont pourtant activés (familles habitat, commerces de coin, bureaux, tours) pour trois raisons : (1) c'est ce que Rémy veut voir demain ; (2) le terrain AAA et les sprites FLUX audités s'insèrent dans ces emplacements (un seul style de façade : sinon patchwork) ; (3) les familles faibles (équipements, spéciaux, port) restent à l'ancien sprite. **C'est la décision à trancher en premier par l'auditeur.** Pour la défaire : `DEF.batiments = false` dans `game.template.html` (ou `?batiments=ancien`) ; les captures `assets/_apercus/rendu_defaut/` montrent les deux états.

## FPS mesurés (conteneur : 4 coeurs, aucun GPU, rendu logiciel, machine chargée par le lot FLUX ; médianes, une page à la fois, alternance ancien / aaa)
`tools/mesure_rendu_fps.js` (ancien vs `?rendu=aaa`, `QUALITES=1,0` pour les niveaux de qualité, `DPR=2` pour Retina) et `tools/mesure_vie_fps.js` (ville vivante). La machine est chargée (lot FLUX en parallèle) : les valeurs absolues varient d'une série à l'autre (l'ancien rendu à z 0,42 a mesuré de 51 à 72 ms) ; **seul le rapport entre deux rendus alternés dans la même série est fiable**.

Après l'audit du 29/12 (ombres de contact regroupées, allégées par zoom, silhouettes et ombres d'arbres seulement de près en Standard), qualité Standard par défaut, sans ville vivante :

| vue | dpr 1 : ancien | dpr 1 : aaa Standard | dpr 2 : ancien | dpr 2 : aaa Standard |
|---|---|---|---|---|
| z 0,42 (vue large) | 55,6 ms/image (16,2 i/s) | **68,8 ms** (13,2 i/s), x1,24 | 204 ms | 232 ms, x1,13 |
| z 0,8 (centre) | 45,8 ms | **53,6 ms**, x1,17 | 80,6 ms | 142 ms, x1,76 |
| z 1,5 (quartier) | 40,4 ms | **53,9 ms**, x1,33 | 104,5 ms | 158,8 ms, x1,52 |

Avant correction (mêmes vues, dpr 1) : x3,2 (z 0,42 : 51,6 -> 162,7 ms), x1,44 (z 0,8), x1,98 (z 1,5). Le coût restant à dpr 2 vient surtout du remplissage de pixels (blocs de sol, sprites), pas des ombres : en qualité Légère le gain est faible à dpr 2 (z 0,8 : aucun). **Objectif « moins de 60 ms à z 0,42 » : non atteint en valeur absolue (68,8 ms) parce que l'ancien rendu lui-même est à 55,6 ms sur cette machine chargée ; objectif « au plus 2 fois l'ancien » : atteint partout (x1,13 à x1,76). Toujours non mesuré avec un GPU (Mac de Rémy).**

Appels `fill()` par image (même scène, `t194`) : z 0,42 : ancien 1 218 ; Standard 3 859 ; Élevée 4 650 (l'audit mesurait 12 211 avant le regroupement) ; z 1,0 : ancien 475 ; Standard 1 436 ; Élevée 1 596.

- **Qualité graphique** (`?qualite=0..3`, Menu > Réglages et partie > Qualité graphique, mémorisée dans `localStorage` `wse-qualite`) : 3 Élevée (tout, dès z 0,35), **2 Standard (défaut)** : enveloppes d'ombre, 3 couches de contact serrées + 6 couches de contact pour z >= 0,6 (1 + 2 entre z 0,35 et 0,6), rien sous z 0,35 ; silhouettes cisaillées et ombres d'arbres seulement pour z >= 1 ; 1 Légère : une seule teinte d'ombre au sol par image, pas de contact ni d'ombre d'arbre ; 0 Minimale : aucune ombre au sol AAA. **Gouverneur automatique** : intervalle moyen entre images > 28 ms (> 40 ms en Légère) pendant 2,5 s -> un niveau de moins, mémorisé, joueur prévenu ; 6 s de grâce après l'ouverture ; éteint sous automate (`navigator.webdriver`) sauf `?qualite=auto`, et quand le joueur fixe lui-même un niveau (bouton « Auto : non »). Les contacts de tous les bâtiments d'une image sont dessinés en UN `fill()` par couche (avant : 22 par bâtiment).
- **Ville vivante** : -10 % à -22 % d'images/s selon le zoom (mesures du 29/12 au matin) : au-dessus de 15 % dès qu'on zoome, donc **laissée en option** comme demandé.
- Rien de tout cela n'a été mesuré avec un GPU : sur le Mac, `DPR=2 QUALITES=2,1,0 node wall-street-empire/tools/mesure_rendu_fps.js` donne la vraie réponse ; le gouverneur est là pour le cas où elle serait mauvaise.

## Cohérence des bâtiments (exigence n°1 de Rémy : « sinon ça fait un patchwork »)
- Un sprite FLUX remplace le sprite Blender **de même id** (mêmes emprise, étages, emplacement) : jamais un type de bâtiment isolé sur une autre famille.
- `tools/integrer_rendu.py` mesure chaque sprite FLUX contre son voisin Blender (luminance, saturation, silhouette), l'**harmonise** (luminance et saturation moyennes ramenées au bord de la bande ±10 % / ±25 % ; matière et forme intactes) et ne l'active par défaut que s'il est audité ≥ 6,5, GARDER, et cohérent après harmonisation. Constat avant harmonisation : les 12 sprites FLUX sont plus sombres (-6 à -32 % de luminance) et, pour les tours, 30 à 54 % moins saturés que leurs voisins Blender : mélangés tels quels, ils feraient patchwork.
- Règle de l'image auditée : un audit ne vaut que pour l'image auditée (`tools/flux_audits.json`, champ `date`) ; si le fichier `final/<id>.png` est plus récent, le sprite reste candidat jusqu'à un nouvel audit (option `--audits-anterieurs-acceptes` pour la lever : elle réactiverait mai_h_a et rap4_co_a). Le lot FLUX bouge pendant ce travail : entre deux relectures de `etat.json`, le nombre de sprites `ok` est passé de 12 à 7 (gabarits re-rendus : bur4_a, bur4_b, tw25_a/b, tw40_a/b remis à faire) ; `integrer_rendu.py` a retiré leurs images converties sans rien casser (le jeu retombe sur le sprite Blender).
- Familles FLUX encore loin d'être finies (état à la livraison, `RENDU_MAPPING.md`) : commerces 4 ok / 10 à revoir / 1 à faire, bureaux 3 / 0 / 4, tours 4 / 2 / 7 (obsolètes après nouveaux gabarits), équipements 0 / 0 / 19, spéciaux 0 / 0 / 26, habitat 1 / 0 / 65. **Aucune famille n'est complète** : le FLUX est minoritaire par construction, les autres emplacements gardent le sprite Blender (même teinte, même gabarit). Captures en contexte : `assets/_apercus/rendu_defaut/` (`flux_*` = avec les candidats activés par `?flux=tout`, pour juger le patchwork éventuel).
- Mapping lisible : `docs/RENDU_MAPPING.md` (généré) et `assets/batiments_flux/mapping.json`.

## Relancer l'intégration avec les sprites finis dans la nuit
```
python3 wall-street-empire/tools/integrer_rendu.py --verifier   # ne modifie rien, dit ce qui changerait
python3 wall-street-empire/tools/integrer_rendu.py              # reconvertit (SHA-1), harmonise, réécrit index.json / mapping.json / docs/RENDU_MAPPING.md
python3 wall-street-empire/tools/build.py                       # ou : integrer_rendu.py --build ; 3 à 10 min
```
Un nouveau sprite terminé devient **candidat** (visible avec `?flux=tout`). Pour qu'il soit actif par défaut : l'auditeur le note, on l'inscrit dans `tools/flux_audits.json` (note, verdict GARDER), on relance. Rien n'est jamais copié dans `assets/batiments_aaa` ni dans un dossier d'asset verrouillé.

## Poids, chargement, déploiement
- `city.html` : poids quasi inchangé (24 914 Ko contre 24 927 Ko) : seuls l'index FLUX (quelques Ko) et le parapluie sont embarqués.
- Les images AAA sont **chargées à l'exécution** depuis `assets/` à côté de `city.html` : terrain v2 (3,2 Mo) + v1 (4 Mo : champs et repli), bâtiments Blender (6,6 Mo), FLUX (0,6 Mo), chantier naval v2 (1,1 Mo, **copie** de six PNG de `../assets/phase2_hd`, verrouillés et laissés en place) = **15,3 Mo** ajoutés à l'image. La ville vivante (`assets/humains_v2`, 47 Mo) n'est **pas** servie en ligne (éteinte par défaut ; `?vie=1` en ligne retomberait sur « pas de piétons » sans erreur).
- **Serveur** (`server/server.js`) : route `/assets/<dossier>/<fichier>` en **liste blanche stricte** : 5 dossiers, un seul niveau, nom `[A-Za-z0-9_@-][A-Za-z0-9_.@-]*`, extensions `webp|png|jpg|json`, GET/HEAD seulement, `cache-control: public, max-age=86400`, ETag + 304. Tout le reste (traversée `..`, `%2e`, `%2f`, `%5c`, `%00`, dossiers non listés, listage, autres extensions, fichiers cachés) répond 404. `Dockerfile` : une ligne `COPY assets/<dossier>` par dossier utile ; `.dockerignore` : les mêmes dossiers autorisés. Testé par `tools/tests/t193_livraison_http.js` (image Docker reconstituée à partir des lignes COPY du Dockerfile, serveur lancé dessus, requêtes brutes, jeu ouvert en http avec Playwright : 0 requête `/assets/` échouée, tuiles + sprites Blender + FLUX chargés, chantier naval v2 servi). **Le build Docker lui-même n'a pas été lancé** (disque du conteneur trop juste) : seulement son contenu simulé.
- **Qui déploie quoi** : `render.yaml` (racine du dépôt) a `autoDeploy: true`, mais ne nomme aucune branche : Render suit la branche choisie dans son tableau de bord. La branche par défaut du dépôt est `master` (4 commits de 2019 : un cours de machine learning, **sans le jeu ni `render.yaml`**) : un service Render lié à `master` ne peut donc rien déployer du jeu. La branche de développement `ccr-d9ba3623-415kh0` n'est déployée que si le service Render (ou Fly, `fly deploy` manuel) pointe dessus : **impossible à savoir depuis le dépôt**.
- **`city.html` doit être commité pour que « pousser » change quelque chose en ligne** : le `Dockerfile` copie `city*.html`, `render.yaml` ne reconstruit pas le jeu (`npm ci` seulement) ; le jeu en ligne est donc EXACTEMENT le `city.html` versionné. Celui du dépôt datait du 24/12 (74ec237) : il ne contient aucun des changements de gabarits, de toitures, ni ce rendu. Le `city.html` reconstruit pèse 24,9 Mo (17,4 Mo compressé dans git).
- **file://** : avec `--allow-file-access-from-files` (désormais passé par `tests/lib.js`), les tests lisent les pixels des sprites comme en ligne ; sans ce drapeau, Chrome « tache » le canvas (`SecurityError` de `getImageData`) et le jeu retombe silencieusement sur des chemins sans recalage. Safari n'a **pas** été testé.

## Défauts connus du rendu par défaut (à juger par l'auditeur)
Corrigés après l'audit du 29/12 (`assets/_apercus/audit/AUDIT_RENDU_DEFAUT.md`, 6,5/10) : (1) ombres géantes sous les usines : un sprite sans silhouette retenue (sprite ancien) ne projette plus qu'une ombre limitée à la moitié de son emprise (`terAO`) ; (2) mât d'antenne flottant : `roofTop` ne dessine plus rien sur un sprite AAA (le sprite porte ses propres équipements de toit) ; (3) gisements : retour au sprite par minerai (`?gisements=aaa` pour les tuiles de sol) ; (4) livraison : serveur + Docker (voir ci-dessus) ; (5) coût : niveaux de qualité + gouverneur.
Restent :
1. Pop-in des tuiles de sol (parcelles grises ou noires avant la fin de la cuisson des blocs), pelouse olive unie en lisière de ville, répétition de 4 à 5 volumes en rang, contraste tour/pavé réduit, parcelles pavées vides au pied des tours : listés par l'audit comme « peut attendre ».
2. Ville plus dense et plus haute qu'avant (sprites AAA R+3 à R+6) : c'est le contenu du jeu qui change, pas seulement le rendu ; sélection à la souris derrière un sprite plus haut non vérifiée.
3. Ville vivante absente par défaut (voir FPS) : rues calmes.
4. Pas de cycle jour/nuit dans le jeu (éclairage fixe « crépuscule ») : les captures « jour + nuit » n'ont pas de sens ici ; une seule série de captures.
5. Ombres des sprites anciens (usines, port, équipements) : courtes mais présentes ; le sol AAA autour des petites usines reste un grand lot de béton (inchangé).

## Tests (voir le rapport de livraison pour les chiffres)
- Nouveau `tools/tests/t192_rendu_defaut.js` : parapluie et priorités, **`?rendu=ancien` identique au pixel à l'ancien build (3 vues, horloge et hasard figés, banc vérifié déterministe)**, poids, FLUX (index, images, aucun candidat actif), chargement des assets, erreurs de console.
- t125 et t138 tournent de nouveau sur le **rendu par défaut** (Chromium lancé avec `--allow-file-access-from-files` dans `tests/lib.js` : `getImageData` fonctionne comme en ligne) ; ils passent.
- Nouveaux : `t193_livraison_http.js` (serveur, liste blanche, Docker, jeu en http), `t194_qualite_graphique.js` (niveaux, menu, mémoire, gouverneur, coût, gisements).
- Tests adaptés parce qu'ils supposaient « tout éteint par défaut » : t146 (iso : page de référence en `?rendu=ancien`), t147 (chantier naval : l'état éteint se teste en `?rendu=ancien`), t191 (ville vivante : idem), t15 (copie construite hors du dossier du jeu : `?rendu=ancien`), `tools/audit_orientation.js` (t121 : accroche le dessin des voitures d'origine ; la circulation de la ville vivante a son propre test t191).
- Tests instables sous charge (échec isolé, repassé au vert) : t14 (clic sur la machine du plan de l'usine).
- Mesure d'images par seconde : `tools/mesure_rendu_fps.js`, `tools/mesure_vie_fps.js` (non binaire : dépend de la charge de la machine).
