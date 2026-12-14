# Règles de prompt du producteur cloud (FLUX.2 klein 4B, moteur diffusers)

**Réécrit le 2026-12-13 (directive du patron : « écris les règles de manière vérifiée »).** Une règle n'est présentée comme vraie que si un script la mesure.
Statuts : **VÉRIFIÉE** (énoncé + seuil + script + mesure réelle + n sprites + date) ; **HYPOTHÈSE** (observation visuelle d'un lot, aucun test : à ne pas citer comme acquise) ; **ABROGÉE** (contredite par une mesure).
Contrôleur unique : `python3 verifier_regles.py <sprite|dossier>` (seuils lus dans `contrat_jeu.json`, extrait du code du jeu). Méthode complète : `METHODE_ALIGNEE.md`.

## A. Règles VÉRIFIÉES (pilote du 2026-12-13 : fpig_6x6, usine_petite_f1, eolienne ; 2 seeds chacun ; 6 rendus)

| # | Règle | Seuil | Test | Résultat |
|---|---|---|---|---|
| V1 | Imposer projection et proportions par un **gabarit en image de référence** (`Flux2KleinPipeline(image=gabarit)`), pas par le texte | IoU silhouette ≥ 0,90 ; sommet = gabarit ± 3 % de la largeur du losange | `verifier_regles.py` R10, R8 | OUI : IoU 0,995 / 0,989 / 0,943 (seeds retenus), sommet à 0 px du gabarit (fpig, usine, éolienne). 4 rendus sur 6 conformes ; 2 rejetés par le script (usine 143 : flanc brut 6,1 % ; éolienne 143 : IoU 0,869). |
| V2 | La pente iso vient du gabarit : pente des arêtes basses du losange | 0,5 ± 0,03 | R1 | OUI : 0,500 / 0,500 / 0,500. Avant (sprites cloud sans gabarit) : fchicken 0,797 ; fpig grande échelle 0,742 ; usine 0,616 ; éolienne 0,726 → l'ancienne règle « l'angle dérive (0,33 à 0,75), le texte ne le corrige pas » est **confirmée par mesure** (4 sprites sur 4 hors tolérance) et **résolue par le gabarit**. |
| V3 | Aucune couche géologique : sol plat de zéro épaisseur, qui s'arrête net au bord du losange | épaisseur ≤ 1,5 px, 0 colonne en flanc | R4 | OUI : 0,5 px, 0 colonne (3 sprites). Avant : fchicken 153 px ; fpig g.é. 170 px ; usine 58 px ; éolienne 37 px. |
| V4 | Ce qui impose le sol plat, c'est le **gabarit**, pas la phrase du prompt | flanc brut ≤ 0,5 % | R13 sur un rendu SANS la phrase « flat ground of zero thickness… » | OUI (contrôle négatif, fpig seed 143) : flanc brut 0,00 % sans la phrase, 0,00 % avec. La phrase est facultative. |
| V5 | Emprise exacte : largeur du losange = (w+h)/2 × largeur de case déclarée | ± 2 % | R2 | OUI : 959/960 px, 704/704 px, 420/420 px. |
| V6 | Proportions métriques : 1 case = 10 m (9,99 m calculé du jeu : étage 3,3 m = 26,7 px, caméra 2:1) ; porc 1,6 m, porcherie 40×10 m, silo 10 m… dessinés dans le gabarit | hauteur ≤ 1,47 case (max du jeu) ; porc ± 15 % | R9, P1 | OUI : hauteurs 0,05 / 0,41 / 1,38 case ; porc 17,1 px pour 15,7 attendus (+9 %). |
| V7 | **Fond gris neutre, jamais saturé** pour détourer : un fond magenta teinte les matières | canal G d'un mur ombré, même gabarit | mesure directe (pilote, usine seed 42) | OUI : G = 48 (magenta) contre 73 (gris), R et B inchangés. Blanc pour les sujets sombres, gris 205 pour les sujets clairs. |
| V8 | Détourage **géométrique** (losange exact du contrat + silhouette du gabarit dilatée de 10 px + fond estimé par lissage) | 0 px sous les arêtes basses, 0 px hors des pointes | R4, R5, R12 | OUI sur 3 sprites ; le fond du modèle n'est pas uniforme (dégradé, ombre portée, dalle de la couleur du fond), un seuil de couleur seul échoue (usine : 31 % de faux flanc avant correction du détourage). |
| V9 | Lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | R11 | OUI : 2,4 (fpig) et 1,95 (usine). Sans objet pour l'éolienne. |
| V10 | Bétail placé par code, échelle métrique, sans empilement | distance ≥ 1,6 m ; 65–100 bêtes ; 0 chevauchement | P1–P4 | OUI : 69 porcs, distance mini 2,71 m, 0 chevauchement. |
| V11 | Poids et palette | ≤ 150 Ko (170 si ≥ 3 cases) ; ≤ 256 couleurs | R14, R15 | OUI : 134 / 64 / 29 Ko ; 256 / 214 / 228 couleurs. |
| V12 | Imbrication : trous de sol, recouvrement, niveau du sol, centre | voir `METHODE_ALIGNEE.md` §4 | `test_imbrication.py` | OUI : 11/11 après ; avant 2/11. |
| V13 | Cadence CPU (4 cœurs, 4 pas) | — | `travail/pilote/temps.json` | 152–224 s (1024×640), 148–173 s (768×704), 108–130 s (512×864) ; chargement à froid 491 s une fois. |

Règles de prompt retenues (V1 à V4 les justifient ; **le texte décrit les matières, jamais la géométrie**) : « Transform this simple 3D layout template into a highly detailed photorealistic 3D game render, from exactly the same camera… » + sujet matière par matière + fond uni + « no text, no logo ». Voir `prompts_pilote.py`.

## B. Observations antérieures : HYPOTHÈSES non vérifiées par test automatique (lots du 11 et 12 décembre, jugées à l'œil)
Tout ce qui suit était écrit comme acquis ; rien n'est mesuré. À re-tester avant de s'en servir ; les lignes **ABROGÉE** sont contredites par le contrat ou par les mesures ci-dessus.
- **ABROGÉE** : « Tuiles de terrain … *visible thickness*, dalle brune épaisse, *thick side cross-section*, *thick grey edge* » (lots p1, p2b, r1). Le jeu veut un sol plat sans épaisseur (R4, contrat `epaisseur_sol_max_px` = 0) ; ces consignes produisent le flanc de terre. Remplacée par V3.
- **ABROGÉE** : « Échelle : écrire *realistic industrial scale* et comparer à un camion » (aucune mesure d'échelle). Remplacée par V6 (dimensions en mètres dans le gabarit).
- **ABROGÉE** : « Cible p5 : losange de 512 px = 1 case de 10 m » reste cohérente par le calcul (8,091 px/m × 512/132 = 31,4 px/m pour 33 écrits) mais n'est plus la référence : le contrat fait foi.
- HYPOTHÈSE : les autres consignes (matières nommées, « no animals » dans la description, « single isolated object », toile verticale pour les objets hauts, seeds 42/143/244, 3 seeds pour les sujets complexes, etc.) viennent d'observations visuelles de planches ; **aucune n'a de test chiffré**. Elles restent utiles comme pistes, pas comme règles.

## C. Archive détaillée (texte d'origine, hypothèses)

## Ce qui marche — [HYPOTHÈSE, non vérifiée]
- Nommer les matières et les petits éléments : « red brick, corrugated grey roof, skylights, pipes, ladders, pallets ». Le rendu gagne en détail sans coût.
- « highly detailed realistic 3D game render in the style of a modern isometric real-time strategy game … warm afternoon sunlight from the upper left ».
- Véhicules : axe haut-gauche -> bas-droite, cabine en bas à droite (6 sur 6 obtenus avec la phrase du genre `vehicule`).
- Objets seuls : « single isolated object, no floor, no base slab » : détourage propre. Avec une dalle claire (« thin square light concrete base slab »), BiRefNet la découpe
  de façon irrégulière et peut perdre un petit objet posé dessus (camionnette de l'entrepôt, poste CAO).
- Tuiles de terrain (gisements, mines, carrières) : « single square diorama ground tile seen as a diamond … crisp edges, visible thickness » ; la dalle brune/sombre se détoure bien.
- 3 seeds pour les sujets complexes, choix automatique par `--choix-auto` (détail, cadrage, pas de plein cadre, détourage en un seul morceau).

## Ce qui ne marche pas / pièges — [HYPOTHÈSE, non vérifiée]
- Un mot ambigu donne un autre objet : « bac » -> seau ; écrire « square steel box container with four straight vertical riveted walls, not a bucket ».
- Objets mal posés : la charge d'un chariot finissait dans l'habitacle. Toujours dire OÙ : « the big bag on a pallet on the raised forks in front of the mast, the cab contains only the driver ».
  Personnage : préciser sa place (assis au poste de conduite sous le toit de protection), vêtement (casque jaune, gilet orange) et ce qui est vide.
- L'angle dérive (pente 0,33 à 0,75) : le texte ne le corrige pas ; accepter ou refaire avec une autre seed.
- Pas de texte ni de logo lisibles : les écrans et calandres restent en micro-texte, invisible à l'échelle du jeu.
- Échelle : sans indication, un bâtiment industriel sort trop petit. Écrire « realistic industrial scale » et comparer à un camion ; pour une scierie, des piles de grumes de dix mètres.
- Plusieurs sujets dans un prompt : le modèle en oublie un ; décrire d'abord le sujet principal, les accessoires ensuite (un chargeur, une grue).
- Sprites sans dalle qui perdent leurs pieds : ajouter « the legs stand directly on the plain background ».

## Journal des règles (une ligne par défaut constaté) — [HYPOTHÈSE, non vérifiée]
- 2026-12-11 · seau au lieu d'un bac ; dalle claire découpée en morceaux ; chariot : charge dans l'habitacle ; scierie du Mac = abri minuscule (échelle).
- 2026-12-11 · scierie : le sol de sable demandé est découpé (le parc flotte) ; objets sans sol = propre. Sprites sans 'dalle' : accepté pour les grands parcs.
- 2026-12-11 · batch p1/p2a (19 sprites, 0 raté) : la tuile de terrain marche (gisements, derrick, pompe) mais BiRefNet perd la dalle quand elle est claire ou de la même teinte que l'objet (puits_gaz, gisement_nickel_chrome) :
  imposer « dark brown soil tile with a thick grey edge » ; sel/potasse : bord de dalle effiloché à gauche (accepté). Vitesse mesurée : 48 à 90 s par image selon la charge de l'hôte.

## Defaut p2b (2026-12-11, planche mines) — [HYPOTHÈSE, non vérifiée]
- Dalle perdue (mine_charbon fragmente, mine_potasse, mine_sel, mine_zinc sans tuile) : quand le sol est clair/gris ou que les structures sont grandes, BiRefNet coupe la dalle. Regle : "dark brown earth tile, thick side cross-section, buildings small and compact on top, ground fully covered with dark brown soil" (variantes tour 1 dans prompts_cloud.json).
- Tuiles reussies : sol colore saturé (rouge bauxite, vert, sable) avec flanc brun epais.

## Defaut p2c (planche carrieres + bacs) — [HYPOTHÈSE, non vérifiée]
- Bacs : bons (caisse acier, contenu colore). Cailloux epars au pied sur bac_argile, bac_chrome, bac_phosphate : ajouter "no loose pieces outside the box" si reprise.
- concasseur_recyclage : detourage en morceaux (68 %), a refaire avec un sujet compact (un seul batiment-concasseur, convoyeur court, dalle brune epaisse).

## Lot p5 (annexes de fermes, echelle commune) - regles de depart, a confirmer sur planche — [HYPOTHÈSE, non vérifiée]
- Probleme : les `bat_ferme_*` de factory_hd etaient toutes reduites a 1 case de 137 px de large, quelle que soit leur taille source (echelle reelle 0,21 a 0,36) : personnages et objets peints a la mauvaise taille.
- Cible : losange de 512 px = 1 case de 10 m, ~33 px source par metre (ouvrier 1,75 m = 58 px, toit de 5 m = 165 px, balle de foin ~14 px). Canevas 512 de large pour tous, sans `ref`.
  `contenu_px` = largeur projetee de l'emprise L x l en iso 2:1 = (L + l) x 25,6 px (poulailler 10x4 -> 360, poulets 8x5 -> 332, hangar 12x7 -> 480...). `echelle_px_par_m` = 33.
- Genre `ferme` (regles_prompt.py) : un seul batiment compact, no ground / no floor / no base slab, ni tracteur ni bete (le jeu les dessine en code), emprise dans un losange 2:1.
- Echelle dans le prompt : dimensions en metres (« about 10 metres long and 4 metres wide », « ridge 3.5 metres high ») + un ouvrier de 1,75 m dont le corps vaut un tiers (toit de 5 m), deux cinquiemes (4-4,5 m) ou la moitie (3,5 m) de la hauteur sol-faitage, porte juste plus haute que lui.
- Poulailler (10x4) et poulets (8x5) : meme classe d'echelle, le second pas plus gros que le premier. Pas de foin chez les poulets.
- A verifier sur planche : taille relative de l'ouvrier (58 px attendus), ouvrier absent ou trop grand, dalle de sol apparue, bete peinte. Reprise : `--seul NOM --tour 1 --forcer`.

## Lot r1 (reprises, 2026-12-12) : 23 sprites, 2 tours, ~67 s par rendu 768 (81 min pour 69 rendus) — [HYPOTHÈSE, non vérifiée]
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

## Lot i1 + f2 (2026-12-12) : intérieur cohérent avec l'extérieur, fermes grande échelle, bêtes isolées — [HYPOTHÈSE, non vérifiée]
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

## F. Ferme de poulets v2 (extérieur, 2026-12-13) : règles de contenu, chacune avec son test (`verifier_poulets2.py`, tableau : `assets/phase2_hd_cloud/pilote/_apercus/regles_ferme_poulets_v2.md`)
Ordre de Rémy : UN seul bâtiment, grand parc d'HERBE en haut et à droite avec beaucoup de poules, logistique de l'autre côté. Méthode : gabarit sans poules ni camion -> FLUX (graine 301) -> poules et camion posés en sprites.
Statut : **VÉRIFIÉE** = mesurée sur l'image ou sur la couche des poules ; **HYPOTHÈSE** = heuristique non validée ou non mesurable.

| # | Règle | Seuil | Mesure (graine 301) | Statut |
|---|---|---|---|---|
| F1a/F1c | un vrai toit, un seul toit | ≥ 55 % ; 1 toit | 80 % ; 1 | VÉRIFIÉE |
| F1b | pas de second bâtiment : pixels de toit sur l'herbe du gabarit (liserés de moins de 13 px ignorés : le toit rendu déborde du gabarit de quelques px) | ≤ 4 % | 0,0 % (sur l'image avant pose des poules) | VÉRIFIÉE |
| F13a | parc ≥ 50 % de l'emprise 6x6 | ≥ 50 % | 53,1 % | VÉRIFIÉE (dossier) |
| F13b | le parc est de l'herbe, ni gravier ni terre nue | ≥ 90 % herbe, ≤ 5 % gravier/terre | 99 % / 0,3 % | VÉRIFIÉE |
| F13c | surface du parc réellement visible (hors ce que le bâtiment cache) | ≥ 30 % du losange | 37 % | VÉRIFIÉE |
| F13d/e/f | nombre de poules posées ; poules DÉTECTÉES sur l'image à 792 px ; fiabilité du détecteur | ≥ 100 ; ≥ 60 ; ≥ 90 % de taches vraies et ≥ 60 % de poules retrouvées | 125 ; 103 ; 100 % / 94 % | VÉRIFIÉE |
| F13g | FLUX n'a pas peint d'animaux dans le parc (doublons) : silhouettes détectées, effacées, recomptées | 0 restant | 0 restant (1 effacée) | VÉRIFIÉE |
| F13h | répartition : cases de 15 m avec ≥ 2 poules, part max d'une case, CV du plus proche voisin | ≥ 85 % ; ≤ 20 % ; CV ≥ 0,25 | 100 % ; 15 % ; 0,35 | VÉRIFIÉE (le seuil 0,35 des cochons est impossible ici : distance minimale imposée entre sprites ; 0,25 ≫ grille ≈ 0) |
| F13i/k | poules blanches ET brunes, ≥ 3 poses ; largeur à 792 px | ≥ 30 % chacune ; ≥ 12 px | 52 % / 42 %, 4 poses ; 13 px | VÉRIFIÉE |
| F13j | aucune poule sur un volume du gabarit, dans la cour, ni devant la façade | 0 / 0 / 0 | 0 px / 0 px / 0 | VÉRIFIÉE (couche des poules) |
| F13o | aucune poule sur le bâtiment TEL QUE FLUX L'A RENDU (toit et murs de l'image sans poules) | 0 px | 0 px | VÉRIFIÉE (a révélé des poules posées sur le bord du toit avec une marge de 3 px (vu à l'oeil) puis 1 px de recouvrement avec 16 px : marge portée à 22 px) |
| F13l | un seul silo (corrélation de la vignette du silo sur toute l'image) | 0 doublon (pic ≥ 0,68) | 1 à sa place, 0 doublon | VÉRIFIÉE sur contrôle positif (copie collée = 1,00 ; fond ≤ 0,55) ; HYPOTHÈSE pour un vrai doublon FLUX (jamais vu) |
| F13m + F3/F2 camion | un seul véhicule posé : le camion de ramassage (sprite) ; une seule cabine, sans texte | 1 ; 0 hors cabine | 1 ; 2 dans, 0 hors | VÉRIFIÉE (sprite du camion) |
| F13n | pas de second camion ni de tracteur peint par FLUX dans la cour | regard humain | rien vu sur les 4 rendus | HYPOTHÈSE (non mesuré) |
| F2 | aucun texte / logo (OCR) | 0 | 0 | VÉRIFIÉE |
| F6, F7, R1…R15 | accès route -> cour ; teinte du sol = jeu ; géométrie du jeu (pente, losange, sol plat, ancre, IoU) | voir tableau | tous OUI | VÉRIFIÉE |

Leçons de la mise au point (chacune mesurée ou vue sur l'image) :
- **Une poule réelle (0,45 m) ne ferait que 3,6 px** : facteur de lisibilité 4,2 (13 px à 792 px) ; les porcs sont à 1,8 et les vaches à 1,5. Décision documentée, à valider par Rémy.
- **FLUX ne doit pas dessiner les poules** (il en peint de minuscules, blanches, à l'emplacement des abreuvoirs) : parc vide dans le prompt, silhouettes résiduelles effacées (F13g), poules en sprites (4 poses x blanche/brune/coq).
- **Le toit rendu par FLUX déborde du gabarit de 6 à 8 px** : les poules posées derrière le bâtiment finissent sur le toit si la marge est de 3 px ; marge de 22 px + test F13o sur l'image réelle (le test sur le gabarit seul passait à tort).
- **Les clôtures du fond sont rendues en grillage translucide** (bandes gris clair visibles sur fond sombre) : bandes grises remplacées par l'herbe voisine ; herbe floue peinte hors du losange et fond gris effacés.
- **Graines** : sur 4 rendus, 1 conforme (301) ; 302 lumière inversée (R11), 303 toit bleuté (F1a), 304 clôture sur le toit (F6). Candidat B = même rendu, autre tirage des poules.
- **Hors périmètre** : le jeu dessine encore ses propres poules en code sur les fermes de poulets (commit « poules code x0,28 ») : à masquer comme pour les vaches et les cochons au moment de brancher ce sprite.

### F (suite) : poulets v3 (quai, mangeoires, aucun accessoire inutile) — ordre patron
Règles ajoutées (code : `verifier_poulets3.py`, appliquées EN PLUS de F1..F13 de la v2) :

| # | Règle | Seuil | Mesure (v3) | Statut |
|---|---|---|---|---|
| F14a | QUAI surélevé le long du bâtiment, pas de RAMPE : dessus du quai clair, face verticale plus sombre | dessus clair ≥ 60 %, face ≤ 0,90 x dessus | 99 %, 0,79 | VÉRIFIÉE (contrôle négatif : la v2 à rampe donne 1,02 = NON) ; HYPOTHÈSE si FLUX invente une rampe ailleurs (contrôle visuel) |
| F14b | camion une cabine collé au quai (arrière à ≤ 1,5 m de la face, centré sur le quai) | -0,2 ≤ jeu ≤ 1,5 m | 0,40 m | VÉRIFIÉE (position posée) |
| F14c | porte du bâtiment au niveau du quai | bas de porte = hauteur du quai ± 0,05 m | 1,30 = 1,30 | VÉRIFIÉE (gabarit) |
| F14d1 | mangeoires / auges / abreuvoirs VISIBLES dans le parc : objets compacts non-herbe sur l'image sans poules ; emplacements prévus occupés | ≥ 4 objets ; ≥ 70 % des emplacements | 33 objets ; 17/17 | VÉRIFIÉE pour le comptage ; HYPOTHÈSE sur la nature de l'objet (à l'oeil) |
| F14d2 | des poules AUTOUR des postes (≥ 3 poules à ≤ 5 m) | ≥ 80 % des postes | 82 % (14/17) | VÉRIFIÉE (positions posées) ; 2 postes collés au toit n'ont pas de poules (derrière le bâtiment elles seraient cachées) |
| F14d3 | équipement du plan : mangeoires rondes + auges + abreuvoirs ronds répartis | ≥ 4 + ≥ 4 ; ≥ 5 cases de 15 m | 8 + 2 auges + 7 ; 9 cases | VÉRIFIÉE (gabarit) |
| F14e1 | AUCUN accessoire sans usage : tout ce que le gabarit dessine est dans la liste (bâtiment, quai, escalier, butoirs, silo + vis, clôture, cabanes, mangeoires, auges, abreuvoirs, camion) | 0 hors liste | 0 | VÉRIFIÉE |
| F14e2 | pas de palette, caisse ni balle dans la cour : taches paille compactes sur l'image sans poules | 0 tache | 0 | VÉRIFIÉE (contrôle négatif : l'image v2 en donne 1) ; HYPOTHÈSE pour une caisse grise |

Leçons v3 : (1) le nettoyage des « animaux peints par FLUX » effaçait les mangeoires et auges en acier galvanisé (gris clair) en y laissant des traînées : le test « blanc » exige maintenant r - b ≥ 8 (une poule blanche est chaude, l'acier est bleuté) ; (2) FLUX peint parfois un camion ou des poules dans la cour malgré le prompt (graines 401, 403, 402) : seule la graine propre est retenue ; (3) le test d'image F14d1 doit se faire sur l'image SANS poules.

### F (suite) : poulets v4 (mangeoires jaunes, camion plein, bâtiment élargi, route, silo à grains + tracteur) — ordre patron
Règles ajoutées (code : `verifier_poulets4.py`, en plus de F1..F14 ; tout est mesuré sur l'image SANS poules, le sprite ou la position posée) :

| # | Règle | Seuil | Mesure (v4) | Statut |
|---|---|---|---|---|
| F15a | mangeoires JAUNES identifiables : objets compacts jaunes (teinte 38-65°, saturation ≥ 0,55) dans le parc ; abreuvoirs NON jaunes | ≥ 4 objets ; ≥ 70 % des mangeoires/auges ; ≤ 20 % des abreuvoirs | 10 objets ; 10/10 ; 0/7 | VÉRIFIÉE (couleur) ; HYPOTHÈSE : tache jaune hors plan (herbe sèche) |
| F15b | camion PLEIN : aucun pixel opaque sur le bord de l'image (rien de coupé), aucun pixel transparent ou semi-transparent dans la silhouette ; l'ancien sprite doit échouer | bord 0, trous 0 ; ancien NON | 0 / 0 (ancien : bord 47, 5 655 px de trou) | VÉRIFIÉE (contrôle négatif sur l'ancien sprite) |
| F15c | bâtiment plus grand et plus large qu'en v3 | L ≥ 52, W ≥ 14, surface ≥ 1,15 x v3 (dossier et image) | 52 x 14 = 728 m2 (x1,21) ; image x1,41 | VÉRIFIÉE |
| F15d | une ou deux portes seulement côté cour | ≤ 2 (dossier et image) | 2 ; 2 | VÉRIFIÉE (dossier) ; image : taches sombres (contrôle positif : la v3 en donnait 3) |
| F15e | ROUTE : asphalte sur ≥ 70 % du polygone, touche le bord du losange, avant du camion sur la route | ≥ 70 % | 93 % | VÉRIFIÉE |
| F15f | TRACTEUR sur l'HERBE (≥ 80 % d'herbe sous son emprise, hors route) à ≤ 12 m du silo à grains | 80 % ; 12 m | 88 % ; 8,7 m | VÉRIFIÉE |
| F15g | logistique lisible : vis du silo sur le mur avant (≤ 0,5 m), silo à ≤ 3 m du mur, camion sur la route et arrière à ≤ 1,5 m du quai, tracteur près des grains, rien hors liste | toutes vraies | toutes vraies | VÉRIFIÉE (gabarit + positions posées) |

Leçons v4 : (1) le sprite du camion avait le toit de la benne et le panneau avant de la cabine TRANSPARENTS (le détourage d'origine les avait pris pour du fond) et le haut coupé : reconstruit dans `camion_betail_plein.png` (l'original reste pour les autres fermes) ; (2) `forcer_acces` copiait la texture 14 m en AVANT, c'est-à-dire du fond gris hors losange (le carré pâle des v2/v3) : v4 copie en arrière ; (3) le détourage prenait les tôles claires du toit qui dépasse du gabarit pour du fond (trous en pointillé) : réparé dans la zone du bâtiment (`repare_toit`) ; (4) le toit rendu par FLUX dépasse jusqu'à 20 px du gabarit pour un grand bâtiment : F13b mesure à 20 px des volumes ; (5) les mangeoires jaunes ressemblent à des poules brunes pour le détecteur : exclusion g ≥ 0,72 r.

## Poulets v5 / intérieur v2 : ce qu'on a appris
- Les objets que FLUX peint petits (mangeoires, abreuvoirs, auges) sortent flous et pas ronds : ne pas les faire peindre. On les EFFACE (clonage d'herbe propre recalé en couleur locale) puis on les DESSINE en géométrie (`objets_nets.py` : cylindres, cône, boîtes, contour, ombre), sans FLUX.
- Un intérieur de ferme se dessine À L'ÉCHELLE : à 8 px/m (échelle de l'extérieur) une poule fait 3 px. On rend donc l'intérieur sur une image plus grande (2560 x 1600, 37,6 px/m), jamais en agrandissant les poules. Poule 0,45 m, ouvrier 1,75 m (rapport ≈ 4).
- Poules et ouvriers = sprites isolés ; l'intérieur est procédural (`scenes_poulets_int2.py`), ordre de dessin par tri topologique (axes séparateurs u, v ou z). La visibilité de chaque sprite se mesure en comparant ses pixels à l'image finale.
- Un étage de volière à 0,85 m de recul laisse voir le dessus de chaque étage ; deux rangées seulement, sinon la rangée de devant cache celle de derrière (hauteur h cache 1,225 h mètres en diagonale).

## Poulets v6 / intérieur v3 (leçons de l'audit a4a9943)
- Un effacement (équipement, poules) ne doit JAMAIS toucher le bâtiment : tout masque d'effacement est multiplié par `~masque_occulteurs(batiment)`. Sinon l'herbe « mange » la pente du toit (défaut critique de la v5). Vérifié par T1/T2 contre un témoin v5.
- Échelle des animaux : poule réelle ≈ 0,45 m ; tolérance ×1,5 maximum (v6 : E=1,5). Poser par tirage avec distance mini ≈ 1 longueur de poule au sol (pas de grappes fusionnées) et beaucoup plus de poules (centaines) plutôt que quelques grosses.
- Passer en ×2 (2048 px) un fond peint par FLUX ne crée pas de détail : l'herbe reste douce. Le dire, ne pas l'annoncer comme « HD ».
- Intérieur : plusieurs variantes de modules réellement différentes (teinte, usure, remplissage, nids, tapis, grillage, rideaux), même matière/ombres que l'extérieur (post-traitement grain + gradient de lumière), mêmes mangeoires rondes jaunes, même silo gris dedans/dehors, poules visibles DANS les nids (≥1/3), œufs ≥8 px, tapis qui convergent vers la calibreuse, ouvriers qui portent/poussent des sacs jaunes. Pas de câbles/tubes flottants, pas de tuyau qui finit dans le vide.
- Limite des mesures de « copie » : corrélation de patchs et identité de pixels ne séparent pas v2 de v3 ; on mesure donc des caractères distincts par module (I21/I22) et on le dit.

## Intérieur v4 : changement ciblé sans toucher au reste
- Pour modifier une zone d'une scène procédurale : importer la scène précédente, remplacer seulement ses éléments par nom (même emprise, même graine, aucun tirage supplémentaire sur le hasard de la scène) et PROUVER par un diff pixel que rien n'a changé hors de la zone (contrôle B2 : 0 pixel hors zone).
- Une « boîte à œufs » se reconnaît à : alvéoles + œufs visibles, couvercle clair (translucide ou relevé), étiquette bleue, empilement en piles. Un carton porté par un sprite est repeint (même silhouette, ombrage conservé) plutôt que remplacé.
