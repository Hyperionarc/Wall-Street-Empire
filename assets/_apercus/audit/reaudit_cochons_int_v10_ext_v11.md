# Re-audit independant cochons int v10 + ext v11 (commit 083c570)

Images sur gris 226. [MESURE] = mon script ; [OEIL] = lecture visuelle. Je ne me suis pas fie au verificateur du producteur (regle P3 assouplie).

## Verdicts
- **EXT v11 : LIVRABLE** (0 critique, 0 majeur, 2 mineurs).
- **INT v10 : LIVRABLE** (0 critique, 0 majeur, 5 mineurs).

## Exterieur v11 (1024 x 640)
- Non-alteration du batiment [MESURE] : diff v10/v11 (seuil 12/255) = 1,64 % de l'image, tout dans les 4 Velux et les porcs ; hors parcours (batiment, route, voitures, silos, camions) 0,38 %, uniquement des pixels isoles de porcs en bordure. Briques, toit, portes, annexe, silos identiques.
- Velux : 4, sur le pan visible, alignes sur une ligne parallele au faitage, espacement regulier, dans le plan du pan (parallelogrammes dans la pente), vitrage bleu avec cadre clair. Taille un peu forte (~2 m de large projetes) mais credible [OEIL/HYPOTHESE].
- Ouvertures de la face avant (que je compte sur l'image, positions en x converties en u par les portes) : fenetre u~15,2 ; porte double u~23,3 ; fenetre u~29,2 ; porte double u~34,5 ; grande porte de quai u~45,5 ; porte de pignon (extremite). Position predite de chaque fenetre par l'interpolation des 3 portes : ecart <= 2 px. [MESURE]
- Porcs : groupes a l'auge, certains aux abreuvoirs (1-2 par bol), le reste couche/debout dans la boue ; pas d'attroupement unique.
- Mineurs : e1 flaques d'eau bleutees tres regulieres (meme forme repetee) ; e2 Velux sans reflet/ombre portee.

## Interieur v10 (1280 x 800)
Jumelles ouvertures (comptage) [MESURE+OEIL] : j'ai pose les 6 ouvertures de la face avant et verifie leur jumelle int en x (interpolation sur les 2 portes + quai, int u = ext u - 4) :
- fenetre 1 : attendue x~255, vue ~235-270 (cadre blanc dans le voile) OK ; porte 1 (u int 19,3) : x~400 OK (portique gris + barre verte "sortie") ; fenetre 2 : attendue ~505, vue ~510 OK ; porte 2 : ~600 OK ; quai : attendu ~800, cadre jaune/noir et seuil a ~800 OK ; porte pignon : extremite est, rideau a lanieres OK.
- Mur nord : 4 fenetres hautes + 2 trappes de sortie vers le parc. Mur ouest : fenetre + porte double au pignon. Donc nord, sud, ouest et est sont tous representes (Rémy n'avait vu que 2 portes a gauche). Largeurs : portes de service ~55 px (2,6 m), quai plus large (hazard jaune/noir) : coherent.
- Velux : le diff de luminosite v9/v10 fait ressortir 4 taches rectangulaires chaudes alignees le long du hall (~(535,437), (715,520), (867,603) + une 4e faible a (945,517)), plus une tache a l'est sur la paille (fenetre) ; elles tombent sur des enclos differents et eclairent aussi des porcs. Credibles, un peu uniformes. [OEIL]
- Porcs : par enclos 3-4 mangeurs en file a l'auge (tetes dans l'auge, tous differents de couleur), 1 buveur au bol de l'enclos, les autres couches/debout/en marche ; parc de paille a l'est avec porcs couches ; pas de grappe unique a l'abreuvoir. Mes 3 blobs "mangeurs de dos cote a cote" : ce sont des files au trough normales, pas des sprites fusionnes (corps distincts, coloris differents). La regle assouplie ne cache pas de defaut visible.
- Mineurs : i1 fenetres de la face avant = cadres blancs dans un voile transparent : celle du 1er enclos flotte au-dessus du sol de l'enclos (se lit comme un objet en l'air) ; i2 composition tres repetitive d'un enclos a l'autre (4 mangeurs + 1 buveur) ; i3 taches de lumiere post-traitees 2D qui franchissent les cloisons (aveu du producteur, visible) ; i4 portes du pignon et du quai plus lisibles que les fenetres ; i5 relief/matiere du carrelage et des porcs lisses.

## 4 lignes
1. EXT v11 LIVRABLE : batiment inchange (diff hors parcours 0,38 %), 4 Velux alignes dans le plan du pan, porcs a l'auge/abreuvoir sans attroupement.
2. INT v10 LIVRABLE : chaque ouverture de la face avant a sa jumelle (2 fenetres, 2 portes, quai, pignon) aux bonnes positions, plus fenetres/trappes nord et ouest : les 4 cotes se lisent.
3. Comportement : 3-4 mangeurs par enclos, 1 buveur, reste couche ; mes 3 blobs suspects sont de vraies files d'auge, pas des fusions.
4. Mineurs : fenetres de la face avant "flottantes", enclos repetitifs, taches de lumiere qui traversent les cloisons, flaques ext trop regulieres.

Poulets ext v14 / int v10 : NON audites (fichiers presents mais non commites : ni le commit a63a031 ni un commit v14 n'existent dans le depot a ce stade).
Preuves : `reaudit_cochons_v10_v11/`.
