# Brief producteur : famille 12 — BTP et chantiers (entreprise de BTP + état « chantier » de tous les bâtiments)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- **Entreprise de BTP (`btp`)** : dépôt et base-vie (bureau, vestiaires, atelier), parc d'engins (pelle, chargeuse, toupie, camion-grue, camion benne), stock de matériaux (palettes, ferraille, sable, graviers, parpaings), grue, portail et clôture de chantier ; intérieur = **chantier en coupe** (et non des bureaux, X8).
- **État chantier universel (critère AAA F5)** : pour chaque emprise (1x1, 2x1, 2x2, 3x3, 5x4...) un gabarit de chantier en **3 phases** (terrassement + fondations ; ossature ; façade et finitions) avec grue, échafaudage, base-vie, engins, ouvriers en action ; le jeu les enchaîne avant chaque densification (voie code) : le sprite par phase est notre livrable.
- S'appuyer sur ce qui existe : `chantier_petit`, `chantier_moyen`, `chantier_bloc`, `tools/sprites_procedural/chantier.js`.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `btp` | Entreprise de BTP | 2x1 | B (chantier lisible, grue) ; int = bureaux (X8) |
| (transversal) état chantier | 3 phases par emprise | 1x1 à 5x4 | 1 grue / 1 échafaudage pour ≈ 200 bâtiments (< 1 %, C) |
| (ville) chantiers PNJ | chantier petit / moyen / bloc | 1x1 | A |

**Priorité** : impact 4 x visibilité 4 = **16 / 25** · **Effort** : M · **Dépendances (bibliothèque commune)** : H G P M · **Vague de lancement** : 4

