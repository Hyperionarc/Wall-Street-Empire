# Brief producteur : famille 10 — Médias, numérique et sport
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- **Station média** : studio (plateau, régie vitrée, caméras, projecteurs, câbles), salle de rédaction, mât et parabole ; **data center** : 3 halles à baies en allées froide/chaude, groupes froids, transformateurs, groupes électrogènes, salle de contrôle, toits photovoltaïques ; **équipement sportif / stade** : gradins, pelouse, vestiaires, billetterie, entrées, parvis.
- Faire correspondre les intérieurs aux extérieurs (une seule salle néon pour trois halles, basket au lieu d'un stade) ; décision D4 sur l'emprise du sport.

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `tv` | Station média | 1x1 | B ; int plateau sombre Q2 |
| `dc` | Data center (campus) | 5x4 | B (campus composé en code) ; int une salle néon |
| `sport` | Équipement sportif | 1x1 | A mais stade sur une case |
| (ville) `stadium` `stadium2` `telecom` | stades, tour télécom | 2x2 / 1x1 | A ; pas d'intérieur |

**Priorité** : impact 3 x visibilité 2 = **6 / 25** · **Effort** : M · **Dépendances (bibliothèque commune)** : H R M O · **Vague de lancement** : 12

**État actuel détaillé** : `INVENTAIRE_INTERIEURS.md` : « Station média : plateau télé ; équipement sportif : terrain de basket » contre mât et parabole / stade ovale à gradins dehors ; data center : 2-3 halles à toits photovoltaïques + bloc vitré + groupes froids dehors, une seule salle sombre néon dedans. `dc` 5x4 « interdit en ville, alimentation obligatoire ».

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
Écrire `tools/factory_ai/conception/10_medias_numerique_sport/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | intérieurs sans rapport avec la façade ; basket dans un stade ; campus à 3 halles réduit à une salle. |
| Processus métier | Média : production -> régie -> diffusion -> émetteur ; data center : arrivée électrique -> onduleurs -> salles -> refroidissement ; sport : billetterie -> contrôle -> gradins -> terrain -> vestiaires. |
| Plan type (ordre des zones) | Média : accueil, rédaction, plateau, régie, mât ; DC : poste électrique, halles, groupes froids, bâtiment de contrôle, groupes électrogènes, clôture ; sport : parvis, billetterie, tourniquets, gradins, terrain, vestiaires. |
| Dimensions en mètres | Plateau 15 x 20 m, h 6 m ; baie 0,6 x 1,2 x 2,2 m, allée froide 1,2 m ; halle de DC 40 x 20 m ; terrain de football 105 x 68 m, gymnase 28 x 15 m ; gradin 0,8 m ; travée 0,5 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | DC : électricité -> baies -> chaleur évacuée ; données (câbles) ; personnes : sas -> allées ; sport : spectateurs -> tourniquets -> gradins ; cars de régie (satellite). |
| Équipements | caméras sur pieds, projecteurs, régie, baies, climatisation, onduleurs, générateurs, gradins, filets, panneaux d'affichage (sans texte). |
| Effectifs et métiers | Présentateur, cadreur, technicien, journaliste ; admin système en tenue ; joueurs, arbitre, spectateurs. |
| Sécurité, hygiène, réglementation | Extinction gaz, sas, détection incendie, issues, tourniquets, évacuation. |
| Ambiance et vieillissement | Lumières de plateau (émission), voyants verts de baies, pelouse tondue en bandes, gradins colorés. |
| Ce qu'on garde et ce qu'on compresse | 3 halles de DC visibles ; 20 à 40 spectateurs. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « television studio floor plan control room layout dimensions »
- « data center layout hot aisle cold aisle rack dimensions »
- « data center campus site plan substation generators cooling »
- « stadium layout seating bowl dimensions concourse »
- « sports hall dimensions gymnasium »
- « broadcast tower site compound layout »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Média : reportage/plateau -> régie -> mât -> diffusion. DC : arrivée électrique -> onduleurs -> baies -> refroidissement -> sortie des données. Sport : billetterie -> tourniquets -> gradins -> terrain -> vestiaires.

**Trois maillons visibles (F+11)** : entrée = arrivée électrique / accueil / billetterie ; cœur = plateau / baies / terrain ; sortie = diffusion / chaleur évacuée / sortie du public.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Électricité (DC) : poste -> onduleurs -> baies ; refroidissement : groupes froids -> allées.
- Personnes : accueil -> sas -> postes ; spectateurs -> tourniquets -> gradins.
- Véhicules : camions de régie, groupes électrogènes (livraison de fioul), parking.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Baies (DC) | ≥ 3 allées x 6 | 0,6 x 1,2 x 2,2 m | dedans = nombre de halles dehors |
| Groupes froids / électrogènes | 4 à 8 | — | sur toit ou au sol, visibles dehors et dedans |
| Plateau + régie vitrée | 1 + 1 | 15 x 20 m | caméras, projecteurs |
| Gradins + terrain | 1 | selon emprise | pelouse + lignes sans texte |
| Mât / parabole | 1 | h 30-60 m (compression) | relié à la régie |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| cadre_costume / technicienne | présente / règle une caméra | caméra, console | tenue de ville ou noir | debout / machine |
| technicienne (DC) | remplace un disque | chariot, tablette | tenue claire, protège-chaussures | tablette |
| client / enfant | assiste au match | — | tenue de sport | assis / debout |
| ouvrier_usine (agent) | contrôle l'accès | tourniquet | gilet | debout |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Car de régie | diffusion | parking du studio | 1 cabine |
| Camion de fioul | alimente les groupes électrogènes | aire des groupes | 1 cabine, tuyau relié |

## 8. États et variantes
- Plateau actif / éteint ; baies : voyants verts/orange ; gradins pleins / à moitié ; une halle de DC en maintenance.

## 9. Densités à sourcer
- Allées de baies espacées de 1,2 à 2,4 m [À VÉRIFIER] ; 40 à 80 spectateurs ; 4 à 8 techniciens.

## 10. Portes et accès à rendre visibles
- Sas de la halle de DC ; porte du studio (porte coupe-feu insonorisée) ; portail du compound ; tourniquets du stade ; porte de service.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Nombre de halles du DC dehors = dedans ; mât dehors = régie dedans ; stade ovale dehors = gradins dedans.

## 12. Pièges connus de cette famille
- Une seule salle néon ; basket pour un stade ; plateau sans caméra ni projecteur ; baies sans câbles ni refroidissement.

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
| Halles DC | nombre de halles et groupes froids identique ext/int (0 écart) | plan |
| Plateau | ≥ 2 caméras, ≥ 3 projecteurs, régie vitrée, présentateur en action | lecture |
| Stade | gradins, terrain, tourniquets, vestiaires : 4 éléments visibles | lecture |
| Émission | voyants/écrans/lumières dans `_emission.png` | calque |

## 14. Livrables et calendrier des portes
- 3 intérieurs, 3 extérieurs recalés (dc, tv, sport) ; recherche ; kit baies.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Équipement sportif : 1x1 (gymnase) ou 2x2 (stade) ? (décision D4)
