# Journal de nuit
- 18/11 ~00h30 Paris : 10 agents en cours (mall MBK, marges, e-commerce, terrain, brevets, maïs/colza, ville vivante, sol/routes, magasins spécialisés, aéroport).
- Charte visuelle + revue qualité n°1 écrites et envoyées dans RETOURS.md. Aucune fusion encore (agents non terminés).
- ~02h Paris (redémarrage conteneur : agents arrêtés, leurs commits récupérés) : fusionnés mall Guggenheim, ville vivante, maïs/colza, brevets/R&D, valeur du terrain, marges (pouvoir de marché), magasins spécialisés, e-commerce/export, sol/routes/eau HD. Tests ciblés verts (t01, t44–t52).
- Reste : aéroport (worktree aba7d89 non commité, à relancer), suite complète seule, t34 (durée) sur machine au repos, croissance/emplois ville, médias, stock négatif dentifrice, grade de saturation au build.
- 19/11 ~19h Paris : fusionnés et poussés : chaîne/prix (Capitalism Lab), marque/R&D, concurrence IA (rivaux qui fabriquent), mobile/UI (carte visible 65 %), croissance de ville (5,4 M d'habitants en actif), data center campus, tailles/grille, enseignes, audit visuel, produits/fermes, intérieurs. Suite complète verte (perfs sous charge tolérées). Prochains : équilibre économique après croissance, négociant/banquier IA, technologie des rivaux, parties 8 joueurs + personas.
- 19/11 ~21h Paris : fusionnés : équilibre économique (missions gratuites corrigées, rivaux aventureux/faillites, banquier), négociant+banquier IA actifs (t66 26/26), assets Cowork (port, magasins v2). Suite relancée. Reste : promoteur « bon » −14/−17 % à confirmer (10 graines), rivaux avec technologie par produit, intégration sprites port/magasins v2, hôpital/pharmacie en croix (Cowork), parties 8 joueurs + personas ICP.

---

# Boucle gameplay — cycle 1 (14/12/2026) : mesure de référence + diagnostic, aucune modification de code

Règles : docs/BOUCLE_GAMEPLAY.md. Machine très chargée (autre agent en génération d'images, charge 10-19 sur 4 cœurs) : les durées sont gonflées ×3 à ×5, pas les chiffres de simulation. Build : `python3 wall-street-empire/tools/build.py` (HEAD a34d872). Captures : `wall-street-empire/assets/_apercus_jeu/diagnostic_cycle1/` (16 JPEG).

## 1. Référence mesurée (étape 1)

### 1.1 Suite de tests (`NODE_PATH=$(npm root -g) node wall-street-empire/tools/tests/run.js`)
**137 fichiers `tNN_*.js` couverts sur 137** (lancés en 4 processus parallèles : un run séquentiel prévoyait > 4 h sous charge) : **2 519 PASS, 115 FAIL dans 52 fichiers**. Liste complète et libellés : `docs/journal/base_tests_cycle1.md` (= base des échecs existants, aucun corrigé). Sur les 115, ~24 sont des mesures de durée / délais de page ou de clic très probablement dues à la charge machine (non relancés au repos).
Échecs fonctionnels stables à connaître, liés au gameplay : t08_chaines (chaîne du pain EBITDA −1 %, retour « Infinity an », cohérent avec `chain_audit`), t83_rythme (industriel : 593 j entre deux jalons au lieu de ≤ 400 ; 2 missions de caste sur 3), t65_equilibre (caste la plus faible 0,20, la plus forte 4,79, valeur médiane j1080 = 267 M$ pour 40-160 attendus), t02_marges (s1 EBITDA −8,3 %), t03_elasticite (volume long terme 0 %), t06_coherence (écarts > 1 % entre écrans : salaires, ventes pain/ustensiles, production Empire), t10_arbre, t11_marche_mur, t47_brevets, t48_valeur_terrain, t75_coo (82 % au lieu de 90-95 %), t74_paliers (EBITDA des paliers), t60_interieurs (« conseil juste » : message « baisse le prix » alors que les rayons sont saturés). Beaucoup d'autres tiennent au bâtiment `falgae` (ferme d'algues : t58, t60, t108, t55, t59) et aux anciennes sauvegardes (gisements « sable → granulats » : t30, t38, t51).

### 1.2 Bots (parties jouées par `bot_lib.js`, Round Normal 10 M$, niveau IA 4, événements coupés, 1 graine par défaut)
Commandes : `MODE=round PROFILE=bon|casual|lent node tools/bot_round.js` ; `MODE=s2 PROFILE=bon node tools/bot_round.js` ; `node tools/sim_batch.js <sortie.jsonl> --native --seeds 1 --days 1800 --workers 1` ; `node tools/chain_audit.js bread 120` ; `node tools/bench_magasins.js mall` ; `node tools/macro_audit.js 3600 7`.

| Mesure | Résultat |
|---|---|
| Round, bot « bon » | 1 Md$ gagné au **jour 2 068 sur 7 200 (≈ 26 min sur 90)** ; val. 169 M$ au jour 720, 497 M$ au jour 1 440 ; dette finale 462 M$ (levier) ; rivaux 50-94 M$ à la fin ; rang 1/6 dès le jour 720 |
| Round, bot « casual » (agit 1 jour sur 12, 50 % de jours perdus, levier 25 %) | victoire au **jour 2 208 (≈ 28 min)** ; rivaux 57-101 M$ |
| Round, bot « lent » | victoire au **jour 2 208** ; rivaux 53-124 M$ |
| Scénario 2 (« 60 M$ en 75 min »), bot « bon » | gagné au **jour 336 (≈ 4 min sur 75)** |
| Premier mois net > 0 (6 castes, `--native`, 1 800 j) | 1er relevé positif aux jours 100-102 pour toutes ; 0 à 1 relevé net négatif sur 18 |
| Valeur j120 / j360 / j900 / fin (j1836), M$ | agriculteur 19 / 25 / 180 / 562 ; banquier 29 / 102 / 325 / 994 ; négociant 18 / 25 / 39 / 330 ; **industriel 13,2 / 13,4 / 15,3 / 32,7 (rang 3)** ; promoteur 21 / 51 / 132 / 690 ; innovateur 35 / 144 / 438 / 1 011 |
| Argent inactif (trésorerie / valeur, moyenne sur la partie) | banquier 0,77 ; industriel 0,47 ; agriculteur 0,26 ; négociant 0,17 ; innovateur 0,08 ; promoteur 0,06 |
| Chaîne du pain complète (`chain_audit bread 120`, capex 8 M$) | **EBITDA global −3 294 $/j (−5 %), « retour jamais »** ; ferme de blé −7 043 $/j (limite « alert »), boulangerie +2 706 $/j, supermarchés +8 165 $/j ; stock de pain 10 489 u pour 1 498 vendus/j |
| Magasins (`bench_magasins mall`, 30 j) | Petit marché EBITDA 34 % retour 1,0 an ; supermarché 26 % / 2,2 ans ; hypermarché 20 % / 3,9 ans ; **Maison du Numérique 62 % / 0,4 an ; Maison de luxe 60 % / 0,6 an ; Brico 47 % / 1,0 an** ; **Boutique de mode −119 % (18 articles/j, capex 0,8 M$)** ; Pharmacie −6 % ; Maison et déco −7 % |
| Macro (3 600 j, graine 7) | croissance moy. 2,7 % (min −3,7 / max 6,9), inflation 1,6 %, chômage 7,9 % (3,0-15,2), récessions 11 % du temps ; corrélations : Phillips −0,40, Okun −0,78, Taylor 0,76, taux emprunt/directeur 0,65 (attendu > 0,8), appétit/croissance 0,56 |

Non mesurés ce cycle (hors périmètre ou trop lourds sous charge) : faillites (aucune observée dans les 6 parties natives ni dans les 3 Rounds), dérive des prix à long terme (`bench_pouvoir.js`, `concurrence_sim.js` non relancés), parties 8 joueurs.

## 2. Diagnostic du novice (étape 2)

Parcours : Round Normal, ville de 100 000 hab., Baron industriel, 1280×720, Chromium headless, vrais clics souris, puis jours avancés par `W.step()` (≈ 1,1 j/s à vitesse ×1 : 20 min de jeu ≈ 1 400 jours). Scripts jetables dans le scratchpad de session, non versionnés. Constats **vérifiés** (chiffres lus dans le jeu) sauf mention « hypothèse ».

**Premières minutes**
- Aucune consigne visible : le bandeau Objectifs/Rang est masqué par défaut (`body.noobj`, ligne 1075/1573 de game.template.html). Seule l'icône « ? » parle, et dit quatre choses à un industriel : « Clique sur le Mall », « Mission 1/9 : Construis ta première usine », « Prochaine mission : puits ou mine », « Commence par un petit marché ». En scénario 1 une flèche jaune montre l'onglet Commerce ; en Round, rien (capture 05).
- Barre de gauche : 17 icônes sans libellé ; carte lisible et belle (capture 04), coûts tronqués (« Médias 18 000 000… »).
- 9 clics pour avoir une usine qui produit (catégorie, famille, type, poser, outil Main, clic, « Ouvrir le catalogue », produit, Échap). Le clic sur l'usine ouvre directement l'intérieur plein écran.
- Le catalogue propose en tête « Outillage à main, +32 672 $ par mois (estimation) » (capture 14).

**La trappe principale (mesurée)** : bouton « Fabriquer ici » sur cette carte → l'usine s'assigne (`easyLaunch`, ligne 13140), aucune mine, aucun magasin, aucun devis. 30 jours plus tard : HUD **−357 082 $/mois** (CA 692 841 $ = exports à 66 % du prix ; importations −998 960 $), trésorerie qui baisse de 12 700 $/jour. Écart avec l'estimation : **−390 k$/mois**. Cause : l'outillage ne se vend que dans un magasin « Brico » (`PRODUCT_FAMILY.diy`) ; le Petit marché ne le met pas en rayon (ventes 0, exports 2 303 u/j pour une demande de 1 535).
- L'usine ne le dit pas là où on regarde : « Marge nette actuelle 3 $/u » en vert, « Ventes/demande 0 / 1 535 » en rouge sans cause, Achats « Coût matière 0 $/u », « Matière — », stock vide alors qu'elle sort 2 424 u/j (capture 16). La vraie ligne (« Surproduction +767/j · Export 2 302,9/j : −11 595 $/j ») n'est que dans la vue caméra « Vente » (capture 32). La liste « Mes établissements » affiche +62 523 $/mois pour le pain (EBE) pendant que le HUD affiche +43 611 : deux résultats différents sans légende.
- Finances > Bilan explique bien (Exports +692 841, Importations −998 960, Salaires −31 086) mais le tableau « Économie des secteurs » donne à la même usine EBITDA −3 % (production valorisée au prix plein, non encaissée) : le jargon (EBE, production interne, marge brute) contredit le résultat en cash.
- Écran usine à 1280×720 : ~24 commandes visibles (5 vues caméra, Équipe/Réglages/Objectifs/Galerie/Son/Plein écran, 6 outils, 4 boutons bas) ; panneaux « Achats » et « Fabrication » qui se chevauchent avec « Masquer les liaisons » ; l'action principale (« Ouvrir le catalogue ») est une ligne minuscule en haut à droite (captures 13, 16).

**Après la première usine**
- Pain + Petit marché (le chemin « normal ») : +1,5 k$/jour net, valeur 12,07 → 12,33 M$ en 210 jours (+2 %), trésorerie ≈ 11 M$ (90 % de la valeur) inactive pendant 240 jours. Le conseil du jour 240 propose « Importe un produit du port… gain ≈ +14 946 $/mois, coût 0 $ » et « Phase 1/4 » : aucune piste d'investissement de la trésorerie. Pendant ce temps le bot « bon » passe à 169 M$ au jour 720.
- Petit marché posé = 0/4 rayons, **−5 240 $/mois** tant qu'on n'a pas ouvert le Mall, cliqué l'enseigne, puis « Remplir » (capture 23). Seule la liste « Mes établissements » le dit (« Aucune marchandise sélectionnée », en rouge).
- Les primes de mission rapportent plus que l'économie : 4 missions = **2,05 M$ en 240 jours** (« Obtenir 25 % de part de marché » : +1,2 M$ au jour 2, sans une vente en magasin ; « Lancer un produit fini » +400 k$ ; usine au port +250 k$ ; petit marché +200 k$) contre ≈ +0,26 M$ de gains d'exploitation.
- Bruit : 175 lignes de journal en 240 jours (0,73/jour), dont « Goulot de production » ×14, « Les habitants manquent de biens » ×10, 4 badges « maîtrise » le même jour (jour 30) ; 174 Diamants + points de connaissance + crédits labo + primes : cinq monnaies. « Atelier niv. 4 » et « 1 000 unités sans arrêt » atteints en 2 jours.
- Écran Chaîne : « Goulots 1 » alors que la fiche bâtiment dit « Aucun goulot » ; bloc « COO premium simulé » en pleine page.
- Rang en Round : 6/6 affiché au départ (rivaux ~19,5 M$ pour 10 M$) ; en scénario 1 : 3 M$ contre 26-38 M$ (rang 4/4 au jour 41).

**Absurdités économiques mesurées** (voir 1.2) : retour 0,4 an pour la Maison du Numérique contre « jamais » pour la chaîne du pain complète ; Boutique de mode −119 % ; industriel natif à 13-15 M$ pendant 900 jours ; Round gagné en ≈ 27 min par tous les profils de bot (objectif prévu 90 min).

## 3. Cibles classées (étape 3) : score = gêne × fréquence / coût

| # | Cible | Gêne | Fréq. | Coût | Score | Hypothèse chiffrée | Mesure à surveiller | Fichiers |
|---|---|---:|---:|---:|---:|---|---|---|
| 1 | **Verdict de perte lisible sur l'usine** : une ligne d'état (« Perd 11 595 $/j : tout part à l'export à 66 % ; aucun de tes magasins ne le vend ») dans la vue par défaut de l'usine et dans « Mes établissements » ; marge nette affichée en cash, pas en valeur interne | 5 | 5 | 2 | **12,5** | Si le verdict est visible d'emblée, le nombre de clics pour lire la cause d'une perte passe de ≥ 3 (Vente + sortie du mode) à 0 et le résultat de l'usine n'est plus contredit par une marge verte | clics/temps pour la cause (capture avant/après) ; test : usine déficitaire ⇒ texte présent, signe égal au HUD | game.template.html : `facAdvice` 17654, `carnetHTML` 17666, bloc « Marge nette actuelle » 14211, liste « Mes établissements » |
| 2 | Primes de mission en argent : 2,05 M$ en 240 j (20 % du capital) ; « 25 % de part » payé sans vente | 2 | 5 | 1 | 10 | Si la part de marché ne compte que les ventes en magasin, la prime tombe de +1,2 M$ au jour 2 à ≥ jour 120 ; ou primes en Diamants | trésorerie jour 42 (14,5 M$ aujourd'hui) | `MISSIONS` 4914 (mp2, `maxShare`), `MISSION_K` 4276 |
| 3 | Consigne de départ unique et visible (Round) | 4 | 5 | 2 | 10 | 4 conseils contradictoires → 1 selon la caste ; premier bâtiment utile posé en < 2 min | nb de consignes distinctes dans « ? » ; délai au 1er bâtiment | `coach` (tips 19323), `noobj` 1075/1573, `helpp` |
| 4 | Trésorerie dormante, conseils micro (+15 k$/mois) | 5 | 5 | 3 | 8,3 | Conseil « investis X : retour N mois » quand trésorerie/valeur > 50 % : plateau de 7 mois (+2 %) réduit | trésorerie/valeur à j240 (0,90 aujourd'hui) ; valeur à j240 | coach `ways` 23895, `bestShop` |
| 5 | Pose d'un magasin = rayons vides, −5 k$/mois | 4 | 4 | 2 | 8 | Remplissage auto à la pose (ou alerte à la pose) : magasins à 0 rayon après 30 j de 100 % à 0 | magasins « noshelf » ; résultat mensuel du 1er magasin (−5 240 → ≥ +9 000) | `placeAuto`/`place` shops, `shopUI.act` « autoslots », 14169 |
| 6 | Bruit : 175 lignes/240 j, doublons, 5 monnaies | 3 | 5 | 2 | 7,5 | Regrouper « Goulot » et « manquent de biens » (1 par 30 j) : 175 → ~80 lignes/240 j | lignes de journal par 100 jours ; doublons par préfixe | `say` 10817, 10003, `SCM_BADGES` 6531 |
| 7 | « Fabriquer ici » ≠ estimation affichée | 5 | 4 | 3 | 6,7 | Si le bouton montre le devis (usine + mine + magasin) ou avertit « aucun magasin ne le vend », la perte à 30 j de la carte n°1 passe de −357 k$/mois à ≥ 0 ou n'est plus lancée sans alerte | résultat à 30 j de chaque carte recommandée (écart estimation/réel) | `mkSuggest` 12893, `makehere` 13140, `easyLaunch` 12510, 18402 |
| 8 | Écran usine à 24 commandes, libellés qui se chevauchent | 4 | 5 | 4 | 5 | Regrouper/masquer : ≤ 12 commandes visibles sans perte de fonction | nb de commandes visibles (mesure DOM), chevauchements (`ui_audit.js`) | rendu immersif de `renderBuilding` 14216 |
| 9 | Équilibre : boutiques et chaînes déficitaires par défaut face à Numérique/Luxe | 4 | 3 | 4 | 3 | Mode −119 % → ≥ +10 % sans toucher aux autres ; pain complet de −5 % à ≥ +12 % (test t65 en échec aujourd'hui) | EBITDA bench_magasins, chain_audit bread | `PROFILE` magasins, ferme de blé, prix de gros |
| 10 | Rythme du Round : victoire en ≈ 27 min / 90, rivaux à 5-10 % de la valeur du joueur | 3 | 3 | 4 | 2,25 | À arbitrer avec Rémy (voir QUESTIONS) | jour de victoire des bots (2 068-2 208 aujourd'hui) | rivaux `stepRivalsAI` 3761, `CURVE` 23538, niveau IA |

**Recommandation cible n°1 (petite, testable)** : sans toucher à l'économie. Dans la vue par défaut de l'usine (bandeau « Produit en cours ») et sur la ligne « Mes établissements », afficher le résultat en cash du jour (« Perd 11 595 $/j · tout part à l'export, aucun magasin ne le vend ») calculé depuis les chiffres que `facBook` fournit déjà (xRev, xLoss, sold, exp, dem). Critères d'acceptation : (a) usine du jour 32 du scénario « Outillage à main » ⇒ texte présent avec −11 5xx $/j ; (b) usine rentable ⇒ pas de verdict rouge ; (c) signe et ordre de grandeur égaux au HUD ; (d) aucun nouveau test en échec ; (e) capture avant/après. Dans la foulée, si le budget le permet, la cible « Fabriquer ici » (avertissement ou devis, n°7) en second changement.


---

# Boucle gameplay — cycle 1, changement n°1 (14/12/2026) : résultat en cash lisible sur l'usine (cible n°1)

**Cible** : l'usine « Outillage à main / Fabriquer ici » affichait « Marge nette 3 $/u » en vert alors qu'elle perdait ≈ 14 000 $/j. **Hypothèse** : si le résultat en cash et sa cause sont visibles d'emblée, le joueur lit la perte sans ouvrir la vue « Vente » (≥ 3 clics avant, 0 après) et l'écran ne contredit plus le HUD. **Périmètre** : affichage et texte uniquement, aucune règle d'économie modifiée. Statut : **à vérifier par un autre agent** (ne pas considérer comme « vérifié » avant sa relecture).

## Mesure avant / après (jeu réel, Chromium headless 1280×720, scénario du journal : Baron industriel, 10 M$, Petite usine au port + Petit marché, `easyLaunch(usine, 'handtools')`, 32 jours simulés)
| | Avant | Après |
|---|---|---|
| Vue par défaut de l'usine (cartes à droite) | « Marge nette actuelle **3 $/u** » en vert ; « Ventes/demande 0 / 1 478,7 » sans cause | Bloc rouge **« Perd 13 951 $ /j en cash — export à 67 % du prix, aucun magasin ne le vend »** ; la marge unitaire passe en gris-bleu et s'intitule « Marge nette /u (au cours) » |
| Bureau (carnet de commandes) | Pas de résultat chiffré en cash ; conseil possible « Rien à changer » | « Résultat en cash : Perd 13 951 $ /j » + cause complète (export, aucun magasin, matières importées 37 066 $/j) ; conseil aligné quand l'usine perd |
| Mes établissements, ligne de l'usine | −46 592 $/mois (valeur interne), texte « Usine déficitaire : les intrants coûtent plus… » ; total −40 080 $/mois | **−418 519 $/mois en cash**, ligne rouge « Perd 13 951 $ /j : export à 67 % du prix, aucun magasin ne le vend, matières importées… » ; total **−412 007 $/mois** (HUD du même jour : −382 597 $/mois) |
| Écart avec le résultat net du jeu (`S.fin.net`, jour 32) | c.profit −1 553 $/j contre net −13 739 $/j (÷ 9) | cash −13 951 $/j contre net −13 739 $/j (+ 1,5 %) |
| Carte « Fabriquer ici » (Outillage à main, avant lancement) | « +33 374 $ par mois (estimation) » sans alerte | « +33 374 $ par mois (estimation, pas une mesure) » + alerte orange « Aucun de tes magasins ne le met en rayon : le surplus partirait à l'export, à prix réduit. Le chiffre ci-dessus suppose un magasin qui le vend. » (drapeau `noShop` déjà calculé par `mkSim`) |

Formule (`facCash`, produits finis seulement) : cash/j = export (S._xv du produit) + ventes en rayon × prix de l'usine (transfert interne), au prorata de la part de production de l'usine, moins matières **importées** (`c.inImp`), salaires, entretien, transport. Limites : valeur du dernier jour (peut être irrégulière si l'export est par à-coups) ; composants non couverts (pas de verdict) ; les ventes en rayon sont valorisées au prix de l'usine, pas au prix de rayon.

## Fichiers
`game.template.html` (+ `city.html` reconstruit) : `facCash` (nouveau), `facBook` (v.cs), `facAdvice` (cohérence), `carnetHTML`, `stageOv` (bloc `.kcv` + CSS), `vnMyb` (`vnCs`/`vnRes`, CSS `.myr small.cash`), `sgCardHTML` (`.sgwn`), exports `WSE.fac.cash` et `WSE.mk.card` pour les tests. Test ajouté : `tools/tests/t142_resultat_cash.js` (16 vérifications). Captures : `docs/journal/captures/cycle1_c1/` (`avant_usine.png`, `apres_usine.png`, `avant_etablissements.png`, `apres_etablissements.png`, `apres_catalogue.png`).

## Tests
Lancés après build (`NODE_PATH=$(npm root -g) node wall-street-empire/tools/tests/run.js <filtres>`, machine moins chargée qu'au cycle de base) :
- **Nouveau** `t142_resultat_cash.js` : 16 PASS / 0 FAIL (échoue sur l'ancien code : pas de `facCash`, pas de bloc rouge, pas d'alerte « Fabriquer ici »).
- Lot ciblé (t06, t09, t14, t41, t103, t105, t106, t142) : 150 PASS / 4 FAIL, les 4 FAIL = exactement ceux de t06_coherence dans `docs/journal/base_tests_cycle1.md` (salaires, ventes ustensiles/pain, production Empire). t105 passe (il échouait en base sur un délai de clic dû à la charge).
- Lot élargi (t01, t04, t05, t07, t12, t24, t35, t43, t44, t60, t102, t113, t123) : 222 PASS / 7 FAIL, tous dans la base connue : t43 ×3 (maillon limite, campagne, pic enregistré), t60 ×4 (falgae ×2, « carnet = simulation », « conseil juste »). **Aucun nouvel échec.**
- Non relancé : la suite complète (137 fichiers, > 4 h sous charge) ; bots de parties (aucune règle de simulation modifiée, donc leurs chiffres ne changent pas).
- Un défaut trouvé et corrigé en cours de route : un premier bloc plus haut décalait la carte « Carnet de commandes » du canevas sous la barre d'outils ; le bloc a été compacté (libellé « en cash » sur la ligne du titre, cause limitée à 2 éléments dans la vue par défaut ; les 3 éléments sont dans le bureau et « Mes établissements »).

## Relecture indépendante (cycle 1, changement n°1, commit 73819c8) — VERDICT : ACCEPTÉ

Relecteur : agent distinct de l'implémenteur. Rebuild fait (`city.html` identique à celui du commit : `git status` propre après `tools/build.py`).

1. **Économie intacte : vérifié.** Le diff de `game.template.html` ne contient que : CSS (`.sgwn`, `.kp .kcv`, `.myr small.cash`), HTML/texte (carte « Fabriquer ici », bloc de la vue dessus, carnet, « Mes établissements »), la fonction `facCash` (lecture seule de `v`, `c.inImp/wages/upk/transport/profit/days`, aucune écriture), un cas de plus en fin de `facAdvice` (texte du conseil, appelé seulement depuis `facBook`, lui-même appelé uniquement par des écrans), `vnCs/vnRes` (affichage) et l'export `WSE.fac.cash` (+ l'export test déjà prévu). Aucune écriture dans `S`, aucun appel depuis `step()`/bots. Les seules sorties de simulation touchées : aucune.
2. **Formule : juste.** Recalcul indépendant dans le navigateur (S.prod[g].sold/exp, S._xv, prodPrice, c.inImp/wages/upk/transport) : Outillage à main, usine perdante, jour 32 : export 25 206,5 − matières importées 37 066,4 − frais 2 090,7 = **−13 950,6 $/j**, identique à l'affichage « Perd 13 951 $ /j » ; net du jeu (`S.fin.net`) −13 739 (écart 1,5 %). Cas « 2 usines, même produit » (14 petits magasins std) : parts 49,9 % / 50,1 %, cash −18 924 et −11 675 = recalcul à la main au dollar près (l'écart entre les deux vient de leurs importations propres). Cas rentable : arithmétique vérifiée à la main sur t142 (800 − 100 − 60 = 640 ; part 50 % : 400 − 160 = 240), **mais aucun cas rentable réel n'a pu être produit en jeu** (toutes les usines de produits finis testées — outillage, ustensiles, pain, T-shirts — perdent avec des matières importées au prix du port) : le chemin « Gagne » n'est testé que sur des valeurs injectées.
3. **Cas limites : OK, 0 erreur console.** Usine sans production : `facBook` renvoie null, aucun bloc, « Aucun produit / Ouvrir le catalogue » inchangé ; avant le jour 1 (`c.days = 0`) : `cs = null`, conseil « Laisse tourner une journée » ; jour 1 : verdict affiché (valeur du premier jour, peut être transitoire) ; composant (acier) : pas de bloc, ancien affichage « Marge nette actuelle » ; ancienne sauvegarde simulée (sans `S._dw`, `S._xv`, `c.days`, `c.inImp`, `c.wages`) : `cs = null`, carnet OK, pas d'exception. Écrans 1280, 800 et 390 px : pas de défilement horizontal, bloc lisible à 800 px, lignes « Mes établissements » à 390 px lisibles (nom de l'usine tronqué par « … », cause sur 4 lignes, acceptable).
4. **Lisibilité novice : bonne, 3 réserves mineures (non bloquantes).** (a) « export à 67 % du prix » : un novice peut ne pas comprendre qu'on revend à l'étranger à 67 % du prix normal ; (b) « Marge nette /u (au cours) » : « au cours » est du jargon ; (c) sur téléphone (< 600 px) le bloc de la vue dessus n'apparaît pas (le panneau `.kp` est masqué depuis toujours par `@media (max-width:599px)`), seuls le carnet et « Mes établissements » portent l'information. Autres remarques : quand la production dépasse très largement la demande (pain : 22 900/j produits pour 68/j demandés), la « cause » citée est « matières importées » alors que la vraie cause est la surproduction (le conseil juste dessous la dit bien) ; le bandeau de gauche « Marge /cycle +386 $ » reste vert (hors périmètre).
5. **Limites de méthode.** Total « Mes établissements » : usines en cash (exclut `inLoc`, transferts internes), autres bâtiments en `c.profit` (qui valorise leur production vendue à l'interne) : risque de léger surcompte quand une usine se nourrit de ses propres extracteurs. Je n'ai pas pu produire `inLoc > 0` en jeu (les usines importaient tout), donc **non vérifié** ; ordre de grandeur actuel : total −412 007 $/mois contre −382 597 du HUD (avant : −40 080).
6. **Tests.** t142 : 16 PASS / 0 FAIL. Lot voisin (t02, t06, t08_scenarios, t08_chaines, t100, t105, t103, t124, t137, t14, t41, t60) : tous les FAIL sont dans `base_tests_cycle1.md` (t02 ×3, t06 ×4, t08_scenarios ×4, t105 délai de clic [charge], t60 ×4 dont « conseil juste : rayons saturés » et « carnet = simulation »). Un FAIL de t100 (« survol (Auto) … +5 ms », mesure de durée) absent de la base : relancé seul, **t100 = 24 PASS / 0 FAIL** (aléa de charge). **Aucun nouvel échec.**

**Verdict : ACCEPTÉ.** Pas de revert. Suites possibles (petites) : reformuler (a) et (b), afficher le verdict sur téléphone, valider le cas « Gagne » sur une chaîne réelle rentable.


---

# Boucle gameplay — cycle 1, changement n°2A (15/12/2026) : les 3 réserves de la relecture du changement n°1 (affichage seulement)

**Cible** : corriger les réserves (a), (b) et la cause « matières importées » de la relecture du changement n°1. **Statut** : à vérifier par un autre agent. Aucune règle d'économie touchée (texte et libellés seulement).

| | Avant | Après |
|---|---|---|
| (a) Cause d'export | « export à 67 % du prix » | « surplus vendu à l'étranger à 67 % du prix local » (vue de l'usine, carnet, « Mes établissements ») ; note du carnet : « Vendu à l'étranger, le surplus rapporte 67 % du prix local. » |
| (b) Jargon | « Marge nette /u (au cours) » | « Marge nette /u » |
| (c) Produit en surproduction (pain : 22 895 u/j fabriquées pour 65 demandées, 0 export, le surplus s'accumule) | Verdict « Perd 14 669 $ /j — matières importées 12 262 $ /j » alors que le conseil dit « tu produis plus qu'on ne te demande » | « Perd 14 669 $ /j — surproduction : tu fabriques 22 895 /j, la ville en demande 65 /j » (même cause que le conseil ; les importations ne sont plus citées dans ce cas) |

Règle de cause (`facCash`) : s'il n'y a pas « aucun magasin ne le vend » et que l'état est « surproduction » avec au moins 30 % de la production en trop, la cause est la surproduction ; sinon l'ordre reste export, magasins, importations (cas Outillage à main inchangé : « surplus vendu à l'étranger à 67 % du prix local, aucun magasin ne le vend, matières importées 37 066 $ /j »).

**Test** : `t142_resultat_cash.js` mis à jour (nouveaux libellés, absence de « au cours ») et 2 vérifications ajoutées (pain en surproduction : cause = surproduction avec les deux chiffres, identique au conseil et au carnet) : 18 PASS / 0 FAIL ; les nouvelles vérifications échouent sur l'ancien code. Captures : `docs/journal/captures/cycle1_c2/` (`avant_`/`apres_usine_outillage.png`, `…_usine_pain.png`, `…_etablissements.png`). Limite non traitée : sur téléphone (< 600 px) le bloc de la vue dessus reste masqué (réserve (c) de la relecture).


---

# Boucle gameplay — cycle 1, changement n°2B (15/12/2026) : une seule consigne « Prochaine étape », visible, la même dans « ? » (cible n°3)

**Cible** : en Round, aucune consigne visible au départ (bandeau masqué) et l'icône « ? » donnait 4 conseils qui se contredisent (« Clique sur le Mall », « Phase 1/4 », « Prochaine mission : puits ou mine », « Commence par un petit marché »). **Hypothèse** : une ligne visible, calculée sur l'état réel, et un « ? » qui dit la même chose ramènent le nombre de consignes distinctes de 4 à 1. **Périmètre** : affichage seulement (réponse A par défaut à la question n°3 : une ligne, masquable, pendant les 10 premières minutes). Statut : **à vérifier par un autre agent**.

**Ce qui existait et a été réutilisé** : `stuckInfo` (blocages durs : plus d'argent, mines sans débouché, usine sans moyen de vendre), le tutoriel des scénarios (`tutoCur`), le conseiller à jalons (`coachView`, `COACH`), l'aide « ? » (`helpRender`) et les conseils du menu Empire (`advisorTips`). Le bandeau d'objectifs reste masqué (choix « interface sobre ») ; rien n'y est touché. Ajouts : `stuckBlock` (les 3 blocages extraits de `stuckInfo`, qui les appelle), `nextStep()` (la consigne), `updNext()` + élément `#nextstep` (la ligne), `advisorAlerts()` (alertes seules).

**Règles de `nextStep()`, dans l'ordre** (lecture de l'état réel, aucune écriture) : 1 blocage dur (argent, débouché) ; tutoriel du scénario (« Étape i/n : … ») ; 2 aucun commerce ni usine → « Construis ta première boutique : menu Commerce, « Petit marché », sur une case libre près du Mall central » ; 3 usine sans produit → « Ouvre ton usine (clique dessus) et choisis ce qu'elle fabrique » ; 4 un établissement qui ne vend rien : usine dont aucun magasin ne met le produit en rayon (« Aucun de tes magasins ne met « Outillage à main » en rayon : pose un magasin qui le vend, ou change de produit »), magasin aux rayons vides (« Remplis les rayons… »), magasin en rupture (« Import par le port ») ; 5 trésorerie dormante (jour ≥ 90, trésorerie > 50 % de la valeur, jalon payant abordable) → « Ta trésorerie dort (X) : investis-la. <jalon> (coût …) » ; 6 sinon le jalon du conseiller, à défaut le palier à viser.

| | Avant | Après |
|---|---|---|
| Round, départ (industriel) | rien d'affiché ; « ? » : 4 conseils (jalon palier, « Clique sur le Mall », « Prochaine mission : puits ou mine », « Commence par un petit marché ») | ligne « PROCHAINE ÉTAPE : Construis ta première boutique… » en haut à gauche ; « ? » : un seul bloc « Prochaine étape » (même texte + une phrase de pourquoi) |
| Usine d'outillage + petit marché, jour 12 | « ? » : « Ouvre un commerce de plus (2 sur 3) » (ne dit rien de l'usine qui perd) | « Aucun de tes magasins ne met « Outillage à main » en rayon… » |
| Conseiller du menu Empire | piste du jalon + mission + « commence par… » | même consigne en tête, puis 2 alertes au plus (chômage, récession, goulots…) |
| Phone 390 px | rien | ligne visible (5 lignes), pas de défilement horizontal |

La ligne se masque avec la croix (choix mémorisé dans le navigateur) et disparaît d'elle-même après 10 minutes de jeu à vitesse normale ; la consigne reste dans « ? ». Les pistes facultatives (recherche, points de connaissance) ne sont plus dans l'aide « ? » (elles restent dans le menu Empire).

**Test** : `tools/tests/t143_prochaine_etape.js`, 17 vérifications (échoue sur l'ancien code : pas de `#nextstep`, pas de `nextStep`) : départ Round réel (ligne visible, bandeau masqué), texte « première boutique », « ? » avec un seul bloc et sans les anciennes pistes, une vérification par règle (rayons vides, rupture, usine vide, usine sans magasin, plus d'argent, trésorerie dormante), égalité consigne / conseiller du menu dans 6 états, croix + mémorisation, disparition après 10 min, scénario 1 (étape 1/5 du tutoriel), pas d'erreur de page.
**Lot voisin** (t01, t06, t08_scenarios, t09, t14, t41, t60, t61, t98, t103, t105, t142, t143) : 245 PASS / 15 FAIL, dont tous les FAIL hors base sont des aléas de charge : t01 (délai de chargement de la page) et t103 (390 px) relancés seuls = 37 PASS / 0 FAIL ; les autres (t06 ×4, t08_scenarios ×4, t105 [charge], t60 ×4 : falgae ×2, « carnet = simulation », « conseil juste ») sont exactement ceux de `base_tests_cycle1.md`. Aucun nouvel échec.
**Captures** (`docs/journal/captures/cycle1_c2/`) : `avant_`/`apres_round_depart_industriel.png`, `…_round_aide_industriel.png`, `…_round_bureau.png` (usine sans magasin), `…_round_tel.png` (390 px).
**Limites** : la caste n'est pas prise en compte (première boutique pour tous, comme le conseiller à jalons) ; la règle « trésorerie dormante » réutilise le jalon existant du conseiller (pas de nouveau calcul de rendement : cible n°4 du diagnostic reste ouverte) ; le bandeau d'objectifs, s'il est ré-affiché, garde sa ligne « Phase 1/4 » du conseiller (non modifiée) ; texte du bandeau/« ? » non testé en anglais (le jeu est en français).


---

## Relecture indépendante (cycle 1, changement n°2, commits 7863257 [A] et 6ca7c26 [B]) — VERDICTS : A ACCEPTÉ (avec un défaut hérité à corriger), B ACCEPTÉ

Relecteur : agent distinct de l'implémenteur. Rebuild (`tools/build.py`) : `city.html` identique à celui des commits. Jeu réel en Chromium headless (Playwright), serveur `python3 -m http.server 8765`, scripts jetables hors dépôt.

**1. Économie / simulation intacte : vérifié.** Diff A : une ligne de CSS-libellé, `facCash` (lecture de `v`, `c.inImp/wages/upk/transport`), note du carnet, test. Diff B : CSS, un `<div id="nextstep">`, `stuckBlock` (extraction à l'identique des 3 blocages de `stuckInfo`), `nextStep`, `updNext`, `advisorAlerts/advisorTips`, `helpRender`, export `WSE.nextStep/advisorTips`. Aucune écriture dans `S` ni dans les bâtiments. Preuve en jeu : 200 appels de `nextStep()` + `advisorTips()` avec une usine et un magasin : `JSON(S)` hors grille identique avant/après, états de la grille (out, limit, profit, days) identiques ; coût 0,045 ms par appel (facBook est en cache). Aucune constante d'équilibre touchée.

**2. A — cause « surproduction ».**
- Chiffres : **exacts**. Pain (Petite usine + port + Petit marché, `easyLaunch('bread')`, jour 32) : `f.out` = 22 894,9 /j, demande `dw.pd.bread` = 64,57 /j, `prodTot` = 22 894,9, `nFac` = 1 ⇒ « tu fabriques 22 895 /j, la ville en demande 65 /j » ; identique au conseil (« tu produis plus qu'on ne te demande ») et au carnet.
- Autres usines, mêmes causes qu'avant : Outillage à main (dem 1 216, vendu 0, export 2 260) : « surplus vendu à l'étranger à 68 % du prix local, aucun magasin ne le vend, matières importées 34 859 $ /j » ; Ustensiles (vendu 3 / dem 370) : « … tes magasins n'en vendent que 3,2 /j, matières importées … » ; T-shirts (dem 1, fabriqué 3 777, exporté 3 479) : « surproduction : … , surplus vendu à l'étranger à 68 % du prix local » (juste, pas de doublon).
- **DÉFAUT HÉRITÉ, trouvé en recalculant sur le pain (non introduit par A, mais A l'habille d'une cause) : le verdict « Perd 14 669 $ /j » est faux.** `facCash` n'ajoute ni la vente en gros aux commerces de la ville (`b2bStep`, `S._b2b`) ni `bshStep`. Mesuré jour 40 : `S._b2b` = 22 846 u/j pour 17 247 $/j (c'est tout le `S.fin.revExport` = 17 247), `S.prod.bread.exp` = 0 et `_xv.bread` = 0 ; le jeu gagne **+2 101 $/j** net (`S.fin.net`), la fiche usine `c.profit` = +2 555, la trésorerie monte de +1 913 $/j, alors que l'usine affiche −14 692 $/j. Le carnet « surproduction » est donc juste sur les unités mais le titre est contredit par le HUD. Le test t142 fige ce faux verdict (`o.cs.neg`). L'ancien texte (« matières importées ») était tout aussi faux : A n'aggrave pas, mais ne corrige pas. Le relecteur du changement n°1 avait signalé le pain sans comparer au net du jeu.
- Texte : « surplus vendu à l'étranger à X % du prix local » : clair ; « Marge nette /u » : sans jargon.

**3. B — joué pour de vrai (round industriel, 1280×720, 800×600, 390×844).**
- Départ sans rien : ligne « PROCHAINE ÉTAPE : Construis ta première boutique : menu Commerce, « Petit marché », sur une case libre près du Mall central. » ; « ? » : même texte, un seul bloc, plus de « Prochaine mission / Phase 1/4 / Clique sur le Mall » ; conseiller du menu Empire : même consigne en tête. **Une seule consigne, cohérente.**
- Après la première boutique (posée par le vrai menu Commerce > Magasins > Petit marché, rayons remplis automatiquement) : « Ouvre un commerce de plus (2 sur 3). », « ? » = même texte + « Le prochain petit marché rapporterait ~76 $/j (retour 4 ans). » Pas de contradiction ; libellé « (2 sur 3) » peu clair (réserve).
- Usine d'outillage sans magasin qui le vend : « Aucun de tes magasins ne met « Outillage à main » en rayon : pose un magasin qui le vend, ou change de produit. » = ligne = « ? » = conseil Empire ; cohérente avec le verdict en cash et le conseil de l'usine (« ouvre des magasins qui le mettent en rayon »). Usine seule sans commerce ni port : « Tu fabriques mais tu ne vends pas : pose un commerce… ou un terminal portuaire » (blocage dur prioritaire).
- Mise en page : 1280 px la ligne s'insère dans le HUD (x 342-772, y 12-55) sans recouvrir de bouton ; 800 px sous le HUD (y 55-97), contrôles de vitesse inchangés ; 390 px : ligne de 108 px de haut, les boutons de vitesse descendent de 51 px mais restent entiers, aucun défilement horizontal (`scrollWidth` = largeur). Le seul élément recouvert est le canevas. La croix masque et mémorise (`wse-nsoff`), la consigne reste dans « ? » ; la ligne disparaît après ≈ 10 min de jeu (visible au jour 700, masquée au jour 800).
- Console : 0 erreur de page dans tous les parcours. Modes : Libre, scénarios 1 à 5 et Round, tous sans erreur ; s1, s2, s4 : la consigne est l'étape du tutoriel (même texte que « ? ») ; s3, s5 et Libre : « première boutique ». Anciennes sauvegardes (3 fixtures, état forcé hors « pending ») : `nextStep()` sans exception, ligne affichée. Le bandeau d'objectifs (qui dirait « Mission 1/9 : Construis ta première usine » en s3/s5/Round) est masqué et son bouton n'est pas visible à l'écran : pas de contradiction visible.
- Réserves mineures : (a) le chemin réel est Commerce > famille « Magasins » > Petit marché (la consigne saute la famille, contrairement au tutoriel s1) ; (b) règle « trésorerie dormante » : « Ta trésorerie dort (10 M$) : investis-la. Ouvre un commerce de plus (2 sur 3) (coût 110 016 $). » : deux parenthèses de suite ; (c) « Aucun de tes magasins ne met… » reste affiché quand ils n'en vendent que très peu (3 /j sur 370) ; (d) pas de prise en compte de la caste (déjà noté par l'implémenteur) ; (e) la consigne ne signale pas le faux verdict du pain (voir défaut hérité ci-dessus).

**4. Texte français.** Court, simple, correct. Pas de jargon (« EBE », « au cours » disparus). Réserves du point 3 seulement.

**5. Tests** (build du jour) : t142 + t143 = **35 PASS / 0 FAIL**. Lot voisin différent de celui de l'implémenteur (t04_integrite, t05_sauvegarde, t10_arbre, t111, t112_concurrence, t113, t115_faillite) : 107 PASS / 2 FAIL, les deux dans `base_tests_cycle1.md` (t10 « produits existants : EBITDA inchangés », t112 « C. retour au prix standard »). **Aucun nouvel échec.**

**Verdict A : ACCEPTÉ** (texte exact, causes des autres usines intactes, aucun effet sur la simulation) ; pas de revert. **Défaut à traiter en priorité (changement n°3 conseillé, petit, affichage seulement)** : ajouter à `facCash` la part de l'usine dans `S._b2b.v` (vente en gros aux commerces) ; tant que ce n'est pas fait, le pain affiche une perte de 14 692 $/j alors que le jeu gagne 2 101 $/j, et les résultats « vérifié » de t142 ne valent que pour le cas Outillage à main (export), pas pour les produits vendus en gros.
**Verdict B : ACCEPTÉ**, aucun revert ; réserves (a) à (c) à reformuler au prochain passage.


---

# Boucle gameplay — cycle 1, changement n°3 (15/12/2026) : le verdict en cash tient compte de la vente en gros (défaut hérité du changement 1) + 4 réserves de texte

**Cible** : la relecture du changement 2 a montré que `facCash` ignorait la vente en gros aux commerces de la ville (`S.prod[g].b2b/b2bV` et référencements nommés `S.bsh`) : l'usine de pain affichait « Perd 14 669 $ /j » alors que le jeu gagne ≈ +2 100 $/j. **Hypothèse** : en ajoutant la part de l'usine dans la vente en gros, le verdict recalculé indépendamment depuis l'état du jeu et le résultat avant impôt du jeu coïncident à ± 5 % sur toutes les usines de produits finis. **Périmètre** : affichage seulement (aucune règle de simulation ni d'équilibre). Statut : **à vérifier par un autre agent**.

## Correction (`facCash`)
Recette = export du surplus (`S._xv`) + ventes en rayon × prix de l'usine + **vente en gros** (`ps.b2bV` si `ps.b2b > 0`, sinon 0 : `b2bV` n'est pas remis à zéro les jours sans vente ; plus, par référencement nommé, dernière livraison `q × px` de `S.bsh`), le tout au prorata de la part de production de l'usine ; moins matières importées, salaires, entretien, transport. **Pas de double compte** : la vente en gros est retirée du stock avant l'export du surplus (`b2bStep` puis boucle d'export) et n'est pas comptée dans `ps.sold` (ventes de TES magasins, séparées dans `b2bW`/`own` ligne 6802). Effets sur les causes : les unités vendues en gros comptent dans les débouchés (`out`) ; la cause « surproduction » exige que la production dépasse la demande en magasin **et** la vente en gros d'au moins 30 % et précise alors « … la ville en demande X /j en magasin et Y /j en gros ». Le résultat expose en plus `exp`, `shop`, `wh` (recettes par canal).

## Mesure avant / après (jeu réel, Chromium headless 1280×720, Baron industriel, 10 M$, Petite usine + port + Petit marché, `easyLaunch`, jour 36). « Recalcul » = indépendant de `facCash` (export `S._xv` + rayon `ps.sold × prodPrice` + gros `ps.b2bV` + `S.bsh`, − `c.inImp/wages/upk/transport`). « Avant impôt du jeu » = `S.fin` (revenus − salaires − entretien − transport − pub − intérêts − importations) ; la colonne « modèle » = facCash + ventes de rayon − (ventes × prix usine) − coûts des autres bâtiments − importations hors usine, donc tout ce qui n'est pas l'usine est retiré. L'impôt sur les sociétés (24 %) n'est pas un coût de l'usine : le résultat net (`S.fin.net`) du pain, 2 101 $, est avant-impôt 2 764 $ moins 663 $ d'impôt.
| Usine | facCash avant | facCash après | Recalcul indép. | Avant impôt du jeu / modèle | Écart modèle |
|---|---|---|---|---|---|
| Pain (gros 17 241 $/j) | **Perd 14 685 $/j** (faux) | **Gagne 2 556 $/j** | 2 556 | 2 764 / 2 764 | 0,02 % |
| Pain, sans magasin | — | Gagne 2 580 $/j | 2 580 | 2 580 / 2 580 | 0 % |
| Outillage à main (export seul) | Perd 13 978 | Perd 13 978 (inchangé) | −13 978 | −13 762 / −13 757 | 0,04 % |
| Outillage, sans magasin | — | Perd 13 979 | −13 979 | −13 984 / −13 979 | 0,04 % |
| Ustensiles (export + 16 /j en rayon) | Perd 10 768 | Perd 10 768 (inchangé) | −10 768 | −10 477 / −10 472 | 0,05 % |
| T-shirts (export + gros 1 706 $/j) | Perd 4 948 | **Perd 3 242** | −3 242 | −2 997 / −2 994 | 0,1 % |
| T-shirts, sans magasin | — | Perd 3 261 | −3 261 | −3 264 / −3 261 | 0,09 % |
Le résultat en cash de l'usine n'est donc jamais plus loin que 0,1 % du résultat avant impôt du jeu une fois les autres bâtiments retirés (critère : ± 5 %). Écart brut facCash / résultat net du jeu (`S.fin.net`) avec un magasin en plus : outillage 1,6 %, ustensiles 2,8 %, T-shirts 8 %, pain +22 % (le net est après 24 % d'impôt) ; ces écarts viennent de la boutique (salaires, recettes de rayon) et de l'impôt, qui sont dans le net du jeu et pas dans l'usine, d'où le modèle corrigé ci-dessus. « Usine sans vente » : aucune usine réelle n'a pu être produite sans port ni magasin (`easyLaunch` suffit à exporter) ; le cas est couvert par une valeur injectée (aucune recette : perte = coûts, cause donnée).
Causes vérifiées : pain devenu positif → plus de cause rouge (`why` vide) ; T-shirts négatif → « surproduction : tu fabriques 4 255 /j, la ville en demande 1 /j en magasin et 331 /j en gros, surplus vendu à l'étranger à 68 % du prix local » (juste : 1 u/j en rayon, ≈ 330 u/j en gros, ≈ 3 900 u/j exportées) ; outillage et ustensiles inchangés. Le même verdict (« Gagne 2 557 $ /j ») est affiché dans la vue de l'usine, le carnet et « Mes établissements » (76 702 $/mois en cash ; total 82 831 $/mois contre +73 256 du HUD, avant : −440 082 $/mois pour la ligne du pain).

## Réserves de texte du relecteur (affichage seulement)
| | Avant | Après |
|---|---|---|
| « (2 sur 3) » | « Ouvre un commerce de plus (2 sur 3). » ; idem « Élargis ta gamme (2 produits sur 3) » | « Ouvre un commerce de plus : tu en as 1, ce palier en demande 3. » ; « Élargis ta gamme : tu as 1 produit, ce palier en demande 3. Ajoute X » |
| Deux parenthèses de suite (trésorerie dormante) | « Ta trésorerie dort (10 M$) : investis-la. Ouvre un commerce de plus (2 sur 3) (coût 110 016 $). » | « Ta trésorerie dort : 10 M$ sans emploi. Investis-la. Ouvre un commerce de plus : tu en as 1, ce palier en demande 3. Coût : 110 016 $. » |
| Famille « Magasins » sautée | « …menu Commerce, « Petit marché », sur une case libre… » | « …menu Commerce, famille « Magasins », « Petit marché », sur une case libre près du Mall central. » (128 caractères, < 130) |
| « Aucun de tes magasins… » alors qu'ils en vendent peu | « Aucun de tes magasins ne met « X » en rayon… » même à 3 /j | Si ses magasins en vendent un peu : « Tes magasins ne vendent que très peu de « X » (2 /j pour 1 121 /j demandés) : pose un magasin qui le met en rayon, ou change de produit. » ; « Aucun… » seulement s'ils n'en vendent pas du tout |
Cohérence ajoutée : une usine dont le verdict en cash est positif (vente en gros comprise) n'est plus citée par la consigne comme « sans débouché » (sinon la consigne aurait contredit le verdict corrigé).

## Fichiers et tests
`game.template.html` (+ `city.html` reconstruit) : `facCash`, `nextStep` (4 textes, règle « unsold »), `COACH` (shop3, prod2). Tests : `t142_resultat_cash.js` (le test qui figeait le faux verdict est remplacé ; ajouts : 6 cas synthétiques de vente en gros [gros seul, prorata, gros + rayon + export sans double compte, `b2bV` périmé ignoré + référencements nommés, gros qui absorbe l'offre → pas de « surproduction », aucune vente] et 3 usines réelles recalculées indépendamment — pain, T-shirts, ustensiles — avec comparaison à ± 1 % du recalcul et à ± 5 % du résultat avant impôt du jeu corrigé) ; `t143_prochaine_etape.js` (+ 2 vérifications « très peu » et « usine rentable non signalée », règle « trésorerie » adaptée au nouveau libellé « Coût : », vérifications « famille Magasins », pas de « N sur 3 », pas de parenthèses en suite). **Sur l'ancien code (HEAD 422f30e) : t142 = 19 PASS / 12 FAIL** (les 12 = les nouveaux contrôles du gros et du pain/T-shirts) ; sur le nouveau : voir ci-dessous. Captures : `docs/journal/captures/cycle1_c3/` (`avant_`/`apres_pain_usine.png`, `…_pain_etablissements.png`, `…_consigne_depart.png`, `…_consigne_usine_sans_rayon.png`).

**Limites** : le commerce en ligne (`ecomStep`) et les ventes aux rivaux/Mall hors référencement ne sont pas comptés (aucun cas rencontré) ; le texte « Écart +22 830 /j s'accumule en stock » et le conseil « baisse le prix… » du pain restent ceux de `facGapTxt`/`facAdvice`, qui ignorent la vente en gros (le verdict en cash, lui, est juste) : piste du prochain changement, hors périmètre ici ; valeur du dernier jour seulement (peut être irrégulière si l'export ou le gros viennent par à-coups).

## Tests (build du jour, machine peu chargée)
- `t142_resultat_cash.js` : 31 PASS / 0 FAIL ; `t143_prochaine_etape.js` : 19 PASS / 0 FAIL.
- Lot voisin (t01, t06, t09, t14, t41, t60, t61, t98, t103, t105, t106, t142, t143, plus t140/t141 tirés par les filtres) : **278 PASS / 8 FAIL**, les 8 FAIL sont exactement ceux de `base_tests_cycle1.md` : t06 ×4 (salaires, ventes ustensiles, ventes pain, production Empire), t60 ×4 (falgae ×2, « carnet = simulation », « conseil juste : rayons saturés »). **Aucun nouvel échec.**
- Non relancé : la suite complète (137 fichiers) ; bots de parties (aucune règle de simulation touchée).
