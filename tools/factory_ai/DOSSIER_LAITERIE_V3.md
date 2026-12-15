# Dossier de conception : laiterie v3 (bovins)

Produit par `dossier_laiterie3.py` à partir de `scenes_laiterie3.py` (extérieur) et `scenes_laiterie3_int.py` (intérieur). Recherche : `RECHERCHE_LAITERIE.md`. Références de Rémy : `references_remy/`.
Plan : 60 x 60 m = 6 x 6 cases de 10 m. u va vers le bas-droite de l'écran, v vers le bas-gauche. Projection du jeu : losange 2:1 de 960 px de large dans une image de 1024 x 640 px, pente 0,5 (arêtes de 26,57°), sol plat sans épaisseur.

## 1. Ce que Rémy a demandé (v2 -> v3) et la réponse du dossier

| Défaut de la v2 | Réponse v3 |
|---|---|
| Artefacts nombreux | Aucun animal, véhicule ni humain dans la peinture FLUX : tous posés ensuite en sprites isolés propres ; audit par tuiles à 100 % (PROTOCOLE_AUDIT.md). |
| Auges / mangeoires pas finies | 3 abreuvoirs complets (bac, eau, tuyau + flotteur) et 3 râteliers à balle ronde dans le pré ; dedans : 2 auges à foin avec foin visible derrière 2 barrières vertes. |
| Vaches « mortes », couchées à plat | Pose couchée interdite (sprite « tête au sol » écarté) : vaches debout ou broutant seulement. |
| Citerne à lait seule au sol | Aucune citerne dehors : le tank est dans la laiterie (bâtiment), le camion se branche sur la prise du mur. |
| Salle de traite ronde à toit conique (« yourte ») | Salle de traite = bâtiment rectangulaire à toit 2 pans collé à la stabulation (L) ; le carrousel n'existe qu'à l'intérieur. |
| Pas une vraie laiterie, vue de dessus, qui ait du sens | Plan issu de la recherche (flux : herbe/ensilage -> table d'alimentation ; vaches -> attente -> traite -> pré ; lait -> prise -> camion ; lisier -> fosse loin de la route). |

## 2. Références de Rémy reprises (`references_remy/`)

| Référence | Ce qui est repris | Où |
|---|---|---|
| 1 : stabulation (aire d'alimentation) | bâtiment TRÈS long, couloir d'alimentation central en terre, barrières vertes (cornadis), vaches alignées tête à l'auge de chaque côté, charpente métallique | intérieur : 2 rangées face à face de 22 vaches, barrières vertes à barreaux, auges à foin ; extérieur : stabulation 34 x 14 m |
| 2 : salle de traite rotative | carrousel dans un grand bâtiment à toit de charpente, ~20 vaches la tête vers l'extérieur, garde-corps, bras bleus, sol clair | intérieur : carrousel de 18 postes, bras bleus, garde-corps inox, fosse centrale, griffes branchées sous le pis ; extérieur : bâtiment à toit 2 pans (jamais un cône) |
| 3 : vue aérienne d'une vraie laiterie | grand bâtiment gris + petit bâtiment de traite en L, cour d'herbe, 3 silos couloirs bâchés parallèles avec tracteur, niches blanches alignées, hangar, route | extérieur : L stabulation + traite, pré au centre, 3 silos identiques + tracteur et remorque, 6 niches, hangar, route |

## 3. Plan 6 x 6 case par case (extérieur)

Colonnes = u (0 à 60 m, vers le bas-droite), lignes = v (0 à 60 m, vers le bas-gauche). Un objet est cité dans une case s'il en couvre au moins 10 % (10 m²).

| v \ u | u 0-10 | u 10-20 | u 20-30 | u 30-40 | u 40-50 | u 50-60 |
|---|---|---|---|---|---|---|
| v 0-10 | Pré clos (herbe, vaches debout / broutant)<br>3 abreuvoirs (1) | Pré clos (herbe, vaches debout / broutant) | Pré clos (herbe, vaches debout / broutant)<br>3 râteliers à balle ronde (1) | Pré clos (herbe, vaches debout / broutant) | Pré clos (herbe, vaches debout / broutant)<br>3 abreuvoirs (1)<br>3 râteliers à balle ronde (1) | Pré clos (herbe, vaches debout / broutant) |
| v 10-20 | 3 silos couloirs identiques (bâche)<br>Pré clos (herbe, vaches debout / broutant) | 3 silos couloirs identiques (bâche)<br>Pré clos (herbe, vaches debout / broutant) | Pré clos (herbe, vaches debout / broutant)<br>3 abreuvoirs (1) | Pré clos (herbe, vaches debout / broutant) | Stabulation (toit gris, murs crème)<br>Pré clos (herbe, vaches debout / broutant) | Stabulation (toit gris, murs crème) |
| v 20-30 | 3 silos couloirs identiques (bâche) | 3 silos couloirs identiques (bâche)<br>Pré clos (herbe, vaches debout / broutant) | Pré clos (herbe, vaches debout / broutant) | Pré clos (herbe, vaches debout / broutant)<br>Parc d'attente béton clôturé<br>3 râteliers à balle ronde (1) | Stabulation (toit gris, murs crème)<br>Pré clos (herbe, vaches debout / broutant) | Stabulation (toit gris, murs crème) |
| v 30-40 | 3 silos couloirs identiques (bâche) | 3 silos couloirs identiques (bâche) | Salle de traite rotative DANS son bâtiment (toit 2 pans)<br>Laiterie blanche (tank, prise de transfert) | Salle de traite rotative DANS son bâtiment (toit 2 pans)<br>Parc d'attente béton clôturé<br>Ouvriers (3) (1) | Stabulation (toit gris, murs crème)<br>Salle de traite rotative DANS son bâtiment (toit 2 pans) | Stabulation (toit gris, murs crème) |
| v 40-50 | Tracteur + remorque à balles | Ouvriers (3) (1) | Salle de traite rotative DANS son bâtiment (toit 2 pans)<br>Laiterie blanche (tank, prise de transfert)<br>Aire de collecte béton + camion-citerne<br>Ouvriers (3) (1) | Salle de traite rotative DANS son bâtiment (toit 2 pans)<br>Aire de collecte béton + camion-citerne | Stabulation (toit gris, murs crème)<br>Salle de traite rotative DANS son bâtiment (toit 2 pans) | Stabulation (toit gris, murs crème) |
| v 50-60 | Route d'accès (asphalte)<br>Hangar à matériel | Route d'accès (asphalte)<br>Hangar à matériel | Aire de collecte béton + camion-citerne<br>Route d'accès (asphalte) | Aire de collecte béton + camion-citerne<br>Route d'accès (asphalte) | Route d'accès (asphalte)<br>Fosse à lisier clôturée | Route d'accès (asphalte)<br>Fosse à lisier clôturée |

## 4. Coordonnées exactes (mètres)

| Élément | Position / taille | Remarque |
|---|---|---|
| Stabulation | u 42.0-56.0, v 12.0-46.0 ; égout 4.5 m, faîtage 7.4 m ; axe v | 2 portes seulement (grande porte centrale + porte piéton) sur le pignon côté cour |
| Bâtiment de traite | u 28.0-42.0, v 34.0-46.0 ; égout 4.0 m, faîtage 6.3 m ; axe u | même toit et murs que la stabulation ; forme un L ; porte de sortie des vaches + bandeau vitré |
| Laiterie | u 21.0-28.0, v 36.0-46.0 ; égout 3.4 m, faîtage 4.2 m | blanche ; prise de transfert du lait à (23.6, 46.0, 1.1) ; cheminée inox |
| Aire de collecte | [(19.0, 46.0), (36.0, 46.0), (36.0, 54.8), (19.0, 54.8)] | béton ; camion-citerne (UNE cabine) l'arrière collé à la prise, cabine vers +u |
| Route | v 56-60, toute la largeur | asphalte, ligne d'axe pointillée |
| Silos couloirs | 3 identiques : largeur 5.4 m, murs 2.4 m, ensilage 3.0 m, u0 1.0, v 15.5-35.5 | bâche sombre, face d'attaque jaune vers +v |
| Tracteur + remorque | (17.0, 45.5) et (17.0, 40.0), cap +v | attelés devant les silos (gravier) |
| Pré clos | [(0, 0), (56, 0), (56, 11), (42, 11), (42, 28), (17.5, 28), (17.5, 14), (0, 14)] | 30 % du losange ; chemin de vaches vers le parc d'attente |
| Abreuvoirs | [(26.0, 19.5), (9.0, 7.0), (48.0, 5.0)] | bac béton, eau bleue, tuyau + flotteur |
| Râteliers | [(34.0, 22.0), (22.0, 9.5), (40.0, 6.0)] | balle ronde dans un anneau galvanisé |

## 5. Équipements : dehors / dedans (cohérence)

| Équipement | Dehors | Dedans |
|---|---|---|
| Stabulation à logettes TRÈS longue (34 x 14 m), toit gris à 2 pans, murs clairs, faîtage ouvert, 2 portes seulement sur le pignon | oui | oui |
| Couloir d'alimentation central en terre/fourrage, barrières (cornadis) VERTES, vaches alignées tête dans l'auge de chaque côté | - | oui |
| Logettes + couloirs raclés | - | oui |
| Bâtiment de traite perpendiculaire (L avec la stabulation), même toit gris : la salle de traite rotative est À L'INTÉRIEUR (jamais un cône) | oui | oui |
| Salle de traite rotative : carrousel circulaire, ≥ 20 vaches la tête vers l'extérieur, garde-corps, bras de traite BLEUS, sol clair, ouvrier au centre | - | oui |
| Laiterie attenante (local blanc) : tank à lait inox relié à la salle de traite par un tuyau | oui | oui |
| Aire de collecte en béton + prise de transfert sur le mur de la laiterie + camion-citerne (une cabine) collé au mur | oui | - |
| Aire d'attente clôturée (béton) devant le bâtiment de traite, accès au pré | oui | - |
| 3 silos couloirs en béton, parallèles et IDENTIQUES, ouverts vers la cour + tracteur et remorque devant | oui | - |
| Pyramide de balles rondes (5 + 4 + 3, 3 de haut au plus) | oui | - |
| Fosse à lisier clôturée, tuyau depuis le pignon de la stabulation | oui | - |
| Rangée de 6 niches à veaux blanches | oui | - |
| Hangar à matériel | oui | - |
| Route d'accès (asphalte, ligne d'axe) le long du bord ; chemin vers l'aire de collecte | oui | - |
| Pré clos (herbe) : 3 abreuvoirs complets (bac + tuyau d'eau), 3 râteliers à balle ronde, 30 à 40 vaches debout ou en train de brouter | oui | - |
| Ouvriers (≥ 2) : au camion, au tracteur, à l'aire d'attente | oui | - |

## 6. Règles vérifiables (verifier_laiterie3.py)

Statut : **VÉRIFIÉE** = mesurée sur l'image, les sprites posés ou le gabarit ; **HYPOTHÈSE** = heuristique, contrôle à l'oeil obligatoire (PROTOCOLE_AUDIT.md).

| Code | Règle | Seuil | Statut |
|---|---|---|---|
| R1-R15 | géométrie du jeu : pente 2:1, largeur 960 px, sol plat sans épaisseur, centrage, silhouette = gabarit (IoU >= 0,9), lumière haut-gauche, losange plein | voir verifier_regles.py | VÉRIFIÉE |
| F1 | vaches posées | 30 à 40 | VÉRIFIÉE |
| F2 | vaches debout / broutant ; couchées = 0 | >= 80 % ; 0 | VÉRIFIÉE |
| F3 | aucune vache fusionnée ou cachée à plus de 25 % | 0 | VÉRIFIÉE |
| F4 | aucune vache sur un bâtiment, un abreuvoir, un râtelier, une clôture, hors du pré | 0 | VÉRIFIÉE |
| F5 | aucun animal peint par FLUX (taches non herbeuses dans le pré) | 0 | VÉRIFIÉE |
| F6 | aucune citerne seule au sol | 0 | VÉRIFIÉE (gabarit) |
| F7 | aucun toit conique ni bâtiment rond | 0 | VÉRIFIÉE sur le gabarit ; HYPOTHÈSE sur l'image |
| F8 | abreuvoirs complets et râteliers détectés | >= 3 + >= 3 | VÉRIFIÉE (couleur) ; HYPOTHÈSE (achèvement) |
| F9 | 3 silos identiques | DeltaE <= 9 | VÉRIFIÉE |
| F10 | camion-citerne unique, une cabine, collé à la prise (<= 2 m) sur l'aire | <= 2 m | VÉRIFIÉE |
| F11 | tracteur attelé à la remorque | jeu <= 0,8 m | VÉRIFIÉE |
| F12 | ouvriers posés dehors | >= 2 | VÉRIFIÉE |
| F13 | route d'asphalte au bord | >= 70 % | VÉRIFIÉE |
| F14 | pas de grand vide : plus grand disque d'herbe libre | <= 8 m | VÉRIFIÉE |
| F15 | couleur de l'herbe = sol du jeu | DeltaE <= 6 | VÉRIFIÉE |
| F16 | aucun texte / logo (OCR) | 0 | VÉRIFIÉE |
| F17 | pré = 20 à 40 % du losange | 20..40 % | VÉRIFIÉE |
| I1-I14 | intérieur : voir verifier_laiterie3.py (carrousel, 2 rangées face à face avec foin, >= 40 vaches debout, >= 3 humains, tank + jauge, couleurs des murs = extérieur, aucune fusion) | voir tableau | VÉRIFIÉE / HYPOTHÈSE |

## 7. Intérieur (coupe isométrique assumée)

- Même repère (u, v) et mêmes murs que l'extérieur ; toit et murs avant retirés (soubassement 0,5 m), murs arrière pleine hauteur ; fiche 1280 x 800, fond transparent.
- Stabulation : couloir d'alimentation central en terre (u 46.8-51.2), 2 barrières vertes à barreaux, 2 auges à foin (((46.8, 47.8), (50.2, 51.2))), 2 rangées de 22 vaches face à face (la tête à la barrière), logettes vides derrière (aucune vache couchée), 2 abreuvoirs.
- Salle de traite : carrousel dans le bâtiment de traite, centre (34.0, 40.0), rayon 5.2 m, 16 postes (2 vides à l'entrée), fosse du trayeur au centre, anneau de lait inox, bras bleus, garde-corps ; vaches tête vers l'extérieur, griffes bleues branchées sous le pis.
- Laiterie : 2 tanks à lait inox horizontaux (axes u (22.9, 26.0)) avec jauge de niveau, tuyaux de lait depuis le carrousel, sortie vers la prise du mur extérieur.
- Humains (sprites propres) : 1 trayeur qui pose une griffe, 1 qui contrôle sur tablette (dans la fosse), 1 à la jauge du tank, 1 qui marche dans la stabulation.
- FLUX ne peint que le lieu VIDE ; vaches et humains sont des sprites posés : aucune fusion possible.
