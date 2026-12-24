# Brief producteur : famille 7 — Commerce de proximité, magasins spécialisés et commerce routier
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Un **kit intérieur modulaire de boutique** (façade vitrée, vitrines, comptoir, caisse, rayons, réserve, porte arrière, livraison) paramétré par métier (mode, luxe, pharmacie, numérique, maison/déco, sport, brico, auto), chaque variante montrant **ses vrais rayons remplis** (nombre = `slots` du jeu), sa caisse, ses clients et son personnel.
- **Station-service** (`sfuel`) et **bornes de recharge** (`scharge`) : scènes dédiées (auvent, îlots de pompes, boutique, cuves enterrées, camion de dépotage ; bornes, voitures branchées, boutique) à la place du repli « guichets » (K8).
- Extérieurs : corriger enseignes qui masquent la façade (K3), `sbrico` à repli vectoriel (K2), magasins 2x1 plus petits que leur emprise (K4), pictogrammes géants des commerces de quartier ; ajouter parking, entrée, livraison, personnes.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `s1` | Petit marché | 1x1 | B (store rayé saturé) |
| `smode` `spharma` `slux` | mode, pharmacie, luxe | 1x1 | A / B / A |
| `stech` `shome` `ssport` `sbrico` | numérique, maison, sport, brico | 2x1 | B / A / A / B (composé en code) |
| `sauto` | Concession automobile | 2x2 | B |
| `sfuel` `scharge` | Station-service, bornes | 1x1 | B (pictogrammes) ; int Q1 |
| (ville) boulangerie, café, restaurant, boutique de quartier | commerces de quartier | 1x1 | B (pictogrammes géants) |

**Priorité** : impact 4 x visibilité 4 = **16 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V R S O · **Vague de lancement** : 6

