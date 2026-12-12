# Règles de prompt du producteur cloud (FLUX.2 klein 4B, moteur diffusers)

Appliquées automatiquement par `regles_prompt.py` (`prompt(sujet, genre)`) pour le manifeste cloud ; mises à jour après chaque planche.
Principe : un sujet = une phrase concrète (matières nommées, petits éléments crédibles), puis la queue de genre + le style. 768 px, 4 pas, seeds 42, 143, 244.

## Ce qui marche
- Nommer les matières et les petits éléments : « red brick, corrugated grey roof, skylights, pipes, ladders, pallets ». Le rendu gagne en détail sans coût.
- « highly detailed realistic 3D game render in the style of a modern isometric real-time strategy game … warm afternoon sunlight from the upper left ».
- Véhicules : axe haut-gauche -> bas-droite, cabine en bas à droite (6 sur 6 obtenus avec la phrase du genre `vehicule`).
- Objets seuls : « single isolated object, no floor, no base slab » : détourage propre. Avec une dalle claire (« thin square light concrete base slab »), BiRefNet la découpe
  de façon irrégulière et peut perdre un petit objet posé dessus (camionnette de l'entrepôt, poste CAO).
- Tuiles de terrain (gisements, mines, carrières) : « single square diorama ground tile seen as a diamond … crisp edges, visible thickness » ; la dalle brune/sombre se détoure bien.
- 3 seeds pour les sujets complexes, choix automatique par `--choix-auto` (détail, cadrage, pas de plein cadre, détourage en un seul morceau).

## Ce qui ne marche pas / pièges
- Un mot ambigu donne un autre objet : « bac » -> seau ; écrire « square steel box container with four straight vertical riveted walls, not a bucket ».
- Objets mal posés : la charge d'un chariot finissait dans l'habitacle. Toujours dire OÙ : « the big bag on a pallet on the raised forks in front of the mast, the cab contains only the driver ».
  Personnage : préciser sa place (assis au poste de conduite sous le toit de protection), vêtement (casque jaune, gilet orange) et ce qui est vide.
- L'angle dérive (pente 0,33 à 0,75) : le texte ne le corrige pas ; accepter ou refaire avec une autre seed.
- Pas de texte ni de logo lisibles : les écrans et calandres restent en micro-texte, invisible à l'échelle du jeu.
- Échelle : sans indication, un bâtiment industriel sort trop petit. Écrire « realistic industrial scale » et comparer à un camion ; pour une scierie, des piles de grumes de dix mètres.
- Plusieurs sujets dans un prompt : le modèle en oublie un ; décrire d'abord le sujet principal, les accessoires ensuite (un chargeur, une grue).
- Sprites sans dalle qui perdent leurs pieds : ajouter « the legs stand directly on the plain background ».

## Journal des règles (une ligne par défaut constaté)
- 2026-12-11 · seau au lieu d'un bac ; dalle claire découpée en morceaux ; chariot : charge dans l'habitacle ; scierie du Mac = abri minuscule (échelle).
- 2026-12-11 · scierie : le sol de sable demandé est découpé (le parc flotte) ; objets sans sol = propre. Sprites sans 'dalle' : accepté pour les grands parcs.
- 2026-12-11 · batch p1/p2a (19 sprites, 0 raté) : la tuile de terrain marche (gisements, derrick, pompe) mais BiRefNet perd la dalle quand elle est claire ou de la même teinte que l'objet (puits_gaz, gisement_nickel_chrome) :
  imposer « dark brown soil tile with a thick grey edge » ; sel/potasse : bord de dalle effiloché à gauche (accepté). Vitesse mesurée : 48 à 90 s par image selon la charge de l'hôte.

## Defaut p2b (2026-12-11, planche mines)
- Dalle perdue (mine_charbon fragmente, mine_potasse, mine_sel, mine_zinc sans tuile) : quand le sol est clair/gris ou que les structures sont grandes, BiRefNet coupe la dalle. Regle : "dark brown earth tile, thick side cross-section, buildings small and compact on top, ground fully covered with dark brown soil" (variantes tour 1 dans prompts_cloud.json).
- Tuiles reussies : sol colore saturé (rouge bauxite, vert, sable) avec flanc brun epais.

## Defaut p2c (planche carrieres + bacs)
- Bacs : bons (caisse acier, contenu colore). Cailloux epars au pied sur bac_argile, bac_chrome, bac_phosphate : ajouter "no loose pieces outside the box" si reprise.
- concasseur_recyclage : detourage en morceaux (68 %), a refaire avec un sujet compact (un seul batiment-concasseur, convoyeur court, dalle brune epaisse).

## Lot p5 (annexes de fermes, echelle commune) - regles de depart, a confirmer sur planche
- Probleme : les `bat_ferme_*` de factory_hd etaient toutes reduites a 1 case de 137 px de large, quelle que soit leur taille source (echelle reelle 0,21 a 0,36) : personnages et objets peints a la mauvaise taille.
- Cible : losange de 512 px = 1 case de 10 m, ~33 px source par metre (ouvrier 1,75 m = 58 px, toit de 5 m = 165 px, balle de foin ~14 px). Canevas 512 de large pour tous, sans `ref`.
  `contenu_px` = largeur projetee de l'emprise L x l en iso 2:1 = (L + l) x 25,6 px (poulailler 10x4 -> 360, poulets 8x5 -> 332, hangar 12x7 -> 480...). `echelle_px_par_m` = 33.
- Genre `ferme` (regles_prompt.py) : un seul batiment compact, no ground / no floor / no base slab, ni tracteur ni bete (le jeu les dessine en code), emprise dans un losange 2:1.
- Echelle dans le prompt : dimensions en metres (« about 10 metres long and 4 metres wide », « ridge 3.5 metres high ») + un ouvrier de 1,75 m dont le corps vaut un tiers (toit de 5 m), deux cinquiemes (4-4,5 m) ou la moitie (3,5 m) de la hauteur sol-faitage, porte juste plus haute que lui.
- Poulailler (10x4) et poulets (8x5) : meme classe d'echelle, le second pas plus gros que le premier. Pas de foin chez les poulets.
- A verifier sur planche : taille relative de l'ouvrier (58 px attendus), ouvrier absent ou trop grand, dalle de sol apparue, bete peinte. Reprise : `--seul NOM --tour 1 --forcer`.

## Lot r1 (reprises, 2026-12-12) : 23 sprites, 2 tours, ~67 s par rendu 768 (81 min pour 69 rendus)
Prompts des reprises : `REPRISES` dans `build_manifest_cloud.py` (écrit `prompts_cloud.json`, tour 1 et tour 2) ; réglages de taille dans `REGLAGES` (`facteur_largeur`, `gen_w`/`gen_h`). Nouveau genre `haut` (objet très haut sur petit socle en losange).
Lancer : `batch.py --moteur diffusers --manifeste cloud --seul A --seul B … --tour 1 --choix-auto 3 --forcer` (un seul processus, modèle chargé une fois).
- **Dalle perdue : réglé** (puits_gaz, nickel_chrome, mine_charbon/potasse/sel/zinc : 6 sur 6 avec dalle) en écrivant la dalle dans le sujet : « single solid square diorama ground tile seen as a diamond, dark brown earth with a thick grey stone edge, thick visible side cross-section, the whole flat top surface covered with <couleur saturée> » + « everything small and compact, fully inside the diamond ». Couleurs qui marchent : jaune ocre, vert émeraude, noir charbon, rose/orange potasse, blanc sel, bleu-gris. Une mine sans dalle (chevalement + convoyeur seuls) est découpée en morceaux : toujours donner un sol coloré.
- **Pas de bête** : ne pas nommer l'animal dans la description (« empty pasture », « empty muddy pens », « feeding trough ») et finir par « no animals of any kind, no people ». 4 parcelles sur 4 sans animal au premier tour.
- **Pylône** (échec « coupé par le bord » avant) : un seul pylône, « entire pylon fully visible with empty space all around », pas de fils, pieds sur le fond, et **toile de génération verticale** (`gen_w` 576 × `gen_h` 768) : réussi du premier coup. Même astuce pour l'éolienne.
- **Éolienne** : genre `haut` + « very large … very tall slender tubular tower … compact little base » : mât haut, socle compact. Toile verticale.
- **Plus grand** : l'échelle du sprite = largeur de la zone peinte de l'original ; pour agrandir, `facteur_largeur` (centrale_charbon 1,3 ; grue_portique 1,7 ; chantier_portique 1,6), plafonné à la largeur du canevas (`cadre()`). Décrire aussi le contexte (grue : quai en béton, conteneurs empilés, bord d'eau ; chantier : coque, plaques d'acier) donne un objet plus grand et plus lisible que la grue seule.
- **Bâtiment unique** (banque) : « one single … building, no vehicles, no dark objects, no other buildings, nothing else on the tile » supprime l'objet sombre (le fourgon).
- **Personnage** : « exactly one single worker, nobody else in the whole image » : un seul ouvrier. Un sujet simple (« a plain table with one roll of fabric and one pair of scissors, nothing else ») donne un objet net (table de coupe).
- **Bacs** : « all the material stays inside the box, no loose pieces outside the box, the ground around is perfectly clean » + retirer « a few pieces spilled at the foot » du sujet : plus de cailloux épars.
- **Concasseur** (détourage en morceaux avant) : tour 1 (compact, sans dalle forcée) = pièces séparées (trémie, chargeuse, tas flottants) ; tour 2 réussi en supprimant la chargeuse et en posant « one single mobile crusher machine … a thick slab of dark brown earth with a thick grey edge beneath it » : machine + tas sur une dalle brune épaisse. Règle : un seul engin + une dalle brune, jamais plusieurs objets séparés.
- **Tour 2 inutile/pire** : centrale_nucleaire (tour 2 = une seule tour, tour 1 gardé : deux tours + bâtiment à dôme) ; puits_gaz (tour 2 gardé, sol orange, objets toujours petits sur la dalle : l'échelle de la dalle suit la largeur de l'original). Les structures minuscules sur une grande dalle restent un défaut non réglé (demander « large » + « tall flare stack » en tour 3 si besoin).
- Poids : fcattle et fsheep dépassent 150 Ko (160 Ko), comme d'autres tuiles de ferme ; à signaler.
- Rappel : le score automatique choisit bien (aucun raté sur 23), mais seul un coup d'œil sur la planche voit une pièce séparée du reste.

## Lot i1 + f2 (2026-12-12) : intérieur cohérent avec l'extérieur, fermes grande échelle, bêtes isolées
Génération : `batch.py --moteur diffusers --manifeste cloud --lot i1a|i1b|i1c|i1d|i1a2|f2b`, 3 seeds, `--choix-auto 3`. Aperçu avant/après hors prod : `apercu_interieur.py`. Détails d'intégration : `INTEGRATION_CLOUD.md`.
- **Planche de 4 poses en une image** (ouvriers) : « a horizontal row of exactly four separate full-body figures of the very same worker … » sur 1024×448 : même personne sur les 4 vignettes (la découpe silhouette par silhouette donne des vignettes 128×200, pieds à y=163, ancre (48,155)). Marche à ~12 sur 12 ; refuser si ≠ 4 silhouettes. Poste assis : « the desk is part of the figure, nothing else » ; un objet tenu reste dans la même composante.
- **Sols** : « flat top-down seamless texture » 512 px (genre `sol`), puis raccord par fondu de bords et déformation en losange 256×128 (ancre pointe basse) : 6 sur 6, ~25 s. Pas de relief ni de bord. Herbe : cibler l'olive terne de l'extérieur (124,147,60) et non le vert saturé.
- **Convoyeurs** : la direction d'axe écrite dans le prompt est respectée ~2 seeds sur 3 (le choix auto se trompe parfois d'orientation : vérifier). Coins en « V / < » : OK ; coin dont le sommet est en haut ou à droite : échec systématique -> retourner (miroir) un brut réussi d'un coin voisin et re-finaliser avec `--retenir nom=graine` (brut `travail/brut/nom__9042.png`). Dernier recours : prompt « roof ridge / letter A ».
- **Murs, portes** : « section of factory perimeter wall 4 m long 2.4 m high, concrete block plinth, ribbed light grey steel cladding, strip of blue tinted glazing » : bon sur 8 sur 8.
- **Personnages d'intérieur** : l'ombre doit être courte et douce (`ombre_auto(..., court=True)`) sinon coupée net au bord de la vignette ; `regen_ombres.py` recalcule.
- **Fermes grande échelle** : toile de génération 1024 (`gen_w/gen_h` dans `REGLAGES`), chaîne ELEV1 (« very large … filling the whole frame, long … houses, silos, a truck, a fenced empty yard, troughs … no animals of any kind ») : plan plein cadre, sol libre pour les bêtes. Le modèle fusionne parfois 3 bâtiments parallèles en un seul ; quelques moutons peints s'échappent malgré « no animals » (tour 2 à comparer).
- **Bêtes isolées** (genre `planche_animal`) : une rangée de 4 vues de la même bête sur fond uni -> `<nom>_1..4.png` à échelle commune (`larg_px`), ancre aux pieds, ombre ; excellent (6 espèces / 6). Mille poules peintes dans un seul sprite sont impossibles : parcelle vide + bêtes posées par code (`demo_troupeau.py`).
- **Garder la meilleure version** : `batch.py` sauvegarde l'ancien sprite dans `travail/prev/<sortie>/` avant écrasement ; revenir avec `--retenir nom=graine`.
- Poids : les tuiles de ferme 1024 px dépassent 150 Ko (151 à 163 Ko), à signaler.
