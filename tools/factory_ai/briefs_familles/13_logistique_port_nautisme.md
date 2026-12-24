# Brief producteur : famille 13 — Logistique, port et nautisme (entrepôts, terminal portuaire, port de plaisance, chantier naval)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Donner au **terminal portuaire** une vraie vie : navire à quai, portiques qui soulèvent un conteneur, piles de conteneurs de 3 à 4 hauts à tôle ondulée, chariots cavaliers, portail et douane (guérite, barrière levante, pont-bascule), voie d'accès, quai de chargement ferroviaire/routier ; fin des lots d'asphalte vides, des conteneurs de 6 px sans ombre, de l'eau en écailles (l'eau animée est une piste **code**).
- **Entrepôt** (`wh`) et **entrepôt en ligne** (`ewh`) : réception -> stockage (racks) -> préparation -> expédition avec le bon nombre de quais, une hauteur de 8 à 12 m (au lieu de 2,7 m), `ewh` distinct de `wh` (zone de tri, convoyeurs, camionnettes, étiquetage).
- **Port de plaisance** (`marina`) et **chantier naval** (`shipyd`) : pontons accessibles, bateaux dans l'eau, capitainerie, pompe à carburant nautique ; cale, portique de levage qui porte une coque, travelift, hall de coque, remorqueur ; intérieurs dédiés (scènes `blender_guichets.py` v2 déjà écrites : à auditer au § 9, remplacent le repli « guichets » Q1).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `wh` | Entrepôt | 1x1 | A (après miroir) ; ≈ 2,7 m de haut ; int 1 quai, racks jouet |
| `ewh` | Entrepôt logistique en ligne | 2x2 | B (même sprite agrandi) |
| `port` | Terminal portuaire | 2x2 | B (petit bureau sur grande dalle vide) ; int Q2 |
| `shipyd` | Chantier naval | 3x3 | sprites v2 : `chantier_naval_v2`, `chantier_travelift_v2`, `chantier_remorqueur_v2` ; int Q1 |
| `marina` | Port de plaisance | 2x2 | lisible ; int Q1 |

**Priorité** : impact 5 x visibilité 4 = **20 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V P G E S O · **Vague de lancement** : 3

