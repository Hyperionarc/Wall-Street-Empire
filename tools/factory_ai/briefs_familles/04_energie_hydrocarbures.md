# Brief producteur : famille 4 — Énergie et hydrocarbures (production, réseau, puits)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Ramener la chaîne **combustible -> chaudière/réacteur -> turbine -> alternateur -> transformateur -> réseau** dans chaque centrale, avec **le même nombre de tours aéroréfrigérantes, de cheminées, de réacteurs, de rangées de panneaux dehors et dedans** (écart relevé dans `INVENTAIRE_INTERIEURS.md`).
- Corriger les défauts d'extérieur connus : `plant` petite et cheminée rouge vif, `solar` bleu saturé 70 % et sous-défini, `wind` trop petite, `nuclear` (forme étrange d'un réacteur), `gwell` (vanne bleue géante).
- Intérieurs : salle des machines, salle de contrôle, chaudière/réacteur, poste de transformation ; champ solaire avec allées de maintenance et onduleurs ; éolienne avec nacelle en coupe ; puits avec tête, séparateur, cuves, camion-citerne.
- Sous-lot **hydrocarbures** (puits de pétrole `well`, de gaz `gwell`, pipeline) : kit léger partageable avec la famille 3 (clôture, atelier, piste, camion).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `plant` | Centrale électrique (charbon) | 2x1 | B |
| `solar` | Centrale solaire | 5x4 | A mais saturée |
| `wind` | Éolienne | 1x1 | A mais trop petite |
| `nuclear` | Centrale nucléaire | 3x3 | A (réacteur étrange) |
| `pylon` `cable` | Pylône, câble | 1x1 | A ; câble en code |
| `well` `gwell` | Puits de pétrole, de gaz | 1x1 | B (vanne bleue saturée) |
| `pipeline` | Pipeline | 1x1 | code |

**Priorité** : impact 3 x visibilité 3 = **9 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V C S M · **Vague de lancement** : 8 (avec la fonderie)

