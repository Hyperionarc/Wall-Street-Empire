# Méthode « bâtiment intelligent » : de la laiterie à tous les bâtiments du jeu

Date : 2026-12-24. Statut : méthode de travail, à appliquer par tout producteur et tout auditeur. Rien dans le jeu n'est modifié par ce document.
Origine : Rémy, sur la laiterie : « on a mis beaucoup d'intelligence dans ce bâtiment-là, l'idée était d'insister sur les bâtiments agricoles pour qu'ensuite tu te débrouilles sur les bâtiments industriels, commerce, etc. avec le même niveau de détail, le même niveau d'intelligence de détail ». Ce fichier extrait ce qui a été fait sur la laiterie (et accessoirement porcs et poulets) et le rend applicable à n'importe quel type de bâtiment.
À lire avec : `docs/LECONS_APPRISES.md`, `tools/factory_ai/PROTOCOLE_AUDIT.md` (§ 7 F+1 à F+10, § 8 niveau AAA, § 9 bâtiments non agricoles), `tools/factory_ai/PLAN_BATIMENTS_INTELLIGENTS.md` (familles, ordre), `tools/factory_ai/briefs_familles/` (un brief par famille).

Légende des étiquettes (comme au protocole d'audit) : **[MESURE]** chiffre calculé par un script ; **[OEIL]** jugement après lecture ; **[LU]** chiffre lu dans une source ouverte ; **[RÉSUMÉ]** chiffre vu seulement dans un extrait ; **[CHOIX]** valeur retenue pour le dessin ; **[À VÉRIFIER]** ordre de grandeur de culture générale, à confirmer à l'étape E1 avant d'être utilisé.

---

## 0. Le principe en deux phrases

1. **On ne dessine pas un bâtiment, on dessine un lieu de travail qui fonctionne** : on décide d'abord ce qui entre, ce qui se transforme, ce qui sort, qui fait quoi et par où chacun passe ; l'image n'est que la preuve visible de ce plan.
2. **Pour CHAQUE élément de l'image, quatre questions** (les trois du protocole F+ plus une) : *qu'est-ce qui le soutient ? à quoi sert-il ? que fait-il en ce moment ? d'où vient-il et où va-t-il ?* Un élément qui n'a pas de réponse aux quatre n'a pas le droit d'être dans l'image (« rien sans raison »).

## 1. Ce que la laiterie nous a appris (et l'étape de méthode qui l'aurait évité)

La laiterie a coûté sept tours (v3 à v9) ; chaque tour corrigeait un défaut qu'un plan écrit AVANT le dessin aurait empêché. Objectif de cette méthode : **un bâtiment livrable en 3 tours d'audit au plus**, parce que les erreurs de conception (flux, échelle, accès) sont éliminées avant le premier rendu.

| Retour de Rémy ou de l'audit | Cause réelle | Étape de la méthode qui l'empêche |
|---|---|---|
| « yourte mongole » (salle de traite ronde à cône) | on n'avait pas regardé une vraie laiterie | E1 dossier de recherche réelle (la rotative est DANS un bâtiment rectangulaire) |
| « citerne à lait seule au sol » | un véhicule sans point de chargement ni raison | E3 flux + E10 « rien sans raison » (le tank est dans la laiterie, le camion se branche sur la prise du mur) |
| « on ne comprend pas comment elles vont à la traite » | aucun couloir de liaison étable -> attente -> carrousel -> retour | E3 plan de circulation écrit et prouvé par code avant de dessiner (`verifier_circulation()` : 104 logettes sur 104, 0 rupture) |
| « l'étable doit être plus large » ; intérieur plus petit que l'extérieur | extérieur et intérieur dessinés séparément | E4 plan commun (même emprise, mêmes équipements) + E5 échelle commune (règle F+10) |
| « on ne voit pas de portes à l'intérieur » | portes oubliées sur le plan | E9 portes et accès : chaque zone fermée a une porte nommée, visible dehors ET dedans |
| humain en lévitation sur un portique, vache à cheval sur ce même portique (int v8) | acteurs posés après coup sans test de sol | E6/E11 : chaque acteur est posé sur un polygone de sol praticable du plan ; contrôle `d_levitation` (F+2) |
| amas de 4 à 6 vaches fusionnées dans les blocs de logettes (int v8) | densité trop forte + sprites qui se chevauchent à 50 % | E8 densités réalistes + contrôle de recouvrement des sprites posés (meta) |
| taches brunes pixellisées en escalier (int v8) | peinture locale non nettoyée | E11 : rien de « peint » à la main sur la scène ; masque net ; audit des tuiles à 100 % |
| ouvriers « debout les bras ballants », salle de traite sans griffes branchées | humains sans tâche | E6 liste d'acteurs : verbe en 3 mots, poste, outil, pose |
| intérieur uniformément propre, sans nourriture | pas d'états | E7 états propre/sale/occupé/vide, au moins un contraste par zone |
| camion à deux cabines, silos de tailles croissantes, balles sur le toit | assemblage de sprites sans règle | E10 règles fixes (une cabine, silos identiques, rien sur un toit) |

Principe de fond hérité de `LECONS_APPRISES.md` n° 7 à 9 : **le producteur ne se juge jamais lui-même** ; toute image passe par un auditeur indépendant ; une retouche corrige souvent un défaut en en créant un autre.

---

## 2. Vue d'ensemble : 14 étapes, 3 portes

```
 E0 cadrage ─▶ E1 recherche réelle ─▶ E2 plan en mètres ─▶ E3 flux et circulation ─▶ E4 plan commun ext/int
                                                                                           │
   ┌───────────────────────────────────────────────────────────────────────────────────────┘
   ▼
 E5 échelle commune ─▶ E6 acteurs et tâches ─▶ E7 états ─▶ E8 densités ─▶ E9 portes et accès ─▶ E10 « rien sans raison »
                                                                                           │
                                         ═══ PORTE P1 : REVUE DE PLAN (auditeur, SANS image) ═══
                                                                                           ▼
 E11 production Blender (projection exacte) ─▶ E12 auto-contrôle producteur
                                                                                           │
                          ═══ PORTE P2 : AUDIT INDÉPENDANT (§ 7 et § 9, tuile par tuile) ═══
                                                                                           ▼
                E13 boucle de correction (3 tours maximum) ─▶ PORTE P3 : montrer à Rémy (avant/après) ─▶ verrouillage
```

Rôles : **producteur** (E0 à E12, ne valide pas), **relecteur de plan** (porte P1 : lit les documents, pas les images ; peut être le même agent que l'auditeur d'image mais jamais le producteur), **auditeur** (porte P2), **Rémy** (porte P3 : choix créatifs, validation ; rien n'entre dans le jeu sans lui).

Règle d'or : **aucun rendu avant la porte P1.** C'est ce qui a manqué à la laiterie (le plan de circulation n'a été écrit qu'au tour 4) et aux porcs.

| Étape | Livrable (fichier) | Critère de passage |
|---|---|---|
| E0 | `conception/<type>/fiche.md` | emprise, entrées/sorties de l'économie du jeu, ce qui est déjà verrouillé |
| E1 | `conception/<type>/RECHERCHE.md` | ≥ 6 sources, ≥ 3 lues en entier, tableau « ce qui était faux », équipements chiffrés |
| E2 | `conception/<type>/plan.json` + vue du plan | tout en mètres, zones sans trou, un seul repère (u, v) |
| E3 | `conception/<type>/flux.md` + `schema_flux.png` + `verifier_flux` | chaque flux est une boucle ou va d'une entrée à une sortie ; 0 impasse ; 0 rupture |
| E4 | table « dehors / dedans » dans `plan.json` | chaque équipement a un identifiant unique présent dans les deux vues (ou une raison écrite) |
| E5 | `echelle.json` | une seule échelle u (px/m) ; tailles de référence en mètres ; compression annoncée |
| E6 | `acteurs.json` | 0 humain sans verbe, poste, outil, tenue (EPI) |
| E7 | `etats.json` | ≥ 1 contraste propre/sale ou plein/vide par zone ; ≥ 2 variantes d'exemplaires |
| E8 | tableau de densité dans `plan.json` | chaque densité entre dans la fourchette de la recherche |
| E9 | liste `portes` dans `plan.json` | chaque zone fermée a ≥ 1 porte visible sur une face non cachée |
| E10 | `inventaire.md` (élément, nb, soutien, fonction, action, d'où/où) | 0 élément orphelin ; décoratifs ≤ 10 % |
| P1 | `revue_plan.md` | verdict PLAN ACCEPTÉ ou à reprendre ; liste de défauts de plan |
| E11 | scripts Blender + PNG + `meta.json` (sprites posés) | règles R1 à R15 du jeu (`verifier_regles.py`) |
| E12 | `autocontrole.md` | checklist § 9 remplie par le producteur (indicatif) |
| P2 | registre d'audit (`PROTOCOLE_AUDIT.md` § 4) | 0 critique, 0 majeur, F+1 à F+14 passées |
| E13 | versions `_v2`, `_v3` | 3 tours maximum, sinon question à Rémy |

---

## 3. Les étapes en détail

### E0 Cadrage (une page)
- Identité : clé du type (`TYPES` dans `game.template.html`), emprise en cases (`w x h`, barème `BAREME_TAILLES.md`), étages, bord d'eau ou de route obligatoire, périphérie.
- **Ce que le jeu fait réellement du bâtiment** : lire `rec.in` / `rec.out` (usines), `ext` et `rate` (extraction), `ret.sells`, `ret.cap`, `slots` (commerce), `jobs` (effectifs), `berths` / `cales` (nautisme), `live` (élevage). **L'image doit montrer les mêmes flux que l'économie** : une usine dont la recette consomme du fer et du charbon montre du minerai et du charbon à l'entrée ; un commerce de 8 rayons montre 8 rayons ; le nombre d'ouvriers visibles est cohérent avec `jobs` (un échantillon, pas la totalité).
- Existant : sprites du jeu actuel, assets verrouillés (`ASSETS_VERROUILLES.md`), versions précédentes ; **jamais régénérer un asset verrouillé** : nouveau nom `_v2`, `_v3`.
- Contrat technique à rappeler : projection du jeu (losange 2:1, pente 0,500, lumière haut-gauche, sol plat sans épaisseur), `contrat_jeu.json`, caméra `blender_iso_gabarit.py`.

### E1 Dossier de recherche réelle
Avant tout dessin, recherche web (requêtes génériques, **rien du projet envoyé**), sur le modèle de `RECHERCHE_LAITERIE.md` et `RECHERCHE_FERMES_REELLES.md`. Le dossier suit toujours le même plan :

1. **Ce qui était faux dans notre version actuelle** (tableau retour de Rémy / constat de l'audit / ce que montre la réalité), sur le modèle de la laiterie.
2. **Processus métier** : la suite des opérations de l'entrée de la matière première à la sortie du produit, avec les temps et les cadences utiles.
3. **Plan type** (schéma de zones, même rudimentaire) d'un site réel de ce type, avec l'ordre des zones.
4. **Dimensions en mètres** : bâtiment, travées, quais, allées, couloirs, hauteurs sous plafond, portes (tableau « équipement / nombre / dimensions réelles / source », comme au § 3 de la recherche laiterie).
5. **Flux de matière, de personnes, de véhicules** (qui va où, par quel chemin, séparations obligatoires : le camion de lait n'a pas le chemin des vaches ; le camion de porcs ne rentre pas dans l'élevage).
6. **Équipements** : liste fonctionnelle complète, avec ce qui est branché à quoi (tuyau, câble, convoyeur).
7. **Effectifs et métiers** : qui travaille là, combien par poste, avec quelles tenues et quels outils.
8. **Sécurité, hygiène, réglementation** : EPI, zones balisées, sas, extincteurs, issues, séparation propre/sale, distances de sécurité, signalétique.
9. **Ambiance et vieillissement** : bruits visuels (fumée, vapeur, poussière), salissures typiques, usure, saisonnalité.
10. **Ce qu'on garde et ce qu'on compresse** : le jeu dessine à 10 m par case (`contrat_jeu.json`), un site réel fait 1 à 20 ha. On garde les **objets à leur vraie taille** et le **vrai ordre des zones**, on réduit le **nombre** d'éléments. Annoncer le rapport de compression.

Règles de rigueur : sources listées avec URL ; **[LU]** seulement si la page ou le PDF a été ouvert et lu ; sinon **[RÉSUMÉ]** ; les chiffres de culture générale non sourcés restent **[À VÉRIFIER]**. Une recherche qui n'a lu aucune source en entier n'ouvre pas la porte P1. Licences : on s'inspire, on ne copie aucune image ; aucune marque, aucun logo dans le jeu.

### E2 Plan en mètres (source unique)
Un fichier `plan.json` (ou un `scenes_<type>.py` qui l'écrit) qui est **la seule source** pour l'extérieur, l'intérieur, les contrôleurs et la preuve de flux, comme `scenes_laiterie7.py`. Repère : u vers le bas-droite de l'écran, v vers le bas-gauche, en mètres ; parcelle = emprise x 10 m. Contenu : zones (polygones), bâtiments (emprise, hauteur d'égout et de faîtage), équipements (type, position, dimensions, orientation, hauteur d'installation z), voies, clôtures, portes, points de chargement, points de travail, couleurs et matières nommées. Aucun élément posé « à l'œil » dans un script de rendu : tout ce qui est dessiné est lu dans le plan.

Squelette de `plan.json` (les clés suivent ce qui existe dans `scenes_laiterie7.py`) :
```json
{ "type": "f2", "emprise_cases": [2, 1], "parcelle_m": [20, 10], "echelle": { "u_px_par_m": 13.3, "compression": "1 ligne de production sur 4 réelles" },
  "zones": [ {"id": "reception", "poly": [[0,0],[6,0],[6,10],[0,10]], "sol": "beton", "etat": "sale"} ],
  "equipements": [ {"id": "conv1", "type": "convoyeur", "pos": [6,4], "dim": [8,0.8,1.0], "yaw": 0, "raison": "porte la matiere de reception a la presse", "entree": "reception", "sortie": "presse1"} ],
  "flux": [ {"id": "matiere1", "mode": "matiere", "chemin": ["quai_in","reception","conv1","presse1","stock_out","quai_out"]} ],
  "portes": [ {"id": "p_quai_in", "zone": "reception", "face": "+v", "largeur": 3.0, "type": "porte_quai", "visible_ext": true, "visible_int": true} ],
  "acteurs": [ {"id": "a1", "perso": "ouvrier_usine", "verbe": "alimente la presse", "poste": "presse1", "pose": "machine"} ],
  "vehicules": [ {"id": "v1", "type": "camion_porteur", "cabines": 1, "point": "quai_in", "fonction": "livre la matiere premiere"} ] }
```

### E3 Plan de circulation et de flux, AVANT de dessiner
C'est l'étape qui a le plus manqué. **Trois réseaux au minimum**, tracés sur un schéma coté (comme `schema_circulation.png`) :
- **Matière** (produits, animaux, déchets, énergie, argent si pertinent) : entrée -> transformation -> stockage -> sortie ; pour chaque arête, le **moyen** (convoyeur, chariot, tuyau, camion, grue, à pied).
- **Personnes** (personnel, clients, visiteurs, livreurs) : parking / arrivée -> accueil ou sas -> poste -> pause -> sortie ; séparation propre/sale, public/privé.
- **Véhicules** (camions, chariots, engins, voitures) : route -> portail -> aire de manœuvre -> quai ou point de chargement -> sortie ; **un véhicule n'entre jamais là où il ne peut pas aller** (camion dans un bâtiment, dans un parc d'animaux, sur un ponton).

Règles de validité d'un flux :
1. **Chaque flux a un point d'entrée et un point de sortie visibles** (sur l'image extérieure : le portail, le quai, la route ; sur l'intérieure : la porte, le tapis, le couloir).
2. **Aucune impasse** : tout ce qui entre peut sortir (boucle fermée pour ce qui revient : vaches, chariots, clients, caddies).
3. **Aucun croisement dangereux sans raison** : matière propre et matière sale, aller et retour d'un même couloir, piétons et chariots (passage piéton marqué).
4. **Chaque arête a un moyen** visible (pas de flèche dans le vide).
5. **Largeurs en mètres** (couloir de vaches ≥ 2,5 m ; allée de chariot ≥ 3 m ; allée piétonne ≥ 1,2 m, [À VÉRIFIER] à l'étape E1) : mesurées sur la grille.
6. **Preuve par le code** : une grille de marche à 25 cm (comme `scenes_laiterie7.verifier_circulation()`), chaque point d'entrée relié à chaque point de sortie par au moins un chemin libre ; sortie « n/n chemins, 0 rupture » affichée sur le schéma. Pour chaque flux de matière, vérifier en plus la **capacité du moyen** (un tapis relie deux machines qui lui font face).
7. **Preuve projetée** : le script trace les chemins sur l'image finale (`preuve_flux`, flèches vertes ; rouge = rupture ; croix numérotées) et enregistre `flux_F9.jpg`.

### E4 Plan commun intérieur / extérieur
Un seul dossier alimente les deux vues. Table « dehors / dedans » dans le plan : pour chaque équipement, un identifiant unique, et deux colonnes `vu_ext`, `vu_int` ; une ligne `vu_int = non` doit porter la raison écrite (« tank dans la laiterie, seul le tuyau et la prise se voient dehors »). Mêmes emprise, même nombre de travées / rangées / halles / quais / silos / cheminées / tours, mêmes couleurs de murs et de toits, mêmes véhicules. L'intérieur est une **coupe isométrique assumée** (toit et murs avant retirés, soubassement 0,5 m) à la même projection ; il n'est jamais « plus petit » ni « autre ».

### E5 Échelle commune (règle F+10 généralisée)
Choisir **une seule échelle u (px par mètre)** par vue, la déclarer dans `echelle.json`, et fixer en mètres :
- humain adulte **1,75 m** (14 px à zoom 1 pour une silhouette de jeu ; 42,5 px @1x et 85 px @2x dans la bibliothèque `blender_humains.py`) ; enfant 1,20 m ; porte piéton 0,9 x 2,1 m ; étage 3,3 m (26,7 px).
- véhicules du jeu : voiture 4,5 x 1,8 m ; camion porteur **9 m** (une cabine, ~2,5 m de large) ; semi-remorque 16 m ; bus 12 m ; chariot élévateur 2,5 x 1,2 m ; palette EUR 1,2 x 0,8 m ; conteneur 20' = 6,06 x 2,44 x 2,59 m, 40' = 12,19 m ; tracteur 4,2 m [CHOIX / À VÉRIFIER].
- animaux : vache 2,4 x 1,45 m, porc 1,5 m, poule 0,4 m.
- Calcul : sur l'écran, une longueur L m le long d'un axe iso fait 0,894 · u · L px en horizontal ; une hauteur H m fait u · H px en vertical (voir F+10).
- Tolérance : tout objet entre **0,7 et 1,4 x** sa taille réelle ; humain/étage/porte cohérents (étage ≈ 1,9 x un adulte, critère AAA B2).
- **Compression** (E1 point 10) : on peut réduire le nombre d'éléments, jamais la taille d'un objet individuel pour « faire rentrer » ; si la parcelle ne contient pas le vrai plan, on garde le noyau fonctionnel (comme la laiterie : traite + laiterie + camion + silos + fosse + pré) et on dit ce qui est supprimé.

### E6 Acteurs et tâches (chaque humain a une raison d'être)
Tableau obligatoire, une ligne par humain (ou par groupe homogène) :

| id | métier (bibliothèque `PERSOS`) | verbe en 3 mots | poste (id du plan) | outil / objet | tenue et EPI | pose (bibliothèque `POSES`) | où il est vu (ext / int) |
|---|---|---|---|---|---|---|---|
| a1 | ouvrier_usine | alimente la presse | presse1 | carton de pièces | casque, gilet HV, chaussures de sécurité | machine | int |

Règles : **pas de verbe = pas d'humain** (règle F+4) ; jamais debout les bras ballants ni « posant » avec une caisse ; **au moins un humain actif par site** (critère AAA F2), 1 à 3 par case de site de production ; les acteurs d'un même métier ne sont jamais identiques côte à côte (variantes de tenue : `VARIANTES` de `humains_acteurs.py`) ; les humains **dehors** et **dedans** sont cohérents (le chauffeur dehors est au volant ou au quai, pas à l'intérieur ; le caissier n'est pas dehors) ; chaque humain est posé sur un **polygone de sol praticable** du plan (jamais sur une barrière, un linteau, un rail, un toit) ; ombre de contact ; échelle E5.

### E7 États : propre / sale / occupé / vide / plein / en travaux
Une image « morte » est uniformément propre, pleine et symétrique. Définir dans `etats.json`, par zone, **au moins deux états** et leur répartition :
- hygiène : propre (zone de produit fini, sas, laboratoire, caisse) / sale (réception, quai, zone de lavage, caniveau, aire des bennes) ;
- occupation : occupé (poste tenu, engin en cours de chargement) / vide (poste libre, quai libre, cellule louable) ;
- remplissage : plein / à moitié / vide (silo, cuve, rayon, rack, benne, conteneur, tas de minerai) ; **deux rayons identiques ne sont pas pleins au même niveau** ;
- usure : neuf / patiné (≥ 3 traces d'usage par bâtiment, critère AAA C2 : coulures, taches d'huile, rouille, mousse, traces de roues, poussière) ;
- avancement : état chantier en 3 phases pour chaque bâtiment (critère AAA F5) ;
- jour / nuit : calque d'émission livré à part (fenêtres, enseignes, lanternes, fours).
Deux exemplaires du même bâtiment diffèrent par au moins une trace et une teinte (aléa à la Anno).

### E8 Densités réalistes
Chaque densité vient de la recherche (E1), jamais du hasard ; elle est écrite dans le plan et comparée à l'image. Le critère : ni vide (grande dalle sans usage, G2 AAA), ni amas (sprites qui se chevauchent à plus de 35 %). Valeurs de départ, **toutes [À VÉRIFIER] à l'étape E1 de chaque famille** : atelier = 1 ouvrier pour 40 à 100 m² ; supermarché = 1 caisse pour ~250 m² de vente, allées de 1,8 à 2,5 m ; bureaux = 10 à 12 m² par poste, couloir ≥ 1,4 m ; parking = 25 m² par place (2,5 x 5 m) ; quai de chargement = une porte tous les 3,5 à 4 m ; rack de palettes = allée de 1,8 à 3,6 m selon le chariot ; conteneurs empilés sur 3 à 4 niveaux au terminal (6 au maximum) ; élevage : 1 vache par logette, 0,6 à 1 m² par porc, 6 à 9 poules par m².

### E9 Portes et accès (« on ne voit pas de portes »)
- Chaque zone fermée (bâtiment, parc, cour, sas, local technique, silo, cuve) a **au moins une porte, un portail, une trappe ou une rampe** nommée dans le plan, **visible** sur l'image : face tournée vers le bas-gauche (+v) ou le bas-droite (+u), jamais cachée par un toit ou le mur arrière.
- Type de porte selon l'usage : porte piéton (0,9 x 2,1 m), porte de service, porte sectionnelle de quai (2,4 à 3 m), rideau métallique, portail de cour (4 à 6 m, deux battants), portillon, sas, trappe de poule, grande porte de hangar, porte automatique de commerce, tourniquet, barrière levante, portail de port avec guérite.
- Une porte a toujours **un chemin qui y mène** (route, couloir, rampe, quai surélevé + escalier) et **un moyen de franchissement** à sa taille (un camion ne passe pas une porte piéton ; une vache ne passe pas une porte de 0,9 m).
- Intérieur : les portes du plan reparaissent à la même place sur la coupe (battant ouvert, jour dans l'ouverture, ou fermée avec poignée et seuil), **plus** les passages entre zones intérieures (couloirs, sas, ouvertures de cloison).
- Issues de secours et accès pompiers sur les grands bâtiments (une par 30 m de façade, [À VÉRIFIER]).

### E10 « Rien sans raison » : inventaire
Tableau final avant la porte P1, une ligne par type d'objet : `élément | nombre | position | soutien | fonction | action en cours | d'où il vient / où il va`. Interdits hérités : balles ou stocks sur un toit sans raison (F+1), poteaux jaunes, crochets, haubans répétés sans fonction, camion à deux cabines, silos de tailles croissantes, aire dure sans véhicule ni bac ni stock (« aucune aire de gravier vide »), accessoire orphelin, conteneur qui flotte, caisse sans palette ni sol d'appui. Au plus **10 %** d'éléments purement décoratifs (végétation, détails d'ambiance). Un élément qui apparaît dans l'image mais pas dans l'inventaire est un défaut.

### Porte P1 : revue de plan (aucune image)
Un relecteur indépendant lit `RECHERCHE.md`, `plan.json`, `flux.md`, `schema_flux.png`, `acteurs.json`, `etats.json`, `inventaire.md` et répond : *chaque flux est-il une boucle ou un chemin complet ? chaque porte est-elle visible ? chaque humain a-t-il un verbe ? la table dehors/dedans est-elle complète ? les chiffres de E5 et E8 viennent-ils de la recherche ?* Il **remesure** la preuve de flux de son côté (lance `verifier_flux`). Verdict dans `revue_plan.md`. Un plan refusé coûte une heure ; une image refusée coûte un rendu de 100 à 224 s par FLUX ou plusieurs minutes de Cycles et un tour d'audit.

### E11 Production Blender avec la projection exacte du jeu
- **Caméra** : `blender_iso_gabarit.py` (orthographique, rotation 60° / 0° / 45°, pente de dalle 0,500, 1 case = 10 m, ppc 396 = 3 x le jeu, 8,091 px par mètre vertical à l'échelle du jeu) ; soleil haut-gauche (propagation (0,80 ; 0,35 ; -0,70)), flanc gauche clair, flanc droit sombre, ombre vers le bas-droite ; sol plat **sans épaisseur** ; fond transparent ; `blender_iso_gabarit.py --rendre` vérifie la pente et le losange.
- **Matériaux** : ≥ 3 matières par bâtiment, PBR procédural en coordonnées monde (voir `blender_iso_commun.py`, `blender_guichets_lib.py`) ; lumière chaude (≈ 4 500 K) sur les faces éclairées, ciel froid (≈ 7 500 K) à l'ombre (D5).
- **Briques** : tout ce qui est récurrent vient de la **bibliothèque commune** (`PLAN_BATIMENTS_INTELLIGENTS.md`, § 4) : humains, véhicules, palettes, convoyeurs, rayonnages, mobilier, EPI, signalisation, clôtures. Un objet n'est jamais refait deux fois dans deux familles.
- **Sprites posés** : les êtres vivants et les véhicules sont des **sprites isolés propres posés ensuite** (comme laiterie et porcs) : jamais peints par un modèle d'image dans la scène. Chaque pose écrit une ligne dans `meta.json` : `kind`, position (u, v, z) en mètres, orientation, échelle, pose, polygone de sol utilisé, cabines (véhicules). C'est ce fichier qui rend automatisables les contrôles de lévitation, de chevauchement, de cabine et d'échelle.
- **Calques** : image principale + calque d'ombre séparé + calque d'émission (jour/nuit, critères D1, D4).
- **Dépôt du rendu** : `assets/phase2_hd_cloud/pilote/<type>_ext_vN.png` et `<type>_int_vN.png` (1280 x 800 ou la taille du gabarit intérieur existant), ancres `ancres.json`, mesures R1 à R15 (`verifier_regles.py`), planche avant/après.
- Un seul job lourd à la fois (LECONS 20). Aucune génération FLUX d'animaux, de véhicules ou d'humains.

### E12 Auto-contrôle du producteur (indicatif, ne valide rien)
Le producteur passe lui-même : (a) les contrôleurs du plan (`verifier_<type>.py` : flux, échelle, portes, inventaire, densité) ; (b) la checklist § 9 du protocole avec **flèches de flux** sur son image ; (c) les 3 tuiles critiques à 100 % (flux, portes, humains) ; (d) un diff de pixels avec la version précédente. Il joint ces preuves à la livraison mais **l'auditeur refait tout de son côté** (« jamais le test de l'auteur », LECONS 8).

### P2 / E13 Audit indépendant et boucle de correction
- Le vérificateur applique `PROTOCOLE_AUDIT.md` en entier : § 1 (lecture de CHAQUE tuile avec Read), § 3 (forme), § 7 (F+1 à F+10), § 8 (AAA), § 9 (bâtiments non agricoles, F+11 à F+14 et détecteurs). Inventaire des humains, véhicules, objets volumineux ; flèches de flux sur l'image (`flux_F9.jpg`) ; registre (§ 4) avec crop pour chaque défaut ; verdict (§ 5).
- Le producteur corrige **le défaut ET sa cause dans le plan** (sinon il revient) ; nouveau nom de fichier ; l'auditeur refait l'audit **complet** (pas seulement la zone corrigée).
- **Tour 1** : plan + 1ère image. **Tour 2** : corrections. **Tour 3** : dernières corrections. Si le tour 3 est refusé : **pause et question dans `QUESTIONS_POUR_REMY.md`** (LECONS 19), on ne boucle pas.
- Pour mesurer si la méthode marche : consigner dans le registre le **numéro de tour** de chaque défaut et son **étape d'origine** (E1 à E11). Un défaut de flux découvert au tour 2 prouve que la porte P1 a été mal passée.

### P3 Montrer à Rémy puis verrouiller
Images avant/après d'abord, texte court, en français simple (LECONS 1 à 3). Pas de choix créatif tranché à sa place : si deux solutions existent, on montre les deux. Verrouillage (`ASSETS_VERROUILLES.md`) seulement avec un verdict ACCEPTÉ de la version courante ET son accord. **Intégration au jeu : jamais sans son accord.**

---

## 4. F+1 à F+10 généralisées aux bâtiments non agricoles (résumé ; texte complet au § 9 du protocole)

| Règle | Énoncé agricole (§ 7) | Généralisation | Exemple de défaut non agricole |
|---|---|---|---|
| F+1 | rien sur un toit sans raison | aucun stock, véhicule, bac sur un toit ; seuls équipements techniques (cheminée, lanterneau, groupe froid, antenne, panneaux, paratonnerre) | palettes sur la toiture d'un entrepôt ; conteneur sur un hangar |
| F+2 | aucune lévitation | humain, véhicule, engin, marchandise, produit posé sur un sol plan avec ombre de contact ; jamais sur une rambarde, un convoyeur, un linteau, un câble | ouvrier debout sur une barrière de quai ; camion sur le trottoir ; caisse suspendue sans grue |
| F+3 | répartition plausible | personnes, véhicules, stocks répartis selon les postes et les voies, pas en grappes ni en confettis ; un poste = un opérateur | tous les clients devant une seule caisse ; camions alignés sans quai |
| F+4 | cohérence fonction / pose | machine branchée (tuyau, câble, tapis), opérateur en action (verbe en 3 mots) ; chaque équipement relié à ce qu'il sert | presse sans entrée de matière ; caissier sans client ni écran ; convoyeur qui ne relie rien |
| F+5 | nourriture, nettoyage, contraste propre/sale | **états** : produit en cours, matière à l'entrée, déchets à la sortie, nettoyage visible, contraste propre/sale ; un site uniformément propre et vide est refusé | usine sans matière première ni produit fini ; magasin aux rayons tous pleins au même niveau |
| F+6 | véhicules à leur fonction | chaque véhicule a la carrosserie de sa fonction, **une cabine**, est à son point de chargement, son équipement pointe vers la bonne cible | camion citerne devant un silo à grains ; camion à deux cabines ; benne à un quai de grande distribution |
| F+7 | densité réaliste | surfaces et effectifs conformes aux ordres de grandeur de la recherche (E8) | 40 ouvriers sur 100 m² ; parking de 3 places devant un hypermarché |
| F+8 | niveau AAA, vie | détails de vie (≥ 3 traces d'usage, ≥ 4 types d'objets de micro-récit), pas de symétrie, pas de motifs répétés | clones identiques côte à côte ; dalle plate sans trace |
| F+9 | circulation | **flux de matière, de personnes et de véhicules** : chemin entrée -> sortie démontré sur l'image ; aucune impasse ; portes visibles | produit fini qui ne sort nulle part ; quai sans voie d'accès ; zone fermée sans porte |
| F+10 | proportions intérieur/extérieur | même emprise, mêmes équipements, même échelle dedans et dehors ; chaque objet 0,7 à 1,4 x sa taille réelle | usine dont l'intérieur a 1 convoyeur et l'extérieur 3 halles |

Règles **nouvelles** pour les bâtiments non agricoles (F+11 à F+14), définies au § 9 du protocole : **F+11** chaîne de production lisible (3 maillons : entrée, cœur, sortie) ; **F+12** cohérence avec l'économie du jeu (ce qui est montré = recette, capacité, effectif) ; **F+13** sécurité et hygiène (EPI, balisage, séparation) ; **F+14** accès et signalétique (portes, quais, portails, panneaux fonctionnels, sans texte lisible ni marque).

---

## 5. Recettes par type de site (exemples d'application ; le détail chiffré est dans les briefs de famille)

Chaque recette donne : la chaîne en 3 maillons, les acteurs, les véhicules, les équipements incontournables, les pièges.

**Usine (f1 à f4, fonderie)**
- Chaîne : **entrées de matières premières** (quai de réception, silo, bac de minerai, cuve, palettes de composants ; ce que dit `rec.in`) -> **transformation** (ligne de production visible : convoyeur -> machine -> convoyeur, atelier, four, presse) -> **contrôle qualité** (poste blouse + écran, rebut) -> **stockage** (racks, palettes, cuve de produit fini) -> **expédition** (quai de chargement, camion à UNE cabine, collé à une porte de quai surélevée).
- Acteurs : opérateur de ligne (casque, gilet, chaussures de sécurité), cariste (chariot), contrôleur qualité (blouse), technicien de maintenance (outil), chef d'équipe (tablette), chauffeur au quai.
- Utilités : transformateur / armoire électrique, compresseur, cuve de carburant, cheminée, groupe froid, citerne de gaz ; extincteurs, issues, panneaux de sécurité.
- Pièges : chaîne sans entrée ni sortie, palettes flottantes, convoyeur qui ne se branche à rien, camion sans quai, cheminée sans fumée ni four, sol uniformément propre, pelouse saturée dedans et olive dehors (écart relevé dans `INVENTAIRE_INTERIEURS.md`).

**Commerce (petit marché, spécialisés, supermarché, hypermarché, méga-centre)**
- Chaîne : **livraison** (quai arrière, camion, palettes) -> **réserve** (racks, chambre froide) -> **rayons remplis** (gondoles de hauteurs réelles, têtes de gondole, frais, caisse centrale) -> **caisses** (n caisses = `cap` et `slots` du jeu, files, tapis) -> **sortie** (portiques, parking, chariots, ramassage des caddies).
- Acteurs : caissier, mise en rayon (chariot de palettes), boucher/poissonnier, vigile, clients (adultes, familles, enfants, retraités), livreur, agent de parking.
- Pièges : mosaïque criarde de rayons (relevée), rayons tous pleins au même niveau, aucun parking, façade (bleu/gris vitré) contredite par l'intérieur, enseigne qui masque la façade, aucun chariot, clients tous face à la caisse.

**Bureaux et banque (tour tech, tour de location, siège, R&D, banque, agence immobilière)**
- Chaîne : **accueil** (hall, comptoir, tourniquets) -> **circulation verticale** (ascenseurs, escalier, étages empilés visibles) -> **postes de travail** (open-space, salles de réunion vitrées, bureaux fermés) -> **sortie** (hall, parvis, parking, quai de livraison courrier).
- Acteurs : réceptionniste, employés assis devant écran (pas les bras ballants), réunion (3 à 6 personnes autour d'une table), cadre qui marche, agent de sécurité, livreur, nettoyage.
- Pièges : un seul étage plat recoloré pour toutes les tours, « poupées » pastel, banque moderne dedans / temple dehors, nombre d'étages différent dehors et dedans (la tour de location empile 2 à 3 étages mais en montre 25), mobilier cubique, aucune porte d'étage.

**Centrale (charbon, nucléaire, solaire, éolienne, réseau)**
- Chaîne : **combustible / ressource** (convoyeur de charbon, bac, soleil, vent, uranium) -> **chaudière / réacteur / champ** -> **turbine et alternateur** (salle des machines) -> **transformateur** -> **réseau** (pylônes, lignes, salle de contrôle) ; **refroidissement** (tours aéroréfrigérantes : leur nombre = dehors), **évacuation** (cheminée, filtre, cendres).
- Acteurs : opérateur en salle de contrôle (écran), technicien de ronde avec casque et protection auditive, électricien sur ligne (nacelle), agent de sécurité au portail.
- Pièges : nombre de tours ou de cheminées différent dehors et dedans (relevé), turbines en blocs sans rotor visible, aucun lien combustible -> chaudière, panneaux solaires bleu saturé, grille de panneaux régulière sans allées de maintenance ni onduleurs.

**Mine et carrière (fer, charbon, cuivre, or, etc. ; granulats, calcaire)**
- Chaîne : **front de taille** (gradins, trou de tir, pelle) -> **chargement** (pelle ou chargeuse -> camion benne) -> **transport** (piste de roulage, une voie à sens unique d'entrée et une de sortie) -> **concasseur / crible** -> **convoyeur** -> **stock** (tas par granulométrie) -> **expédition** (chargement camion ou wagon, pont-bascule).
- Acteurs : conducteur de pelle, conducteur de dumper, boutefeu, ouvrier de maintenance, géomètre, agent à la bascule (casque, gilet, lunettes, protections auditives).
- Pièges : « même dalle recolorée pour tous les métaux », fosse = ombre brune sans profondeur, pelleteuse minuscule sur dalle plate, hexagones de lithium, engins sans piste, convoyeur sans tas, poussière absente.

**Port, terminal, entrepôt, logistique**
- Chaîne : **navire à quai** (portique, grue) -> **parc à conteneurs** (piles de 3 à 4 hauts, allées de chariot cavalier) -> **portail / douane** (portique, guérite, barrière levante, pont-bascule) -> **route / voie ferrée** -> **camion** ; entrepôt : **réception** (quais, camion) -> **stockage** (racks, allées) -> **préparation** (convoyeur, zone de colisage) -> **expédition** (quais).
- Acteurs : grutier (cabine), docker avec casque et gilet, conducteur de chariot cavalier, agent de douane, signaleur au sol, cariste, préparateur de commandes.
- Pièges : lots d'asphalte vides, conteneurs de 6 px sans ombre, un portique pour un quai de trois, couleurs jouet, navire sans point d'amarrage, aucun accès routier au quai, camion devant le navire.

**Station-service, bornes de recharge** : chaîne **livraison de carburant** (camion-citerne sur trappe de dépotage) -> **cuves enterrées** -> **pompes** (îlots, auvent) -> **boutique et caisse** ; acteurs : pompiste ou caissier, client au volant, livreur ; pièges : « guichets » à la place des pompes, borne sans voiture branchée, accès à contresens.

**Équipements publics (hôpital, école, mairie, caserne, police)** : chaîne **accueil -> circulation -> soins / classes / bureaux -> sortie** avec **véhicule de service à son garage** (ambulance, camion de pompiers) ; acteurs : infirmier, médecin, enseignant, élèves, agent d'accueil ; pièges : pictogramme géant sur le toit, aucun accès pour véhicule d'urgence, cour de récréation vide.

**Habitat** : **rue -> porte d'immeuble -> escalier -> palier -> logement** ; jardin, boîtes aux lettres, poubelles, voitures garées, linge, volets ; pièges : maisons sur lots gris vides, un seul étage recoloré, aucun habitant visible.

**BTP, chantier** : **entrée de chantier** (portail, base-vie, panneau) -> **stock matériaux** (palettes, ferraille, tas de sable) -> **grue, bétonnière, engins** -> **ouvrage en cours** (état 1/3, 2/3, 3/3) ; acteurs : grutier, maçon, ferrailleur, conducteur d'engin, conducteur de travaux ; pièges : grue qui ne soulève rien, béton sans toupie, échafaudage flottant.

**Média, numérique, sport** : studio (plateau, régie vitrée, caméras, projecteurs, câbles) + mât ; data center (halles, baies en allées froides/chaudes, groupes froids, transformateurs, groupes électrogènes, salle de contrôle) ; stade (gradins, pelouse, vestiaires, entrées par tourniquets, billetterie, parvis) ; pièges : aucun lien entre extérieur et intérieur, terrain de basket au lieu du stade, une seule salle néon pour trois halles.

**Marina et chantier naval** : ponton -> bateau -> capitainerie -> carburant ; cale -> coque en construction -> portique de levage -> mise à l'eau ; acteurs : capitaine de port, plaisanciers, soudeur, grutier ; pièges : « guichets » à la place des pontons et de la cale (relevé : qualité 1), bateau sans eau, portique sans charge.

---

## 6. Organisation des fichiers (par type ou par famille)

```
tools/factory_ai/conception/<type_ou_famille>/
    fiche.md                 E0
    RECHERCHE.md             E1  (sources, LU/RÉSUMÉ, tableau « ce qui était faux »)
    plan.json                E2 + E4 + E5 + E8 + E9  (source unique)
    flux.md  schema_flux.png E3  (+ verifier_flux : sortie n/n chemins)
    acteurs.json etats.json  E6 E7
    inventaire.md            E10
    revue_plan.md            P1
    autocontrole.md          E12
tools/factory_ai/scenes_<type>.py       gabarit et plan (lu par le rendu et les contrôleurs)
tools/factory_ai/<type>_ext_chaine.py, <type>_int_chaine.py     production Blender
tools/factory_ai/verifier_<type>.py     contrôleurs (R1..R15 + règles de la famille)
assets/phase2_hd_cloud/pilote/<type>_ext_vN.png, <type>_int_vN.png, meta.json
assets/_apercus/audit/<type>_vN/        tuiles, defauts/, flux_F9.jpg, registre
```
Ce découpage reprend celui de la laiterie (`scenes_laiterie7.py`, `laiterie7_chaine.py`, `verifier_laiterie7.py`, `reaudit_laiterie_v7_v8.md`) ; la seule nouveauté est le dossier `conception/` qui regroupe les documents d'avant le dessin.

## 7. Pièges persistants (relevés sur la laiterie v8, à vérifier à chaque tour)

1. Un humain ou un animal posé sur un élément de structure (linteau, portique, rail, barrière) parce que le polygone de sol n'a pas exclu cet élément. **Remède** : le plan déclare les obstacles et les surfaces praticables, la pose refuse un point hors sol.
2. Amas de sprites fusionnés quand la densité de la recherche est dépassée. **Remède** : contrôle de recouvrement sur `meta.json` avant même le rendu ; on retire 20 % des sprites ou on compose des sprites séparés avec tri de profondeur.
3. Taches « dithering » et franges blanches aux bords (découpe). **Remède** : masque net, pas de palette 256 couleurs au rendu final, `asset_qa.py`.
4. Échelle animal / humain / bâtiment différente de l'extérieur (vaches x1,3 à x1,6 par rapport aux ouvriers). **Remède** : une seule échelle u (E5) lue par tous les scripts de pose.
5. Retouche qui casse ailleurs : diff de pixels avec la version précédente + audit complet (LECONS 9).
6. Recherche incomplète : une zone « cachée par le toit » n'est pas une excuse (F+9) ; si le chemin n'est pas démontrable sur l'image, c'est un défaut.

## 8. Ce que cette méthode ne fait pas

- Elle ne décide pas du style (maquette contre réalisme, saturation, palette) : ce sont des choix de Rémy, montrés avant/après.
- Elle n'intègre rien au jeu, ne touche pas aux assets verrouillés, ne pousse rien (LECONS 2, 3, 16).
- Elle ne remplace pas la lecture de chaque tuile : un détecteur muet ne prouve rien (PROTOCOLE § 2).
- Les nombres qu'elle cite sans source sont des ordres de grandeur ; la valeur qui compte est celle écrite dans le `RECHERCHE.md` de la famille avec sa source.

## 9. Check-list de lancement d'un bâtiment (à copier dans la fiche)

- [ ] E0 : lu `TYPES[...]`, `rec`/`ext`/`ret`/`jobs`, `BAREME_TAILLES`, assets verrouillés
- [ ] E1 : ≥ 6 sources, ≥ 3 lues en entier, tableau « ce qui était faux », dimensions en mètres, effectifs, sécurité
- [ ] E2 : `plan.json` complet, repère (u, v), sol, hauteurs
- [ ] E3 : 3 réseaux tracés, `verifier_flux` = n/n chemins, 0 impasse, schéma coté
- [ ] E4 : table dehors/dedans complète, mêmes identifiants
- [ ] E5 : une échelle u, tailles de référence, compression annoncée
- [ ] E6 : chaque humain a un verbe, un poste, un outil, une tenue, un sol praticable
- [ ] E7 : ≥ 1 contraste propre/sale, plein/vide par zone ; 2 variantes d'exemplaires
- [ ] E8 : densités dans les fourchettes de la recherche
- [ ] E9 : chaque zone fermée a une porte visible, dehors et dedans
- [ ] E10 : inventaire sans orphelin, décoratifs ≤ 10 %
- [ ] P1 : revue de plan par un autre agent, verdict PLAN ACCEPTÉ
- [ ] E11 : projection du jeu vérifiée (R1 à R15), sprites posés avec `meta.json`, calques ombre et émission
- [ ] E12 : auto-contrôle et flèches de flux joints
- [ ] P2 : audit indépendant complet (tuile par tuile), registre, verdict
- [ ] E13 : ≤ 3 tours ; sinon question à Rémy
- [ ] P3 : avant/après montré à Rémy ; rien dans le jeu sans son accord
