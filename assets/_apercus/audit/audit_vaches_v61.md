# Audit independant : vaches v61 (producteur a6aed52d, commit c44e669)

Auditeur independant : je n'ai pas fait ces sprites et ne les corrige pas. Tout est re-mesure sur les PNG du depot (`wall-street-empire/assets/vaches_v61/`), pas sur les preuves du producteur. Comparaison v42 / v5 / v6 / v61 a robes et poses egales, fond gris (60,64,72), 100 %, 300 % (@4x x0,75) et x6-x9 pour les tetes. Etiquettes : [MESURE] = script, [OEIL] = regard, [HYPOTHESE] = non verifie. Preuves : `audit_vaches_v61_auditeur/` (JPEG + scripts).

## Verdict : AVEC RETOUCHES (branchable pour la laiterie une fois la levre rattachee), PAS assez bon pour le « realisme vrai a x3 sur telephone »

v61 corrige les defauts propres de v6 (grain parasite, duvet, bosses) mais revient a un rendu proche de v42 : propre, lisse, un peu « vinyle ». Il apporte un museau mieux construit et des robes mieux separees. Il n'apporte pas de saut de realisme : l'oeil, la tete, le cou, les pattes et le pelage restent au niveau « figurine ». Et il introduit un defaut nouveau : une levre inferieure qui flotte sous le museau.

## (1) Grain / debruitage : annonce reproduit, pas d'argile, pas de bavure

