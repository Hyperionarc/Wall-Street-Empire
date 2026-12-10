# Usine supply chain : architecture

Document de décision pour la couche « usine » de Wall Street Empire. Il s'appuie sur le code présent dans `tools/usine3d/` et sur `game.template.html` (GOODS, RECIPES, PRODUCTS, PLAN_DIM, vue immersive). Tous les coefficients cités sont des hypothèses de jeu à calibrer.

## 0. Les quatre décisions qui structurent tout

1. **Deux horloges séparées.** Le *mois* est l'unité de jeu et de comptabilité (22 jours ouvrés, calculés par un modèle pur, arithmétique). La simulation à événements discrets (DES) ne sert plus de vérité minute par minute : elle devient un **oracle de capacité** (« avec cette configuration, la ligne sort X pièces par jour, goulot Y, taux d'arrêt Z »), appelé sur 3 jours simulés et mis en cache par configuration.
   Raison mesurée : simuler un mois entier en DES coûte 0,2 s (bois, textile), 0,8 s (mécanique), 2,7 s (liquides), 5,1 s (alimentaire). C'est trop lent pour chercher un optimum, et cela oblige à afficher des vitesses « 3600x ».
2. **La 3D montre une « journée type du mois »** à vitesse lisible, dans l'état réel de l'usine (niveaux de stock, postes en panne, postes en rupture). Elle n'est pas le calcul, elle en est l'illustration fidèle. Plus aucun multiplicateur de vitesse à l'écran.
3. **État = un objet JSON, logique = fonctions pures** `(état, décision) → état`. C'est ce qui rend possibles la sauvegarde, le rejeu à graine fixe, la notation en école, l'optimiseur et les tests sans navigateur. `carnet.js` actuel (fermetures, état caché) doit être remis sous cette forme.
4. **Un seul arbre de leviers déclaratif** (`leviers.js`) alimente à la fois le modèle, l'interface « arbre de conséquences », les infobulles et l'optimiseur. On n'écrit pas la même règle à quatre endroits.

## 1. Principe directeur et boucle de jeu

Boucle d'un mois : **observer** (carnet, stocks, goulot, trésorerie) → **formuler une hypothèse** (« le goulot est aux finitions ») → **régler** un levier → **lire la conséquence** au mois suivant, y compris celles qu'on n'attendait pas (le goulot s'est déplacé, le stock de tissu ne suit plus, la trésorerie a plongé).

Ce qui en fait une optimisation « à la SimCity » :
- **Tout se tient.** Chaque levier touche au moins trois grandeurs (débit, trésorerie, risque), dont une en différé. Il n'existe pas de réglage gratuit.
- **Le problème bouge.** La demande varie, les fournisseurs ont des saisons, les machines vieillissent. Une configuration optimale en mars ne l'est plus en août.
- **Le retour en arrière a un prix** : revendre une machine rapporte 55 % de son prix, licencier coûte 1,5 mois de salaire, brader le stock détruit de la marge.
- **Le tâtonnement est outillé** : la carte « Et si ? » existante devient un simulateur avant/après sur trois mois, pour apprendre sans tout casser.

Rôle pédagogique : chaque notion du cours a un endroit visible où elle se manifeste (goulot, en-cours, stock de sécurité, point de commande, taux de service, BFR, TRS, effet coup de fouet). Les leviers se débloquent par niveaux (4 leviers au niveau 1, tous au niveau 3) pour éviter le mur de paramètres.

## 2. Modèle de données

### 2.1 Entités (toutes sérialisables)

