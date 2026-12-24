# Re-audit independant laiterie INT v11 (1440x720 + @2x) / EXT v9 (1024x640 + @2x), commit a315027

[MESURE] = script ou lecture du code source de la scene ; [OEIL] = lecture des PNG a 100-400 % sur gris ; preuves JPEG dans `reaudit_laiterie_v11_v9/`. Test de circulation : mon `controle_independant_v2.py` (4-connexite, erosion 0,3 m, aller + retour des 76 logettes).

## Verdict par image
| Image | Verdict | Raison |
|---|---|---|
| ferme_bovins_int_v11 (1x et @2x) | **A CORRIGER** | 1 majeur : la table de foin est du MAUVAIS COTE des cornadis (voir 1) ; 4 mineurs |
| ferme_bovins_ext_v9 (1x et @2x) | **LIVRABLE** | plaque noire du couloir corrigee (pixels lum < 35 : 2 649 -> 1 254 sur la cour ; plus de bloc noir pres de la porte), vaches de poses variees, citerne a UNE cabine |
| flux_interieur_v11.jpg / flux_exterieur_v9.jpg | LIVRABLES | fleches coherentes avec le plan (recul -> allee -> couloir -> carrousel -> retour) |

## Retours de Remy un par un (INT v11)
1. **Couloirs vides, circulation lisible : OUI.** Entrees, goulot, sortie, retour : aucun equipement, 1 a 3 vaches en marche, jamais a l'arret ; chevrons blancs ; les 2 postes humains (entree, tri) sont sur l'ilot, pas dans le passage. Mon test : 76/76 aller + retour sans obstacle humain.
2. **Vaches HD vivantes : OUI mais statiques en image fixe.** Sprites vaches_v1 nets (@2x), 12 robes, poses : 38 % mange, 21 % couchee, 16 % rumine, 25 % logettes vides, 4 reculent, 4 boivent, 6 marchent, 12 au carrousel branchees ; pas de doublon de robe voisin, pas de vache coupee ni flottante vue. (Les defauts d'animation de vaches_v1 ne se voient pas ici.)
3. **FOIN : NON, majeur [MESURE + OEIL].** Dans `blender_laiterie_int_v11.py` (l.176-196) `sg = -dec` met la table du mauvais cote : les 4 tables (1,0-1,25 m de large, 0,5-0,7 m de haut) tombent dans les bandes R1, R2, R3, R4 (calcul sur `BU` : cornadis u 23,3 -> bande R1, 31,5 -> R2, 35,3 -> R3, 43,5 -> R4) au lieu de F1, F2, F3. A 400 % les vaches ont les pieds SUR le foin (plateau olive) et les allees d'affouragement F1/F2/F3 sont du beton nu : la melangeuse roule sur du gris, l'ouvrier de F3 pousse du vide. Les « bandes olive a peine lisibles » du producteur sont ce plateau cote vache, pas la table. Correction : inverser `sg` (c + dec * w).
4. **Allee arriere, caniveau, racleur : OUI.** Caniveau a grille sombre central franchissable, racleur jaune gare en niche au nord de A1/A2 (hors flux), ouvrier au jet (sol mouille) et ouvrier a la raclette (sol sale), flaques brun translucide. Mineur : les 2 ouvriers de nettoyage sont poses sur les points de recul des dernieres logettes (28,4 ; 33,6 et 40,4 ; 33,4) : avec eux comme obstacles fixes, **3/76 logettes** n'ont plus de sortie (36, 37, 74) ; a deplacer de 1,2 m.
5. **Tanks : OUI (2 mineurs).** 3 tanks verticaux inox 5,2 m, echelles, vannes, ecrans, +1,0 m entre tanks (mieux qu'en P1). Conduite de lait a 4,6 m dans le code (l.327 ; potences visibles). Mais le collecteur « nourrice » a 0,95 m court sur 13 m devant les tanks : c'est le tuyau le plus visible a l'image, a ~1 m, ce que Remy a rejete ; a descendre sous les cuves/le masquer. Volume 96 m3 (pas 110).
6. **Nurserie : OUI.** Petit batiment ouest, 6 cases avec veaux (4-5 visibles), ouvrier bleu au museau d'un veau, technicienne a la table de preparation ; dehors : niches + ouvrier au biberon.
7. **Humains en tache : OUI (sauf 1).** 13 humains : brouette, pousse-foin, jet, raclette, 2 au carrousel (mal visibles, derriere les vaches), veto, tanks, nurserie x2. Mineur : conducteur de la melangeuse presque invisible (la tete depasse du toit de la cabine rouge opaque).
8. **Proportions / occlusion : OK.** Ratio humain/vache coherent, vaches sur sol (0 levitation), rails devant/derriere dans le bon ordre sur 6 echantillons ; interieur/exterieur ne montrent pas les memes murs (jumelles portes/fenetres non verifiables en image, memes modules). « 35 blocs mous » : image nette a 100 % @2x, rien de flou lisible.

## 6 lignes
1. INT v11 A CORRIGER, EXT v9 LIVRABLE : 7 retours de Remy sur 8 sont traites.
2. MAJEUR : le foin est dessine du cote vache des 4 cornadis (code `sg = -dec`, tables dans R1..R4), les allees F1/F2/F3 sont vides ; la mélangeuse et l'ouvrier de F3 n'ont rien a distribuer.
3. Circulation : couloirs vides, 76/76 aller + retour ; mais 2 ouvriers de nettoyage sur les points de recul bloquent 3 logettes.
4. Allee arriere (caniveau a grille, racleur en niche, jet + raclette), nurserie avec veaux et biberon, 13 humains en tache : conformes.
5. Tanks verticaux de 5,2 m et conduite a 4,6 m presents, mais le collecteur a 0,95 m reste le tuyau le plus visible.
6. EXT v9 : plaque noire corrigee, cour et niches credibles ; vaches nettes, poses variees, aucune levitation.
