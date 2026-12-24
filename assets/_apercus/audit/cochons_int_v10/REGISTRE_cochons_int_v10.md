# Registre producteur - cochons int v10 (retour Remy : portes/fenetres absentes, Velux, comportement des porcs)

int v9 intacte. Fichier `pilote/ferme_cochons_int_v10.png` (+ `_meta/ferme_cochons_int_v10_avant_etalonnage.png`, `_decor_seul.png`, `.json`, `_regles.txt`). Scripts `int10_*.py`, `ouvertures_porcs.py` (liste unique des ouvertures, partagee avec l'ext v11), `verifier_int_v10.py`. Tuiles x2 + crops lus. Verdict a l'auditeur independant.

Inventaire des ouvertures lu sur ext v10 (face avant v=43, reperes tous les 4 m) puis reporte a l'identique (u interieur = u ext - 4) :

| Ouverture de l'ext | Jumelle dans l'int v10 |
|---|---|
| fenetre haute u ext 14,5-15,9 et 28,4-29,9 (z 2,2-3,0) | fenetres u int 10,5-11,9 et 24,4-25,9 : cadre blanc, vitrage translucide, pan de mur en transparence |
| porte de service double u ext 22,0-24,6 et 33,1-35,8 | portes u int 18,0-20,6 et 29,1-31,8 : montants, linteau, deux battants entrouverts, seuil, bande de jour, bloc « sortie » vert |
| porte du quai u ext 43,3-47,8 (4,5 m) | portique du quai recale sur u int 39,3-43,8 (etait 40,0-44,5), pont de quai suit |
| trappe du pignon u ext 52 (v 41,0-42,5) | porte du couloir u int 48, v 14,0-15,5 (inchangee) |
| Velux x4 (ext u 14/23/32/41, v 39,1) | 4 taches de soleil chaud au sol (alignees sur les Velux, decalees par le rayon), visibles aussi sur les porcs |
| murs nord et ouest (invisibles de l'ext) | 4 fenetres hautes au nord, 2 a l'ouest (jour froid au nord, soleil a l'ouest), 2 trappes de sortie vers le parc (nord), porte double u=0 existante |

| Defaut (retour Remy) | Traitement | Resultat |
|---|---|---|
| « on ne voit pas les portes cote nord / sud, seulement 2 a gauche » | portes de service, fenetres, quai, pignon, fenetres et trappes du mur nord, fenetres ouest ; la face avant (mur coupe a 0,5 m) recoit un voile quasi transparent a sa hauteur reelle avec lisse et poteaux tous les 5 m, pour que portes et fenetres y tiennent | V22a-f : chaque porte / fenetre de l'ext a sa jumelle (axe +-0,1 m) |
| pas de lumiere des ouvertures | taches de lumiere projetees au sol (Velux, fenetres sud / ouest chaudes, fenetres nord froides), majoration locale + dominante | V23 : 4 taches = 4 Velux |
| porcs tous au meme endroit, pas a l'auge | 4 mangeurs en file, tete dans l'auge (pose « manger »), 0,95 m d'ecart ; 1 buveur par enclos (+1 qui attend dans la moitie des enclos) ; le reste couche / debout / en marche, loin de l'abreuvoir ; parc de tri : 2 mangeurs par sous-enclos | V24 : 47 % a l'auge (mesure sur la meta), 11 % a l'abreuvoir, max 1 buveur par enclos |
Verification : `verifier_int_v10.py` = regles v5-v9 + V22-V24, tout OK ; `auditer_tuiles.py` : blobs 5 (3 suspects : mangeurs vus de dos cote a cote), doublons 0 ; plage_dynamique 0,619 (v9 : 0,622).
Defauts restants : les fenetres de la face avant sont des vitrages « fantomes » dans un mur coupe (convention de coupe, pas un mur plein) ; taches de lumiere en post-traitement 2D (ne s'arretent pas aux cloisons) ; la plage 0,62 reste en categorie B ; la porte du quai a ete deplacee de 0,7 m pour coller a l'ext (mesure a +-0,5 m, camion devant) ; 47 % de mangeurs est en haut de la fourchette demandee (40 %).
