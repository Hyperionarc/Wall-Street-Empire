# Brief producteur : famille 9 — Bureaux, banque, siège, R&D et agence immobilière
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Remplacer le « même étage plat recoloré » par une **coupe de tour avec ses étages visibles** (nombre d'étages dehors = dedans, circulation verticale, plateaux différents par étage : open-space, salles de réunion, direction, restauration) et un **hall d'accueil** cohérent avec la façade.
- Banque : hall à colonnes et marbre cohérent avec le temple néoclassique (colonnes, guichets, coffre, salle des marchés) ; R&D : laboratoire + rotonde vitrée ; siège : étage de direction, salle du conseil ; agence immobilière : vitrine d'annonces (sans texte lisible), bureaux, salle de signature.
- Agence immobilière : refaire le sprite (cube gris vitré illisible, note C).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `tech` | Tour Tech | 1x1 | A ; int plat Q2 |
| `off` | Tour de location | 1x1 | A ; int 2 étages pour 25 |
| `hq` | Siège social | 2x2 | A |
| `rd` | Centre de R&D | 1x1 | A ; rotonde absente dedans |
| `bank` | Banque | 1x1 | B (pièce d'or géante, temple minuscule) |
| `immo` | Agence immobilière | 1x1 | C (cube gris vitré) |

**Priorité** : impact 3 x visibilité 3 = **9 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H R M · **Vague de lancement** : 10

**État actuel détaillé** : Extérieurs A (sauf `immo` C, `bank` B) ; intérieurs `bld` : « pièce plate en damier, poupées pastel de 35 px, mobilier cubique » (V3). La tour de location est le seul cas par niveaux (2 à 3 étages empilés).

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
Écrire `tools/factory_ai/conception/09_bureaux_banque_services/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | poupées pastel, damier, un seul étage pour 25, hall bleu nuit moderne dans un temple, aucune porte d'étage, aucun ascenseur. |
| Processus métier | Accueil -> contrôle d'accès -> ascenseur -> étage -> poste -> réunion ; pour une banque : guichet, conseiller, coffre, salle des marchés ; courrier et livraisons au quai. |
| Plan type (ordre des zones) | Parvis -> hall (comptoir, tourniquets) -> noyau (ascenseurs, escaliers, sanitaires) -> plateaux ; sous-sol : parking, local technique ; toit : groupes froids, héliport éventuel. |
| Dimensions en mètres | Étage 3,3 à 4 m ; plateau open-space 10 à 12 m² par poste ; couloir >= 1,4 m ; hall 6 à 8 m de hauteur ; ascenseur 1,6 x 1,4 m ; salle de réunion 4 à 6 personnes ≈ 12 à 20 m² [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Personnes : parking/arrivée -> hall -> ascenseur -> poste ; visiteurs : accueil -> badge ; matière : courrier, café, nettoyage ; véhicules : parking, quai de livraison. |
| Équipements | postes (bureau, écran, chaise), salles de réunion vitrées, comptoir d'accueil, tourniquets, ascenseurs, kitchenette, imprimante, plantes, coffre (banque), laboratoire (R&D). |
| Effectifs et métiers | Employés, cadres, réceptionniste, agent de sécurité, nettoyage, chercheurs en blouse ; `jobs` du jeu : 10 à 60. |
| Sécurité, hygiène, réglementation | Badge, issues, extincteurs, escaliers de secours, coffre-fort, laboratoire (blouse, hotte). |
| Ambiance et vieillissement | Écrans allumés (émission), lumière chaude des bureaux la nuit, plantes, gobelets, post-it, rideaux. |
| Ce qu'on garde et ce qu'on compresse | Étages empilés en coupe : 3 à 5 niveaux visibles pour une tour de 25 étages avec indication du « saut » ou fenêtres de coupe ; nombre d'étages visibles dehors = dedans (ou tour tronquée avec indication claire). |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « office building floor plan open plan workstation density m² per person »
- « bank branch layout teller vault lobby dimensions »
- « high rise core layout elevators stairs egress »
- « research laboratory building layout lab bench fume hood »
- « corporate headquarters boardroom executive floor layout »
- « real estate agency office layout display window »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Parvis -> hall d'accueil -> contrôle d'accès -> noyau vertical -> plateaux de travail -> réunions -> sorties ; livraisons -> quai -> courrier.

**Trois maillons visibles (F+11)** : entrée = hall + contrôle d'accès ; cœur = plateaux avec postes et réunions ; sortie = sorties, parking, quai de livraison.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Personnes : arrivée -> hall -> ascenseur -> étage -> poste -> pause -> sortie ; visiteurs distincts.
- Marchandises : quai -> monte-charge -> étages (courrier, matériel).
- Véhicules : parking, dépose-minute, quai ; aucun véhicule dans le hall.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Postes de travail | 10 à 40 par étage visible | 1,6 x 0,8 m | écran, chaise, personne assise |
| Salle de réunion vitrée | 1 à 3 | 12-20 m² | table + 4 à 6 personnes |
| Comptoir d'accueil + tourniquets | 1 | — | réceptionniste |
| Ascenseurs + escalier | 2 + 1 | 1,6 x 1,4 m | visibles sur la coupe |
| Coffre (banque) | 1 | porte 1,2 m | dehors : bloc renforcé |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| cadre_costume / cadre_femme | présente en réunion | tablette, écran | tenue de ville | debout / tablette |
| cadre_costume ou cadre_femme (assis) | saisit des données | écran | tenue de ville | assis |
| caissier / vendeuse (banque, immo) | reçoit un client | guichet | uniforme / badge | assis |
| technicienne (R&D) | manipule un échantillon | paillasse, hotte | blouse, lunettes | machine |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Voitures du parking | stationnent | places | 4,5 m |
| Fourgon de livraison | courrier | quai | 1 cabine |

## 8. États et variantes
- Étage éclairé / éteint (émission) ; postes occupés / vides ; une salle de réunion en cours, une libre ; plantes, tasses, papiers ; deux tours du même type : nombre d'étages et décor différents.

## 9. Densités à sourcer
- 10 à 12 m² par poste [À VÉRIFIER] ; 5 à 12 humains visibles par coupe ; couloirs >= 1,4 m.

## 10. Portes et accès à rendre visibles
- Porte tambour / tourniquets ; portes d'étage et d'ascenseur ; porte de la chambre forte ; quai de livraison ; escalier de secours ; entrée du parking.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Nombre d'étages dedans = dehors ; hall à colonnes = façade à colonnes (banque) ; rotonde de la R&D visible dedans ; couleurs de façade et de vitrage identiques.

## 12. Pièges connus de cette famille
- Un étage recoloré pour 25 ; damier ; poupées ; banque moderne dans un temple ; aucune porte ; pièce d'or géante sur le toit ; mobilier cubique.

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
| Étages | étages visibles dedans = dehors (ou troncature explicitée) ; 3 plateaux de types différents sur une tour | lecture + plan |
| Postes | 10 à 40 postes selon étage, 100 % avec écran, >= 60 % occupés | `d_economie` |
| Hall | comptoir + accès + ascenseur visibles | lecture |
| Coupe banque | colonnes + guichets + coffre cohérents avec la façade (H2 A) | lecture |
| Sprite `immo` | fonction lisible à 128 px (vitrine, enseigne sans texte, porte) | relecture aveugle |

## 14. Livrables et calendrier des portes
- 6 coupes (tech, off, hq, rd, bank, immo) ; sprite `immo` v2 ; kit mobilier de bureau ; recherche commune.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Coupe d'une tour : étages tronqués avec indication (recommandé) ou tous les étages ?
