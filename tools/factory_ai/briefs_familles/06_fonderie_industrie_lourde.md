# Brief producteur : famille 6 — Fonderie et industrie lourde
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Faire de la fonderie d'or un vrai lieu à **haute sécurité** : or brut en entrée sous escorte -> pesée -> four à induction et creusets -> coulée en lingots -> refroidissement -> contrôle et poinçonnage -> coffre -> expédition en fourgon blindé.
- Intérieur : hall en coupe avec four rougeoyant, moules à lingots, grue/palan, sas de sécurité, agents ; extérieur : cheminée avec filtre, murs renforcés, clôture, guérite, aire de chargement protégée.
- Si Rémy tranche la décision D1 en faveur d'une chimie/raffinerie pour `f4`, cette famille recevra aussi `f4` (réacteurs, colonnes, torchère) avec la même méthode.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `foundry` | Fonderie d'or | 1x1 | B (four orange lisible, éclairage neutre 1,01) ; int `fac` Q2, hall en blocs, four « boîte » |
| `f4` (option D1) | Méga-usine à style chimique | 3x3 | B |

**Priorité** : impact 3 x visibilité 2 = **6 / 25** · **Effort** : M · **Dépendances (bibliothèque commune)** : H C V M · **Vague de lancement** : 8 (avec l'énergie)

**État actuel détaillé** : `INVENTAIRE_INTERIEURS.md` : dehors four rougeoyant, cheminées multiples, ferraille, sol sombre ; dedans hall clair en blocs, pas de coulée. N9 : « hall jouet, four boîte ». Recette du jeu : `foundry.rec` or brut 4 -> lingots 4.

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
Écrire `tools/factory_ai/conception/06_fonderie_industrie_lourde/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | hall clair en blocs, four boîte, aucun lingot visible, aucune sécurité. |
| Processus métier | Réception de l'or (contrôle, pesée, échantillonnage), fusion (four à induction, creuset), coulée en lingots, refroidissement, nettoyage, pesée finale, poinçonnage, stockage en coffre, expédition. [À VÉRIFIER] |
| Plan type (ordre des zones) | Quai de réception sécurisé (sas véhicule) -> pesée -> salle de fusion -> salle de coulée -> refroidissement -> contrôle/poinçonnage -> chambre forte -> quai d'expédition ; bureau ; vestiaires ; local technique (transformateur, refroidissement d'eau). |
| Dimensions en mètres | Lingot de 400 oz ≈ 12,4 kg, ≈ 25 x 8 x 4 cm ; four à induction ≈ 2 x 2 x 2,5 m ; creuset 0,5 m ; hall 20 x 12 m ; porte de sas véhicule 4 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Or brut -> pesée -> four -> moule -> lingot -> coffre -> fourgon blindé ; personnes : sas d'entrée avec fouille -> salle ; véhicules : sas de véhicules avec double porte. |
| Équipements | four à induction, creusets, moules, palan, hotte d'extraction, filtre, balance, poinçonneuse, coffre-fort, caméras, grillages, sas, extincteurs. |
| Effectifs et métiers | Fondeur (tenue ignifugée), contrôleur, agent de sécurité, comptable-peseur ; `jobs` : 8. |
| Sécurité, hygiène, réglementation | Sas à double porte, vidéosurveillance (caméras visibles, sans texte), tenue ignifugée, visière, gants, extincteurs, hotte, détection de fumée. |
| Ambiance et vieillissement | Lueur du four (émission), vapeur, suie sur la hotte, plancher chaud, traces de métal. |
| Ce qu'on garde et ce qu'on compresse | Un four, une coulée, un coffre, un sas ; pas de laboratoire d'analyse complet. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « gold refinery foundry layout induction furnace ingot casting security »
- « bullion bar production process casting cooling stamping »
- « precious metals refinery security design double door sally port »
- « foundry safety PPE molten metal »
- pour f4 chimie : « chemical plant layout process units tank farm flare »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Or brut (fourgon blindé -> sas de réception) -> pesée -> four à induction -> coulée en moules -> refroidissement -> contrôle et poinçonnage -> chambre forte -> fourgon blindé qui repart.

**Trois maillons visibles (F+11)** : entrée = sas de réception avec fourgon ; cœur = four + coulée ; sortie = coffre + fourgon d'expédition.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : or brut -> lingots (chaque arête par bac ou chariot ou à la main).
- Personnes : sas avec fouille -> salle -> vestiaire.
- Véhicules : fourgon (1 cabine) entre dans le sas, ressort par l'autre porte (double porte jamais ouverte en même temps).

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Four à induction + creuset | 1 | 2 x 2 x 2,5 m [À VÉRIFIER] | hotte + filtre + cheminée |
| Moules à lingots | 1 table de 12 | — | lingots à des états de refroidissement différents |
| Coffre / chambre forte | 1 | porte 1 x 2 m | vue dehors par un bloc renforcé |
| Sas véhicule | 1 | 4 x 10 m | double porte |
| Cheminée avec filtre | 1 | h 15-25 m (compression) | reliée à la hotte |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| ouvrier_usine (fondeur) | verse le métal | poche, pince | tenue ignifugée, visière | machine |
| technicienne | contrôle un lingot | balance, loupe | blouse | tablette |
| cadre_costume (comptable) | pèse et note | balance, registre | tenue de ville | tablette |
| ouvrier_usine (garde) | surveille le sas | caméras, radio | uniforme | debout |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Fourgon blindé | apporte / emporte l'or | sas véhicule | 1 cabine, aucun logo, porte arrière face au sas |

## 8. États et variantes
- Four allumé (émission) / éteint ; lingots chauds (orange) / froids (jaune) ; sol propre en zone de contrôle / noirci en zone de fusion.

## 9. Densités à sourcer
- 4 à 6 humains visibles ; 1 four, 1 table de coulée ; lingots 12 à 24 visibles.

## 10. Portes et accès à rendre visibles
- Double porte du sas véhicule ; sas piéton avec portique ; porte de la chambre forte ; porte de service ; grillages et guérite.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Cheminée et hotte : même nombre dehors et dedans ; sas du véhicule visible des deux côtés ; four rougeoyant dehors (émission) = four dedans.

## 12. Pièges connus de cette famille
- Hall clair sans coulée ; four boîte ; fourgon à 2 cabines avec logo ; absence de sécurité ; or en tas non gardé.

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
| Chaîne | pesée -> four -> moules -> lingots -> coffre -> sas : 6 maillons visibles | flèches |
| Sécurité | sas à double porte, caméras, grillages visibles (3 dispositifs) | lecture |
| Émission | four rougeoyant dans le calque d'émission, absent du calque principal de nuit | calque `_emission.png` |
| EPI | fondeur en tenue ignifugée + visière (100 %) | `d_epi` |

## 14. Livrables et calendrier des portes
- `fonderie_ext_v2.png`, `fonderie_int_v1.png` ; recherche ; plan.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Voir D1 : `f4` rejoint-elle cette famille (chimie/raffinerie) ?
