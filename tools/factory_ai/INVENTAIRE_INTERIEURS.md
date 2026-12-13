# Inventaire des intérieurs (onglet « Intérieur ») et plan d'équivalence avec les extérieurs cloud

Rédigé le 2026-12-13. Mission d'investigation : rien n'est modifié dans le jeu (`game.template.html`, `city.html`), aucun rendu d'image lancé, `etat_cloud.json` non touché, aucun push.
Captures : `assets/_apercus_interieurs/` (`planche_0_mall.jpg` … `planche_5_…jpg` = extérieur cloud | intérieur actuel ; `contact_tous_interieurs.jpg` = les 69 intérieurs).
Méthode de capture : copie de test hors dépôt (`apercu_interieur.py`, extérieurs `phase2_hd_cloud` + intérieur Mac actuel), Chromium swiftshader, une page neuve par bâtiment posé sur terrain libre, `openBuilding()` puis capture du canevas `#bscene` (résolution native).

## 1. Comment l'onglet Intérieur est fabriqué

`openBuilding(x, y)` → `sceneReset(c)` choisit un type de scène (`game.template.html` ~ligne 18183), `sceneFrame` l'anime à 30 images/s sur le canevas `#bscene`. Tout est dessiné **en code 2D** (`isoP`, `quad`, `sbox`, `cbox`, `person`) : aplats, quelques dégradés, personnages vectoriels de 42 px. Aucun GLB, aucun rendu 3D, aucun fichier de `docs/journal/` n'est lu à l'exécution (les journaux ne sont que de la doc).

| Scène (`kind`) | Choisie pour | Fonctions | Sprites ? | Types (sur 69 capturés) |
|---|---|---|---|---|
| `plan` | usines F1–F4 (`PLAN_DIM`) | `mkPlanScene` / `drawPlan` (~850 lignes), vue plein écran `imm*` | **oui** : 29 sprites `FAC_NAMES` (`assets/factory_hd` du Mac : murs, convoyeurs, racks, machines, camions, ouvriers) + 7 machines par filière (`MSP2`) + 25 matières (`MAT_SPR`) | 4 |
| `fac` | fonderie, usines rivales | `mkFac` / `drawFac` | non | 1 |
| `site` | tout ce qui a `ext` (mines, puits, carrières, cultures, élevages, bûcherons, algues) + entrepôts | `mkSite` / `drawSite`, `lvsMk/lvsDraw` (élevages), `siteKind` | non (bêtes, silos, camions dessinés en code) | 32 |
| `bld` | bureaux/services/énergie : tech, btp, immo, res, bank, dc, rd, hq, tv, sport, port, plant, solar, wind, nuclear, off | `mkBld` + constructeurs `BB.<type>` ; `hallBg` (murs `wl/wd`, sol en damier `fl`) | non | 16 |
| `retail` | magasins s1–s4 + 8 spécialisés | `mkRetail` / `drawRetail`, `RT_STYLE` (palette + mobilier par métier) | non, bandeau de 800×354 px | 12 |
| `off` (repli) | **tout type sans scène dédiée** : station-service, bornes de recharge, port de plaisance, chantier naval | `mkOffice` : 3 à 9 guichets sur fond plat | non | 4 |
| Mall | `mallOpen()` | hall isométrique 22×12 cases, 16 cellules sur 2 niveaux, 10 à 68 visiteurs (`docs/journal/mall.md`) | non (1 `drawImage`) | 1 |
| Aéroport | panneau dédié | image HD `aeroport_terminal` + galerie de cartes | 1 image 3D | 1 |
| Pas d'intérieur | pylône, câble, pipeline ; hôpital, écoles, mairie, parcs | message d'information | - | - |