**État actuel détaillé** : Intérieur = scène `retail` : une **bande de 70 px** sous le titre, mosaïque de rayons criarde (K6, Q2) ; station-service et bornes en repli `off` « guichets » (Q1, critique K8). Scènes dédiées de la station-service et des bornes écrites dans `blender_guichets.py` (sorties `<nom>_int_v2.png`), à auditer au § 9. Mall extérieur = référence AAA (cellules de façade communes).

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
Écrire `tools/factory_ai/conception/07_commerce_proximite_route/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | rayons-mosaïque colorés sans produit, aucune vitrine, aucune façade en coupe, 2 guichets pour une station-service, bornes sans voiture. |
| Processus métier | Livraison (quai ou rue) -> réserve -> mise en rayon -> client -> caisse -> sortie ; pour la pharmacie : ordonnance, comptoir, rayon libre ; auto : accueil, exposition, atelier ; station : dépotage -> cuves -> pompes -> boutique. [À VÉRIFIER] |
| Plan type (ordre des zones) | Parking / trottoir -> entrée (porte automatique, sas) -> rayons ou vitrines -> caisse -> sortie ; réserve et livraison à l'arrière ; local technique ; bureau. |
| Dimensions en mètres | Allée de 1,2 à 2,5 m selon format ; gondole 0,5 m de large, 1,6 à 2 m de haut ; comptoir de caisse 1,2 m ; porte automatique 1,6 à 2 m ; surface `VOL_M2` du jeu : 300 m² (s1) ; pharmacie 100 à 200 m², boutique 80 à 200 m² [À VÉRIFIER] ; îlot de pompes 4 x 1 m, auvent h 4,5 m, cuve enterrée 20 à 50 m³, borne 0,4 x 0,3 x 1,5 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Marchandises : camion -> porte arrière -> réserve -> rayon ; clients : entrée -> rayons -> caisse -> sortie ; véhicules : route -> station -> pompe -> sortie (sens unique) ; camion citerne -> trappe de dépotage. |
| Équipements | gondoles, vitrines, frigos, caisse + tapis, comptoir, cabine d'essayage, rayon pharmacie, vitrines de luxe, voitures exposées, pompes, cuves, auvent, bornes, câbles. |
| Effectifs et métiers | Vendeur/vendeuse, caissier, pharmacien (blouse), conseiller, mécanicien, pompiste ; clients (adultes, enfants, retraités). |
| Sécurité, hygiène, réglementation | Issues, extincteurs, vigile ; station : zones ATEX à proximité des pompes (balisage), extincteurs, bac de rétention, arrêt d'urgence ; pharmacie : zone réservée aux médicaments. |
| Ambiance et vieillissement | Affichage promotionnel (sans texte lisible), rayons au remplissage différent, caddies, poubelles, linéaires dégarnis en fin de journée. |
| Ce qu'on garde et ce qu'on compresse | Nombre de rayons = `slots` (6 à 8) ; clients 2 à 6 ; une seule caisse ou deux. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « retail store layout design aisle width gondola height »
- « pharmacy floor plan dimensions dispensing area »
- « car dealership showroom layout service department »
- « gas station layout canopy pump island underground tank dimensions »
- « EV charging station layout bays accessibility »
- « convenience store back of house receiving layout »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Livraison (camion arrière) -> réserve -> rayons remplis -> clients en circulation -> caisse -> sortie ; station : dépotage -> cuves -> pompes -> boutique -> caisse.

**Trois maillons visibles (F+11)** : entrée = camion de livraison / entrée client ; cœur = rayons ou pompes ; sortie = caisse + sac / voiture qui repart.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Marchandises : quai arrière -> réserve -> rayon (chariot, palette).
- Clients : parking -> porte -> rayons dans un ordre -> caisse -> sortie (aucune impasse, file lisible).
- Véhicules : un sens autour de la station, camion de dépotage sur sa trappe.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Gondoles / vitrines | = `slots` du type (6 à 8) | 0,5 x 1,6-2 m | remplissages différents |
| Caisse + tapis | 1 à 2 | 1,2 x 0,7 m | client en file |
| Réserve + porte arrière | 1 | ≥ 1 porte 1,5 m | palette + transpalette |
| Pompes (sfuel) | 2 à 4 îlots | 1 x 4 m | tuyau relié à une voiture, cuve dessous |
| Bornes (scharge) | 4 à 6 | 1,5 m | câble relié à une voiture électrique |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| vendeuse | met en rayon | carton, cutter | badge | porte_caisse |
| caissier | encaisse un client | caisse | badge | assis |
| client / cliente | choisit un produit | panier | tenue de ville | marche / debout |
| conducteur_camion | livre la réserve | transpalette | gilet | porte_caisse |
| ouvrier_usine (pompiste) | remplit la cuve | pistolet | gilet | machine |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Fourgon de livraison | livre la réserve | porte arrière | 1 cabine, rampe, aucune marque |
| Voitures clientes | stationnent / font le plein / se rechargent | places, pompes, bornes | 4,5 m, 1 conducteur ou vide |
| Camion-citerne (station) | dépotage | trappe | 1 cabine, tuyau relié |

## 8. États et variantes
- Rayons à 100 % / 60 % / 30 % (deux rayons identiques ne sont jamais au même niveau) ; promo, désordre léger ; file à la caisse de 0 à 3 personnes ; volets, enseignes éteintes la nuit (émission).

## 9. Densités à sourcer
- Allées 1,2 à 2,5 m ; 1 caisse / 250 m² [À VÉRIFIER] ; clients visibles : 2 à 6 par boutique ; places de parking cohérentes avec `cap`.

## 10. Portes et accès à rendre visibles
- Porte automatique visible ; vitrine ; porte arrière (livraison) ; sas ; accès PMR ; issues de secours ; entrée/sortie du parking ; barrière éventuelle.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Façade (couleurs, vitrines, enseigne) dehors = façade en coupe dedans ; même nombre de rayons ; le métier vu dehors (pharmacie, luxe) = le mobilier dedans.

## 12. Pièges connus de cette famille
- Mosaïque criarde ; rayons tous pleins ; enseigne qui masque la façade ; aucun parking ni livraison ; clients tous face à la caisse ; station sans pompe, borne sans voiture.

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
| Rayons | nombre de rayons visibles = `slots` du type +/- 1 ; niveaux de remplissage différents (>= 3 niveaux) | `d_economie` |
| Parcours client | entrée -> rayons -> caisse -> sortie démontrable, 0 impasse | `verifier_flux` |
| Station | pompes reliées à une voiture, cuves et dépotage identifiables, borne branchée | lecture |
| Façade | enseigne ne couvre pas la façade (< 15 % de la surface de façade) | mesure |
| Humains | 2 à 6 clients, 1 à 2 personnels actifs par boutique | `d_poste` |

## 14. Livrables et calendrier des portes
- kit boutique + 8 variantes ; 2 scènes (station, bornes) ; extérieurs corrigés ; `RECHERCHE.md` (commune + station).
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Intérieur en coupe de la façade avec la rue visible, ou intérieur seul ? (décision D8)
