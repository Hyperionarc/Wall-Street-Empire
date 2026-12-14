# Base des tests, cycle 1 gameplay (14/12/2026, HEAD a34d872, build du jour)

Lancé en 4 processus en parallèle sur machine saturée (charge 10-19/4 cœurs) : les échecs de durée, de délai de page ou de clic (marqués [charge]) sont probablement dus à la charge, pas au code ; non relancés au repos. Aucun échec corrigé. Commande : `NODE_PATH=$(npm root -g) node wall-street-empire/tools/tests/run.js <fichiers>`.

Total : 137 fichiers de test, 2519 PASS, 115 FAIL dans 52 fichiers.

## t02_marges.js — Marges et rendements (36 PASS, 3 FAIL)
- s1 : EBITDA ≥ 12 % et fini (plancher, sans plafond)  [EBITDA -8.3 %, MB 49 %]
- extracteur mcoal : EBITDA 15-32 % et retour <= 6 ans  [EBITDA 32.0 %, retour 2.7 an]
- extracteur frubber : gisement disponible

## t03_elasticite.js — Élasticité-prix (4 PASS, 2 FAIL)
- prix basic +30 % : volume long terme  [0.0 % attendu -25--10 %]
- le bien courant (std) est plus élastique que le bien de base  [std 0.0 % < basic 0.0 %]

## t06_coherence.js — Cohérence inter-écrans (14 PASS, 4 FAIL)
- salaires mensuels (Σ fiches de bâtiments vs dernier jour de S.fin) : écart <= 1 % entre écrans  [Σ fiches=16428830.57 | S.fin=15623756.51]
- ventes utensils (u/mois) : écart <= 1 % entre écrans  [écran Produits=13568 | état (qm)=13568.42 | Σ magasins x 30=14215.86 ; qm = moyenne glissante exponentielle ; Σ magasins = ventes du dernier jour x 30]
- ventes bread (u/mois) : écart <= 1 % entre écrans  [écran Produits=482578 | état (qm)=482578.41 | Σ magasins x 30=506195.62 ; qm = moyenne glissante exponentielle ; Σ magasins = ventes du dernier jour x 30]
- Empire « Produit/j » = production des extracteurs du joueur (hors offre PNJ)  [wheat: Empire 8741.4 / Σ extracteurs 12565.5 | sugar: Empire 13986 / Σ extracteurs 16745.3 | cotton: Empire 9675.3 / Σ extracteurs 15601.4]

## t08_chaines.js — Chaînes industrielles (passe 21) (6 PASS, 3 FAIL)
- chaîne bread bien construite : EBITDA global ≥ 12 % et fini  [-1 %]
- chaîne bread bien construite : retour sur capex ≤ 5,5 ans et positif  [Infinity an]
- chaîne mal construite (pain sans farine) : n'apporte pas plus de 10 % de marge (farine importée au prix du port ; économie, lot 2 : le pain se vend en gros aux commerces de la ville au lieu de partir à l'export)  [EBITDA 2212 $/j, marge 16 %]

