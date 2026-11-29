# Journal du responsable Volumes de vente des magasins

Domaine : le VOLUME VENDU PAR JOUR de chaque format de magasin (petit marché, supermarché, hypermarché, méga-centre, spécialistes) découle mécaniquement de ce
qu'il est (surface, rayons et références, zone de chalandise, passage, accès en voiture, prix, qualité, marque, concurrence, disponibilité), sans plafond ni constante
posée à la main par type, et reste cohérent avec la réalité (supermarché ≈ 4 à 6 petits marchés, hypermarché ≈ 4 à 10 supermarchés, méga-centre au-dessus).
Branche : `volumes-magasins-fond` (depuis `ccr-d9ba3623-415kh0`, HEAD 8cf71dc). Les noms de fonctions et de constantes font foi (préfixe `vol`).

## Constat (Rémy)
« Hypermarché : ça doit vendre 4, 5, 10 fois plus qu'un supermarché […] le moteur devrait prendre en compte le volume et le trafic par rapport au magasin […]
que tu me dises qu'il n'y a que 54 baguettes, il y a un vrai bug. » Rustine posée juste avant : capacité de l'hypermarché 720 → 2 200 et drapeau `ret.dest`
(destination) qui changeait la formule du facteur d'emplacement. Mesure de départ (t111) : hypermarché à 21 cases du Mall 396 baguettes/j contre 238 pour le
supermarché à 6 cases : ×1,7 pour une capacité ×5,5.

## Diagnostic : la vraie cause
Mesuré avec le banc `tools/bench_magasins.js` et des sondes du moteur (boucle de vente de `step`, `pkShare`).
1. **La demande d'un magasin était sa propre capacité.** Le poids d'un magasin dans le partage de la demande d'un produit (`pkShare`) valait
   `capacité du rayon × attrait / Σ attrait des références en rayon` (`c._lcI × attr / c._sa`), et sa limite de vente valait la même chose. Le magasin vendait
   donc toujours exactement sa capacité (supermarché de t111 : 208,96 unités vendues pour 208,96 de capacité du rayon de base, goulot affiché « demande ») :
   le volume suivait le nombre posé à la main `ret.cap`, jamais la clientèle.