| Entité | Champs utiles | Source |
|---|---|---|
| **Article** | `id`, `type` (matière / intermédiaire / fini), `valeur` (€ par unité), `péremption` (mois, facultatif), `volume` (unités par palette) | GOODS (`base`, `grp`), RECIPES, PRODUCTS (`ref`) |
| **Nomenclature** | quantité de chaque entrant par unité finie = `in[i] / out` | PRODUCTS[k].in, RECIPES[k].in |
| **Fournisseur** (1 à 3 par article acheté) | `prix`, `délai` (jours), `fiabilité` (part livrée à l'heure), `saison[12]` (disponibilité de récolte), `lot minimum`, `mode` : contrat / spot / import | table par défaut selon `grp` et famille (voir 2.3) |
| **Stock** (un par article) | `niveau`, `max` (surface), `point de commande`, `quantité de commande`, `stock de sécurité`, `coût de possession` (% valeur par mois), lots datés si péremption | réglages du joueur |
| **Commande fournisseur** | article, quantité, fournisseur, jour d'arrivée, prix figé | créée par la politique de réappro ou à la main |
| **Tronçon** | sous-ensemble de postes du preset entre deux stocks, avec ses équipes (1x8, 2x8, 3x8) | preset (`decouple: ['wash']`) |
| **Poste** | ceux du moteur : `ct, cv, servers, buffer, mtbf, mttr, yield, operators` + `robot`, `âge`, `entretien` | presets existants |
| **Camion** | entrant : une commande reçue ; sortant : `capacité`, `départs par jour`, coût par départ | dérivé des flux |
| **Carnet** | commandes du mois, retard (backlog), prévision du mois suivant, événement | `carnet.js` |

**Flux d'une journée** (modèle pur, dans cet ordre) : réceptions fournisseurs → pour chaque tronçon, production = min(capacité de l'oracle, matière disponible / nomenclature, place dans le stock aval) → expédition = min(stock fini, retard + commandes du jour, capacité des camions) → réappro automatique si un stock passe sous son point de commande → écritures de trésorerie.

**Stock intermédiaire.** Deux niveaux, à ne pas confondre dans l'interface :
- l'**en-cours** entre deux postes (le `buffer` du moteur, quelques lots, visible sur le convoyeur) : il absorbe la variabilité des cadences ;
- le **stock de découplage** entre deux tronçons (par exemple tissu coupé avant couture, pièces lavées avant repassage) : il vit dans le modèle mensuel, se compte en jours de couverture, coûte en possession et permet de faire tourner l'amont en 3x8 et l'aval en 2x8. C'est lui, le « stock de produits intermédiaires » demandé.

**Rupture.** Quand une matière manque, le tronçon s'arrête pour la part non couverte. Le joueur choisit sa politique à l'avance : attendre, ou **import d'urgence** automatique (prix x1,35 ; délai 3 jours). Le coût unitaire réel du mois s'écarte du coût prévu : c'est l'écart « prévu / réalisé » que Rémy veut voir, il a sa ligne dans le bilan mensuel.

### 2.2 Ce qu'il faut changer dans `carnet.js`

À garder : demande saisonnière + choc persistant + événements, prévision brouillée, bradage, mouvements ponctuels.
À changer :
1. **État sérialisable** : sortir `C` des fermetures ; `creer(scénario) → état`, `jour(état, prod, …) → état`.
2. **Demande injectable** : `demande(mois) → { commandes, prévision, événement }`. En autonome, le générateur à graine actuel ; dans le jeu, les ventes réelles du produit et le cycle macro (`cycPhase()`).
3. **Matière payée à la réception, pas à la production.** Aujourd'hui `materials = prod x coût` : aucun stock de matière, donc aucun BFR. Ce point est le cœur de la demande.
4. **Flux aléatoires séparés** (demande, appro, pannes, social) : aujourd'hui un seul générateur sert au mois et au jour, et `forecastNext` utilise un bruit indépendant de la graine. Sans séparation, une décision du joueur décale tous les tirages et deux étudiants ne vivent plus le même scénario.
5. **Retard** : remplacer les 20 % perdus forfaitaires par un délai promis ; au-delà, pénalité puis annulation. Paramètre unique `patience` (en mois).
6. **Expédition bornée par les camions** et prix de vente fourni par l'adaptateur (PRODUCTS.ref ou cours du jeu).

### 2.3 Dérivation automatique depuis le jeu

