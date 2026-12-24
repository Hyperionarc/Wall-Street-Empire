# Recherche réelle, famille 5 « Usines » : boulangerie industrielle (pain), confection (T-shirts), outillage / métal

Date : 2026-12-24. Étape E1 de `METHODE_BATIMENT_INTELLIGENT.md`. Requêtes web génériques uniquement, rien du projet envoyé. Format : modèle de `RECHERCHE_LAITERIE.md`.

Étiquettes : **[LU]** page ouverte et lue (via l'outil de lecture de page, qui renvoie un extrait structuré : les chiffres cités sont ceux que la page donne) ; **[RÉSUMÉ]** vu seulement dans l'extrait d'un moteur de recherche ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** non confirmé par une source ouverte (culture générale) : ne sert pas de preuve.

## 0. Sources (URL), ce qui a été lu et ce qui a échoué

| N° | Source | Sujet | Statut |
|---|---|---|---|
| S1 | https://www.snackandbakery.com/articles/83002-one-bustling-bakery (Snack Food & Wholesale Bakery, plant Highland Baking) | plan et chiffres d'une vraie boulangerie industrielle | **[LU]** |
| S2 | https://www.snackandbakery.com/articles/93763-improving-snack-and-bakery-production-efficiency-through-smart-design-and-production | zonage hygiénique, flux produit / flux employés | **[LU]** |
| S3 | https://www.bakerperkins.com/bread/fr/products/plant-bakery/ (Baker Perkins) | suite d'opérations d'une ligne pain (pétrin, diviseuse, bouleuse, pousse, façonnage) | **[LU]** |
| S4 | https://www.ritehite.com/en/AM/News/2012/Blog/Loading-Dock-Design-Pt1 | dimensions de quai de chargement | **[LU]** |
| S5 | https://www.osha.gov/personal-protective-equipment (OSHA, États-Unis) | catégories d'EPI et obligation de l'employeur | **[LU]** |
| S6 | https://apparelresources.com/?p=30647 (Apparel Resources) | départements et flux d'une usine de confection | **[LU]** |
| S7 | https://apparelresources.com/?p=80142 (Apparel Resources) | schémas de flux d'usine de confection, chariots à paquets | **[LU]** |
| S8 | https://www.cbi.eu/node/3555 (CBI, ministère néerlandais des Affaires étrangères) | 7 étapes d'une usine de confection, équilibrage de ligne | **[LU]** |
| S9 | https://www.achrnews.com/articles/147833-detroit-contractor-says-it-knows-how-a-sheet-metal-shop-should-flow | deux ateliers de tôlerie réels (surface, machines, effectifs, ponts roulants) | **[LU]** |
| S10 | https://www.phcppros.com/articles/21723-building-smarter-shops-how-process-flow-lean-and-ergonomics-work-together | flux d'atelier de tôlerie (ligne de bobine près du quai de réception) | **[LU]** |
| S11 | https://en.wikipedia.org/wiki/Metalworking | catégories de procédés (découpe, formage, assemblage) | **[LU]** (100 000 premiers caractères sur 130 000) |
| S12 | https://www.bakingbusiness.com (articles « Flowers Foods », « Turano », « Labriola », « engineering a better bakery ») | ligne droite, allée de 12 pieds, séparation des flux | **[RÉSUMÉ]** (page refusée : HTTP 403) |
| S13 | https://www.thefabricator.com (articles « Finding flow… », « how smart is the layout… ») | atelier en U, cellule poinçonneuse - plieuse - soudure | **[RÉSUMÉ]** (page refusée : HTTP 403) |
| S14 | https://mhi.org/downloads/industrygroups/lodem/dock_planning_101.pdf, https://www.uvm.edu/.../DC-Loading_Docks.pdf, https://wbdg.org/node/364, Blue Giant Dock Design Guide 2026 | normes de quai | **non lus** (404, 404, page vide, PDF > 10 Mo) : aucune valeur n'en vient |

Au total 14 sources citées ; 11 lues, 2 en résumé, 1 série non lue. Chaque type d'usine s'appuie sur ≥ 3 sources lues (pain : S1, S2, S3 + S4, S5 ; confection : S6, S7, S8 + S4, S5 ; métal : S9, S10, S11 + S4, S5).

## 1. Ce qui était faux dans notre version actuelle (constat des documents du jeu et de l'audit, pas de la recherche)

| Défaut constaté | Origine | Ce que montre la réalité | Réponse du plan |
|---|---|---|---|
| f1 = « abri de jardin » (repli de f2 à 80 %), f3 = 2 x f2 | `INVENTAIRE_INTERIEURS`, brief 05 | un site industriel a une chaîne entrée - transformation - sortie (S1, S2, S10), pas un hangar décoratif | chaîne de 3 maillons dessinée (voir PLAN_*) |
| intérieur 3x2 identique pour toutes les usines | brief 05 (N8) | la ligne dépend du produit : pain (S3), confection (S8), tôlerie (S10) | une ligne différente par type, mêmes équipements dehors et dedans |
| pelouse verte saturée dedans / olive dehors | brief 05 | - | un seul matériau de sol (mêmes teintes) dans les deux images |
| aucun silo ni cheminée dedans | brief 05 | les silos de farine existent dans une boulangerie industrielle (S1 : silos de 300 000 lb de farine, alimentation des balances par réseau) | silos et cheminée présents dehors ET dedans (coupe) |
| camion sans quai, camion différent dedans / dehors | brief 05 | camion collé à une porte de quai surélevée (S4 : hauteur de quai 46 à 52 pouces) | quai surélevé à 1,15 m, camion à UNE cabine, mêmes camions dans les deux vues |
| chaîne sans entrée ni sortie | brief 05 | produit : entrée matière, sortie palettes, flux à sens unique pour éviter les contaminations croisées (S1) | flux unique en U, une porte de réception, une porte d'expédition |

## 2. Processus métier

### 2.1 Pain industriel (boulangerie)
- Ordre des opérations [LU, S3] : **pétrin** (mélange, parfois sous vide) -> **cuve basculée vers la trémie de la diviseuse** (monte-cuve) -> **diviseuse** (piston et couteau : pâtons) -> **bouleuse conique** (boules) -> **pousse de détente** (le « premier prover » relâche les tensions) -> **façonneuse** (étale, enroule, plie : cylindres réguliers) -> mise en moules / sur plaques (panneuse).
- Suite [LU, S1] : farine en **silos** (silos de 300 000 lb chacun côté le plus éloigné du bâtiment), distribuée jusqu'aux **balances informatisées** des trémies de pétrin ; pousse en **cabine** (45 min à 1 h 30, 90 à 105 °F, 75 à 85 % d'humidité) ; **four tunnel** (deux de 80 pieds, deux de 120 pieds) ou fours à chariot / à sole (16 fours à chariots et 15 sole dans la partie « frais ») ; cuisson 300 à 450 °F, 8 min à 1 h ; **refroidissement** (spirale pour chaque four tunnel, 40 min à 1 h 30 à l'ambiante) ; **trancheuse** ; **détecteur de métaux** ; **emballage** (films, sacs à pain, multipacks, surtout manuel) ; caisses montées automatiquement, datées, filmées ; palettes **filmées automatiquement** ; chambre froide / congélation.
- Flux unique : « le produit circule dans un seul sens pour éviter la contamination croisée » [LU, S1] ; trois zones **mélange / production / emballage**, flux du produit ET flux des employés contrôlés, personnel par chemins désignés dans un ordre fixe [LU, S2] ; ligne droite préférée : « plus la ligne est droite, moins il y a de goulots », les routes en U ou en L en sont créatrices dans un bâtiment existant [RÉSUMÉ, S12] ; allée de 12 pieds (3,7 m) pour accéder à chaque système chez Flowers Foods [RÉSUMÉ, S12] ; emballage en ligne pour limiter la contamination croisée (COO de Labriola) [RÉSUMÉ, S12].
- Conception hygiénique [LU, S2] : plateformes et passerelles en barres et tôles sans cavité, soudures pleines, pieds en tôle pliée (pas de tube), pas de structure creuse (nid à bactéries) ; machines lavées dans des laveuses dédiées ; plans conformes à la FSMA ; salle de repos et vestiaires de qualité.
- Cadence réelle [LU, S1] : 2 150 pains en moule / heure en moyenne, 21 000 pains ronds / heure ; trois équipes par jour ; l'effectif n'est pas donné par la page.

### 2.2 Confection (T-shirts, jeans)
- 7 étapes [LU, S8] : (1) magasin de tissus et de mercerie : tissu **contrôlé à 100 %** à l'arrivée, trié par teinte, **sur étagères, jamais au sol**, codes-barres ; (2) étalage (tables d'étalage, automate pour volumes élevés ; **deux tables** : l'une étale pendant que l'autre est coupée) ; (3) coupe (automate pour les gros volumes) ; (4) contrôle des pièces et mise en **paquets** sur chariots (« baker trolleys ») vers la couture ou le thermocollage ; (5) **couture**, département le plus riche en main-d'œuvre, équilibré par le temps standard (SAM), zones tampon entre étapes critiques ; (6) contrôle en ligne (pièce défectueuse renvoyée au poste d'origine ; taux moyen de reprise 3 %) ; (7) finition : stockage par exigence de conditionnement, repassage, pliage, emballage, contrôle final.
- Disposition [LU, S8, S6, S7] : ligne **en U** (petites séries complexes) ou **droite** (gros volumes), séparées si l'usine fait les deux ; flux **à sens unique**, pas de zigzag ni d'aller-retour ; finition au moins **20 % plus grande** que la capacité de couture [LU, S6] ; l'usine peut être à étages (coupe en haut, finition plus bas : « loi de la gravité ») mais le rez-de-chaussée garde matières premières et laboratoire [LU, S6] ; paquets sur **chariots** [LU, S7] ; 9 lignes de couture sur un plateau (Orient Craft) [LU, S7] ; 5 % de personnel en plus pour l'absentéisme [LU, S8].
- Chiffres de dimension absents des sources (largeur d'allée, surface par opératrice, nombre d'opératrices par ligne : « non donnés » par S6, S7, S8) : valeurs de dessin **[CHOIX]** : poste de couture 1,2 m de pas, 0,7 m de profondeur de table (poste industriel standard, **[À VÉRIFIER]**).

