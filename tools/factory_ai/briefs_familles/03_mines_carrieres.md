# Brief producteur : famille 3 — Mines et carrières (extraction solide)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Remplacer le « diorama sur socle » (pente 0,62-0,71, flanc de terre 60-78 px, X2) et la même dalle recolorée pour tous les métaux (X5) par **un kit extérieur paramétré** (fosse en gradins, piste de roulage, concasseur, convoyeur, tas, bascule, atelier, bureau, clôture) dont **la couleur du minerai, le bac, les engins et la forme de la fosse varient selon le minerai**.
- 3 **gabarits intérieurs** (coupe) : **fosse à ciel ouvert** (fer, charbon, cuivre, or, nickel-chrome, bauxite, zinc, graphite, phosphate, carrières), **puits / galerie** (selon recherche : mines en profondeur, potasse, sel gemme), **saumure / évaporation** (lithium, éventuellement potasse).
- Chaque intérieur montre la **chaîne** : front de taille -> chargement -> piste -> concassage -> convoyeur -> tas -> expédition, avec la profondeur de la fosse, plus le centre de concassage `crush`.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `mcoal` `miron` `mcopper` `mgold` `mnicr` `mbauxite` `mzinc` `mlithium` `mgraphite` `mphos` `mpotash` | 11 mines | 1x1 | B (diorama) ; `mpotash` C (sol fuchsia) ; `mlithium` cyan vif |
| `qsalt` `qsilica` `qclay` | sel gemme, silice, argile | 1x1 | B (partagent un sprite) |
| `qgravel` `qlime` | granulats, calcaire | 1x1 | B (pelleteuse de 25 px sur fosse plate) |
| `crush` | centre de concassage (option de `qgravel`) | 1x1 | C (reprend la carrière) |
| `xp` `xm` `xg` | exploitation automatique (outils) | — | sans sprite propre |

**Priorité** : impact 4 x visibilité 3 = **12 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V G C S M · **Vague de lancement** : 7

