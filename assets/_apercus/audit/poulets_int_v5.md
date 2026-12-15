# Audit poulets int v5 (commit producteur 100c0d1)

Auditeur indépendant. Changement demandé par Rémy : plus de goulottes arc-en-ciel sur la calibreuse. [MESURE] = script, [OEIL] = lecture visuelle. Crops dans `poulets_int_v5/defauts/`, aperçu global `poulets_int_v5/apercu_global.jpg`.

## Verdict : ferme_poulets_int_v5 = LIVRABLE avec réserves
0 critique, 0 majeur, 4 mineurs. L'arc-en-ciel a disparu.

## Diff vs v4 [MESURE] (image 2560x1600)
- 32 139 pixels différents au bit près (0,785 %), 25 976 au seuil 24 (0,63 %). Alpha : 0.
- Bbox (1655,1195)-(1988,1412) : calibreuse, tablette de commande, extrémité du comptoir d'œufs. **0 pixel changé hors de cette bbox** : annonce confirmée. Ouvrier haut droit : 0 ; ouvrier bas droit : 4 pixels sur 2 730 ; tout le reste de la ferme (poulaillers, convoyeurs, ouvriers, camion, boîtes) identique à v4, que j'ai déjà audité.
- Nuance : la bbox déborde un peu de la « calibreuse seule » : l'armoire de commande (6,6 % de ses pixels), l'ouvrier de la calibreuse (même pose, arrière-plan machine retouché) et le bout du comptoir d'œufs (x≥1880, ~3 200 px, bord de la machine) bougent. Visuellement ouvrier, armoire, piles de boîtes à œufs et nombre de plateaux sont intacts [OEIL].

## Couleurs [MESURE]
Pixels saturés (S>0,35) dans la zone : 20 998 en v4, 3 006 en v5. Restant : gilets orange, casques jaunes, œufs bruns, voyants de l'armoire, plaquettes bleues (teinte 200-260 ≈ 1 000 px, un seul bleu) et un petit hublot bleu pâle désaturé. Aucun rouge, vert, violet, orange de machine. Goulottes arc-en-ciel et liserés de couleur sous la machine supprimés ; volets des plateaux devenus gris/blanc.

## Plaquettes
6 plaquettes bleu foncé avec lettres blanches XL, L, M, S, XS, B, une au-dessus de chaque poste. Lisibles à x3, tout juste à 100 % (~14x10 px). Un seul bleu : OK.

## Défauts (mineurs)
- M1 aspect inox : couvercles et façade en gris mat moucheté, même ton et même texture que le sol (peu de contraste, pas de reflet ni d'arête brillante). Lit « machine grise neutre » et non « inox poli ». Pas de peinture plate criarde. Crop `calibreuse_v5_x3.jpg`.
- M2 plaquette « B » ambiguë (sens non évident) ; lettres quasi illisibles à 100 %.
- M3 retouche des pixels du comptoir d'œufs (bord de machine) : invisible, mais la bbox annoncée « calibreuse/tablette » est un peu plus large.
- M4 volumes inchangés : gros cube gris en tête de machine (bac), couvercles 6 plats identiques ; reste conforme à v4.
Aucune régression à 100 % sur les tuiles voisines (le détecteur ne trouve ni doublon exact, ni nouveau bloc mou ; pente 2:1 0,083).
