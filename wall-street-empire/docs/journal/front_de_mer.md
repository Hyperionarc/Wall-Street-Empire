# Journal du responsable Front de mer de luxe (quartier de la marina)

## Mission (Rémy)
« Vis-à-vis de la marina, réfléchis à quelque chose de type IBIZA, SAINT-TROPEZ, SAINT-RAPHAËL ou ce qui est en face du port : des BOUTIQUES DE LUXE, une ZONE À FORTE
INTENSITÉ COMMERCIALE, et donc là où il est intéressant d'avoir la possibilité de construire. »

Responsabilité : un quartier de front de mer prestigieux en face de la marina, qui donne envie d'y bâtir, avec une logique de marché (aucun chiffre administré) et un vrai caractère.
Indicateur : `tools/tests/t129_front_de_mer.js` (14 vérifications). Branche `front-de-mer` (depuis `ccr-d9ba3623-415kh0`, 14e3112). Les noms de fonctions font foi (préfixe `fdm`).
Périmètre des autres agents non touché : voitures (système de circulation inchangé ; seules des voitures garées sont posées avec `mbCar` existant), terminal à conteneurs, esplanade du Mall.

## 1. Implantation (nouvelles parties seulement)
- Choix : la **rive ouest de la baie de plaisance** (x = 76-77, lignes 19 à 22). Sur la rive sud (ligne 23), des façades regardant l'eau tourneraient le dos à la caméra
  (faces nord invisibles en isométrie) ; à l'ouest, les devantures regardent l'est (face « R » des sprites) : le quai, les terrasses et les enseignes sont visibles, et aucun
  immeuble ne masque la baie (elle est devant eux).
- `FDM_PROM` : quai piéton (6 cases dont deux avancées en pointe, kiosque sur la pointe nord), public : `footprintError` refuse d'y bâtir avec un message clair, la desserte ne le traverse pas.
- `fdmStreet` : rue de desserte x = 74 (lignes 18 à 22), raccordée au chemin de la baie (ligne 23), dans `ruralRoadAt`.
- `FDM_LOTS` : 16 lots marqués au sol (pointillé et équerres dorées, comme les parcelles du port) : rang du quai (x = 75), rue derrière (x = 73), et le long du chemin de la baie (ligne 24).
- `FDM_NPC` : 7 commerces de la ville au démarrage (hôtel de luxe, café du port, yacht-club, restaurant, galerie, joaillier, boutique) — deux appartiennent à des rivaux (`S.npcOwn`) ;
  9 lots restent libres pour le joueur. Cellules PNJ `k: 'fdm'` sauvegardées avec la ville (`ctyPack`), hors des emplois de bureau de la ville.
- `fdmGen` retire les bois de la forêt littorale sur le quai, la rue et les lots (≈ 25 cases de bois, la forêt garde le reste) ; aucun arbre décoratif au hasard sur ces cases (`makeDecor`).
- Sauvegarde : champs facultatifs `fdmV` (1 = quartier présent) et `fdmP` (forces lissées du pôle). Une ancienne `wse-city-v8` (sans `fdmV`) se recharge sans quartier ni rue :
  terrain inchangé (t129, dernière partie). Le pôle des ports de plaisance du joueur s'applique en revanche à toute partie.

## 2. Logique économique : le pôle nautique (`fdmSrc`, `fdmStep`, `fdmMap`)
- Sources : le port de plaisance municipal (pontons et quai) et chacun de tes ports de plaisance. Force = places louées ÷ places × richesse de la clientèle (loyer de marché des places
  ÷ loyer de référence `NAV_R0` : il suit le revenu réel, l'humeur et la rareté), lissée sur 20 jours, plafonnée selon la taille du port (√(places ÷ 90)).
- Intensité d'une case : 1 − Π(1 − force × exp(−distance / 3,2)). Mesuré (ville de départ, marina municipale pleine 90/90) : lot du quai 0,70, rue derrière 0,37, lot éloigné 0.
- Effets, tous de marché :
  - **Fréquentation** (`trafficAt` + `fdmTrf`) : 83/100 sur le quai, 45/100 dans la rue derrière, 0 sur un lot comparable à la même distance de la ville.
  - **Clientèle qui fait le trajet** (`retReach` = max(trajet depuis la ville, pôle)) : hors de la ville, un commerce ne vivait que de 1 / (1 + d / 4) des ménages ; au quai, la clientèle
    du port (plaisanciers, équipages, touristes, habitants aisés) vient sur place.
  - **Part du luxe** dans les rayons d'un commerce généraliste : luxe × (1 + pôle), basique × (1 − 0,4 × pôle).
  - **Panier moyen** (`fdmMk`) : courant et luxe × (1 + 0,25 × pôle × richesse) ; **jamais les biens de base** (prime 1). Appliqué au chiffre d'affaires du magasin et du groupe.
  - **Dépenses des visiteurs** (`S._fdmV`) : bateaux de passage (30 % des places louées × 220 $/j) et touristes (8 par place louée × 35 $/j), × inflation × richesse × cycle du luxe
    (`navCyc().lux`), ajoutés à la demande de luxe (60 %) et de courant (40 %) : argent venu de l'extérieur, rien n'est retiré du budget des ménages. Très sensible à la récession
    (t129 : 66 k$/j en haut de cycle, 31 k$/j au creux).
  - **Valeur du sol** (`lmCalc`, composante « front de mer (marina) ») : commerce + 0,9 × `LM_K.com` × pôle, logement + 0,45 × `LM_K.res` × pôle, bureaux + 0,3 × `LM_K.off` × pôle.
    Le lot du quai vaut 15 900 $/case (commerce) contre 8 650 $ dans la rue derrière et 260 $ sur le lot comparable éloigné (centre-ville : 26 900 $). Marina à moitié vide : 10 070 $.
  - **Loyer de marché** d'un lot (`fdmRent`) : 8 % par an de sa valeur foncière commerciale (318 $/mois sur le quai). À l'échelle des prix fonciers du jeu, c'est une
    différence relative forte (×60 avec un lot de campagne), modeste en valeur absolue face au coût d'une boutique.
  - **Loyers des logements et hôtels** (`reAttr`) : + 0,5 × pôle sur l'attrait (programme « Hôtel de luxe » d'une tour de logements posée au bord de la marina).