Constats structurels :
1. **Aucun lien de données entre les deux vues.** L'extérieur est un sprite (`phase2_hd*`) choisi par type ; l'intérieur est un décor écrit à la main dans le code. Rien (liste d'équipements, nombre de silos, véhicule, matière des murs) n'est partagé : chacun a été dessiné séparément, d'où les écarts.
2. **Résolution et matière différentes.** Canevas natifs d'environ 800×500 px (usines : jusqu'à 1899×1068) contre des sprites cloud de 700 à 1000 px de large pour une seule case ou une parcelle ; aplats sans texture, ombres au sol grossières, lumière uniforme.
3. **Le seul intérieur qui utilise des sprites (usines) utilise ceux du Mac** (`factory_hd`). Les 92 sprites d'intérieur « cloud » (`assets/factory_hd_cloud`, lot i1 : murs, convoyeurs, ouvriers, mobilier) existent déjà mais **ne sont pas branchés** (`INTEGRATION_CLOUD.md`).
4. Le build publiable plafonne à ~16 Mo (WebP q80, `build_pub.sh`, marge ≈ 100 Ko au dernier relevé de `elevages.md`) : tout fond d'intérieur pré-rendu devra être chargé hors du HTML ou compensé par des économies.

## 2. Tableau famille × intérieur

Qualité : 1 = jouet / placeholder, 2 = isométrique en aplats, 3 = aplats riches + vrais sprites ou dégradés, 4 = rendu 3D soigné, 5 = photoréaliste. Les extérieurs cloud se situent à ≈ 3,5–4 (matières, ombres douces, lumière chaude haut-gauche ; défaut connu : flanc de terre « diorama », voir `ASSETS_A_REVOIR.md` §A).

