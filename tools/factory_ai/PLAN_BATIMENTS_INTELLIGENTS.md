# Plan « bâtiments intelligents » : inventaire complet, familles de travail, priorités, ordre de lancement

Date : 2026-12-24. Statut : plan de travail (aucun asset produit, aucun fichier du jeu modifié, aucun push).
Méthode appliquée à chaque famille : `tools/factory_ai/METHODE_BATIMENT_INTELLIGENT.md`. Règles d'audit : `tools/factory_ai/PROTOCOLE_AUDIT.md` (§ 7, § 8, § 9). Un brief prêt à envoyer par famille : `tools/factory_ai/briefs_familles/`.
Sources de l'état actuel : `wall-street-empire/docs/ECART_REFERENCES_AAA.md` (note 1,71 / 3, « insuffisant »), `REVUE_BATIMENTS.md` (notes A/B/C par bâtiment), `LISTE_AMELIORATIONS_VISUELS.md` (défauts par identifiant), `tools/factory_ai/INVENTAIRE_INTERIEURS.md` (qualité de 1 à 5 des intérieurs), `CATALOGUE.md` (71 types), le code (`TYPES`, `SPEC_T`, `FUEL_T`, `NAV_T` dans `game.template.html`).

## 1. Résumé

- **Périmètre** : les types que le joueur construit (≈ 75 clés : les 71 du catalogue du 15 déc. plus station-service, bornes, port de plaisance et chantier naval ajoutés depuis ; hors outils et réseau pur) + les types de la ville (`house`, immeubles `res`/`off` bas, moyen, tour, équipements `mon:*`, commerces de quartier) + 2 grands équipements (Mall, Aéroport). Liste exhaustive au § 3.
- **14 familles de travail** (chacune partage ses équipements, ses acteurs, ses véhicules et son plan de flux) :
  1 Élevage · 2 Cultures, bioraffinerie et forêt · 3 Mines et carrières · 4 Énergie et hydrocarbures · 5 Usines de transformation · 6 Fonderie et industrie lourde · 7 Commerce de proximité, spécialisé et routier · 8 Grande distribution · 9 Bureaux, banque et services · 10 Médias, numérique et sport · 11 Habitat et équipements publics · 12 BTP et chantiers · 13 Logistique, port et nautisme · 14 Grands équipements (Mall, Aéroport).