2. **Plus de références = moins de ventes pour chacune.** La capacité du rayon était DIVISÉE entre les références. Un supermarché vendait 1 029 baguettes/j avec le
   pain seul et 238 avec six produits (×4,3). Un hypermarché à douze références ne vendait que quelques dizaines de baguettes : c'est le « 54 baguettes » de Rémy.
   La même division existait côté achats (`netCaps` : capacité d'achat / nombre de références).
3. **Le lieu était compté deux fois, contre la grande surface.** L'indice de fréquentation (`c.ci`, 38 % = passage de la rue mesuré sur la SEULE case du coin)
   entrait dans le facteur de destination `df` et dans l'attrait `c.pw` ; l'éloignement de la ville (`retReach`) aussi (au carré). L'hypermarché, conseillé en
   périphérie, y perdait son passage deux fois : `df` 0,45 × `pw` 0,56 contre 0,84 × 1,23 pour le supermarché (× 0,25).
4. **Mélange et références figés.** Part du rayon de base 0,45 (hypermarché) contre 0,62, rayons 12 contre 8 : l'hypermarché n'était guère plus large qu'un
   supermarché ; le petit marché, lui, vendait 2,15 fois moins qu'un supermarché seulement (capacité 110 contre 400).
5. **Bugs de rationnement trouvés en route** (dans ma propre correction, corrigés) : quand un rayon sature, le premier produit de la liste prenait toute la capacité
   (poulet, dentifrice, chaussettes à zéro) ; le second tour du partage dépassait la part rationnée.

## Correction de fond (conçue en propre)
**Clientèle du magasin** (`volParts`, `volN0`, `volDraw`, constantes `VOL_*`, en tête de `applyScale` et après `retReach`). Principe emprunté aux études de
commerce (modèle gravitaire, missions d'achat) ; formules, valeurs et noms propres au jeu.
- Deux missions d'achat. Le **dépannage** (part `VOL_MU` = 35 % du panier d'un généraliste) se fait à pied : la surface compte peu (élasticité `VOL_AP` = 0,35) et
  c'est le **passage** de la rue qui amène les clients (moyenne de `trafficAt` sur TOUTE l'emprise, × éloignement de la ville pour qui vient à pied). Le **plein de
  courses** (65 %) se fait en voiture : la surface (rayons, références, caisses : élasticité `VOL_AS` = 1,2) et le **parking** (m² / (m² + `VOL_PARK`)) attirent, et
  la clientèle vient de la **zone de chalandise en voiture** (`volCatch` : habitants et emplois pondérés par exp(−distance / `VOL_RHO` = 25 cases), rapportés au
  meilleur point de la ville ; elle décroît d'elle-même hors de la ville).
- Clientèle nominale (unités de panier/j, emplacement et service de référence) :
  `N0 = VOL_K × [VOL_MU × (m²/2 500)^0,35 + (1 − VOL_MU) × (m²/2 500)^1,2 × parking(m²)/parking(2 500)]`, `VOL_K` = 600.
- Clientèle du jour : `V = N0 × agrandissements (capOf) × [part dépannage × (0,2 + 1,2 × passage) + part voiture × (0,2 + 1,2 × zone)] × notoriété (adF) × attrait (pw)`.
  Le lieu ne compte qu'une fois : `c.pw` utilise l'indice de fréquentation HORS emplacement (`custIndex(c).idxQ`) et ne multiplie plus par `retReach`.
- Surfaces de vente du barème (`VOL_M2`, `ret.m2`) : petit marché 300 m², supermarché 2 500, hypermarché 10 000, méga-centre 25 000 (galerie sur plusieurs niveaux).
  La part de clientèle venue en voiture (« destination ») en découle : 6 %, 65 %, 91 %, 96 %. Le drapeau `ret.dest` est supprimé.
- **Capacité dérivée** : `ret.cap = VOL_HEAD × N0` (`VOL_HEAD` = 2/3 : dimensionnée pour un emplacement ordinaire) : 71, 400, 2 424, 7 806 (avant : 110, 400, 2 200,
  8 800 posés à la main). Capacité du jour inchangée dans sa forme (`c._capNom` : effectif, service Vente, formation) ; ce qui est vendu = `min(V, capacité)`.
- **Spécialistes** : clientèle de leur catégorie, `N0 = SPEC_N0 (0,55) × capacité`, dont la part « zone » de leur famille vient en voiture ; le passage est réduit de
  `SPEC_PASS` (même règle qu'avant, appliquée au seul passage).
- **Partage de la demande produit par produit** (`pkShare`) : le poids d'un magasin pour un produit = sa clientèle du rayon avant la capacité (`c._lcD`) × la part du
  produit dans le panier des ménages (`Db / Ds`, `S._nd.Ds` ; pour un spécialiste de la famille : le panier de sa catégorie, `S._nd.DsF`). Une référence de plus ne
  divise plus les autres ; elle ajoute sa propre part. Les commerces de la ville, le Mall et les rivaux gardent leurs poids (`NPC_SL`, `RIV_W`) : la somme des parts
  fait toujours 100 % et les ventes d'un produit ne dépassent jamais la demande de la ville (budget fermé, clôture `ART_MAXSH` inchangée).
- **Rationnement** : quand les caisses saturent (demande adressée de la veille `c._dmdP` > 90 % de la capacité), chaque référence est servie au prorata de sa demande
  (pas de second tour au-delà) ; le reste de la capacité va aux marchandises de la ville (le « reste de l'assortiment »). Goulot affiché « capacité » quand la
  clientèle dépasse la capacité.
- Partage entre TES magasins : au prorata de leur clientèle du rayon (`c._lcD`), plus de `c._cap × adF × pw` (qui recomptait le service).
- Bouche-à-oreille (`c._cust`, notoriété organique) : compté en articles vendus (avant : unités de panier, que gonflait la capacité entière d'une seule référence).
- Aperçu de pose (`siteInfo` : « Clients estimés ») : clientèle prévue du format à cet endroit (`volDraw`) dans la limite de sa capacité. L'infobulle de l'emplacement
  (`custIndex`) dit : passage de la rue, zone de chalandise en voiture, part de clientèle de ce format qui vient en voiture.
- Coûts : entretien au prorata de la clientèle nominale (petit marché 50 → 43 $/j, hypermarché 1 150 → 1 450 $/j) ; méga-centre : capex, entretien et effectif
  × (N0 méga-centre / N0 hypermarché) = × 3,2 (avant × 4) → 14,2 M$. Capex de l'hypermarché inchangé (4,4 M$ = 6,3 supermarchés) : le porter à 6 M$ le rendait
  inaccessible au départ d'une partie (t102 : plus de trésorerie pour le poser) ; voir « Ce qui reste imparfait ».
- Aucune borne nouvelle ; aucun `rnd()` (tout est déterministe) ; aucun champ sauvegardé ajouté (`c._vol`, `c._V`, `c._lcD`, `c._dmdP` sont recalculés chaque jour) :
  `wse-city-v8` inchangée, anciennes sauvegardes intactes. Export de test : `WSE.vol` (draw, catch, parts, n0, M2, periDist, PERI_R, K).

## Mesures avant / après
Banc `tools/bench_magasins.js` : chaque format dans une partie neuve (graine 7001), au MÊME coin de carte (3 × 3 dégagé à côté du Mall), mêmes six produits de base
achetés au réseau (pain, œufs, poulet, lait, pâtes, yaourts), moyenne des jours 21 à 30.

| Format | Avant : articles/j | pain/j | CA $/j | Après : articles/j | pain/j | CA $/j | capacité avant → après |
|---|---|---|---|---|---|---|---|
| Petit marché (300 m²) | 599 | 114 | 1 860 | 316 | 94 | 875 | 110 → 71 |
| Supermarché (2 500 m²) | 1 284 | 224 | 3 950 | 1 247 | 442 | 3 300 | 400 → 400 |
| Hypermarché (10 000 m²) | 5 559 | 969 | 17 102 | 6 309 | 2 765 | 15 847 | 2 200 → 2 424 |
| Méga-centre (25 000 m²) | 22 035 | 3 882 | 65 670 | 20 219 | 8 800 | 50 909 | 8 800 → 7 806 |
| Rapports s2/s1 · s3/s2 · s4/s3 | 2,15 · 4,33 · 3,96 | | | **3,95 · 5,06 · 3,20** | | | |

Avant, l'hypermarché n'atteignait ce ×4,3 qu'à côté du Mall et grâce à la rustine (capacité ×5,5) ; dans t111 (hypermarché à 21 cases du Mall) il ne vendait
que 1,7 fois le supermarché. Après, dans la même configuration t111 : voir « Sorties des tests ». En périphérie (coin de la ville, à 12 cases ou plus du centre,
même coin pour tous) : 235, 1 224, 6 305, 20 338 articles/j (rapports 5,20 · 5,15 · 3,23) : le grand magasin garde sa clientèle venue en voiture.
Répartition du pain dans le supermarché : 442 baguettes, 201 boîtes d'œufs, 24 poulets, 312 L de lait (avant : 224, 213, 93, 540 : le partage suivait l'attrait,
pas le panier ; 93 poulets pour 224 baguettes ne correspondaient à aucun panier réel).
Spécialistes (même banc, six produits de leur famille) : pharmacie 127 → 108 articles/j, mode 22 → 18, maison 40 → 35, sport 70 → 60.

Rayons par défaut (marchandises de la ville, toute la gamme ; `BENCH_AUTO=1`), à côté du Mall : CA $/j avant → après : petit marché 1 485 → 1 268,
supermarché 7 737 → 10 265, hypermarché 125 632 → 161 765, méga-centre 312 223 → 304 538, pharmacie 6 052 → 5 220, mode 4 888 → 3 933, brico 4 642 → 3 862.
Le supermarché à rayons pleins atteint ≈ 3,7 M$/an (la cible du jeu : « un supermarché ≈ 3,8 M$ de CA/an ») ; la capacité y est le goulot (clientèle > caisses).

Rentabilité (banc, six produits de base) : petit marché EBITDA 34 %, retour sur capex 1,0 an ; supermarché 26 %, 2,2 ans ; hypermarché 20 %, 3,9 ans ;
méga-centre 19 %, 4,0 ans : l'hypermarché est un arbitrage (6,3 fois le capex, ≈ 5 fois le volume, marge plus faible, destination). Couverture de stock et BFR :
inchangés dans leur forme (stock visé = (délai + 4 j) × ventes potentielles) ; ils suivent maintenant les vraies ventes de chaque référence.

Configuration t111 (supermarché à 6 cases du Mall, hypermarché posé à 21 cases, mêmes six produits, deux magasins dans la même partie) :
supermarché 240 → 358 baguettes/j (CA 4 217 → 3 477 $/j, ses caisses saturent) ; hypermarché 410 → 2 765 baguettes/j, 2 270 → 6 303 articles/j
(rapport hypermarché / supermarché en articles : 1,7 → 5,4).

Castes (`tools/qa_ai/parcours_castes.js --days=180 --starts=moyenne`, valeur au jour 180, avant → après) : industriel 16,4 → 14,4 M$, promoteur 39,0 → 43,9,
banquier 38,5 → 42,5, négociant 30,4 → 36,6, agriculteur 25,3 → 23,1, innovateur 45,2 → 50,2 ; 0 violation d'invariant ni erreur ; t110 24/24.

## Sorties des tests (lancés un par un)
t01 7/7, t05 6/6, t44 45/45, t58 28/28, t96 19/19, t97 12/12, t98 30/30, t102 35/35, t110 24/24, t111 32/32, t113 12/12, t123 22/22, t53 26/26, t122 20/20 ;
t52 20/20, t129 14/14, t120 20/20 ; t02 38/39 (petit marché, déjà en échec avant) ; t112 9/10 (déjà en échec avant). t111 durci : supermarché 300-2 000 baguettes ; hypermarché placé par t111 1 500-6 000 baguettes et ≥ 3 fois
le supermarché ; CA du supermarché 3 300-5 200 $/j ; budget fermé par produit ; à conditions identiques (même 3 × 3, partie neuve) : s2/s1 3,5-7, s3/s2 4-10
(articles et baguettes), s4/s3 1,8-5 ; capacité croissante avec la surface ; part destination croissante ; la part de la demande de pain captée ne dépend pas du
nombre de références (pain seul / parmi six : 0,8-1,25, à la notoriété près) ; 0 erreur, aucun NaN.
`t102` : scénarios des goulots adaptés (rayons pleins, promotions), noté dans `docs/journal/chaine_commerce.md`.

## Emprunté comme principe / conçu en propre
Emprunté (principe, études de commerce) : attraction d'un magasin croissante avec sa surface et décroissante avec la distance (modèle gravitaire), missions d'achat
(dépannage, plein de courses), le parking fait la destination. Conçu en propre : les deux missions et leurs élasticités, l'indice de zone de chalandise par blocs de
3 × 3 cases, la capacité dérivée de la clientèle nominale, le partage produit par produit au prorata du panier des ménages avec le panier de catégorie des
spécialistes, le rationnement au prorata, le banc de mesure à emplacement identique.

## Ce qui reste imparfait
- Les **marchandises de la ville** (`g_basic`, `g_std`, `g_lux`) gardent leur ancien circuit : leur demande est toute la classe de la ville, sans partage avec les
  commerces de la ville ; seul le rayon et la clientèle les bornent. À rayons pleins, un hypermarché vend ainsi ≈ 30 % du luxe de la ville et rapporte
  160 k$/j (retour sur capex 0,1 an, déjà 0,2 an avant) : l'arbitrage n'existe qu'avec des produits réels. Remède proposé au responsable Économie : partager aussi
  les marchandises de la ville au prorata de la clientèle (comme `pkShare`) et unifier les deux paniers (le panier « base » de `hhDemand` vaut ≈ 65 k$/j quand les
  26 articles courants en valent ≈ 966 k$/j).
- Le partage avec les commerces de la ville et les rivaux reste agrégé (`NPC_SL`, `RIV_W`) : ils n'ont pas de surface ni d'emplacement ; les commerces de quartier
  ouvrables (`bsh*`) ont leur propre zone de chalandise (`BSH_R`), pas la clientèle `volDraw`. Mêmes règles pour le joueur seulement.
- `t02` : petit marché EBITDA −4,5 % (−0,5 % avant, déjà en échec) dans un banc de ville clairsemée où il vend 25 % de sa capacité : un commerce de dépannage
  vit du passage ; à côté du Mall il fait 34 %.
- `t112` (retour au prix standard) échoue comme avant (39,6 % contre 60,2 % ; 40,2 % contre 60,5 % avant) : hors de ce domaine.
- Rayons : 12 emplacements pour l'hypermarché comme pour le méga-centre (la grille de la fiche) : la largeur de gamme réelle (dizaines de milliers de références)
  est portée par la surface dans `volN0` et par les marchandises de la ville, pas par le nombre d'emplacements.
- Quand les caisses saturent, la référence ajoutée prend sa part de capacité aux autres (rationnement physique) ; le premier jour d'un magasin, le rationnement n'a
  pas encore la demande de la veille.