- Résultat mesuré (t129, deux maisons de luxe identiques, jours 15 à 40) : 716 675 $ de ventes sur le quai contre 94 880 $ sur le lot comparable éloigné (×7,6) ; prime de panier ×1,26.
  La rue derrière rapporte ≈ 2,9 fois le lot éloigné : l'arbitrage est quai (plus cher, plus fréquenté) / rue derrière / ailleurs.
- La fréquentation suit la marina : flotte de la région divisée par 8 pendant 60 jours → marina 49/90, quai 52/100 au lieu de 83 ; remonte à 83 quand la flotte revient.
- Ton port de plaisance posé ailleurs crée son propre pôle (plafonné par sa taille : 0,57 sur un lot voisin d'un port de 60 places plein).
- Liberté de construire : aucune interdiction ; l'incitation est la fréquentation elle-même. Garde-fous : intensités et richesse bornées (clamp), aucun `rnd()`, `hash` seulement.

## 3. Identité visuelle (rendu 3D procédural, `tools/sprites_procedural/batiments.js`)
Nouveaux sprites (1 case, 396 px de losange source, ramenés à 230 px par case au build ; aucun texte, enseignes peintes par le jeu sur les bandeaux vierges, face du quai) :
- `fdm_promenade` : dallage de pierre calcaire à joints décalés (nouvelle texture `quai`), margelle et bittes d'amarrage côté eau, palmier en fosse à grille de fonte (un par case :
  alignement régulier), lampadaire de style, deux bancs tournés vers l'eau.
- `fdm_kiosque` : kiosque octogonal à ossature gris-vert et toit de zinc, guéridons sous parasols, palmier, lampadaire.
- `fdm_facade_cafe` : maison de quai ocre de 3 étages sur rez-de-chaussée commerçant, volets gris-vert, balcons de fer forgé, tuiles, store marine et écru, terrasse à parasols carrés.
- `fdm_facade_boutique` : immeuble blanc à toit-terrasse (pergola, oliviers), vitrines hautes encadrées de bronze, balcons filants, oliviers en bacs (galerie, joaillier, boutique ;
  aussi **tes** boutiques 1 case posées sur un lot du quai : `vvP2Name`).
