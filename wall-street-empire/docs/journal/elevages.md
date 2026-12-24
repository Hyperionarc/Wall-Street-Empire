# Élevages visibles : échelle, couvaison, ramassage des œufs, traite, tonte

Responsable : élevage visible. Demande de Rémy, devant la fenêtre intérieure d'un « Élevage de poulets » : « tes poules sont trop grosses par rapport aux voitures…
plus grosses que le tracteur » puis « améliore l'esthétique : récolte d'œufs et poules en train de COUVER, ou coq en train de MANGER ».

## Constat (avant)

- **Fenêtre intérieure** : les élevages (`LIVE`, `siteKind` = 'crop') passaient par la scène générique des cultures. `cropPlant`, branche `LIVE`, dessinait chaque
  « bête » comme un plant de rangée : un ovale jaune de 9k × 5k px (≈ 20 px de long, plus gros qu'un ouvrier couché), 8 rangées en damier de 15 « poules »,
  qu'une moissonneuse en cubes jaunes fauchait et qui repoussaient au bout de 14 s ; sol en damier marron, grange rouge en boîtes, silo, 2 ouvriers verts qui
  portaient des caisses. Même chose pour les vaches, cochons et moutons (ovales blancs, roses, crème).
- **Carte** : les sprites HD des élevages (`assets/factory_hd/fchicken.png`, `fcattle`, `fpig`, `fsheep`) ont des bêtes **peintes dans l'image** à une échelle
  absurde (poules de la taille d'une demi-voiture, tracteur jouet), et le troupeau animé (`HERD`) ajoutait des poules de 9 px pour une voiture de 34 px.
  L'éleveur (`fermier_seau`) faisait 9 px de haut, moins qu'une vache.

## Échelle retenue (mesurée, pas estimée)

- Scène intérieure : l'ouvrier (`person`, 42 px × tw/52) mesure 1,75 m, d'où **1 m ≈ 0,462 tw px de haut** ; le tracteur 3D de l'atlas (`machDraw`, tw/22)
  et les véhicules (`vehDraw`, tw/22) sont à la même échelle. Une case de la scène ≈ 1,5 m.
  Poule 0,45 m de haut et 0,5 m de long (≈ 12 × 13 px) : **le tracteur fait 8 poules de long** (proportion réelle : 3,4 m pour 0,45 m ; « 20 poules » serait
  une poule de 17 cm). Coq ×1,2. Vache 1,45 m au garrot, 2,4 m de long (une petite voiture). Cochon 0,8 m × 1,5 m, porcelet ×0,42. Mouton 0,9 m × 1,3 m.
- Carte : la citadine fait 34 px de large pour 3,9 m (≈ 6,6 px par mètre le long d'un axe, ≈ 8,5 px par mètre de haut). Bêtes : vache 20 px (avant 23),
  mouton 12 (15), cochon 13 (16), **poule 4,3 px (9)** ; l'éleveur 9 → 16 px de haut.

## Ce qui a été fait

### 1. Fenêtre intérieure : une scène par élevage (`lvsMk` / `lvsUpd` / `lvsDraw`, `LV_SC`)
Plan propre de 14 × 9 cases (cases un tiers plus grandes que les autres sites, tw 58) ; bêtes, bâtiments et matériel dessinés en code (dégradés, ombres,
tôle ondulée, bardage, arbres en masses éclairées en haut à gauche), aucun octet embarqué. Animation de scène seulement (`mkRnd` de la scène) ; la simulation
n'est pas touchée (trésorerie et production identiques pendant l'animation, vérifié par t139).
- **Œufs** : poulailler de ponte à toit de tôle, ventilations, extracteurs de faîtage ; bloc de 15 nids ouverts sur l'avant où des **pondeuses couvent**
  (plumes gonflées, respiration ; elles se soulèvent de temps en temps et l'on voit les œufs dessous ; un œuf dépasse sous la couveuse) ; trappes de sortie ;
  **tapis d'œufs** qui avance (vitesse selon l'activité) jusqu'à la table de tri ; 46 poules rousses et blanches au parcours grillagé qui **picorent**, grattent,
  vont aux mangeoires et aux abreuvoirs, rentrent et sortent par les trappes, traversent en courant (jamais en rangs) ; deux qui prennent un bain de poussière ;
  trois pondeuses perchées ; **le coq mange** à la mangeoire, monte sur le perchoir, **chante** (cou tendu, bec ouvert, ailes), redescend et fait sa ronde.
  Deux ouvriers : l'un **ramasse les œufs au nid** (sous les couveuses) dans un panier grillagé et les apporte à la table ; l'autre les pose en **alvéoles de 30**,
  empile les plateaux sur la palette (8 piles) et la conduit au transpalette jusqu'au fourgon à quai, qui repart après trois palettes. Salle de tri (calibreuse
  dans la pénombre), auvent, silo d'aliment sur pieds et sa vis, palettes vides.
- **Lait** : stabulation ouverte, cornadis, 6 vaches qui mangent l'ensilage du couloir, tracteur (atlas 3D) qui repousse le fourrage ; pâturage (vaches qui
  broutent, se couchent, ruminent ; prim'holstein et montbéliardes, taches propres à chaque bête) ; **salle de traite** : une vache traite derrière la porte
  ouverte, le trayeur et la griffe, file d'attente qui avance toutes les 9 s d'activité (la vache traite retourne au pâturage, une autre rejoint la file) ;
  tank à lait inox, camion-citerne au quai et tuyau de dépotage.
- **Porc** : porcherie sur paille (barrières galvanisées, truies couchées ou debout), parcours plein air boueux, bauge où deux truies se vautrent, cabanes en tôle,
  auge ronde, abreuvoir, clôture électrique, **porcelets qui suivent leur mère** ; l'éleveur porte le seau d'aliment ; silos, balles de paille ficelées.
- **Laine** : bergerie (râtelier, brebis), pâturage avec un troupeau qui se déplace lentement en groupe, **chien de berger** qui en fait le tour, berger à la houlette ;
  **tonte de mi-mars à mi-juillet** (jours 75 à 195 de l'année) : tondeur au plancher, brebis assise dont la toison tombe, attente dans le parc ; les brebis
  du pâturage sont tondues au fil de la saison (la laine repousse à l'automne), balles de laine près du quai.
- Fermes rivales en lecture seule (`rvb`) : même scène, aucune donnée propre au joueur requise (t139).

### 2. Carte
- Nouveaux sprites 3D procéduraux (`tools/sprites_procedural/batiments.js` : `fchicken`, `fcattle`, `fpig`, `fsheep`, 2 × 2 cases, **sans bêtes dans l'image**) :
  poulailler de ponte et salle des œufs, silo, parcours grillagé, mangeoires, abreuvoirs, perchoir ; stabulation ouverte, salle de traite, tank, pâturage ;
  porcherie en brique, silos, parcours boueux, bauge et cabanes ; bergerie, abri de tonte et balles de laine, pâturage. Bâti dans la bande arrière et le coin
  nord-est (zones `FARM_ZONE` inchangées). Rendus sans GTAO (l'occlusion faisait transparaître les sols sous les toits ouverts), 256 px par case.
- Troupeaux de la carte (`fxHerd`) dessinés **avec les mêmes fonctions** que la scène (`lvHen`, `lvCow`, `lvPig`, `lvSheep`, aplats sous 14 px par mètre) :
  vaches qui broutent, cochons qui fouillent, poules qui picorent, moutons tondus en été ; 40 poules pour 4 cases (au lieu de 14 géantes).
- L'éleveur au seau passe de 5 à 9 px de large (16 px de haut) ; auges en sprite retirées (les auges et râteliers sont dans les sprites 3D).

## Poids (version publiable `WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64`)
- Économies : sprites `animal_vache`, `animal_mouton`, `animal_poule`, `animal_cochon` et `auge_foin` plus embarqués (−72 Ko encodés) ; les 4 sprites d'élevage
  rendus à 256 px par case.
- Ajouts : ≈ 80 Ko de code (scènes et bêtes), 4 sprites 3D (≈ 100 Ko encodés, contre ≈ 70 pour les anciens).
- Résultat mesuré : **16 675 723 octets** (base 16 657 037 : +18,7 Ko ; plafond 16 777 216, marge 101 Ko). Sans les économies, la même chose faisait 16 769 791
  (+113 Ko, marge 7 Ko).

## Tests
- `tools/tests/t139_elevages_visibles.js` : scène dédiée pour chaque élevage, échelle (poule/ouvrier, vache/ouvrier, tracteur ≥ 7 poules), effectifs, poules qui
  bougent, coq qui mange puis chante, tapis et alvéoles, traite, porcelets, chien, tonte au printemps seulement, trésorerie et production intactes, carte
  (tailles relatives à la voiture, dessin dans l'emprise et fini, sprites chargés, anciens sprites d'animaux absents), ferme rivale.
- t50 : liste des sprites de la ville vivante mise à jour (animal_* et auge_foin retirés).
- Captures : `tools/capture_elevages.js <dossier> [fchicken fcattle fpig fsheep] [--day=N] [--rival]` (carte et fenêtre intérieure, dpr 2).

## Tests réels (dernière construction)
- t01 7/0, t05 6/0, t44 45/0, t130 18/0, t133 24/0, t134 17/0, **t139 15/0**, t99 10/0 (raisons ajoutées dans `tools/audit_hd.js` pour animal_* et auge_foin).
- Préexistants, hors de ce chantier : t87 (port : 8 bâtiments au départ de zéro), t88 (le moteur donne 2 100 « têtes » de vaches pour 4 cases, `T.live.head`
  calculé ligne « LIVE … T.live.head = rate × u / y … » : l'économie n'est pas de mon ressort, l'affichage dessine 6 vaches pour 4 cases), t89 (libellé du devis),
  t59 (porkmeat, algae dans les replis du Guide), t50 (commerces du mall).

## Captures
`captures/elevages_poulailler_avant.jpg`, `elevages_carte_avant.jpg` (avant) ; `elevages_interieur_apres.jpg` (œufs, lait, porc, laine en mai, tonte),
`elevages_carte_apres.jpg` (les quatre élevages sur la carte).

## Limites
- La scène garde la taille des autres fenêtres : une poule y fait 12 px de haut (24 px sur écran rétina) ; les œufs sont des points de 2 à 3 px.
- Bêtes dessinées de profil (8 orientations ramenées à 2 sens et un raccourci) : pas de vue de dos ni de face.
- Annexes des fermes agrandies (`bat_ferme_*`, sprites Cowork) inchangées : certaines ont des vaches et moutons peints dans l'image, à une échelle correcte mais
  d'un autre rendu que les bêtes dessinées.
- Vendangeurs de la carte (`VV_FARM.fvine`, 6 px) : trop petits eux aussi, hors de ce chantier.

## Passe « échelle des fermes » (11/12/2026) : diagnostic après le retour de Rémy
Retour : « les fermes ont beaucoup d'incohérences : poulets de différentes tailles, dont certains de la taille d'une voiture ».
**Constat sur le code actuel** (mesuré dans le navigateur, tous les appels de `lvHen`, `lvCow`, `lvPig`, `lvSheep` enregistrés en jouant les quatre élevages à quatre zooms
et en ouvrant les quatre fenêtres intérieures) : il n'existe que deux échelles, `FARM_M` = 8,5 px/m sur la carte et `sc.m` = 26,8 px/m dans la fenêtre (tw 58). Aucune
taille aléatoire, aucun plafond, aucun appel à une autre échelle. Sur la carte : poule 4 × 4 px, vache 17 × 13, cochon 13 × 7, mouton 9 × 8 (éleveur 15,8 px, citadine 34 px).
Une poule de la taille d'une voiture ne peut donc venir que d'une version antérieure au correctif du 29/11 (c74c932 : sprites `fchicken`… peints avec des poules géantes, `animal_poule`
à 9 px). `assets/factory_hd/fchicken.png`, `fcattle.png`, `fpig.png`, `fsheep.png` (512 × 274, poules et vaches géantes peintes, tracteur jouet) sont des restes orphelins : non
embarqués, à supprimer du dépôt.
**Ce qui reste incohérent (corrigé en code)** : balles de foin à 18 px (cours des élevages) et 15 px (`VV_FARM`) alors que celles peintes dans les annexes HD font 14 px
→ `FARM_BALE` = 14 ; meules et balles posées aussi dans les élevages de poulets (meule de 3,4 m à côté de poules de 0,4 m) → plus de foin chez les poulets ; vendangeurs de la
vigne à 6 et 5 px de large (10 et 9 px de haut) contre 16 px pour l'éleveur → 9 px (16 px) ; échelle des bêtes nommée `FARM_M` (constante unique, exposée par `WSE.farmFx`).
Test `t140_fermes_echelles.js` : bêtes, éleveur, balles, annexes.
**Ce qui demande de nouveaux sprites** : les annexes `bat_ferme_*` (1 case = 137 px à l'écran chacune, quelle que soit leur taille source) sont rendues à des échelles
très différentes (0,21 à 0,36 px écran par px source, écart 1,68) : l'ouvrier peint y fait 9,6 px (poulailler) à 13,7 px (bergerie) pour 15,8 px attendus, le tracteur peint du hangar
28 px contre 40 px pour celui de l'atlas, les moutons peints de la bergerie 16 px contre 9 px pour ceux de la carte. Voir la liste dans le rapport de la passe (régénérer à une seule échelle : losange de
512 px = 1 case de 10 m, ouvrier de 1,75 m = 58 px, poule 0,42 m = 14 px, vache 1,45 m au garrot = 48 px).


## Passe « nouvelles fermes 6×6 » (13/12/2026) : cochons, poulets, bovins (extérieur + intérieur 3D)
**Ce qui change.** `fcattle`, `fchicken`, `fpig` passent de 2×2 à **6×6** (barème, placement, agrandissement par rangées à partir du corps 6×6) et prennent les sprites 3D rendus dans le cloud
(`assets/phase2_hd_cloud/pilote/ferme_{bovins,poulets,cochons}_{ext,int}.png`, losange de 960 px pour 6 cases = 160 px par case, pente 2:1, ancre = sommet bas). `fsheep` reste en 2×2 avec son
ancien sprite (pas encore de nouveau sprite). Les anciens PNG (`assets/phase2_hd/fcattle.png`…) ne sont ni modifiés ni supprimés : ils servent de repli.
**Interrupteur** : `ELEV_NV` (gabarit). Ancien rendu = `WSE_ELEVAGES=ancien python3 wall-street-empire/tools/build.py` (ou `city.html?elevages=ancien` à l'ouverture, `?elevages=nouveau` pour forcer le nouveau).
Dans l'ancien mode, rien n'est embarqué des nouveaux sprites et tout redevient 2×2 ; une ferme 6×6 sauvegardée est relue comme une grande ferme agrandie (aucune case perdue).
**Économie** : un corps de ferme 6×6 vaut EXACTEMENT l'ancien 2×2 (même prix de pose, mêmes têtes, mêmes recettes, mêmes emplois, même entretien) : `T.ek = 4/36` ramène les cases à l'échelle de l'ancien barème dans
`farmCosts` (une case ajoutée vaut 1/9 de l'ancienne case : prix, rendement et entretien au prorata). `farmAreaK` = surface / 36. Rien d'autre ne bouge (têtes `live.head`, taux, caste).
**Sauvegardes** : une ferme sauvegardée sans le marqueur `e6` (donc posée avant cette passe) garde sa base 2×2 (`c.leg`, `T.legT` = copie 2×2 du type), son ancien sprite, ses bêtes dessinées d'avant et son
ancienne économie, même agrandie (`fpMigrate` ne la fait pas passer en 6×6, ce qui lui ferait perdre rendement et cases). Les fermes posées depuis portent `e6` (champ `e6` de la case sauvegardée).
**Bêtes dessinées par le code** : les sprites portent déjà leurs bêtes peintes (≈ 35 vaches au pré, ≈ 50 porcs au parc) ; le code n'en dessine PAS par-dessus (elles se superposeraient) : vaches et porcs masqués
sur le corps de ferme 6×6. Le poulailler du sprite n'a aucune poule peinte dehors : les poules dessinées restent, sur la cour de gravier seulement (`FARM_ZONE6.fchicken`), à l'effectif de jeu × 0,28 plafonné à 300
(`elevHens` ; 1000 poules de jeu → 280 à l'écran). Sur les pâturages annexés (cases ajoutées, sans bêtes peintes) le code garde ses bêtes (≈ 0,9 vache et 1,2 porc par case ; poules dans la limite des 300). L'éleveur,
les balles et les véhicules de `VV_FARM` ne sont plus posés (déjà peints). L'effectif de jeu n'est jamais modifié par l'affichage.
**Intérieur** : l'onglet « Intérieur » des trois élevages affiche la coupe 3D (`ferme_*_int.png`, 1280×800) dans le canvas de la fenêtre ; image fixe, donc plus de bêtes animées, de ramassage d'œufs ni de traite dans cet onglet
(alerte « À l'arrêt / Stock plein » et légende conservées). Les élevages anciens (c.leg) et les moutons gardent la scène animée.
**Captures réelles du jeu** : `assets/_apercus_jeu/` (`tools/capture_elevages_nv.js`). **Limites** : voir le rapport de la passe (poules approximatives, coupe intérieure statique, porcs du parc à remplacer côté Mac).


## Passe « intégration des fermes validées » (24/12/2026) : poulets ext v12 / int v8, cochons ext v10 / int v9
**Pourquoi Rémy voyait encore l'ancien rendu.** Trois causes cumulées, aucune n'est un bug du rendu : (1) les fermes d'une partie sauvegardée avant la passe 6×6 portent `c.leg` (base 2×2) : elles gardent
VOLONTAIREMENT l'ancien sprite 2×2 et la scène vectorielle animée de l'onglet Intérieur (c'est là qu'un ouvrier se tient dehors devant un établi) ; seule une ferme POSÉE depuis (marqueur `e6`) prend le nouveau rendu ;
(2) le `city.html` livré par le dépôt embarquait les premiers rendus (fichiers sans suffixe de version : poulets/cochons « v1 ») et les 74 commits locaux ne sont pas poussés : une page servie depuis `origin` n'a rien de tout cela ;
(3) un `city.html` déjà ouvert (ou en cache navigateur) n'est pas rechargé : recharger sans cache.
**Ce qui est intégré** (versions LIVRABLE du protocole d'audit, `assets/_apercus/audit/reaudit_*.md`) : `ferme_poulets_ext` ← `ferme_poulets_ext_v12.png` (2048×1280, 320 px par case ; v10 puis v11 étaient les versions d'abord prévues, v12 = v10 + pelouse et ouvriers de la v11 : `reaudit_poulets_ext_v12.md` LIVRABLE), `ferme_poulets_int` ← `ferme_poulets_int_v8.png` (LIVRABLE, `reaudit_poulets_ext_v11_int_v8.md`)
(2560×1600, embarqué à 1920 px de large), `ferme_cochons_ext` ← `ferme_cochons_ext_v10.png`, `ferme_cochons_int` ← `ferme_cochons_int_v9.png` (paire LIVRABLE, niveau AAA « acceptable haut » : `reaudit_cochons_int_v9_ext_v10.md` ; v8 / v7, d'abord prévues, sont remplacées par cette paire plus récente et de même géométrie). Même emprise 6×6, même losange (sommets gauche/droit à 32 et 992 px sur 1024, centre à 376 :
mesuré identique aux anciens), donc même ancrage, même échelle (160 px par case de la grille du jeu), même onglet Intérieur : le jeu n'a pas changé de code d'affichage. Les noms du jeu (`ferme_<espèce>_ext` / `_int`) sont conservés :
`tools/build.py` (`ELEV_SRC`) lit le fichier versionné à la place du fichier sans suffixe. `WSE_ELEVAGES_IMG=v1 python3 wall-street-empire/tools/build.py` remet les premiers rendus (comparaisons) ; `WSE_ELEVAGES=ancien` / `?elevages=ancien`
(anciens sprites 2×2) fonctionnent comme avant. Rien n'est supprimé ni écrasé (les fichiers `ferme_*_ext.png` / `_int.png` d'origine restent dans `assets/phase2_hd_cloud/pilote/`).
**Laiterie (bovins) : inchangée.** ext v7 est LIVRABLE mais int v8 est A CORRIGER (3 critiques : ouvrier et vache sur le portique, amas de vaches ; vaches 1,3 à 1,6 fois trop grandes) : on ne mélange pas un extérieur v7 avec l'ancien intérieur. 
**Code (une seule modification)** : les poules dessinées en code sur le corps de ferme sont retirées (`fxHerd`, comme pour les vaches et les porcs) : le sprite v12 (comme v10) porte ses poules peintes au parcours, et la « cour libre » de la v1
(`FARM_ZONE6.fchicken`, zone de gravier à gauche) est devenue le silo, le tracteur et la route : les poules en code s'y empilaient sur le tracteur. Les pâturages annexés gardent leurs bêtes de code. Test ajouté dans t141.
**Poids** : `city.html` 24 508 732 → 25 365 402 octets avec les versions finales (+837 Ko, dont une partie vient des autres commits entre les deux mesures ; sprites phase 2 : 12 170 Ko) ; version publiable (`build_pub.sh`, Q54/PQ66/JQ64) : mesurée avec la première sélection (poulets v10/int v7, cochons v8/v7) 16 844 584 → 17 103 194 octets, estimée à +336 Ko avec les versions finales (v12 : pelouse texturée plus lourde, 157 Ko à Q54), alors que le plafond de 16 Mio (16 777 216) était DÉJÀ dépassé de 67 Ko avant cette passe : à arbitrer par qui gère le budget (poulets ext à 1536 px : −55 Ko environ à Q54). **Captures** : `assets/_apercus_jeu/fermes_integrees/` (`tools/capture_elevages_integration.js`,
fenêtre 1280×800, 4 paliers de zoom avec des commerces voisins devant et derrière, chaque ferme de près, onglet Intérieur ; préfixes `avant_` / `apres_`), planche `planche_avant_apres.jpg` (captures converties en JPEG q90).
