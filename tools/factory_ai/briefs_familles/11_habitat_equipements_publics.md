# Brief producteur : famille 11 — Habitat et équipements publics (ville)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Mettre de la **vie** dans la ville : habitants à l'échelle (14 px), voitures garées, bus, jardins, linge, poubelles, boîtes aux lettres, enfants devant l'école, ambulance au garage de l'hôpital, camion de pompiers à la caserne.
- Intérieur de `res` (logement du joueur) : coupe d'un immeuble avec paliers, cage d'escalier, 3 à 4 logements différents (famille, étudiant, retraité) ; si Rémy le veut (décision D6) : coupes de l'hôpital, de l'école, de la mairie.
- Corriger les pictogrammes géants sur les toits (boulangerie, café, restaurant, école, hôpital, station-service) et les équipements en code (police, pompiers).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `res` | Logements (joueur) | 1x1 | A ; int salon de 2 poupées (V4) |
| `house`, `res:bas`, `res:moyen`, `res:tour`, `off:bas`, `off:moyen`, `off:tour` | bâti de la ville | 1x1 | A ; fiche immeuble |
| `mon:hospital` (3x3), `mon:lycee` (3x2), `mon:college` (2x2), `mon:hall` (2x2), `mon:maternelle`, `mon:garderie` | santé, éducation, administration | 1x1 à 3x3 | B (pictogrammes géants) / A (mairie) |
| `mon:police`, `mon:fire` | police, pompiers | 1x1 | code (procédural) |
| église, parc, barre HLM, bâtiment abandonné | décor de ville | 1x1 | A |

**Priorité** : impact 2 x visibilité 5 = **10 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V S · **Vague de lancement** : 11

