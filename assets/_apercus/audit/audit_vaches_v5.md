# Audit independant : vaches v5 (code cdb6c0e, assets 166811f)

Auditeur independant, rien corrige ni genere. v42 contre v5 (memes robes, memes poses, memes cellules), a 100 %, 300 % (@4x x0,75)
et zoom x6 (@4x brut agrandi), sur gris (60,64,72). Mesures du producteur ignorees : tout est re-mesure.
`[MESURE]` = script (`audit_vaches_v5/m.py`), `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie.
Grille : `docs/GRILLE_VISUELLE_AAA.md` (criteres matieres C1/C2 « pas de plastique, texture propre, variation », silhouette A1,
regle « 3 matieres, texture visible a zoom 1 »). Preuves JPEG : `audit_vaches_v5/`.

## Verdict : AVEC RETOUCHES (remplacement sans risque de v42) ; **v5 ne suffit PAS pour le rendu final demande**

v5 est un petit pas, pas le saut de realisme demande. A 100 % : indiscernable de v42. A 300 % : un peu plus doux et un peu plus
« velours ». C'est a x6 seulement que l'on voit de vraies strates de poil et des bords de taches effilochés. **Il faut de vrais poils
(particules / fourrure, ou cartes alpha de poils) et une silhouette modelee pour atteindre le niveau « realiste » reclame par Remy.**

## Plus realiste ou seulement plus doux ? [OEIL + MESURE]

| Critere | v42 -> v5 | Verdict |
|---|---|---|
| Poil | v42 : peluche lisse ; v5 : stries fines sur les zones blanches et crème visibles **a x6** (`flanc_x6_...`) ; a 300 % impression de « feutre doux » ; aucun poil ne depasse de la silhouette | amelioration reelle mais subtile ; pas de poil au sens strict |
| Bords de taches | v42 : bords nets mais lisses ; v5 : bords irreguliers, effilochés, quelques salissures | **oui, plus credible** a 300 % (r01, r09, r04) |
| Volume / anatomie | bosse d'epaule et de hanche retirees (r09, r12 : relief plus doux) ; fanon un peu reduit ; mais **silhouette identique a 94 %** (IoU v42/v5 debout SE : min 0,934, moy 0,941) | modelage : doux, mais la forme reste « mannequin » ; poitrail/epaule encore mous |
| Museau / oeil | museau : legers reflets, pas d'effet « humide » lisible ; oeil : meme bille blanche avec reflet | **inchange** |
| Ombres de contact / AO | creux sous le ventre, entre pattes, plis legerement assombris : plus d'ancrage | **oui**, subtil, visible surtout a 300 % |
| Flou ? | gradient des bords de taches p98 : 47 -> 45 (@2x), 33 -> 31 (@4x) ; var. Laplacien corps 547 -> 467 | **un peu plus doux** (-15 % de detail HF) |

## Grain [MESURE, bruit en zones lisses, metrique v41, @2x, 12 robes x 4 directions]

| | v3 | v41 | v42 | **v5** |
|---|---|---|---|---|
| global | 3,80 | 4,40 | 1,76 | **2,58** |
| @4x natif | | | 0,91 | 1,50 |

Par robe v42 -> v5 : r07 2,00 -> 3,25 ; r10 1,78 -> 3,20 ; r11 1,56 -> 2,86 ; r03 1,77 -> 2,69 ; r09 1,64 -> 2,46 ; r02 1,67 -> 2,38 ;
r01 1,48 -> 2,02 ; r05 4,04 -> 4,77 ; r08 1,10 -> 1,35. **Le grain a augmente de ~45 %** : c'est le micro-poil, mais « zero grain » n'est pas tenu
(la mesure du producteur de 1,1-2,4 sur le flanc est coherente avec la zone sombre, pas avec les robes claires). Ecart-type haute frequence
du flanc 5,06 -> 4,52 (r12), 5,76 -> 5,22 (r10) : pas d'aspect « sable » selon l'oeil, mais pas de gain de relief non plus.

## Robes, veau, tetee, animation [MESURE]

- **Robes distinguables** : paires a moins de 25 de distance de couleur moyenne : 4 en v42, 4 en v5 (r05/r09 10, r10/r11 13, r01/r03 15, r02/r04 16).
  A 100 % : 11 robes distinctes, comme en v42. Mêmes 12 robes.
- **Veau** : 12 robes (12/12 fichiers).
- **Tetee** (min sur les 12 robes, px@1x) : bouche 12,0 / 11,8 / 11,3 / 11,5 ; machoire 8,1 / 6,5 / **5,7 (SO)** / 7,8 : >= 5,7 partout, identique a v42.
- **Marche** (3 robes x 3 dir) : IoU consecutif min 0,793 (v42 0,790), saut de centroide 1,5, scintillement 2,7 (v42 2,3) : pas d'artefact [OEIL aussi].
- **Couchee** : propre dans les 6 directions ; veau et paire biberon propres.
- **Ancrage** vs v42 (9 poses, 308 cellules) : centroide <= 1,1 px@2x, pied bas <= 1 px, 0 cellule coupee.
- **Torsion cou/tete** : visible seulement en debout (confirme l'auteur) ; marche, mange, rumine gardent la meme posture rigide.

## Defauts classes

1. **(Majeur) Pas de vrai poil** : stries seulement dans la texture, aucun brin en silhouette ; la peau/feutre reste « plastique doux » a 300 %. C'est le defaut cite par Remy et il persiste.
2. **(Majeur) Silhouette rigide et identique a v42** (94 % IoU) : poitrail/epaule mous, encolure toujours en tube, tete de profil longue, pas de muscle ni d'os visibles (hanches, cotes, jarret).
3. **(Moyen) Grain en hausse** (2,58 contre 1,76) sur les robes claires/unies r07, r10, r11, r03.
4. **(Moyen) Museau et oeil non realistes** : pas de museau humide lisible, oeil « bille blanche + reflet » identique.
5. **(Moyen) Torsion limitee a la pose debout.**
6. **(Mineur)** Plus doux (-15 % de detail HF) ; r05 reste uni saumon (pas de rouan lisible) ; 4 paires de robes proches.

## v5 suffit-il pour le rendu final de la laiterie ?

**Non, pas pour le niveau « vrai realisme » demande.** Pour le jeu (zoom de jeu, 100 %), v5 est equivalent a v42 : on peut le brancher sans risque
(aucune regression), il ameliore marginalement les ombres et les bords de taches, mais **il ne changera pas le jugement de Remy sur telephone zoome.**
Pour franchir le seuil il faut : (a) fourrure reelle (particules de poil ou cartes alpha, longueur 1-3 mm a l'echelle, direction suivant le flux
du corps, brillance et varriation par region), (b) remodeler la silhouette (muscles, os de bassin, fanon, encolure galbee, poitrail), (c) museau humide
(speculaire fin + narines profondes) et oeil avec cornee/paupière, (d) torsion/souplesse sur toutes les poses.

## Non mesure

Rendu en scene (laiterie) avec v5, temps de rendu, comportement d'un modele a particules en poil, perception de Remy.
