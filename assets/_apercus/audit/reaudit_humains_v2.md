# Re-audit indépendant — HUMAINS 3D v2 (commit 5f767a5)

Auditeur indépendant, je n'ai rien corrigé ni généré. Étiquettes : [MESURE] script, [OEIL] lecture visuelle, [HYPOTHESE]. Atlas relu moi-même : 15 planches @2x lues en entier (groupées dans `reaudit_humains_v2/g1..g6.jpg`), planche_marche_1x, planche_globale_1x, 3 comparatifs, crops de visages @2x (`visages_S_N_x3.jpg`), détail conducteur assis (`conducteur_assis_x2.jpg`).

## Verdict : À CORRIGER LÉGÈREMENT (0 critique, 2 majeurs ciblés sur la pose `assis`, le reste livrable)

Sur 58 feuilles : 51 LIVRABLE, 4 `assis` À CORRIGER, 3 réserves (`tuyau`, `travail_penche` N/S, `machine`/`tablette` mains).

## Mesures (sans exclusion de poses, seuils fixés avant)
- [MESURE] 58/58 feuilles de la bonne taille (frames×144, 8×112), 0 cellule vide, centroïde x ≈ 67,5 pour l'ancre 68.
- [MESURE] Hauteurs @1x (cible 1,75 m = 42,5 px) : adultes 40–53 px, cohérent avec la taille déclarée par personnage ; enfant 28–34 px (1,197 m OK). Cuisinier 45–53 px (toque comprise, 1,772 m déclaré : légèrement haut, mineur).
- [MESURE] Pieds vs ancre y=72 : debout 72–75, marche 71–77 (≤ 5 px ≈ 0,2 m, profondeur de pied en iso), porte_caisse 71–77, tablette 72–75, machine 73–76, enfant 71–76. Aucun personnage debout ou en marche ne lévite ni ne s'enfonce.
- [MESURE] Poses non standard, mesurées SANS exclusion : brouette bas 71–96 (roue/caisse devant l'ouvrier, vers S/SE/SO : l'objet dépasse, pas les pieds), travail_penche 72–87, tuyau 75–94 (tuyau au sol), assis 67–83 (ancre sous le siège). Écarts attendus par l'objet tenu, pas par les pieds.
- [MESURE, test faible] Distance pieds -> couche ombre : 0–1 px partout sauf `eleveur tuyau` frames 1 S (9,4 px), 3 SO (6,7 px), 0 et 2 S (3,2 px). Le test est faible car l'ombre naît sous la figure par construction ; il détecte surtout un pied levé. Ici : pied levé en pas avec tuyau, plausible mais saccadé (mineur).
- [MESURE] Marche : 4 frames, 8 fps, course enfant 4 frames 10 fps. IoU de silhouette entre frames consécutives min 0,40 (E/O, jambes écartées), pas de saut de hauteur (écart max entre frames 4 px). Pas de saccade détectée ; cycle bouclé f3->f0 de même amplitude que f0->f1.
- [MESURE] Netteté @2x (gradient laplacien moyen sur zone opaque) 11–27 : pas de flou global ; léger halo bruité sur les contours (réduction du rendu, visible sur les crops visages).

