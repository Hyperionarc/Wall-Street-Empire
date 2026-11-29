# Agriculture visible : saisons, machines, semis et moisson au bon moment

Responsable : agriculture visible. Demande de Rémy (mot pour mot dans la commande) : trop de bonhommes, pas assez de machines ; un champ qui change de forme selon la
saison (vierge, labouré, semé, levée, mûr, chaume) ; semis et récolte automatiques selon la saison, avec un meilleur rendement quand on sème et récolte au bon moment ;
les beaux champs de blé « type Age of Empires haut de gamme » ont disparu.

## Ce qui avait régressé, et pourquoi

- Les sprites HD des cultures 3×3 (`assets/factory_hd/fwheat.png`, `fcorn`, `frapeseed`… : le grand champ doré de la refonte réaliste 7c83d74, restauré en passe 85,
  90b8e37) **n'ont jamais été perdus** : ils sont toujours embarqués. Mais depuis la passe 59 (« fermes vivantes », f7464ec), `farmFx` **les recouvrait** : `fxField`
  remplissait la zone du champ d'un aplat (`#b88f38` pour le blé) puis dessinait des milliers de tiges en traits (`quadraticCurveTo`) et d'épis en bâtonnets jaunes,
  `fxRows` des tiges de maïs et de canne. À l'écran, on voyait des bâtonnets façon jouet à la place du champ rendu en 3D. C'est ce que Rémy a perçu comme « redégradé au niveau 0 ».
- Les cases annexées (passe 87) étaient une mosaïque de sprites d'une case (`champ_ble_mur`, rayé, plus pâle que le corps de ferme).
- La fenêtre intérieure d'une culture était faite de cubes (`cbox`) : grange en boîtes, moissonneuse en boîtes jaunes qui tournait en boucle et faisait repousser le blé
  coupé au bout de 14 s, ouvriers qui portaient des caisses de blé au tracteur.
- Le panneau de la ferme disait « dates imposées par la culture et la saison, elles ne se règlent pas ».

## Ce qui a été fait

### 1. Moteur (étape 1, f664221)
- Calendrier agronomique par culture `AGC` (année de 360 jours ; jour optimal = milieu du mois du calendrier `FCROPS` du Guide) : blé d'hiver (semis mi-septembre,
  moisson mi-juin), maïs (avril → octobre), coton, colza (semis septembre, floraison avril-mai, moisson juillet), canne ; vigne et hévéa pérennes (repos d'hiver, récolte).
- `agStageAt` : prairie d'interculture → labour (24 j avant le semis) → semis (10 j) → levée (28 j) → croissance → (floraison du colza) → maturation → moisson (12 j) → chaume (24 j).
- La production quotidienne garde le modèle du lot 4b (`seasonMult`, même production annuelle, livrée chaque jour) : rien n'est réinventé.
- **Automatique par défaut** : facteur de rendement **1 exactement** et aucun champ sauvegardé. Les parties existantes, les rivaux et les parcelles ne changent pas.
- **Manuel** (fiche de la ferme, bloc « Saison ») : « Semer maintenant » et « Moissonner maintenant ». Le rendement d'une campagne dépend de l'écart au jour optimal
  **de l'année** (météo de l'année : ±8 jours autour du calendrier moyen, tirage `hash` déterministe) : 105 % au jour près, pénalité gaussienne progressive
  (semis : −3 % à une semaine, −26 % à un mois de retard ; moisson avant maturité plus sévère qu'en retard). La récolte vendue jusqu'à la moisson suivante est celle de la
  dernière campagne. Filet de sécurité : sans décision, le chef de culture sème 30 j et moissonne 21 j après l'optimum (≈ 66 % : jamais un tout-ou-rien, jamais zéro).
  Garde-fou instrumenté `bnd('ag.k', …)`. Aucun prix administré, biens de première nécessité et élasticités inchangés.
- Sauvegarde `wse-city-v8` : champ facultatif `ag` dans les extras de la cellule (absent = automatique) ; anciennes sauvegardes intactes.

### 2. Carte (étapes 2 et 4)
- Le champ HD d'origine redevient visible (plus aucune tige dessinée par-dessus). Selon la phase : sols nus en textures générées au chargement (prairie, labour en
  sillons éclairés, semis hersé, plantules en rangs, chaume avec andains ; bruit `hash`, 256 px par case, aucun octet embarqué), posées en perspective isométrique exacte
  sur tout le bloc de culture (dessus relevé de la hauteur des épis) ; culture debout = sprite HD ou sa variante recolorée (vert de croissance, colza mûr, maïs sec)
  fondue selon l'avancement ; grange et silo redessinés par-dessus (découpe automatique du bâti dans le sprite).
