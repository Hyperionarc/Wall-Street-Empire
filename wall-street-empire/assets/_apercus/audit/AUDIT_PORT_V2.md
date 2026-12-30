# AUDIT INDEPENDANT : Port v2 (?port=v2, branche port-v2-blender, commit 6e0e285)

Auditeur : agent independant (n'a pas produit les images, ne modifie aucun fichier du jeu). Critere unique : « credible face a un jeu AAA actuel (Anno 1800, Cities: Skylines II) », pas « mieux que la v1 ».
Pieces lues : planche.png (2572x5928), apres_navire_z0.8/z1.5, apres_quai_z0.8/z1.5 (100 % puis crops x3 et x8, PIL, TMPDIR=/dev/shm), sprites assets/port_v2/ (porte_conteneurs, portique_a3, camion, cavalier, reach stacker), code d'animation `game.template.html` l.19864-20120, 20856, `tools/factory_ai/blender_port.py` (en-tete).
Limites : captures statiques d'une session headless, un seul instant par vue ; le MOUVEMENT n'est PAS jugeable visuellement (uniquement par calcul sur le code) ; `metriques_aaa.py` non lance (pas de capture 1280x800 de reference sur le meme cadre) ; pas d'acces au Mac.

## 1. Notes /10 par element (critere AAA)

| Element | Note | En une phrase |
|---|---|---|
| Coque du navire (forme, flottaison, bordé, bulbe) | **4** | Barge a etrave verticale, bordé quasi invisible, « bulbe » = pastille rouge collee, ruban d'ecume blanc dessine. |
| Chateau / superstructure | **4,5** | Lisible mais boite a grille de fenetres noires identiques, rambardes en plaques translucides, pas de ponts ni ailerons, cheminee jouet. |
| Eau / reflets / sillage | **3** | Tuile d'arcs blancs repetee (motif vu partout), aucun reflet du navire ni du ciel, sillage absent, ombre du navire = grosse tache dure. |
| Conteneurs (palette, texture) | **6** | Meilleur element : nervures, palette sourde credible, coins. Mais zero usure, zero marquage, zero porte lisible. |
| Empilement / alignement sur les baies | **4,5** | A bord : rangs propres. Au parc : hauteurs aleatoires, 20' et 40' melanges dans le meme tas, pas d'allees ni de baies lisibles. |
| Portiques | **5** | Treillis honnetes de pres ; en jeu, 4 fleches grises se chevauchent sur fond gris clair = brouillon de poutrelles illisible a z0.8 ; jambes « beton » blanches, pas de cabine, pas de rails, pas de feux. |
| Parcs a conteneurs (au sol) | **4** | Enormes dalles grises vides a croix blanches (≈ 50-60 % de l'ecran a z0.8), puis mur de conteneurs en vrac a leur bord. |
| Camions / engins | **3** | Jouets : cabine = cube orange sans pare-brise, roues cylindres, cavalier « Lego », reach stacker flou. Ouvriers = batonnets de 3 px. |
| Petrolier / raffinerie | **3** | NON refaits : petrolier a l'ancien style sature (coque rouge), absent des captures z0.8/z1.5 ; raffinerie lisse low-poly ; « pontons » = cubes gris flottant sans lien. |
| Coherence de style avec la ville | **4** | Deux langages : port Blender sourd et desature vs ville/terrain/petrolier/vegetation pastel. Deux navires identiques en clone. |
| Lisibilite a l'echelle du jeu (z0.45-0.8) | **4,5** | Le navire se lit ; le portique non (gris sur gris) ; masse de conteneurs en bouillie ; plus de repere de couleur (le rouge v1 servait de repere). |
| Mouvement (par calcul uniquement) | **6,5** | Chiffres justes en metres-monde (voir §3), mais artefact d'echelle et risque de port « mort ». Non juge a l'oeil. |

Note globale d'ensemble : **4,3 / 10**. Un cran au-dessus de la v1 ne suffit pas : ce n'est pas Anno 1800.

## 2. Huit defauts majeurs, classes

1. **Eau (E3 = C, critique).** Surface = un aplat bleu + une tuile d'arcs blancs identiques repetee (visible a z1.5 sur toute la moitie droite de `apres_navire_z1.5`, y 300-650). Aucun reflet de la coque ni du chateau, pas de sillage ni d'ecume reelle autour de l'etrave, ombre du navire projetee sur l'eau en gros blob a bords durs (≈ 400 px de long a z1.5). Anno/CS2 : reflets, vagues, ecume : c'est le premier element qui fait « maquette ».
2. **Coque (critique).** Crop x3 de l'etrave : etrave quasi verticale sans evasement ni livet, pont d'etrave plat, bordé = a-plat bleu-nuit avec lignes de joints a peine visibles, pas d'ecubier/ancre/numero/tirant d'eau. Le « bulbe » est une pastille brun-rouge collee a l'avant de la quille, sans lien de forme avec la carene. La ligne de flottaison est un ruban blanc ondule dessine (bords en escalier a 300 %), pas une intersection coque/eau. Poupe : caisson plat, ni helice, ni gouvernail. Lecture : une barge de 3 rangs de large, pas un porte-conteneurs. L'echelle 0,5 est avouee dans `blender_port.py` (« cargo de 140 m dessine sur 72 m »).
3. **Echelle heterogene port/ville (majeur, regle F+10, B1).** Tout le port est a l'echelle 0,5 mais l'ouvrier est a l'echelle de la ville : mesure a z1.5, ouvrier ≈ 14 px pour un conteneur de ≈ 15,7 px de haut → rapport 0,89 au lieu de 0,68 reel, soit ×1,3 (un ouvrier de 2,3 m a cote d'un conteneur de 2,59 m). Navire de 3 rangs de large = feeder jouet, pas le « porte-conteneurs » annonce.
4. **Camions / engins / humains (critique AAA, note 3).** Sheet des sprites : camion a cabine-cube orange sans vitre ni calandre, chassis = plaque, cavalier de parc = portique bleu en briques, reach stacker flou a 100 % (checker visible dans les conteneurs), ouvriers = 3 aplats de couleur. Impossible d'etre pris pour un jeu AAA a zoom 1,5, et on les voit parce que ce sont eux qui « vivent ».
5. **Portiques (majeur).** A z0.8 et z1.5 (`apres_quai_*`), 4 flèches de 70 m se croisent au-dessus du navire et de son chateau : enchevetrement gris moyen sur dalles gris clair, contraste faible, silhouette perdue (A1/A2). Jambes blanches a texture de beton, pas de cabine de manoeuvre, de chariot visible, de rails ni de feux ; les 4 portiques sont identiques et exactement alignes. La v1 rouge avait au moins une silhouette repere ; la v2 l'a perdue.
6. **Parcs a conteneurs et sol (majeur, G2 = C, B4).** Hauteurs de piles aleatoires, 20' et 40' empiles ensemble, chevauchements (crops `yard`, `quayyard`), pas d'allees de circulation ni de numeros de baies ; a cote, des dalles grises de ≈ 300 px de cote **vides** (croix blanches seules). Un terminal AAA est dense et organise, pas vide + bouillie.
7. **Petrolier et raffinerie non refaits (majeur, H1).** Aucun sprite petrolier/raffinerie dans `assets/port_v2/`. Le petrolier (z0.45) garde sa coque rouge saturee et son pont brouillon, style different du porte-conteneurs navy ; il est **absent** des captures `apres_petrolier_z0.8/z1.5` et du cadre pétrolier de la planche (a verifier : simple phase du cycle ou regression). Les « pontons » du terminal sont des cubes gris isoles dans l'eau sans passerelle = objets flottants (regle F+2, critique si confirme en jeu).
8. **Aucune patine, aucun micro-recit (C2, G1 = C).** Conteneurs tous neufs, sans rouille, bosses, logos, portes ; deux porte-conteneurs identiques (meme sprite, meme cargaison, visibles ensemble en `ensemble_z0.45`) ; pas de grues mobiles secondaires, de camions-citernes, de signaleurs, de bollards avec amarres, de remorqueurs, de ciel dore ; palette uniformement terne (le « desature » est devenu « boueux »).

## 3. Mouvement : calcul sur le code (pas de jugement visuel)

Source : `PQ` (l.20027), `PY_SH`, `PV2_TRK`, ships (l.20856). 1 case = 10 m de monde.
- Navire : V0 = 0,2 case/s = 2,0 m/s = **3,89 nœuds** : exact. Giration R = 18 cases = 180 m a 2 m/s → 0,64 °/s : coherent. Accostage lateral 6 cases en 150 s = 0,4 m/s : realiste. **Mais** l'objet est dessine a 0,5 : porte-conteneurs reel de 140 m affiche ≈ 72 m. Vitesse par longueur de coque : l'ecran montre 1 longueur de navire par ≈ 27-36 s, le reel (140 m, 2 m/s) 70 s → perception ≈ **7-8 nœuds equivalents**, pas 3,9. Corriger = vitesse ×0,5 en cases/s ou echelle des objets.
- Portiques : MV = 129 s/mouvement = **27,9 mouvements/h** par portique : conforme aux 25-35 reels. 5 mouvements par portique et par phase (MOVES = 5), 3 portiques = 15 conteneurs par decharge sur un navire de ≈ 72 emplacements (6×3×4) : le navire repart visuellement presque identique.
- Camions : ≈ 0,55 case/s = **5,5 m/s** (≈ 20 km/h) : conforme pour un quai. Meme artefact d'echelle : camion dessine a 0,5, perception ≈ 40 km/h.
- Escale complete : 2572 s ≈ **43 min de temps reel** si l'horloge n'est pas acceleree avec le jeu (non verifie : l'animation lit `now` du rendu). Un conteneur bouge toutes les 2 min a l'ecran et le navire parcourt ≈ 8 px/s a zoom 1. Risque inverse du reproche du client : port « mort », rien ne se passe sous les yeux du joueur. A tester a la main a x1, x2, x3.
Verdict mouvement : valeurs physiques justes, mais calibrees en metres-monde et non en perception ; Anno/CS2 compriment le temps pour que le port vive.

## 4. Preuves chiffrees / crops

- Crops : etrave `apres_navire_z1.5` (300,380,700,680) x3 ; chateau (780,0,1120,330) x3 ; flanc (550,250,950,500) x3 ; portiques `apres_quai_z1.5` (250,0,650,300) x3 ; pont du navire (560,330,960,600) x3 ; parc (60,330,460,620) x3 ; ouvrier (1000,60,1080,130) x8 ; engins sheet 2752x560 des sprites ; petrolier planche (1290,2570,2572,3380).
- Rapport ouvrier / conteneur 0,89 (cible 0,68, plage 0,7-1,4 × reel → limite haute 1,3).
- Recette §3 / §7 / §9 : F+1 ok ; F+2 douteux (pontons cubes) ; F+3 ok ; F+4 ouvriers = poses figees ; F+6 camions : une cabine ok mais forme jouet ; F+8 FAUX (patine nulle, clones) ; F+10 echelle FAUX (×1,3). AAA : C sur E3★, C2★, G1★, F2★ (ouvriers non actifs lisibles), A2, G2 → note ponderee estimee < 2,0 = **insuffisant**.
- Ce que je n'ai pas pu verifier : l'aspect du sillage en mouvement, le tangage reel, la nuit (calque d'emission D4 absent des assets : pas de fenetres allumees), l'etat « chantier ».

## 5. Verdict

**A REFAIRE** (pas « avec retouches », pas livrable).
Ce qui est a garder : conteneurs (texture + palette), principe de chateau, cadence des portiques, vitesses en metres-monde.
Ce qui bloque : eau, coque, engins/humains, lisibilite des portiques, parc et sol vides, petrolier/raffinerie, patine, echelle. Priorites de refonte : 1 eau (reflet + ecume + sillage anime) ; 2 coque (etrave evasee, bulbe reel, tirant d'eau, ligne de flottaison par transparence de l'eau) ; 3 engins et ouvriers (modeles et taille) ; 4 contraste/silhouette des portiques (couleur repere, 2 modeles) ; 5 densite et ordre du parc ; 6 re-rendre petrolier/raffinerie ; 7 patine ; 8 recalage echelle/vitesse perçue.
Le client a ecrit « pas realiste » : la v2 corrige la rapidite, mais ne repond pas a « pas realiste » sur la forme, l'eau, les engins et l'echelle.
