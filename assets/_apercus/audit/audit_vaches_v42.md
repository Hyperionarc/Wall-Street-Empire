# Audit independant : vaches_v42 (commits 3f2ff14 / b17f586)

Auditeur independant, rien corrige ni genere. 100 % (@1x brut) ET 300 % (@4x reduit x0,75), gris (60,64,72), compare a v3 et v41.
`[MESURE]` = script (`audit_vaches_v42/m2.py`), `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie. Preuves JPEG : `audit_vaches_v42/`.

## Verdict : LIVRABLE (branchable dans la laiterie), retouches mineures a prevoir

Les 5 defauts de v41 sont corriges ou tres atténues ; aucune regression mesuree. Reserves restantes : r05 devient un uni saumon
(le rouan ne se lit plus qu'a tres fort zoom), r04 devient sombre et proche de r01/r08, l'oeil de r01 est tres ténu a 100 %.

## (1) r05 : rouan credible ?

- v41 : blanc a semis rouge dense (« rougeole »), bruit 13,6 [MESURE]. v42 : **corps uni saumon / brun-rose**, micro-grain fin,
  tete plus rousse ; bruit 4,0 (le plus granuleux des 12 mais correct) [MESURE].
- Verdict : **le defaut « rougeole » est corrige, mais ce n'est plus un rouan lisible** : a 100 % et a 300 % on voit une vache
  uniforme rose-saumon, sans melange blanc/roux perceptible [OEIL]. Plausible pour un rouan rouge vu de loin (c'est la couleur
  moyenne d'un rouan), mais on peut la confondre avec une vache « chair/cochon » et elle est proche de r09 (distance 13).
  Acceptable en jeu ; si on veut du rouan lisible : ajouter un bruit blanc/roux fin, bien plus dense qu'en v41 mais plus petit.

## (2) Grain / laine [MESURE, bruit zones lisses, @2x, 4 directions, ta metrique v41 = 4,40]

| | v3 | v41 | **v42** |
|---|---|---|---|
| 12 robes | 3,80 | 4,40 | **1,76** |
| r03 | 2,48 | 4,74 | **1,77** |
| r07 | 4,14 | 5,95 | **2,00** |
| r10 | 3,12 | 6,08 | **1,78** |
| r12 | 4,55 | 3,78 | 1,51 |
| r08 | 4,58 | 1,73 | 1,10 |

Effet laine disparu sur r03/r07/r10 [OEIL @300 %] ; poil fin lisible, aspect « velours » correct. Gradient des taches p98 : 47
(v41 52, v3 60) : les bords de taches sont un peu plus doux, restent propres, sans escalier.

## (3) Bosses epaule / hanche

Nettement lissees sur r03, r07, r10 (relief residuel discret, lisible comme musculature) [OEIL]. r12 et r06/r08 : les renflements
d'epaule restent visibles mais ne ressemblent plus a des boules rapportees. Pas « trop plat/mou » : le volume est conserve,
l'ombrage reste coherent. En marche (r05 E) des plis d'epaule apparaissent, un peu « peau tendue », acceptable.

## (4) Oeil

- Taille reduite : sur r08 (sans marquage blanc) pixels clairs (lum > 170) autour de l'oeil, @2x : 8-15 (v41) -> 2-9 (v42) ;
  @1x : 2-3 -> 0-2 [MESURE].
- A 300 % : petit oeil blanc avec pupille sombre, **plus de bille ; pas de debordement du crane en NE** [OEIL]. Un point blanc
  tres petit reste au sommet du crane de r04 NE (reflet) : tolerable.
- **A 100 % : visible mais ténu.** r08 E : 1 pixel clair ; r01 E : point gris-clair a peine plus clair que la robe. Lisible
  en 3/4 (SE/NE) et sur robes claires/rousses (r12 : bien visible). Limite basse acceptable ; ne pas reduire davantage.

## (5) Robes separees, 12 distinguables a 100 %

- r04 est devenue **sombre (gris-brun/noir) a taches blanches plus petites** : plus de doublon avec r06
  (distance 35 contre 14-25 en v41) mais maintenant proche de r01 (28) et de r02 (18, corps brun-noir) [MESURE, couleur du corps,
  moitie haute du sprite]. r09 (acajou) et r11 (blanche a taches orangees) bien separees (v41 : r11 pie rouge proche de r09).
- Paires < 25 : v3 8 / v41 3 / **v42 4** : r10-r11 (11, creme vs blanche a taches tres claires), r05-r09 (13), r01-r03 (14), r02-r04 (18).
- A 100 % je compte **11 robes distinctes** ; r10/r11 restent proches de loin (taches orangees petites a 1x). [OEIL]
- Palette credible (noire/blanche, brun, ardoise, fauve, creme, acajou, chataigne, saumon), pas de rainbow.

## (6) Encolure / fanon

Profil strict (r01 E, r12 E, r10 E) : cou epaissi, fanon discret mais present (renflement sous la gorge), tete non collee
au garrot ; mange/boit : cou visible, bonne transition [OEIL @300 %]. Peut encore gagner un fanon plus marque, mineur.

## (7) Non-regression [MESURE]

- Veau : 12 robes (12/12 fichiers @1x), paire_biberon 12 robes.
- Tetee, minimum sur 12 robes (px@1x) : bouche 12,0 / 11,8 / 11,3 / 11,5 ; machoire 8,1 / 6,5 / **5,7 (SO)** / 7,8 : >= 5 px partout.
- Marche (3 robes x 3 dir) : IoU consecutif min 0,790 (v41 0,783), saut centroide 1,5 px@2x, scintillement 2,3 (v41 2,5).
- Couchee propre, veau couche et tete_levee propres [OEIL, `regression_v42_300.jpg`].
- Ancrage vs v41 (9 poses, 308 cellules) : centroide <= 0,8 px@2x, pied bas <= 1 px, 0 cellule coupee.

## Reponse franche : un spectateur voit-il un net progres face a v3, a 100 % telephone (x3) ?

- **Oui sur la couleur** : v3 = 7 vaches noir-blanc + 4 pies rousses ; v42 = noire/blanche, brune, ardoise, saumon, fauve, creme,
  acajou, blanche-orange, chataigne. Visible tout de suite (`robes_100_...jpg`, rangee du bas contre celle du haut).
- **Un peu sur l'oeil et la proprete** : point d'oeil, bords de taches propres, pas de grain.
- **Non sur la forme** : silhouette, pattes, pis, marche sont a l'echelle de v3 ; le gain de tete/cou ne se voit qu'a 200-300 %.
- Soit : « vaches plus variees et plus propres », pas « modele plus detaille ».

## Assez bon pour la laiterie ?

**Oui, brancher v42.** Mieux que v3 et v41 sur tous les points mesures, aucune regression, assets complets (12 robes pour
vache, veau et paire). Eviter de mettre r05 en vedette (aspect uni rose) ; en laiterie, privilegier un melange
r01/r04/r06/r09/r11/r12 (distinguables a 100 %) pour le troupeau visible.

## Non mesure

Integration moteur reelle, rendu de nuit, essai sur telephone physique (simule par reduction x3).

## Retouches mineures (non bloquantes)

1. r05 : retrouver un melange blanc/roux fin lisible a 300 % (ou accepter l'uni saumon).
2. r04 : eclaircir/ajouter des taches pour s'ecarter de r01/r02.
3. r10/r11 : taches de r11 plus larges ou fond plus blanc.
4. Fanon un peu plus marque en profil strict.