**État actuel détaillé** : Capture 03 « rue proche » = 2,03 / 3, passants du Mall au niveau Anno (25 px pour 1,75 m, ombre de contact) ; ville grise (51 à 62 % de pixels neutres) ; maisons de ≈ 12 m sur lots gris vides ≈ 60 % de dalle nue (V6) ; passants de 15-20 px silhouettes sombres sans gestes lisibles (V7) ; bus ≈ 7,8 m pour 12 m réels. Style de la ville : décision en attente (D5, `ASSETS_A_REVOIR.md` § C).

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
Écrire `tools/factory_ai/conception/11_habitat_equipements_publics/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | lots vides, pictogrammes géants, passants sans gestes, bus trop petit, aucun habitant visible. |
| Processus métier | Habitat : rue -> porte -> escalier -> palier -> logement ; hôpital : urgences -> accueil -> consultations -> chambres ; école : entrée -> cour -> classes -> cantine ; pompiers : alerte -> garage -> départ. |
| Plan type (ordre des zones) | Trottoir -> entrée -> hall -> escalier -> palier ; jardin, garage, poubelles ; hôpital : parking, urgences, ambulances, hélistation. |
| Dimensions en mètres | Étage 2,5 à 3,3 m ; porte d'entrée 0,9 à 1,0 m ; maison 8 x 10 m ; immeuble 20 x 12 m ; classe 8 x 7 m ; ambulance 5,5 m ; camion de pompiers 9 à 10 m ; bus 12 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Habitants : logement -> rue -> arrêt de bus ; urgences : ambulance -> accueil ; école : parents -> portail -> cour ; collecte des déchets : camion -> poubelles. |
| Équipements | boîtes aux lettres, poubelles, bancs, lampadaires, arrêt de bus, passages piétons, bornes, toboggans, portails. |
| Effectifs et métiers | Habitants (adultes, enfants, retraités), infirmier, médecin, enseignant, agent d'accueil, pompier, policier. |
| Sécurité, hygiène, réglementation | Issues, extincteurs, portail d'école, accès pompiers, sortie des urgences. |
| Ambiance et vieillissement | Linge aux fenêtres, volets, plantes de balcon, vélos, trottinettes, graffitis (sans texte lisible), éclairage des fenêtres (émission). |
| Ce qu'on garde et ce qu'on compresse | Un tronçon de rue de 2 x 2 cases suffit ; 3 à 6 habitants visibles par case. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « residential street furniture dimensions mailbox bin bench »
- « hospital site plan emergency entrance ambulance bay »
- « school campus layout playground entrance drop-off »
- « fire station layout apparatus bay dimensions »
- « bus stop layout bus dimensions »
- « apartment building section stair core units per floor »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Habitat : rue -> porte -> escalier -> logement ; équipement : accueil -> circulation -> service -> sortie, avec véhicule de service à son garage.

**Trois maillons visibles (F+11)** : entrée = rue / porte / urgences ; cœur = logement / classe / salle de soins ; sortie = rue / arrêt de bus / ambulance qui part.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Personnes : trottoir -> porte -> escalier -> logement ; élèves : portail -> cour -> classes.
- Véhicules : voiture -> place de parking ; bus -> arrêt ; ambulance -> urgences ; camion de pompiers -> garage.
- Matière : déchets -> poubelles -> camion ; courrier -> boîtes.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Boîtes aux lettres, poubelles, bancs | 2 à 4 types par case | 1 m ; 1,2 m ; 1,8 m | au sol, à l'ombre portée |
| Arrêt de bus + bus | 1 | 12 m | 1 cabine |
| Ambulance / camion de pompiers | 1 chacun | 5,5 m / 9-10 m | au garage de leur équipement |
| Portail d'école + cour | 1 | portail 3 m | enfants dans la cour |
| Voitures garées | 3 à 8 par case | 4,5 m | couleurs sobres |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| client / cliente / enfant | marche vers l'arrêt | sac, cartable | tenue de ville | marche |
| technicienne (infirmier) | pousse un brancard | brancard | blouse | porte_caisse / machine |
| cadre_costume (enseignant) | surveille la cour | — | tenue de ville | debout |
| ouvrier_usine (pompier) | lave le camion | tuyau | tenue de pompier | tuyau |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Bus 12 m | transport | arrêt | 1 cabine |
| Ambulance | urgences | baie des urgences | 1 cabine, aucune marque |
| Camion de pompiers | intervention | garage | 1 cabine, échelle |
| Voitures | stationnent | places | 4,5 m |

## 8. États et variantes
- Fenêtres allumées / éteintes (émission) ; volets ouverts / fermés ; poubelles pleines / vides ; linge ; deux maisons voisines : jardin et couleur différents.

## 9. Densités à sourcer
- 3 à 6 habitants par case de rue ; 3 à 8 voitures garées ; 20 à 40 élèves dans une cour [CHOIX].

## 10. Portes et accès à rendre visibles
- Porte d'immeuble et sa boîte aux lettres ; portail d'école ; baie d'ambulance ; porte basculante du garage de pompiers ; porte principale de l'hôpital.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Si coupes ajoutées : même nombre d'étages, même couleur de toit ; véhicule de service identique dehors/dedans.

## 12. Pièges connus de cette famille
- Pictogramme géant sur le toit ; lots gris vides ; passants sans geste ; bus trop petit ; ambulance sans accès.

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
| Habitants | ≥ 3 humains actifs par case de rue, 3 métiers/âges, ratio de taille 0,8-1,3 (B1) | `d_poste`, `metriques_aaa.py` |
| Micro-récit | ≥ 8 types d'objets non fonctionnels par 4 x 4 cases (G1 A) | lecture |
| Lots | blocs plats <= 12 % (G2 A) | `metriques_aaa.py` |
| Véhicules de service | ambulance et camion de pompiers à leur garage, 1 cabine | `d_vehicule_meta` |

## 14. Livrables et calendrier des portes
- pack « vie de la ville » (habitants et véhicules) ; coupe de `res` ; éventuellement 3 coupes d'équipements publics selon décision D6 ; recherche légère.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Style de la ville : maquette ou réaliste ? (D5)
- Intérieurs pour hôpital / école / mairie ? (D6)
