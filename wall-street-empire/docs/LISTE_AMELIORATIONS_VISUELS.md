# Liste des améliorations visuelles (inventaire de l'auditeur visuel, avant toute correction)

Demande de Rémy : « une liste complète des visuels à améliorer, classée par priorité, en commençant par la qualité isométrique, puis le rendu ». Cet inventaire ne change **aucun code ni aucun asset** : il sert de grille de contrôle pour les producteurs (Blender sur le Mac, FLUX) et de référence pour vérifier leurs livraisons.

**Ordre voulu par Rémy** : (1) rendu des fermes de cultures, avec la qualité isométrique générale ; (2) le reste.

## 0. Méthode et limites

- **Version auditée** : `wall-street-empire/city.html` du dépôt (build du 15 déc., 24 Mo), joué dans Chromium headless (Playwright, swiftshader), 1280 × 800, serveur de fichiers local. Chaque type de bâtiment (68 types posés sur la carte) a été capturé à deux zooms (palier « normal » `zlv()[1]` = 0,67 et palier « max » `zlv()[0]` = 1,3), plus les fermes agrandies à 36 cases, puis son onglet **Intérieur** a été ouvert (usines aussi en plein écran, Mall et Aéroport en panneau dédié). Scènes de vie : esplanade du Mall, rues, quartiers, stade, port, aéroport, ferme de la ville. Interface : barre d'outils, menu des cultures, survol/sélection.
- **Non vu** : les livraisons en cours des producteurs (porcs intérieur v5, poulets intérieur v6 et extérieur v7 ne sont pas dans ce `city.html`), ni la copie du jeu sur le Mac (non synchronisée avec cette session). Les élevages ci-dessous sont donc ceux du dépôt.
- **Mesures** : pente et épaisseur de dalle par `tools/factory_ai/asset_qa.py` sur les sprites réellement utilisés par le jeu (`assets/phase2_hd`, `assets/factory_hd`) ; projection par `WSE.tileToScreen` ; tailles d'objets en pixels sur capture, converties avec **8,091 px par mètre de hauteur** et **1 case dessinée = 9,99 m** (`contrat_jeu.json`). Les tailles relevées « à l'œil » sur capture sont notées « ≈ ».
- Dossier des captures : `assets/_apercus_jeu/inventaire_visuels/` (`annot_*.jpg` = captures annotées, `planche_*.jpg` = planches par famille, `ext_<type>_n|max|grand_*.jpg` = extérieurs, `int_<type>.jpg` = onglet Intérieur, `scene_*.jpg` = scènes de vie, `ui_*.jpg` = interface). Chemin relatif depuis ce fichier : `../assets/_apercus_jeu/inventaire_visuels/`.

Légende des tableaux : gravité **critique** (casse l'illusion ou est signalé par Rémy), **majeur** (visible au premier coup d'œil), **mineur** (finition) ; effort S (réglage, < 1 h), M (une demi-journée à une journée), L (plusieurs jours / un lot de rendus) ; voie : **Blender** (Mac, rendu 3D), **FLUX** (cloud, rendu contraint), **canvas** (code de dessin du jeu), **réglage** (paramètre ou décision).

---

## 1. Top 15 des priorités

