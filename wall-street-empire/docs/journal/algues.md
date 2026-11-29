# Journal : Ferme d'algues high-tech (bioraffinerie)

Demande de Rémy : une ferme « offerte à la R&D », à base d'ALGUES, qui récolte toute l'année une biomasse très bon marché et en tire du pétrole, du plastique et des matières premières pour les médicaments ; rendement CONSTANT ; avantage aux fermiers, aucune caste interdite. Capitalism Lab (« Chemical Materials ») n'est qu'une inspiration.

## Conception (modèle propre)

- **Pas de nouveau bien « matières chimiques » :** le jeu a déjà `chem` (Produits chimiques), intrant des principes actifs (`api` → pharmacie), des cosmétiques, détergents, peintures, mousses, lubrifiants ; et `plastic`, intrant des cartes électroniques, écrans, batteries, textiles techniques (synthétiques). La ferme d'algues sort ces **biens existants** : elle se branche sur les chaînes sans toucher une seule recette (les usines et les sauvegardes existantes tournent comme avant ; l'algue est une source **additionnelle**, un substitut, jamais un prérequis).
- **Un seul bien nouveau : `algae` (Biomasse d'algues, 2,5 $)**, tourteau après extraction ou biomasse séchée : aliment, engrais, aquaculture (demande locale `LOCAL_D.algae`, élasticité 1,2 ; aucun bien de première nécessité ni élasticité existante modifiés).
- **Bioraffinerie intégrée :** la biomasse humide pourrit en quelques heures, elle est séchée et raffinée sur le site. Valorisation `c.am` (fiche, clic) : Automatique (par défaut : la plus rentable au cours du jour), Biomasse séchée, Bio-pétrole, Bioplastique, Chimie et pharma.

| Valorisation | Par u de biomasse sèche | Raffinage ($/u) | Base physique |
|---|---|---|---|
| Biomasse séchée | 1 algae | 0,1 | séchage, pressage |
| Bio-pétrole | 0,42 pétrole + 0,45 tourteau | 1,6 | liquéfaction hydrothermale (~40 % de la masse sèche en huile brute) |
| Bioplastique | 0,85 plastique + 0,45 tourteau | 1,7 | glucides et protéines → PHA, mélanges |
| Chimie et pharma | 0,62 produits chimiques + 0,40 tourteau ; avec « Biomolécules marines » : 0,55 + 0,045 principes actifs | 1,6 / 2,0 | solvants, glycérol, acides gras ; pigments, oméga-3, polysaccharides |

Composition type : lipides ≈ 30 %, glucides ≈ 25 %, protéines ≈ 35 %. Unités du jeu (le plastique du jeu est « léger » : 1 u de pétrole donne 3 u de plastique).

- **Coûts :** capex 11 M$ (3×3, ≈ 5 fois une ferme de blé : high-tech), 16 emplois (mécanisé), entretien 2,8 $ par u de capacité (pompes, éclairage, injection de CO₂), nutriments 0,03 u d'engrais par u (ton stock, sinon acheté) + 0,35 $/u de CO₂ et micronutriments : **coût marginal ≈ 0,8 $/u**.
- **Eau :** pompage d'eau de mer sur la côte ; à l'intérieur, forage et conduite : entretien jusqu'à +30 % (`algWaterK`). Construction libre, aucune interdiction ; desserte et défrichement payés comme partout (dalle sur forêt ou terre agricole : défrichée ; gisement minier : réservé aux mines, comme tout bâtiment).
- **Constant :** pas de saison, de sol, de sécheresse (`algStep`, appelé par l'extraction à la place du calcul d'un gisement). Le moteur des saisons agricoles et la scène des cultures ne sont pas touchés.
- **R&D :** « Biotechnologie des microalgues » (ère II, 60 000 $, 18 j) débloque le bâtiment (`TYPES.falgae.tech`) ; « Biomolécules marines » (ère III, 110 000 $, 26 j) ajoute les principes actifs et **accélère le développement des médicaments de 6 % par ferme en chimie et pharma (au plus +18 %)** (`algPhK`, dans les trois calculs d'avancement pharma). Mesuré dans t134 : avancement 1,060 contre 1,000 par jour.
- **Castes :** toutes construisent ; exploitant agricole : −25 % (`CASTES.agriculteur.cost.falgae`) et récolte +10 % (`fx.algae`). Textes de caste mis à jour.
- **Rivaux :** un rival agriculteur (une décision sur quatre) ou innovateur ouvre une ferme d'algues quand la technique s'est diffusée (jour 240, ou dès que tu l'as recherchée), au plus deux par rival, site au plus près de la côte (`rvaPlace`, départage par `hash()` ; le tirage `rnd()` de la culture est gardé pour ne pas décaler le flux). Journée `rvaDay` : valorisation la plus rentable au cours, principes actifs après diffusion (jour 480). Visible, ouvrable en lecture seule (scène et fiche « Bassins et photobioréacteurs »), sauvegardée dans `rvb`, et fournisseur « Bioraffinerie d'algues de X » du pétrole, plastique, produits chimiques, principes actifs et de la biomasse.
- **Sauvegarde `wse-city-v8` :** champ facultatif `am` (valorisation) dans les extras de cellule ; `rvb` accepte `falgae`. Anciennes sauvegardes : rien à migrer.

## Équilibre (banc `tools/bench_algues.js`, 30 jours après 20 de chauffe, macro figée, ferme sur la côte, puits de pétrole témoin)

| Caste | Valorisation | CA $/j | EBITDA | Retour sur capex |
|---|---|---|---|---|
| industriel / innovateur | automatique (bioplastique) | 36 500 | 31 % | 2,7 ans |
| industriel | bio-pétrole | 29 600 | 20 % | 5,2 ans |
| industriel | chimie | 32 100 | 25 % | 3,8 ans |
| industriel | chimie et pharma (Biomolécules) | 38 600 | 33 % | 2,4 ans |
| agriculteur | automatique | 40 000 | 34 % | 1,7 an (capex 8,25 M$) |
| agriculteur | chimie et pharma | 42 400 | 36 % | 1,5 an |
| puits de pétrole témoin | — | 28 000–32 000 | 20–30 % | 1,5–2,6 ans |

Lecture : pertinente (comparable à un puits, sans gisement qui s'épuise ni saison) mais pas dominante ; le bio-pétrole d'algues n'est rentable que si le pétrole est cher (comme dans la réalité) ; la biomasse brute seule perd de l'argent (le mode automatique l'évite). L'avantage du fermier est mesurable (retour 1,7 an contre 2,7).

## Visuels

- Carte : `assets/phase2_hd/ferme_algues.png`, 3D procédurale (`tools/sprites_procedural/batiments.js`, `ferme_algues`) : deux bassins raceway à roue à aubes, champ de photobioréacteurs en tubes de verre éclairés, hall technique en bardage gris (bandeau vitré, porte de quai, ventilation, cheminée du sécheur), cuves inox, réservoir de CO₂, conduites. Aucun texte. Palette sobre (STYLE_BATIMENTS) ; seul accent : le vert des cultures.
- Scène intérieure (`siteKind` `'algae'`, `algMk` / `algUpd` / `algDraw`, branches séparées de celle des cultures) : courant visible dans les bassins, roues à aubes qui tournent, vague lumineuse dans les tubes (intensité selon l'activité), écrémeuses qui balaient, filtre-tambour qui tourne, pâte d'algues sur le tapis, sacs de biomasse séchée, cuves à jauge qui monte avec la production, camion ; deux ou trois techniciens seulement. Légende : biomasse, valorisation, produits du jour.
- Guide : photo de studio procédurale `assets/guide_hd/algae.jpg` (`tools/sprites_procedural/render_guide_algues.js` : coupelle de paillettes séchées, erlenmeyer de culture) ; fiche « Aquaculture high-tech › Microalgues » dans le Guide de l'agriculteur ; note « Source additionnelle » sur les pages pétrole, plastique, produits chimiques et principes actifs du Guide du fabricant.

## Reste imparfait

- La biomasse n'est pas achetable pour être raffinée ailleurs : la bioraffinerie est intégrée à la ferme (choix assumé : la biomasse humide ne voyage pas). On achète les produits (pétrole, plastique, chimie) d'une ferme rivale.
- Les rivaux n'ont pas d'arbre technologique : l'adoption suit un jour de diffusion fixe (ou ta propre recherche).
- La qualité des produits d'une ferme rivale est fixe (70).
- L'énergie des photobioréacteurs est comptée dans l'entretien, pas tirée du réseau électrique.
- Pas de nouveau produit fini « à base de plantes » (poids de la version publiable) : l'effet biomédical passe par les principes actifs et l'accélération des médicaments existants.
