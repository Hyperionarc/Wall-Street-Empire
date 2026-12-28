# Audit independant : laiterie finale int v20 / ext v16 (vaches v7 + corrections foin/fumier/paddock/bache/biberon)

Auditeur independant : je n'ai ni fait ni corrige ces images. Compositing sur gris (60,64,72), 100 % et 300 % (crops 1x pris dans les @2x). [MESURE] = script, [OEIL] = regard, [HYPOTHESE] = non verifie. Preuves (avant = v18/v14 a gauche, apres = v20/v16 a droite) : `audit_laiterie_v20_v16_auditeur/`.

## Verdict : LIVRABLE AVEC RETOUCHES MINEURES (aucun bloquant)

Les corrections v19 sont bien dans v20/v16 et lisibles a 300 % ; le plan, les murs, les ouvertures et la circulation n'ont pas bouge ; les vaches v7 n'ont ni levre flottante ni vinyle visibles en scene. Restent de petits noirs aux pieds de murs et quelques limites de realisme des vaches (hanches, tetes) qui ne se jugent plus a cette echelle.

## (a) Vaches v7 en scene

- **Levre flottante : aucune.** [OEIL] 300 % sur 22 vaches « rumine » (19 int + 3 ext) et sur 4 tetes de vaches debout/boit/traite : aucune piece detachee devant le mufle (`vaches_rumine_scene_300_a/b.jpg`, `tetes_scene_v18_v20_300.jpg`).
- **Les « 4 ilots a 17-99 mm » sur les vaches rumine : ce sont les « bol alimentaires »**, pas des levres. [MESURE] `ilots_int.json` / `ilots_ext.json` : ils font 96 sommets, 14-17 cm, a 17-99 mm du corps (ext rumine.001 : 33 mm ; int rumine, rumine.002, rumine.009, rumine.014 : 61,5 / 34,6 / 17,2 / 99,1 mm) ; le code `blender_vaches_v7.py` ajoute un `ex_bol` en materiau « robe » (renflement de rumination qui monte et descend le long du cou). Ils flottent donc geometriquement selon l'image, mais [OEIL] aucun n'est visible comme boule detachee sur les 22 vaches (la boule fait ~5 px a 1x, de la couleur de la robe). Les ilots de 8 sommets a 27 mm (int rumine.002 et .004) ont une taille nulle : invisibles. **Mineur** : rattacher le bol au cou (distance 0 quand il est au poitrail) si on zoome plus que x3.
- Autres « pieces flottantes » listees par le controle (reflet ~16 mm, pupille ~11 mm, foin en bouche jusqu'a 83 mm, verre/caoutchouc/tuyau du faisceau de traite 60-312 mm) : reflet et pupille sont sur le globe de l'oeil (distance a la robe, pas flottement) ; foin et faisceau de traite sont des objets voulus.
- **Les « 4 petites composantes de 229-333 px en exterieur » sont de vrais animaux entiers**, des veaux de la nurserie coupes par les barrieres (`petites_composantes_ext.jpg`). [MESURE] sur la couche vaches ext @2x (alpha > 128) : 18 composantes, 4 de 183-269 px (mon seuil, au pixel pres) a la nurserie. Rien de detache de la tete. Int : 28 composantes de 1-5 px (brins de foin, gouttes), invisibles.
- **Oeil / museau** : [OEIL] oeil sombre lisible a 300 % dans la scene (v18 : point blanc brillant), museau propre, plus de reflets de vinyle sur les dos (`tetes_scene_*`). [MESURE] points brillants isoles sur vaches : 388 (v18) -> 363 (v20), non discriminant (la mesure compte les reflets d'oeil, ~2/vache) ; je ne chiffre donc pas le vinyle en scene, je le juge a l'oeil.
- **12 robes / rouan r05** : [OEIL] au moins 9 robes distinctes visibles (noir-blanc, rouge-blanc, brun-blanc, blanc-orange, rouge, fauve, creme, gris-bleu, rouan/roux) ; je ne peux pas compter les 12 en scene sans etiquette par vache dans la meta (`vaches` : position et pose seulement). Le rouan r05 est present mais petit. Sur les sprites v7 j'avais mesure 12 robes distinctes et r05 brun-orange (audit v7).
- r05/r09/r12 : plausibles dans la scene [OEIL] (r09 plus rouge, r12 roux, r05 brun-orange) ; aucune confusion avec les voisines.
- Gain vaches v7 vs v6/v61 : [MESURE] v19 -> v20 ne change que 0,13 % des pixels @2x (>20) en int et 0,01 % en ext : l'effet de v7 en scene est subtil (matite, oeil, hanche), pas un saut visible a 100 %.

## (b) Corrections v19 (non auditees avant)

- **Foin sur tables, bande nue aux cornadis, foin tire** : OUI. [OEIL] 300 % (`B_v18v20`, `A_v18v20`) : le foin v18 (un boudin continu) devient des tas inegaux, plus epais cote tracteur, amincis vers le bout, avec une bande de sol nu devant les cornadis, du foin tire au sol et des brins epars. Le degrade se lit.
- **Fumier 3 etats** : OUI. Galettes rondes sombres, galettes plus claires melangees a de la paille, petites taches seches ; tailles et teintes variees, plus de semis uniforme.
- **Paddock** : OUI (`paddock_v18v20_300.jpg`) : terre battue sombre/claire, flaques de boue, foin pietine autour des rateliers ronds ; fini le sol brun plat uniforme.
- **Bache d'ensilage, pneus** : OUI (`silos_v18v20_300.jpg`) : bache froissee avec plis et pieces plus claires, pneus avec trou central. Plus plate. Le front d'ensilage reste un bloc grumeleux.
- **Losanges noirs aux angles de murs : les 3 angles hauts sont corriges ; tous les noirs ne le sont pas.** [MESURE] blobs noirs (lum < 14, >= 30 px @2x) v18 -> v20 : disparus a (1005,16), (157,212) et (638,572) en 1x, aucun nouveau. [OEIL] (`coins_murs_v18_v20.jpg`) : les chapeaux noirs au sommet des 3 coins de mur ont disparu ; le dessus du mur est lisse. **Restent** (identiques a v18) : (i) 9 petits poteaux noirs aux pieds de coins de murs (1x : (26,325), (98,361), (263,476), (372,531), (417,553), (692,637), (1214,376), (1334,218), (1381,293)), environ 3x9 px ; (ii) 2 petits chapeaux noirs sur des poteaux de barriere/lisse (692,586), (644,609) ; (iii) de longs traits noirs de coupe au bas du mur sud (zones (690-840,615-690) et (1095-1145,462-490)). Ce sont des defauts mineurs, mais « tous les angles » ne sont pas faits (`noirs_restants_v20.jpg`, `noirs_petits_v18_v20_300.jpg`).
- **Biberon lisible** : OUI, a 300 % (`biberon_v18_v20_300.jpg`) : la bouteille blanc-bleu est visible dans la main de l'eleveur devant le veau ; a 100 % c'est un petit point blanc.
- Exterieur : camion-citerne et remorque inchanges ; hangar : bord clair du seuil encore present mais plus mince (`hangar_v18v20_300.jpg`, gauche = v14).

## (c) Regressions vs v18/v14 : aucune

- Alpha/murs : [MESURE] alpha de l'ext v16 identique a v14 (0 px different) ; int v20 : 2 409 px d'alpha different de v18, tous sur la crete des murs (suppression des chapeaux) ; halos : pixels alpha=0 quasi noirs (lum 1,05 / 1,01), ecart RGB bord vs voisins median 7,0 (int) / 10,4 (ext), >60 : 1,4 % / 1,6 % : identique a v18/v14. Detecteur ratio_bord_adouci 1,152 (int), 1,188 (ext) : mesures du meme ordre que v18 (cf. audit v18/v14 pour la lecture de cette valeur).
- 37 ouvertures : [MESURE] contraste du quad vs anneau, int v20/ext v16 vs v18/v14 : ecart max 10,4 (FE2 int, foin devant) ; tous les autres <= 2,8 ; N1-N3 fermees, FA1 cachee par le camion comme avant.
- Circulation : [MESURE] BFS `bfs20.py` (meta v20) : humains seuls 0 rupture (rayons 0,3/0,4/0,5) ; vache par vache : 1 rupture par vache « recule » et 76 pour la vache de sortie du carrousel : identique a v18/v17. `_meta/..._meta.json` v20 identique a v18 sauf le module/sommets des vaches (positions inchangees). Controles `_meta` C1-C12 : OUI (92 vaches, 0 chevauchement, couloirs vides, 12 humains, 76 logettes 0 rupture).
- Tuiles : [MESURE] detecteurs : pente 0,093 / 0,092 (int), 0,116 / 0,117 (ext) ; palette, monotonie, doublons : pas d'alerte ; blocs mous int 30 -> 27 : les 27 sont tous sur la face du mur nord (fausses alarmes, murs unis ; 27 communs avec v18, 3 disparus, 0 nouveau ; `blocs_mous_27_v20.jpg`) ; ext 0.
- Nurserie, carrousel (bras bleus), paire veau + eleveur : lisibles, inchanges (`carrousel`, `nurserie`).

## (d) Defauts restants

Bloquants : aucun.

Mineurs :
1. Noirs aux pieds de murs (9) et capuchons de poteaux (2), traits de coupe noirs au bas du mur sud : voir (b).
2. Bol de rumination non rattache au cou a 17-99 mm (invisible a x3).
3. Hanches un peu carrees, tete encore simple (herites de v7) ; gain v7 en scene subtil.
4. Murs unis sans salissure ; camion-citerne et hangar inchanges ; seuil clair du hangar.
5. Robes : r05/r09/r12 limites (27 de distance couleur, audit v7).
6. 12 robes non comptables en scene (pas d'etiquette de robe dans la meta).

## Images montrables a Remy (avant/apres v17 -> v20)

- `planche_avant_apres_v17_v20_100.jpg` (planche du producteur, lisible a 100 %) puis `planche_avant_apres_v17_v20_300.jpg`.
- De mon dossier (v18 -> v20) : `B_v18v20_300.jpg` (tables, foin en degrade, fumier), `paddock_v18v20_300.jpg`, `silos_v18v20_300.jpg`, `coins_murs_v18_v20.jpg` (chapeaux noirs partis), `biberon_v18_v20_300.jpg`.
- A eviter sans commentaire : `noirs_restants_v20.jpg`. L'approbation esthetique finale est a Remy.
