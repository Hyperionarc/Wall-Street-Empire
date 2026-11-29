# Journal du responsable Marina et front de mer (plage, zone constructible, Hôtel du Port, chantier naval)

## Mission (Rémy, mot pour mot)
« C'est beaucoup mieux ce que tu as fait au niveau de la marina. Par contre, ce qui manque en face des bateaux, ça aurait été de faire une PLAGE plutôt que de mettre
2 arbres sur une bande sablée, avec des gens qui bronzent. En termes de marina et de bâtiments, ce qui aurait été bien, c'est que tu fasses une ZONE OÙ ON PUISSE
CONSTRUIRE, qu'on voie bien — laisse-la en JAUNE, c'est bien. Les bâtiments, tu les as faits TROP GRANDS […] des R+2 auraient été largement suffisants. Éventuellement,
fais un HÔTEL DU PORT, un peu plus large, avec dessus une PISCINE […] et surtout, je ne vois pas le CHANTIER NAVAL […] près du front de mer, un peu plus loin que la
marina, avec cette fameuse bande. »

Responsabilité : la baie de plaisance et le front de mer forment un vrai quartier de marina où l'on se promène, où l'on construit autour, et où le chantier naval se voit.
Indicateur : `tools/tests/t135_marina_plage.js` (13 vérifications). Les noms font foi : préfixe `mp` (moteur), `MPQ`/`MPC` (masques), `plage_*` (sprites).

## 1. Plan du quartier (N = 100 ; x vers le bas-droite de l'écran, y vers le bas-gauche)
- **Plage** (`MPC = 3`, 24 cases) : rive nord de la baie, face aux pontons du port municipal — lignes 18 (x 76-81), 17 (x 76-84), 16 (x 80-85), 15 (x 84-85).
  C'était la « bande sablée avec deux arbres » : une seule rangée de rivage, des arbres du décor et des tas de granulats. Les granulats des abords (lignes 12-16,
  x 75-87, gravier seulement : 189 cases sur la carte) sont retirés ; fer et gaz restent.
- **Eau du bord de plage** (`MPC = 7`) : cases de mer qui touchent le sable, à l'écart des pontons (x 79-82, lignes 19-23) : baigneurs, eau turquoise.
- **Lots jaunes** (`FDM_C = 2`) : les 16 lots du front de mer + 25 nouveaux (`MP_LOTS`) : ligne 13 (x 75-83) et ligne 15 (x 75-83) de part et d'autre du nouveau
  **boulevard de la plage** (ligne 14, x 75-83), ligne 16 (x 75-79) et (75, 17) en bord de plage, (79-80, 24) derrière la capitainerie. 42 lots, 34 libres au départ.
- **Rue du quai** prolongée vers le nord (x 74, lignes 14 à 22) jusqu'au boulevard.
- **Zone du chantier naval** (`MPC = 5`, 20 cases) : la bande côtière au sud de la marina, entre la forêt (ouest) et l'eau (est), lignes 27 à 35, de x 84 au rivage —
  « un peu plus loin que la marina ». Choix : la rive sud immédiate (lignes 24-26) porte le gisement de cuivre (4 des 10 cases de cuivre de la carte) et le champ
  d'hévéas (31 des 39 cases de caoutchouc) : la zone commence juste après. **Route du chantier** (ligne 30, x 73-83) depuis la départementale x = 72.
- **Chantier naval de la ville** (`MPC = 6`, 3 × 3 cases, x 84-86, lignes 32-34) : décor PNJ (pas un bâtiment de la grille), dessiné avec le moteur du chantier du
  joueur (`navDrawBld`) : hangar de coque, cales, portique Goliath jaune, navires.
- Ce plan est fixe et déterministe (aucun `rnd()`), calculé par `mpSet()` après `BAY.on`.