## Verdict par personnage / pose
| Personnage | debout | marche | autres poses | Verdict |
|---|---|---|---|---|
| ouvrier_agricole | OK | OK | travail_penche : vues N = tête seule penchée, S = perche verticale, lecture pauvre (réserve) ; brouette OK ; porte_caisse OK | LIVRABLE, réserve travail_penche |
| eleveur | OK | OK | tuyau : jet d'eau lisible, 1 pied levé (frame 1 S) ; tablette : bras trop petits, ambigus à N/NE/O | LIVRABLE, réserves mineures |
| vendangeuse | OK | OK | travail_penche, porte_caisse OK (caisse au sol visible) | LIVRABLE |
| conducteur_camion | OK | OK | **assis** : voir ci-dessous ; tablette OK ; porte_caisse OK | assis À CORRIGER |
| ouvrier_usine | OK (casque jaune, gilet) | OK | machine, porte_caisse, tablette OK | LIVRABLE |
| ouvriere_usine | OK | OK | machine, porte_caisse OK ; casque blanc avec zone sombre au visage, tête illisible | LIVRABLE (réserve visage) |
| technicienne | OK (blouse blanche) | OK | tablette, machine OK, bras minuscules | LIVRABLE |
| caissier | OK | OK | **assis** À CORRIGER | assis À CORRIGER |
| cadre_costume | OK | OK | tablette OK ; **assis** À CORRIGER | assis À CORRIGER |
| cadre_femme | OK | OK | tablette OK ; **assis** À CORRIGER | assis À CORRIGER |
| cuisinier | OK (toque) | OK | machine (poêle) bien lisible, ombre de la poêle détachée plausible ; porte_caisse OK | LIVRABLE |
| vendeuse | OK | OK | porte_caisse, tablette OK | LIVRABLE |
| client | OK | OK | sac lisible | LIVRABLE |
| cliente | OK | OK | sac, manteau lisibles | LIVRABLE |
| enfant | OK (1,2 m) | OK | course OK, bras en balancier, lecture claire | LIVRABLE |

## Majeurs
1. **Pose `assis` (conducteur_camion, caissier, cadre_costume, cadre_femme, 4 feuilles × 2 frames × 8 dirs) [OEIL + MESURE]** : le personnage est assis sur le vide, bras tendus devant vers un volant/bureau absent du sprite ; à N le sprite se réduit à un dos accroupi de 12 px. Surtout, la couche ombre contient une ombre de siège et de volant/anneau (forme en boucle bien visible à SO/O/NE) qui n'a aucun objet visible associé : posée sur la route ou le sol, elle donne une ombre fantôme. Aussi, les deux frames d'une pose assis sont identiques (bas identique frame 0 et 1 : aucun mouvement). Le « volant plein » du camion n'est donc pas vérifiable sur le sprite humain : il n'existe qu'en ombre. À corriger : soit sprite avec siège/volant (ou bureau/caisse) rendu, soit ombre sans accessoires, et ancre documentée par vue.
2. **Mineur élevé à majeur si zoom 2× : visages** [OEIL @2x] : les visages font 5–7 px de large @1x ; client S et technicienne S ont des lunettes/zone claire qui se lisent comme un trou ; ouvriere_usine (casque blanc + visage sombre) ressemble à un bandage. Acceptable au zoom 1×, flou/ambigu au zoom 2× (aucun visage lisible).

## Mineurs
- travail_penche ouvrier_agricole N/S illisible (pas de houe visible) ; tuyau pied levé ; tablette/machine bras trop fins ; cuisinier un peu haut ; contours légèrement bruités @2x ; peu de variété de visages (silhouettes très proches entre cadre_costume/cadre_femme/ouvrier_usine/caissier : mêmes proportions, couleurs seules les distinguent).
- Aucune marque ni texte détecté (badges et rayures de cravate non lisibles). 

## Comparaison avec la « poupée » actuelle
`comparatif_moteur_poupee_vs_3d.png` [OEIL] : la poupée est un gros personnage plat à tête ronde (lisible, cartoon, ombre ellipse) ; les acteurs 3D sont plus réalistes (proportions humaines, bras/jambes, ombre portée cohérente au lit de lumière) et mieux dans l'esprit Anno/AoE. Dans les captures de jeu (esplanade, marché) le gain est net : foule crédible, poussettes, sacs, ombres, sans artefact de découpe. Au zoom 2× (le comparatif le montre) le rendu 3D reste flou/bruité à côté de la netteté des poupées vectorielles : le gain est réel à 1×, discutable à 2×.

## Preuves
`reaudit_humains_v2/` : g1..g6.jpg (planches relues), visages_S_N_x3.jpg, conducteur_assis_x2.jpg.