| # | Priorité | Pourquoi (une phrase) |
|---|---|---|
| 1 | **Fermes de cultures, vue isométrique** (7 types, C1 à C3) | Sur la carte, blé, maïs, colza, canne, coton, hévéa et vigne sont le même losange vert/brun 3 × 3 avec la même grange : rien ne dit quelle culture on regarde, et c'est le premier défaut vu par Rémy. |
| 2 | **Fermes de cultures, onglet Intérieur** (7 types, C4 à C11) | Pastilles vertes sur un losange brun, poupées en cubes et camion jouet : le « dessin d'enfant » qu'il a pointé ; blé/colza, vigne/hévéa, coton/maïs sont des variantes d'un seul décor, et deux champs sont **vides** hors saison. |
| 3 | **Échelle du monde** (I1) : 1 case dessinée = 10 m, mais la même case vaut 150 m à l'économie | Un « vignoble de 20 ha » est dessiné en 30 × 30 m (0,09 ha) : rien ne peut être à la bonne taille tant que ce parti pris n'est pas tranché (voir § 3 et § 4). |
| 4 | **Silo de blé de 15 à 20 m + bâtiments agricoles** (C10, § 4) | Le silo mesure ≈ 9 m dehors et ≈ 4,5 m dedans, la grange arrive à la hauteur d'une porte : une ferme de cette taille a besoin d'un silo dominant (≈ 120 à 160 px de haut) et de vrais bâtiments. |
| 5 | **Humains** (H1) | Poupées de 3 cubes (≈ 35 px) en intérieur, foule pastel de 25 px devant des boutiques de 120 px : les « bonshommes pauvrement représentés » demandent un jeu d'acteurs rendu en 3D, avec gestes. |
| 6 | **Intérieur du Mall** (K11) | Foule minuscule (≈ 1,5 × trop petite face aux vitrines), enseignes = étagères colorées plates, escalator sans marches, perspective de murs incohérente avec la coque en spirale vue de dehors. |
| 7 | **Pente et flanc de terre « diorama »** (I2, I3) | 94 des 176 grands sprites ont une pente de dalle hors 0,44-0,58 (médiane 0,6 à 0,8) : le jeu les écrase de 20 à 35 % (`sy = 0,5 / pente`), d'où des usines et centrales trapues, et un flanc de terre brun sous ≈ 70 sprites. |
| 8 | **Camion, route et quai de la ferme** (C12) | Un camion-fourgon de ≈ 4 m dans un cul-de-sac de 3 dalles : on ne comprend pas qu'il charge la récolte pour le port ; sur la carte, aucun véhicule n'est visible aux fermes. |
| 9 | **Gisements et mines** (X1 à X5) | Les gisements sont des dalles-pavés de bonbon (hexagones de lithium, pépites d'or plus grandes que la mine) ; les 15 mines et 5 carrières ont **le même intérieur** recoloré. |
| 10 | **Intérieurs « guichets »** : port de plaisance, chantier naval, station-service, bornes (K10) | Aucun bateau, aucun ponton, aucune pompe : un bureau de 2 à 9 bureaux devant six fenêtres vides (qualité 1/5). |
| 11 | **Fermes agrandies** (C2) | Les cases annexées sont un tapis vert plat avec des hangars dupliqués en bordure, sans rangées ni flanc. |
| 12 | **Intérieurs de bureaux et services** (V4 à V6) : banque, tour tech, siège, R&D, logements, TV, sport | Une pièce plate en damier avec poupées pastel, sans rapport avec la façade rendue en 3D (temple néoclassique dehors, hall moderne dedans). |
| 13 | **Hauteurs et emprises des bâtiments-icônes** (I8) | Éolienne ≈ 11 m, pylône ≈ 4 m, entrepôt ≈ 2,7 m, stade sur une seule case de 10 m, petite usine ≈ 2 m : l'échelle verticale n'a aucun rapport avec la réalité ni entre types. |
| 14 | **Port et zones vides** (N10, I7) | Des lots d'asphalte gris uniformes sur des centaines de mètres autour des quais, conteneurs-briques minuscules : la zone portuaire est vide et sans fonction visible. |
| 15 | **Ambiance** : pas de cycle jour/nuit, ni météo, ni saison au sol, ni particules ; bords de carte = ciel noir étoilé (T8, T11) | Ce qui sépare le rendu actuel d'un jeu « AAA » est surtout l'absence de vie et de lumière (voir § 5). |

---

## 2. Tableau complet

Légende de la colonne Capture : `P:` planche, `A:` capture annotée, `E:` extérieur, `I:` intérieur ; fichiers dans `../assets/_apercus_jeu/inventaire_visuels/`.

### 2.1 Fermes de cultures (priorité de Rémy)

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| C1 | Cultures ext. | 7 types (`fwheat`, `fsugar`, `fcotton`, `frubber`, `fvine`, `fcorn`, `frapeseed`) | Même losange 3 × 3 vert lisse à flanc brun avec la même grange rouge et le même silo ; blé, maïs et colza ne se distinguent que par la teinte. | Un seul rendu 768 px (`assets/factory_hd/fwheat.png`) recoloré par culture, étiré sur 3 cases | **critique** | L | **Blender** : 7 parcelles distinctes (rangées, hauteur et couleur propres à la culture, sillons de tracteur, haies, chemins) + bâtiments propres | `P:planche_cultures_ext_zoom_normal`, `A:annot_03_ble_exterieur_zoom_max` |
| C2 | Cultures ext. agrandies | Fermes de 36 cases | Les cases annexées sont un aplat vert sans rangées ni flanc ; la grange + silo est **recopiée à l'identique** en bordure (deux à trois fois). | `farmx.grow` peint un quad uni et reposte le sprite de bâtiment | **critique** | M | canvas + **Blender** (tuile de parcelle répétable par culture, silo/hangar variés) | `P:planche_cultures_ext_agrandies`, `A:annot_04_vignoble_agrandi_exterieur` |
| C3 | Cultures ext. | Texture du champ | « Aplat sans détail » (déjà critique dans `AUDIT_ESTHETIQUE.md`) : motif ondulé flou, aucune rangée lisible même au zoom max ; vert alors que la culture est dorée à maturité (sprite source doré). | Sprite 768 px pour 3 cases, recoloration `champ_ble_vert` | majeur | M | **Blender** (textures 2 k, 4 états de saison : labour, pousse, maturité, chaume) | `A:annot_03...` |
| C4 | Cultures int. | 7 intérieurs | « Petits dessins d'enfants » : décor vectoriel 18 × 11 cases (`mkSite`) avec pastilles/cubes ; 5 des 7 cultures partagent grange + silo + camion + route identiques. | Scène dessinée en code (`isoP`, `quad`, `cbox`), aucun sprite | **critique** | L | **Blender** : une scène rendue par culture (même bâtiment que l'extérieur) + animations canvas | `P:planche_interieurs_cultures` |
| C5 | Vignoble int. | `fvine` | Rangées de pastilles vertes/violettes sur losange brun : ni ceps, ni fils, ni échalas, ni grappes ; tracteur et ramasseuse = cubes violets ; grange rouge cubique et silo cylindre blanc. | Template « fruitier » (même que l'hévéa) | **critique** | L | **Blender** (vignes palissées avec fils, enherbement, cave/chai du sprite `bat_chai_vigne`, tracteur enjambeur) | `A:annot_01_vignoble_interieur` |
| C6 | Hévéa int. | `frubber` | Même scène que la vigne avec des pastilles vertes + points blancs : pas de troncs, ni cuvettes de saignée, ni arbres. | idem | **critique** | L | **Blender** (rangées d'hévéas, godets de latex, atelier de coagulation) | `P:planche_interieurs_cultures` |
| C7 | Blé / colza int. | `fwheat`, `frapeseed` | Blé = pavé de cubes verts extrudés de ≈ 30 px ; un seul ouvrier ; pas de moissonneuse, de tracteur, de sillons de passage ; colza identique avec une teinte. | idem | **critique** | L | **Blender** (champ + moissonneuse-batteuse + tracteur-benne ; fleurs jaunes pour le colza) | `A:annot_02_ble_interieur` |
| C8 | Coton / maïs int. | `fcotton`, `fcorn` | Hors saison (jour 16) : **tapis vert uni, aucune plante, aucun ouvrier** ; en saison (jour 200) : rangées de pastilles vertes, un ouvrier, jamais de capsules de coton ni d'épis. | Probable : état « avant semis » dessiné en simple gazon et aucun état de croissance (à confirmer dans `mkSite`/`AGC`) | **critique** | L | **Blender** (4 états de culture) + code (état saisonnier) | `A:annot_05_coton_interieur_vide`, `I:int_fcotton_jour200` |
| C9 | Canne int. | `fsugar` | Terre brune sillonnée avec un tracteur rouge simpliste et 3 ouvriers statiques ; aucune canne. | idem | majeur | L | **Blender** | `P:planche_interieurs_cultures` |
| C10 | Cultures int. | Bâtiments (grange, silo) | Silo ≈ 4,5 m (≈ 90 px pour une poupée de 35 px), grange = hauteur d'une porte ; mêmes 3 objets sur toutes les cultures ; pas de séchoir, hangar à machines, pont-bascule. | Valeurs écrites en dur dans `mkSite` | **critique** (Rémy demande un silo de 15-20 m) | M | **Blender** (silos 15-20 m, séchoir, hangar) + réglage | § 4, `A:annot_02` |
| C11 | Cultures int. | Humains | Poupées de 3 cubes (≈ 35 px), 1 à 4 par scène, quasi statiques, même modèle partout. | `person()` vectoriel | **critique** | L | **Blender** (acteurs, voir H1) | `A:annot_01`, `A:annot_02` |
| C12 | Cultures int./ext. | Camion + route | Un fourgon blanc à une cabine, ≈ 4 m de long (8-12 m réel), garé au bout d'un **cul-de-sac de 3 dalles** sans lien avec le réseau ; sur la carte aucun camion n'apparaît aux fermes. | Quai `sc.yd` : bitume de 3,5 cases et un seul véhicule ; la route de la carte n'est pas montrée dedans | majeur | M | canvas (boucle d'entrée/sortie, plusieurs camions selon `c.out × haul / 220`) + **Blender** (benne céréalière) | `A:annot_02`, § 4 |
| C13 | Algues | `falgae` | Extérieur : usine blanche rendue 3D ; intérieur : bassins verts vectoriels (voxel) : deux styles. | Intérieur en code | majeur | M | **Blender** (même modèle dehors/dedans) | `P:planche_interieurs_cultures` |
| C14 | Cultures ext. | Alerte | Icône rouge « ! » sans explication visible au survol dans la capture ; masque le champ. | `alertUntil` | mineur | S | réglage (info-bulle) | `A:annot_03` |
| C15 | Cultures ext. | Flanc diorama | Bord brun du losange épais autour de chaque champ ; contraste avec la carte plate. | Rendu sur dalle | mineur | M | **Blender** (champ posé sans dalle, bord en transition) | `A:annot_03` |

### 2.2 Élevages

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| E1 | Élevages ext. | `fcattle`, `fchicken`, `fpig` | Bien rendus (le meilleur niveau du jeu), mais bêtes ≈ 10 px sur la carte, parc plat ; rien ne bouge. | Sprite statique | mineur | M | **Blender** (animaux animés en calque) | `P:planche_elevages_ext` |
| E2 | Moutons | `fsheep` | Emprise 2 × 2 contre 6 × 6 pour les 3 autres élevages ; bergerie minuscule. | Barème `fsheep` jamais passé à 6 × 6 | majeur | M | **Blender**/FLUX (méthode alignée) | `P:planche_elevages_ext` |
| E3 | Élevages int. | bovins, poulets | Rendus en coupe réussis (référence), animaux serrés ; porcs v5 et poulets v6 sont en cours chez les producteurs (non vus ici). | — | mineur | — | à contrôler à la livraison | `P:planche_interieurs_elevages_sites` |
| E4 | Moutons int. | `fsheep` | Style diorama voxel (pâture verte, clôture) différent des 3 autres élevages rendus en coupe. | Scène en code | majeur | M | **Blender** | `P:planche_interieurs_elevages_sites` |

### 2.3 Extraction et BTP

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| X1 | Gisements | 16 sprites `gisement_*` (+ fertiles) | Dalles-pavés de pâte à modeler : hexagones de lithium, cailloux de charbon plus grands que la tête de puits, pépites d'or plus hautes que la mine ; échelle sans rapport avec le reste. | Style « diorama » FLUX | majeur | L | **Blender** (terrain de gisement fondu dans le sol, taches de minerai à l'échelle) | `P:planche_extraction_zoom_max` |
| X2 | Mines et carrières | 13 mines + 3 carrières | Pente 0,62-0,71 (0 sprite sur 16 dans 0,44-0,58), flanc de terre médian 60-78 px. | Rendu sur dalle | majeur | L | **Blender** | `P:planche_extraction_zoom_max` |
| X3 | Mines | Sprites de bâtiments | Une seule petite tête de puits ou convoyeur posée au bord de la dalle ; les mines paraissent vides. | Sprite petit pour l'emprise | majeur | M | **Blender** | `P:planche_extraction_zoom_max` |
| X4 | Puits de gaz | `gwell` | Robinet bleu géant cartoon (vanne + citerne jaune). | Sprite « puits_gaz » : petits objets sur grande dalle (ASSETS_A_REVOIR § B) | majeur | M | **Blender** | `P:planche_extraction_zoom_max` |
| X5 | Extraction int. | 15 mines, 5 carrières | Même dalle 18 × 11 recolorée ; la fosse est une ombre brune sans profondeur ; pelleteuse et ouvriers de 30-40 px. | `mkSite` « mine/quarry » | majeur | L | **Blender** (3 gabarits : fosse, puits, saumure) | `A:annot_07_mine_interieur` |
| X6 | Pétrole int. | `well` | 4 chevalets jouets et deux cuves cylindre, 4 ouvriers poupées. | idem | majeur | M | **Blender** | `P:planche_interieurs_elevages_sites` |
| X7 | Forêt | `logging` int. | Sapins low-poly sur damier vert ; camp bûcherons ext. : petit hangar. | idem | majeur | M | **Blender** | `P:planche_interieurs_elevages_sites` |
| X8 | BTP | `btp` int. | Intérieur = bureaux alors que le sprite est un chantier avec grue. | Scène `bld` par défaut | majeur | M | canvas/Blender | `INVENTAIRE_INTERIEURS.md` |
| X9 | Carrières | `qgravel`, `qlime` | Bons sprites mais une pelleteuse de 25 px sur une fosse plate ; pas de poussière ni de camions. | Statique | mineur | M | canvas (particules) | `P:planche_extraction_zoom_max` |