**État actuel détaillé** : Capture non faite pour les mines (hors des 12 contextes d'`ECART_REFERENCES_AAA.md`). `LISTE_AMELIORATIONS_VISUELS.md` : X1 gisements « pâte à modeler », X2 pente, X3 mines vides, X5 intérieur identique pour tous les métaux, X9 pas de poussière ni de camions. `ASSETS_A_REVOIR.md` § A : ~40 sprites en diorama à refaire (gisements, mines, carrières).

## 2. Contrat technique commun (identique pour toutes les familles)
- **Méthode** : `tools/factory_ai/METHODE_BATIMENT_INTELLIGENT.md` (étapes E0 à E13, portes P1 revue de plan, P2 audit, P3 Rémy). **Aucun rendu avant la porte P1.**
- **Règles d'audit** : `tools/factory_ai/PROTOCOLE_AUDIT.md` § 1 à § 9 (F+1 à F+14, niveau AAA § 8). Le producteur ne valide jamais seul : un auditeur indépendant relit CHAQUE tuile.
- **Projection du jeu** : caméra `tools/factory_ai/blender_iso_gabarit.py` (orthographique, rotation 60° / 0° / 45°, pente de dalle 0,500, 2:1) ; 1 case = 10 m ; ppc 396 px par case (3 x le jeu) ; 8,091 px par mètre vertical à l'échelle du jeu ; soleil haut-gauche (flanc gauche clair, flanc droit sombre, ombre vers le bas-droite) ; sol plat SANS épaisseur ; fond transparent ; `verifier_regles.py` R1 à R15 sans KO. Repère : u vers le bas-droite, v vers le bas-gauche, en mètres.
- **Échelle commune** : humain 1,75 m (14 px à zoom 1 pour une silhouette du jeu), porte 0,9 x 2,1 m, étage 3,3 m, voiture 4,5 m, camion porteur 9 m (UNE cabine), palette EUR 1,2 x 0,8 m, conteneur 20' = 6,06 m ; tout objet entre 0,7 et 1,4 x sa taille réelle ; extérieur et intérieur à la même échelle.
- **Sprites posés** : humains, véhicules, engins et animaux sont des sprites propres de la bibliothèque commune (`PLAN_BATIMENTS_INTELLIGENTS.md` § 5), posés sur un polygone de sol praticable du plan ; chaque pose est écrite dans `meta.json`. Jamais d'être vivant ni de véhicule peint par un modèle d'image.
- **Calques** : image + `_ombre.png` + `_emission.png` (même taille, mêmes ancres).
- **Interdits** : texte lisible, logo, marque ; asset verrouillé régénéré (nouveau nom `_v2`, `_v3`) ; push ; intégration au jeu sans accord de Rémy ; un seul job lourd à la fois ; palette 256 couleurs au rendu final ; objet sans raison (4 questions : soutien, fonction, action, d'où/où).
- **Nommage** : `assets/phase2_hd_cloud/pilote/<type>_ext_vN.png` et `<type>_int_vN.png` ; dossier de conception `tools/factory_ai/conception/<famille>/` ; audits `assets/_apercus/audit/<type>_vN/`.

## 3. Dossier de recherche réelle à compléter (étape E1)
Écrire `tools/factory_ai/conception/03_mines_carrieres/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | même dalle brune pour tous les métaux, fosse = ombre brune sans profondeur, pelleteuse 30-40 px, hexagones de lithium, aucune piste ni camion, minerai dont la couleur ne dit rien. |
| Processus métier | Forage et tir -> chargement -> transport -> concassage primaire -> criblage -> stockage -> expédition (camion, wagon, convoyeur) ; spécificités : or (lixiviation ou gravité), lithium (saumure en bassins, évaporation), potasse/sel (mine souterraine ou dissolution), charbon (tri, lavage), bauxite (vers alumine) [À VÉRIFIER]. |
| Plan type (ordre des zones) | Fosse en gradins ; piste en pente douce ; plate-forme de concassage ; stock par granulométrie ; atelier de maintenance ; bureau + vestiaires ; pont-bascule ; aire de stationnement des engins ; bassin de décantation ; clôture et portail. |
| Dimensions en mètres | Gradin 10 à 15 m ; pente de piste <= 10 % ; piste à deux voies = environ 3,5 x la largeur du camion ; dumper 40 t ≈ 8 x 4,5 m ; pelle 40 à 90 t ≈ 10 à 13 m ; concasseur à mâchoires ≈ 10 x 3 m ; convoyeur 1 à 1,6 m de large ; tas conique 8 à 15 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Matière : front -> pelle -> dumper -> trémie -> concasseur -> convoyeur -> tas -> chargement -> camion ; personnes : vestiaire -> atelier / poste ; véhicules : sens unique sur la piste, croisements aux aires d'évitement, camions de sortie par la bascule. |
| Équipements | pelle hydraulique, chargeuse, dumper, camion benne, foreuse, concasseur, crible, convoyeurs, trémie, tas, pont-bascule, citerne de gazole, atelier, bassin, éclairage, bâtiment de pompage. |
| Effectifs et métiers | Conducteur de pelle / de dumper, boutefeu, mécanicien, agent de bascule, géomètre, chef de poste ; `jobs` du jeu 4 à 16. |
| Sécurité, hygiène, réglementation | EPI (casque, gilet, lunettes, protections auditives, masque anti-poussière), balisage de la zone de tir, merlons de sécurité autour de la fosse, distance de sécurité, arrosage des pistes. |
| Ambiance et vieillissement | Poussière, traces de pneus, éboulis, flaques d'eau rouge/brune, graisse sur les engins, couleur du minerai sur le sol. |
| Ce qu'on garde et ce qu'on compresse | Une fosse de 10 x 10 m ne représente pas une fosse réelle (centaines de mètres) : garder les engins à vraie taille, 1 à 2 gradins visibles, 1 piste, 1 concasseur ; annoncer la compression. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « open pit mine layout haul road design width ratio truck »
- « aggregate quarry plant layout crusher screen stockpile »
- « mine site plan weighbridge workshop haul truck »
- « lithium brine evaporation pond layout »
- « salt mine surface facilities layout »
- « gold mine heap leach layout »
- « guide sécurité carrière arrêté zone de tir balisage »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Front de taille -> chargement (pelle / chargeuse) -> transport (dumper sur piste à sens défini) -> concassage et criblage -> convoyeur -> stock par catégorie -> pont-bascule -> camion qui sort.

**Trois maillons visibles (F+11)** : entrée = front de taille avec engin qui charge ; cœur = concasseur + convoyeur ; sortie = tas + camion chargé à la bascule.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : front -> dumper -> trémie -> convoyeur -> tas -> camion (chaque arête a son engin ou son tapis).
- Véhicules : piste en boucle ou à deux voies avec aires d'évitement ; **aucun véhicule sur la plate-forme piétonne**.
- Personnes : vestiaire -> atelier -> poste ; passages piétons marqués au croisement des pistes.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Fosse en gradins | 1 | gradin 10-15 m [À VÉRIFIER] | profondeur lisible (ombres + parois) |
| Concasseur + crible | 1 + 1 | 10 x 3 m ; 6 x 2 m [À VÉRIFIER] | relié à la trémie et au convoyeur |
| Convoyeur | 1 à 2 | largeur 1 à 1,6 m | va du concasseur au tas |
| Tas par catégorie | 2 à 3 | cônes 8-15 m | couleur du minerai |
| Pont-bascule + bureau | 1 | 18 x 3 m | camion dessus ou devant |
| Pelle, dumper, chargeuse | 1 + 2 + 1 | voir ci-dessus | 1 cabine, en action |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| conducteur_engin | charge le dumper | pelle | casque, gilet, lunettes | assis |
| ouvrier_usine (variante mine) | surveille le concasseur | armoire de commande | casque, protections auditives, masque | machine |
| conducteur_camion | pèse le chargement | pont-bascule | gilet, casque | assis / debout |
| technicienne ou géomètre | relève la fosse | tablette, trépied | casque, gilet | tablette |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Dumper | transport du minerai | piste -> trémie | 1 cabine, benne pleine ou vide selon le sens |
| Pelle hydraulique | chargement | front de taille | bras tourné vers le dumper |
| Camion benne de sortie | expédition | pont-bascule | 1 cabine, bâché si granulats fins |

## 8. États et variantes
- Engins : un qui charge, un qui roule, un à l'arrêt à l'atelier ; tas à des hauteurs différentes ; trémie pleine / vide.
- Piste mouillée / sèche ; poussière sur le concasseur ; traces de pneus ; deux mines du même type ont des gradins différents.

## 9. Densités à sourcer
- 3 à 5 engins et 3 à 5 humains par case [CHOIX, à confirmer] ; piste >= 3,5 x largeur du camion.
- Tas : 2 à 3 par site.

## 10. Portes et accès à rendre visibles
- Portail à guérite et barrière levante à l'entrée du site ; porte de l'atelier (sectionnelle 4 à 5 m) ; porte du bureau ; sas du vestiaire ; accès au concasseur par escalier.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Intérieur = coupe de la fosse AVEC le même nombre de gradins, la même position de piste, de concasseur et de bascule que l'extérieur.
- Couleur du minerai identique dehors/dedans ; `ext` et `rate` du type = engins et cadence visibles.

## 12. Pièges connus de cette famille
- Une seule dalle recolorée pour tous les métaux ; pente de sprite hors 0,44-0,58 ; fosse sans profondeur ; pelle minuscule ; camion à deux cabines ; convoyeur qui ne va nulle part ; potasse rose fuchsia (hors charte) ; lithium cyan vif ; poussière absente.

## 13. Critères de recette chiffrés
Une livraison est RECEVABLE seulement si TOUTES les lignes passent (mesure ou lecture indiquée) ; l'auditeur refait les mesures de son côté.

| Critère | Seuil | Outil / méthode |
|---|---|---|
| Géométrie du jeu | R1 à R15 : 0 KO (pente 0,500 +/- 0,03, losange 2:1, sol sans épaisseur, ancre, silhouette IoU >= 0,90, lumière haut-gauche) | `verifier_regles.py` |
| Flux | `verifier_flux` : n/n chemins, 0 impasse, 0 rupture ; flèches `flux_F9.jpg` jointes | `verifier_flux`, `tracer_flux` (à écrire au Lot 0) |
| Échelle | u unique ; chaque référence 0,7 à 1,4 x sa taille réelle ; dimensions ext/int écart <= 25 % | `d_proportions --echelle`, `d_echelle_meta` |
| Acteurs | >= 1 humain actif par case d'emprise (min 2), >= 2 métiers, >= 3 poses différentes, 100 % avec verbe, poste, outil, tenue ; 0 en lévitation | `d_poste`, `d_levitation_meta`, lecture |
| Densité | dans la fourchette sourcée de la recherche ; recouvrement de sprites posés <= 35 % | `d_chevauchement_meta` |
| États | >= 1 contraste propre/sale ET plein/vide par zone ; >= 3 traces d'usage ; 2 exemplaires voisins différents | lecture, `d_doublons` |
| Accès | 100 % des zones fermées ont une porte visible (face +u ou +v) dehors ET dedans | `d_portes`, lecture |
| Rien sans raison | 0 orphelin ; décoratifs <= 10 % ; 0 objet sur un toit (hors équipements techniques) | `d_inventaire_orphelins`, `d_objets_sur_toit` |
| Cohérence jeu | compteurs du plan = champs du type (`rec`, `ext`, `slots`, `berths`, `jobs`...) à 25 % près | `d_economie` |
| AAA (second verdict) | C1 >= 5 types de détail par façade ; G1 >= 4 types de micro-récit par 4 x 4 cases ; G2 blocs plats <= 25 % ; J1 neutres <= 60 % et très saturés <= 25 % ; J2 <= 6 familles de teinte ; D1 ombre présente ; H2 ext = int | `metriques_aaa.py`, lecture |
| Audit | F+1 à F+14 passées, 0 critique, 0 majeur ; <= 3 tours ; registre avec étape d'origine | `PROTOCOLE_AUDIT.md` § 9 |
| Distinction des minerais | couleur du minerai + forme de fosse distinguables (11 mines, 3 carrières) ; 8 teintes de minerai distinctes (DeltaE >= 15 entre deux minerais voisins) | mesure de teinte + relecture aveugle |
| Profondeur de fosse | ≥ 2 gradins visibles, parois avec ombre ; hauteur de gradin 0,7 à 1,4 x la valeur sourcée | `d_proportions` |
| Chaîne visible | front, engin qui charge, piste, concasseur, convoyeur, tas, bascule : 7 maillons sur 7 | flèches `flux_F9.jpg` |
| Engins | ≥ 3 engins avec une seule cabine ; taille 0,7-1,4 x réel | `d_vehicule_meta` |
| Pente du sprite | 0,500 +/- 0,03, flanc de terre <= 1,5 px | `verifier_regles.py` |

## 14. Livrables et calendrier des portes
- kit extérieur paramétré (11 mines + 3 carrières + 2 BTP + concassage) ; 3 intérieurs ; bibliothèque d'engins ; `RECHERCHE.md` commune + une fiche par minerai.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Garde-t-on les 3 gabarits intérieurs (fosse, puits, saumure) ou un seul par catégorie du jeu ?
