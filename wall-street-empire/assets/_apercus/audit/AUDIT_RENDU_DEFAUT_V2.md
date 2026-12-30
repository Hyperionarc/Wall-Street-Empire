# AUDIT INDÉPENDANT V2 : rendu par défaut (sans paramètre) contre `?rendu=ancien`, commits 2c30916 + fbf7888

Auditeur indépendant (n'a produit aucun asset ni aucune ligne du jeu ; aucun fichier du jeu modifié, rien poussé, FLUX `lot.sh` pid 6824 intact). Date : 29/12. Je n'ai pas lu le rapport du producteur comme preuve : tout ce qui suit vient de mes propres captures, mesures et requêtes (captures dans `v2_rendu/`, liste en fin de document).

## Verdict

**POUSSER AVEC RÉSERVES. Note : 7,5 / 10** (audit précédent : 6,5).

Le rendu par défaut est nettement meilleur que l'ancien sur tout ce qui est ville habitée, voirie, mobilier et cohérence de palette ; les 5 points de l'audit précédent sont corrigés ou neutralisés (détail ci-dessous), la livraison en ligne fonctionne en http réel, les 5 tests demandés passent. Aucun défaut bloquant. Il reste des défauts visibles mais non bloquants (arbres de place à la couronne coupée, ombres sombres sous les petites usines, coût de rendu supérieur à l'ancien) et une inconnue de fond que personne ne peut lever depuis ce conteneur : la vitesse sur un vrai GPU.

Conditions pour pousser (pas pour corriger le rendu) : (a) ne publier que les deux commits, **jamais `git add -A` / `commit -a`** (voir « Hygiène du dépôt »), (b) confirmer quelle branche suit Render/Fly, (c) demander à Rémy de lancer `?qualite=` et de regarder la fluidité sur son Mac.

## 1. Les 5 points de l'audit précédent, revérifiés par moi

| # | Point | Verdict | Preuve |
|---|---|---|---|
| 1 | Ombres bleues géantes sous les usines à ancien sprite | **CORRIGÉ en grande partie, résidu visible** | Plus de parallélogrammes bleu nuit de 150-200 px. Reste, sous les petites usines (f1/f2/f3) et sous le data center, des aplats gris-violet sombres à bords durs, plus larges que le bâtiment, avec un double contour fantôme au bord de la dalle (`zoom_def_industrie_ombres.jpg`, `comparaison_zone_industrielle_indA/indB.jpg`). Net : la voirie, les trottoirs, l'herbe sont meilleurs que l'ancien ; sous les usines l'ancien est plus propre. Défaut non bloquant. |
| 2 | Mât flottant au faubourg ouest | **CORRIGÉ** | Zoom x4 sur la tour cylindrique (`zoom_def_faubourg_ouest_mat.jpg`) : la petite antenne fait partie du sprite, est posée sur le disque de toit et porte son ombre ; plus aucun mât dessiné dans le vide. Aucun autre objet flottant trouvé sur 25 vues. |
| 3 | Gisements 22 minerais -> 7 tuiles | **CORRIGÉ** | Les 6 gisements (bauxite brun-rouge, argile orange, cuivre vert-bleu métallique, calcaire blanc, nickel blanc veiné de bleu, zinc bleu à cailloux) sont tous distincts et identiques à l'ancien (`montage_gisements_def.jpg` contre `montage_gisements_anc.jpg`). `t194` : aucune tuile `ta_gis_*` chargée par défaut. |
| 4 | Livraison en ligne | **CORRIGÉ** | Voir §3 : image Docker reconstituée par moi, serveur lancé, jeu affiché en http, 0 réponse >= 400 sur `/assets/` en défaut, traversées toutes en 404. |
| 5 | Performance | **PARTIELLEMENT RÉSOLU, NON PROUVÉ SUR GPU** | Voir §4. Le défaut reste plus cher que l'ancien (de +3 % à +57 % de temps actif par image selon la vue et la série, en rendu logiciel sur machine chargée). Le gouverneur et les niveaux de qualité existent et fonctionnent. |

## 2. Comparaison visuelle défaut / ancien (captures 1280x900, mêmes cadrages)

| Vue | Verdict | Remarques |
|---|---|---|
| Vue large z 0,42 | **MEILLEUR** | Pavés, marquages, feux, toits à pans ardoise, façades crème/brique : une seule famille de style, aucun patchwork perceptible. L'ancien est un damier de dalles grises uniformes. |
| Centre z 0,8 / 1,5 (Mall, parking, hôtel de ville, hôpital) | **MEILLEUR** | Les repères à l'ancien sprite (Mall, parking, hôpital) s'insèrent sans rupture de palette. Esplanade pavée très vide autour du Mall et de la tour, mais lisible. |
| Nord, centre-est, sud-est, sud-ouest, est (z 1,2-1,5) | **MEILLEUR** | Architecture plausible Europe de l'Ouest (immeubles haussmanniens et de brique, pavillons, hôtel de ville avec drapeaux français et européen, bus shelters, cafés à auvent). Répétition visible des mêmes 5-6 volumes en rang : attendu, défaut d'échelle de contenu, pas de rendu. |
| Faubourg ouest (tour cylindrique) | **MEILLEUR** | Mât corrigé (§1). |
| Faubourg sud, tours (z 1,1) | **MEILLEUR / ÉQUIVALENT** | Tours en verre bleu marine à la place des tours claires : changement de goût, skyline moins contrastée sur pavé beige mais cohérente. |
| Zone industrielle | **ÉQUIVALENT** | Voirie, trottoirs et herbe nettement mieux ; ombres sombres sous les usines moins bien (§1). Les petits sprites d'usines dans un lot de béton immense sont inchangés (défaut hérité de l'ancien). |
| Laiterie / ferme | **ÉQUIVALENT** | Ferme inchangée (bordure noire du pavé d'élevage déjà présente avant). Herbe et arbres mieux ombrés. |
| 6 gisements | **ÉQUIVALENT** | Sprites identiques à l'ancien, sur un sol de meilleure qualité. |
| Bords du monde | INFO | Le « vide » étoilé au bord de la carte (laiterie, gisements) est identique dans l'ancien. |

Cohérence de ville : bâtiments Blender + un seul sprite FLUX (`bou3_c`) : je n'ai pas pu le distinguer de ses voisins à l'échelle du jeu. Aucun texte ou logo de marque lisible : seules enseignes vues : « MALL CENTRAL », « HÔTEL DE VILLE », « CAFÉ », « BOULANGERIE », « PHARMACIE », « RESTAURANT », « MODE », « ACCÈS », « P » (génériques, inventés ou noms communs). Dérogation « bâtiments Blender » (audité 4,5 en version antérieure) : sur pièces, **justifiée** : l'ancien rendu des mêmes emplacements est visiblement plus pauvre.

### Défauts trouvés (tous non bloquants)
1. **Arbres de place à la couronne coupée** (nouveau, absent de l'ancien) : au moins 3 occurrences sur 15 vues (zoom_tours ~ (757,533), zoom_centre_est ~ (803,165), proche du Mall) : le tronc est visible, la couronne est recouverte par une dalle de pavé de l'esplanade dessinée par-dessus (`zoom_arbre_coupe_anc_vs_def.jpg`). Défaut d'ordre de dessin, discret à z 0,42-1, visible à z >= 1,5. Mineur à moyen.
2. **Ombres sombres à bords durs sous les petites usines et le data center** (§1, point 1). Moyen : c'est la zone la plus jouée.
3. **Pop-in transitoire** : après un saut de caméra, le sol repasse brièvement en aplats (routes sans marquage, herbe plate) : écart d'image mesuré 7-9 niveaux de gris à 100 ms, ~1,5-3 à 400-700 ms, retour à 0 vers 1,2 s (z 0,42) ou 0,4 s (z 1,2-1,5) dans ce conteneur sans GPU. Sur GPU ce sera plus court ; pas de tuile noire ni de gris persistant vu cette fois (`popin_def_vue_large_400ms.jpg` contre `..._2500ms.jpg`).
4. Esplanade et grandes parcelles pavées très vides, répétition des volumes d'habitat : défauts de contenu, déjà connus.

## 3. Livraison en ligne (test fait par moi)

- Image Docker simulée à partir des lignes `COPY` du `Dockerfile` : `server.js`, `city.html` (== HEAD), 5 dossiers `assets/` (15,3 Mo). Le `docker build` lui-même n'a pas été exécuté (pas de daemon, disque 100 %).
- `curl --path-as-is` sur 31 URL : images, `index.json` FLUX et PNG chantier naval = 200 avec bons types, `cache-control public max-age=86400`, ETag, gzip sur `/` (17,3 Mo transférés pour 25,5 Mo). **404** pour : `/assets/../server/server.js`, `..`, `%2e%2e`, `..%2f`, `%252e%252e`, `..%5c`, `%00`, `/assets/`, `/assets`, dossiers avec ou sans `/` final, `humains_v2`, `factory`, `_apercus`, `/server/*`, `/server/node_modules/...`, `/.env`, `/Dockerfile`, `/package.json`, nom en majuscules, fichier caché. POST sur un asset : 405. (`?x=../../` en query est ignoré : 200 attendu.)
- Jeu chargé en http réel dans Chromium sur 7 vues (dont zone industrielle) pour 5 variantes d'URL : défaut, `?rendu=ancien`, `?qualite=0`, `?qualite=3` : **0 réponse >= 400, 0 requête échouée, 0 erreur de page**. Requêtes `/assets/` en défaut : 78 tuiles v2, 87 sprites Blender, 1 FLUX, 6 chantier naval, aucun `humains_v2`, aucun `phase2_hd`. Seule dépendance externe : Google Fonts (inchangé).
- `?vie=1` en ligne : 122 requêtes `humains_v2` en 404 (documenté), sans erreur de page ni plantage : la ville vivante est simplement absente en ligne.
- `render.yaml` (Node natif, `rootDir: wall-street-empire`) servirait le dépôt tel quel : les assets y sont. Le jeu en ligne est exactement le `city.html` versionné : il contient bien `QUAL`, le chantier naval v2 et `TER_GISM` (compté), construit après le dernier changement du gabarit.

## 4. Performance (rendu logiciel, 4 coeurs, load average ~5 : machine partagée avec le lot FLUX ; variabilité forte, lire en ordre de grandeur)

`tools/mesure_rendu_fps.js`, médianes, alternance ancien / défaut :

| Série | vue large z 0,42 | centre z 0,8 | quartier z 1,5 |
|---|---|---|---|
| A (3 tours x 4 s) ancien -> défaut | 25,0 -> 15,3 i/s ; temps actif 37,6 -> 58,8 ms (+57 %) | 26,8 -> 17,1 ; 34,3 -> 53,5 ms (+56 %) | 26,4 -> 18,1 ; 29,6 -> 46,0 ms (+55 %) |
| B (2 tours x 3 s) ancien -> défaut | 24,1 -> 17,4 ; +36 % | 24,0 -> 19,5 ; +40 % | 25,3 -> 18,2 ; +3 % |

- Écart d'images/s du défaut sur l'ancien : de -19 % à -39 %. C'est **plus lent que ce qu'annonce le producteur** (x1,13 à x1,33 du temps) : ici x1,03 à x1,57. Ce conteneur n'est pas la cible : sur un Mac avec GPU le coût de remplissage d'écran est très différent.
- Niveaux de qualité (série B, vs ancien) : Élevée (3) = 9,3 i/s à z 0,42 (x3,2 le temps actif : à éviter par défaut, correct) ; Légère (1) et Minimale (0) : +5 % à +13 % de temps actif à z 0,42, et égales ou meilleures que l'ancien à z 0,8-1,5 (bruit de mesure). Donc le coût vient surtout des ombres de contact : niveau 1 ~ parité avec l'ancien.
- Gouverneur (`?qualite=auto`, forcé hors automate) : testé 28 s : niveau 2 -> 1 (à ~13 s) -> 0 (à ~21 s), réglage mémorisé (`localStorage wse-qualite {"lvl":0,"auto":true}`), jeu intact et toujours beau au niveau 0 (`gouverneur_apres_baisse_niveau0.jpg`), 0 erreur. Réserves : (i) le message au joueur n'a pas pu être constaté (mon sélecteur de toast n'a rien trouvé ; le test `t194` annonce « joueur prévenu » mais n'affirme pas le message : `msg:false` dans sa sortie) ; (ii) la baisse est mémorisée en `auto:true` sans jamais remonter : un pic de lenteur ponctuel (> 28 ms moyen pendant 2,5 s, après 6 s de grâce) dégrade la qualité durablement jusqu'à ce que le joueur la remonte dans Réglages. Acceptable, à signaler à Rémy.
- `?qualite=0,1,2,3` : chaque niveau charge sans erreur, sans 404, rendu correct.

## 5. Tests exécutés (par moi, `tools/tests/run.js`)

| Test | Résultat |
|---|---|
| t192 rendu par défaut (identité pixel `?rendu=ancien`, interrupteurs, assets, poids) | **PASS** (28 contrôles ; `?rendu=ancien` identique à l'ancien build sur 3 vues, 0 px) |
| t193 livraison http | **PASS** (14 contrôles) |
| t194 qualité graphique | **PASS** (8 contrôles) |
| t125 esthétique | **PASS** (18 contrôles) |
| t138 cohérence bâti | **PASS** (11 contrôles) |

Bilan lot t192+t193+t194 : 50 PASS / 0 FAIL ; t125+t138 : 29 PASS / 0 FAIL. Aucun échec.

## 6. Diff, secrets, binaires, assets verrouillés

- 2c30916 : 39 fichiers (15 captures JPEG de comparaison `rendu_defaut/*_v2.jpg`, `Dockerfile`, `.dockerignore`, `server.js`, `game.template.html`, tests, doc, 6 PNG de chantier naval v2 copiés = 1,1 Mo, 1 sprite FLUX `aaa_bur4_a.webp` 125 Ko et ses JSON). fbf7888 : `city.html` seul (25,5 Mo, 17,4 Mo compressé git).
- Aucune suppression de fichier dans les deux commits (0 `D`). Aucun asset verrouillé touché (`tools/factory_ai/ASSETS_VERROUILLES.md` : les PNG de chantier naval sont **copiés**, pas déplacés ; les originaux restent sous `assets/phase2_hd`).
- Aucun secret (grep `.env`, token, key, pem), aucun chemin personnel (`/home/user`, `/Users/...`, `remysanoner`) dans `city.html`.
- Plus gros binaires : `city.html` 25,5 Mo, `chantier_naval_v2.png` 676 Ko : OK pour un push GitHub.
- `bur4_a` FLUX copié dans `assets/batiments_flux` mais le test confirme qu'un seul FLUX (`bou3_c`) est actif par défaut.

### Hygiène du dépôt (important avant de pousser)
Le **working tree** a **3 675 fichiers suivis supprimés, non commités** (`assets/vaches_v4`, `vaches_v41`, `vaches_v42`, `vaches_v5`) et 2 fichiers modifiés (`tools/factory_ai/flux_tout/orchestrateur.py`, `moteur_diffusers.py`) ainsi que ~180 fichiers non suivis : probablement du ménage de disque et le travail du lot FLUX. Ils ne font pas partie des deux commits. **Pousser uniquement les commits existants ; ne pas faire `git add -A` ni `commit -a`**, sinon la suppression de 780 000 lignes de binaires partirait en ligne. Ces fichiers restent récupérables dans l'historique git.

## 7. Ce qui est mieux / pire que l'ancien

**Mieux** : sol (pavés, joints, herbe texturée, terre moins en taches géantes), voirie (marquages, trottoirs, passages piétons, feux), toits à pans et façades plausibles, mobilier urbain, ombres de bâtiments Blender, cohérence de palette, aucune dalle grise uniforme, aucun objet flottant constaté, `?rendu=ancien` toujours identique au pixel.
**Pire ou à surveiller** : coût de rendu supérieur (parité seulement en qualité Légère) ; ombres sombres sous les usines à ancien sprite ; arbres de place coupés par le pavé ; pop-in bref après un saut de caméra ; livraison plus lourde (17 Mo gzip de HTML + 15 Mo d'images à la demande, comme avant pour le HTML) ; `?vie=1` absent en ligne.

## 8. Défauts

**Bloquants : aucun.**

**Non bloquants, par ordre de gravité**
1. Performance non mesurée sur GPU ; ici x1,03 à x1,57 le temps de l'ancien. À mesurer sur le Mac : `DPR=2 QUALITES=2,1,0 node wall-street-empire/tools/mesure_rendu_fps.js`.
2. Ombres sombres à bords durs sous les petites usines et le data center.
3. Arbres de place à la couronne coupée par une dalle d'esplanade.
4. Gouverneur : baisse mémorisée sans remontée automatique ; message au joueur non constaté (test sans assertion).
5. Pop-in transitoire du sol après un saut de caméra (0,4-1,2 s sans GPU).
6. `docker build` non exécuté ; branche suivie par Render/Fly inconnue depuis le dépôt (la branche par défaut `master` ne contient pas le jeu).
7. Hygiène du dépôt (3 675 suppressions non commitées).

## 9. Non fait, dit franchement
Pas de test Safari/Firefox, pas de GPU, pas de `docker build`, pas de test multijoueur (WebSocket), pas de cycle jour/nuit complet, pas de passage de chacun des 153 sprites Blender (audits antérieurs réputés valables), pas de partie longue (> 40 jours) sous le gouverneur. Le message du gouverneur n'a pas été constaté à l'écran.

## 10. Liste des captures (`assets/_apercus/audit/v2_rendu/`)
- Paires défaut / ancien 1280x900 : `def_*.jpg` et `anc_*.jpg` pour `ville_large`, `ville_centre`, `zoom_centre_nord`, `zoom_centre_est`, `zoom_faubourg_sud`, `zoom_faubourg_ouest`, `zoom_tours`, `industrie`, `laiterie`, `gisement_bauxite|clay|copper|limestone|nickel|zinc`.
- Montages : `montage_gisements_def.jpg`, `montage_gisements_anc.jpg`, `montage_def_nord_nordest_ouest.jpg`, `montage_def_sudest_sudouest_est.jpg`, `montage_def_centre_stade_gisement_nord.jpg`.
- Zone industrielle (11 bâtiments posés, ancien à gauche, défaut à droite) : `comparaison_zone_industrielle_indA.jpg`, `..._indB.jpg`.
- Zooms de défauts : `zoom_def_industrie_ombres.jpg`, `zoom_def_faubourg_ouest_mat.jpg`, `zoom_arbre_coupe_anc_vs_def.jpg`, `zoom_def_petits_objets.jpg`.
- Haute définition (DPR 2) : `dpr2_def_centre_cafe_parking.jpg`, `dpr2_def_faubourg_sud.jpg`.
- Pop-in : `popin_def_vue_large_400ms.jpg`, `popin_def_vue_large_2500ms.jpg`. Gouverneur : `gouverneur_apres_baisse_niveau0.jpg`.