**État actuel détaillé** : `ECART_REFERENCES_AAA.md` n° 6 : « la ville ne se construit pas sous les yeux » (F5 C) ; demande explicite de Rémy : « voir des chantiers en cours de construction ». Sprites `chantier_*` (petit, moyen, bloc, naval, ponton, portique, stock, travelift) et `chantier.js` existent ; modifications non commitées en cours sur `chantier.js` et `t141` par un autre agent : **ne pas écraser, rebaser dessus**.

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
Écrire `tools/factory_ai/conception/12_btp_chantiers/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | intérieur de bureaux pour un chantier ; chantier sans phases ; grue qui ne soulève rien ; croissance par apparition. |
| Processus métier | Terrassement -> fondations -> gros œuvre (dalle, murs, planchers) -> charpente/couverture -> second œuvre -> façade -> finitions -> livraison ; un chantier réel dure des mois : on montre l'avancement. |
| Plan type (ordre des zones) | Portail + panneau de chantier ; base-vie (bungalows, vestiaires, sanitaires) ; aire de stockage ; aire de lavage des roues ; grue à tour ; zone d'ouvrage ; benne à gravats ; voie d'accès pour toupies. |
| Dimensions en mètres | Bungalow 6 x 2,5 m ; grue à tour flèche 40 à 60 m, hauteur 30 à 50 m ; toupie 8 à 9 m ; échafaudage module 2,5 x 1,0 m ; benne 6 m³ ; palette de parpaings 1,2 x 1,0 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Matériaux : camion -> aire de stockage -> grue -> ouvrage ; béton : toupie -> pompe -> coffrage ; gravats : benne -> camion ; personnes : vestiaire -> chantier. |
| Équipements | grue, pompe à béton, toupie, bétonnière, échafaudage, coffrage, treillis soudés, bungalows, clôtures de chantier, panneaux sécurité, lampadaires de chantier. |
| Effectifs et métiers | Grutier, maçon, ferrailleur, coffreur, conducteur d'engins, chef de chantier, manœuvre ; `jobs` btp : 25. |
| Sécurité, hygiène, réglementation | Casque, gilet, chaussures, harnais en hauteur, balisage, garde-corps d'échafaudage, signaleur, interdiction de passer sous la charge. |
| Ambiance et vieillissement | Boue, poussière, flaques, traces de chenilles, bâches, fumée de bétonnière. |
| Ce qu'on garde et ce qu'on compresse | 1 grue, 2 à 3 engins, 4 à 6 ouvriers par case ; phases à gabarit d'emprise. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « construction site layout plan crane position site access welfare »
- « tower crane dimensions jib radius height »
- « concrete mixer truck dimensions pump placement site »
- « scaffolding module dimensions guardrail regulations »
- « construction site PPE requirements signage »
- « phases of building construction foundation frame envelope finishes »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Livraison (camion de matériaux, toupie) -> stockage -> grue ou pompe -> ouvrage en cours (phase 1/3, 2/3, 3/3) -> évacuation des gravats (benne, camion).

**Trois maillons visibles (F+11)** : entrée = camion + portail de chantier ; cœur = ouvrage + grue ; sortie = benne à gravats / ouvrage fini.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : camion -> stock -> grue -> ouvrage ; gravats : ouvrage -> benne -> camion.
- Personnes : vestiaire -> escalier de chantier -> poste ; **jamais sous la charge de la grue**.
- Véhicules : accès par un seul portail, aire de lavage, sortie ; toupie sur voie stabilisée.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Grue à tour | 1 | flèche 40-60 m (compression) [À VÉRIFIER] | soulève une charge réelle (palette, treillis) |
| Base-vie (bungalows) | 2 à 4 | 6 x 2,5 m | reliés à l'eau/élec, porte visible |
| Échafaudage | selon phase | 2,5 x 1 m / module | garde-corps, accès par échelle |
| Stock de matériaux | 3 à 5 types | palettes, tas | aucun objet flottant |
| Benne à gravats | 1 à 2 | 6 m³ | camion de levage ou rempli |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| ouvrier_usine (maçon) | pose des parpaings | truelle | casque, gilet, chaussures | machine / travail_penche |
| conducteur_camion (grutier) | manœuvre la grue | cabine | casque | assis |
| ouvrier_usine (ferrailleur) | pose un treillis | pince | gants, casque | travail_penche |
| cadre_costume (conducteur de travaux) | contrôle les plans | tablette | casque blanc | tablette |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Toupie à béton | livraison du béton | pompe / coffrage | 1 cabine, tambour |
| Pelle / chargeuse | terrassement | zone de fondations | 1 cabine, godet |
| Camion benne / camion-grue | évacuation / manutention | benne / stock | 1 cabine |
| Grue à tour | levage | centre du chantier | charge accrochée |

## 8. États et variantes
- Phases 1/3 (fouille, fondations), 2/3 (ossature, planchers), 3/3 (façade, finitions) ; chantier propre / boueux ; engins actifs / à l'arrêt ; deux chantiers de même emprise différents (grue d'un côté ou de l'autre).

## 9. Densités à sourcer
- 1 grue pour 300 à 800 m² d'emprise [À VÉRIFIER] ; 4 à 8 ouvriers visibles par case de chantier.

## 10. Portes et accès à rendre visibles
- Portail de chantier à deux battants avec panneau ; portillon piéton ; porte de bungalow ; escalier de chantier ; barrière levante.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- La phase 3/3 raccorde au sprite du bâtiment final (même emprise, même hauteur d'étage) ; l'intérieur du `btp` montre le chantier en coupe avec les mêmes engins que le sprite.

## 12. Pièges connus de cette famille
- Grue qui ne soulève rien ; béton sans toupie ; échafaudage flottant ; ouvriers sous la charge ; bâtiment fini qui apparaît sans phase.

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
| Phases | 3 phases par gabarit d'emprise, avancement croissant de la hauteur (33 %, 66 %, 100 % +/- 10 %) | mesure de hauteur |
| Grue | portant une charge réelle, flèche et contrepoids visibles, 1 cabine, pas de logo | lecture |
| Raccord | phase 3/3 = silhouette du bâtiment fini (IoU >= 0,85) sur son emprise | calcul d'IoU |
| Part de chantiers | les gabarits sont livrables pour ≥ 3 % des bâtiments (F5 A) : couverture de toutes les emprises du jeu (1x1, 2x1, 2x2, 3x3, 5x4) | liste des emprises |
| EPI | 100 % des ouvriers casqués + gilet | `d_epi` |

## 14. Livrables et calendrier des portes
- gabarits de chantier x 3 phases x emprises ; `btp_ext_v2`, `btp_int_v1` ; recherche.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Durée visible d'un chantier dans le jeu (jours) : voie code, à valider avec le responsable du moteur, pas par ce brief.