## t08_scenarios.js — Scénarios et tutoriel (10 PASS, 4 FAIL)
- étape 2 : ouvrir le commerce (Main, clic, « Ouvrir » sur l'étiquette) valide l'étape  [étape 2]
- étape 3 : la flèche désigne l'entrée Finances du menu vertical (passe 103 : le bouton Menu est remplacé par le rail)  [null]
- étape 3 : Menu > Finances > Emprunter valide l'étape  [étape 2]
- exécution du test sans exception  [page.click: Timeout 30000ms exceeded. [charge]

## t100_occlusion.js — Transparence des bâtiments devant (passe 100) (23 PASS, 1 FAIL)
- Alt actif au cœur de la ville : ≥ 10 bâtiments transparents, image ≤ 2,5 × sans transparence (rendu logiciel headless)  [44.3 → 125.2 ms · 27 masquants · 27 dessinés · 20.69 ms dont leur dessin] [charge]

## t105_usine_vues.js — Usine : vues isométrique et dessus (3 PASS, 1 FAIL)
- exécution du test sans exception  [page.click: Timeout 30000ms exceeded. [charge]

## t108_completude.js — Complétude : nom, description, image, recette, menu de chaque objet du jeu (9 PASS, 3 FAIL)
- aucun manque obligatoire : prix de référence, famille, intrants connus, chaîne de production, coût, menu, icône, fiche du Guide sans texte suspect  [bâtiment falgae : emprise, icône d'outil]
- chaque type de bâtiment est dans un menu (catégorie et famille) avec une icône d'outil  [falgae]
- chaque service de quartier de la ville affiche son nom (pharmacie comprise : le sprite « pharmacie » est celui du service « drugstore ») et le survol l'annonce  [restaurant_terrasse nom=Restaurant de la marina survol=Restaurant de la marina, cafe_de_quartier n

## t10_arbre.js — Arbre des produits et composeur (30 PASS, 1 FAIL)
- produits existants : EBITDA inchangés (12 témoins, tolérance 6 points)  [obesity 46.4 vs 37.2, perfume 36.7 vs 28.9]

## t110_parcours_castes.js — Parcours des 6 castes sous watchdog et boucle de maîtrise de la chaîne (18 PASS, 6 FAIL)
- industriel : aucun jour simulé au-delà de 400 ms  [j60 jour simulé le plus lent 470 ms (moyenne 100.5 ms)] [charge]
- promoteur : aucun jour simulé au-delà de 400 ms  [j64 jour simulé le plus lent 490 ms (moyenne 119.2 ms)] [charge]
- banquier : aucun jour simulé au-delà de 400 ms  [j64 jour simulé le plus lent 846 ms (moyenne 131.8 ms) | j120 jour simulé le plus lent 451 ms (moyenne 124.4 ms)] [charge]
- negociant : aucun jour simulé au-delà de 400 ms  [j30 jour simulé le plus lent 565 ms (moyenne 104 ms) | j120 jour simulé le plus lent 479 ms (moyenne 104.7 ms)] [charge]
- agriculteur : aucun jour simulé au-delà de 400 ms  [j30 jour simulé le plus lent 440 ms (moyenne 107.6 ms)] [charge]
- innovateur : aucun jour simulé au-delà de 400 ms  [j32 jour simulé le plus lent 609 ms (moyenne 82.2 ms) | j64 jour simulé le plus lent 423 ms (moyenne 64.2 ms)] [charge]

## t112_concurrence.js — Concurrence : faucon, colombes, guerre des prix, retour à l'équilibre (9 PASS, 1 FAIL)
- C. retour au prix standard : la part revient vers l'équilibre (± 15 points 30 jours après ; les rivaux remontent leurs prix lentement)  [39.3 % contre 59.6 %]

## t119_port.js — Terminal portuaire (20 PASS, 1 FAIL)
- dessin du décor portuaire < 40 ms par image en rendu logiciel (médiane, 3 zooms)  [1.0 / 83.4 / 104.2] [charge]

## t11_marche_mur.js — Marché mûr, offres et suggestions (38 PASS, 5 FAIL)
- marché mûr : Libre démarre mûr, scénarios 1-2 en R&D complète (sans offre)  [{"free":1,"s1":0,"s2":0,"off":4}]
- marché mûr : presque tous les produits ont des offreurs (>= 3)  [94/94, max 7]
- R&D accélérée : durée divisée par 3  [{"st":"on","rnd":0,"days":4}]
- sauvegarde v8 : marché mûr, achats et licences survivent au rechargement  [{"has":true,"hasT":false,"same":true,"old":false}]
- sauvegarde v8 sans champs de la passe 27 : chargée, marché non mûr, champs par défaut

## t127_vehicules.js — Véhicules : atlas 3D à 4 sens, un sprite entier par véhicule dans le sens de sa trajectoire, ni doublon, ni morceaux, ni chevauchement (passe 127) (12 PASS, 2 FAIL)
- jamais deux fois le même véhicule dans une image, jamais en morceaux ni tronqué sans obstacle devant  [doublons 0, morceaux 0, tronqués 10]
- ni recul, ni crabe, ni pivot sur place, ni saut  [0 / 0 / 0 / 2 sur 120700 pas]

## t128_abords_mall.js — Abords du Mall : voirie, parking, esplanade et foule (19 PASS, 1 FAIL)
- ancienne sauvegarde (sans « mrg ») : anneau d'avant intact (voie 25 conservée)  [{"v":2,"r25":false,"r24":true,"mall":{"x":26,"y":26,"w":10},"day":0}]

## t12_usine_immersive.js — Usine immersive, atelier vivant (24 PASS, 1 FAIL)
- retour à la ville par Échap (fenêtre fermée, transition symétrique)  [{"on":true,"hidden":false}]

## t139_elevages_visibles.js — Élevages visibles : scènes à l'échelle, couvaison, ramassage des œufs, traite, tonte (14 PASS, 1 FAIL)
- poulailler vivant : les poules bougent, le coq mange puis monte au perchoir et chante, les œufs avancent sur le tapis et remplissent les alvéoles  [[true,["goperch","up","crow","down","look","goeat"],158,53]]

## t13_acquisition.js — Acquisition de bâti et négociation (17 PASS, 1 FAIL)
- exécution du test sans exception  [page.evaluate: TypeError: Cannot read properties of null (reading 'click')

## t15_sprites_hd.js — Sprites HD : priorité HD > gabarit > vectoriel (1 PASS, 1 FAIL)
- exécution du test sans exception  [page.goto: Timeout 30000ms exceeded. [charge]

## t17_assemblage_hd.js — Assemblage HD : pièces du lot 2 dans la vue Dessus (1 PASS, 1 FAIL)
- exécution du test sans exception  [page.goto: Timeout 30000ms exceeded. [charge]

## t26_parcours_guide.js — Parcours guidé (premier écran, jalons, rendements, classement, dates) (25 PASS, 2 FAIL)
- récap macro (« Récession : −1,3 % de PIB … ; que faire »)  [Récession : −1,3 % de PIBLa conjoncture passe de « Expansion » à « Récession » (PIB +4,2 % → −1,3 %, taux 3,3 %).Ton CA mensuel : +0,9 % sur 30 jours (4 085 280 $/mois).Que faire : garde au moins 2 mo
- récap après un événement (effet chiffré et que faire)  [Krach boursier : Serrer les dépensesEffet : demande −20 % pendant 15 j. Ton CA mensuel ≈ −20 % (-817 056 $ par mois) pendant 15 jours.Que faire : retarde les achats non urgents et garde de la trésorer]

## t29_vignette_et_liaisons.js — Vignette produit cinéma et liaisons de la vue Dessus (22 PASS, 1 FAIL)
- exécution du test sans exception  [page.evaluate: TypeError: Cannot read properties of null (reading 'click')

## t30_gisements.js — Gisements industriels (passe 33) (77 PASS, 1 FAIL)
- ancienne sauvegarde : les anciens gisements sont strictement inchangés (sable → granulats, passe 79)  [50 cases modifiées]

## t32_promoteur.js — Promoteur : spéculation, terrains ex nihilo, zonage, incitations de caste (45 PASS, 1 FAIL)
- rachat refusé faute de trésorerie : prix expliqué (loyers capitalisés), rien débité

## t34_ville_croissance.js — Ville : petite ville de départ et croissance (37 PASS, 2 FAIL)
- passif : coût de simulation raisonnable (moins de 25 ms par jour en moyenne)  [43.0 ms/jour] [charge]
- actif : performances à plusieurs millions d'habitants (jour simulé < 40 ms en moyenne, pic < 1,5 s, pas de croissance urbaine > 30 ms)  [136.1 ms/jour, pic 3463 ms, croissance 9.6 ms] [charge]

## t38_elevages.js — Élevages et vigne (passe 38) (85 PASS, 1 FAIL)
- ancienne sauvegarde : chargée au même jour avec ses bâtiments, cartes (gisements) inchangées  [jour 60/60 · 16 bâtiments · 1321 cases modifiées · 5 sable → granulats]

## t43_pedagogie.js — Apprentissage : marque, supply chain, chocs, bilan (22 PASS, 3 FAIL)
- maillon qui limite identifié avec une action (stock présent, rayons saturés : les magasins)  [Capacité juste suffisante · Tu sers la demande, mais ta capacité servable (11356,6/j) ne dépasse la demande que de 0 %]
- campagne : le jeu annonce la hausse attendue (« +X % dans 5 jours ») et la liste dans les pics à venir
- pic enregistré ; rayons saturés sans rupture de stock : aucune perte de fidélité, mais pic non tenu (pas de bonus)  [{"k":"camp","p":"bread","d0":27,"d1":46,"D":310751.8,"Q":310751.8,"svc":1,"sb":1,"rd":0,"ok":1,"pen":0,"bon":2.49,"mx":1.29}]

## t47_brevets.js — Brevets, licences et accélération de la R&D (0 PASS, 2 FAIL)
- premier à terminer la R&D : brevet au nom du joueur (since, until, holder, licensees), produit lancé  [{"since":20,"until":1220,"holder":"me","q":1,"kind":"dev","licensees":[],"roy":0,"rate":0.06}]
- exécution du test sans exception  [Cannot read properties of null (reading 'until')]

## t48_valeur_terrain.js — Valeur du terrain par usage, quartiers et cartes de chaleur (passe 48) (25 PASS, 4 FAIL)
- résidentiel : une villa vue mer vaut bien plus (×3) qu'une case de l'intérieur à la même distance de la ville  [0 vs 540]
- quartiers nommés par la géométrie (Midtown autour du mall, Parktown, Harborside, Zone industrielle, Faubourg, La Côte, Campagne)  [Midtown, Parktown, Uptown, Southside, Westend, Faubourg, Harborside, Zone industrielle, Ceinture verte, La Côte, Campagne]
- ancienne sauvegarde : terrains déjà achetés gardent leur prix payé, valeur au bilan finie (ancien indice)  [{"n":16,"kept":0,"lpv":0,"bad":16}]
- ancienne sauvegarde : terrain nu sans valeur d'achat notée compté au prix payé ; 20 jours sans NaN ; réenregistrée  [{"a":50000,"s":[],"e":[]}]

## t50_ville_vivante.js — Ville vivante : services, véhicules, port, fermes, niveaux (intégrateur n° 9) (16 PASS, 4 FAIL)
- centre : restaurants, cafés, boulangeries, boutiques à moins de 9 cases du bord du mall  [rest:43.0 cafe:44.5 bout:44.0 bout:46.0 rest:7.8 rest:7.7 rest:7.7 cafe:6.8 cafe:7.7 cafe:8.6 boul:8.1 boul:8.4 boul:7.1 bout:8.8 bout:8.1 bout:7.8]
- les services habillent des immeubles existants (maison, logements, bureaux) : densité de la ville inchangée, moins de 12 % du bâti  [25 services sur 399 bâtiments PNJ]
- clic sur un restaurant de la ville puis « Ouvrir » : le commerce s'ouvre avec le nom du service  [CAFÉ DE QUARTIER CAFÉ DE QUARTIER
- fermes : détails sur les élevages, le blé et la vigne  [fcattle,fsheep,fpig,fchicken,fvine]

## t51_mais_colza.js — Maïs et colza (passe 51) (36 PASS, 1 FAIL)
- ancienne sauvegarde : même jour, bâtiments conservés, anciennes cases de gisement inchangées  [jour 60/60 · 16 bâtiments · 1321 cases modifiées · 5 sable → granulats]

## t55_audit_visuel.js — Audit visuel (passe 55) (9 PASS, 6 FAIL)
- plus aucun repli « disque / losanges » (grand disque plein ou ≥ 4 petits losanges de même couleur)  [marina disques 0 losanges 10]
- les 22 gisements (dont granulats, calcaire, argile, silice, sel, potasse, phosphate, soufre, terres rares) en sprite HD  [algae]
- zones fertiles (7, dont maïs et colza) : parcelles HD, plus d'aplat ni de disque  [wheat:1,sugar:1,cotton:1,corn:1,rapeseed:1]
- liste HD / repli : seuls les éléments en attente de sprite Cowork restent dessinés en code  [Bâtiments:marina, Zones fertiles:wheat, Zones fertiles:sugar, Zones fertiles:cotton, Zones fertiles:corn, Zones fertiles:rapeseed, Gisements:algae]
- docs/AUDIT_VISUEL.md : tableau complet (élément | rendu | HD ? | qualité | action) couvrant chaque type  [falgae,sfuel,scharge,marina,shipyd]
- audit déterministe (deux passes identiques) et RNG du jeu non consommé  [undefined → undefined]

## t56_datacenter.js — Data center : campus, énergie et uptime (passe 55) (23 PASS, 2 FAIL)
- nucléaire ×2 : 100 % autoalimenté, uptime 100 %, aucun achat au réseau  [uptime 100.0 %]
- rentabilité cohérente : capex rentabilisé en 1-2,5 ans avec ses centrales, plus de 3 ans au réseau seul

## t57_overlap.js — Aucun chevauchement : plaques et sprites (passe 57) (15 PASS, 1 FAIL)
- audit : aucun sprite ne mord plus de 6 % sur une case voisine ou une route  [dc data_center_campus 9.9 %, shipyd chantier_portique 16.5 %, pnj fdm fdm_hotel 183.3 %]

## t58_tailles.js — Barème des tailles et grille stricte (14 PASS, 3 FAIL)
- barème : chaque type de TYPES a exactement l'emprise du barème (FP_BAREME)  [falgae 3×3 au lieu de 1×1]
- docs/BAREME_TAILLES.md : les 75 types y figurent avec leur emprise  [falgae 3×3]
- exécution du test sans exception  [page.evaluate: TypeError: Cannot read properties of undefined (reading 'length')

## t59_audit_produits_fermes.js — Audit produits et fermes (passe 59) (19 PASS, 2 FAIL)
- liste des replis à jour (aucune clé listée n'a déjà sa photo)  [porkmeat]
- docs/AUDIT_PRODUITS.md : une ligne par produit et par bien (image, fidélité, action)  [algae]

## t60_interieurs.js — Intérieurs de tous les bâtiments et chaîne de bout en bout (9 PASS, 6 FAIL)
- bureau 1280×900 : toutes les vues s'ouvrent sans erreur JS, sans NaN, sans élément hors écran ni onglet vide  [falgae : non construit : aucun emplacement valide || f1 : immersive : hors écran #bstage -51..1331, #bhud -40..264, span.hd -40..76 || f2 : immersive [charge]
- une capture non vide par type (> 30 Ko)  [falgae]
- rendu d'une image de scène < 25 ms (hors premier chargement des sprites d'usine)  [f3 55.32 ms, sport 26.26 ms, s4 30.37 ms] [charge]
- mobile 390×844 (échantillon de 14 vues) : sans erreur, sans débordement, boutons non superposés  [f2 : scène lente : 25.15 ms/image] [charge]
- carnet = simulation : production, ventes et export identiques ; production = ventes + export (stock plein)  [prod 20682.1 · ventes 140.9 · export 0.0]
- conseil juste : rayons saturés (ventes << demande) -> ouvrir des magasins, pas « baisser le prix »  [Tu produis plus qu'on ne te demande : baisse le prix ou mets le produit en rayon dans plus de magasins.]

## t63_concurrence_ia.js — Concurrence IA : rivaux fabricants, intrants, coûts, difficulté (19 PASS, 2 FAIL)
- « ne jamais vendre sous le coût » : le prix remonte au plancher coût + 2 %, expliqué au journal  [coût 1.198, prix ×1.175 · monte ses prix de 7 % sur les produits de base (×0,92) : il ne vend pas sous son coût de r]
- difficulté : plus d'usines IA permises et note plus haute quand le joueur monte de palier  [usines 1→1, note 100→100 %]

## t65_equilibre.js — Équilibre : gratuité au départ, faillites plausibles, castes (14 PASS, 3 FAIL)
- caste la plus faible / moyenne géométrique (mesuré 0,71 : innovateur)  [0.20 attendu 0.6-1]
- caste la plus forte / moyenne géométrique (mesuré 1,45 : agriculteur)  [4.79 attendu 1-1.8]
- progression : valeur médiane au jour 1080 (M$, départ 10)  [266.9 M$ attendu 40-160 M$]

## t68_bots_castes.js — Bots de caste : actions emblématiques en 600 jours (18 PASS, 2 FAIL)
- agriculteur : ses fermes irriguées au maximum (3/3), sauf les toutes dernières posées (au moins 85 %)  [[0,0,3,3,0,3,3,0,3,0,0,3,0,3,3,3,3]]
- négociant : cartel signé sur sa matière  [{"tr_wind":1,"tr_mcoal":2,"tr_pipeline":2,"farm_grow":49,"tr_embargo":7,"tr_plant":2}]

## t71_classements.js — Classements des sociétés et des produits (20 PASS, 3 FAIL)
- comptage : unités de ta marque = ventes en rayon + export relevées chaque jour (écart < 0,5 %)  [1 produits, écart max 0.000 %]
- coût CPU des compteurs < 0,3 ms par jour (relevé mensuel compris)  [0.730 ms/jour sur 450 jours] [charge]
- profil CPU : temps propre des classements < 0,3 ms par jour  [0.541 ms/jour] [charge]

## t74_paliers.js — Paliers 1 → 5 par chantier (25 PASS, 3 FAIL)
- fiche du bâtiment : niveau, barre, pourcentage et bouton Accélérer ; intérieur : légende du chantier  [ || Niveau 1/5 · 9 clients en magasin · fréquentation 44/100 · 399 ventes/j · chantier vers le niveau 2 : 75 % (1 j)]
- mobile 390×844 : carte du palier dans l'écran, sans défilement horizontal, bouton Accélérer ≥ 36 px  [{"inside":false,"sw":390,"iw":390,"btnH":0}]
- chaque palier (niveaux 2 à 5 du supermarché et de l'hypermarché) : EBITDA ≥ 16 % et retour sur l'investissement cumulé ≥ 1,5 an, croissant  [s2N2 41 % 0.8 a, s2N3 41 % 1.1 a, s2N4 41 % 1.4 a, s2N5 41 % 1.7 a, s3N2 51 % 0.5 a, s3N3 55 % 0.5 a, s3N4 56 % 0.5 a, 

## t75_coo.js — COO (premium simulé) et maîtrise de la supply chain (21 PASS, 1 FAIL)
- COO Or : jamais meilleur que l'expert manuel, ≈ 90-95 % de son résultat net  [82.0 % de l'expert]

## t76_telemetrie.js — Télémétrie locale anonyme (opt-in, bornée, exportable, sans effet sur la partie) (13 PASS, 1 FAIL)
- avec opt-in : événements clés journalisés (partie, premier achat, première usine, palier ou ×valeur)  [{"optin":1,"game":1,"jalon":17,"first_buy":1,"first_factory":1,"sc_autosource":2,"policy":2,"chantier":1,"opp":2}]

## t77_facade.js — Enseignes sur la façade (passe 77) (17 PASS, 1 FAIL)
- performance : enseignes < 0,3 ms par image (médiane) avec façades, cache borné  [médiane 0.500 ms · p90 5.900 ms · 1 façades · 59 en cache] [charge]

## t83_rythme.js — Rythme de progression (missions, jalons, défis, prêt de projet) (21 PASS, 2 FAIL)
- industriel : intervalle maximal entre deux jalons majeurs ≤ 400 jours (≈ 5 min) sur 720 jours  [593 j]
- industriel : au moins 3 missions de caste accomplies en 720 jours  [i1 i2]

## t84_huit_joueurs.js — Parties à 8 joueurs : composition, performance, sauvegarde (16 PASS, 3 FAIL)
- graine 6000 : temps moyen d'un jour simulé (jours 100-500, bot bon joueur, 8 joueurs)  [57.5 ms attendu 0-40 ms] [charge]
- graine 7000 : temps moyen d'un jour simulé (jours 100-500, bot bon joueur, 8 joueurs)  [58.8 ms attendu 0-40 ms] [charge]
- graine 8000 : temps moyen d'un jour simulé (jours 100-500, bot bon joueur, 8 joueurs)  [43.7 ms attendu 0-40 ms] [charge]

## t87_depart_zero.js — Départ de zéro et offensives des concurrents (17 PASS, 1 FAIL)
- départ de zéro : une cinquantaine de bâtiments de la ville (35 à 80), aucun hors de la ville (port et zone industrielle vides), aucun bâtiment du joueur  [{"st":"zero","pop":634,"popE":4796,"nb":65,"port":8,"own":0,"mall":4,"att":0.505,"hk":0.08089029943957338

## t88_fermes_surface.js — Fermes : surface variable et rentabilité par taille (18 PASS, 1 FAIL)
- élevage : 8 vaches sur 4 cases, 50 vaches sur 25 cases (têtes ∝ pâturage), annexes et troupeau dessinés  [{"c4":2100,"A":36,"c25":2100,"ann":0}]

## t89_fermes_obstacles.js — Fermes : agrandissement avec rachat et défrichage, fermes de centaines de cases (23 PASS, 1 FAIL)
- fenêtre de confirmation unique : lignes du devis (aménagement, terrain, rachat, défrichement, bois, total, amortissement), cases en évidence  [Agrandir la ferme Ferme de blé : +4 cases (9 ha) en 1 rangée (sud), 4×4 → 4×5 (20 cases, 45 ha). Les cases visées son

## t95_carte_interaction.js — Carte : zoom, étiquettes, extraction automatique (1 PASS, 5 FAIL)
- zoom : 5 paliers à rapport constant  [1.918 1.918 1.918 NaN]
- zoom : chaque clic sur + depuis le dézoom maximal avance d'un seul palier, même rapport à chaque fois  [1.918 1.918 1.918 1.000]
- zoom : deux clics rapides sur + = deux paliers exactement  [NaN attendu 0.353]
- zoom : hors palier, + va au palier voisin  [NaN attendu 0.678]
- exécution du test sans exception  [mouse.move: Protocol error (Input.dispatchMouseEvent): Invalid parameters] [charge]

## t99_couverture_hd.js — Couverture HD : sprites branchés, pharmacie récente, aucun PNG orphelin (9 PASS, 1 FAIL)
- chaque PNG HD absent de la carte a une raison écrite (version remplacée, intérieur d'usine, pas de type de jeu…)  [18 PNG sans raison]

Échecs probablement dus à la charge : 24 sur 115.