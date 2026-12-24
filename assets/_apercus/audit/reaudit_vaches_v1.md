# Re-audit independant acteurs VACHES 3D v1 (026bb93) : `wall-street-empire/assets/vaches_v1/` (index.json, @1x/@2x) + planches

[MESURE] = script numpy sur les atlas (gris 226 pour l'oeil) ; [OEIL] = lecture a 100 % / 200-500 % des 12 robes, de chaque pose et chaque direction ; [PROD] = donnee de l'index.json que j'ai reverifiee dans les pixels (sabots sombres : ecart <= 2 px @2x). Preuves JPEG dans `reaudit_vaches_v1/`.

## Verdict par pose / espece
| Pose | Verdict | Raison principale |
|---|---|---|
| vache debout (8 dir, 2 fr) | LIVRABLE | dos plat mais correct ; 14 % de la silhouette bouge entre frames (corps 2-4 px) |
| vache mange (4 dir, 4 fr) | A CORRIGER LEG. | machoire/tete : bouche bouge de 2,0 px @1x ; 6 % des pixels changent ; frames quasi identiques ; ~ identique a `boit` |
| vache rumine (3 fr) | LIVRABLE (reserve) | tete relevee, 14,5 % de pixels changent, bouche 1,7 px @1x : lisible mais discret |
| vache couchee (2 fr, 1,5 fps) | A CORRIGER LEG. | **aucune respiration lisible** : bord haut du corps decale de 0,0-0,12 px @2x, aire +- 0,3 %, 0,8 % de pixels changent |
| vache boit (3 fr) | LIVRABLE | tete basse, 2,3 px @1x ; ne se distingue de `mange` que par le decor |
| vache marche (8 dir, 6 fr, 6 fps) | A CORRIGER LEG. | **pattes avant : saut de +39 a +41 px @2x (0,7 m) en UNE frame (f3->f4) puis tenue 2 frames** ; pattes arriere correctes |
| vache recule (8 dir, 4 fr, 4 fps) | LIVRABLE | pied pose a vitesse constante 11,5 px/frame, pas de patinage, jambe en l'air 2x la vitesse du corps ; boucle sans couture ; tete pendante basse (mineur) |
| vache traite (2 fr) | LIVRABLE | tubes = fines lignes bleues a peine lisibles a 1x (mineur) |
| vache leche (3 fr) | LIVRABLE | langue rose visible, 2,6 px @1x ; tete SO brouillonne (rayures) |
| veau debout / tete levee / couche / marche | LIVRABLE | proportions 1,1 m ok, marche : appui 8,7 px/frame constant sans patinage |
| veau tete_biberon (3 fr, 5 fps) | A CORRIGER LEG. | tetee : bouche 2,1 px @1x ; se lit seulement dans la paire |
| paire veau + eleveur au biberon | A CORRIGER | eleveur penche EN ARRIERE (tete renversee, bras tendus, biberon au museau 0,8 m) ; a l'angle NO on voit le dos du buste, tete cachee |
| eleveur_biberon (2 poses, 8 dir) | A CORRIGER | **les 2 frames sont IDENTIQUES dans les 16 cas (biberon et seau)** : humain fige, pas d'animation ; torse incline de facon bizarre (SE, SO, O) |

## Mesures cles
- Fichiers : 18 entrees, 12 robes, 8 ou 4 directions, **0 cellule vide, 0 contact avec le bord de cellule** [MESURE]. Pieds sur l'ancre (136,144) : moyenne des 4 sabots a +- 2,5 px @2x, bas de silhouette = sabot le plus bas -0,8 px (toutes poses, sans exclusion de direction/frame) [MESURE].
- Echelle : dos a 1,46-1,52 m (ligne de dos plate +- 0,04 m : pas de garrot ni de bassin, aspect « gonfle » confirme), longueur 2,62 m avec tete et queue (corps ~2,4 m) [MESURE]. Nettete @2x : gradient 10,5 (vache) vs 7,4-12,2 (humains_v2) : pas plus flou que les humains livres [MESURE].
- 12 robes : **silhouette strictement identique (IoU 1,000)** : un troupeau de clones differencies par le pelage seul. Pelages distincts a l'oeil ; 2 libelles faux : r12 « Montbeliarde foncee » (luminance 140) est PLUS CLAIRE que r11 (126) ; r06 « selle blanche » = corps blanc a croupe noire. r01/r02/r07/r08 (35-66 % de noir) se ressemblent a 1x.
- Marche : vitesse du pied pose 14,4 px/frame = **1,54 m/s** (a caler sur la vitesse de deplacement, rapide pour un couloir) ; recule 0,82 m/s ; veau 0,78 m/s. Torse stable (+- 1 px, rebond 3-5 cm), couture de boucle normale [MESURE].
- Marques : 0 pixel jaune (pas de boucle d'oreille), aucun texte/logo [MESURE + OEIL]. Tete : coin allonge, oreilles = lames plates, oeil = point ; vue de face le crane est une planche etroite ; coutures blanches a la base de l'oreille (4x) [OEIL].
- Vs vaches actuelles (comparatif) : nettement mieux (volume, ombre, 8 directions) ; a 1x (67 px) lisible ; plus sombres/moins contrastees que les aplats vectoriels.

## 6 lignes
1. VERDICT GLOBAL : A CORRIGER LEGEREMENT ; utilisable pour la laiterie tel quel, 1 correctif de marche + 3 de vie conseilles. Fichiers sains (0 cellule vide/coupee, pieds sur l'ancre a +-2,5 px, dos 1,5 m, longueur 2,4 m).
2. Marche : appui sans patinage a 1,54 m/s (a caler), mais pattes avant en saut de 0,7 m en une frame puis tenues (f3->f4, mesure dans les pixels) ; recule et marche du veau propres.
3. Vie : mange/boit/rumine/lèche ne bougent que de 2 px @1x ; couchee ne respire pas (0,1 px) ; debout/traite oscillent de 2-4 px : « vraie vie » insuffisante au 1x.
4. Anatomie : 4 pattes, pis, queue, 4 poses de tete lisibles ; mais dos plat (+- 4 cm), tete en coin avec oreilles-lames et coutures, 12 robes = meme silhouette (clones) ; 2 libelles de robe faux (r12, r06).
5. Veau/eleveur : la tetee ne se voit que dans la paire (2 px) ; l'eleveur est fige (frames identiques 16/16) et penche en arriere, tete renversee ; a corriger avant d'etre place dans la nurserie.
6. Qualite vs actuel : nette amelioration (gradient comparable aux humains_v2, 0 marque) ; a 100 % le modele est « gonfle » et la tete simplifiee, comme annonce par le producteur.
