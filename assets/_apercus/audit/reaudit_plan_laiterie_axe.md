# Audit du PLAN laiterie « dans l'axe » (commit 63e1c09)

Auditeur indépendant. Périmètre : `tools/factory_ai/PLAN_CIRCULATION_LAITERIE_AXE.md`, `scenes_laiterie_axe.py` (source de vérité), `schema_circulation.png`, `flux_interieur_gabarit.jpg`, `apercu_*_gabarit_sans_FLUX.png`. Aucune image FLUX jugée (ébauches). Je n'ai rien corrigé ni généré.
Étiquettes : [MESURE] = calcul refait par moi sur les constantes du code ; [OEIL] = lecture visuelle ; [HYPOTHESE] = jugement métier.

## VERDICT : PLAN À CORRIGER (1 critique, 4 majeurs, 7 mineurs)

Le parti pris de Rémy est bien traité (un seul bâtiment, carrousel dans l'axe, allées arrière prolongées, aile perpendiculaire = tanks). Mais la preuve « 84 logettes, 0 rupture » est fausse : elle laisse passer un blocage réel.

## Ce qui est conforme à la demande de Rémy

| Exigence | Constat | Source |
|---|---|---|
| Un seul grand bâtiment long | 25,8 x 52,8 m, étable (v 3..37,8) + traite (v 37,8..55,8) sous un seul toit | [MESURE] |
| Carrousel dans l'axe | centre (32,9 ; 50,8), au bout de l'étable, sous le même toit | [MESURE] |
| Pas d'aire d'attente dessinée | pas d'enclos nommé « attente » ; mais voir M1 | [OEIL] |
| Aile perpendiculaire = tanks + technique | 14 x 9,5 m, 2 cuves, local, flexible vers le carrousel ; porte de 3 m sur l'aire de collecte, camion citerne à 2 m de la porte | [MESURE][OEIL] |
| Un humain gère le flux | un au portillon d'entrée, un à la porte de tri, 3 dans la fosse | plan |
| Échelle unique | vache 2,45 m, humain 1,75 m, camion 7,6 m ; largeur étable 25,8 m (demandé 26-28, écart 0,8 m, négligeable) ; longueur 52,8 m (demandé 45-53) | [MESURE] |
| Arithmétique des logettes | 3 blocs x 7 x 1,2 m = 25,2 m par rang ; 25,2 + 2 passages x 3,2 + allée de bout 3,2 = 34,8 m = longueur de l'étable (v 3..37,8, marge nulle) ; 4 rangs x 21 = 84. Largeur : 2,5+2,5+3,2+2,5+3,8+2,5+3,2+2,5+2,5 = 25,2 m + murs 0,6 = 25,8 m | [MESURE] |
| Carrousel et débit | 16 postes, anneau des vaches 22,3 m de périmètre = 1,39 m par poste (crédible) ; 16 vaches par tour de 7-8 min, soit 120-130 vaches/h ; 84 vaches traites en ≈ 40 min | [MESURE] |

## DÉFAUTS

### C1 (critique) : abreuvoirs posés sur l'embouchure des allées A1 et A2, 56 logettes sur 84 sans chemin propre

`ABREUVOIRS_INT = [(26.9,11.75), (39.0,11.75), (26.9,23.35), (39.0,23.35)]`, chacun 3,0 x 0,7 m. L'allée A1 va de u 25,3 à 28,5 (3,2 m) et l'auge occupe u 25,4-28,4 : il reste 0,1 m de chaque côté. Idem A2 (37,3-40,5 contre auge 37,5-40,5). Les auges sont donc exactement dans l'axe de marche, à la sortie sud des blocs 0 et 1 : c'est le défaut que Rémy a déjà relevé (« une mangeoire en plein milieu du couloir »), reproduit à l'identique. Le commentaire du code (« jamais dans l'axe de marche ») est faux.
Sur l'image `flux_interieur_gabarit.jpg` [OEIL], les flèches orange des allées nord butent sur les boîtes bleues des auges.