## 2. Plage (rendu)
- Sol : texture de sable de la carte (`rivage_sable`) sur toutes les cases de plage, bord côté terre fondu dans l'herbe (`gtPatch`), **sable mouillé** le long de
  l'eau (bande plus sombre, `mpWetSand`), **eau turquoise** du bord de plage qui se fond dans le bleu de la baie (`mpShallowTile`), écume sur la rive nord (arête
  haute droite des cases d'eau, absente jusque-là : l'écume n'existait que sur l'arête ouest).
- Objets (rendu 3D procédural, `tools/sprites_procedural/batiments.js`, sans dalle : l'ombre tombe sur un plan transparent `ShadowMaterial`) :
  `plage_parasols` (parasols ronds écru et marine, transats de teck, gens qui bronzent), `plage_serviettes` (serviettes, bronzage sur le dos et sur le ventre, sac,
  petit parasol), `plage_poste` (poste de secours sur pilotis, pavillon de baignade uni, sauveteur), `plage_volley` (filet, lignes de corde, 4 joueurs, ballon),
  `plage_paillote` (bar de plage à toit de chaume, comptoir, tabourets, transats), `plage_promeneurs` (promeneurs, enfant et château de sable), `plage_bain`
  (baigneurs dans l'eau jusqu'à la taille, bouée, planche à pagaie). Aucun texte, aucune marque.
- Tirage déterministe (`hash`) par case ; poste de secours, volley et deux paillotes à des places fixes (`MP_BFIX`).
- **Saison** (`mpSeason`, même phase que la location de voiliers) : l'été la plage est pleine, l'hiver elle se vide (le poste et les paillotes restent).
  Promeneurs du bord de l'eau en aller-retour le long du rivage (`MP_SHORE`, sprites des promeneurs du quai, aucune image en plus).
- Pose refusée sur la plage (« Plage publique : construis sur les lots marqués en jaune juste derrière. »), comme sur le quai. Ni ville, ni ferme, ni desserte n'y passent.

## 3. Hauteurs (R+2) et Hôtel du Port
- `fdm_facade_cafe` (café, restaurant) : R+3 → **R+2** ; `fdm_facade_boutique` (galerie, joaillier, boutique ; aussi tes boutiques posées sur un lot) : R+3 → **R+2**.
  Images 626 → 547 px et 637 → 557 px de haut (408 de large). Cellules PNJ : 3 niveaux (4 pour l'hôtel) au lieu de 4 et 6. Yacht-club inchangé (R+1). Mall intact.
- **Hôtel du Port** (`fdm_hotel`, 1 × 2 cases sur le quai : (75, 19) et (75, 20)) : **R+3**, façade méditerranéenne (enduit blanc cassé, rez-de-chaussée de pierre
  claire à hautes baies, volets gris-vert, balcons filants de fer forgé, corniche, marquise sur l'entrée du quai, pavillons unis, palmiers en bacs) ; **toit-terrasse** :
  piscine le long de la façade du quai, plage de teck, transats, parasols, pergola, oliviers, garde-corps vitré. Dessiné une fois depuis la case avant, trié au centre
  de son emprise (`FDM_HV`, comme les équipements de plusieurs cases). Enseigne « HÔTEL DU PORT » sur le bandeau du quai.
- **Hôtel de la ville (PNJ), et non du joueur** : le jeu n'a pas d'hôtel jouable de petite taille ; l'hôtellerie du joueur passe par le programme « Hôtel de luxe »
  d'une tour de logements du promoteur (8 étages au moins, `PROG.hotel`), incompatible avec un R+3. Plutôt qu'une rustine, l'Hôtel du Port reste un commerce de la
  ville qui fait vivre le quai ; le joueur sert ce marché par ses boutiques sur les lots (maison de luxe, mode, pharmacie, petit marché) et peut, ailleurs, faire d'une
  tour un hôtel de luxe (loyers relevés par le pôle nautique, `reAttr`).

## 4. Zone constructible jaune et marché
- Marquage des lots (`fdmLotDraw`) : **aplat jaune léger** + contour en pointillé jaune + équerres dorées (avant : contour gris discret) : la zone se lit de loin.
- Zone du chantier (`mpZoneDraw`) : aplat jaune, liseré jaune continu sur le pourtour de la zone, pointillé par case.
- Le marché existait (passe « front de mer ») : pôle nautique `fdmSrc`/`fdmMap` (fréquentation, clientèle, part du luxe, panier moyen, valeur du sol, loyers),
  dépenses des visiteurs `S._fdmV` venues de l'extérieur. **Brique ajoutée honnêtement : la plage.** Nouvelle source `'p'` du pôle : force = 0,6 × baigneurs du
  jour ÷ capacité × richesse, plafonnée comme un port de 36 places ; baigneurs = 40 par case de sable × saison × cycle du luxe (borné). 30 % sont des touristes qui
  dépensent 22 $/jour (× inflation × richesse × cycle) dans les commerces : de l'argent venu de l'extérieur, rien n'est retiré du budget des ménages.
  Mesure (t135, jour 40) : 242 touristes de plage, dépenses des visiteurs 40 k$/jour, lot du bord de plage (78, 15) : pôle 0,55, fréquentation 66/100.
  Été / hiver : 870 / 130 baigneurs. Survol : « Plage de la baie · N baigneurs aujourd'hui ». Le pôle lissé est sauvegardé (`fdmP.p`).

## 5. Chantier naval visible
- Le moteur faisait déjà le travail (docs/journal/nautisme.md : appels d'offres, cales, mise à l'eau à 60 %, armement à quai, livraison ; vérifié par t124 :
  4 yachts, 2 cargos, livraisons, BFR). Rien ne le signalait sur la carte.
- **Zone du chantier** : un chantier naval posé dans la zone touche l'**aide de la zone portuaire** (`znOf`, `znBuildAid(x, y, build, key)`, subvention existante :
  3 M$ sur 7,5 M$ au départ, 40 %) ; ailleurs sur la côte il reste posable, sans cette aide ; un commerce n'y touche rien (`ZN_NOAID`). Survol : « Zone du chantier
  naval · bord de mer · aide de la zone portuaire (N %) ». Emplacement 3 × 3 type : (86, 27).
- **Chantier de la ville** : deux coques décalées de 40 jours (`mpYardState`, cycle de 80 jours, cargo, yacht, pétrolier, voilier) : quille et membrures sur la
  cale, coque qui monte, mise à l'eau à 60 %, armement à quai (navire à flot le long du chantier), livraison puis appareillage. Survol : « Chantier naval de la
  ville · Cargo porte-conteneurs en construction · 26 % · sur cale ». Pose refusée sur ses cases avec un message clair.

## 6. Anciennes parties (bac à sable)
- Toutes les parties ont désormais le quartier : `fdmSet(1)` au chargement, champ facultatif `mpV` (1 = quartier en place). Sans `mpV`, `mpOpen` :
  efface sur les cases du quartier les arbres et gisements (sauf site acquis), les immeubles de la ville, les parcelles peintes ; pose routes et rue ; ajoute les
  commerces de la ville sur les lots prévus encore libres (partie sans front de mer) ou élargit l'hôtel sur (75, 20) s'il est libre (partie avec front de mer : un
  commerce rasé n'est jamais remis). **Un bâtiment du joueur ou d'un rival n'est jamais touché** : la case reste à lui (pas de route, pas de lot dessous ; bilan
  `S.mig.mp.kept`). Seule exception : une route du joueur posée sur le sable (desserte qui descendait vers l'ancien rivage) est retirée et **remboursée** (coût d'une
  route, comme une route noyée par la baie ; bilan `S.mig.mp.own`, `cash`). Dans une partie dont la ville a gagné la baie, les avenues de la ville ne traversent plus
  la plage, les lots ni le chantier (`isRoadPos0`), et la croissance de la ville n'y bâtit pas (`cityScan`). Les fermes des rivaux et la ville ne se reposent plus sur le quartier (`rvbLoad`, `ctyLoad`,
  `cityBlockState` : un bloc qui touche le quartier n'est pas urbanisé, la grille d'avenues ne le traverse pas).
- Clé `wse-city-v8` inchangée, champs facultatifs seulement (`mpV`, `fdmP.p`).

## Captures (Playwright, deviceScaleFactor 2, `#modesel` masqué ; `tools/capture_marina.js <dossier> [préfixe] [--yard] [--days=N]`)
- Avant : `captures/marina_avant_large.jpg`, `captures/marina_avant_moyen.jpg` (bande sablée, deux arbres, tas de granulats ; immeubles R+3 et hôtel de 6 niveaux).
- Ancienne partie (fixture 96 × 96 d'avant la baie, `save_v8_96_ancienne.json`) rechargée : `captures/marina_ancienne_partie.jpg` (quartier complet ajouté,
  route du joueur coupée au boulevard, ville et fermes intactes).
- Après (jour 40, chantier du joueur posé dans la zone) : `captures/marina_ensemble.jpg` (marina, quai, hôtel, plage, lots jaunes, chantiers ; cargo à quai),
  `marina_plage.jpg`, `marina_plage_proche.jpg` (parasols, transats, poste de secours, volley, paillotes, baigneurs, eau turquoise), `marina_hotel.jpg` (Hôtel du
  Port, piscine sur le toit, façades R+2), `marina_lots.jpg` (zone jaune), `marina_chantier.jpg`, `marina_chantier_large.jpg` (zone du chantier, chantier de la ville
  avec cargo en armement, chantier du joueur).
- Jugement à l'œil : la plage se lit comme une plage de Méditerranée en été (au zoom de jeu comme de près) ; l'hôtel domine le quai sans l'écraser ; la zone jaune et
  le chantier se voient depuis la vue d'ensemble de la baie.

## Budget de la version publiable
`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 bash tools/build_pub.sh` : 16 576 922 octets avant, **16 657 037** après (+80 ko ; limite 16 777 216, marge 120 ko).
Les 7 objets de plage sont à 230 px par case (`P2_FDM`, WebP `method=6`) ; les façades R+2 sont plus légères qu'avant ; l'hôtel 1 × 2 coûte un peu plus que l'ancien.

## Tests (lancés un par un)
Sorties réelles (`run.js <filtre>`, build final) : t135 13 PASS · t01 7 · t05 6 · t44 45 · t99 10 · t102 35 · t124 16 · t125 18 · t126 16 · t129 14 · t130 18 ·
t131 14 · t132 19 · t133 24 · t134 17 · t120 20 · t121 12 · t123 22 · t127 14 · t128 20 — 0 FAIL. Adaptés : t131 (la trésorerie attendue compte le remboursement
des routes du joueur retirées de la plage), t99 et t125 (inventaires : objets de plage, Hôtel du Port dessiné depuis sa case avant), t124 (le port de plaisance du joueur de test était posé en (81, 16), devenu la plage : il se pose en
(82, 23), rive sud de la baie), t129 (lot de quai mesuré (75, 18) au lieu de (75, 20), devenu la 2e case de l'hôtel ; une ancienne partie reçoit maintenant le
quartier au chargement).

## Reste imparfait
- Le chantier naval (de la ville comme du joueur) reste en dessin vectoriel (domaine Nautisme) : il contraste avec les sprites 3D du quai et de la plage.
- L'eau turquoise suit la côte en escalier de la baie : les cases d'eau du bord forment des marches visibles de près.
- Pas d'hôtel jouable de petit gabarit (l'hôtellerie du joueur reste le programme du promoteur) ; l'Hôtel du Port est un commerce de la ville.
- Les baigneurs et promeneurs ne s'animent pas (pas de jambes qui bougent) ; les promeneurs glissent le long du rivage.
- La zone du chantier peut accueillir deux chantiers 3 × 3 au plus (bande étroite entre la forêt et l'eau) ; au-delà, la côte reste libre, sans l'aide.
