# Re-audit chantier naval v3 (commit e2cde48), suite a mes 3 majeurs de v2 (0eb251e)

Aucune correction, aucun push. Preuves : `reaudit_chantier_naval_v3/` (sprites sur gris 226, crops x3 : `proue_cargo_ville_x3.jpg`, `yacht_ponton_joueur_x3.jpg`, `tug_ville_x3.jpg`, `passerelle_x4.jpg`). Sources lues : planche_sprites_v3, planche_repos_et_ancrage, captures `apres_proche_ville`, `apres_proche_joueur`, meta.json.

## VERDICT : LIVRABLE (0 critique, 0 majeur, 4 mineurs)

| Majeur de v2 | v3 | Lecture |
|---|---|---|
| Eau entre quai et etrave | CORRIGE | [OEIL] `proue_cargo_ville_x3` : l'etrave est libre, ecume et eau lisibles devant et sur le cote, la tete de ponton la precede (≈ 100 px natifs ≈ 1,6 case) avec les pieux dans l'eau ; plus de coque « sous le quai » ; pareil pour l'etrave du yacht |
| Yacht a son ponton sous la passerelle | CORRIGE | ponton v3 de 50 m (grue et passerelle repoussees) ; la passerelle grise est au milieu du ponton, masquee par le rouf du yacht ; la poupe du yacht (plage de bain teck) est libre, pas de passerelle dessus (`passerelle_x4`) |
| Aussiere = baton rigide | CORRIGE | chainette lisible, 4 amarres par coque, attachees a des bittes noires sur le ponton et sur la coque ; la remorque va de l'arche du tug a la bitte de poupe du cargo/yacht |
| Remorqueur aussi gros que le cargo | AMELIORE | 28 m -> 19 m ; longueur apparente ≈ 0,73 de celle du cargo (247 px contre 340 px en dx, vue ville), plus de depassement de cadre ; **reserve** : empreinte meta 2,18 x 0,84 case contre cargo 2,9 x 0,86 : sa largeur d'empreinte egale celle de la coque cargo [MESURE meta], donc il reste trapu |
| Yacht = barge grise | CORRIGE | yacht a moteur teck + rouf vitre + plage arriere + liseré bleu, silhouette lisible comme yacht (planche_sprites_v3), ecume le long de la coque |

Sprites sans artefact (alpha propre, aucun halo ni trou). Ponton v3 : lampadaires, grue, ouvriers, pas de defaut. Travelift v3 : elingues verticales sous la quille, coherent.

## Mineurs
1. Tug : largeur d'empreinte ≈ celle du cargo ; superstructure haute et massive ; passerait pour un petit ferry (cheminees x2 + radar). Reduire la largeur a ≈ 0,8 ou raccourcir le rouf.
2. Les tuyeres azimutales annoncees « lisibles sous la poupe » ne se voient pas ; on voit seulement un rond d'ecume decolle de la poupe.
3. Yacht : coque tres effilee (≈ 9 de longueur pour 1 de largeur), rouf en simple dalle plate, pas de flybridge ; une amarre (traversier) passe par-dessus le toit du rouf ([OEIL] `passerelle_x4`).
4. Ecume sous les coques fine et uniforme ; pas de reflet. Pas de recul de zoom mesure (fps non releve par le producteur).
