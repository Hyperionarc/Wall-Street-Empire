# Audit independant : vaches v6 (code c92ee69, assets 0b52e00)

Auditeur independant, rien corrige ni genere, rien reutilise des preuves du producteur. v42 / v5 / v6 a robes et poses egales, a 100 %, 300 %
(@4x x0,75), x3 phone (1x agrandi x3) et zoom x4-x6, sur gris (60,64,72). Les assets v42/v5 ayant ete retires de l'arbre de travail, je les
ai relus depuis git (copie hors depot). `[MESURE]` = script (`audit_vaches_v6_auditeur/m6.py`), `[OEIL]` = lecture, `[HYPOTHESE]` = non verifie.
Preuves JPEG : `audit_vaches_v6_auditeur/`.

## Verdict : AVEC RETOUCHES. v6 = « v42 en un peu mieux », pas le saut de realisme demande

Aucune regression d'animation et un vrai gain sur la tete (oeil, museau) et les bords de taches. Mais : le poil n'existe pas a l'echelle de la scene,
la silhouette ne change que de ~7 %, le grain **depasse v42 sur les 12 robes** (le producteur en avoue 5), et des poils isoles / un duvet apparaissent
autour de la silhouette. **Pas assez bon pour etre « le rendu final realiste » de la laiterie** ; acceptable comme remplacement de v42 si on corrige le grain.

## Se lit-il plus realiste ? [OEIL]