**État actuel détaillé** : Captures 06 et 07 : **port large 1,34 et port proche 1,17 = les deux plus mauvaises du jeu** (blocs plats 42 à 45 %, neutres 67 à 81 %, eau en écailles, conteneurs en blocs flous, 0,0 à 0,1 % de pixels animés [hypothèse hors headless]). `LISTE_AMELIORATIONS_VISUELS.md` N5, N7, N12, K8. Bibliothèque déjà écrite : `blender_guichets_lib.py` (voilier, yacht, voiture, camion-citerne, pompes, portiques, ponton, eau).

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
Écrire `tools/factory_ai/conception/13_logistique_port_nautisme/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | terminal sans navire ni grue active ; un portique pour un quai de trois ; couleurs jouet ; entrepôt de 2,7 m ; marina/chantier = bureau de guichets. |
| Processus métier | Port : navire -> portique -> conteneur -> parc -> portail -> camion/train ; entrepôt : réception -> contrôle -> stockage -> prélèvement -> colisage -> expédition ; marina : arrivée -> amarrage -> avitaillement -> hivernage ; chantier : coque -> mise à l'eau -> armement. |
| Plan type (ordre des zones) | Quai (portiques, navire) -> parc à conteneurs -> zone de contrôle (douane, scanner) -> portail et pont-bascule -> routes et voie ferrée ; entrepôt : quais d'un côté, racks, quais de l'autre ; marina : capitainerie, pontons, carburant, hangar, parking. |
| Dimensions en mètres | Conteneur 20' 6,06 x 2,44 x 2,59 m, 40' 12,19 m ; pile de 3 à 4 (6 au maximum) ; portique de quai portée 40 à 60 m ; chariot cavalier 7 x 4 m ; allée entre piles 12 à 20 m ; quai d'entrepôt : porte tous les 3,5 à 4 m ; rack allée 1,8 à 3,6 m, hauteur 8 à 12 m ; ponton 2 à 3 m de large ; voilier 10 à 15 m ; yacht 15 à 30 m ; travelift 20 t [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Conteneur : navire -> portique -> chariot -> pile -> camion ; camions : route -> portail -> parc -> sortie ; personnes : parking -> vestiaire -> poste ; bateaux : mer -> ponton -> cale -> hangar. |
| Équipements | portiques de quai, grues mobiles, chariots cavaliers, reach-stackers, piles de conteneurs, pont-bascule, scanner, guérite, rack, convoyeur, quais niveleurs, pontons, bouées, cale de halage, travelift, portique de mise à l'eau. |
| Effectifs et métiers | Grutier, docker, conducteur de chariot, agent de douane, signaleur, cariste, préparateur, capitaine de port, plaisancier, soudeur naval. |
| Sécurité, hygiène, réglementation | ISPS (clôture, portail, contrôle d'accès) [À VÉRIFIER], EPI (casque, gilet, chaussures), passages piétons marqués, zones de levage interdites, gilets de sauvetage sur les pontons, extincteurs, bacs de rétention de carburant. |
| Ambiance et vieillissement | Rouille aux coques, traces de pneus, flaques, huile sur le quai, mouettes (calque code), sillages (voie code), cordages. |
| Ce qu'on garde et ce qu'on compresse | 1 navire, 2 portiques, 3 à 4 piles de 3 à 4 hauts ; entrepôt de 4 à 6 quais ; marina de 12 à 20 bateaux visibles pour `berths` 60. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « container terminal layout quay cranes yard blocks gate »
- « port gate complex layout truck lanes weighbridge inspection »
- « warehouse design dock door spacing racking aisle width »
- « e-commerce fulfillment center layout sortation conveyor »
- « marina layout dock dimensions fairway width »
- « boatyard layout travel lift launch ramp dimensions »
- « shipyard slipway layout hull construction crane »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
**Port** : navire à quai -> portique -> parc à conteneurs -> portail/douane -> route ou voie ferrée -> camion. **Entrepôt** : quai de réception -> racks -> préparation -> quai d'expédition. **Marina** : mer -> ponton -> bateau -> capitainerie / carburant. **Chantier naval** : coque en construction -> portique de levage -> cale -> mise à l'eau.

**Trois maillons visibles (F+11)** : entrée = navire / camion / bateau qui arrive ; cœur = portique + piles / racks / pontons / cale ; sortie = camion chargé, navire chargé, bateau mis à l'eau.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : navire <-> quai <-> parc <-> portail <-> camion ; chaque arête avec son engin.
- Personnes : parking -> vestiaire -> poste ; douane : file de camions et agent.
- Véhicules : voie d'accès -> portail -> bascule -> parc -> sortie ; **un véhicule routier ne roule jamais sur un ponton ni dans l'eau** ; chariots cavaliers dans leurs allées.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Portique de quai / mobile | 2 (port), 1 (chantier) | portée 40-60 m | soulève réellement un conteneur ou une coque |
| Piles de conteneurs | 3 à 6 piles | 3-4 hauts, 6,06 / 12,19 m | tôle ondulée, couleurs sobres, ombres |
| Portail + guérite + bascule | 1 | — | barrière levante, camion |
| Quais d'entrepôt | 4 à 8 (`wh` 2 à 4) | 2,4-3 m, pas 3,5-4 m | camion collé |
| Pontons + bateaux | 12 à 20 | ponton 2-3 m, voilier 10-15 m | bateau amarré dans l'eau |
| Cale / travelift | 1 | 20 t | coque sur chantier |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| conducteur_camion (grutier) | manœuvre le portique | cabine | casque, gilet | assis |
| ouvrier_usine (docker) | accroche un conteneur | crochet | casque, gilet, gants | machine |
| cadre_costume (douane) | contrôle un camion | tablette | uniforme | tablette |
| ouvrier_usine (cariste) | charge une palette | chariot | casque, gilet | assis |
| client (plaisancier) | amarre son bateau | cordage | gilet de sauvetage | porte_caisse / debout |
| ouvrier_usine (soudeur) | soude une coque | poste à souder | masque, tablier | travail_penche |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Camion porte-conteneur / porteur | enlève un conteneur | parc / portail | 1 cabine, conteneur posé sur châssis |
| Chariot cavalier | déplace une pile | allées | 1 conducteur |
| Navire (cargo, pétrolier) | charge/décharge | quai | amarré, coque existante `coque_*` |
| Voilier / yacht | amarré | ponton | dans l'eau (flottaison correcte) |
| Travelift | lève un bateau | cale | charge portée |

## 8. États et variantes
- Navire plein / vide (tirant d'eau) ; piles complètes / partielles ; portique en action / à l'arrêt ; entrepôt plein / à moitié ; marina remplie à 60 / 100 % ; chantier à 3 stades de construction ; eau (voie code).

## 9. Densités à sourcer
- Piles de 3 à 4 hauts, 6 au plus ; allée 12-20 m entre piles ; 1 porte de quai tous les 3,5-4 m ; 12 à 20 bateaux / `berths` 60 (compression 1 pour 3 à 5) [CHOIX].

## 10. Portes et accès à rendre visibles
- Portail du terminal avec guérite ; barrière levante ; porte de quai de l'entrepôt (sectionnelle) ; porte de la capitainerie ; portillon du ponton (accès contrôlé) ; porte de la halle de coque.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Nombre de portiques, de quais, de pontons, de cales identique dehors/dedans ; couleurs de portique identiques (bleu dehors/jaune dedans = défaut N12) ; `port.jobs` 30, `shipyd.cales` 2, `marina.berths` 60 visibles dans l'ordre de grandeur.

## 12. Pièges connus de cette famille
- Lots d'asphalte vides ; conteneurs de 6 px sans ombre ; navire sans amarrage ; camion devant le navire ; portique sans charge ; bateau au sec sans cale ; chantier naval = guichets ; couleurs jouet saturées (S > 0,6 <= 25 %).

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
| Conteneurs | tailles 6,06 / 12,19 m +/- 25 % ; piles de 3 à 4 ; ombre ; définition >= 0,6 px/px à zoom 1,4 (C3) | `d_echelle_meta`, `AUDIT_ESTHETIQUE.md` |
| Portiques | ≥ 1 portique soulève un conteneur ; navire amarré | lecture |
| Blocs plats | <= 25 % (G2) au lieu de 42-45 % | `metriques_aaa.py` |
| Entrepôt | hauteur 8-12 m / 1,4 ; quais >= 4 à pas de 3,5-4 m ; `ewh` distinct de `wh` | `d_echelle_meta` |
| Nautisme | bateaux dans l'eau, ponton accessible, portique de cale chargé ; 0 bateau flottant | lecture |
| Accès routier | route -> portail -> quai démontrés | `verifier_flux` |

## 14. Livrables et calendrier des portes
- 5 extérieurs et 5 intérieurs (v2 pour marina/chantier à auditer) ; kit conteneurs, portiques, chariots cavaliers ; recherche commune + une pour la marina.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Eau animée du port (reflets, écume, sillage) : voie code, à lancer en parallèle ? (hors ce brief)
