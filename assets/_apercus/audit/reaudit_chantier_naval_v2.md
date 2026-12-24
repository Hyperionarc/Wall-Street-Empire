# Audit independant : chantier naval v2 (commit 7d4f778) — sprites + captures `?cn=v2`

Aucune correction, aucun push. Preuves : `reaudit_chantier_naval_v2/` (sprites sur gris 226, crops x3-x4 des captures du producteur : `proue_cargo_quai_ville_x4.jpg` / `AVANT_...`, `APRES_yacht_ponton_x3.jpg` / `AVANT_...`, `remorqueur_ville_x3.jpg`). Planches du producteur lues : avant_apres, sprites_v2, repos_et_ancrage + captures brutes. Rien du journal n'est repris sans verification.

## VERDICT : A CORRIGER (0 critique, 3 majeurs, mineurs)

## Criteres de Remy
| Critere | Statut | Lecture / mesure |
|---|---|---|
| Plus AUCUN bateau sous un ponton / quai | PARTIEL | Les coques ne passent plus sous la dalle : en v1 l'etrave entrait sous la tete du quai (`AVANT_*`), en v2 elle ressort en avant et le mur immerge est lisse (plus de pointillé). Mais a l'ecran **aucune eau visible** entre l'arete du quai et l'etrave (les « 4 m » annonces ne se lisent pas) : le pont du cargo (vue ville) et l'etrave du yacht (vue joueur) touchent l'arete de la dalle, recouvrement ≈ 5-15 px a 100 % [OEIL sur captures]. Se lit encore comme « coque collee sous la tete de quai » (**majeur**). Le yacht a son ponton (poupe sous la passerelle grise) est inchange. |
| Remorqueur lisible (ASD portuaire) | OUI, avec reserves | Sprite propre sur gris, aucun artefact : coque rouge, defense noire, timonerie haute avant, 2 cheminées, mat radar, arche et treuil arriere, ombre ; lit comme un remorqueur de port a 100 %. Pas de trait ASD lisible (helices azimutales non visibles, mousse seulement sur la capture). Style low-poly identique au reste du chantier. |
| Au milieu de l'eau | OUI | En eau libre, proue vers la mer, sillage clair + liseré d'écume (captures) ; au repos il attend au large. |
| Aussiere plausible | NON (**majeur**) | `remorqueur_ville_x3.jpg` : c'est un **baton beige rectiligne et rigide** (≈ 4 px, aucune courbure, la « courbe legere » annoncee ne se voit pas) qui va de l'arche a la **superstructure** du cargo, pas a un bollard de poupe. Le remorqueur tire par l'avant du cargo alors que l'arche est a l'arriere du tug : geometrie peu crédible. |
| Echelle remorqueur / navire | NON (**majeur**, signale par le producteur, confirme) | Remorqueur 28 m x 8,4 m contre cargo 27 m : sur toutes les vues le tug paraît aussi long et plus massif que le cargo qu'il tire ; ne ressemble pas a un remorqueur de port qui doit etre 2-3 x plus petit. Au repos (`planche_repos_et_ancrage`) il domine la baie. A regler dans les coques ou reduire le tug (≈ 18-20 m). |
| Cale, bateau en construction, portique jaune inchanges | OUI [MESURE] | `chantier_naval_v2.png` vs `chantier_naval.png` (alignes par le bas) : 1,75 % de pixels differents, 19 150 px, dont 468 seulement hors du mur de quai immerge. Cale, navire, portique, hall, atelier, parc a blocs intacts. |
| Pas d'artefact | OUI sur les sprites | Aucun halo, trou, bord crenele ni doublon ; alpha propre. Reserve : le travelift v2 montre le yacht penche, les sangles bleues partant des cotes du pont et non sous la coque (mineur). |
| « Recul » / decalage d'ancrage | NON VERIFIE | Le losange 3 x 3 colle au sprite (planche ancrage) a quelques px : coherent avec le journal. Le tug est trop grand et sort du cadre a zoom 2 (visible a droite des captures ville / joueur) : peut participer au « manque de recul ». Le fps n'est pas mesure (aveu du producteur). |

## Defauts signales par le producteur : confirmes
Yacht du stade 3 = barge grise avec un bloc blanc (confirme sur `APRES_yacht_ponton_x3.jpg`) ; une seule orientation du remorqueur ; aucune amarre sur les coques a quai ; echelle tug / coques. Je les classe : yacht = majeur AAA (silhouette plate), orientation et amarres = mineurs.

## AAA § 8 [OEIL]
Style coherent avec le jeu (low-poly, ombres, eau animee). Defauts : eau plane sous les coques sans reflet ni remous autour des coques a quai ; tug aux aplats lisses ; aussiere rigide.

## Reco
1. Ouvrir ≈ 2 cases d'eau entre tete de quai et etrave (decaler les coques a flot ≈ 3-4 cases d'ecran) ou raccourcir la tete de quai.
2. Aussiere en courbe (catenaire, 3 segments) fixee au bollard de poupe ; tirer le cargo par la poupe.
3. Reduire le remorqueur a ≈ 18-20 m ou allonger les coques ; refaire la barge du yacht.
