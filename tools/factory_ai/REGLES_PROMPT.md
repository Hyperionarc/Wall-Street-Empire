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
