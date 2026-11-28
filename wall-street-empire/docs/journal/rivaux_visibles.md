# Journal : Rivaux visibles (décision de Rémy : « TRANSPARENCE TOTALE »)

Responsabilité : chaque société rivale existe sur la carte par de vrais bâtiments que le joueur peut ouvrir, et son activité est entièrement lisible (sans condition, sans espionnage payant).

## Livré (branche `rivaux-visibles-2`, suite de `rivaux-visibles`)

1. **Vraies fermes rivales.** Les fermes d'un rival agriculteur ou d'un producteur local sont de vrais bâtiments de ferme posés sur la grille : mêmes types, sprites, emprises 3×3 extensibles et annexes que les fermes du joueur (`fwheat`, `fcorn`, `fvine`…, et maintenant les élevages `fcattle`, `fchicken`… des éleveurs locaux). La cellule porte `owner` (id du rival, ou `lc:<bien>` pour un producteur local) et `ownerName`.
   - Pose : `rvfPlace` (le site le plus riche en terre de la culture, près des autres fermes du propriétaire, départage par `hash()`). Élevage : prairie libre sans gisement, à 10–20 cases de la ville, loin des bords. Agrandissement : `rvfGrow` (même plan que « Agrandir la ferme », terre libre, au plus `RVB_AMAX` = 160 cases). Au plus `RVB_CAP` = 48 fermes rivales.
   - Les IA décident comme avant (`rivCasteAct` côté agriculteur, entrée et croissance des producteurs locaux dans `stepLocalMarket`) ; seule la traduction de la décision change : une vraie pose au lieu de parcelles peintes. Le tirage `rnd()` qui choisissait la case est conservé (le flux commun n'est pas décalé) ; tout le reste est déterministe par `hash()`.
   - Les fermes rivales ne sont pas au joueur : `eachBuilding`, `eachBiz`, la sauvegarde des cases, le classement et la télémétrie les ignorent.
   - Journée (`rvfStep`) : mêmes facteurs que les fermes du joueur (surface, fertilité, teneur, saison, sécheresse, desserte), sans bonus de caste ni technologie ; salaires et entretien calculés en lecture. Aucun effet sur l'offre du marché local : la capacité du producteur local reste `S.npcSup` (élasticités, première nécessité et castes inchangées).
2. **Ouvrir une ferme ou une usine rivale.** Double-clic ou « Ouvrir » : la fenêtre des fermes/usines du joueur (scène isométrique simplifiée avec employés, indicateurs, ligne de production intrants → atelier → produits, chaîne amont/aval) en lecture seule (classe `rvro` : seul l'onglet Intérieur, aucun levier ; une action forcée est sans effet). En-tête « FERME DE BLÉ · MEGA MART », sous-titre « Ferme de Mega Mart · Rival IA · lecture seule ». Usines rivales (`r.fab`, posées sur des cases de la ville) : même fenêtre par un bâtiment de substitution (`rvFabProxy`).
3. **Transparence totale.** Menu > Sociétés > Concurrents, fiche de chaque rival : « Chaîne et production · N bâtiments » (dépliable, sans pop-up) : bâtiments (fermes, usines, immeubles en ville) avec « Voir » (centre la carte) et « Ouvrir » ; produits (prix, qualité, marque, ventes/j) ; fournisseurs et clients ; stocks, BFR, trésorerie, dette. Carte « Producteurs locaux » avec leurs fermes. Survol d'un bâtiment rival : « Ferme de X · Rival IA » + type, surface, production, à qui il vend, en une ligne. Fanion aux couleurs du propriétaire dessiné en code (aucune image).
4. **Prendre des ressources.** Les fermes rivales (`rf:<id>`) et les usines rivales (`rv:<id>`) entrent dans `supplierList` : cartes fournisseurs (filtre « Rivaux et producteurs locaux », ville « Sur la carte », prix, qualité, capacité disponible = récolte du jour, propriétaire, paiement comptant). Livraison par la logistique existante (`supOffer`, fret à la distance), paiement comptant au rival (`rvfPay`). Bouton « Acheter sa récolte pour mes usines » dans la fenêtre de la ferme. Les rivaux achètent chez toi par le marché local comme avant (`S.rv.inD`, part `rivMe`).
5. **Sauvegarde.** Champ facultatif `rvb` ([x, y, type, w, h, propriétaire, jour]). Ancienne sauvegarde avec `S.npcFarm` : `rvbMigrate` transforme les parcelles d'un même exploitant en vraies fermes là où une emprise tient (au moins la moitié sur ses terres), le reste reste peint comme avant, rien n'est perdu. Faillite et rachat : `rvbTransfer` (vers le repreneur, vers toi si tu rachètes les actifs, sinon vers le producteur local).

## Captures (deviceScaleFactor 2, `WSE_SHOTS=docs/journal/captures node tools/tests/run.js t130`)

- `captures/rivaux_1_carte.jpg` : ferme de blé de Mega Mart (3×3, grange, silo, fanion orange) au bord d'une route, en pleine campagne.
- `captures/rivaux_2_ferme.jpg` : sa fenêtre ouverte, « FERME DE BLÉ · MEGA MART · Rival IA · lecture seule », scène avec ouvriers et tracteur, indicateurs Production / Surface (ha, cases en info-bulle) / Effectif / Recettes / Coûts / EBE ; un seul onglet.
- `captures/rivaux_3_chaine.jpg` : Concurrents > Mega Mart > « Chaîne et production · 9 bâtiments » : ferme de blé, vignoble, usine de whisky (Voir / Ouvrir), immeubles en ville, table des produits.
- `captures/rivaux_4_fournisseur.jpg` : fiche d'un magasin du joueur, sélecteur de fournisseur filtré sur les rivaux : « Usines de Mega Mart · rival », Sur la carte, prix 51,51 $, qualité 67, capacité 6 u/j, paiement comptant.
- `captures/rivaux_5_usine.jpg` : usine de whisky de Mega Mart ouverte en lecture seule (scène d'atelier avec employés, capacité, intrants servis, coût de revient).
- `captures/rivaux_6_elevage.jpg` : élevage de bovins d'un producteur local (fanion gris), près d'une route.

## Emprunté comme principe / conçu ici

Principe (Capitalism Lab) : les concurrents possèdent des installations visibles et sont des fournisseurs possibles. Conçu ici : transparence totale sans espionnage, fenêtres en lecture seule réutilisant les nôtres, producteurs locaux nommés sur la carte, migration des parcelles peintes, fanion dessiné en code.

## Reste imparfait

- La production d'une ferme rivale suit la formule des cultures ; pour un élevage elle suppose un troupeau plein (pas de croissance du cheptel comme `liveStep`) : c'est une borne haute de ce qu'on peut lui acheter.
- La légende de la scène compte les ouvriers visibles (« 8 ouvriers ») alors que l'indicateur Effectif donne l'effectif réel (24) : même comportement que pour les fermes du joueur.
- Les usines rivales restent posées sur des cases de la ville (bâtiment de substitution), pas sur un vrai type `f1/f2/f3` de la grille ; les magasins des rivaux ne sont listés que par leur part de marché et leurs immeubles.
- Le nom d'un éleveur local sans entrée `LOCAL_CO` est générique (« Heartland Lait cru »).
- Tests préexistants en échec, identiques sur la base 8cf71dc (sans ce travail) : t87 (« une cinquantaine de bâtiments », 64 trouvés), t88 (têtes de bétail), t89_fermes_obstacles (lignes du devis).

## Tests (sorties réelles, un fichier à la fois)

t130 18/18 · t01 7/7 · t05 6/6 · t44 45/45 · t86 16/16 · t87 17/18 (échec préexistant) · t89 40/41 (échec préexistant) · t96 19/19 · t97 12/12 · t98 30/30 · t102 35/35 · t123 22/22 · t88 18/19 (échec préexistant).
Variante publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64 tools/build_pub.sh`) : 16 476 168 octets (< 16 777 216).
