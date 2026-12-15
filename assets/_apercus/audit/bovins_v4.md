# Audit bovins v4 (ext v4 / int v4), commit producteur 3b1322e

Auditeur indépendant. Tout est lu à 100 % (tuiles 512 px, 3x3, x2) sur composite gris. Étiquettes : [MESURE] = script/nombre, [OEIL] = lecture visuelle.

## Verdicts
- **ferme_bovins_ext_v4 : LIVRABLE avec réserves** (0 critique, 0 majeur, 7 mineurs).
- **ferme_bovins_int_v4 : À CORRIGER** (0 critique, 2 majeurs : N1 résiduel, N3 résiduel ; 5 mineurs).

## Diffs vs v3 [MESURE]
Le pourcentage dépend du seuil (somme |dRGBA|) : 12 / 24 / 48.
| image | brut | seuil 12 | seuil 24 | seuil 48 | bbox |
|---|---|---|---|---|---|
| ext | 15,19 % | 8,75 % | 7,95 % | 6,76 % | (80,126)-(981,557) |
| int | 9,36 % | 7,90 % | 7,28 % | 6,21 % | (265,234)-(1118,608) |
Les 7,7 % et 7,0 % annoncés correspondent à un seuil ~24 à 48 ; le brut est le double côté ext. Int : 0 pixel modifié hors bbox (murs et cuves intacts à ±0 ; la zone cuves x<340 n'est touchée que sur 3 004 px entre x=266 et 339 = bord du carrousel). Ext : changements étalés (couloirs, pâture, camion, tracteur/balles, cour) : plus large que « vaches + couloirs ».

## Vérification des 7 majeurs v3
| id | v3 | v4 | état |
|---|---|---|---|
| E1 couloirs | 4 couloirs non identiques | 3 couloirs bâchés, même modèle [MESURE détecteur copie 1 groupe 1447 votes = les couloirs, copie pixel assumée] | CORRIGÉ |
| E2 prise de lait / tuyau | aucun, ouvrier chevauche la cuve | ouvrier retiré, flexible noir court sur le haut arrière de la cuve, embout vers la fenêtre ; pas de prise lisible (pas de raccord mural) | PARTIEL, mineur (flexible court admis par le producteur) |
| E3 vaches chevauchées | paires superposées | ~32 vaches, 2 robes, étalées, 0 chevauchement net [OEIL] | CORRIGÉ |
| N1 rangées face à face + foin | rang loin tête au mur, pas de foin | foin ajouté (paille dans les bacs du mur au rang loin, bande de foin au rail pour le rang proche) MAIS les deux rangées regardent toujours dans la même direction (haut-gauche) : rang loin face au mur, rang proche face à l'allée. Pas face à face | NON CORRIGÉ sur le fond, majeur |
| N2 chevauchements | paires superposées rang proche | rang proche espacé ; 1 paire qui se touche (~(740-800,660-720) dans crop n2, soit environ (840-900,430-470) image) ; rang loin tête sur croupe du voisin mais séparés | CORRIGÉ, 1 mineur |
| N3 carrousel | vaches à 45°, griffes flottantes | 8 vaches droites (4 vues de dos, tête vers rail, 4 de face), radial plausible, petits faisceaux bleus avec manchon aux pis des 4 vaches de dos. RESTE : 5 grandes barres bleues (≈ (320-335,385-440), (435-460,370-400), (445-465,440-470) environ) posées sur la plate-forme, rattachées à rien, héritées de v3 ; vaches de face sans griffe | PARTIEL, majeur (barres flottantes) |
| N4 ouvrier d'allée | jambes déformées | ouvrier debout, jambes correctes, tablette | CORRIGÉ |

## Défauts v4
### Intérieur
- **I-M1 (majeur)** rangées pas face à face (N1, voir ci-dessus). Reco : retourner le rang loin (tête vers l'allée) ou assumer une disposition « tête au mur / tête à l'allée » et le dire ; Rémy a demandé face à face. Crop `bovins_v4_int/defauts/n1_rang_loin_v3_haut_v4_bas.jpg` (haut v3, bas v4).
- **I-M2 (majeur)** barres bleues flottantes sur le carrousel (reliquat des griffes v3), crop `n3_carrousel_...` (haut v3, bas v4). Reco : les effacer, ou les relier aux pis.
- I-m1 : vaches de face du carrousel sans griffe (admis).
- I-m2 : une paire de vaches qui se touche au rang proche (admis).
- I-m3 : barrière du fond grise (maillage) avec cadre vert, pas d'unité avec la barrière verte du rang proche (admis).
- I-m4 : 2 panneaux gris posés au sol près de la sortie du carrousel (≈(365-395,500-540) et (460-495,408-445)), sans fonction lisible.
- I-m5 : effectif ~46 vaches (v3 ~60) : F1 assoupli, acceptable ; E/W du carrousel occupé par ouvriers seulement (2 ouvriers actifs + 1 cuves + 1 allée = 4 humains : OK). Cuves : 3, aucun indice de remplissage (non demandé en v4, à noter). Murs/cuves : identiques à v3 (diff 0), F9 non dégradé.
### Extérieur
- E-m1 : vaches debout sur l'abreuvoir (2 chevauchent le rebord, sabots dans l'eau), déjà en v3. Crop `x4_vaches_haut_...`.
- E-m2 : vache collée à l'ouvrier en bas à gauche de la pâture (≈(110-135,640-700) crop x5) : contact, pas de fusion.
- E-m3 : niches à veaux : 5 sprites identiques et flous (crop `x7_niches`), admis.
- E-m4 : tas de bûches/balles brun foncé ambigu sous la remorque du tracteur, nouveau (≈(255-290,355-395), crop `x3_tas_tracteur`).
- E-m5 : franges pointillées sur clôture et herbe, fragments d'herbe derrière le hangar (55-135,262-345) toujours présents.
- E-m6 : E2 partiel (voir tableau).
- E-m7 : vache brune au bord de l'abreuvoir du haut (≈(470-490,180-190)) : en équilibre sur le rebord.
Pas de tête manquante ni de fusion détectée sur les 32 vaches ext ni les 46 int [OEIL] ; ombres cohérentes ; échelle cohérente (vache ext ~35 px, int ~60 px).

## Assouplissements juges par moi
- F1 (vaches posées 30 à 40) : accepté, v4 est plus lisible avec moins de vaches.
- F9 (silos/murs) : accepté, rien n'a changé côté murs/cuves.
- I3/I5 (débord sprite / centre losange) : accepté pour les vaches du carrousel (alignées N/S sur le plateau). Mais l'assouplissement ne couvre pas I-M1 et I-M2.

## Contrôle de mes outils
Détecteur copies ext : 1 groupe (couloirs). Int : 0. Fichiers : `bovins_v4_ext/`, `bovins_v4_int/` (composite gris, rapport modèle, détecteurs.json, defauts/).