Pourquoi `verifier_circulation()` répond « 84/84, 0 rupture » : [MESURE] en relisant son code, il laisse les rangs de logettes praticables (la vache traverse les logettes en longueur, cloisons ignorées) et autorise la diagonale entre deux obstacles. J'ai refait le test avec ses propres constantes : logettes fermées, 4-connexité, érosion 0,3 m, départ au centre de l'allée en face de chaque logette, aller (logette -> entrée du carrousel) et retour (sortie -> logette) :

| Test | bloc nord (v 3..11,4) | bloc milieu (v 14,6..23) | bloc sud (v 26,2..34,6) |
|---|---|---|---|
| logettes fermées, allées d'alimentation F marchables | 0/28 aller, 0/28 retour | 28/28 (mais en passant par l'allée d'alimentation F2) | 28/28 |
| logettes fermées, F non marchables | 0/28 | 0/28 | 28/28 |
| même test sans les 4 auges (contre-épreuve) | 28/28 | 28/28 | 28/28 |

Les 4 auges sont donc la seule cause. Les 28 vaches du bloc nord sont enfermées dans un cul-de-sac (impasse + auge) ; les 28 du bloc milieu ne sortent qu'en marchant dans l'allée d'alimentation, devant les cornadis des vaches qui mangent. La vache au retour a le même problème. La preuve du producteur ne vaut rien tant que le vérificateur n'est pas corrigé (règle ajoutée au protocole, voir plus bas).

### M1 (majeur) : l'entonnoir est une aire d'attente déguisée

`ENTONNOIR = [(24.6,37.8), (41.2,37.8), (34.2,46.0), (31.6,46.0)]` : 16,6 m de large à l'embouchure, 2,6 m au goulot, 8,2 m de long, **79 m2 [MESURE]**, soit ≈ 40 vaches à 2 m2 chacune. Le plan lui-même écrit « seul tampon, un corridor pas une aire ». Rémy a dit : pas d'aire d'attente, un corridor qui débouche sur le carrousel. Un triangle de 79 m2 où tout un troupeau s'agglutine est exactement ce que Rémy refuse [HYPOTHESE sur son ressenti, mais [MESURE] sur la surface]. Sur le gabarit [OEIL], les vaches y sont en tas, en dehors de tout couloir.
Correction possible : deux couloirs de 3,2 m qui prolongent A1 et A2 jusqu'à un goulot unique de 1,2-1,5 m (largeur du portillon), sans surface libre au-delà de ≈ 20 m2.

### M2 (majeur) : passages transversaux à 2,5 m libres