Un script de construction (`extraire.mjs`) lit les trois tables dans `game.template.html` et écrit `donnees/jeu.json`. Puis `jeu.js : depuisJeu(produit) → scénario` :
- organisation : `mapping.json` (déjà fait, 100 % des produits couverts, défaut mécanique) ;
- nomenclature : `in / out` du produit. Un entrant `grp: 'raw'` est une matière ; un entrant `grp: 'comp'` est un intermédiaire **acheté** par défaut, ou **fabriqué sur place** si le joueur ajoute le tronçon amont (sa recette est dans RECIPES : tissu = 3 coton pour 4). Profondeur limitée à un niveau ;
- prix : `ref` pour le fini, `base` pour les entrants. Exemple T-shirt : 3 tissus (26) pour 6 pièces à 28, soit 13 de matière par pièce ;
- fournisseurs par famille : agricole (coton, caoutchouc, blé, sucre, raisin, colza…) = saison de récolte marquée, délai 10 j, fiabilité 85 % ; minier = stable, délai 15 j, fiabilité 92 % ; composant = délai 5 j, fiabilité 95 % ; import = toujours disponible, +35 %, 3 j ;
- cadences physiques : celles du preset (elles sont réalistes), mises à l'échelle par un seul facteur de volume.

**Piège d'échelle.** Les unités du jeu (24 unités par jour pour une f1) et celles des presets (9 000 pièces par jour) n'ont rien à voir. Décision : l'usine rend au jeu des grandeurs **relatives** (débit / débit nominal, coût unitaire / coût nominal) et des flux de trésorerie remis à l'échelle du bâtiment. On ne touche pas à l'équilibrage du jeu.

## 3. Arborescence de conséquences

### 3.1 Les leviers

Délai : I = immédiat, M+1 = effet au mois suivant, etc.