**État actuel détaillé** : Extérieurs A/B (REVUE) ; intérieurs Q2 : plateau gris/bleu nuit avec ciel dégradé unique, turbines en blocs, nombre de tours dehors != dedans (N10). Les sprites de la famille ont tous la lumière remise à gauche par miroir au build (`P2_FLIP`) : **les re-rendre à la caméra de `blender_iso_gabarit.py`**, pas par miroir.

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
Écrire `tools/factory_ai/conception/04_energie_hydrocarbures/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | tours/cheminées différentes dehors et dedans ; turbines en blocs sans rotor ; aucun lien combustible -> chaudière ; panneaux en grille régulière sans maintenance ; éolienne de 10 m. |
| Processus métier | Charbon : parc à charbon -> broyeurs -> chaudière -> vapeur -> turbine -> alternateur -> transformateur ; cendres et fumées (filtre). Nucléaire : réacteur -> générateur de vapeur -> turbine -> condenseur -> tours de refroidissement. Solaire : panneaux -> onduleurs -> transformateur. Éolien : rotor -> nacelle -> pied de mât -> poste. Puits : pompe/tête -> séparateur -> cuves -> camion/pipeline. [À VÉRIFIER] |
| Plan type (ordre des zones) | Accès + contrôle -> parc de combustible -> bâtiment chaudière -> salle des machines -> poste électrique (transformateurs, jeux de barres) -> sortie de ligne ; refroidissement et cheminée à l'écart. |
| Dimensions en mètres | Cheminée 100 à 200 m ; tour aéroréfrigérante hauteur 100 à 170 m, diamètre à la base 80 à 120 m ; salle des machines 150 x 40 x 40 m ; panneau 1 x 1,7 m, rangées espacées de 3 à 6 m ; éolienne moyeu 80 à 120 m, pale 40 à 60 m ; pylône 30 à 50 m ; tête de puits 3 à 6 m, chevalet de pompage 8 à 12 m [À VÉRIFIER] ; **le jeu compresse la hauteur** (plus haut sprite 1,47 case) : annoncer un facteur de compression vertical commun. |
| Flux de matière, de personnes, de véhicules | Combustible : wagon/camion/convoyeur -> parc -> chaudière ; électricité : alternateur -> transformateur -> pylône ; eau de refroidissement ; personnes : portail -> salle de contrôle -> ronde ; camions de cendres/ de pétrole. |
| Équipements | chaudière, turbine, alternateur, transformateur, poste HT, tours de refroidissement, convoyeur, parc de combustible, onduleurs, nacelle, transformateur de pied, cuves, séparateur, chevalet, torchère. |
| Effectifs et métiers | Opérateur de salle de contrôle, technicien de ronde, électricien (nacelle), agent de sécurité ; `jobs` : 4 (éolienne) à 105 (nucléaire). |
| Sécurité, hygiène, réglementation | Clôture, périmètre interdit, panneaux pictogrammes de danger, extincteurs, bacs de rétention sous les transformateurs, EPI haute tension, balisage aérien de la cheminée. |
| Ambiance et vieillissement | Panache de vapeur (calque code), salissures sous les gouttières, rouille sur les cuves, poussière de charbon, panneaux salis par rangées. |
| Ce qu'on garde et ce qu'on compresse | Compression verticale (cheminée, tours) ; on garde le nombre de tours, de cheminées, de réacteurs de l'extérieur, identique à l'intérieur. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « coal power plant layout diagram coal handling boiler turbine hall switchyard »
- « nuclear power plant site layout cooling towers reactor building »
- « utility scale solar farm layout row spacing inverter substation »
- « wind turbine site layout crane pad access road transformer »
- « oil well site layout pumpjack tank battery separator »
- « gas wellhead pad facility layout »
- « consignes de sécurité centrale thermique EPI haute tension »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
Combustible / ressource -> conversion (chaudière, réacteur, panneaux, rotor, pompe) -> turbine et alternateur / onduleur -> transformateur -> réseau (poste, pylône) ; refroidissement et évacuation (tours, cheminée) en parallèle.

**Trois maillons visibles (F+11)** : entrée = convoyeur de charbon / soleil / vent / camion ; cœur = chaudière + turbine / champ de panneaux / nacelle ; sortie = poste de transformation + ligne HT.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : combustible -> chaudière (convoyeur visible) ; fluide : vapeur -> turbine -> condenseur -> tour ; cendres -> camion.
- Électricité : alternateur -> transformateur -> jeu de barres -> pylône (tracé visible).
- Personnes : portail -> salle de contrôle -> rondes ; véhicules : camions de cendres / de pétrole sur voie séparée.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Tour aéroréfrigérante | selon extérieur (1 à 2) | h 100-170 m (compression) [À VÉRIFIER] | même nombre dehors/dedans |
| Cheminée | 1 à 2 | 100-200 m (compression) | relie à la chaudière, panache |
| Salle des machines | 1 | long 3 à 4 x la largeur | turbine + alternateur avec rotor visible |
| Transformateurs + poste | 2 à 4 | 5 x 4 m chacun | bac de rétention, ligne vers pylône |
| Rangées de panneaux (solar) | grille avec allées 4 m | 1 x 1,7 m | onduleurs et clôture |
| Chevalet / tête de puits (well, gwell) | 1 | 8-12 m / 3-6 m | cuve + séparateur + camion-citerne |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| technicienne | surveille la salle de contrôle | écran | tenue de ville ou blouse | assis / tablette |
| ouvrier_usine | effectue une ronde | tablette, torche | casque, gilet, protections auditives | marche / tablette |
| ouvrier_usine (électricien) | inspecte le transformateur | outil, nacelle | casque, gants isolants | machine |
| conducteur_camion | charge les cendres / le pétrole | trappe de chargement | gilet, casque | assis |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Camion-citerne | enlèvement du pétrole | aire du puits | 1 cabine, tuyau relié |
| Camion benne | cendres / gravier | sous le silo à cendres | 1 cabine |
| Camion à nacelle | maintenance lignes | pied du pylône | 1 cabine, nacelle en action |
| Wagon / camion de charbon | livraison | trémie du parc | 1 cabine ou locomotive, trémie sous le véhicule |

## 8. États et variantes
- Panache actif / inactif (calque), parc de charbon à plusieurs niveaux, panneaux sales / propres par rangée, voyant d'alarme.
- Deux éoliennes voisines : pales à des angles différents, une à l'arrêt.

## 9. Densités à sourcer
- Salle de contrôle : 2 à 4 opérateurs ; ronde : 1 à 2 techniciens par case ; panneaux : allées d'1 rangée sur 6 pour la maintenance [À VÉRIFIER].

## 10. Portes et accès à rendre visibles
- Portail + guérite ; porte de la salle de contrôle ; porte de service de la salle des machines ; accès au poste (clôture grillagée) ; escalier de la cheminée ; trappe de dépotage du puits.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Nombre de tours / cheminées / réacteurs dedans = dehors ; hauteur relative cheminée/bâtiment conservée ; `jobs` et `tech` (solar, wind, nuclear) visibles : tours à vapeur uniquement pour le nucléaire et le charbon.

## 12. Pièges connus de cette famille
- Tours en nombre différent ; turbines en blocs ; panneaux bleu saturé (> 15 % de pixels très saturés) ; éolienne minuscule ; cheminée rouge vif ; puits à vanne géante ; lumière à droite remise à gauche par miroir (re-rendre).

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
| Cohérence ext/int | nombre de tours, cheminées, réacteurs, rangées de panneaux identique ext et int (0 écart) | lecture + plan |
| Chaîne | combustible -> chaudière -> turbine -> transformateur -> pylône : 5 maillons visibles ; rotor visible dans la turbine | flèches |
| Panneaux | S > 0,6 <= 15 % des pixels de la centrale ; allées de maintenance ; onduleurs | `metriques_aaa.py` |
| Sécurité | clôture + portail + extincteurs + pictogrammes ; 100 % des humains en EPI | `d_epi` |
| Hauteurs | compression verticale annoncée, identique entre bâtiments et cheminées de la famille | `d_proportions` |

## 14. Livrables et calendrier des portes
- 5 extérieurs recalés (plant, solar, wind, nuclear, puits x2) ; 7 intérieurs ; kit « utilités » (transformateur, cuve, tour, cheminée) ; une recherche commune (centrales) + une pour les puits.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- Le charbon est-il la seule centrale thermique visible (gaz ?) ; veut-on 2 variantes de `plant` (niveaux) ?