- **Ordre de lancement recommandé** (§ 6) : **Lot 0** (bibliothèque commune + outils de méthode + clôture de l'élevage) -> **1 Usines** -> **2 Cultures** -> **3 Logistique/port/nautisme** -> **4 BTP et chantiers** -> **5 Grande distribution** -> **6 Commerce de proximité/spécialisé/routier** -> **7 Mines et carrières** -> **8 Énergie/hydrocarbures + Fonderie** -> **9 Grands équipements (Mall intérieur, Aéroport)** -> **10 Bureaux, banque et services** -> **11 Habitat et équipements publics** -> **12 Médias, numérique et sport**.
- **Ce que ce plan ne couvre pas** : lumière, brume, jour/nuit, eau animée, trafic, fumée (écarts D, E, F1, F4 d'`ECART_REFERENCES_AAA.md` : voie **code**, pas Blender). Il livre seulement les **calques** que le code utilisera (ombre, émission) et les sprites d'acteurs.

## 2. Comment la priorité est calculée

`Priorité = Impact visuel (1 à 5) x Visibilité en jeu (1 à 5)`, maximum 25.
- **Impact** = écart au niveau recherché, lu dans `ECART_REFERENCES_AAA.md`, `REVUE_BATIMENTS.md` (A = 1 à 2, B = 3, C = 5), `INVENTAIRE_INTERIEURS.md` (qualité 1 = 5, 2 = 4, 3 = 3, 3,5 = 2) et `LISTE_AMELIORATIONS_VISUELS.md` (défaut « critique » = 5).
- **Visibilité** = nombre de sites de ce type que le joueur voit typiquement x temps passé dessus (carte à zoom normal, onglet Intérieur), de 1 (un site unique, rare) à 5 (omniprésent dès le départ).
- **Effort** : S (≤ 1 jour de producteur), M (2 à 5 jours), L (> 1 semaine ou plus de 8 images). Il compte la recherche (E1), le plan (E2 à E10), la production (E11) et les tours d'audit prévus (≤ 3).
- Les notes sont mon jugement à partir des documents ci-dessus ; **elles ne sont pas mesurées**, seul l'écart AAA des captures l'est (cité tel quel quand il existe).

## 3. Inventaire complet des types, par famille

Légende : emprise en cases (barème `BAREME_TAILLES.md` et code) ; **ext** = vue carte, **int** = onglet Intérieur ; notes **A/B/C** de `REVUE_BATIMENTS.md` pour l'extérieur ; qualité **Q1 à Q5** d'`INVENTAIRE_INTERIEURS.md` pour l'intérieur ; « sprite HD » = sprite Blender/FLUX actuel ; « code » = dessiné en code.

### 3.1 Famille 1 : Élevage (RÉFÉRENCE, à clôturer) — 4 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `fcattle` | Élevage de bovins (laiterie) | 6x6 (nouveau, `ELEV_NV`) ; 2x2 ancien | A (REVUE) ; ext v7 **LIVRABLE** (audit 24/12) | int v8 **A CORRIGER** (3 critiques : lévitation sur portique, amas fusionnés ; 2 majeurs) ; int v9 produit, audit à faire |
| `fpig` | Élevage de porcs | 6x6 | A ; ext v9 **LIVRABLE** | int v8 A CORRIGER LÉGER (1 majeur léger : ouverture du quai x1,8) |
| `fchicken` | Élevage de poulets | 6x6 | A ; ext v10 audité | int v7/v8 audités (trappes présentes dehors, F+9 à revérifier dedans) |
| `fsheep` | Élevage de moutons | 2x2 (pas de sprite 6x6) | B/A (ancien) | ancien (`lvsDraw`, Q3) |

État AAA : capture 05 « ferme extérieure » = **2,02 / 3, la meilleure capture du jeu** ; manque d'ombres portées, d'animation et de profondeur (voie code). Reste à faire : audit de la laiterie int v9, quai des porcs int, mouton, reprise F+9/F+10 uniforme.

### 3.2 Famille 2 : Cultures, bioraffinerie et forêt — 9 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `fwheat` `fsugar` `fcotton` `frubber` `fvine` `fcorn` `frapeseed` | 7 cultures | 3x3 (code) ; le catalogue note encore 2x2 : à arbitrer avec `BAREME_TAILLES.md` avant de produire | A (blé, canne, coton, vigne, maïs) ; B (hévéas, colza : grange rouge répétée, jaune saturé) ; **défaut C1-C3 de `LISTE_AMELIORATIONS_VISUELS.md` : même losange vert/brun, rien ne dit quelle culture** | `site` « crop » Q2,5 ; défauts C4-C11 : pastilles vertes, poupées en cubes, camion jouet, deux champs vides hors saison |
| `falgae` | Ferme d'algues | 3x3 | sprite HD (`ferme_algues`) | Q2, non capturée |
| `logging` | Camp de bûcherons | 1x1 | B (hangar petit) | `site` wood : sapins low-poly sur damier (X7) |

### 3.3 Famille 3 : Mines et carrières — 17 types (+ 3 outils d'exploitation automatique)

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `mcoal` `miron` `mcopper` `mgold` `mnicr` `mbauxite` `mzinc` `mlithium` `mgraphite` `mphos` `mpotash` | 11 mines | 1x1 | B (diorama sur socle épais, lumière remise à gauche par miroir au build) ; `mpotash` **C** (sol fuchsia) ; `mlithium` bassins cyan vifs | `site` mine : même dalle 18x11 recolorée, fosse = ombre brune, pelle de 30-40 px (X5), Q2 |
| `qsalt` `qsilica` `qclay` | sel, silice, argile | 1x1 | B (gravier/sable/calcaire partagent un sprite) | idem |
| `qgravel` `qlime` | carrière de granulats, calcaire (catégorie BTP) | 1x1 | B (pelleteuse de 25 px sur fosse plate, X9) | idem |
| `crush` (option de `qgravel`) | centre de concassage | 1x1 | **C** (reprend la carrière ; commande n° 55-1 ouverte) | idem |
| `xp` `xm` `xg` | outils « exploitation auto » | — | outils sans sprite propre | — |
Pente des sprites mesurée 0,62-0,71 (0 sur 16 dans 0,44-0,58), flanc de terre médian 60-78 px (X2) : défaut isométrique commun.

### 3.4 Famille 4 : Énergie et hydrocarbures — 9 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `plant` | Centrale électrique (charbon) | 2x1 | B (petite pour 2x1, cheminée rouge vif, pente 0,79, N3) | `bld` Q2 |
| `solar` | Centrale solaire | 5x4 | A (REVUE) mais panneaux bleu saturé 70 %, sous-défini (N4) | grille régulière sans allées, Q2 |
| `wind` | Éolienne | 1x1 | A ; trop petite (≈ 10,7 m pour 80 à 120 m réels, N6) | Q2 |
| `nuclear` | Centrale nucléaire | 3x3 | A ; défaut de contenu : un réacteur de forme étrange (`ASSETS_A_REVOIR` B) | 1 enceinte dedans / 2 tours dehors, Q2 |
| `pylon` `cable` | Pylône, câble | 1x1 | A ; câble en code | pas d'intérieur |
| `well` `gwell` | Puits de pétrole, de gaz | 1x1 | B (vanne bleue saturée, petits objets sur grande dalle X4) | 4 chevalets jouets, Q2 (X6) |
| `pipeline` | Pipeline | 1x1 | code | pas d'intérieur |

### 3.5 Famille 5 : Usines de transformation (industrie alimentaire, légère, textile, électronique par lignes) — 4 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `f1` | Petite usine | 1x1 | **C** (abri de jardin, pente 0,68) -> repli f2 à 80 % (`P2_REPLI`) | plan 3x2 commun, Q3 |
| `f2` | Usine moyenne | 2x1 | **A** (référence de style) | plan 3x2 commun, Q3 |
| `f3` | Grande usine | 2x2 | **C** -> repli « 2 x f2 » (`P2_F3_DUO`) | « pas plus grand » que f1 (N8) |
| `f4` | Méga-usine | 3x3 | B (sprite = raffinerie, alors que le jeu annonce « électronique de masse ») | idem |
Capture 04 « usine extérieure » = **1,32 / 3, 2e plus mauvaise** ; capture 09 (intérieur) : 38 % de pixels très saturés, 89 % de l'écran ; 10 (immersif) la meilleure vue d'usine. Ce que l'usine fabrique change selon la recette (`RECIPES` : aliments, textile, électronique, plastique...) : voir « lignes de production » dans le brief de famille.

### 3.6 Famille 6 : Fonderie et industrie lourde — 1 type (+ f4 si Rémy tranche)

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `foundry` | Fonderie d'or | 1x1 | B (four orange lisible, éclairage neutre) | `fac` Q2 : hall en blocs, four « boîte » (N9) |
| `f4` (option) | Méga-usine à style chimique | 3x3 | B | voir décision D1 (§ 8) |

### 3.7 Famille 7 : Commerce de proximité, spécialisé et routier — 11 types (+ commerces de quartier de la ville)

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `s1` | Petit marché | 1x1 | B (store rayé saturé) | `retail` Q2 (bande de 70 px, K6) |
| `smode` `spharma` `slux` | boutique de mode, pharmacie, maison de luxe | 1x1 | A (mode, luxe) ; B (pharmacie : croix fluo choisie par Rémy) | `retail` Q2 |
| `stech` `shome` `ssport` `sbrico` | Maison du Numérique, Maison et déco, Sport et loisirs, Brico | 2x1 | A (home, sport) ; B (stech peu lisible, sbrico composé en code) | idem |
| `sauto` | Concession automobile | 2x2 | B (parking justifié, bâtiment petit) | idem |
| `sfuel` `scharge` | Station-service, bornes de recharge | 1x1 | sprites PNJ B (pictogrammes) | **Q1** : repli « guichets » (K8 critique) ; scène dédiée v2 produite par `blender_guichets.py`, à auditer § 9 |
| Ville : `boulangerie`, `café`, `restaurant_terrasse`, `boutique_quartier` | commerces de quartier | 1x1 | B (pictogrammes géants sur les toits) | pas d'intérieur |

### 3.8 Famille 8 : Grande distribution — 3 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `s2` | Supermarché | 2x2 | B (bleu vif, toit plat nu, définition 224-256 px/case) | `retail` Q2 |
| `s3` | Hypermarché | 3x3 | B | idem |
| `s4` | Méga-centre commercial | 3x3 | **C** (petit immeuble au fond d'un grand parking aux voitures multicolores) | idem |
Commande n° 14 (`RETOURS.md`) : supermarché et hypermarché à 3 niveaux, en attente de Cowork.

### 3.9 Famille 9 : Bureaux, banque et services — 6 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `tech` | Tour Tech | 1x1 | A | `bld` Q2 : un étage plat recoloré (V3) |
| `off` | Tour de location | 1x1 | A | 2 étages dessinés pour 25 niveaux dehors (V5) |
| `hq` | Siège social | 2x2 | A | idem |
| `rd` | Centre de R&D | 1x1 | A | pièce plate, rien de la rotonde vitrée |
| `bank` | Banque | 1x1 | B (pièce d'or géante, temple minuscule V2) | hall moderne bleu nuit / temple dehors |
| `immo` | Agence immobilière | 1x1 | **C** (cube gris vitré, fonction illisible, K5) | `bld` Q2 |

### 3.10 Famille 10 : Médias, numérique et sport — 3 types + 2 équipements de ville

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `tv` | Station média | 1x1 | B (petit pour la fonction) | plateau sombre Q2 |
| `dc` | Data center | 5x4 | B (campus composé en code, sprite bloc non utilisé) | une salle néon pour 3 halles (N11) |
| `sport` | Équipement sportif | 1x1 | A mais un stade sur une case (V1) | basket au lieu d'un stade |
| Ville : `stadium`, `stadium2` (2x2), `telecom` (1x1) | stade, tour télécom | — | A | pas d'intérieur |

### 3.11 Famille 11 : Habitat et équipements publics — ≈ 20 types (ville et joueur)

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `res` | Logements (joueur) | 1x1 | A | salon de 2 poupées, Q2 (V4) |
| `house`, `res:bas`, `res:moyen`, `res:tour`, `off:bas`, `off:moyen`, `off:tour`, barre HLM, abandonné | bâti de la ville (PNJ) | 1x1 | A (REVUE) | fiche immeuble (pas d'intérieur) |
| `mon:hospital` (3x3), `mon:lycee` (3x2), `mon:college`, `mon:hall`, `mon:stadium` (2x2), `mon:maternelle`, `mon:garderie`, `mon:telecom`, `mon:police`, `mon:fire`, église, parc | équipements publics | 1x1 à 3x3 | B (pictogrammes géants) pour hôpital, école, station ; A pour mairie, église ; police et pompiers en code | pas d'intérieur |
Capture 03 « rue proche » = **2,03 / 3** (passants du Mall = niveau Anno ; la ville elle-même grise : 51 à 62 % de pixels neutres).

### 3.12 Famille 12 : BTP et chantiers — 1 type + l'état chantier de tous

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `btp` | Entreprise de BTP | 2x1 | B (chantier lisible, grue) | **bureaux** alors que le sprite est un chantier (X8) |
| (transversal) | état « chantier » en 3 phases de chaque bâtiment (AAA F5) | — | 1 grue + 1 échafaudage sur ≈ 200 bâtiments (< 1 %, C) ; `chantier_*` sprites et `tools/sprites_procedural/chantier.js` existent | — |

### 3.13 Famille 13 : Logistique, port et nautisme — 5 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `wh` | Entrepôt | 1x1 | A (après miroir) ; ≈ 2,7 m de haut, N5 | `site` wh : 1 quai, racks jouet Q2 |
| `ewh` | Entrepôt logistique en ligne | 2x2 | B (même sprite agrandi) | idem |
| `port` | Terminal portuaire | 2x2 | B (petit bureau sur grande dalle vide) | un portique jaune, conteneurs jouet, « DOUANE », Q2 (N12) |
| `shipyd` | Chantier naval | 3x3 | sprites v2 en cours (`chantier_naval_v2`, `chantier_travelift_v2`, `chantier_remorqueur_v2`) | **Q1** repli « guichets » ; scène v2 par `blender_guichets.py`, à auditer |
| `marina` | Port de plaisance | 2x2 | sprite lisible (K9) | **Q1** repli « guichets » ; idem |
Captures 06-07 : **port large 1,34 et port proche 1,17 = les 2 plus mauvaises du jeu** (42 à 45 % de blocs plats, 67 à 81 % de gris, conteneurs en blocs flous, eau en écailles).

### 3.14 Famille 14 : Grands équipements — 2 types

| Clé | Nom | Emprise | Ext | Int |
|---|---|---|---|---|
| `mall` | Mall central | 10x10 | **référence AAA** (coque spirale, dôme, esplanade) | **critique** (K7, M1-M6) : boîte rectangulaire, enseignes plates, foule minuscule ; `blender_mall_int.py` écrit (non audité) |
| `air` | Aéroport | 6x6 | code procédural + image HD de l'aérogare | panneau dédié, pas de hall |

### 3.15 Hors périmètre (pas de bâtiment à dessiner)
`road`, `link`, `cable` et `pipeline` en tuiles de réseau (le code les trace), outils `buyout`, `keep`, `terra`, `zone`, `xp`/`xm`/`xg`, `ecom` (interface), `up`, `bull`.

## 4. Tableau de synthèse : état, priorité, effort

Impact et visibilité : jugements sur 5 (voir § 2). Dépendances : **H** humains 3D, **V** véhicules, **P** props communs (palettes, caisses, bacs), **C** convoyeurs et machines, **R** rayonnages et mobilier, **G** grues et engins, **S** signalisation, clôtures, portes, **E** eau et navires, **M** matières PBR et sols, **O** calques ombre et émission, **A** animaux (existent).

| # | Famille | Types | État actuel (jeu) | Impact | Visibilité | Priorité | Effort | Dépendances | Images estimées (ext + int) |
|---|---|---|---|---|---|---|---|---|---|
| 5 | Usines de transformation | 4 | ext C/A/C/B ; capture 04 = 1,32 ; int Q3 (même plan 3x2) | 5 | 5 | **25** | L | H V P C S M O | 4 + 4 + 4 lignes |
| 2 | Cultures, bioraffinerie, forêt | 9 | ext A/B, mais 7 clones visuels (C1-C3) ; int Q2,5 « dessin d'enfant » | 4 | 5 | **20** | L | H V P G(tracteurs) M O | 9 + 9 |
| 13 | Logistique, port, nautisme | 5 | captures 06-07 = 1,34 et 1,17 ; int Q1 à Q2 | 5 | 4 | **20** | L | H V P G E S O | 5 + 5 + conteneurs |
| 12 | BTP et chantiers | 1 + état de tous | ext B, int bureaux, chantier < 1 % | 4 | 4 | **16** | M | H G P M | 3 phases x gabarits + 1 int |
| 8 | Grande distribution | 3 | ext B/B/C ; int Q2 mosaïque criarde | 4 | 4 | **16** | L | H V R S O | 3 + 3 |
| 7 | Commerce de proximité, spécialisé, routier | 11 | ext A à B ; int Q2 ; station et bornes Q1 | 4 | 4 | **16** | L | H V R S O | 11 + kit int + 4 scènes |
| 3 | Mines et carrières | 17 | ext B (diorama, pente 0,62-0,71) ; int Q2 même dalle | 4 | 3 | **12** | L | H V G C S M | kit + 3 gabarits int |
| 14 | Grands équipements | 2 | Mall ext A, int critique ; aéroport sans hall | 4 | 3 | **12** | L | H R M E O | 2 int + hall |
| 11 | Habitat et équipements publics | ≈ 20 | ext A/B ; peu d'int ; rue 2,03 | 2 | 5 | **10** | L | H V S | 1 int + vie de rue |
| 4 | Énergie et hydrocarbures | 9 | ext A/B ; int Q2 ; n° de tours dehors ≠ dedans | 3 | 3 | **9** | L | H V C S M | 5 ext + 7 int |
| 9 | Bureaux, banque, services | 6 | ext A (immo C) ; int Q2 « poupées » | 3 | 3 | **9** | L | H R M | 6 int (coupes) + immo |
| 1 | Élevage | 4 | ext A/livrable ; int 1 critique à corriger | 2 | 4 | **8** | M | (existe : H V A) | clôture : 5 images |
| 6 | Fonderie et industrie lourde | 1 (+ f4) | ext B ; int Q2 | 3 | 2 | **6** | M | H C V M | 1 + 1 |
| 10 | Médias, numérique, sport | 3 + 2 | ext B ; int Q2 ; stade 1 case | 3 | 2 | **6** | M | H R M O | 3 + 3 |

Lecture : les six premières lignes (usines, cultures, logistique/port, BTP, grande distribution, commerce) cumulent les plus hauts produits impact x visibilité ; ce sont aussi les familles dont le jeu actuel est le plus loin du niveau recherché (captures 04, 06, 07 et notes C de la REVUE).

## 5. Bibliothèque commune à produire UNE fois (Blender)

Principe : tout objet récurrent est modélisé, audité (protocole § 1 à § 7) et verrouillé **une fois**, avec un nom, une taille réelle en mètres, 8 orientations quand c'est un mobile, son ombre et son calque d'émission. Les familles ne font que **composer**. Les deux `Builder` existants (`blender_iso_commun.py`, `blender_guichets_lib.py`) sont des doublons partiels : le Lot 0 les fusionne dans un module `tools/factory_ai/biblio_commune.py` (matériaux PBR, primitives, ombres, caméra du gabarit).

| Catégorie | Contenu | Existe déjà | À produire | Familles |
|---|---|---|---|---|
| **Humains** | 15 personnages x 10 poses x 8 directions (`blender_humains.py` : ouvrier agricole, éleveur, vendangeuse, conducteur de camion, ouvrier et ouvrière d'usine, technicienne, caissier, cadre homme et femme, cuisinier, vendeuse, client, cliente, enfant ; poses debout, marche, course, porte caisse, brouette, travail penché, tuyau, tablette, machine, assis) ; planches 2D de `factory_hd` (ouvrier_f1, gilets, bureau) | code du générateur écrit ; **livraison `humains_v2` à contrôler** (dossier `wall-street-empire/assets/humains_v2` absent de ce dépôt local) | métiers : mineur, boutefeu, soudeur/forgeron, cariste, docker/grutier, agent de douane/vigile, pompiste, infirmier/médecin, enseignant et élèves, maçon et grutier de chantier, conducteur d'engin, électricien en nacelle, technicien de data center, pêcheur/plaisancier, retraité, agent d'accueil, serveur ; poses : pousse un chariot, conduit (assis au volant), regarde une carte, signale (bras levés), chargent à deux, nettoie au jet, soulève, monte une échelle | toutes |
| **Véhicules** | camion citerne, camion de bétail, camion d'aliment, tracteur, tonne, voitures (`voiture` : citadine, etc.), chariot élévateur, camions blancs/rouges/bleus (`factory_hd`), camion ville, yachts et voiliers (`blender_guichets_lib.py`), chantiers navals v2 | une partie (une cabine à contrôler : `ASSETS_A_REVOIR` B) | camion porteur 9 m, benne, semi 16 m, toupie béton, camion-grue, dumper de mine, pelle hydraulique, chargeuse sur pneus, bulldozer, chariot cavalier de port, reach-stacker, transpalette, bus 12 m, ambulance, camion de pompiers, voiture de police, utilitaires, fourgon de livraison, scooter, vélo, wagon et locomotive de fret, navires (cargo, pétrolier : coques existent) | 1 à 14 |
| **Palettes et contenants** | palette, caisses, bacs de matière (`bac_*`), big-bag, bobines, fûts, cuve inox, conteneurs (`conteneur_*`), caisses de composants | oui (`factory_hd`, `phase2_hd`), définition à contrôler (conteneurs flous) | palettes chargées par produit (cartons, sacs, bouteilles), caisses de fruits/légumes, cageots, bidons, jerricans, rolls de supermarché, conteneur 20'/40' à tôle ondulée à 396 px par case, benne à déchets, big-bag, citerne conteneur | 3 5 7 8 12 13 |
| **Convoyeurs et machines** | convoyeur droit/coin/montée, four, presse, robot 6 axes, machine d'assemblage, découpe laser, ligne de conditionnement, malaxeur, réacteur, raffinerie | oui (`factory_hd_cloud`) | broyeur/concasseur, crible, convoyeur à bande long de mine, trémie, silo à vis, trieuse, étiqueteuse, chaîne d'embouteillage, ligne textile, cabine de peinture, caisse enregistreuse et tapis de caisse, ascenseur à marchandises, pont roulant | 3 4 5 6 8 13 |
| **Rayonnages et mobilier** | rack de stockage, armoire, bureau double, table de réunion, casiers, plantes | oui (partiel) | gondoles de supermarché (7 hauteurs, têtes de gondole, frigos ouverts), caddies et paniers, caisses et automates, comptoir d'accueil, mobilier de bureau (poste, écran, chaise, cloison, salle de réunion), lits d'hôpital, bureaux d'école, rayons de pharmacie, vitrines de luxe, baies de data center, console de régie | 7 8 9 10 11 14 |
| **EPI et tenues** | gilet HV, casque (variantes), chaussures | variantes `VARIANTES` de `humains_acteurs.py` | lunettes, protections auditives, gants, harnais, blouse + charlotte + sur-chaussures, masque, combinaison de soudeur, tenue de pompier, tenue d'élevage | 3 5 6 12 |
| **Signalisation et sécurité** | panneau de sécurité, extincteur | oui (sprites 2D) | panneaux (sans texte lisible : pictogrammes), marquage au sol (jaune/blanc), bornes, cônes, rubalise, feux tricolores, barrières levantes, portiques de contrôle, guérites, pédiluves, bacs de rétention, issues de secours | toutes |
| **Clôtures, portes, portails** | clôtures de ferme (`blender_guichets_lib.haie`), portail de la laiterie | partiel | grillage rigide, clôture béton, portail 2 battants, portail coulissant, barrière, portillon, porte piéton, rideau métallique, porte sectionnelle de quai, sas, tourniquet, porte automatique de commerce | toutes |
| **Utilités** | cuves, silos | `cuve_inox`, silos de ferme | transformateur, armoire électrique, groupe froid, centrale de traitement d'air, groupe électrogène, château d'eau, cuve de carburant, compresseur, cheminée avec calque de fumée, tour aéroréfrigérante, torchère, ligne HT | 4 5 6 10 |
| **Sols, matières, végétation** | pelouse, asphalte, béton, bois de ponton, bardage, toit bac, carrelage, eau, verre, métal, gravier, tissu, rouille (`blender_guichets_lib`) | oui | tôle ondulée, brique, pierre de taille, terre battue, boue, sable, minerai (8 couleurs), cendres, herbe haute, champs par culture, haies, arbres (existent), sol de gare, sol d'entrepôt epoxy (existent en 2D), eau animée (voie code) | toutes |
| **Calques** | ombre séparée (`regen_ombres.py`, `ombre_contact`), occlusion de contact | partiel (`assets/factory_hd/ombres/`) | **convention unique** : chaque PNG livré a `_ombre.png` (même taille) et `_emission.png` (fenêtres, enseignes, fours) ; ancres `ancres.json` | toutes |
| **Outils de méthode** | `verifier_laiterie7.py`, `scenes_laiterie7.verifier_circulation()`, `auditer_tuiles.py`, `verifier_regles.py` | oui (propres à la laiterie) | **`plan.json` (schéma commun), `verifier_flux.py` (grille de marche générique), `tracer_flux.py` (flèches sur l'image), `detecteurs_batiments.py` (§ 9 du protocole), convention `meta.json` des sprites posés** | toutes |

Effort de la bibliothèque : **L** (environ 4 à 6 semaines de producteur si tout est fait d'avance) ; **règle : on ne produit d'avance que ce que le premier lot consomme**, le reste est produit à la demande du lot qui en a besoin, mais **toujours dans la bibliothèque** et jamais dans le script d'un bâtiment.

## 6. Ordre de lancement recommandé

Contrainte technique (LECONS 20) : **un seul job lourd à la fois** (rendu Blender ou FLUX). Mais la recherche (E1) et les plans (E2 à E10, revue P1) coûtent peu de CPU : on les prépare **en parallèle** pour la vague suivante pendant que la vague courante rend et s'audite.

| Vague | Contenu | Pourquoi maintenant | Durée indicative |
|---|---|---|---|
| **Lot 0** | (a) fusion `Builder` + `biblio_commune.py` ; (b) outils de méthode (`plan.json`, `verifier_flux.py`, `tracer_flux.py`, `detecteurs_batiments.py`, `meta.json`) ; (c) humains : vérifier la livraison `humains_v2`, ajouter 8 métiers ; (d) véhicules de base : camion porteur 9 m (une cabine), semi, chariot, voitures ; (e) **clôture de l'élevage** : audit complet de la laiterie int v9 (F+1 à F+14), quai des porcs, poulets int, plan de `fsheep` | sans cela chaque famille refait ses props ; l'élevage prouve la méthode sur du déjà fait | 2 à 3 semaines (a à d) ; e : 1 semaine |
| **1. Usines** (famille 5) | f2 d'abord (la référence A), puis f1, f3, f4 ; plan `f1…f4` partagé (entrées/ transformation/ contrôle/ stockage/ expédition), 4 lignes de production (alimentaire, textile, métal/mécanique, électronique) | priorité 25 ; capture 04 = 1,32 ; intérieur déjà bon (capture 10) à rendre cohérent ; réutilise `factory_hd_cloud` | 4 à 6 semaines |
| **2. Cultures** (famille 2) | 1 kit (grange, silo, tracteur, séchoir) + 7 variantes de parcelle + intérieurs ; la vigne/chais et le blé d'abord | priorité 20 ; demande explicite et antérieure de Rémy (`LISTE_AMELIORATIONS_VISUELS.md` n° 1 et 2) ; humains agricoles existent | 4 à 5 semaines |
| **3. Logistique, port, nautisme** (famille 13) | quai/camion/conteneur d'abord (partagés avec usines), puis port, entrepôts, marina, chantier naval | priorité 20 ; pires captures ; marina/chantier naval Q1 | 4 à 5 semaines |
| **4. BTP et chantiers** (famille 12) | état chantier 3 phases par gabarit d'emprise ; `btp` ext + int | M ; critère F5 (< 1 %) ; réutilise `chantier.js` et les sprites `chantier_*` | 2 semaines |
| **5. Grande distribution** (famille 8) | s2, s3 (3 niveaux), s4, avec parking, quai arrière, intérieur coupe | priorité 16 ; commande n° 14 | 3 à 4 semaines |
| **6. Commerce de proximité, spécialisé, routier** (famille 7) | kit intérieur modulaire de boutique + 11 variantes ; station-service et bornes (scènes dédiées) | priorité 16 ; le kit sert aussi le Mall | 3 à 4 semaines |
| **7. Mines et carrières** (famille 3) | 1 kit extérieur paramétré (couleur du minerai, bac, engins) + 3 gabarits intérieurs (fosse, puits, saumure) | priorité 12 ; 17 types mais variantes | 4 à 5 semaines |
| **8. Énergie et hydrocarbures + Fonderie** (familles 4 et 6) | centrales (n° de tours dehors = dedans), puits, fonderie | priorité 9 et 6 ; mêmes utilités | 4 semaines |
| **9. Grands équipements** (famille 14) | Mall intérieur (script `blender_mall_int.py` déjà écrit : audit puis boucle), hall d'aéroport | critique (K7) mais unique ; dépend du kit boutique de la vague 6 | 3 à 4 semaines |
| **10. Bureaux, banque, services** (famille 9) | coupes par type (étages visibles), banque à colonnes, `immo` | priorité 9 ; dépend du mobilier du Lot 0 | 3 semaines |
| **11. Habitat et équipements publics** (famille 11) | intérieur `res`, vie de rue (acteurs), hôpital/école si Rémy le veut | priorité 10 (visibilité maximale mais impact faible : déjà A) ; décision D6 | 2 à 3 semaines |
| **12. Médias, numérique, sport** (famille 10) | studio, data center (3 halles), stade 2x2 | priorité 6 ; décision D4 (sport 2x2) | 2 à 3 semaines |

Parallélisme : pendant la vague *n*, préparer (E0 à E10 + P1) la vague *n + 1* ; deux producteurs au plus (un en production, un en dossiers), un auditeur indépendant qui alterne plans et images. Total ≈ 6 à 8 mois-producteur (estimation à partir des durées ci-dessus, non mesurée) ; **un jalon visible tous les mois** (une famille montrée à Rémy en avant/après).

## 7. Matrice de dépendances (vague -> ce qu'elle attend)

| Vague | Humains | Véhicules | Props | Convoyeurs | Rayonnages / mobilier | Engins / grues | Eau / navires | Signalisation / portes |
|---|---|---|---|---|---|---|---|---|
| Lot 0 | 8 métiers | camion 9 m, semi, chariot, voitures | palettes chargées | — | — | — | — | portes, clôtures de base |
| 1 Usines | ouvrier, cariste, qualité | camion, chariot | palettes, bacs | oui (existent) | racks | pont roulant | — | marquage, EPI |
| 2 Cultures | agricoles (existent) | tracteur, remorque, récolteuse | caisses, balles | convoyeur de grain | — | — | irrigation | clôtures, portail |
| 3 Logistique | docker, grutier, douane | chariot cavalier, camion, navire | conteneurs | — | racks | portique | eau animée (code) | portique de contrôle, barrières |
| 4 BTP | maçon, grutier | toupie, benne | échafaudages | — | — | grue, pelle | — | base-vie, panneaux |
| 5-6 Commerce | caissier, client, vigile | voitures, camion de livraison | rolls, caddies | tapis de caisse | gondoles, frigos | — | — | portes automatiques |
| 7 Mines | mineur, boutefeu | dumper, pelle | tas de minerai | concasseur, bande | — | pelle | — | pont-bascule |
| 8 Énergie | technicien, électricien | camion nacelle | cuves | convoyeur de charbon | — | pont roulant | — | transformateurs, portail |
| 9 Mall | clients, enfants | — | — | escalators | vitrines | — | fontaine | portes |
| 10-12 Services | cadre, infirmier, enseignant | ambulance, bus | — | — | bureau, lits | — | — | accueil |

## 8. Décisions à demander à Rémy (maïeutique, une à la fois, avec images avant/après)

1. **D1** : la **méga-usine f4** est vendue « électronique de masse » mais son sprite est une **raffinerie** (REVUE : B « style usine chimique »). Rester sur l'électronique de masse (halle + salle blanche + chaînes de montage), passer à la chimie/raffinerie, ou les deux selon la recette ?
2. **D2** : **échelle du monde** : 1 case dessinée = 10 m (contrat de pixels) contre 150 m (barème économique). On dessine à 10 m avec des objets à vraie taille et un nombre d'éléments compressé (méthode E5). Confirmer que c'est acceptable, ou revoir les emprises (par exemple stade 2x2 ?).
3. **D3** : **cultures 3x3 ou 2x2** : le code dit 3x3, le catalogue 2x2 ; laquelle est la bonne avant de dessiner 7 parcelles ?
4. **D4** : **équipement sportif** sur 1 case (gymnase de quartier) ou 2x2 (stade) ?
5. **D5** : **style de la ville** (maquette actuelle ou plus réaliste) : décision encore en attente (`ASSETS_A_REVOIR` § C). Elle conditionne l'habitat et les équipements publics.
6. **D6** : veut-on un **intérieur** pour les équipements publics de la ville (hôpital, école, mairie, caserne), qui n'en ont pas (« fiche immeuble ») ?
7. **D7** : **nuit** : calque d'émission livré avec chaque sprite dès maintenant (recommandé : coût faible sur Blender) ou plus tard ?
8. **D8** : l'**onglet Intérieur** reste une coupe isométrique dans une fenêtre (89 % de l'écran sur l'usine, critère I3 C) ou devient un panneau latéral ; cela change le cadrage des images.

Rappel LECONS 5 : poser ces questions **sans harceler** ; les regrouper, les illustrer, ne bloquer aucune vague sur une décision qui ne la concerne pas.

## 9. Indicateurs de suivi (mesurés, pas jugés)

- **Tours d'audit par bâtiment** (cible ≤ 3 ; laiterie : 7) ; **étape d'origine** de chaque défaut (E1 à E11) : si > 30 % des défauts viennent des étapes E3 à E5 après la porte P1, la revue de plan est trop laxiste.
- **Règles F+ passées au premier audit** (cible ≥ 12 sur 14).
- **Note AAA des captures** (`metriques_aaa.py`, grille de 34 critères) : état de départ **1,71** ; objectifs de travail : ≥ 2,0 (« acceptable ») après les vagues 1 à 6, ≥ 2,6 (« AAA ») seulement avec les chantiers **code** (profondeur, lumière, vie) qui ne dépendent pas de ce plan. Rappel : seuils non calibrés sur les références.
- **Nombre de types dont l'intérieur est un repli ou une recoloration** (départ : 4 types Q1, 32 types sur la scène `site` recolorée) ; cible 0 pour les familles livrées.
- **Ratio de réutilisation de la bibliothèque** : objets du rendu venant de `biblio_commune.py` (cible ≥ 80 %).

## 10. Risques

| Risque | Parade |
|---|---|
| La recherche web est bloquée pour certains sites (déjà constaté : OMAFRA, Dairyland) | étiqueter [RÉSUMÉ] ; ≥ 3 sources lues en entier ; ne jamais présenter un résumé comme une preuve |
| Poids du build (≈ 16 à 25 Mo, `city.html` 19,6 Mo) | sprites pleine définition mais intérieurs chargés hors du HTML ou compensés (voir `INVENTAIRE_INTERIEURS.md` § 1 point 4) ; décision d'intégration à part |
| Le Mac plante en parallèle (LECONS 20) | un seul job lourd à la fois ; files `flux_file.py` / `file_job.py` |
| L'auditeur est aussi le producteur par manque d'agents | refuser : le producteur ne valide jamais seul (LECONS 7) ; sinon montrer à Rémy l'état « non audité » |
| Retouche qui casse ailleurs | diff de pixels + audit complet à chaque tour (LECONS 9) |
| Les écarts AAA de lumière et de profondeur (1,43 et 1,40) n'avancent pas car ils relèvent du code | piste séparée « rendu du jeu » ; ce plan fournit seulement les calques |

## 11. Briefs prêts à envoyer (un par famille)

Chaque brief reprend : mission, types et état actuel, contrat technique commun, **dossier de recherche à compléter** (10 rubriques avec hypothèses [À VÉRIFIER] et requêtes de recherche), chaîne métier et flux de départ, équipements, acteurs et tâches, véhicules, états, densités, portes, cohérence extérieur/intérieur et avec l'économie du jeu, pièges, **critères de recette chiffrés** (11 lignes communes + lignes propres à la famille), livrables, questions à Rémy. Honnêteté : aucune recherche web n'a été faite pour écrire ces briefs ; les chiffres sont des points de départ étiquetés [À VÉRIFIER] jusqu'à l'étape E1.

| Vague | Famille | Brief |
|---|---|---|
| Lot 0 | 1 Élevage (clôture) | `tools/factory_ai/briefs_familles/01_elevage.md` |
| 1 | 5 Usines | `tools/factory_ai/briefs_familles/05_usines.md` |
| 2 | 2 Cultures, bioraffinerie, forêt | `tools/factory_ai/briefs_familles/02_cultures_foret.md` |
| 3 | 13 Logistique, port, nautisme | `tools/factory_ai/briefs_familles/13_logistique_port_nautisme.md` |
| 4 | 12 BTP et chantiers | `tools/factory_ai/briefs_familles/12_btp_chantiers.md` |
| 5 | 8 Grande distribution | `tools/factory_ai/briefs_familles/08_grande_distribution.md` |
| 6 | 7 Commerce de proximité, spécialisé, routier | `tools/factory_ai/briefs_familles/07_commerce_proximite_route.md` |
| 7 | 3 Mines et carrières | `tools/factory_ai/briefs_familles/03_mines_carrieres.md` |
| 8 | 4 Énergie et hydrocarbures + 6 Fonderie | `tools/factory_ai/briefs_familles/04_energie_hydrocarbures.md`, `06_fonderie_industrie_lourde.md` |
| 9 | 14 Grands équipements | `tools/factory_ai/briefs_familles/14_grands_equipements.md` |
| 10 | 9 Bureaux, banque, services | `tools/factory_ai/briefs_familles/09_bureaux_banque_services.md` |
| 11 | 11 Habitat et équipements publics | `tools/factory_ai/briefs_familles/11_habitat_equipements_publics.md` |
| 12 | 10 Médias, numérique, sport | `tools/factory_ai/briefs_familles/10_medias_numerique_sport.md` |
