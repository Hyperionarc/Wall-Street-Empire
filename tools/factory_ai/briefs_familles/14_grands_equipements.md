# Brief producteur : famille 14 — Grands équipements : Mall central et Aéroport
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- **Mall (intérieur)** : atrium elliptique en coupe isométrique (coque spirale dehors, dôme vitré) avec cellules cliquables, escalators à la vraie pente, ascenseurs vitrés, kiosque, fontaine, visiteurs à l'échelle (59 px pour 1,75 m dans le panneau du jeu), enseignes à vitrines remplies (sans texte lisible), places, étages, circulation ; reprendre `blender_mall_int.py` (déjà écrit, non audité) et le faire passer par la méthode.
- **Aéroport (hall)** : aujourd'hui image HD de l'aérogare + galerie de cartes de boutiques, aucun hall ; produire une coupe du terminal (enregistrement, sécurité, boutiques hors taxes, portes d'embarquement, tapis à bagages) + extérieur cohérent (piste, avions, tour de contrôle, parkings, bus navettes) à l'échelle 6x6.
- Ces deux bâtiments sont les **phares** du jeu : le Mall extérieur est la référence AAA (V8 de `LISTE_AMELIORATIONS_VISUELS.md`), à conserver comme niveau cible.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `mall` | Mall central | 10x10 | **référence AAA** (coque spirale, dôme, esplanade, marché) |
| `air` | Aéroport | 6x6 | code procédural + image HD de l'aérogare ; int : panneau dédié, pas de hall |

**Priorité** : impact 4 x visibilité 3 = **12 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H R M E O · **Vague de lancement** : 9

**État actuel détaillé** : Intérieur du Mall : « critique » K7 / M1 à M6 : foule minuscule (25 px devant des vitrines de ≈ 120 px), enseignes = rectangles plats, escalator mal raccordé, ciel en rayons au lieu d'un dôme, boîte rectangulaire contredisant la coque ovale. Panneau du jeu : image de 1240 x 800 px, projection `x = 444 + (x - y) · 36`, `y = 376 + (x + y) · 18 - z`, hall 22 x 12 cases de 1,3 m (28,6 x 15,6 m), 16 cellules (`MH_SLOTS`), étage 5,19 m, 1 m vertical = 33,92 px. Passants du Mall (extérieur) = niveau Anno (B1 A).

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
Écrire `tools/factory_ai/conception/14_grands_equipements/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | hall rectangulaire, enseignes plates, foule minuscule, perspective douteuse, aucune verrière ; aéroport sans hall. |
| Processus métier | Centre commercial : entrée -> galerie -> ancre (grande surface) -> food court -> sorties ; aéroport : dépose -> enregistrement -> sûreté -> boutiques hors taxes -> porte -> avion ; retour : bagages -> douane -> sortie. |
| Plan type (ordre des zones) | Mall : parvis, entrées, atrium, galeries sur 2 niveaux, ancres, food court, services ; aéroport : accès routier, parking, terminal (enregistrement, sûreté, boutiques, portes), piste, taxiway, tour, hangars. |
| Dimensions en mètres | Galerie 8 à 12 m de large, vitrine 5 à 8 m de large, hauteur d'étage 5 m ; escalator pente 30-35°, hauteur 5 m ; terminal 200 x 40 m, comptoir 1,2 m, porte d'embarquement 1,5 m ; avion de ligne 40 à 70 m, piste 45 x 2 500 m, passerelle 20 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Visiteurs : entrée -> galerie -> boutique -> food court -> sortie ; marchandises : quai de service sous le mall ; passagers : dépose -> enregistrement -> sûreté -> porte -> avion ; véhicules : bus, taxis, voitures, tracteurs de piste. |
| Équipements | escalators, ascenseurs, vitrines, kiosques, fontaine, bancs, plantes, comptoirs d'enregistrement, portiques de sûreté, tapis à bagages, passerelles, camions d'avitaillement, tracteur de piste. |
| Effectifs et métiers | Visiteurs (10 à 68 selon l'affluence), vendeurs, agents d'entretien, vigiles, agents d'enregistrement, agents de sûreté, personnel de piste. |
| Sécurité, hygiène, réglementation | Issues, sprinklers, balisage au sol, sûreté aéroportuaire (portiques), zone interdite côté piste, EPI de piste. |
| Ambiance et vieillissement | Lumière zénithale du dôme, reflets du marbre, plantes, bruit visuel (foule), éclairage nocturne (émission). |
| Ce qu'on garde et ce qu'on compresse | 16 cellules gardées à leur position (contrat du panneau) ; foule de 10 à 68 en code ; aéroport : 1 terminal, 1 piste, 2 avions. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « shopping mall atrium design circulation galleries dimensions »
- « escalator dimensions pitch rise »
- « airport terminal layout passenger flow check-in security gates »
- « airport apron layout aircraft stand ground handling »
- « food court layout mall »
- « mall service corridor loading dock design »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
**Mall** : parvis -> entrée -> atrium -> galerie -> boutique -> food court -> sortie ; livraison : quai de service -> réserves. **Aéroport** : dépose -> enregistrement -> sûreté -> boutiques -> porte -> avion ; bagages : tapis -> soute.

**Trois maillons visibles (F+11)** : entrée = entrées du mall / dépose-minute ; cœur = galeries et boutiques / sûreté et portes ; sortie = sorties, parking / avion qui décolle.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Visiteurs : entrée -> escalators/ascenseurs -> cellules -> sortie, boucle sans impasse.
- Marchandises : quai de service -> réserves -> cellules (hors vue ou couloir de service).
- Véhicules : parking, navettes, taxis ; aéroport : avion -> piste -> tracteur -> porte.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Cellules de boutique (`MH_SLOTS`) | 16 | position imposée par le panneau | vitrine remplie, enseigne sans texte |
| Escalators | 2 à 4 | pente 30-35°, 5 m de hauteur | raccordés à la coursive |
| Ascenseur vitré | 1 | — | base visible, ombre |
| Place centrale + fontaine + kiosque | 1 | — | ombres portées |
| Dôme / verrière | 1 | — | même coque que l'extérieur |
| Aéroport : enregistrement, sûreté, portes, bagages | 4 zones | — | chemin entre zones démontré |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| client / cliente / enfant | fait du shopping | sacs | tenue de ville | marche |
| vendeuse / caissier | sert un client | comptoir | badge | assis / debout |
| ouvrier_usine (agent d'entretien) | nettoie le sol | balai / autolaveuse | gilet | machine |
| cadre_costume (agent de sûreté) | contrôle un bagage | portique | uniforme | debout |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Voitures du parking | stationnent | places | 4,5 m |
| Bus navette | dépose | arrêt | 1 cabine, 12 m |
| Avion | stationne | porte | 40-70 m, passerelle reliée |
| Tracteur de piste | pousse un avion | aire de stationnement | 1 cabine |

## 8. États et variantes
- Affluence faible / forte (10 à 68 visiteurs) ; boutiques ouvertes / fermées ; soir : vitrines allumées (émission) ; sol brillant / mouillé ; avion à quai / en mouvement.

## 9. Densités à sourcer
- 1 visiteur pour 8 à 12 m² en heure creuse, 1 pour 3 à 4 m² en pointe [À VÉRIFIER] ; visiteurs à l'échelle du panneau (59 px).

## 10. Portes et accès à rendre visibles
- Entrées principales vitrées avec sas ; portes de cellules ; sorties de secours ; porte de service ; portes d'embarquement ; portail de la zone de piste.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Intérieur du Mall : nombre de pavillons d'accès, d'étages, d'escalators, coque ovale dehors = atrium ovale dedans ; coupe à la projection du panneau (pente 0,500) ; aéroport : bâtiment du terminal dehors = hall dedans.

## 12. Pièges connus de cette famille
- Boîte rectangulaire dans une coque ovale ; vitrines sans produits ; foule minuscule ; escalator trop raide ; ciel en rayons ; hall d'aéroport inexistant.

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
| Projection panneau | pente 0,500 ; 1 m vertical = 33,92 px ; humain 59 px +/- 15 % | `blender_mall_int.py --verifier` |
| Cellules | 16 cellules à leur position, ≥ 12 avec vitrine remplie, aucun texte lisible | `d_economie`, OCR |
| Escalator | pente 30-35° (mesurée), raccordé aux deux niveaux | mesure |
| Forme | atrium elliptique ET dôme (H2 A avec la coque) | lecture |
| Aéroport | 4 zones reliées (enregistrement -> sûreté -> portes -> bagages), ≥ 1 avion amarré à la passerelle | `verifier_flux` |

## 14. Livrables et calendrier des portes
- `mall_int_v2` (variantes pleine / fermée / vide) ; `air_ext_v1` + `air_int_v1` ; recherche.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Aéroport : produire l'intérieur (hall) ou rester avec l'image HD et la galerie de cartes ? (voir aussi D8)
