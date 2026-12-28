# Audit independant : laiterie int v18 / ext v14 (producteur abaa8bae, commits 277d452 + fde079c)

Auditeur independant : je n'ai ni fait ni corrige les images. Compositing sur gris (60,64,72), lecture a 100 % et 300 % (crops 1x agrandis x3, pris dans les @2x). Etiquettes : [MESURE] = script, [OEIL] = regard, [HYPOTHESE] = non verifie. Preuves : `audit_laiterie_v18_v14_auditeur/` (JPEG, avant a gauche = v17/v13, apres a droite = v18/v14).

## Verdict : LIVRABLE AVEC RETOUCHES

- Scene + foin/litiere/fumier/ensilage/balles : nettement mieux que v17, aucune regression. Montrable.
- Vaches v6 : progres modeste, pas final (attendre v6.1). Ne pas montrer les vaches de pres comme "resolues".

## (1) Foin, litiere, fumier, ensilage, balles : visiblement plus realistes, plus de "boudin" (sauf 2 restes)

[OEIL] 100 % et 300 % (A, B, C, D, J, N, O, P) :
- Foin des tables : brins fins orientes, melange paille/foin, bord irregulier, fin de table avec ensilage vert. Fini le boudin jaune lisse de v17. [MESURE] variance du Laplacien sur la boite de table : 538 -> 1242 (x2,3) ; litiere nord-est 155 -> 356 (x2,3) ; ensilage ext 312 -> 540 ; balles remorque 290 -> 403. Temoin mur nord 14 -> 14 (inchange). Boites posees a la main : ordre de grandeur, pas precision.
- Litiere des logettes et de la nurserie : paille eparse sur dalle, creux plausibles ; sur la nurserie la litiere ne gagne pas en variance ([MESURE] x1,0) mais le rendu paille se voit a l'oeil.
- Fumier : galettes rondes separees, au lieu des blobs fusionnes (le "Mickey" de v17/v18_tests est regle). Reste : galettes toutes du meme brun sombre, sans reflet ni paille collee ; semis assez regulier. [OEIL]
- Balles rondes : fils/torons enroules visibles (C, N). Balles carrees (D, J) : texture + brins aux bords, lisibles. Hangar a foin (O) : porte ouverte, balles empilees visibles dedans (v13 : trou noir). Remorque (N) : balles texturees, tracteur inchange. Silos d'ensilage (P) : surface grumeleuse verte, mais bache et pneus restent plats/propres.
- Gradient de consommation : [OEIL] pas visible (le foin des tables est homogene d'un bout a l'autre, avec seulement l'ensilage a une extremite). Pas de foin pousse/etale devant les vaches qui mangent.

## (2) Vaches v6 en scene : mieux que v42 a 300 % ? Un peu, pas assez

[OEIL] x5 (E, F) : pelage legerement plus modele, taches un peu plus organiques, ombre portee et ancrage au sol corrects (0 levitation, 0 chevauchement, controles C1-C3 vrais dans `_meta`). MAIS : l'oeil reste un point blanc, museau/mufle toujours peu detailles, pattes fines et raides, cou/tete en volume simple. Le poil (9 mm = 0,25 px a 1x) n'existe pas a l'echelle de la scene. Meme conclusion que l'audit vaches v6. Pas d'artefact nouveau (pas de halo, pas de maillage visible). Silhouettes toujours rigides en marche. Concentrer l'effort sur v6.1 : taille de tete/museau et oeil, pas sur le grain.

## (3) Regressions vs v17/v13 : aucune

- Int/ext : le plan, les murs et les ouvertures ne bougent pas. [MESURE] re-mesure du contraste des 37 ouvertures (quad projete vs anneau, `ouv18.py`) : valeurs v18/v14 egales a v17/v13 a quelques points pres (ex. E1 17,9 vs 18,4 ; S1 136,2 vs 136,0 ; N1 100,7 vs 100,3 ; FN1 153,1 vs 153,4 ; ext E1 92,2 vs 92,5). Meme coherence que dans mon audit v17/v13 : 37/37, N1-N3 fermees cote int visible comme cote ext. Seules E3 (9,8 -> 12,3) et FE2 (18,2 -> 22,3) bougent, a cause du foin devant.
- Diff pixels v17 -> v18 (@2x) : 4,1 % de pixels >20, 0,5 % >60, concentres sur tables/litieres/balles ; alpha identique (0 px different). Ext : 0,6 %, hangar/ensilage/remorque.
- [MESURE] BFS (`bfs18.py`, meta v18) : humains seuls 0 rupture (rayons 0,3/0,4/0,5) ; vache par vache : 1 rupture par vache "recule" (artefact connu), 76 pour la vache en sortie de carrousel (26,6 ; 47,2), identique a v17 (meme resultat ligne a ligne). `_meta` : C1-C12 OUI.
- [OEIL] Corridors vides, fleches de circulation blanches, bras bleus de traite du carrousel (H) visibles, paire veau + eleveur (I) lisible et degagee, camion-citerne devant la fenetre FA1 (L) inchange (FA1 reste cachee, FA2-FA5 visibles), paddock : 4 robes, 2 abreuvoirs ronds avec foin texture (K).
- Biberon : bouteille toujours illisible a 300 % (inchange).

## (4) Alpha 1,15 / 1,19 : correct, pas un bug

- [MESURE] formule (`auditer_tuiles.py` d_bord_alpha) : ratio = nombre de pixels alpha partiels / nombre de pixels de la couronne de bord de 1 px. Il depasse 1 des que le degrade de bord fait plus d'1 px ou qu'il y a de l'alpha partiel a l'interieur (vitres, grillages). Les "0,295" des tests a 4 echantillons venaient d'un bord quasi dur. Pas de comparaison valable entre les deux.
- Pixels partiels @2x : 11 888 (11 336 en bord, 552 interieurs) ; histogramme reparti (2 527 a<=32, 6 671 entre 33 et 223, 2 690 >=224) : vrai anti-alias progressif, pas d'escalier.
- Halos : pixels alpha=0 de RGB ~noir (luminance moyenne 1,0), pas de matte colore ; RGB des pixels de bord proche des voisins opaques (ecart median 7,1/255 ; p90 26,8 ; >60 : 1,5 %). Composite sur gris, blanc, noir et vert (`alpha_mur_nord.jpg`, `alpha_quai_ouest.jpg`) : bord propre, pas de liseré clair ni sombre. v17 et v18 identiques sur ces mesures.
- Remarque : le detecteur ne detecte pas les halos ; je les ai mesures a part. Petit losange noir au sommet des angles de murs (visible sur les 4 fonds) : present en v17, voulu (chapeau de poteau) ou residu, a confirmer cote producteur.

## (5) 30 blocs mous int : tous des murs lisses = fausses alarmes

[MESURE/OEIL] `M_blocs_mous_30.jpg` : les 30 blocs de 48 px sont sur les faces unies du mur nord (29) et du mur est (1). Par rapport a v17 : 29 communs, 1 nouveau (1248,168, mur est), 2 disparus (912,96 ; 960,72). Aucun sur vache, foin ou litiere. Seul constat esthetique : murs sans salissure ni texture (variance 14), a traiter a part si on veut du "AAA".

## Defauts classes

1. Vaches v6 : oeil/museau/cou/pattes encore simples, poil invisible a l'echelle ; silhouettes rigides (en attente v6.1). [OEIL]
2. Foin des tables : homogene, sans gradient de consommation, pas de foin etale devant les vaches qui mangent. [OEIL]
3. Fumier : galettes uniformes (couleur, semis regulier). [OEIL]
4. Paddock : sol brun plat, sans paille ni fumier ; bache d'ensilage et pneus plats. [OEIL]
5. Murs lisses, bouteille du biberon illisible. [OEIL]
6. Petits : bord clair du sol du hangar ouvert ; losanges noirs aux angles de murs. [OEIL]

## Montrable a Remy ?

Oui pour la scene et le foin, en disant que les vaches sont en attente de v6.1. Images : `planche_avant_apres_v17_v18_100.jpg` (producteur), puis, de mon dossier, `B_tables_centre_17v18_300.jpg`, `C_nord_est_17v18_300.jpg`, `D_balles_se_17v18_300.jpg`, `P_silos_300.jpg`, `O_hangar_300.jpg`. Eviter `E_vache1_500.jpg` / `F_vache2_500.jpg` (limites des vaches). Decision esthetique finale : a Remy.
