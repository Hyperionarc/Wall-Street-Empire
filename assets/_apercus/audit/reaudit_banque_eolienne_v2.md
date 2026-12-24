# Audit independant : banque_v2 et eolienne_v2 (commit 08da522)

Aucune correction, aucun push. Preuves : `reaudit_banque_eolienne_v2/` (sprites sur gris 226, crops du sprite `banque_haut_x2.jpg`, `banque_bas_x1_5.jpg`, `eol_moyeu_x3.jpg`, comparatifs avant/apres des captures du jeu `cmp_*`). Etiquettes : [MESURE] / [OEIL].

## VERDICTS
| Sprite | Verdict |
|---|---|
| **eolienne_v2** | **LIVRABLE** (0 critique, 0 majeur, 3 mineurs) |
| **banque_v2** | **LIVRABLE** (0 critique, 0 majeur, 4 mineurs) |

## Eolienne : exactement 3 pales
- [MESURE] histogramme angulaire autour du moyeu, rayon 150-380 px, nacelle et mat exclus : **3 amas seulement**, centres ≈ 80, 185 et 295 degres de projection, 0 pixel dans les 33 autres secteurs de 10 degres. Aucune 4e pale, aucun morceau de pale (`eol_moyeu_x3.jpg` : moyeu, 3 racines de pale, nacelle, anemometre ; aucun artefact).
- [OEIL] jeu, zoom normal et maximal, 2 eoliennes : 3 pales dans les deux cas. Mat conique en 3 troncons, nacelle, plateforme avec local technique, ombre portee propre.
- [MESURE] iso : pente du losange de dalle gauche 0,500 / droite -0,499 ; largeur de dalle 791 px pour un ppc de 792 ; centre x 442 pour centre d'image 444 ; image non coupee (marge >= 47 px).
- Mineurs : a taille de jeu normale les pales font 3-5 px et se lisent moins bien que les pales epaisses de l'ancienne (la silhouette est plus realiste mais plus fragile sur route grise) ; la dalle beige de 1 case touche la route a droite (aspect de « plaque » pas integre au terrain) ; le mat de la 1re eolienne est partiellement cache par le pylone dans la capture (placement, pas sprite).

## Banque : neoclassique, pas un plateau grec
- [OEIL] portique de 6-7 colonnes ioniques, fronton sculpte, rotonde a dome vert-de-gris et lanterne, deux pavillons d'angle a toits d'ardoise, ailes a balustrade et cheminees, escaliers, grille en fonte, lampadaires, jardinets. C'est bien un batiment type Banque de France / Bank of England, plus du tout un temple vide ; aucune ressemblance avec l'ancien (4 colonnes sur socle).
- [MESURE] iso : pente gauche 0,500, droite -0,498 (l'ancienne banque : 0,62 / -0,68, donc pas isometrique) ; dalle 795 px pour ppc 792 ; centre 445 contre 444 : l'ancrage est exact.
- [OEIL] jeu, zoom normal : empreinte egale a l'ancienne (≈ 87 px de losange), echelle coherente avec le petit marche et la tour « tech » (la tour est plus haute, le petit marche plus large) ; le dome et le fronton se lisent encore a 1 x 1. Zoom maximal : detail net (pierre, fenetres, balustres), aucun flou.
- Mineurs : (1) **drapeau rouge sur blanc** = bicolore proche de Monaco/Indonesie (« aucune marque ni drapeau reel » : changer de teintes ou retirer) ; (2) cheminee de droite qui flotte a la limite du toit, base sans parapet ni mur dessous (`banque_haut_x2.jpg`) ; (3) trois disques jaunes plats aux angles du fronton (acroteres) qui lisent comme des taches ; (4) le batiment occupe ≈ 65 % du losange (jardin + grille), donc moins massif que l'ancienne a taille jeu, ce que Remy pourrait ressentir comme une perte de presence.
- Aucun texte ni logo.

## Comparaison avec l'« avant » (reponse a Remy : l'avant etait-il meilleur ?)
Pente : v2 meilleure (0,500 exacte contre 0,62-0,68 pour la banque, eolienne ancienne irreguliere). Ancrage : v2 meilleure. Lisibilite a 1 x 1 : banque v2 aussi lisible, eolienne v2 un peu moins massive. Realisme et detail : nettement superieurs. Rien ne justifie de revenir a l'ancien.