- [MESURE] ma metrique (bruit en zones lisses, @2x, rangees 2,3,4,6) : moyenne v42 1,76 / v5 2,58 / v6 2,46 / **v61 1,31**. Par robe v61 : r01 1,34, r02 1,30, r03 1,17, r04 1,43, **r05 2,94**, r06 0,66, r07 1,31, r08 1,08, r09 1,02, r10 1,17, r11 1,20, r12 1,11. Plus bas que v42 sur les 12 robes (r05 4,04 -> 2,94 ; r08 1,10 -> 1,08, quasi egal) : v61 est plus lisse que v42, pas seulement que v6.
- [MESURE] « argile » : mesures sur les cellules @4x, 3 rangees, 12 robes :
  - nettete interne (gradient p99) : v42 44,6 / v6 39,0 / **v61 43,2** ;
  - modelage a moyenne echelle (ecart-type DoG) : 12,1 / 11,8 / **11,95** ;
  - largeur du bord alpha (pixels partiels par pixel de contour) : 1,10 / 1,71 / **1,10** ;
  - duvet hors du corps : 1 / 205 / **1** px par cellule.
  Le debruitage garde donc la nettete des bords de taches et le modelage de v42, ne bave pas sur les contours (bord identique a v42) et supprime les poils parasites de v6 (c'etait leur effet, pas un defaut de debruitage).
- [OEIL] 300 % : bords de taches propres (r01, r04, r02, r09), mieux que v6 aux contours effilochees ; pas de halo. MAIS le pelage n'a plus aucune micro-texture : sur r10, r02, r09 on lit un plastique satine, avec des points brillants (reflets speculaires) sur l'epaule et la hanche. Le « realisme de peau » est plus bas que v6 sur le plan du grain, et egal a v42. Le grain n'est pas un probleme de lisibilite, c'est un manque de materiau.
- [OEIL] **Rouan r05** : v42 avait un fin sel et poivre brun ; v61 a un marbrage large et rose sur flanc (`rouan_r05_flanc_v42_v6_v61.jpg`). La couleur moyenne s'est eclaircie/rosie ([MESURE] RGB 148,108,95 -> 163,119,109). Lisible comme robe distincte, moins comme « rouan » ; a 100 % cela lit comme une vache rose.

## (2) Individualisation : visible dans le volume, pas a 100 %, ancrage OK

- [MESURE] IoU de silhouette entre robes du meme gabarit (E, frame 0) : v42 0,896 / v6 0,884 / **v61 0,763** (NE 0,770, SE 0,779). Annonce 0,771 reproduit. Min 0,677. Toutes paires : 0,738.
- [MESURE] aire de silhouette v61/v42 par robe : de 0,895 (r10, r11) a 1,106 (r09) : l'individualisation est surtout de l'embonpoint (+/- 10 %), pas des formes nouvelles. Le meme gabarit (g1 label « 2,28 m ») donne des surfaces qui different de 20 % entre r10 et r03 : l'etiquette de gabarit n'est plus fiable comme taille reelle.
- [OEIL] 100 % (`robes_100_x2_v42_v61.jpg`) : v61 et v42 sont presque indiscernables a la taille native ; on voit surtout les couleurs (r05 rose, r09 plus rouge, r04 plus tachetee). A 300 % le gabarit different se voit (r10 plus fine, r09 plus lourde).
- [MESURE] centroide v61 - v42 : max 0,64 px (r07) a 3,50 px (r02) @2x ; 8 robes sur 12 depassent 2 px au max (r01, r02, r03, r06, r08, r09, r10, r11), le critere 1,2 px n'est donc pas tenu, et pas seulement sur 6. Ce n'est PAS un probleme d'ancrage : ligne basse opaque - y des pattes = -0,8 a -1,8 px (v42 : 0 a -2) ; pieds_px et ancrage (136,144) inchanges ; decalage vertical des pieds <= 2 px @2x (<= 1 px @1x) ; centroide ombre - corps (E) identique a +/- 3 px de v42. Le centroide bouge parce que la masse du corps change (aire +/- 10 %), c'est acceptable. Si les cellules sont posees par les pieds, aucun glissement visible.
- Remarque : les couleurs ont derive de 13 a 30 (RGB) vs v42 ; les robes deja posees dans les scenes changeront d'aspect.

## (3) Bosses d'epaule/hanche, anatomie

[OEIL] (`profil_300_v42_v6_v61.jpg`, r12/r04/r02/r09) : les bosses « reviennent » de v6 (r12) sont lissees, l'epaule et la hanche sont mieux modelees que v6, au meme niveau que v42 ; la ligne de dos est plus plate. Pas de nouveau defaut de volume. Mais l'anatomie reste en « tube » : pas de pointes de hanche (hanches/ischions), pas de cotes, pas de jarret ni de boulet marques, pattes fines et droites, corps sans dissymetrie. Pas de remodelage d'apres references.

## (4) Museau, oeil

- [OEIL] x6-x9 (`museau_x6_v42_v6_v61_levre_flottante.jpg`, `tete_x9...`) : le mufle est mieux : zone grise mate (moins miroir), deux narines sombres nettes, forme plus carree ; plus lisible que v42 et v6 a 300 %.
- **DEFAUT NOUVEAU : la levre inferieure flotte.** Sous le mufle, un petit ovale sombre/brun est separe du museau (fente visible a 300 %). [MESURE] composantes connexes @4x (alpha > 128, >= 8 px) : v42 0/96, v6 0/96, **v61 16/96** cellules debout (SE : r01, r04, r07, r08, r09, r11 ; SO : r02-r06, r09-r12 ; S : r07), 30-43 px @4x ; **veau marche** : 120 cellules sur 192 (S/SE/SO, 15-18 px @4x, toutes les robes) ; vache couchee SE : 2. Le fragment est relie au reste par 1-2 px d'alpha semi-transparent, il est donc compte dans le sprite mais lit comme flottant. [OEIL] : a 100 % c'est un point sombre de 1-2 px sous le mufle (passe pour une ombre) ; a 300 % c'est un tiret detache. A corriger avant rendu final (rattacher la levre a la machoire).
- Restes comptes par mon detecteur sur mange/boit/couchee, non defauts : gouttes d'eau blanches (boit), brins de foin qui tombent (mange), trayon cache derriere la patte (boit/mange NO) : ce sont des effets voulus, pas des artefacts de particules.
- Oeil : [OEIL] inchange : sphere blanche avec reflet, pas de paupieres, de cils ni d'iris lisible ; le point blanc est le defaut le plus visible a 300 %.

## (5) Robes, veau, poses

- [MESURE] 12 robes distinctes : paires de moyenne couleur du haut du corps < 25 : v42 4 (r05/r09 = 6, r10/r11, r01/r03, r02/r04) ; v6 4 ; **v61 4** (r09/r12 = 10 **nouveau**, r10/r11 16, r02/r04 20, r01/r03 22). r05/r09 passent de 6 a 52 (separes, comme annonce) ; r04/r08 69, r04/r12 50, r08/r12 87 (distincts, comme annonce). Mais r09 devient presque identique a r12 par la couleur (les jambes/visage blancs de r09 les separent seuls). Il reste donc 4 paires proches, pas 0.
- Veau : [OEIL] 12 robes distinctes a 300 %, 12 marche + 12 tetee presentes, comme v6 Defaut de la levre sur marche/S-SE-SO.
- Tetee : [MESURE] amplitude machoire - bouche entre frames, veau : NE 7,8, SE 10,9, SO 10,9, NO 8,0 px @2x (>= 5,7), metadonnees identiques a v6 ; difference de pixels autour de la bouche entre frames 49,6/56,2/55,0/71,4 (v6 45,5/54,3/54,6/67,0) : l'animation est conservee. Paire biberon presente (r01, r07, r10).
- Poses (l'echantillon n'a que r01/r07/r10) : marche, couchee, boit, mange comparees v6/v61 a 300 % (`poses_300_r01_r10_v6_v61.jpg`) : pas de regression, memes poses, meme ancrage, plus lisse. La pose couchee garde un membre anterieur releve etrange (identique a v6, non nouveau). Particules : supprimees (duvet 1 px), seulement gouttes/foin voulus.

## Question centrale : v61 est-il assez bon pour le rendu final de la laiterie ?

Non pour le critere « realisme vrai a x3 sur telephone » ; oui comme etape propre sous reserve du correctif de la levre.

Important : la laiterie est rendue en 3D directe avec les maillages de vache (blender_vaches_v6), pas avec ces sprites. Le debruitage bilateral est dans `compose()` des sprites et n'aura donc aucun effet sur la scene int v19 / ext v15 : seuls les changements de maillage (museau/narines, bosses, individualisation) y passeront. Verifier sur la scene v19 que la levre inferieure ne flotte pas non plus dans le rendu 3D (si c'est un objet separe dans le maillage, il le sera).

