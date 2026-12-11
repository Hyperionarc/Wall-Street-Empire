# Gameplay de l'usine : décisions

Synthèse de deux recherches (jeux d'optimisation ; simulations pédagogiques de supply chain) et des demandes de Rémy. Complète `ARCHITECTURE.md` (qui dit comment le construire) : ici, **ce qu'on y joue et pourquoi c'est jouissif**.

## 1. Boucle de jeu

Observer (où ça bloque ?) → faire une hypothèse (« et si je change cette pièce ? ») → changer → **voir et sentir la conséquence tout de suite** → refaire. Le carnet de commandes volatil remet la pression chaque mois : une usine jamais « finie ».

Trois écrans :

| Écran | Rôle | Ce qu'on y fait |
|---|---|---|
| **Usine** (3D, navigable) | Voir le flux | Repérer le goulot, les files, les ruptures, les camions ; sélectionner une machine |
| **Atelier** (le garage) | Régler une machine de près | Changer ses pièces, comparer avant/après |
| **Direction** (panneau mensuel) | Piloter | Carnet, stock, trésorerie, équipes, RH, achats, bureau d'études |

## 2. L'atelier : le garage façon Need for Speed

Sélectionner une machine l'amène de près (caméra, éclairage de garage). Chaque emplacement de pièce propose 2 à 4 options. Barres de performance : **cadence, fiabilité, qualité, énergie, bruit, entretien, coût**. L'ancienne valeur reste en fantôme derrière la nouvelle, avec le delta en vert ou rouge. **Chaque amélioration a un compromis** (plus de puissance : plus d'énergie et d'usure).

- **Couleur : gratuite**, sans effet sur la performance (carrosserie, accents).
- **Déblocage par paliers** (niveau d'usine, bureau d'études, trésorerie) : jamais quinze leviers d'un coup.
- Un clic d'annulation et une simulation à blanc : changer d'avis ne coûte rien tant qu'on n'a pas validé.

| Machine | Pièces | Effets |
|---|---|---|
| **Robot** | longueur du bras, servomoteur, préhenseur, caméra de contrôle, logiciel de pilotage (dont assistant IA) | portée et cadence, précision, régularité, énergie, entretien qualifié |
| **Presse à injecter** | tonnage, vis, refroidissement du moule, changement rapide de moule, chauffage | cycle, qualité, énergie, temps de changement de série |
| **Granuleuse** | extrudeur, filtration, refroidissement | débit, pureté, énergie |
| **Contrôle** | caméra, éclairage, logiciel de détection | taux de rebuts détectés, fausses alertes |
| **Emballeuse** | cadence, formats | débit, flexibilité |

## 3. Première usine : la plasturgie

Pétrole (naphta) → usine à granulés → presses à injecter + moules → contrôle → emballage.

- **Bureau d'études** : ingénieurs et dessinateurs spécialisés (recrutement ciblé), logiciel de CAO, assistant IA de conception (on évite le nom d'une marque). Il conçoit les **moules** : coût, délai, durée de vie en coups. Plus de bureau d'études = plus de références, mais des moules à stocker et à changer.
- **Ruptures** : le pétrole et la résine ont un prix spot, des délais, des saisons de tension, des chocs. Local contre import (+35 % de prix, 3 jours), stock de sécurité, contrat.
- **Matrice** : matières premières et produits intermédiaires viennent des données du jeu (GOODS / RECIPES), branchées ensuite.
- Plus tard : vêtements, puis voitures (haute complexité).

## 4. Dix règles de gameplay (issues de la recherche)

1. **Le goulot se déplace** : le corriger en fait apparaître un autre (Factorio).
2. **Stabiliser, puis perturber** : le carnet volatil est la perturbation ; une usine bien réglée absorbe ~80 % des chocs, pour que le réglage soit récompensé (Anno).
3. **Un micro-objectif par mois + un grand objectif visible** (Dyson Sphere Program).
4. **Puzzle spatial** : emplacements limités ; la disposition change les distances.
5. **Déterminisme lisible** : aucune règle opaque ; tout résultat s'explique en un clic.
6. **Score à plusieurs axes** : coût unitaire × délai × taux de service, avec histogramme des autres joueurs (Opus Magnum).
7. **Motivation intrinsèque** : pas de récompense pour optimiser ; l'écart à son meilleur résultat suffit.
8. **Regarder tourner la machine** : la 3D doit être belle à regarder.
9. **Refactoring peu coûteux** : reconfigurer entre deux mois, avec simulation à blanc.
10. **Difficulté liée à l'échelle** : la volatilité croît avec la capacité installée.

## 5. Le plaisir immédiat (« juice »)

Par ordre de réalisation : 1) compteurs qui montent avec avant/après fantôme ; 3) seuil franchi (100 % de service : lumières en cascade, camion qui part) ; 6) alerte courte et fausse sur la machine affamée ; 2) **onde « le goulot saute »** (la file se vide, les palettes accélèrent, tintement) ; 5) nappe sonore de production dont les couches s'ajoutent par machine active ; 4) chaîne sans accroc ; 7) rembobinage du mois, export GIF. Curseur « intensité du juice » obligatoire (un son répétitif devient vite pénible). *Les moments « goulot qui saute » et « seuil franchi » sont des extrapolations de conception, pas des faits sourcés.*

Retours visuels : machines vertes, ambre, rouges avec l'icône de cause ; files qui s'allongent devant le goulot ; badge « le goulot coûte X €/mois » ; courbes de stock fiables ; histogramme partant de zéro.

## 6. Pédagogie et notation

Huit concepts à faire ressentir : effet coup de fouet ; loi de Little ; goulot et théorie des contraintes ; attente non linéaire avec l'utilisation ; point de commande et stock de sécurité ; lean (juste-à-temps fragile) ; TRS ; capacité contre demande volatile.

Notation équitable : **mêmes graines pour tous**, score **relatif à une politique de référence** (« meilleure solution connue », jamais « optimum mathématique ») moyenné sur plusieurs graines, plus taux de service et robustesse ; équipe témoin « ne rien faire » ; **débrief** qui dévoile la vraie demande ; classement en percentile ; défis contraints (zéro robot, budget fixe).

## 7. Pièges

Opacité des causes ; démarrage lent et interface écrasante ; treadmill sans règle nouvelle ; échec qui s'auto-aggrave (toujours un levier de rattrapage) ; tableur et micro-gestion ; boîte noire et hasard injuste (en école).

## 8. Sources et limites

Rapports de recherche (hors dépôt) : jeux d'optimisation et simulations pédagogiques ; sources ouvertes citées (Opus Magnum, Mini Metro, Mini Motorways, Factorio FFF #332, Game Dev Tycoon, Littlefield, Beer Game, etc.). **Reddit n'a pas pu être consulté** : `robots.txt` de Reddit interdit toute exploration automatisée (`Disallow: /`), les outils le refusent, et ses miroirs ont échoué. Le classement des jeux recommandés vient de 5 fils des forums Steam de Factorio (biais : « jeux comme Factorio »). Si Rémy colle des fils Reddit, on les ajoute ici.

## 9. Suite

1. Préréglage `plasturgie` (postes, matières, moules) avec la 3D existante.
2. Atelier : sélection d'une machine, barres avant/après, couleurs, pièces du robot et de la presse.
3. Bureau d'études et moules ; ruptures de matières ; puis score et graines.
