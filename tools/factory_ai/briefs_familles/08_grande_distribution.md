# Brief producteur : famille 8 — Grande distribution (supermarché, hypermarché, méga-centre)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Donner à `s2`, `s3` et `s4` la **lisibilité d'une vraie grande surface** : bâtiment sur sa parcelle avec grand parking à voitures de couleurs sobres, accès, quai de livraison arrière, chariots, entrée avec sas, toiture avec équipements (groupes froids, centrales de traitement d'air), pas de cartouche ni de pictogramme géant.
- Intérieur en coupe : allées, gondoles de plusieurs hauteurs, rayons frais, boucherie/poissonnerie, caisses (nombre cohérent avec la surface), file d'attente, réserve et quai, bureau ; clients variés.
- S4 : galerie sur plusieurs niveaux, comme dans la version prévue du jeu ; échelle 3x3 avec plusieurs enseignes (sans marque lisible).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `s2` | Supermarché | 2x2 | B (bleu vif, toit plat nu, définition 224-256 px/case) ; 3 niveaux de sprite en commande n° 14 |
| `s3` | Hypermarché | 3x3 | B |
| `s4` | Méga-centre commercial | 3x3 | C (petit immeuble au fond d'un grand parking) |

**Priorité** : impact 4 x visibilité 4 = **16 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V R S O · **Vague de lancement** : 5

**État actuel détaillé** : `REVUE_BATIMENTS.md` : composition corrigée en code (bâtiment seul sur sa dalle, éclairage gauche, pas de voitures criardes) ; reste bleu vif, toit nu, définition faible. `VOL_M2` du jeu : s2 2 500 m², s3 10 000 m², s4 25 000 m².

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
Écrire `tools/factory_ai/conception/08_grande_distribution/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | boîte plate à bandeau bleu ; mosaïque de rayons ; aucun parking ni quai ; s4 = petit immeuble au fond d'un parking multicolore. |
| Processus métier | Livraison (camions, quais arrière) -> réception/réserve -> mise en rayon -> clients (chariots) -> caisses -> sortie -> parking ; drive éventuel ; chambre froide ; boucherie. |
| Plan type (ordre des zones) | Route -> parking (rangées de 25 m² par place) -> entrée -> hall -> rayons (fruits et légumes d'abord, frais, épicerie, textile, électronique) -> caisses -> sortie ; arrière : quais, compacteur, local technique. |
| Dimensions en mètres | Supermarché 2 500 m² ≈ 60 x 42 m ; hypermarché 10 000 m² ≈ 120 x 85 m ; hauteur 6 à 8 m ; place de parking 2,5 x 5 m, allée de circulation 6 m ; allée de rayon 2,5 à 3 m ; caisse 1 pour ~250 m² ; quai arrière 2 à 4 portes [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Marchandises : quai -> réserve -> rayon ; clients : parking -> entrée -> circulation en boucle -> caisses -> sortie ; chariots : retour aux abris ; véhicules : voie d'accès clients séparée de la voie des livraisons. |
| Équipements | gondoles, têtes de gondole, linéaires frais, chambres froides, caisses, portiques, abris à chariots, compacteur, groupes froids en toiture, bornes de recharge, éclairage. |
| Effectifs et métiers | Caissier, mise en rayon, boucher, vigile, agent de parking, livreur, responsable de rayon ; clients de toutes sortes. |
| Sécurité, hygiène, réglementation | Issues, extincteurs, chaîne du froid, séparation des flux livraison/clients, PMR, passages piétons sur le parking. |
| Ambiance et vieillissement | Chariots égarés, taches d'huile sur le parking, affichage, poubelles, linéaires à moitié vides en fin de journée. |
| Ce qu'on garde et ce qu'on compresse | Parking compressé (garder 40 à 120 places visibles), rayons réduits mais nombre cohérent avec `cap`. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « supermarket layout design departments flow aisle width »
- « hypermarket store dimensions floor area parking ratio »
- « retail loading dock back of house layout grocery »
- « shopping center layout anchor tenants circulation »
- « parking lot design dimensions stall aisle »
- « grocery refrigeration rooftop units »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Livraison (quai arrière) -> réserve + chambres froides -> rayons -> clients avec chariot -> caisses -> parking -> sortie ; déchets -> compacteur.

**Trois maillons visibles (F+11)** : entrée = quai de livraison + entrée des clients ; cœur = rayons et frais ; sortie = caisses + parking + sorties de voitures.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Marchandises : camion -> quai -> réserve -> rayon (transpalette/rolls).
- Clients : voiture -> entrée -> allées -> caisses -> sortie -> voiture ; chariots retournent aux abris.
- Véhicules : accès clients séparé des livraisons ; sens unique du parking ; camion de livraison une cabine.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Gondoles | 24 à 80 selon type [CHOIX] | 0,5 x 1,6-2 m | remplissages différents |
| Caisses | 4 (s2) à 12 (s3) à 20 (s4) [CHOIX] | 1,5 x 3 m | files lisibles |
| Quais arrière | 2 / 4 / 6 [CHOIX] | 2,4-3 m | camion à une cabine collé |
| Groupes froids toiture | 2 à 8 | — | sur le toit = autorisé (F+1) |
| Abris à chariots | 2 à 6 | — | chariots empilés |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| caissier | scanne les articles | caisse | badge | assis |
| vendeuse | met en rayon | rolls | badge | porte_caisse |
| client / cliente / enfant | pousse un chariot | chariot | tenue de ville | marche |
| conducteur_camion | décharge | transpalette | gilet | porte_caisse |
| ouvrier_usine (vigile) | surveille l'entrée | — | uniforme | debout |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Camion de livraison 9 m | décharge | quai arrière | 1 cabine |
| Voitures clientes | stationnent | places | 4,5 m, 40 à 120 places, couleurs sobres |
| Chariots | transportent | abris, allées | — |

## 8. États et variantes
- Rayons de remplissage différent ; parking à 30 / 60 / 90 % ; heure de pointe (files) ; une zone en travaux ; nuit : enseignes (émission).

## 9. Densités à sourcer
- 1 caisse pour 250 m² [À VÉRIFIER] ; parking 1 place pour 15 à 25 m² de vente [À VÉRIFIER] ; clients visibles 6 à 20.

## 10. Portes et accès à rendre visibles
- Entrée avec sas automatique ; sorties de caisse ; portes de quai arrière ; issues ; entrée/sortie du parking.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Façade, nombre d'entrées, nombre de quais, couleur de toit dehors = dedans ; capacités `cap` et `ret.m2` cohérentes avec l'échelle ; s4 : étages visibles dehors = dedans.

## 12. Pièges connus de cette famille
- Bleu vif ; toit plat nu ; voitures multicolores ; cartouche géant ; parking vide ; aucun quai ; intérieur de 3 rayons mosaïque.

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
| Parking | 40 à 120 places visibles (s2 à s4), 25 m² par place +/- 25 %, voitures sobres (S > 0,6 <= 25 %) | `d_economie`, `metriques_aaa.py` |
| Caisses | nombre visible = plan ; ≥ 1 file ; client en action | lecture |
| Quais | ≥ 2 quais ; camion à 1 cabine collé ; flux séparés livraison/clients | `d_vehicule_meta`, `verifier_flux` |
| Équipements de toit | ≥ 3 types (groupes froids, CTA, panneaux) ; aucun stock sur le toit | `d_objets_sur_toit` |
| Définition | ≥ 0,6 px source par px écran à zoom 1,4 (C3) | `AUDIT_ESTHETIQUE.md` |

## 14. Livrables et calendrier des portes
- `s2_ext/int`, `s3_ext/int`, `s4_ext/int` (v1) avec 3 niveaux de sprite si la commande n° 14 est maintenue ; `RECHERCHE.md` ; kit parking et caddies.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Les 3 niveaux de sprite par supermarché (`_n2`, `_n3`) restent-ils nécessaires ?
