# Audit independant : vaches v7 (commit b1c40e9, module blender_vaches_v7.py)

Auditeur independant : je n'ai pas fait ces sprites et je ne les corrige pas. Re-mesure sur les PNG de `wall-street-empire/assets/vaches_v7/`, comparaison v42 / v61 / v7 a robes et poses egales, gris (60,64,72), 100 %, 300 % (@4x x0,75) et x6-x9 pour les tetes. [MESURE] = script, [OEIL] = regard, [HYPOTHESE] = non verifie. Preuves : `audit_vaches_v7_auditeur/`.

## Verdict : AVEC RETOUCHES MINEURES (aucun bloquant pour un rendu laiterie v7)

v7 corrige les deux defauts de v61 (levre flottante, oeil sphere blanche), supprime le vinyle, restaure le rouan et ajoute un debut d'anatomie. Le gain anatomique est un indice, pas un remodelage. Le rendu final de la laiterie peut partir avec VMOD=blender_vaches_v7 ; une v7.1 n'est pas necessaire avant, seulement apres si on veut aller plus loin (voir fin).

## (1) Levre : plus aucune piece flottante sur les sprites

[MESURE] composantes connexes @4x, alpha > 128, fragment >= 6 px, TOUTES les cellules de l'index (2 160 cellules : toutes poses, 8 directions, toutes frames, 12 robes, veaux, paire biberon), meme script sur v61 et v7 :
- vache debout : v61 **32/192 cellules** avec fragment (mediane 36 px) -> v7 **0/192** ;
- veau marche : v61 120/1152 -> v7 **0/1152** ; veau debout 0 ; veau tetee 0/144 ; paire biberon 0/36 ;
- vache marche 0/288, couchee v61 2/72 -> v7 **0/72**.
Restent 30/72 cellules « mange » et 59/108 « boit » avec de petits fragments (mediane 7-8 px @4x) : [OEIL] ce sont des brins de foin, des gouttes d'eau et un trayon masque par une patte (un fragment de 42 px, vue NO) : effets voulus, pas des levres. `fragments_mange_boit_exemples.jpg`.
- [OEIL] 300 % et x9 de face, de profil, de 3/4 : levre et narines soudees au mufle, mufle propre (`tete_x9_*`).
- Rendus de scene : je ne peux pas mesurer les composantes connexes dessus (les planches du producteur sont des RGB composites sans alpha, et la scene laiterie n'est pas encore rendue avec v7). Sur ces planches [OEIL] aucune levre flottante (scene_tetes_corps_x6). La levre est une piece du rig « tete » dans le module 3D ([MESURE] lecture du code : `fixe_levre`) ; [HYPOTHESE] elle sera soudee aussi en 3D directe. A reverifier sur le rendu int v20/ext v16 (composantes connexes sur la couche vaches).

## (2) Tete / oeil

- [OEIL] 300 % et x9 : l'oeil est maintenant un oeil de bovin : iris brun fonce large, paupiere, petit reflet net ; plus la sphere blanche. Il se lit comme oeil a 300 % et reste lisible a 100 % comme point sombre (planche `tetes_100_v42_v61_v7.jpg`), ce que ni v42 ni v61 faisaient.
- Museau : mufle gris mat, narines nettes, levre soudee ; cohérent de face (S), de profil (E, SE) et de 3/4 (NE) sur 6 robes testees. L'arcade existe mais fait un volume rond ; les cils ne sont pas visibles a cette taille.
- Reste : tete encore simple (crane, joues), oreilles planes, pas de cornes/boutons, regard fixe ; en vue de face l'oeil est petit.

## (3) Pelage

- [MESURE] points brillants isoles en zones lisses (cellules @4x, rangees 2-4, 12 robes) : v42 0,6 / **v61 4,8** / **v7 1,1** par cellule : le vinyle est supprime.
- [MESURE] grain (ma metrique, @2x, 12 robes) : v42 1,76 / v61 1,31 / **v7 1,36** ; v7 est plus bas que v42 sur les 12 robes (r05 4,04 -> 3,09). Nettete des bords de taches (gradient p99) 44,6 / 43,2 / 43,1 ; modelage (DoG) 12,13 / 11,95 / 11,79 ; largeur du bord alpha 1,10 / 1,10 / 1,10 ; duvet 1 px : pas de regression de bord, pas de bavure.
- [OEIL] mat, un peu « peluche satinee » a 300 % ; pas de pelage reel. L'aspect plastique est parti.
- **Rouan r05** : [MESURE] couleur moyenne haut du corps v42 (149,108,94), v61 (164,118,108), **v7 (152,102,84)** : v7 est revenu au brun-orange de v42. [OEIL] (`rouan_r05_v42_v61_v7.jpg`) fine granulation sel-poivre visible a 300 % : c'est un rouan, plus du rose.
- **Robes** : [MESURE] paires de couleur < 25 : v42 4 (r05/r09 6, r10/r11 14, r01/r03 15, r02/r04 18), v61 4 (dont r09/r12 10), **v7 3** (r10/r11 18, r01/r03 21, r02/r04 22). r05/r09 27 et r09/r12 27 sont limites (seuil 25) mais distinctes a l'oeil ; r05/r12 54. Derive de couleur v42 -> v7 : 3 (r08) a 36 (r09), r09 plus rouge. 12 robes lisibles a 100 % et plausibles (`phone300_*`). Remarque : les robes deja posees dans des scenes ont change de ton (r09, r12).

## (4) Anatomie : un indice net, pas un remodelage

[OEIL] 300 % et x6 (`corps_300_*`, `croupe_x6_*`) :
- Visibles vs v61/v42 : pointes de hanche saillantes, ischions, pis plus gros avec trayons, jarret avec angle, boulet legerement marque, tache de queue plus nette, dos plus anguleux. Le dos ne ressemble plus a un tube lisse.
- Pas visibles a x3 : fanon (code ajoute, aucune lecture sur les vues de face), onglons (detail 2-3 px), cotes.
- Defaut : les hanches saillantes font parfois un decrochement angulaire (r12 E : marche « boite » au-dessus de la croupe) ; a 100 % ca passe pour une hanche, a 300 % c'est un peu trop carre. Queue longue et raide.
- Veaux : [OEIL] corps inchanges par rapport a v61 (oeil plus sombre seulement) ; 12 robes distinctes.
- [MESURE] individualisation conservee : IoU meme gabarit E v42 0,896 / v61 0,763 / **v7 0,772** (SE 0,787, min 0,682).
- [MESURE] ancrage : ligne basse - y patte (E) -1,8 a +0,2 px @2x (v42 -2 a 0) ; decalage pieds v7 vs v42 <= 2 px @2x, vs v61 <= 1 px ; (136,144) inchange. Centroide v7 vs v61 <= 1,6 px ; vs v42 jusqu'a 4,0 px (r11) : c'est la masse du corps (aire v7/v42 0,91 a 1,10), pas un decalage d'ancrage.
- Marche : [MESURE] metadonnees d'appui des pieds identiques a v61 (pente x/frame -6,15 en E, residu max 0,13 px sur les pattes en appui) : pas de patinage nouveau ; [OEIL] pas de regression de pose.

## (5) Regressions

- Tetee veau : [MESURE] amplitude machoire - bouche NE 7,8 / SE 10,9 / SO 10,9 / NO 8,0 px @2x (>= 5,7), identique a v61 ; diff de pixels autour de la bouche entre frames 48,5 / 56,3 / 55,4 / 70,3 (v61 49,6 / 56,1 / 55,0 / 71,4) : animation conservee. Paire biberon presente (r01, r07, r10), 0 fragment.
- Couchee, boit, mange, marche (r01/r10) : [OEIL] poses identiques a v61 (`poses_300_r01_r10_v61_v7.jpg`), plus mates. Le membre anterieur releve de la couchee est herite depuis v6.
- Poses non regenerees : l'echantillon v7 ne contient que r01/r07/r10 pour marche/couchee/boit/mange (comme v61). Les 9 autres robes n'existent pas pour ces poses.
- Particules : aucune (duvet 1 px). Outils de controle du producteur (`cc.py`, `m7.py`) : meme logique que mes mesures ; je n'ai pas relance leurs rendus.

## Ce que la planche du producteur a pu rater

- Le decrochement angulaire de la hanche (r12) ; la couleur de r09 et r12 qui bouge de 28-36 en RGB ; les robes r05/r09/r12 a 27 de distance (borderline) ; le fanon et les onglons invisibles a x3 ; veau inchange ; les vues de scene sont des composites : pas de verification par alpha en scene.

## Defauts classes

Bloquants : aucun.

Mineurs :
1. Hanches/croupe un peu carrees a 300 % (r12 notamment).
2. Fanon, onglons, cotes non lisibles a x3 ; veaux non remodeles.
3. r05/r09 et r09/r12 a 27 de distance couleur (limite).
4. Queue longue et raide ; oreilles planes ; pelage sans micro-texture reelle (mat).
5. Poses couchee : membre releve etrange (herite).
6. Scene non verifiee en composantes connexes ; a faire sur le rendu v7.

## Le gain justifie-t-il le rendu final avec v7 ?

Oui. Gain reel et mesure sur les trois points qui comptaient : levre (32/192 -> 0), oeil (sphere blanche -> iris), vinyle (4,8 -> 1,1) ; rouan restaure ; aucune regression d'ancrage, de tetee ni de marche. Lancer le rendu laiterie avec VMOD=blender_vaches_v7. Faire ensuite la verification connexe sur le rendu (couche vaches) et lire les tetes a x3. Une v7.1 serait pour : hanche moins carree, remodelage des veaux, fanon/onglons plus gros, queue plus souple, oreilles avec volume. Pas bloquant.

## Montrable a Remy ?

Oui pour la comparaison v61/v7 : `phone300_SE_r01_r05_r10_v42_v61_v7.jpg`, `tete_x9_SE_v42_v61_v7.jpg`, `croupe_x6_v42_v61_v7.jpg`, `rouan_r05_v42_v61_v7.jpg`. Dire que l'anatomie est un debut, pas un remodelage complet. Decision esthetique a Remy.