| Critere | 100 % | x3 phone / 300 % | Verdict |
|---|---|---|---|
| Poil | invisible (9 mm = 0,25 px a 1x, 0,5 px a 2x) | stries et frisottis faibles ; contour un peu duveteux ; a x4-x6 seulement vrais poils/ poussieres | **sous-pixel a l'echelle de jeu** : gain nul a 100 % |
| Volume / anatomie | quasi identique | ischions, hanche et epaule mieux dessines, plus « musclés » (r12 retrouve des bosses d'epaule/hanche que v42 avait lissees) ; thorax un peu plus profond | amelioration reelle mais modeste |
| Silhouette non rigide | non | torsion cou/tete visible sur mange/boit/rumine (nouveau vs v5) ; reste un corps rigide de mannequin | un peu mieux |
| Tete / museau / oeil | oeil lisible comme v42 | oeil avec paupiere et cils (liseré sombre), pupille ; museau plus sombre et brillant ; tete plus courte | **net progres a 300 %**, c'est le meilleur gain |
| Ombres / contact | comme v5 | identiques a v5 | pas de changement |
| Individualisation | difficile a voir | embonpoint/cou differents d'une robe a l'autre perceptibles mais faibles : IoU de silhouette entre robes de meme gabarit 0,896 (v42) -> 0,884 (v6), toutes paires 0,780 -> 0,781 [MESURE] | **quasi nulle en mesure** |

Silhouette v42 -> v6 : IoU moyen **0,930** (min 0,901) ; v5 -> v6 : 0,960. La « silhouette remodelee » change ~7 % des pixels.

## Grain [MESURE, metrique v41/v5, bruit en zones lisses, @2x, 4 directions]

| robe | v42 | v5 | v6 | v6 - v42 |
|---|---|---|---|---|
| r01 | 1,48 | 2,02 | 1,98 | +0,50 |
| r02 | 1,67 | 2,38 | 2,17 | +0,50 |
| r03 | 1,77 | 2,69 | 2,58 | +0,82 |
| r04 | 1,63 | 2,28 | 2,16 | +0,53 |
| r05 | 4,04 | 4,77 | 4,36 | +0,32 |
| r06 | 0,98 | 1,49 | 1,79 | +0,82 |
| r07 | 2,00 | 3,25 | 2,99 | +0,99 |
| r08 | 1,10 | 1,35 | 1,29 | +0,18 |
| r09 | 1,64 | 2,46 | 2,27 | +0,63 |
| r10 | 1,78 | 3,20 | 3,05 | +1,28 |
| r11 | 1,56 | 2,86 | 2,90 | +1,34 |
| r12 | 1,51 | 2,19 | 2,01 | +0,50 |
| **moy.** | **1,76** | 2,58 | **2,46** | **+0,70** |

**Faux : « grain non <= v42 sur 5 robes ».** Sur ma metrique c'est **12 robes sur 12**, jusqu'a +1,3 (r10, r11, r07). La mesure du producteur sur le flanc n'est pas celle
que j'utilise depuis v41. En @4x natif : 0,91 -> 1,23. Detail haute frequence du corps (variance du Laplacien @2x) 547 -> 462 : un peu plus doux que v42.

## Artefacts de particules [MESURE + OEIL]

- Pixels semi-transparents isoles a plus de 3 px du corps, moyenne par cellule @4x : v42 **0**, v5 **0**, v6 **106** ; duvet 2-8 px autour du corps : v42 1, v5 1, v6 **368**.
- A x6 [OEIL] : contour effiloche, quelques poils fins qui depassent (oreille, dessus de tete r10 NE : « houppette » parasite ; r08 haut du crane), taches
  sombres semées sur le blanc de r01 (poussiere/poils sombres : credible mais bruyant). Pas de halo ni de points flottants nets, pas de silhouette cassee.
- Aucun artefact a 100 %.

## Robes, veau, tetee, animation [MESURE]

- Robes distinctes a 100 % : paires < 25 de distance de couleur : v42 **4**, v6 **6** (r05/r09 **7** [v42 : 13], r10/r11 14, r01/r03 17, r02/r04 18, r03/r04 24).
  Je compte **10** robes distinguables, pas 11 : r05 (saumon) et r09 (acajou) se confondent plus qu'avant.
- Veau : 12 robes. Paire biberon : 12 robes.
- Tetee (min sur 12 robes, px@1x) : bouche 12,0 / 11,8 / 11,3 / 11,5 ; machoire 8,1 / 6,5 / **5,7 (SO)** / 7,8 : >= 5,7 partout.
- Marche : IoU consecutif min 0,797 (v42 0,790), saut de centroide 1,6, scintillement 2,5 (v42 2,3) : pas d'artefact.
- Couchee, veau, paire : propres [OEIL, `regression_v42_haut_v6_bas.jpg`].
- Ancrage v42 -> v6 : centroide <= 1,2 px@2x, pied bas <= 1 px, 0 cellule coupee (6 poses comparees sur 9 : recule/traite/leche absentes de ma copie v42).

## Le modele 3D dans la laiterie (instancie directement)

- La scene est vue a ~28 px/m (1x) ou 56 px/m (2x) : un poil de 9 mm = **0,25 px a 1x, 0,5 px a 2x**. Le poil en particules ne peut pas se lire dans la scene.
  Le gain reel en scene viendra de la tete, de l'oeil et du volume (ischions, thorax), pas du poil.
- Option `WSE_POIL=cartes` (6000 meches cuites, quadrilateres 3 cm x 1,7 cm, 2500 pour le veau) [lecture du code] : meches 3 x 1,7 cm = **~0,8 x 0,5 px a 1x, ~1,7 x 1 px a 2x**.
  [HYPOTHESE, non rendu] : a l'echelle de la scene l'effet est un grain/duvet de contour supplementaire, avec le risque de rendre le grain (deja > v42) plus visible
  et de lisser le contour de maniere instable d'une instance a l'autre ; 6000 quads x 92 vaches = ~1 M triangles partages, cout non nul. **Ne vaut pas le coup en scene standard.**
  Utile seulement si le jeu offre un zoom camera >= 3x (alors meches 2-3 px) ; a tester avant de l'activer.
- Je n'ai rien rendu en scene (consigne : ne pas lancer de rendu) : **le jugement « scene » est une extrapolation des sprites + de l'echelle**.

## Defauts classes

1. **(Majeur) Pas de realisme visible a 100 %** : poil sous-pixel, silhouette quasi inchangee (93 %), differences d'une vache a l'autre quasi nulles.
2. **(Majeur) Grain en hausse sur 12/12 robes** (moy. 1,76 -> 2,46, jusqu'a +1,34), contraire a « zero grain » ; le producteur sous-declare (5 robes).
3. **(Moyen) Poils isoles et duvet de contour** (106 px isoles et 368 px de duvet par cellule contre 0), houppettes parasites (oreille / crane) a x6.
4. **(Moyen) Robes** : r05 saumon/r09 acajou plus proches qu'avant (7) ; 10 robes distinctes ; r05 toujours uni, rouan non lisible.
5. **(Moyen) Bosses d'epaule/hanche reapparues** sur robes unies (r12, r10) apres avoir ete lissees en v42.
6. **(Mineur)** Torsion presente mais discrete ; museau « humide » = simple reflet ; museau/oeil toujours stylises (cartoon realiste).

## Ce qui manque pour le realisme vrai sur telephone zoome

- Poil visible a l'echelle ou la camera zoome : si le jeu zoome, il faut des meches de 1-2 cm sur le contour et une carte de rugosite par region, pas de grain.
- Silhouette dessinee d'apres vraie anatomie holstein : colonne, bassin et ischions marques, flanc creux, jarret, pli de peau au cou, fanon, pis volumineux ; ecarts reels entre vaches (jusqu'a 10-15 % de longueur et de hauteur).
- Tete : proportions plus fines du chanfrein, oeil enfonce avec cornee humide, narines profondes, levres, oreilles mobiles.
- Reduire le grain (cible <= 1,8) ; supprimer le duvet de contour.
- Mouvements : torsion et respiration sur toutes les poses, y compris la marche.

## Non mesure

Rendu en scene reel (laiterie) avec WSE_POIL vide ou cartes, temps de rendu, perception de Remy.
