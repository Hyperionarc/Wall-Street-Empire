# Re-audit independant laiterie dans l'axe : int v9 + ext v8 (rendu Blender, commit 6fc6b5a)

Etiquettes : [MESURE] chiffre de mon script, [OEIL] lecture visuelle. Images jugees sur gris 226. Je n'ai rien corrige ni genere. Le plan (PLAN_CIRCULATION_LAITERIE_AXE.md) est celui que j'ai deja valide (80/80 logettes aller+retour).

## Verdicts
- **INT v9 : A CORRIGER LEGEREMENT** (0 critique, 2 majeurs, 4 mineurs).
- **EXT v8 : LIVRABLE** (0 critique, 0 majeur, 3 mineurs).

## Interieur v9 (1440 x 720)
Geometrie / echelle (F+1, F+10) [MESURE]
- Pente 2:1 : bord sud (246,513)->(618,699) = 0,500 ; bord est (618,699)->(1366,325) = 0,500. Les coins tombent sur la camera du jeu a 1-6 px.
- Redressement de l'image au sol (z = 0) avec la camera du plan : le cercle du carrousel, les 3 blocs de logettes x 4 rangs, A1/A2, passages, allee de bout et couloirs ouest/sud se superposent au plan (`plan_redresse_image.jpg`). L'image EST le plan : meme emprise (26,8 x 52,8 m), meme echelle.
- Humain : mesure ~32 px pour 30,4 px attendus (1,75 m) ; vache au garrot ~25 px pour 25,2 (1,45 m). Rapport coherent.

Circulation (F+9), mon test sur l'image
- Test pixel direct (obstacles = tout objet non-sol, 10 cm, 4-connexite) : NON CONCLUANT. Instantane vaches comprises : 19 % des cellules des couloirs "aller" occupees ; 53/76 logettes reliees a l'entree sans erosion, 0/76 des 0,15 m (le grain du sol et les ombres de l'image donnent trop de faux obstacles). Je ne retiens pas ce chiffre comme preuve.
- Ce que je retiens : (a) le plan redresse sur l'image montre les memes couloirs de 3,1 m (A1, A2, passages, allee de bout, sortie, ouest, sud), goulot de 1,3 m ; (b) AUCUN equipement statique dans un axe de marche sur l'image redressee (seulement vaches, humains, taches de fumier) ; (c) logettes fermees par les cornadis, les vaches reculent dans A1/A2 puis descendent vers l'allee de bout et les deux couloirs qui se rejoignent devant le carrousel ; sortie par l'ouest. Coherent avec mon BFS 4-connexe sur le plan (0 rupture a 0,3/0,4/0,5 m).
- Aire d'attente : AUCUNE zone cloturee d'attente. Reste neanmoins une zone libre de 87 m2 (disque inscrit 5,4 m, centre u 43,7 v 40,8) au NE du carrousel, avec 3 cubes blancs, sans fonction lisible. Elle depasse mon seuil numerique (>20 m2, >4 m) mais aucune vache n'y est canalisee : mineur (zone morte a meubler, pas une attente).
- File devant le goulot : 4-5 vaches de front dans les rubans d'entree, normal pour un carrousel.

Majeurs
- **M1 taches noires = trous.** Au moins 4-5 flaques d'un noir opaque (est des rangs, pres du goulot, pres de l'allee de bout) se lisent comme des trous dans le sol, et une vache se tient dedans. Sur AAA/Anno, une flaque de lisier doit etre brun sombre, brillante, a bord irregulier, pas un aplat noir. [OEIL]
- **M2 portes interieur != exterieur (F+7).** L'exterieur montre 3 portes sur la facade est (grande porte a bottes de foin, porte paddock, porte SE avec vantail vert). L'interieur, mur est coupe bas : seule la porte SE se lit (dalle), la porte paddock n'est qu'une interruption de sol sans cadre, la grande porte n'est pas lisible. Seules les 3 portes du mur nord sont bien lisibles dedans. Rapport a la demande de Rémy "portes visibles dedans comme dehors" : non tenue pour le mur est.

Mineurs
- m1 Vaches a cheval sur la lisse du ruban d'entree : 2 vaches du goulot ont la barre qui leur traverse le ventre/cou (fusion barriere/vache). Une vache blanche dans une alcove a la tete cachee derriere l'auge. Pas de levitation vue (controle producer C3 OK, mon oeil confirme).
- m2 Long tuyau de lait diagonal : une tige droite traverse toute la salle de traite en l'air depuis les cuves jusqu'au carrousel ; se lit comme un rail egare.
- m3 Aile laiterie : tres vide (2 cuves, 2 coffres gris), pas de porte lisible vers la salle de traite (muret bleu bas).
- m4 Les 3 "bidons / reserve" sont des cubes blancs sans etiquette ; style vaches un peu lisse (pattes fines, peu de relief), pas Anno : propre mais plat (admis par le producteur).

Points forts : carrousel au bout dans l'axe, 16 postes avec vaches tete vers l'exterieur, travailleurs avec taches (eclaireur au tableau, 2 trayeurs, brouette), couloirs qui prolongent les rangs, lisible en 3 s, ombres douces coherentes. Le trayeur de sortie reste en tenue de chauffeur (deja signale par le producteur).

## Exterieur v8 (1024 x 640)
- [MESURE] Pente : bord bas-gauche 0,4999 ; bord bas-droit -0,5001 ; bord de route 0,5001.
- [MESURE] Meme batiment que l'interieur : facade sud 425 px pour 26,8 m, facade est 850 px pour 52,8 m (rapport 2,0 pour 1,97).
- [MESURE] Echelle : ouvrier 17 px pour 17,2 attendus ; vaches du paddock ~2,2 m.
- Camion citerne : UNE cabine, cuve 3 compartiments, flexible vers l'aile, ouvrier a la prise : OK.
- Portes : 3 a l'est + porte verte et 6 fenetres au sud, coherent avec le plan.
- Paddock en terre battue avec vaches, abreuvoir, rateliers, niches a veaux : bon.
- Mineurs : e1 couloir cloture du SE a sol noir avec vaches noires, illisible (on dirait une fosse) ; e2 le toit cache tout le batiment (normal, vue ext) mais les lanterneaux sont tres uniformes ; e3 rendu propre mais lisse, loin d'Anno (arbres basse poly, peu de matiere au sol de la cour).

## Resume 6 lignes
1. INT v9 : A CORRIGER LEGEREMENT ; EXT v8 : LIVRABLE.
2. Geometrie : pente 0,500 des deux, memes dimensions int/ext, image redressee = plan, humain/vache/camion a l'echelle, camion a UNE cabine.
3. Circulation : carrousel dans l'axe, couloirs en prolongement des rangs, aucun equipement dans les axes, pas d'aire d'attente (une zone morte de 87 m2 a meubler) ; mon test pixel direct est non concluant, retenu : plan redresse + BFS plan.
4. Majeur 1 : flaques noires opaques qui lisent comme des trous.
5. Majeur 2 : portes du mur est (grande porte, paddock) non lisibles a l'interieur alors qu'elles le sont dehors.
6. Mineurs : vaches/lisse du goulot, tuyau de lait egare, aile vide, cubes blancs, couloir SE noir dehors ; style propre mais pas Anno.

Preuves : `reaudit_laiterie_axe_v9_v8/` (plan_redresse_image.jpg, overlay_couloirs.jpg, c_carrousel.jpg, c_logettes.jpg, z_*.jpg).