- `fdm_hotel` : six niveaux, enduit rosé, soubassement à bossages, balcons filants, marquise, pavillons unis, bassin et parasols sur le toit.
- `yacht_club` : pavillon blanc à étage en retrait, grandes baies, terrasse en teck, parasols marine, mât de signaux (pavillons de couleur, sans lettre).
- `fdm_pieton_{a,b,c}` et `_dos` : promeneur en lin, promeneuse en robe blanche et chapeau de paille, équipier en polo marine ; vues de face et de dos selon le sens de marche
  (cinq promeneurs en aller-retour sur le quai, animation d'affichage seulement).
- Voitures garées : le long du trottoir ouest de la rue du quai (gris, blanc, noir), avec `mbCar` ; aucune sur le quai (t129 : 0 voiture en circulation sur le quai en 400 images).
- Charte (`docs/STYLE_BATIMENTS.md`) : enduits clairs, une couleur d'accent (marine), tuiles et zinc, végétation désaturée ; agrandissement ≤ 1,6 à zoom 1,4 et dpr 2.

## 4. Lisibilité
- Survol d'un lot (ou de tout terrain libre où le pôle dépasse 0,15) : « Front de mer · fréquentation 83/100 · loyer de marché 318 $/mois », sous-titre « Lot libre · valeur du sol ».
- Survol du quai : « Quai du front de mer · Promenade piétonne · fréquentation ». Commerces : nom, « Front de mer », propriétaire ; café, restaurant, joaillier et boutique s'ouvrent
  (« Vendre ici », mêmes règles que les commerces de quartier).
- Fenêtre du port de plaisance (`fdmCard`, colonne Sorties) : fréquentation des lots voisins, bateaux de passage, visiteurs, dépenses par mois, boutiques du quartier (ville / toi).
- Journal : « Front de mer : la fréquentation du quai monte/baisse à N/100 … » au plus une fois par mois, sur un écart de 10 points. Aucun pop-up, rien dans le HUD.

## Captures (Playwright, deviceScaleFactor 2, vitesse 2, `#modesel` masqué ; `tools/capture_fdm.js`)
- Avant (branche de départ, même graine) : `captures/fdm_avant_large.jpg`, `fdm_avant_moyen.jpg`, `fdm_avant_proche.jpg` — rive ouest de la baie couverte de forêt, chemin et port municipal seuls.
- Après : `captures/fdm_apres_large.jpg` (le quartier se lit comme un petit port méditerranéen au bord de la baie, entre forêt et carrières), `fdm_apres_moyen.jpg`,
  `fdm_apres_proche.jpg` (quai à palmiers, kiosque, terrasses, hôtel, yacht-club, lots libres marqués, promeneurs, voitures garées dans la rue).
- Avec tes boutiques : `captures/fdm_apres_boutiques_{large,moyen,proche}.jpg` (maison de luxe sur le quai et boutique de mode dans la rue derrière, façade de quai).
- Survol et fiche : `captures/fdm_survol_lot.jpg` (étiquette « Front de mer · fréquentation · loyer de marché »), `captures/fdm_fiche_marina.jpg` (fenêtre du port de plaisance).
Jugement à l'œil : les façades tiennent la comparaison avec les immeubles HD voisins (même lumière, étages de 3,2-3,3 m) ; l'hôtel de 6 niveaux sert de repère.

## Emprunté (principe) / conçu
Emprunté : un pôle d'attraction (port, gare, centre commercial) crée un flux de clients et se capitalise dans la valeur du sol (rente de situation, modèle de Hotelling / von Thünen).
Conçu pour le jeu : pôle dont la force est le remplissage et la richesse de la marina (donc le marché de la plaisance), effets séparés sur la fréquentation, la clientèle, le panier
et le sol, dépenses de visiteurs sensibles au cycle du luxe, quai orienté pour la caméra isométrique.

## Budget de la version publiable
`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 tools/build_pub.sh` : 16 649 898 octets avant, 16 769 021 après (limite 16 777 216 ; marge 8 ko). Sprites du quai à 230 px par case
et encodés en WebP `method=6` (`P2_FDM`, `WSE_FDM_PXCASE`). La marge est mince : toute addition future doit être compensée.

## Tests (lancés un par un, branche `front-de-mer`)
t129 14 PASS · t01 7 · t05 6 · t44 45 · t96 19 · t98 30 · t120 20 · t124 16 · t125 18 · t99 10 · t58 28 · t123 22 — 0 FAIL.
Adaptés : t99 (inventaire HD : raison écrite pour les sprites du quai, `tools/audit_hd.js`). Corrigés dans le jeu en route : commerces du quai exclus des emplois de bureau (t44 :
rapport emplois/actifs) ; la boutique du quai s'appelle « Boutique du port » (t98 : un nom de service ne doit pas désigner un autre sprite).

## Reste imparfait
- Le port de plaisance municipal (capitainerie, atelier) reste dessiné en vectoriel par le Nautisme : il contraste avec les façades HD voisines (domaine Nautisme).
- La marina municipale est pleine dès le départ (flotte de la région > places) : le pôle est au maximum en début de partie ; il ne baisse qu'en récession profonde ou si la flotte chute.
- Les dépenses des visiteurs entrent dans la demande de toute la ville : les boutiques du quai les captent par leur fréquentation et leur clientèle, pas par un circuit réservé.
- Le loyer de marché et la valeur du sol suivent l'échelle foncière du jeu (faible face au coût des bâtiments) : l'arbitrage passe surtout par la clientèle.
- Les commerces de la ville du quai ont une zone de chalandise d'habitants presque vide (`bshZone`) : y référencer ses produits rapporte peu ; les rivaux n'y construisent pas encore.
- Pas de vues 4 directions (les façades regardent toutes le quai, à l'est) ; promeneurs sans animation de jambes ; pas de restaurant ni de galerie du joueur (types inexistants) :
  le joueur y pose ses maisons de luxe, boutiques de mode, pharmacies, petits marchés, et peut faire d'une tour de logements un hôtel de luxe.