### 2.3 Outillage / tôlerie (métal)
- Séquence [LU, S10, S11] : livraison et stockage de matière -> **découpe** (plasma, laser) -> **pliage** (presses plieuses) -> assemblage / **soudage** -> finition (peinture, poudre) -> assemblage final -> expédition ; la **ligne de bobine est placée près du quai de réception**, puis la table de découpe plasma, les plieuses et les postes d'assemblage en avançant ; catégories de procédés : formage (forgeage, pliage, emboutissage), découpe (usinage, plasma, laser, jet d'eau), assemblage (soudure, brasage, rivetage, vissage) [LU, S11].
- Sites réels [LU, S9] : atelier de 20 000 pieds carrés (≈ 1 860 m²) avec 3 quais de chargement, ligne de bobine de 6 pieds, table de découpe plasma, **9 personnes** à l'atelier, matière qui circule dans un seul sens vers le quai, chariots chaque fois que possible, « si je dois toucher la pièce plus d'une fois, je perds de l'argent » ; autre atelier de 25 000 pieds carrés, 5 à 6 personnes, racks de stockage en périphérie, **ponts roulants de 5 tonnes**, quatre grandes portes de garage (fabrication, chargement de machines, accessoires), flux « presque en cercle » ; atelier en U : cellule poinçonneuse - plieuse robotisée - insertion de visserie - soudure manuelle et robotisée [RÉSUMÉ, S13].
- Ergonomie [LU, S10] : matière à son point d'usage, tables à hauteur réglable, convoyeurs à rouleaux, aides au levage, objets lourds à hauteur de taille, **tableaux d'ombres** pour les outils (outil manquant = trou visible).
- Dangers [LU, S11] : soudure (brûlures, électrocution, fumées, ultraviolets), meuleuse d'angle (étincelles, fumées), poussières métalliques ; **d'où EPI : lunettes, protection auditive, gants, casque, chaussures** (voir 5).