Passage 3,2 m moins auge 0,7 m = 2,5 m [MESURE], sous la barre des 3 m exigée (le plan l'annonce lui-même « 2,5 m libres »). Les abreuvoirs doivent sortir du passage (voir C1) : contre le mur ouest/est, en niche, ou passages portés à 3,9 m.

### M3 (majeur) : croisement des flux dans l'allée de bout

La porte est (paddock) est à 25 m de la sortie du carrousel : la vache traite, venue par le couloir de retour ouest, doit traverser toute l'allée de bout (3,2 m x 25 m) exactement là où les allées A1/A2 déversent les vaches à traire (flèche marron de `schema_circulation.png` qui coupe les deux flèches rouges). Les vaches traites vers le paddock croisent donc les vaches à traire. Un ouvrier à la porte de tri ne règle pas un croisement frontal dans un couloir de 3,2 m. Correction : porte de tri qui envoie directement vers un couloir paddock côté sud (la porte est à v 40-52 au lieu de 34,8-37,6), ou déplacer la sortie du paddock à l'ouest.

### M4 (majeur) : largeurs de couloir sous 3 m

[MESURE] : goulot d'entrée du carrousel 2,6 m ; couloir clôturé est (paddock) et porte est 2,8 m ; portail du paddock 2,8 m ; allées d'alimentation F1/F3 2,5 m (étroit pour un mélangeur de 2,5 m de large, aucune porte de livraison de fourrage visible sur les murs nord/ouest). Seuls le couloir de retour (3,6 m / 3,2 m) et A1/A2 (3,2 m) respectent la règle. Le goulot de 2,6 m est tolérable (deux vaches de front est un défaut, pas un obstacle) ; le couloir est à 2,8 m devrait passer à 3,2 m.

### Mineurs

- m1 : carrousel R = 4,5 m, bord sud à 0,2 m du mur sud (cv+R = 55,3 ; mur 55,5) [MESURE] : aucun tour possible derrière la plateforme pour l'ouvrier ou la maintenance (≥ 1 m souhaité).
- m2 : triangle mort entre le couloir de retour (u 24,2) et la diagonale de l'entonnoir : ≈ 60 m2 de sol clos, inaccessible, accessible seulement par une fente de 0,4 m [MESURE]. Donner une fonction (local de soins, stockage lait) ou rapprocher.
- m3 : les cuves 2 x Ø2 m x 5,4 m = 2 x 17 m3 = 34 m3 pour 84 vaches (≈ 2,4 m3 de lait/jour à 28 L) : surdimensionné d'un facteur ≈ 7 [MESURE]. Réduire à 2 x Ø1,4 x 3 m pour la crédibilité, sans impact visuel.
- m4 : 84 vaches sur un carrousel de 16 postes est généreux (ces carrousels servent 300 vaches et plus) [HYPOTHESE] ; crédible en jeu, mais à garder en tête pour la cohérence F+12 (économie du jeu) : débit 120-130 vaches/h pour un troupeau de 84.
- m5 : culs-de-sac des allées A1/A2 côté nord (8,4 m de logettes puis mur) : usuel en stabulation, ouvert sur le passage seulement quand l'auge n'y est plus. À valider après correction de C1.
- m6 : le code garde la clé `aire_attente` pour le paddock (`D['aire_attente'] = PADDOCK`, `meta['aire_attente']`). Pur nom, mais l'audit automatique des images ou un lecteur de méta pourrait y voir une aire d'attente : renommer `paddock`.
- m7 : aucun accès fourrage (tracteur) à l'étable : seule la porte est (2,8 m) peut servir, et elle est dans le couloir du paddock. À signaler par une grande porte de pignon nord ou ouest vers les silos.

## Vérification de F+9 dans `PROTOCOLE_AUDIT.md` (mise à jour)

La ligne F+9 reprend bien les retours de Rémy (pas d'aire d'attente, corridor prolongé, salle dans la continuité, aucun équipement dans l'axe de marche). Insuffisant pour attraper C1 : elle citait un couloir ≥ 2,5 m et ne disait rien de la façon dont le vérificateur doit être testé. J'ai complété la colonne [MESURE] de la ligne F+9 : couloir ≥ 3,0 m libres, goulot d'entrée du carrousel ≥ 1,2 m, auge/barrière qui réduit un couloir sous 3,0 m ou ferme le débouché d'une allée = rupture, audit de plan avec logettes fermées + 4-connexité + érosion 0,3 m, entonnoir de plus de ≈ 20 m2 = aire d'attente déguisée.

## Preuves

- `reaudit_plan_laiterie_axe/schema_ruptures.jpg` : schéma du producteur avec les 4 auges (absentes de son schéma) cerclées en rouge et l'entonnoir annoté.
- Test refait par mon script (BFS sur la grille 25 cm de `scenes_laiterie_axe.grille`, logettes fermées, 4-connexité) : résultats reproduits dans le tableau de C1 ; contre-épreuve sans auges = 84/84.

## À refaire pour passer PLAN OK

1. Sortir les 4 abreuvoirs de l'axe des allées (contre les murs, en niche) et rendre les passages ≥ 3 m libres.
2. Remplacer l'entonnoir de 79 m2 par deux couloirs de 3,2 m qui se rejoignent au goulot ; pas d'aire.
3. Réécrire `verifier_circulation()` : logettes fermées, 4-connexité, érosion 0,3 m ; sortie attendue 84/84 + 0 chemin par l'allée d'alimentation.
4. Dissocier le flux post-traite vers le paddock du flux pré-traite (porte de tri vers un couloir indépendant), et porter la porte/couloir est à ≥ 3 m.
5. Puis seulement générer les images (audit d'images ensuite sur le gabarit corrigé).