- Cases annexées et parcelles de terres agricoles (y compris celles des producteurs locaux) : même cycle, textures continues (plus de mosaïque).
- Machines 3D (`tools/sprites_procedural/machines.js`, `render_machines.js`, atlas `assets/phase2_hd/machines_atlas.png`, 24 vues, ~90 Ko en WebP) : tracteur et charrue
  réversible au labour, tracteur et semoir au semis, pulvérisateur à deux dates de la croissance, moissonneuse-batteuse avec sa benne sur le côté déjà moissonné.
  Passes aller-retour (sens SE puis NW), la surface travaillée suit la machine ; une machine par bande (jusqu'à 4 sur les grandes fermes). Position = date du jeu
  (fraction du jour comprise) : en pause, les machines s'arrêtent.
- Vent : deux bandes de lumière douce traversent la culture debout (plus de bâtonnets).
- Plus de fermier au seau planté dans le blé ; vendangeurs seulement pendant la vendange.

### 3. Fenêtre intérieure (étape 3)
- Sol du champ selon la phase (mêmes textures), rangs de plants redessinés selon la croissance et la teinte (blé en touffes d'épis, colza en fleurs puis siliques,
  maïs avec panicules et épis, coton, canne).
- Labour : tracteur + charrue, sillons derrière, poussière, mouettes. Semis : tracteur + semoir, 4 semeurs à la volée sur les rangs pas encore semés (Age of Empires).
  Moisson : la moissonneuse coupe réellement les rangs (le canvas du rang est rogné derrière la coupe, le chaume apparaît), la benne la suit sur les rangs déjà coupés et
  reçoit le grain, demi-tour en bout de rang, jamais de marche arrière ; camion 3D au quai. Chaume : balles de paille. Hors semis : une seule personne (l'exploitant fait le tour).
- Grange et silo HD (découpés du sprite de la carte) au lieu des boîtes.
- Fermes rivales : même scène, en lecture seule (aucune donnée propre au joueur requise).

## Captures
`tools/capture_saisons.js <dossier> blé maïs colza --int [--size=36]` (dpr 2). Planches : `captures/agri_*.jpg`.

## Tests
- `tools/tests/t133_agriculture_saisons.js` : calendrier par culture, automatique = 1 exactement, rendement progressif, passage en manuel sans saut, moisson et semis
  manuels, filet de sécurité, sauvegarde, fiche, couleurs mesurées sur la carte, machines et effectifs dans la fenêtre intérieure.
- t86 et t88 : libellé du panneau mis à jour (« calendrier de la culture » au lieu de « dates imposées »). t59 : `farmProbe` lit `drawImage` à 9 arguments.

## Poids et tests réels
- Version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64`) : 16 525 116 octets (avant : 16 374 263 ; +151 Ko : atlas des machines et code), sous 16 777 216.
- t01 t05 t44 t86 t99 t130 t132 t133 : 0 FAIL. t131 : 1 FAIL intermittent (rechargement), PASS à la relance. t89_fermes_obstacles et t71 : même FAIL sur la base (préexistants). t59 : seul FAIL préexistant (porkmeat).

## Limites
- La production reste lissée sur l'année (modèle du lot 4b) : la moisson visible ne déclenche pas un pic de stock ; le facteur manuel s'applique à la campagne vendue.
- Le corps de ferme HD a un relief (épis hauts) que les textures des cases annexées n'ont pas : en été, le bloc 3×3 paraît plus haut que les champs annexés.
- Vigne et hévéa : saisons par recoloration de la vigne (hiver, automne), scène intérieure inchangée (vendangeurs).
- Maïs mûr : teinte sèche obtenue par recoloration du sprite vert (pas de rendu dédié).
