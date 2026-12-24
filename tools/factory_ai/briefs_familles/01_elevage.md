# Brief producteur : famille 1 — Élevage (laiterie, porcherie, poulailler, bergerie) — RÉFÉRENCE À CLÔTURER
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Clôturer la famille qui a servi de modèle : auditer la **laiterie int v9** (F+1 à F+14), reprendre le **quai des porcs int** (ouverture x1,8 par rapport à l'extérieur), vérifier F+9 **dedans** pour les poulets (trappes), produire `fsheep` en 6x6 (extérieur + intérieur) selon la méthode.
- Passer les 3 fermes existantes au **§ 9** (F+11 à F+14) : chaîne en 3 maillons, cohérence avec `live` (têtes), EPI et sas sanitaire, signalétique sans texte.
- Écrire pour chaque ferme le `plan.json` rétroactif (à partir de `scenes_laiterie7.py`, `dossier_porcs_v3.py`, `scenes_poulets*.py`) afin que les contrôleurs génériques (`verifier_flux`, `d_echelle_meta`) tournent aussi sur l'élevage : c'est la **preuve que la méthode généralisée ne casse pas ce qui marche**.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `fcattle` | Élevage de bovins (laiterie) | 6x6 (2x2 ancien) | ext v7 LIVRABLE ; int v8 A CORRIGER (3 critiques, 2 majeurs) ; int v9 produit, non audité |
| `fpig` | Élevage de porcs | 6x6 | ext v9 LIVRABLE ; int v8 A CORRIGER LÉGER (quai x1,8) |
| `fchicken` | Élevage de poulets | 6x6 | ext v10 audité ; int v7/v8 audités ; F+9 dedans à revérifier |
| `fsheep` | Élevage de moutons | 2x2 (pas de 6x6) | ancien rendu ; à produire |

**Priorité** : impact 2 x visibilité 4 = **8 / 25** · **Effort** : M · **Dépendances (bibliothèque commune)** : H V A (existent), P · **Vague de lancement** : Lot 0 (clôture) puis maintenance

**État actuel détaillé** : Capture 05 « ferme extérieure » = 2,02 / 3, la meilleure du jeu (`ECART_REFERENCES_AAA.md`). Dossiers existants : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`, `DOSSIER_LAITERIE_V3.md`, `DOSSIER_PORCS_V3.md`, `PLAN_CIRCULATION_LAITERIE.md`, `CONSIGNES_FERMES.md` (un seul bâtiment, ferme de base 6x6 dans le jeu, effectif proportionnel à la surface, cheptels aérés). Défauts restants connus : lévitation et amas de vaches (int v8, corrigés en v9 à confirmer), mesure d'échelle int/ext, ombres portées, animation (voie code).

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
Écrire `tools/factory_ai/conception/01_elevage/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | Reprendre les tableaux de `RECHERCHE_LAITERIE.md` § 1 et `reaudit_F9_F10.md`. Pour `fsheep` : qu'est-ce qui était faux dans l'ancien rendu (bergerie, tonte, enclos) ? |
| Processus métier | Mouton : pâturage, rentrée en bergerie, agnelage, tonte annuelle, parage, vaccination, tri au couloir de contention, chargement. [À VÉRIFIER] |
| Plan type (ordre des zones) | Bergerie à logettes ou au sol, aire d'exercice, couloir de contention + cage de tri, quai d'embarquement, tonte, stockage de laine, fourrage (foin/balles), abreuvoirs, parc d'agnelage. |
| Dimensions en mètres | Brebis ≈ 1,0 x 0,5 m (hauteur 0,75 m), bélier ≈ 1,1 m, agneau ≈ 0,6 m ; surface en bergerie ≈ 1 à 1,5 m² par brebis [À VÉRIFIER] ; couloir de contention 0,5 à 0,6 m de large [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Troupeau : pré -> couloir de contention -> cage de tri -> bergerie / quai ; laine : tonte -> balles -> stockage -> camion ; fourrage : stockage -> râtelier ; camion de bétail à une cabine collé au quai. |
| Équipements | Râteliers, auges, abreuvoirs à niveau constant, barrières de tri, balance, cage de contention, enclos d'agnelage, ballots de laine, station de tonte (tondeuse suspendue). |
| Effectifs et métiers | Berger / éleveur (tenue de travail, bottes), tondeur (tenue + tapis), chauffeur de bétaillère, vétérinaire occasionnel. |
| Sécurité, hygiène, réglementation | Pédiluve, sas, point d'équarrissage éloigné, séparation des bêtes malades. |
| Ambiance et vieillissement | Paille, boue autour des abreuvoirs, laine accrochée aux clôtures, poussière du hangar. |
| Ce qu'on garde et ce qu'on compresse | Troupeau aéré (12 moutons par case, `CONSIGNES_FERMES.md` n° 3), un seul bâtiment, 6x6 si Rémy valide pour les moutons. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « sheep housing layout design guidelines extension » (universités agricoles, PDF)
- « bergerie plan dimensions m² par brebis chambre d'agriculture »
- « sheep handling facilities crush race drafting gate design »
- « shearing shed layout wool handling »
- schéma de site porcin (IFIP) et fiches OMAFRA déjà lus : `RECHERCHE_FERMES_REELLES.md`

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
**Bovins** : herbe/ensilage -> table d'alimentation ; vaches -> étable -> couloir -> aire d'attente -> carrousel -> retour -> étable ; lait -> tank -> prise du mur -> camion-citerne ; lisier -> fosse. **Porcs** : parking -> sas -> salles -> couloir -> tri -> quai -> camion de porcs ; aliment : camion -> silos -> auges ; lisier : préfosses -> fosse -> tonne. **Poulets** : poussins -> halles -> tapis d'œufs -> emballage -> camion ; poules -> trappes -> parcours. **Moutons** : pâture -> couloir de contention -> bergerie ; laine -> balles -> camion.

**Trois maillons visibles (F+11)** : entrée = camion d'aliment / de poussins / de bétail ; cœur = stabulation, salle de traite, bergerie ; sortie = camion-citerne, camion de porcs, camion d'œufs, balles de laine.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Troupeau (boucle fermée pour les vaches : 104 logettes sur 104 pour la laiterie ; couloir de contention pour les moutons).
- Lait / œufs / laine / porcs : du point de production au camion.
- Personnel : parking -> sas -> postes (porcs, poulets).
- Véhicules : route -> portail -> aire -> quai ; **aucun véhicule dans le bâtiment ni dans le parc**.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Silos d'aliment | 3 identiques (alignés) | Ø 3,2 m, h 8,4 m [LU, `DOSSIER_PORCS_V3.md`] | jamais de tailles croissantes |
| Quai surélevé | 1 | 10 x 3,5 m, h 1,3 m [CHOIX] | camion à une cabine collé |
| Fosse à lisier | 1 | Ø 8,4 m couverte [CHOIX] | tonne + tracteur sur l'aire de pompage |
| Couloir de contention (moutons) | 1 | 0,55 m de large [À VÉRIFIER] | relie pâture, cage de tri, quai |
| Râteliers / auges | selon cheptel | ≥ 0,30 m par porc ; 0,4 m par brebis [À VÉRIFIER] | contiennent du fourrage visible |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| eleveur | nourrit les bêtes | auge, seau | combinaison bleue, casquette | porte_caisse / tuyau |
| ouvrier_agricole | nettoie l'enclos | raclette, tuyau | bottes, combinaison | tuyau |
| conducteur_camion | charge les animaux | quai, planchette | gilet | debout / marche |
| technicienne | contrôle la traite | tablette | blouse | tablette |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Camion-citerne à lait | collecte du lait | prise du mur de la laiterie | 1 cabine, arrière collé à la prise (<= 2 m) |
| Camion de bétail | embarquement | quai surélevé | 1 cabine, arrière à <= 1 m du quai |
| Camion d'aliment | livraison silos | voie le long des silos | tuyau vers le dernier silo, n'entre pas |
| Tracteur + tonne / remorque | lisier / balles | aire de pompage / pile de balles | attelé, 1 cabine |

## 8. États et variantes
- Enclos propres / sales différents ; auges garnies / vides ; lisier visible dans les caniveaux.
- Vaches debout / broutant (couchées interdites hors logettes).
- Deux fermes du même type : robes et densité différentes, un poste sur trois vide.

## 9. Densités à sourcer
- Vache : 1 par logette ; porc charcutier 0,6 à 1 m² ; poule 6 à 9 / m² ; brebis 1 à 1,5 m² [À VÉRIFIER].
- Pas de sprite chevauché à plus de 35 % (leçon int v8).

## 10. Portes et accès à rendre visibles
- Grande porte de l'étable sur le pignon ; portail à deux battants du paddock ; trappes des poulets avec rampe ; portillons des enclos ; porte de tri ; sas ; quai ; rideau à lanières (cochons int v8 : 14 portillons, tri coulissant, portique de quai).

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Même bâtiment dedans et dehors : étable 42 x 26 m (laiterie), nombre de rangs, carrousel, tanks (F+10 : dedans plus petit de 35 à 45 % en v8, à remesurer en v9).
- Effectif visible cohérent avec `live.head` et `jobs` (un échantillon).

## 12. Pièges connus de cette famille
- Lévitation sur un portique (int v8 laiterie) ; amas de vaches fusionnées ; échelle humain/vache différente ; ouverture de quai x1,8 (porcs) ; trappes présentes dehors mais absentes dedans (poulets).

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
| Laiterie int v9 | 104 logettes, 0 rupture de circulation ; 0 humain/vache sur le portique ; vache <= 1,4 x 2,4 m ; étage ext/int écart <= 25 % | `verifier_laiterie9_int.py`, `d_echelle_meta` |
| Porcs int | ouverture du quai dedans = dehors +/- 25 % | `d_proportions` |
| Poulets int | ≥ 1 trappe visible dedans, rampe, poules qui l'empruntent | lecture + flèches |
| Moutons 6x6 (nouveau) | couloir de contention + tri + quai + tonte ; 12 à 16 moutons par case ; 3 métiers | tous |

## 14. Livrables et calendrier des portes
- `fsheep_ext_v1.png`, `fsheep_int_v1.png` + plans et recherche ; `reaudit_elevage_F9_F14.md` (audit des 3 fermes au § 9) ; `plan.json` rétroactifs des 3 fermes.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Moutons : 6x6 comme les autres élevages (recommandé pour la cohérence) ou rester en 2x2 ?