| Levier | Bénéfices | Coûts | Risques | Effets de bord | Délai |
|---|---|---|---|---|---|
| **Robotiser un poste** | cadence x1,8 ; régularité ; salaires du poste -75 % | capex 140 k€ par cellule ; énergie ; technicien de maintenance qualifié (salaire x1,6, rare) | pannes plus longues sans technicien ; rigidité au changement de série | licenciements (indemnités, climat social, risque de grève) ; goulot déplacé en aval ; en-cours qui gonfle devant le poste suivant | installation M+1, rodage M+2 (cadence 70 %) |
| **Ajouter une machine** | capacité du poste ; redondance en cas de panne | capex ; opérateurs ; entretien ; surface | inutile hors goulot (déjà testé : la marge baisse) | déplace le goulot | livraison M+1 |
| **Retirer, revendre une machine** | trésorerie immédiate (55 % du prix, moins avec l'âge) ; charges en baisse | perte comptable ; indemnités si postes supprimés | capacité perdue si la demande repart ; rachat au prix fort | climat social | I |
| **Salaire, prime** | productivité, absentéisme et rotation en baisse | masse salariale | effet de cliquet : baisser ensuite dégrade fortement le climat | qualité des postes manuels | M+1 |
| **Congés, formation** | polyvalence (un opérateur couvre deux postes), rebuts en baisse | heures non productives pendant la formation | départ des gens formés si le salaire est sous le marché | flexibilité face aux pannes | M+2 |
| **Intérim, heures supplémentaires** | capacité tout de suite, sans engagement | coût horaire x1,5 (intérim) ou x1,25 (heures sup.) ; rendement intérim 80 % | qualité ; fatigue au-delà de deux mois | climat si l'intérim devient permanent | I |
| **Embaucher, licencier** | ajuster l'effectif au carnet | embauche 0,4 mois de salaire, licenciement 1,5 mois | grève si licenciements répétés | montée en compétence sur deux mois | M+1 |
| **Équipes 1x8, 2x8, 3x8** | capacité sans capex | majoration de nuit +20 % ; énergie ; encadrement | usure : pannes plus fréquentes ; moins de créneaux d'entretien | consommation de matière en hausse, stocks à redimensionner | M+1 |
| **Tampon entre postes** | absorbe les micro-arrêts, débit en hausse | en-cours immobilisé ; surface | masque les problèmes de qualité ; défauts découverts tard | délai de traversée allongé | I |
| **Stock de découplage** | amont et aval indépendants (équipes différentes, panne absorbée) | possession 2 % par mois ; trésorerie | péremption ; obsolescence si la demande chute | BFR | I |
| **Stock de sécurité matière** | moins de ruptures | trésorerie ; possession ; péremption | surstock si la demande baisse | BFR | selon délai fournisseur |
| **Appro : contrat, spot, import** | contrat : prix -8 %, priorité de livraison ; spot : souplesse ; import : disponible hors saison | contrat : volume ferme (payé même sans besoin) ; spot : prix volatil ; import +35 % | contrat trop gros en creux de demande ; spot introuvable en pénurie | coût unitaire réel contre prévu | contrat M+1, spot = délai, import 3 j |
| **Stock de fini, bradage** | livrer les pics ; bradage = trésorerie immédiate | possession ; remise (40 % vide tout) | image prix si bradages répétés (la demande à plein tarif baisse un peu) | marge du mois | I |
| **Contrôle qualité** | moins de retours clients et de pénalités | poste et temps de cycle ; rebuts visibles plus tôt | devient goulot si sous-dimensionné | matière consommée par les rebuts | I |
| **Entretien préventif ou curatif** | préventif : pannes divisées par 2 à 3, arrêts planifiés | préventif : 4 à 6 % de capacité en arrêts programmés + coût fixe | curatif : pannes longues, pic de retard | durée de vie et valeur de revente des machines | M+1 |

### 3.2 Présentation dans l'interface

Un panneau « Conséquences », ouvert dès qu'on survole ou prépare une décision. Il réutilise le mécanisme de la carte « Et si ? ».

```
Robotiser « Couture du corps » (14 postes → 8 cellules)
├─ Tout de suite      trésorerie −1,12 M€ · 12 postes supprimés : indemnités −216 k€
├─ Mois +1 à +2       rodage : cadence 70 % · retard estimé +9 000 pièces
├─ Régime établi      sortie +18 % · salaires −31 k€/mois · énergie +4 k€/mois
│   └─ Le goulot passe aux « Finitions » : sans +2 postes, le gain tombe à +5 %
├─ Risques            panne longue 1 mois sur 5 sans technicien · climat social 72 → 55
└─ Retour sur investissement : 26 mois (11 mois si finitions renforcées)
```

- La **structure** de l'arbre (branches, libellés, explications) est statique, dans `leviers.js`.
- Les **chiffres** viennent de `etSi(état, décision, { mois: 3, graines: 5 })` : deux simulations pures, avant et après, sur les mêmes graines, différences ventilées par cause.
- Chaque branche est cliquable : elle sélectionne le poste ou le stock concerné dans la 3D et propose la décision complémentaire (« renforcer les finitions »). C'est ce chaînage qui fait l'arborescence navigable.
- Après coup, le **bilan du mois** reprend le même arbre avec le réalisé en face du prévu.

## 4. Événements et volatilité

| Événement | Effet | Préavis | Parade |
|---|---|---|---|
| Mauvaise récolte, rupture matière | fournisseur à 30–60 % pendant 1 à 3 mois | 1 mois (bulletin), aucun en mode difficile | stock de sécurité, second fournisseur, import |
| Hausse de prix matière | +15 à +40 % en spot | dans le mois | contrat, stock |
| Panne majeure | un poste à l'arrêt 3 à 10 jours | aucun ; probabilité affichée, liée à l'âge et à l'entretien | préventif, redondance, tampon |
| Grève | usine à 0–50 % pendant 2 à 8 jours | préavis de 1 mois ; la jauge de climat social prévient | salaire, dialogue, étalement des licenciements |
| Pic de commandes | +30 % un mois | prévision commerciale (±8 %) | stock de fini, intérim, heures sup. |
| Creux, client perdu | −28 % deux mois | idem | réduire les équipes, revendre, brader |
| Retard de transport | une livraison décalée de 2 à 6 jours | aucun | stock de sécurité |

**Équité et rejouabilité.**
- Un scénario = `{ produit, graine, durée (12 ou 24 mois), niveau, calendrier d'événements }`. Le calendrier **exogène** (récolte, prix, demande, transport) est tiré une fois à la création, par flux aléatoires séparés : tous les étudiants d'une promotion vivent exactement le même monde.
- Les événements **endogènes** (panne, grève) utilisent un nombre tiré d'avance par mois, comparé à une probabilité qui dépend de l'état du joueur. Même chance pour tous, conséquences différentes selon les choix.
- Le journal des décisions `[(mois, décision)]` + la graine suffisent à rejouer une partie à l'identique : c'est la pièce justificative de la note, vérifiable côté enseignant.
- En mode école, le jeu est **tour par tour** (« Valider le mois ») : même nombre de mois pour tous, pas d'avantage à la vitesse de clic.

## 5. Indicateurs, infobulles, score

Chaque indicateur est déclaré une fois (`kpi.js`) avec quatre textes : définition, formule avec les chiffres du moment, cible et sa provenance, quoi faire. Plus jamais de « 32 % » sans dénominateur.

| Indicateur | Formule | Exemple d'infobulle |
|---|---|---|
| Taux de livraison du carnet | livré / (commandes du mois + retard reporté) | « 6 400 pièces livrées sur 20 000 à livrer ce mois-ci (18 500 commandées + 1 500 de retard) : 32 %. Cible 95 %. » |
| Retard (backlog) | commandes non livrées, en pièces et en jours de production | « 3 200 pièces, soit 0,4 jour de production. Annulées après 2 mois. » |
| Rotation des stocks | consommation du mois / stock moyen ; affichée aussi en jours de couverture | « 11 jours de tissu en stock ; délai fournisseur 10 jours. » |
| BFR | stocks (matière + en-cours + fini) + créances clients − dettes fournisseurs | « 410 k€ immobilisés, dont 60 % en tissu. » |
| Trésorerie | solde et prévision à 3 mois | « Découvert prévu en mai : livraison de la machine. » |
| TRS (OEE) | disponibilité x performance x qualité du poste goulot | « 71 % = 88 % x 85 % x 95 %. Première perte : pannes. » |
| Coût unitaire | (matière + main-d'œuvre + énergie + entretien + amortissement + possession) / pièces bonnes ; prévu contre réalisé | « 6,90 € contre 6,20 € prévus : +0,50 € d'import d'urgence. » |
| Marge | résultat du mois / chiffre d'affaires | idem, ventilée |

### Score contre optimum

- **Critère** : résultat cumulé sur la durée du scénario + valeur de revente des machines + stocks valorisés au coût − pénalités de service. Faillite (découvert au-delà du plafond) = fin de partie.
- **Score** = (résultat du joueur − résultat « ne rien toucher ») / (résultat de référence − résultat « ne rien toucher »), en %.
- **Référence** : il n'y a pas d'optimum démontrable pour un tel problème. On parle de **meilleure solution connue**, obtenue par recherche. Deux variantes :
  - *optimum robuste* : la meilleure **politique fixe** (configuration + règles de réappro) en moyenne sur 20 graines, sans connaître l'avenir. C'est le 100 % ; un bon joueur qui s'adapte mois par mois peut le dépasser, c'est voulu et motivant ;
  - *optimum clairvoyant* : meilleure suite de décisions en connaissant la graine. Borne haute, affichée à l'enseignant seulement.
- **Recherche** (`optimiseur.mjs`, hors ligne sous Node) : descente coordonnée par coordonnée sur les leviers discrets, redémarrages aléatoires, élimination progressive (peu de graines d'abord, plus pour les finalistes). Grâce à l'oracle en cache, une évaluation de 12 mois coûte quelques millisecondes une fois la configuration connue ; le coût réel est le nombre de configurations distinctes (environ 50 à 100 ms chacune). Les références de chaque scénario sont **précalculées à la construction** et livrées comme données.

### Offres payantes

| Offre | Ce qu'elle fait | Score attendu |
|---|---|---|
| **Réglage standard automatique** | applique les formules du cours : dimensionnement au takt à 85 % de charge, stock de sécurité = z x σ x √délai, point de commande, 2x8, pas de robot. Calcul instantané, sans recherche. | 65 à 80 % |
| **Optimum total** | applique la politique de l'optimum robuste du scénario, avec l'arbre de conséquences pour expliquer chaque choix. | environ 100 % |

Les deux sont désactivées (ou rendues visibles dans la note) en mode école. Le réglage standard a une valeur pédagogique propre : il montre ce que donnent les formules, et ce qu'elles laissent sur la table.

## 6. Architecture logicielle

### 6.1 Modules

```
tools/usine3d/
  engine/            moteur Factory Skill (amont) : des, kit, look, world       [garder]
  modele/            PUR, sans navigateur, testé sous Node
    etat.js          créer, sérialiser, jour(), mois() : flux, stocks, tréso   [nouveau, ~350 l.]
    carnet.js        générateur de demande, retard, bradage                    [réécrire en pur, ~120 l.]
    appro.js         fournisseurs, commandes, réceptions, import               [nouveau, ~200 l.]
    leviers.js       table des leviers + effets + textes de l'arbre            [nouveau, ~300 l. ; absorbe MACH, ROBOT, hrEffects]
    oracle.js        cache autour de FS.forecast, par tronçon                  [nouveau, ~80 l.]
    kpi.js           indicateurs, textes d'infobulle, score                    [nouveau, ~150 l.]
    jeu.js           depuisJeu(produit) → scénario                             [nouveau, ~120 l.]
  ui/                temps.js (barre mensuelle), panneaux.js (carnet, stocks, bilan),
                     arbre.js (conséquences), scene.js (surcouches 3D)         [remplace la partie interface de gestion.js]
  outils/            extraire.mjs, optimiseur.mjs, build.mjs
  scenarios/*.json   scénarios d'école + références précalculées
  tests/*.mjs
```

### 6.2 Interfaces

```js
// modèle (pur)
U.creer(scenario)                 → etat                     // JSON
U.decider(etat, decision)         → { etat, refus? }         // decision = { levier, cible, valeur }
U.mois(etat, oracle)              → { etat, bilan }          // 22 appels à U.jour
U.etSi(etat, decision, opts)      → arbre de différences     // pour le panneau Conséquences
U.kpi(etat)                       → { id: { valeur, cible, texte } }
// oracle (seul point de contact avec le DES)
Oracle.capacite(spec, tronçon, config) → { parJour, ecartType, goulot, postes: { dispo, perf, qualité }, encours }
// rendu
scene.montrer({ config, stocks, ruptures, pannes, camions })   // le rendu ne calcule rien
// jeu
Usine3D.ouvrir(c, fournisseurs)   // c = bâtiment ; fournisseurs = { demande(m), prix(article), jour() }
Usine3D.cloreMois(c)              → { debitRel, coutUnitRel, flux }
Usine3D.fermer()
```

Règle : `modele/` n'importe jamais `engine/` sauf par `oracle.js` ; `ui/` ne modifie jamais l'état sans passer par `U.decider`.

### 6.3 Existant : garder, réécrire, supprimer

| Élément | Sort |
|---|---|
| `des.js` | garder. Un seul ajout (~15 lignes) : un mode de lancement « borné » où la source ne libère que ce que la scène lui donne, pour montrer la rupture. `FS.forecast` inchangé. |
| `kit.js`, `look.js`, `world.js` | garder. Ajouts dans `scene.js`, pas dans `world.js`, pour rester proche de l'amont. |
| `app.js` | modifier : retirer la barre de vitesses (`1x … 3600x`) et l'horloge `HH:MM · 600x` ; exposer `app.sim`, `app.world` proprement. |
| `gestion.js` | scinder : tables et `hrEffects` → `leviers.js` ; `economics()` par jour (ventes = min(sortie, demande)) → **supprimé**, remplacé par le modèle mensuel ; interface → `ui/`. |
| `carnet.js` | réécrire en pur (voir 2.2). La logique de demande est bonne. |
| Presets | garder les 6 ; ajouter `eco`, `decouple` et réduire le nombre de jetons d'alimentaire et de liquides (lots plus gros) pour passer sous 100 ms par appel d'oracle. |
| `test_gestion.mjs` | migrer vers `tests/` ; ses 8 assertions restent valables. |
| Vue 2D isométrique du jeu | garder (voir ci-dessous). |

### 6.4 Intégration dans le jeu

- **La 3D remplace la 2D comme vue immersive par défaut des usines du joueur (f1 à f4)**, une fois l'étape 7 atteinte. La 2D reste : repli sans WebGL ou sur petit mobile, usines des rivaux (`c._rvF`), et tant que le joueur n'a pas ouvert l'usine en 3D.
- **Embarquement dans `city.html` monofichier** : la page `usine3d.html` est insérée par `tools/build.py` dans un `<script type="text/plain" id="usine3d-src">`. Rien n'est analysé au démarrage du jeu. Au premier `immEnter`, on crée une `<iframe srcdoc>` plein écran. Avantages : globales et CSS isolés (le HUD du moteur ne heurte pas celui du jeu), contexte WebGL libéré à la fermeture. Dialogue par appel direct (même origine).
- **Poids** : three.js 870 Ko + moteur 180 Ko, soit +1,05 Mo sur un fichier de 3,7 Mo (+28 %). Acceptable si rien n'est évalué au chargement. Piste si besoin : three.js compressé en base64 et décompressé par `DecompressionStream` (environ 300 Ko).
- **Deux vérités à réconcilier.** Le jeu calcule déjà le débit d'une usine avec `planEval` (12 emplacements : achat, stock, machine, vente, robot). Décision : quand un état `c.u3` existe, `planMk` et `F` sont remplacés par `debitRel` de l'usine 3D ; sinon, l'ancien calcul s'applique. Les 12 emplacements deviennent le résumé de la configuration 3D (nombre de quais, de machines), pas un second réglage.
- **Temps** : 1 mois d'usine = 30 jours de jeu (le jeu raisonne déjà en `S.day % 30`). Entre deux clôtures, le jeu utilise les moyennes journalières du dernier mois.
- **Sauvegarde** : champ facultatif `u3` par bâtiment (configuration, stocks, commandes en cours, graine, numéro de mois ; moins de 2 Ko), sur le modèle de `pl` et `rb` déjà présents dans la sauvegarde v8. Le cache de l'oracle n'est pas sauvegardé.
- **Mode école** : page autonome `usine3d.html?scenario=textile-01`. Fin de partie = code de résultat (graine + journal des décisions + score) que l'enseignant rejoue pour vérifier.

### 6.5 Tests automatisés (Node, sans navigateur)

1. Conservation : unités entrées = sorties + rebuts + stocks ; trésorerie = somme des écritures.
2. Déterminisme : même graine + mêmes décisions = même état final, à l'octet près.
3. Équité : deux journaux de décisions différents voient le même calendrier exogène.
4. Monotonies : une assertion par levier (renforcer le goulot augmente la sortie ; stock de sécurité en hausse = moins de ruptures et plus de BFR ; préventif = moins de pannes…).
5. Oracle : écart entre le modèle mensuel et un DES complet sur un mois, toléré à ±5 %.
6. Garde-fous : « ne rien toucher » est rentable mais sous-optimal ; le réglage standard fait mieux ; l'optimum fait mieux que le standard, sur chaque scénario.
7. Dérivation : `depuisJeu` produit un scénario valide pour **tous** les PRODUCTS.

## 7. Visualisation 3D utile

- **Navigation** : glisser = déplacer, molette ou pincement = zoom, clic droit ou deux doigts = tourner, clic = sélectionner un poste, un stock, un camion ou un quai (ouvre son panneau et son arbre), double clic = recentrer. Une touche « vue d'ensemble ».
- **Ce qu'on doit voir sans ouvrir de panneau** :
  - stocks de matière à l'entrée : rayonnages dont le remplissage suit le niveau réel, avec un liseré « sécurité » ; orange sous le point de commande, **rouge clignotant en rupture** ;
  - en-cours entre postes : palettes empilées ; file qui déborde = poste aval goulot (halo sur le goulot) ;
  - stock de découplage : zone au sol marquée, jauge en jours de couverture ;
  - postes : vert (travaille), gris (attend de la matière), jaune (bloqué par l'aval), rouge (panne, avec un technicien) ;
  - camions entrants : un camion par livraison, aux couleurs du fournisseur ; un camion d'import visiblement différent (et plus cher) ; un quai vide avec une horloge quand une livraison est en retard ;
  - camions sortants : ils partent pleins ou à moitié vides (coût par départ) ; des palettes de fini qui s'accumulent devant le quai = surproduction.
- **Vitesse lisible** : la scène tourne à une allure fixe, choisie par preset pour qu'une pièce traverse un poste en 2 à 4 secondes à l'écran. Le temps de jeu se commande par une barre mensuelle : `Pause` · `1 mois = 60 s` · `1 mois = 20 s` · `Mois suivant`. Le libellé indique « Journée type de mars, an 1 ». Les flux trop rapides (160 000 unités par jour en alimentaire) sont montrés par lots.
- **Honnêteté du rendu** : comme la 3D illustre et ne calcule pas, tout chiffre affiché vient du modèle ; la scène ne montre que des états, jamais de compteurs propres.

## 8. Plan de réalisation

| Étape | Livrable testable | Taille | Risques |
|---|---|---|---|
| **1. Le mois lisible** (autonome, textile) | `carnet.js` pur + `etat.js` minimal + `oracle.js` ; barre mensuelle à la place des vitesses ; bandeau carnet, retard, stock de fini, trésorerie, avec infobulles ; revente de machine et bradage. Tests 1, 2, 5. | 2 à 3 jours | précision de l'oracle sur 3 jours (bruit) : moyenner 2 graines |
| **2. Matières et ruptures** | `extraire.mjs` + `jeu.js` (vraies recettes) ; `appro.js` ; stocks de matière, point de commande, import d'urgence ; camions entrants et rupture en rouge dans la 3D ; écart de coût prévu contre réalisé. | 3 à 4 jours | équilibrage des délais et saisons : rupture trop rare = levier inutile, trop fréquente = frustration |
| **3. Arbre de conséquences** | `leviers.js` complet (équipes, entretien, RH, intérim, qualité, robot avec rodage et climat social) ; panneau Conséquences ; bilan mensuel prévu contre réalisé. Tests 4. | 4 à 5 jours | le plus gros risque de sur-complexité ; livrer les leviers par niveaux |
| **4. Événements, scénarios, score** | calendrier à graine, préavis, tour par tour, score contre « ne rien toucher », code de résultat rejouable. Tests 3. | 2 à 3 jours | sentiment d'injustice si un événement ruine sans parade possible : toujours une parade et un préavis |
| **5. Six organisations + découplage** | `eco` et tronçons pour les 6 presets ; stock intermédiaire ; test 7 sur tous les produits. | 3 jours | calibrage long (6 x les coefficients) ; alimentaire et liquides à alléger |
| **6. Optimiseur et offres** | `optimiseur.mjs`, références précalculées, réglage standard, optimum total. Tests 6. | 3 jours | l'optimiseur exploite les failles du modèle (c'est aussi son utilité : il sert de test d'équilibrage) |
| **7. Intégration au jeu** | iframe à la demande dans `city.html`, `c.u3` dans la sauvegarde, remplacement de `planEval`, demande et prix venant du jeu. | 4 à 5 jours | double vérité plan 2D et usine 3D ; poids ; mobile ; non-régression de l'équilibrage |
| **8. Finition 3D** | camions animés complets, légende des couleurs, vue d'ensemble, tutoriel en 5 bulles. | 2 jours | aucun |

Total : environ 4 à 5 semaines de travail. Les étapes 1 à 4 donnent un produit d'école présentable avec le textile seul.

### Pièges à surveiller

1. **Trop de leviers tue le plaisir.** Quinze leviers d'un coup, personne ne joue. Niveaux de déblocage, et au plus trois décisions suggérées par mois par l'arbre.
2. **Stratégie dominante.** Si « tout robotiser » ou « stock de sécurité énorme » gagne toujours, le jeu est mort. L'optimiseur doit tourner à chaque changement de coefficient : si l'optimum est un coin de l'espace (tout au maximum ou tout au minimum), le coefficient est mal réglé.
3. **Coefficients inventés.** Pour une école, chaque valeur doit avoir une source ou une fourchette réaliste citée dans l'infobulle. Prévoir une relecture par un enseignant de supply chain avant de vendre.
4. **Écart entre la 3D et les chiffres.** Si la scène montre une usine qui tourne pendant que le modèle dit « rupture », la confiance tombe. D'où la règle : la scène reçoit l'état, elle ne simule rien de son côté sauf le mouvement.
5. **Performance.** L'oracle doit rester sous 100 ms ; l'appeler hors du fil d'affichage si un changement de configuration provoque un à-coup. Le cache doit être borné (200 configurations).
6. **Poids et mobile.** +1 Mo et un contexte WebGL : garder la 2D en repli et ne rien charger avant l'entrée dans l'usine.
7. **Dérive par rapport à l'amont.** `app.js` est déjà modifié (traduction). Limiter les retouches du moteur à `app.js` et aux 15 lignes de `des.js`, sinon toute mise à jour du Factory Skill devient impossible.
8. **Promesse « optimum total ».** Ne pas vendre un optimum mathématique : c'est la meilleure solution connue. Le dire dans l'offre évite une contestation en contexte noté.