| Famille (types) | Intérieur actuel | Q. | Écarts principaux avec l'extérieur cloud | Action proposée |
|---|---|---|---|---|
| **Mall central** | scène `Mall` : hall rectangulaire 22×12, 2 niveaux de cellules plates colorées, escalators, ascenseur vitré, kiosque, 10–68 visiteurs vectoriels | 2 (riche en animation, pauvre en matière) | Dehors : coque spirale « Guggenheim », dôme vitré, pavillons d'accès ronds, esplanade avec fontaine et marché, parking P. Dedans : boîte rectangulaire à murs droits, **aucune courbe, ni spirale, ni dôme**, enseignes = rectangles colorés sans vitrine ni produit, sol uni, ciel en rayons ; pas de pavillons/entrées ni de parking vus du hall ; échelle des visiteurs ≠ esplanade | **P1** : atrium elliptique en coupe (rendu contraint) + cellules en calques cliquables, dossier d'équipements commun avec la coque |
| Usines F1, F2 | `plan` : halle sans murs avant, convoyeurs, racks, machine, bureau vitré, quais ; sprites Mac | 3 | Dehors : halle grise bardée, 2 silos, cheminée, 2 camions. Dedans : cour ouverte sur pelouse vert vif saturé (le dehors est olive terne), pas de silo ni de cheminée, camions autres, murs bas | Rebrancher `factory_hd_cloud` ; ajouter silos/cheminée au dossier ; sol olive |
| Usines F3, F4 | même plan 3×2 que F1 (`PLAN_DIM` identique) | 3 | Dehors : 2 halles (F3), complexe (F4). Dedans : « pas plus grand » (déjà noté `AUDIT_INTERIEURS.md`) | Plan à échelle de l'emprise, nombre de halles = extérieur |
| Fonderie | `fac` : hall en blocs, four brun, camion | 2 | Dehors : four rougeoyant, cheminées multiples, ferraille, sol sombre. Dedans : hall clair en blocs, four « boîte », pas de coulée | Hall en coupe, four/cheminées du sprite |
| Entrepôt, entrepôt en ligne | `site` wh : 3 rangées de racks orange, 1 quai | 2 | Dehors : halle bleue, 5 quais, camions, annexes. Dedans : 1 seul quai, racks jouet, sol d'ombre violet | Halle en coupe avec le bon nombre de quais |
| Data center | `bld` : une allée de baies, 3 grands ventilateurs, écrans | 2 | Dehors : 2–3 halles à toits photovoltaïques, bloc vitré bleu, groupes froids. Dedans : une seule salle sombre néon, aucun module solaire ni bloc vitré | Coupe multi-halles + salle de contrôle vitrée |
| Centre R&D | `bld` : paillasses sur dalle blanche | 2 | Dehors : villa moderne + rotonde vitrée, toit-jardin. Dedans : rien de la rotonde, étage unique plat | Coupe avec rotonde |
| Banque | `bld` : hall à guichets, files, coffre bleu | 2 | Dehors : **temple néoclassique à colonnes** et fronton. Dedans : hall moderne bleu nuit, aucune colonne ni marbre | Hall à colonnes/marbre cohérent avec la façade |
| Siège, Tour Tech, BTP, Agence, Tour de location, Logements | `bld` : bureaux open-space, damier | 2 | Dehors : tours vitrées 3 à 10 étages, villa. Dedans : un seul étage plat, même salle recolorée ; la tour de location empile 2 à 3 étages (le seul cas par niveaux) | Coupe de tour (étages visibles) ; BTP : chantier plutôt que bureau |
| Station média, Équipement sportif | `bld` : plateau télé ; terrain de basket | 2 | Dehors : mât et parabole, studio blanc ; stade ovale à gradins. Dedans : plateau sombre ; basket au lieu d'un stade | Coupe du stade / du studio |
| Terminal portuaire | `bld` port : portique jaune, navire, conteneurs multicolores | 2 | Dehors : 2 portiques bleus, chariots cavaliers, camions, pile de conteneurs ternes. Dedans : 1 portique jaune, couleurs jouet saturées, bureau « DOUANE » | Mêmes portiques/couleurs ; vue en coupe du quai |
| Centrales (charbon, nucléaire, solaire, éolienne) | `bld` : turbines, enceinte, champ de panneaux | 2 | Nucléaire : 2 tours aéroréfrigérantes dehors, 1 enceinte dedans. Charbon : cheminée + convoyeur dehors. Solaire : rangées espacées + clôture dehors, grille régulière dedans. Ciel dégradé unique | Dossier commun (nb de tours, cheminées, rangées) |
| Mines (13) et puits | `site` : dalle plate, 1 pelle, 1 concasseur, camion, particules | 2 | Dehors : fosse en gradins, 2 pelles, tas, veines de minerai colorées par métal. Dedans : même dalle brune pour tous les métaux, pas de fosse | Fosse en coupe + couleur du minerai ; 3 gabarits (fosse, puits, saumure) |
| Carrières (5), bûcherons | `site` quarry / wood | 2 | Idem mines | Idem |
| Cultures (7) | `site` crop : rangées 3D, grange rouge, silo, camion | 2,5 | Dehors : parcelle verte ondulée sans silo ; dedans : champ de rangées vert vif, grange rouge | Aligner couleurs, silo, bâtiments |
| **Élevages (4)** | `site` « lvs » : poulailler/stabulation/porcherie/bergerie, bêtes animées, traite, tapis d'œufs, tonte, camion au quai | **3 à 3,5 (le meilleur)** | Bien plus riche que le dehors : dehors une seule grange + silo + animaux peints, **pas de camion** ; dedans long poulailler, salle des œufs, fourgon, tracteur, tank. Bovins : 2 granges rouges dehors, stabulation grise dedans. Porcs : proches (grange en brique + silo) | Dossier : l'intérieur sert de référence d'équipements ; refaire l'extérieur sur le même dossier (méthode alignée) |
| Ferme d'algues | `site` algae (bassins raceway) | 2 | Non capturée (aucun gisement valide dans la ville de test) | À capturer |
| Magasins s1–s3 | `retail` : rayons de cases multicolores, caisses, caddies | 2 | Dehors : grand cube bleu/gris vitré, camionnette. Dedans : 3 rayons en mosaïque criarde, aucun volume ressemblant à la façade | Coupe avec la façade et le parking |
| Méga-centre s4 | même scène que s3 | 2 | « Pas plus grand » que s3 | Plan agrandi |
| Magasins spécialisés (8) | `retail` + `RT_STYLE` (palette/mobilier) | 2 | Dehors : façades de marque (ex. boutique mode noire dorée). Dedans : gondoles recolorées | Cellule de façade commune avec le mall |
| Station-service, bornes de recharge | `off` (repli) : 2 guichets sur fond plat | **1** | Dehors : auvent jaune, pompes, bornes. Dedans : bureau sans rapport | Scène dédiée (auvent, pompes, boutique) |
| **Port de plaisance, chantier naval** | `off` (repli) : 3 à 9 guichets devant 6 fenêtres vides | **1** | Dehors : capitainerie, pontons, voiliers ; portique jaune, cale, soudure, grues. Dedans : **un bureau de guichets**, sans bateau | Scène dédiée en coupe (cale, portique, coques en cours) |
| Aéroport | image HD de l'aérogare (3D) + galerie de cartes de boutiques | 3,5 pour l'image, pas d'intérieur | Pas de hall | Hall en coupe, même méthode que le mall |
| Réseau, services publics | aucun | - | - | Rien |