### 2.4 Industrie, énergie, logistique

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| N1 | Usines | `f1` | Hall de ≈ 2,2 m de haut sur sa case (mesuré), écrasé de 26 % ; presque invisible au zoom normal. | Pente 0,68 + flanc 188 px | majeur | M | **Blender** | `P:planche_industrie_zoom_max` |
| N2 | Usines | `f3` Grande usine 2 × 2 | Deux fois le même petit hall de `f2` côte à côte (repli passe 78), sans cheminée ni quai propres. | `AUDIT_VISUEL.md` « à refaire » | majeur | M | **Blender** | `A:annot_13_usine_f3_doublon` |
| N3 | Centrales | `plant` Centrale charbon | Petit bâtiment à cheminée rouge sur une emprise 2 × 1 : emprise sous-remplie (Δbas −0,45 TH), pente 0,79. | Sprite non recalé | majeur | M | **Blender** | `P:planche_industrie_zoom_max` |
| N4 | Centrales | `solar` | Panneaux bleus saturés à 70 % (charte ≤ 15 %), calage −1,55 TH, sous-défini (0,32). | Rendu à 792 px pour 5 × 4 cases | majeur | M | **Blender** | `P:planche_industrie_ext` |
| N5 | Entrepôts | `wh`, `ewh` | Même sprite, ≈ 2,7 m de haut (entrepôt réel 8-12 m) ; `ewh` sous-défini (0,54). | Sprite réutilisé | majeur | M | **Blender** | `P:planche_commerce_zoom_max` |
| N6 | Icônes | éolienne, pylône | Éolienne ≈ 10,7 m (réelle 80-120 m), pylône ≈ 4,3 m (réel 30-50 m). | Échelle verticale | mineur | S | réglage (mise à l'échelle) ou **Blender** | `P:planche_industrie_zoom_max` |
| N7 | Port | `port`, lots vides | Lots d'asphalte gris vides sur de grandes surfaces (zone portuaire réservée), voies sans circulation visible ; conteneurs = briques de 6 px sans ombre. | Décor générique « lot » | majeur | M | **Blender** (conteneurs, grues, engins) + canvas (trafic) | `A:annot_09_port_lots_vides`, `A:annot_10_port_conteneurs_et_grues` |
| N8 | Usines int. | f1 à f4 | Vue immersive réussie (la meilleure) mais même plan 3 × 2 quelle que soit la taille ; murs à la pelouse vert vif (dehors olive). | `PLAN_DIM` identique | majeur | M | réglage + **FLUX/Blender** (plans à l'emprise) | `I:int_f1_imm`, `INVENTAIRE_INTERIEURS.md` |
| N9 | Fonderie int. | `foundry` | Hall jouet, four « boîte » ; sprite dehors = four rougeoyant. | Scène en code | majeur | M | **Blender** | `P:planche_interieurs_nautique_auto` |
| N10 | Énergie int. | `plant`, `nuclear`, `solar`, `wind` | Plateau gris/bleu nuit avec ciel dégradé unique, turbines en blocs ; nombre de tours/cheminées ≠ dehors. | Scène `bld` | majeur | L | **Blender** | `P:planche_interieurs_bureaux_services` |
| N11 | Data center int. | `dc` | Une seule salle néon ; dehors : trois halles à toits PV. | idem | majeur | M | **Blender** | `P:planche_interieurs_bureaux_services` |
| N12 | Port int. | `port` | Un portique jaune, conteneurs aux couleurs jouet, bureau « DOUANE » ; dehors portiques rouges. | idem | majeur | M | **Blender** | `P:planche_interieurs_bureaux_services` |

### 2.5 Commerce

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| K1 | Magasins | `s2`, `s3`, `s4` | Boîtes plates à bandeau bleu, sans parking, sans enseigne de marque, ni chariots lisibles ; `s2` sous-défini (0,59), `s3` saturé 16 %. | Sprites `factory_hd` | majeur | M | **Blender** | `P:planche_commerce_zoom_max` |
| K2 | Brico | `sbrico` | Boîte grise générique à repli vectoriel (critique de l'audit esthétique) ; la plaque d'enseigne masque la façade. | Repli | majeur | M | **Blender** | `P:planche_commerce_zoom_max` |
| K3 | Enseignes | plaques SIGN | Posées sur la façade, elles masquent le sprite (« SPORT ET LOISIRS », « BRICO ET OUTILLAGE »). | Position fixe au centre | mineur | S | réglage (au-dessus du toit) | `P:planche_commerce_zoom_max` |
| K4 | Magasins 2 × 1 | `stech`, `shome`, `ssport` | Jolis mais plus petits que leur emprise (Δbas −0,43 à −0,46 TH). | Sprite 1 case sur 2 | mineur | S | réglage (échelle) | `P:planche_commerce_zoom_max` |
| K5 | Immo | `immo`, `ewh` | Cube gris générique, pente 0,60 (flanc 235 px). | Sprite `agence_immo` à refaire | majeur | M | **Blender** | `P:planche_commerce_zoom_max` |
| K6 | Magasins int. | s1 à s4 et 8 spécialisés | La scène est une **bande de 70 px** sous le titre ; le reste est le menu ; la mosaïque de rayons est criarde. | `drawRetail` | majeur | L | **Blender** (coupe de la façade) + canvas | `I:int_s3` |
| K7 | Mall | Intérieur (hall) | Voir § 2.7 : foule minuscule, enseignes plates, escalator mal raccordé, perspective ; contredit la coque rendue dehors. | `mallOpen` en code | **critique** | L | **Blender** (atrium en coupe) | `A:annot_06_mall_interieur` |
| K8 | Nautisme / auto | `marina`, `shipyd`, `sfuel`, `scharge` int. | Scène « guichets » : 2 à 9 bureaux devant 6 fenêtres vides ; aucun bateau, ponton, cale, pompe, borne. | Repli `off` | **critique** | M | **Blender** (4 scènes dédiées) | `A:annot_08_marina_interieur_guichets` |
| K9 | Marina | `marina` | Capturée posée à terre contre les conteneurs (bâtiment nautique sans eau dans ma capture) ; sprite lisible. | Placement de test | mineur | — | — | `P:planche_commerce_zoom_max` |

### 2.6 Ville, bureaux, médias, direction, habitat

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| V1 | Sport | `sport` | Un stade (gradins + pelouse) sur **une seule case de 10 m** : la taille d'une maison ; un stade réel fait 100-150 m. | Emprise 1 × 1 au barème | majeur | S/M | réglage barème (2 × 2) + **Blender** | `A:annot_11_stade_une_case` |
| V2 | Banque | `bank` | Temple à 6 colonnes de ≈ 7 m sur 1 case : lisible mais jouet face aux tours (pente 0,66). | Sprite `banque_neoclassique` | mineur | M | **Blender** | `A:annot_12_banque_temple_minuscule` |
| V3 | Bureaux int. | `bank`, `tech`, `hq`, `rd`, `off`, `tv`, `sport` | Pièce plate en damier, poupées pastel de 35 px, mobilier cubique ; aucun lien avec la façade (banque : temple dehors, hall moderne dedans). | `mkBld` en code | majeur | L | **Blender** (coupes par bâtiment) | `P:planche_interieurs_bureaux_services` |
| V4 | Logements int. | `res` | Salon de 2 poupées, canapé et lit cubiques ; un seul étage plat. | idem | majeur | M | **Blender** | `P:planche_interieurs_bureaux_services` |
| V5 | Tour de location int. | `off` | Coupe à 2 étages (bonne idée), mais 25 niveaux dehors ; mêmes poupées. | idem | mineur | M | **Blender** | `P:planche_interieurs_bureaux_services` |
| V6 | Lots de la ville | quartiers pavillonnaires | Maisons de ≈ 12 m posées sur des lots gris vides : ≈ 60 % de dalle nue entre les bâtiments. | Taille de lot de la ville | mineur | M | **Blender** (jardins/clôtures) ou réglage d'échelle | `I:scene_ferme_ville_max` |
| V7 | Passants et véhicules | Ville | Passants de ≈ 15-20 px (échelle correcte, silhouettes sombres sans gestes lisibles) ; bus ≈ 7,8 m (réel 12 m) ; trafic discret. | Sprites minimalistes | mineur | M | **Blender** + canvas (flux) | `I:scene_mall_esplanade_max` |
| V8 | Mall ext. | Coque spirale | **Référence AAA** : dôme vitré, parvis, marché : à conserver comme niveau cible pour le reste. | — | — | — | — | `I:scene_mall_esplanade_max`, `ui_menu_cultures` |

### 2.7 Détail du Mall (intérieur)

| ID | Élément | Défaut | Cause probable | Gravité | Effort | Voie | Capture |
|---|---|---|---|---|---|---|---|
| M1 | Visiteurs | ≈ 25 px de haut devant des vitrines de ≈ 120 px (visiteur ≈ 1,5 × trop petit, vitrine ≈ 8 m), pastel, sans ombre. | `person()` | **critique** | M | **Blender** (acteurs) | `A:annot_06` (1) |
| M2 | Escalator | Pente trop raide, sans marches lisibles, ne rejoint pas la coursive. | Quadrilatères | majeur | M | **Blender** | `A:annot_06` (2) |
| M3 | Place centrale | Parasols/arbres sans ombre portée, kiosque à plat. | Pas d'ombres | majeur | M | canvas + **Blender** | `A:annot_06` (3) |
| M4 | Enseignes | Rectangles-étagères colorés, pas de vitrines ni de produits ; mur de gauche incohérent avec la coursive du fond (perspective douteuse). | Cellules dessinées | **critique** | L | **Blender** | `A:annot_06` (4) |
| M5 | Ascenseur | Cage vitrée flottante, sans base ni ombre. | idem | mineur | S | canvas | `A:annot_06` (5) |
| M6 | Ciel | Rayons blancs sur dégradé : le hall n'a ni verrière ni dôme comme la coque vue dehors. | Fond générique | majeur | M | **Blender** | `I:int_mall` |

### 2.8 Transversal (isométrie, rendu, interface)

| ID | Famille | Élément | Défaut | Cause probable | Gravité | Effort | Voie recommandée | Capture |
|---|---|---|---|---|---|---|---|---|
| I1 | Échelle | 1 case = 10 m dessiné / 150 m économie | Ferme « 20 ha » = 3 × 3 cases de 10 m = 0,09 ha dessiné (rapport 225 en surface) ; un hypermarché 3 × 3 ≈ 30 × 30 m. | `contrat_jeu.json` : « le jeu n'est pas métriquement cohérent » | **critique** | L (décision) | réglage + convention « échelle stylisée » (§ 3, § 4) | `A:annot_03` |
| I2 | Pente | Sprites des bâtiments | 94 sprites sur 176 (dalle > 300 px) hors 0,44-0,58 (médiane gisements 0,60, mines 0,65, usines 0,68, maisons 0,77) ; correction par écrasement vertical (−13 à −35 %). | Caméra de rendu ≠ 2:1 | majeur | L | **Blender** (caméra 2:1 exacte, gabarit fourni) | § 3 |
| I3 | Sol | Flanc « diorama » | Terre brune sous ≈ 70 sprites (`ASSETS_A_REVOIR.md` § A) : mines, gisements, usines, centrales, port, chantiers. | Dalle FLUX | majeur | L | **Blender** (sol plat, pas de flanc) | `P:planche_industrie_zoom_max` |
| I4 | Ancrage | Calage | 26 « critiques » de `AUDIT_ESTHETIQUE.md` : `plant` (Δbas −0,45), `solar` (−1,55), `hq:n0` (−0,44), `f2`/`f3` (−0,49), `btp` (−0,48)… | Centre de dalle mal détecté | majeur | S/M | réglage (ancres) ou **Blender** | AUDIT_ESTHETIQUE |
| I5 | Ombres | Cohérence | Les sprites 3D portent une ombre cuite bas-droite ; poupées, pastilles, véhicules d'intérieur n'ont aucune ombre : ils flottent (ascenseur du Mall). | Dessin en code | majeur | M | canvas (ombre portée) + **Blender** | `A:annot_06` |
| I6 | Profondeur | Tri | Ordre `x + y` de l'ancre : aucun défaut vu ; **risque** pour un silo de 20 m ou un grand bâtiment 6 × 6 qui peut masquer à tort un voisin de devant. | Tri par ancre de coin | mineur (futur) | M | canvas (scinder « sol » et « objets hauts ») | § 3 |
| I7 | Zones vides | Lots du port | Grandes dalles d'asphalte uniformes. | Décor générique | majeur | M | **Blender** | `A:annot_09` |
| I8 | Hauteurs | Types | Entrepôt 2,7 m, f1 2,2 m, f3 4,0 m, éolienne 10,7 m, pylône 4,3 m, stade 2,9 m, nucléaire 23,9 m (valeurs mesurées du contrat) : aucune cohérence verticale. | Échelle de chaque rendu | majeur | M | **Blender** + réglage | § 3 |
| H1 | Humains | Intérieurs | Poupée 3 cubes ≈ 35 px, un seul modèle pour tous les métiers, peu de gestes. | `person()` | **critique** | L | **Blender** (acteurs 8 directions × animations) | `A:annot_01`, `A:annot_02` |
| T1 | Fonds | Intérieurs | Diorama flottant sur fond bleu nuit uni, sans lieu (champ sans ciel, terre, haies). | `#bscene` | majeur | M | canvas (arrière-plans) | `P:planche_interieurs_cultures` |
| T2 | Animation | Cartes de fermes/usines | Aucun véhicule, ouvrier, fumée ni poussière sur les sprites de la carte aux fermes et usines ; la ville vit, pas l'industrie. | Sprites statiques | majeur | L | canvas + **Blender** | `P:planche_industrie_ext` |
| T8 | Ambiance | Jour/nuit, météo, saisons | Aucun cycle jour/nuit, aucune météo ni saison au sol (les cultures changent d'état en intérieur seulement). | Non implémenté | majeur | L | canvas (lumière, pluie, neige) | § 5 |
| T9 | Bords de carte | Hors carte | Les bords montrent un ciel noir étoilé (capture mines des bords). | Décor absent | mineur | S | réglage (mer/terrain en repli) | `I:ext_mnicr_max` |
| T10 | Interface | Menu Cultures | Noms tronqués (« Plantation de… » ×3), pictogrammes à la place d'aperçus du bâtiment. | Largeur fixe | mineur | S | canvas/CSS (aperçu 3D) | `I:ui_menu_cultures` |
| T11 | Interface | Info-bulles | Message « Case occupée. » affiché sur la barre latérale, loin du curseur ; panneau de bâtiment couvre 60 % de la carte. | Positionnement | mineur | S | réglage CSS | `I:ui_clic_ferme_panneau` |
| T12 | Interface | HUD | Deuxième encart « Jour · An » sans contenu (zone floue vide sous la date). | Mise en page | mineur | S | CSS | `I:ui_menu_cultures` |

---

## 3. Isométrie : mesures

### 3.1 Projection du jeu (OK)

| Mesure | Valeur | Verdict |
|---|---|---|
| Case | 132 × 66 px à zoom 1 (`TW`, `TH`) | conforme 2:1 |
| Pente de la grille (`WSE.tileToScreen`, 4 paliers de zoom 0,18 à 1,3) | dy/dx = **0,500** exactement (66 px / 33 px) | OK |
| Échelle de dessin | 8,091 px par mètre de hauteur ; 1 case = **9,99 m** (étage 3,3 m = 26,7 px) | cohérent en pixels |
| Échelle économique | 1 case = 150 m = 2,25 ha (`BAREME_TAILLES.md`) | **incompatible** avec le dessin (rapport 15) |
| Lumière | haut-gauche, ombre vers bas-droite (contrat) | OK sur les sprites 3D |
| Ordre de profondeur | croissant de `x + y` de l'ancre | aucun défaut vu ; risque pour les très hauts objets (I6) |

### 3.2 Pente des sprites (`asset_qa.py`, attendu 0,50 ± 0,03 ; tolérance du contrat 0,44-0,58)

Sur les sprites de `assets/phase2_hd` dont la dalle dépasse 300 px : **176 mesurés, 74 dans la tolérance, 94 au-dessus de 0,58**. Par famille (nombre de sprites ; dans la tolérance ; médiane) : gisements 16 / 6 / 0,60 ; mines 13 / 0 / 0,65 ; carrières 3 / 0 / 0,64 ; usines 4 / 0 / 0,68 ; maisons de ville 6 / 0 / 0,77 ; immeubles 4 / 0 / 0,67 ; tours 5 / 0 / 0,69 ; centrales 3 / 0 / 0,75 ; élevages 4 / 4 / 0,50.

Types du joueur (sprite utilisé en jeu ; `sy` = écrasement vertical appliqué par `build.py` : `0,5 / pente` si 0,52 < pente < 0,9) :

| Type | Sprite | Largeur dalle (px) | Pente | Épaisseur mesurée (px) | `sy` | Dans 0,44-0,58 |
|---|---|---|---|---|---|---|
| `fwheat` à `fvine` (7 cultures) | `factory_hd/fwheat` (+ recoloration) | 767 | 0,50 | 7 | 1,00 | oui |
| `fcattle`, `fchicken`, `fpig`, `fsheep` | `phase2_hd/f*` | 791 | 0,50 | 3-4 | 1,00 | oui |
| `falgae` | `ferme_algues` | 1187 | 0,50 | 4 | 1,00 | oui |
| `s2`, `s3`, `s4` | `supermarche`, `hypermarche`, `mega_centre_commercial` | 511-767 | 0,50 | 15-19 | 1,00 | oui |
| `wh`, `ewh` | `entrepot` | 660 | 0,65 | 57 | 0,77 | NON |
| `solar` | `centrale_solaire` | 451 | 0,75 | 83 | 0,66 | NON |
| `plant` | `centrale_charbon` | 548 | 0,79 | 93 | 0,64 | NON |
| `nuclear` | `centrale_nucleaire` | 702 | 0,74 | 103 | 0,67 | NON |
| `rd` | `centre_rd` | 658 | 0,67 | 66 | 0,75 | NON |
| `dc` | `data_center` | 456 | 0,65 | 209 | 0,77 | NON |
| `btp` | `chantier_moyen` | 487 | 0,64 | 40 | 0,78 | NON |
| `immo` | `agence_immo` | 324 | 0,60 | 235 | 0,83 | NON |
| `foundry` | `fonderie` | 555 | 0,67 | 60 | 0,74 | NON |
| `f1` | `usine_petite_f1` | 486 | 0,68 | 188 | 0,74 | NON |
| `f2` | `usine_moyenne_f2` | 677 | 0,67 | 67 | 0,75 | NON |
| `f3` | `usine_grande_f3` | 965 | 0,68 | 95 | 0,74 | NON |
| `f4` | `usine_f4_mega` | 917 | 0,70 | 100 | 0,71 | NON |
| `s1` | `petit_marche_n1` | 322 | 0,71 | 161 | 0,70 | NON |
| `port` | `terminal_portuaire` | 633 | 0,64 | 59 | 0,78 | NON |
| `tv` | `station_tv` | 552 | 0,61 | 39 | 0,81 | NON |
| `sport` | `stade_sport` | 620 | 0,70 | 77 | 0,72 | NON |

Lecture : les fermes, les élevages et les 3 grands magasins respectent le 2:1 ; **les usines, centrales, entrepôts, bureaux, mines et gisements non**. L'écrasement corrige le losange mais raccourcit les volumes de 20 à 35 % (usines, centrales trapues), et les flancs de terre restent visibles. Remède : gabarit de rendu à caméra exactement 2:1 (`gabarit_iso.py` existe), sol plat sans flanc, ancrage par le centre de la dalle. (L'épaisseur est mesurée sous la rangée la plus large et peut inclure un socle voulu ; à lire comme un ordre de grandeur.)

### 3.3 Tailles relatives en mètres (dessin à 10 m par case)

Références : humain 1,75 m, camion 8 m (`objets_reels_m` du contrat), étage 3,3 m. Le `BAREME_TAILLES.md` ne fixe que des **emprises en cases** (donc 10 m par case en pixels, 150 m en économie) ; aucune règle de hauteur ou d'objet mobile n'existe : à ajouter.

| Objet | Mesuré (m à 10 m/case) | Réel / attendu | Écart | Source de la mesure |
|---|---|---|---|---|
| Humain, ville (esplanade) | ≈ 1,9 m (≈ 15 px à zoom 1) | 1,75 m | OK | capture `scene_mall_esplanade_max` |
| Humain, intérieur ferme / mine | poupée ≈ 35 px, camion ≈ 83 px de long : camion = 2,4 × l'humain | 8 m = 4,6 × l'humain | humain ≈ 2 × trop grand ou camion ≈ 2 × trop court | `annot_02` |
| Humain, intérieur Mall | ≈ 25 px pour une vitrine de ≈ 120 px (4,8 × l'humain ≈ 8 m) | vitrine 4-5 m (2,5 × l'humain) | humain ≈ 1,5-1,9 × trop petit | `annot_06` |
| Voiture, ville | ≈ 4,5 m | 4,5 m | OK | `scene_ferme_ville_max` |
| Bus, ville | ≈ 7,8 m | 12 m | −35 % | idem |
| Camion de ferme, intérieur | ≈ 4,1 m de long, ≈ 2,5 m de haut | 8-12 m × 3,5-4 m | −50 à −65 % | `annot_02` |
| Camion sur la carte aux fermes | aucun | — | absent | `planche_cultures_ext_zoom_normal` |
| **Silo de ferme, extérieur** | ≈ 8,9 m (140 px de sprite × 0,516 / 8,09) | 15-20 m demandés | −40 à −55 % | `fwheat.png` |
| **Silo de ferme, intérieur** | ≈ 4,5 m (≈ 90 px) | 15-20 m | −70 à −80 % | `annot_02` |
| Grange de ferme | ≈ 6,4 m au faîte (ext.), ≈ 3,5 m (int.) | 8-10 m | −20 à −65 % | idem |
| Champ « 20 ha » | 30 × 30 m = 0,09 ha | 450 × 450 m | surface × 225 trop petite | `contrat_jeu` (HA_CASE 2,25 ha) |
| Entrepôt `wh` | 2,7 m | 8-12 m | −70 % | `contrat_jeu.json` (hauteurs) |
| Petite usine `f1` | 2,2 m | 6-8 m | −65 % | idem |
| Grande usine `f3` | 4,0 m (inférieure à `f2` = 6,9 m) | ≥ `f2` | incohérent entre types | idem |
| Méga-usine `f4` | 12,7 m | 15-25 m | OK à légèrement bas | idem |
| Éolienne | 10,7 m | 80-120 m | −90 % | idem |
| Pylône | 4,3 m | 30-50 m | −90 % | idem |
| Centrale nucléaire | 23,9 m | 40-60 m (tours 100 m) | −50 % | idem |
| Stade | 2,9 m de haut sur 10 × 10 m | 30 m de haut sur 150 m | emprise ÷ 15 | `annot_11` |
| Hypermarché `s3` | 30 × 30 m (3 × 3) | ≈ 100 × 100 m (barème : 10 000 m² de vente) | ÷ 3 en côté | `BAREME_TAILLES.md` |

Conclusion isométrique : la **grille 2:1 du jeu est juste** ; ce qui est faux est (a) la caméra des sprites de bâtiments (pente), (b) le flanc de terre, (c) l'absence de loi d'échelle (hauteurs et objets mobiles décidés rendu par rendu), (d) l'écart 10 m / 150 m. Proposition de **loi d'échelle** à faire valider par Rémy : 1 case dessinée = 10 m (hauteur lisible), bâtiments sur emprise en cases (barème), objets mobiles à taille réelle, et l'étendue agricole indiquée comme « champ à échelle réduite » (§ 4).

---

## 4. Ferme de blé (et cultures) : détail

Vue d'ensemble : `annot_02_ble_interieur`, `annot_03_ble_exterieur_zoom_max`, `annot_04_vignoble_agrandi_exterieur`, `planche_cultures_ext_zoom_normal`, `planche_interieurs_cultures`.

### 4.1 Sur la carte (vue isométrique)
- **Ce qu'on voit** : un losange vert lisse de 3 × 3 cases (396 px de large à zoom 1) posé sur un flanc de terre brun, une grange rouge et un silo gris en bordure nord-est, aucun véhicule, aucune personne, aucune route intégrée au dessin. Le blé est vert (la teinte `champ_ble_vert` du jeu) alors que le sprite source est doré.
- **Ce qui est faux** : pas de saison, pas de rangées lisibles, pas de relief de culture ; mêmes bâtiments et même losange pour sept cultures ; silo ≈ 9 m ; l'emprise représente « 20 ha » (3 × 3 × 2,25 ha) mais mesure 30 × 30 m. Fermé à 36 cases, les annexes sont des aplats avec hangars recopiés (C2).
- **Route** : celle de la carte est le réseau du joueur (`autoConnect`) ; elle s'arrête au bord du champ sans portail ni chemin de ferme.

### 4.2 Dans l'onglet Intérieur
- Scène : 18 × 11 cases de ≈ 48 px, sol brun en damier, champ de cubes verts de ≈ 30 px, **un ouvrier**, grange rouge, silo cylindrique ≈ 90 px, un camion à une cabine, un quai de 3 dalles de bitume sur fond marine.
- **À quoi sert le camion** (lu dans le code, `drawSite`/`sc.truck`) : il représente la sortie de la production vers le client ou le port : un chargeur le remplit à quai (`sc.pile`), puis il repart ; la fiche « Logistique » indique « Distance au port » et « Camions » = `ceil(sortie × distance / 220)` et un coût de transport. Visuellement, **il n'a ni destination ni file d'attente**, un seul exemplaire apparaît quelle que soit la production, c'est un fourgon fermé (inadapté au grain), et on ne voit pas qu'il part vers le port : d'où « on ne comprend pas ce qu'il fait là ».
- **La route** : trois dalles bleu nuit avec pointillés jaunes sous le camion, sans connexion au reste ; elle symbolise la route d'accès exigée par le jeu (alerte « Sans route » quand elle manque) mais le dessin ne l'explique pas.
- **Humains** : un seul ouvrier immobile pour un champ de plusieurs hectares (8 ouvriers annoncés dans la fiche), poupée de 3 cubes.

### 4.3 Cahier des charges chiffré (pour les producteurs et pour mes vérifications)

Conversion : **hauteur en px = mètres × 8,09** (à l'échelle native du sprite : emprise 3 × 3 = 396 px de large, 1 case = 132 px).

| Élément | Cible | En pixels (zoom 1) |
|---|---|---|
| Silo de blé (tour métallique ou béton) | 15 à 20 m de haut, Ø 6-8 m ; groupe de 2 à 4 silos + élévateur + séchoir en cheminée | 120 à 162 px de haut (≈ la largeur d'une case : il domine tout) |
| Hangar à machines | 30 × 15 m, 8-10 m au faîte | 240-300 px × 65-80 px |
| Grange / stockage | 8-10 m au faîte | 65-80 px |
| Pont-bascule | 18 × 3 m | 1,8 case de long |
| Moissonneuse-batteuse | 9-10 m × 3,5 m, 4 m de haut | ≈ 78 px de long en iso, 32 px de haut |
| Tracteur + benne | 7-9 m ; tracteur 3 m de haut | ≈ 25 px de haut |
| Camion-benne céréalier / semi-remorque | 12-16 m × 3,9 m de haut | ≈ 31 px de haut, 1,2 à 1,6 case de long |
| Humain | 1,75 m | ≈ 14 px (ville) ; en intérieur, rester à la même loi |
| Champ | rangées/sillons de tracteur visibles, parcelles de teintes, haies, chemin d'accès ; 4 états de saison (labour, pousse, maturité, chaume) | à ≥ 2 px par rangée au zoom 1 |
| Pente de la dalle (si dalle il y a) | 0,50 ± 0,03, aucun flanc | `asset_qa.py` |

Décision de principe proposée : **corps de ferme à taille réelle (silo, hangars, engins, humains) + champ à échelle réduite**, signalé à l'écran, plutôt qu'un champ de 450 m impossible à dessiner à 10 m par case. Les cases annexées d'une ferme agrandie reçoivent chacune une tuile de parcelle propre à la culture.

### 4.4 Cohérence extérieur / intérieur (leçon n° 14)
Même bâtiment, même équipement, mêmes couleurs, même échelle : le silo, la grange et le camion de la carte doivent être le même modèle que ceux de l'intérieur (aujourd'hui : un sprite rendu dehors, des cubes dessinés en code dedans). Pistes : un seul fichier Blender par ferme, deux caméras (extérieur et coupe).

---

## 5. Suggestions d'amélioration « AAA »

1. **Chaîne 3D unifiée sous Blender (Mac, 10 cœurs / 32 Go)** : un fichier par bâtiment (collection « extérieur » + collection « coupe » + points d'ancrage), caméra orthographique 2:1 exacte à partir du gabarit de la projection, rendu Cycles ou Eevee, un seul job lourd à la fois (leçon 20), sortie WebP avec ombres cuites **dans un calque séparé** pour pouvoir les moduler par l'heure du jour.
2. **Ombres portées** : calque d'ombre par sprite (existe déjà dans `assets/factory_hd/ombres/`) projeté dans la direction du soleil du jeu ; ombres aussi pour les objets dessinés en code (poupées, véhicules, enseignes) ; occlusion ambiante douce au pied des bâtiments pour supprimer l'effet « autocollant ».
3. **Humains vivants** : jeu d'acteurs rendu (agriculteur, chauffeur, ouvrier de silo, mécanicien, conducteur de moissonneuse, vendeur, caissier, foule du Mall) en 8 directions × cycles marche, travail, pause, à 60-100 px de haut en intérieur ; contrôle automatique de taille (1,75 m = 14 px à l'échelle de la carte).
4. **Animations de bâtiments** : moissonneuse qui trace des bandes, tracteurs, camions qui entrent/sortent par une vraie boucle, grues, convoyeurs ; sur la carte, 1 à 3 véhicules par ferme proportionnels à `c.out`, visibles au zoom normal.
5. **Particules** : fumée de cheminées (variable avec la production), poussière de récolte et de fosse, vapeur de la centrale, étincelles de la fonderie, poussière de camions sur chemin de terre ; feuilles/pollens selon la saison.
6. **Éclairage jour/nuit** : cycle lié à la date du jeu (aube dorée, nuit bleutée) avec fenêtres et enseignes émissives (calque « lumières » rendu en même temps que le sprite), lampadaires, phares des véhicules ; teinte globale par un simple filtre multiplicatif sur le canevas pour un coût CPU faible.
7. **Météo et saisons** : pluie, brume, neige sur les toits et le sol, états de culture saisonniers (4 teintes), sols mouillés ; effets légers (canevas dédié, particules limitées par zoom).
8. **Vie des PNJ** : flux de piétons par heure (pointes aux entrées du Mall, repas), livreurs, camions en convoi vers le port, bus, chantiers animés, passants à la terrasse ; densité liée à la fréquentation calculée par l'économie (le joueur « voit » ses chiffres).
9. **Terrain et décor** : transitions de terrain (herbe → terre → sable), eau animée, haies, chemins de terre aux fermes, arbres variés par saison, bords de carte prolongés (mer, collines) au lieu du ciel noir.
10. **Interface** : aperçu 3D du bâtiment dans les menus (noms non tronqués), info-bulles à côté du curseur, panneau latéral repliable pour ne pas cacher la carte, retours visuels sur l'alerte « ! ».
11. **Niveaux de détail** : 3 jeux de sprites selon le zoom (loin : silhouette plus sobre, normal, proche : détails) pour tenir sous le plafond de 16 Mo du build publiable ; chargement à la demande des fonds d'intérieur.
12. **Contrôles automatiques à la livraison** (étendre `asset_qa.py`) : pente 0,50 ± 0,03, sol plat sans flanc, hauteurs en mètres selon la loi d'échelle, taille humaine 14 ± 2 px, une seule cabine par camion, silo 120-162 px, pas de poupée vectorielle dans un intérieur « rendu ».

---

## 6. Ordre de travail suggéré

1. Décider la **loi d'échelle** (10 m par case, champ à échelle réduite, hauteurs minimales) : débloque tout le reste (I1, I8).
2. **Fermes de cultures** : exterieur (7 parcelles + 1 jeu de bâtiments à silo 15-20 m) puis intérieur (7 scènes) puis annexes agrandies ; contrôles de § 4.3.
3. **Acteurs humains** + véhicules (camion à trémie, tracteur, moissonneuse) réutilisés partout.
4. **Mall intérieur**, puis les 4 scènes « guichets », puis banque/bureaux.
5. Mines/gisements (3 gabarits), usines (pente 2:1, flancs supprimés), énergie, entrepôts, port.
6. Ambiance : jour/nuit, météo, particules, vie des PNJ.

*Fin de l'inventaire. Aucune modification de code, de sprite ou de donnée du jeu n'a été faite ; les captures sont de nouveaux fichiers sous `assets/_apercus_jeu/inventaire_visuels/`.*
