# Brief producteur : famille 5 — Usines de transformation (f1, f2, f3, f4)
Prêt à envoyer à un producteur Blender. Date : 2026-12-24. Pas de rendu avant la porte P1 (revue de plan). Rien n'entre dans le jeu sans accord de Rémy. Pas de push.

Étiquettes : **[LU]** source ouverte et lue ; **[RÉSUMÉ]** extrait seulement ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, **non sourcé dans ce brief** : à confirmer à l'étape E1 avant tout usage. Aucune recherche web n'a été faite pour écrire ce brief : les valeurs sont des points de départ, pas des faits.

## 0. Mission
- Faire de chaque usine **une chaîne de production lisible** : entrée de matières premières -> transformation -> contrôle qualité -> stockage -> expédition, avec ouvriers en EPI, palettes, convoyeurs, quai de chargement et camion à UNE cabine collé à la porte de quai, carburant/énergie visibles.
- Quatre usines de **tailles différentes** (`f1` 1x1, `f2` 2x1, `f3` 2x2, `f4` 3x3) qui ne sont plus des copies les unes des autres (repli actuel : f1 = f2 à 80 %, f3 = 2 x f2) ; `f2` reste la référence de style (A).
- Ce que fabrique une usine dépend de sa recette (`RECIPES`) : prévoir **4 lignes de production** interchangeables dans le même bâtiment (alimentaire / textile / métal-mécanique / électronique et chimie) pour que l'intérieur reflète ce que le joueur fabrique (le jeu a 94 produits finis).
- Intérieur = coupe de la même usine avec le même nombre de halles, de quais, de silos et de cheminées ; plan à l'échelle de l'emprise (aujourd'hui le plan 3x2 est identique pour f1 à f4).

## 1. Types concernés, état, priorité
| Clé | Nom | Emprise | État actuel (jeu) |
|---|---|---|---|
| `f1` | Petite usine (niveau 1) | 1x1 | C (abri de jardin) -> repli f2 80 % |
| `f2` | Usine moyenne (niveau 2) | 2x1 | A (référence) |
| `f3` | Grande usine (niveau 3) | 2x2 | C -> repli 2 x f2 |
| `f4` | Méga-usine (niveau 4) | 3x3 | B (sprite raffinerie, jeu = électronique de masse) |

**Priorité** : impact 5 x visibilité 5 = **25 / 25** · **Effort** : L · **Dépendances (bibliothèque commune)** : H V P C S M O · **Vague de lancement** : 1

**État actuel détaillé** : Capture 04 « usine extérieure » = 1,32 / 3 (2e plus mauvaise du jeu) : 3 petits hangars sur un grand terrain, B4 C, F2 C, F3 C, F4 C ; capture 10 « Entrer dans l'usine » (vue immersive) = la meilleure vue d'usine, mais intérieur 3x2 identique quelle que soit la taille (N8), pelouse verte saturée dedans / olive dehors, aucun silo ni cheminée dedans. Sprites `factory_hd_cloud` (convoyeurs, machines, racks, ouvriers) disponibles et non branchés (`INTEGRATION_CLOUD.md`).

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
Écrire `tools/factory_ai/conception/05_usines/RECHERCHE.md` en suivant les 10 rubriques ci-dessous (modèle : `RECHERCHE_LAITERIE.md`, `RECHERCHE_FERMES_REELLES.md`). Minimum : **6 sources, dont 3 lues en entier** (PDF de fiches techniques, guides professionnels, institutions, plans de sites réels) ; chaque chiffre porte [LU] ou [RÉSUMÉ] ; URL de chaque source ; section « limites de la recherche » honnête. Requêtes génériques uniquement, rien du projet envoyé.

| Rubrique | Hypothèses de départ [À VÉRIFIER] et questions à trancher |
|---|---|
| Ce qui était faux dans notre version | f1 = abri de jardin sur dalle 0,68 ; f3 = 2 x f2 ; intérieur 3x2 identique ; cour ouverte sur pelouse vert vif ; ni silo ni cheminée dedans ; camions différents dedans et dehors. |
| Processus métier | Pour chaque ligne : (a) alimentaire (réception, stockage matières, mélange/cuisson, conditionnement, palettisation, chambre froide) ; (b) textile (balles, filature, tissage/tricotage, coupe, couture, emballage) ; (c) métal et mécanique (bobines de tôle, presse, soudure/robots, peinture, assemblage) ; (d) électronique/chimie (salle blanche, ligne de montage, test, emballage). [À VÉRIFIER] |
| Plan type (ordre des zones) | Quai de réception -> stockage matières (racks) -> halle de production -> contrôle qualité -> stockage produits finis -> quai d'expédition ; bureaux + vestiaires + sanitaires ; local technique (transformateur, compresseur, chaudière) ; parking ; aire de manœuvre des camions. |
| Dimensions en mètres | Halle 20 à 40 m de portée, hauteur 8 à 12 m ; porte de quai 2,4 à 3 m, pas 3,5 à 4 m, quai surélevé 1,2 à 1,3 m ; allée de chariot 3 à 3,6 m ; allée piétonne >= 1,2 m ; convoyeur 0,6 à 1 m ; palette 1,2 x 0,8 m ; camion 9 à 16 m [À VÉRIFIER]. |
| Flux de matière, de personnes, de véhicules | Matière : camion -> quai -> rack -> chariot -> ligne -> palette finie -> quai ; déchets : bennes ; personnes : parking -> vestiaire -> poste ; véhicules : route -> portail -> aire -> quai (entrée et sortie distinctes si possible). |
| Équipements | convoyeurs, machines (presse, assembleuse, découpe laser, malaxeur, conditionnement, robot 6 axes), racks, chariots, transpalettes, quais niveleurs, armoires électriques, compresseur, extincteurs, bureau vitré. |
| Effectifs et métiers | Opérateur de ligne, cariste, contrôleur qualité, mainteneur, chef d'équipe, chauffeur ; `jobs` du jeu : 8 (f1), 16 (f2), 30 (f3), 72 (f4) : ordre de grandeur visible 4 à 12 humains. |
| Sécurité, hygiène, réglementation | EPI (casque, gilet, chaussures, lunettes, protections auditives), marquage au sol jaune, passages piétons, extincteurs, issues de secours, sas et blouses en zone alimentaire / salle blanche, bacs de rétention. |
| Ambiance et vieillissement | Traces de roues de chariots, taches d'huile sous les machines, rouille au pied des cuves, poussière sur l'aire de chargement, buée / fumée de cheminée, éclairage de nuit (émission). |
| Ce qu'on garde et ce qu'on compresse | 1 ligne de production sur plusieurs ; on garde la chaîne dans l'ordre et les quais à leur pas réel. |

**Pistes de recherche (requêtes à lancer, en français et en anglais)** :
- « factory layout design flow raw materials production quality control shipping »
- « loading dock design dimensions dock leveler spacing »
- « food processing plant layout hygienic zoning »
- « garment factory layout cutting sewing finishing flow »
- « steel fabrication shop layout press weld paint assembly »
- « electronics assembly line SMT cleanroom layout »
- « PPE requirements manufacturing plant zones signage »

## 4. Chaîne métier et plan de flux de départ (à confirmer par E1, puis à tracer en E3)
**Entrées de matières premières** (quai de réception, silo, bac de minerai, cuve : ce que dit `rec.in`) -> **transformation** (ligne visible convoyeur -> machine -> convoyeur) -> **contrôle qualité** (poste blouse + écran, bac de rebuts) -> **stockage** (racks, palettes, cuve de produit fini) -> **expédition** (porte de quai surélevée, camion à UNE cabine collé, chariot qui charge) ; utilités : transformateur, compresseur, cuve de carburant, cheminée avec four, extincteurs.

**Trois maillons visibles (F+11)** : entrée = quai de réception + matière visible ; cœur = ligne de production avec machines branchées ; sortie = palettes finies + camion chargé au quai.

**Réseaux de flux à tracer** (schéma coté + `verifier_flux`) :
- Matière : de chaque entrée de `rec.in` à la sortie `rec.out` ; moyen visible à chaque arête.
- Personnes : parking -> vestiaire -> poste ; passages piétons marqués devant les quais et les chariots ; clients exclus.
- Véhicules : route -> portail -> aire de manœuvre (rayon de braquage d'un 9 m) -> porte de quai ; chariots confinés à la halle ; aucun camion dans la halle.

## 5. Équipements obligatoires (identifiants communs dehors/dedans)
| Équipement | Nombre | Dimensions [À VÉRIFIER] | Remarque (soutien, branchement, vu dehors/dedans) |
|---|---|---|---|
| Porte de quai surélevée | 2 à 6 (selon f1 à f4) | 2,4-3 m, pas 3,5-4 m, h 1,2-1,3 m | camion à une cabine collé |
| Ligne de production | 1 (f1) à 4 (f4) | 10 à 40 m | convoyeur -> machine -> convoyeur, branchée |
| Racks à palettes | 2 à 20 travées | allée 3 à 3,6 m | palettes à des niveaux de remplissage différents |
| Poste de contrôle qualité | 1+ | — | blouse, écran, bac de rebuts |
| Silo / cuve de matière | 0 à 3 identiques | Ø 3 m, h 8 m | relié par tuyau ou vis |
| Local technique (transformateur, compresseur, cuve de carburant) | 1 | — | extincteur, bac de rétention |
| Cheminée | 0 à 2 | h 20-40 m (compression) | reliée à un four ou une chaudière |

## 6. Acteurs et tâches
| Métier (bibliothèque) | Verbe en 3 mots | Poste et outil | Tenue / EPI | Pose |
|---|---|---|---|---|
| ouvrier_usine / ouvriere_usine | alimente la machine | machine, carton de pièces | casque, gilet HV, chaussures de sécurité | machine / porte_caisse |
| ouvrier_usine (cariste) | charge la palette | chariot élévateur | casque, gilet | assis |
| technicienne | contrôle la qualité | tablette, loupe | blouse, charlotte | tablette |
| conducteur_camion | signe le bon | tablette, quai | gilet | tablette / debout |
| ouvrier_usine (mainteneur) | répare le convoyeur | clé, échelle | casque, gants | machine |

## 7. Véhicules et engins
| Véhicule | Fonction | Point de chargement | Contrôles |
|---|---|---|---|
| Camion porteur 9 m | livraison / expédition | porte de quai | 1 cabine, arrière à <= 0,3 m du quai |
| Chariot élévateur | palette | racks, quai | 1 conducteur, fourches sous la charge |
| Transpalette | palette courte | ligne -> quai | opérateur à pied |

## 8. États et variantes
- Zones sale (réception, caniveau) / propre (conditionnement) ; palettes pleines / à moitié / vides ; machine en marche / à l'arrêt (voyant) ; deux usines f2 voisines : un convoyeur et une couleur de toit différents.
- ≥ 3 traces d'usage par usine ; cheminée avec panache actif ou non.

## 9. Densités à sourcer
- 1 ouvrier pour 40 à 100 m² de production [À VÉRIFIER] ; cible visible : f1 : 3 à 4 humains ; f2 : 5 à 7 ; f3 : 8 à 10 ; f4 : 10 à 14 ; 1 porte de quai pour 400 m² [À VÉRIFIER].

## 10. Portes et accès à rendre visibles
- Portail véhicules avec guérite ; portes de quai sectionnelles (nombre = quais du plan) ; porte piéton + sas vers les vestiaires ; issues de secours (1 par 30 m de façade [À VÉRIFIER]) ; porte de la salle blanche (sas) pour la ligne électronique.

## 11. Cohérence extérieur / intérieur et avec l'économie du jeu
- Même nombre de halles, de quais, de silos, de cheminées dedans et dehors (3 halles dehors -> 3 halles dedans) ; même sol (béton) ; mêmes camions.
- `rec.in` / `rec.out` : entrées et sorties visibles ; `jobs` cohérent ; 4 lignes au choix de la recette.

## 12. Pièges connus de cette famille
- Chaîne sans entrée ni sortie ; palettes qui flottent ; convoyeur qui ne se branche à rien ; camion sans quai ou à deux cabines ; cheminée sans four ; sol uniformément propre ; pelouse saturée dedans / olive dehors ; f1, f3 qui redeviennent des copies de f2.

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
| Chaîne en 3 maillons | entrée, cœur, sortie visibles et reliés ; ≥ 1 maillon animé (panache, convoyeur) ; 100 % des équipements ont un amont et un aval | `d_chaine`, flèches |
| Quai | camion à 1 cabine à <= 0,3 m du quai surélevé, porte ouverte, chariot ou palette en action | `d_vehicule_meta` |
| Ouvriers | f1 >= 3, f2 >= 5, f3 >= 8, f4 >= 10 humains actifs, 3 métiers, 100 % en EPI | `d_poste`, `d_epi` |
| Différenciation | silhouettes f1 à f4 distinctes (A1) ; 0 copie de f2 ; cheminée et quai en nombre différent | relecture aveugle à 128 px |
| Intérieur plan 4 lignes | 4 variantes de ligne interchangeables (alimentaire, textile, métal, électronique) dans la même halle | lecture |
| Pelouse | teinte de sol dedans = dehors (DeltaE <= 6) | mesure |

## 14. Livrables et calendrier des portes
- `usine_f1..f4_ext_v1.png` et `_int_v1.png` ; 4 modules de ligne ; kit quai/camion/chariot ; `RECHERCHE.md` (une partie commune + une par ligne) ; plan `f1..f4` partagé.
- Porte P1 (revue de plan, autre agent) -> rendu -> P2 audit complet tuile par tuile -> corrections (3 tours maximum, nouveau nom de fichier à chaque tour) -> P3 avant/après montré à Rémy. Après un 3e rejet : question dans `docs/QUESTIONS_POUR_REMY.md`.

## 15. Questions pour Rémy (regroupées, illustrées, sans bloquer le reste)
- f4 : électronique de masse (jeu) ou raffinerie/chimie (sprite actuel) ? (décision D1)
- Le joueur voit-il la ligne qui correspond à sa recette (4 lignes) ou une ligne générique par niveau ?