## 3. Les écarts transversaux (du plus gros au plus petit)

1. **Pas de source commune.** Deux vues, deux inventaires : mur, silo, camion, nombre de halles diffèrent presque partout (exceptions : porcs, partiellement les usines).
2. **Mall : architecture contredite** (coque spirale ovale dehors, boîte rectangulaire dedans) et **détail** (cellules = rectangles plats sans vitrine, pas de matière : marbre, verre, métal, végétation).
3. **Trois types de bâtiments nautiques/auto à scène « guichets »** (marina, chantier naval, station-service, bornes) : Q1, aucun équipement visible.
4. **Matière et lumière** : aplats saturés (pelouse vert vif contre olive dehors ; bleu nuit uniforme) contre matières nommées et lumière chaude dehors ; résolution ≈ 800 px contre 700–1000 px par case.
5. **Échelle et variantes** : F1–F4, s3/s4 identiques entre tailles ; tous les métaux = même mine ; tous les magasins = mêmes gondoles.
6. **Véhicules** : dehors des camions précis (un seul cabine, sans logo), dedans autres modèles (voire aucun, ex. poulets dehors sans camion alors que le fourgon est dedans).
7. Les intérieurs de ferme sont **déjà** au niveau recherché par le patron ; ils doivent servir de modèle d'organisation (bêtes, matériel, bâtiments à l'échelle humaine), pas être refaits.

## 4. Plan proposé

### 4.1 Principe : un « dossier de conception » par bâtiment, deux vues
Un fichier `tools/factory_ai/conception/<type>.json` (ou `<famille>.json`) : liste d'équipements (nom, dimensions en mètres, position en cases, matière nommée, couleur du minerai, nombre de silos/quais/portiques/camions, modèle de véhicule), emprise, nombre d'étages. Il alimente :
- le **gabarit extérieur** (déjà : `scenes_pilote.py`, `gabarit_iso.py`, `contrat_jeu.json`) ;
- le **gabarit intérieur** « en coupe » : mêmes volumes, deux murs avant et le toit retirés (la même projection du jeu : pente 0,5, lumière haut-gauche, sol à z = 0) ;
- les **ancres d'animation** que le code lit (postes de travail, portes, files de caisses, cellules cliquables du mall) au lieu de les coder en dur.