## 3. Quai de chargement : dimensions retenues [LU, S4]
| Élément | Valeur de la source | Valeur retenue pour le dessin [CHOIX] |
|---|---|---|
| Largeur de la remorque | ≈ 8,5 pieds (2,6 m) | camion 2,5 m de large |
| Ouverture de quai | 9 à 10 pieds (2,7 à 3,0 m), cadre de porte ≈ 9 pieds | **2,6 m** de large (limite basse), 2,8 m de haut |
| Entraxe des portes | 12 pieds (3,65 m) au minimum serré | **3,7 m** (porte de réception v = 2,0 ; porte d'expédition v = 5,7) |
| Hauteur de quai | 46 pouces camions secs (1,17 m) ; 46 à 48 pouces camions de ville ; 48 à 50 frigo ; 52 conteneurs | **1,15 m** |
| Niveleur | largeur 7 pieds (2,1 m), longueur 8 pieds (2,4 m) la plus courante | plaque de 2,1 m x 1,0 m visible (la longueur utile est comprimée) |
| Butoirs | 1 pouce de butoir au pied du mur | 2 butoirs caoutchouc par porte (0,2 m) |
| Longueur de camion | tracteur-remorque 75 pieds (22,9 m) ; approche = 2 x longueur + 5 à 15 pieds | camion **porteur 9 m** (règle du projet) ; la route publique est celle du jeu : **compression** de l'aire de manœuvre |
| Pente de l'approche | ½ % sur les premiers 50 à 75 pieds | sol plat (contrainte du gabarit du jeu) |

Autres valeurs de dessin non confirmées [À VÉRIFIER, aucune source ouverte] : allée de chariot 3 à 3,6 m (ici réduite à 1,8 m à cause de la compression, annoncé), allée piétonne ≥ 1,2 m, 1 porte de quai / 400 m².

## 4. Équipements par ligne (liste fonctionnelle, avec branchements)

**Pain** : silo de farine x 2 (identiques), tuyau de remplissage et de transfert, trémie-balance, pétrin spirale + monte-cuve, diviseuse-boule, convoyeur, cabine de pousse (porte vitrée), **four tunnel** (bande en entrée, bande en sortie, hotte et conduit d'extraction vers la cheminée), convoyeur de refroidissement à mailles, trancheuse, ensacheuse (film), détecteur de métaux (arche sur le convoyeur), chariots à plaques de pain, caisses de pain empilables (rouge, jaune, bleu), palettes de farine en sacs (réception), rack à palettes, poste de lavage des mains à l'entrée.
**Confection** : racks et palettes de rouleaux de tissu, table d'étalage (longue, avec chariot d'étalage sur rails), table de coupe (tête de coupe), chariots de paquets (« baker trolleys »), ligne de couture (postes en double rangée : machine, table, chaise, lampe), table de contrôle éclairée, poste de repassage vapeur (fer et table aspirante), table de pliage, cartons, palette finale ; chaudière vapeur + cheminée.
**Outillage** : racks à barres et à tôles, pont roulant 5 t, table de découpe plasma / laser avec aspiration, presse plieuse, cellule de soudage robotisée (clôture jaune, robot 6 axes) + poste de soudure manuelle, cabine de peinture poudre + four de cuisson, établis d'assemblage avec tableaux d'ombres, palette de cartons d'outils, bac à rebuts / copeaux, extracteur de fumées sur le toit.

**Communs** : transformateur, compresseur, cuve de gaz, extincteurs, panneaux pictogrammes (sans texte), marquage jaune, passages piétons, barrières, bornes jaunes, bac à déchets, cheminée de four / chaudière avec panache.

## 5. Effectifs, métiers, EPI [S5 LU pour les catégories ; reste = dessin]
- OSHA [LU, S5] : catégories d'EPI = casque (tête), lunettes, bouchons / casque anti-bruit, chaussures de sécurité, gants, gilets haute visibilité ; l'employeur doit les fournir quand les mesures collectives ne suffisent pas, former, vérifier l'ajustement.
- Pain : charlotte + blouse blanche (zone alimentaire ; aucun casque dans la production), gants ; cariste avec gilet HV et chaussures. Confection : tenue civile, pas de casque, blouse légère possible, protections de cariste. Métal : casque, gilet HV, chaussures, lunettes, protection auditive, gants ; soudeur : masque.
- Métiers visibles (dessin) : opérateur de ligne, cariste, contrôleur qualité, mainteneur, chauffeur ; effectif visible 4 à 12 sur f2 (jeu : `jobs` 16 pour f2) [brief 05 § 6, 9].

## 6. Ambiance et vieillissement (à dessiner)
Traces de roues de chariot et taches d'huile sur la dalle de quai ; farine ou poussière au pied du pétrin (pain) ; chutes de tissu au sol sous la coupe (confection) ; copeaux, taches d'huile, étincelles de meulage et rouille au pied des cuves (métal) ; buée / fumée discrète de cheminée ; calque d'émission : fenêtres, lampes de quai, bouche du four, voyants.

## 7. Ce qu'on garde et ce qu'on compresse (échelle B, 1 case = 10 m)
| Réel | Dessin | Rapport |
|---|---|---|
| plant de 250 000 pieds carrés, 14 lignes, 4 fours tunnel (S1) | 1 ligne, four tunnel court (3 m au lieu de 24 à 36 m) | 1 ligne sur 14 ; four **raccourci** : annoncé, c'est le seul objet dont la longueur est compressée (le reste garde sa taille réelle) |
| silos de 300 000 lb | 2 silos identiques de 1,8 m de diamètre, 8 m de haut | taille de silo de petite minoterie, [CHOIX] |
| atelier de tôlerie 1 860 m², 3 quais, 9 personnes (S9) | hall de 10,3 x 6,8 m (70 m²), 2 portes de quai, 4 à 8 personnes | surface 1/27, effectif 1/2 |
| aire de manoeuvre de 165 pieds (S4) | camion collé au quai, route = hors parcelle | parcelle f2 = 20 x 10 m |

**Limites de la recherche.** Les trois pages sur le pain ne donnent ni largeur d'allée ni effectif ; la confection non plus (S6 à S8) ; S9 et S10 ne donnent aucune largeur d'allée ni distance de sécurité. Les normes de quai officielles n'ont pas été lues (404). Les dimensions d'équipement (pétrin, plieuse, poste de couture) sont des **[CHOIX]** de culture générale, à vérifier par l'auditeur contre une fiche constructeur. Aucune image n'a été copiée ; aucune marque ni logo n'est utilisée.
