# Audit isométrique des sprites de bâtiments (généré par tools/factory_ai/iso_audit.py)

84 couples (type, sprite) mesurés ; 82 sont posés sur une dalle ; **44 ont une pente hors 0,44-0,58** ; 13 gardent un flanc de terre visible (≥ 2 % de la largeur).

Impact = surface à l'écran (px² à zoom 1, en dizaines de milliers) × écart (0,4 pente + 0,2 flanc de terre + 0,4 hauteur vs cible). Hauteurs en mètres à 10 m par case. `iso_v2` = ce que le correctif logiciel `?iso=v2` récupère ; `rerendu_blender` = à refaire (voir RERENDU_BLENDER_ISO.md).

| # | type | sprite | emprise | pente | h actuelle | h sprite | h iso v2 | h cible | flanc terre | impact | action |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | dc | data_center | 5x4 | 0.648 | 29.6 | 43.6 | 43.6 | 12 | - | 13.06 | iso_v2 |
| 2 | solar | centrale_solaire | 5x4 | 0.753 | 10.1 | 20.1 | 20.1 | 4 | - | 11.46 | iso_v2 |
| 3 | nuclear | centrale_nucleaire | 3x3 | 0.741 | 17.0 | 32.5 | 32.5 | 40 | - | 6.15 | iso_v2 |
| 4 | aeroport_terminal | aeroport_terminal | 6x4 | 0.501 | 10.5 | 10.5 | 10.5 | 15 | 88 px | 5.42 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 5 | f4 | usine_f4_mega | 3x3 | 0.703 | 10.8 | 18.6 | 18.6 | 20 | - | 4.03 | iso_v2 |
| 6 | siege_hq_n3 | siege_hq_n3 | 2x2 | 0.693 | 25.8 | 42.9 | 42.9 | 60 | - | 3.7 | iso_v2 |
| 7 | siege_hq_n2 | siege_hq_n2 | 2x2 | 0.731 | 21.1 | 39.2 | 39.2 | 40 | - | 3.41 | iso_v2 |
| 8 | dc | data_center_campus | 5x4 | 0.499 | 6.7 | 6.7 | 6.7 | 12 | - | 2.53 | rerendu_blender |
| 9 | falgae | ferme_algues | 3x3 | 0.5 | 11.8 | 11.8 | 11.8 | 8 | - | 1.9 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) |
| 10 | port | terminal_portuaire | 2x2 | 0.64 | 6.6 | 9.6 | 9.6 | 20 | - | 1.8 | rerendu_blender |
| 11 | s4 | mega_centre_commercial | 3x3 | 0.5 | 7.5 | 7.5 | 7.5 | 14 | - | 1.72 | rerendu_blender |
| 12 | f3 | usine_grande_f3 | 2x2 | 0.677 | 4.3 | 6.9 | 6.9 | 11 | - | 1.67 | rerendu_blender |
| 13 | ewh | entrepot | 2x2 | 0.653 | 5.6 | 8.4 | 8.4 | 10 | - | 1.37 | iso_v2 |
| 14 | s3 | hypermarche | 3x3 | 0.5 | 11.6 | 11.6 | 11.6 | 9 | - | 1.22 | ok (trop haut : à surveiller) |
| 15 | plant | centrale_charbon | 2x1 | 0.787 | 6.3 | 14.0 | 14.0 | 24 | - | 0.9 | rerendu_blender |
| 16 | stadium | stade_sport | 2x2 | 0.697 | 5.1 | 8.5 | 8.5 | ? | - | 0.89 | iso_v2 |
| 17 | stadium2 | stade_sport | 2x2 | 0.697 | 5.1 | 8.5 | 8.5 | ? | - | 0.89 | iso_v2 |
| 18 | s1 | petit_marche_n1 | 1x1 | 0.713 | 7.8 | 13.8 | 13.8 | 5 | - | 0.71 | iso_v2 |
| 19 | s2 | supermarche | 2x2 | 0.5 | 9.5 | 9.5 | 9.5 | 7 | - | 0.71 | ok (trop haut : à surveiller) |
| 20 | fwheat | fwheat | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 21 | fsugar | fsugar | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 22 | fcotton | fcotton | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 23 | frubber | frubber | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 24 | fvine | fvine | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 25 | fcorn | fcorn | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 26 | frapeseed | frapeseed | 3x3 | 0.5 | 5.4 | 5.4 | 5.4 | ? | 16 px | 0.69 | hors perimetre iso_v2 (le jeu lit ce sprite en pixels) ; flanc de terre à traiter au rendu |
| 27 | mgold | mine_or | 1x1 | 0.631 | 4.5 | 6.4 | 6.4 | 18 | 19 px | 0.69 | rerendu_blender |
| 28 | miron | mine_fer | 1x1 | 0.627 | 2.9 | 4.0 | 4.0 | 20 | 24 px | 0.63 | rerendu_blender |
| 29 | telecom | station_tv | 1x1 | 0.614 | 7.8 | 10.5 | 10.5 | 30 | - | 0.63 | rerendu_blender |
| 30 | gwell | puits_gaz | 1x1 | 0.645 | 11.2 | 16.3 | 16.3 | 8 | - | 0.61 | iso_v2 |
| 31 | tv | station_tv | 1x1 | 0.614 | 7.8 | 10.5 | 10.5 | 25 | - | 0.59 | rerendu_blender |
| 32 | mcoal | mine_charbon | 1x1 | 0.685 | 3.4 | 5.6 | 5.6 | 18 | - | 0.57 | rerendu_blender |
| 33 | sport | stade_sport | 1x1 | 0.697 | 2.5 | 4.3 | 4.3 | 14 | - | 0.55 | rerendu_blender |
| 34 | rd | centre_rd | 1x1 | 0.67 | 4.5 | 7.0 | 7.0 | 14 | - | 0.54 | rerendu_blender |
| 35 | bank | banque | 1x1 | 0.658 | 7.8 | 11.8 | 11.8 | 14 | - | 0.54 | iso_v2 |
| 36 | mcopper | mine_cuivre | 1x1 | 0.645 | 3.6 | 5.3 | 5.3 | 18 | - | 0.53 | rerendu_blender |
| 37 | immo | agence_immo | 1x1 | 0.603 | 12.4 | 16.2 | 16.2 | 9 | - | 0.5 | iso_v2 |
| 38 | qgravel | carriere | 1x1 | 0.663 | 2.7 | 4.1 | 4.1 | 10 | - | 0.5 | rerendu_blender |
| 39 | foundry | fonderie | 1x1 | 0.674 | 6.3 | 9.9 | 9.9 | 10 | - | 0.48 | iso_v2 |
| 40 | f2 | usine_moyenne_f2 | 2x1 | 0.668 | 4.2 | 6.6 | 6.6 | 9 | - | 0.46 | iso_v2 |
| 41 | lycee | lycee | 3x2 | 0.5 | 11.2 | 11.2 | 11.2 | 14 | - | 0.45 | ok |
| 42 | wh | entrepot | 1x1 | 0.653 | 2.8 | 4.2 | 4.2 | 7 | - | 0.41 | rerendu_blender |
| 43 | well | puits_petrole | 1x1 | 0.539 | 14.8 | 16.4 | 16.4 | 25 | - | 0.4 | rerendu_blender |
| 44 | hospital | hopital_ville | 3x3 | 0.5 | 21.5 | 21.5 | 21.5 | 20 | - | 0.39 | ok (trop haut : à surveiller) |
| 45 | boutique_quartier | boutique_quartier | 1x1 | 0.5 | 16.7 | 16.7 | 16.7 | 12 | - | 0.39 | ok (trop haut : à surveiller) |
| 46 | scharge | station_recharge_electrique | 1x1 | 0.742 | 4.5 | 8.6 | 8.6 | 5 | - | 0.38 | iso_v2 |
| 47 | mphos | mine_phosphate | 1x1 | 0.629 | 3.4 | 4.8 | 4.8 | ? | 37 px | 0.37 | iso_v2 (flanc de terre masqué) |
| 48 | logging | camp_bucherons | 1x1 | 0.649 | 3.4 | 5.0 | 5.0 | 6 | - | 0.37 | iso_v2 |
| 49 | qclay | carriere_argile | 1x1 | 0.642 | 2.7 | 4.0 | 4.0 | ? | 32 px | 0.36 | iso_v2 (flanc de terre masqué) |
| 50 | hall | hotel_de_ville | 2x2 | 0.5 | 15.6 | 15.6 | 15.6 | 18 | - | 0.32 | ok |
| 51 | mbauxite | mine_bauxite | 1x1 | 0.648 | 1.9 | 2.7 | 2.7 | ? | 32 px | 0.31 | iso_v2 (flanc de terre masqué) |
| 52 | sfuel | station_service | 1x1 | 0.678 | 6.3 | 10.1 | 10.1 | 6 | - | 0.3 | iso_v2 |
| 53 | college | college | 2x2 | 0.5 | 13.5 | 13.5 | 13.5 | 12 | - | 0.28 | ok (trop haut : à surveiller) |
| 54 | mzinc | mine_zinc | 1x1 | 0.682 | 4.8 | 7.8 | 7.8 | ? | - | 0.27 | iso_v2 |
| 55 | mgraphite | mine_graphite | 1x1 | 0.696 | 4.6 | 7.8 | 7.8 | ? | - | 0.27 | iso_v2 |
| 56 | btp | chantier_moyen | 2x1 | 0.64 | 6.3 | 9.1 | 9.1 | 7 | - | 0.26 | iso_v2 |
| 57 | f1 | usine_petite_f1 | 1x1 | 0.676 | 6.0 | 9.6 | 9.6 | 6 | - | 0.26 | iso_v2 |
| 58 | fire | caserne_pompiers | 1x1 | 0.499 | 4.7 | 4.7 | 4.7 | 10 | - | 0.25 | rerendu_blender |
| 59 | qsalt | mine_sel | 1x1 | 0.706 | 2.5 | 4.4 | 4.4 | ? | - | 0.24 | iso_v2 |
| 60 | mnicr | mine_nickel_chrome | 1x1 | 0.661 | 1.9 | 3.0 | 3.0 | ? | - | 0.2 | iso_v2 (flanc de terre masqué) |

CSV complet (84 lignes) : `iso_audit.csv`. Limites : modèle orthographique (azimut 45°), hauteurs cibles = propositions à valider, flanc de terre = teinte ocre/brun sous l'arête basse de la dalle ; pour les sprites dont la rangée la plus large est un toit en surplomb (`dalle_incertaine`), le centre de dalle est déduit du bas de la silhouette (règle du jeu).