Ce qui manque, par priorite (couts : [HYPOTHESE], temps producteur, hors rendu Mac) :
1. **Corriger la levre flottante** (rattacher/souder a la machoire, re-exporter) : 0,5 j. Bloquant : defaut visible a 300 %.
2. **Tete remodelee d'apres references photo** (crane, arcade, joues, oreilles, oeil avec paupieres/iris/cils, bouche, mufle) : 1 a 2 j. Plus gros gain de realisme a x3 : la tete fait 25-30 px a 1x, c'est ce que l'oeil regarde.
3. **Materiau du pelage** (pas de mèches de 1-2 cm : a 28 px/m x3 = 84 px/m ; 1-2 cm = 0,8-1,7 px, donc de la geometrie serait invisible ou de l'aliasing) : sheen anisotrope, variation micro de couleur par zones, texture de poil courte en normal/roughness, tache a bord legerement floue ; 0,5 a 1 j. Supprime l'effet « vinyle ».
4. **Anatomie du corps** (pointes de hanche et d'epaule, colonne, cotes legeres, jarret, boulet, onglons, pis plus detaille, dissymetrie) : 1 a 2 j. 
5. **Animation** : marche avec flexion de colonne, balancement de tete, queue et oreilles secondaires : 1 a 2 j.
6. **Rendu scene a plus haute resolution** (rendre en @4x puis reduire) : x4 temps de rendu ([HYPOTHESE] 7 min -> ~30 min), gain sur les contours fins, mais ne remplace pas 2 a 4.

Ne pas multiplier les rendus v6.x tant que 1 et 2 ne sont pas faits : chaque version a le meme plafond.

## Defauts classes

1. Levre inferieure flottante (16/96 debout, 120/192 veau marche) : nouveau, a corriger.
2. Oeil sphere blanche, tete/cou/pattes simples : inchange, plafond du realisme.
3. Peau lisse « vinyle », sans micro-materiau ; points brillants epaule/hanche.
4. Rouan r05 plus rose et moins rouan ; 4 paires de robes proches (dont r09/r12 nouvelle).
5. Couleurs derivees de 13-30 vs v42 (robes deja en scene).
6. Pose couchee : membre releve etrange (herite).

## Montrable a Remy ?

Pas encore pour dire « realisme vrai ». Montrable en l'etat : `phone300_SE_r01_r05_r10_v42_v5_v6_v61.jpg` (comparaison 4 versions), `robes_100_x2_v42_v61.jpg`. Eviter `museau_x6...` tant que la levre n'est pas corrigee. L'approbation esthetique finale est a Remy.