### 4.2 Rendu : deux options, hybride recommandé
- **A (recommandée) : fond pré-rendu + animation en code.** Fond de coupe généré avec la même chaîne contrainte (gabarit → FLUX.2 klein 4B en édition → détourage → règles mesurées R1–R15 adaptées : pente, lumière, ancre, silhouette IoU) ; personnages, camions, convoyeurs, visiteurs restent des sprites animés par le code (les sprites cloud d'intérieur existent déjà : 92). On garde clics, alertes, files, 30 images/s ; seul le décor change. Le mall passe de 16 cellules dessinées à 16 calques/zones cliquables posés sur le fond.
- **B : rendus 3D procéduraux** (three.js `tools/sprites_procedural/lib3d.js`, déjà utilisé pour les sprites du Mac, ou `tools/factory_sprites/engine.py`) à partir du même dossier : plus déterministe et cohérent d'une vue à l'autre, moins « photo » que FLUX ; utile pour les bâtiments très paramétriques (usines F1–F4, entrepôts, centrales). Les deux options consomment le même dossier.
- Blender n'est pas installé sous Linux : ne pas compter dessus ici.

### 4.3 Ordre de priorité
1. **Mall** (demande explicite) : atrium elliptique à verrière et galerie courbe, vitrines des cellules avec matière, ciel du dôme ; dossier commun avec le sprite de coque (mêmes pavillons, même fontaine).
2. **Marina, chantier naval, station-service, bornes** : Q1, scènes dédiées (peu de volumes simples).
3. **Usines F1–F4** : rebrancher les sprites cloud (déjà faits), sol olive, silos/cheminée, vraie taille pour F3/F4.
4. **Banque, data center, R&D, siège/tours, entrepôt, fonderie, port** (services visibles, ~10 gabarits).
5. **Magasins** (s1–s4 + 8 spécialisés : 1 coque + variantes de mobilier) et **aéroport**.
6. **Centrales, mines/carrières (3 gabarits de fosse × teinte du minerai), cultures.**
7. **Élevages en dernier côté intérieur** (déjà bons) : aligner plutôt l'extérieur sur eux (méthode alignée, `fpig` pilote).

### 4.4 Estimation (CPU 4 cœurs, mesures de `METHODE_ALIGNEE.md` : 150–220 s par rendu 1024×640)
- Fond de coupe 1536×1024 (≈ 2,4× la surface) : **≈ 6–9 min par seed**, 2 seeds → **≈ 15 min/bâtiment** hors retouches.
- ≈ 50 images distinctes (mall 1–2, usines 4, services ~10, commerces ~12, nautique/auto 4, énergie 4, mines 3–6, cultures ~3, aéroport 1) → **≈ 12 à 15 h de CPU** pour un premier passage complet ; **lot prioritaire (mall + nautique + usines + banque) ≈ 3 h**.
- Gabarits et dossiers : 30–60 lignes de recette par type (comme pour les extérieurs) ≈ 1/2 journée par famille de 4 à 5 types ; branchement dans le jeu (`drawBld`, `drawSite`… charger un fond et des ancres) ≈ 2 à 3 jours de développement + tests `audit_interieurs.js` / `t60`.
- Sur GPU (cloud) le calcul tombe à quelques minutes au total ; le goulot devient la relecture visuelle.

### 4.5 Risques
- **Poids** : 50 fonds × 120–250 Ko = 6 à 12 Mo ; le build publiable a ≈ 100 Ko de marge. Il faut charger les fonds à la demande (fichiers séparés ou WebP basse qualité) ou retirer des assets inutilisés. Décision de l'équipe.
- **Interactivité** : un fond figé impose des zones cliquables/occlusions mesurées (cellules du mall, postes, files) ; les décalages de quelques pixels se voient. Mitigation : ancres issues du même dossier + test d'alignement.
- **Qualité FLUX** : défauts connus (une seule cabine, logos, objets minuscules, flanc de terre) : garder les contrôles de contenu et le rejet automatique.
- **Cohérence extérieur** : refaire un intérieur sans refaire l'extérieur sur le même dossier recrée l'écart ; les 70 sprites « diorama » restent à revoir (`ASSETS_A_REVOIR.md`).
- **Échelle économique** : le contrat dit 1 case = 10 m pour dessiner, le jeu 150 m pour l'économie ; le dossier doit rester en mètres de dessin.
- **Non-régression** : les intérieurs portent la gestion (usines plein écran, mall d'installation) : ne rien changer sans les tests `t60`, `t122`, `t139`.

## 5. Ce qui n'a pas été vérifié
- Ferme d'algues et mines rivales : non capturées. Aéroport : capturé mais sans hall. Rôle exact des 92 sprites cloud d'intérieur dans une usine : vu sur la planche `interieur_coherence_avant_apres.png`, non rebranché ici.
- Les notes de qualité sont un jugement visuel à partir des captures de `assets/_apercus_interieurs/`, pas une mesure.
