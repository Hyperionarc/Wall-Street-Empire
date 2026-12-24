### Ferme de poulets, extérieur v9 (v8 + trappes d'accès avec rampes, poules qui les empruntent) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v9.png` (2048 x 1280). H1-H10 + diff contre v8.

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| H1 | taille et alpha identiques à v8 | 2048 x 1280 RGBA | 2048 x 1280 | OUI | VÉRIFIÉE |
| H2 | RIEN d'autre n'a changé : pixels différents (> 6/255) hors des cadres de trappes, des poules ajoutées / retirées et des portillons | = 0 | 0 hors zones ; 15797 au total (0.60 %) | OUI | VÉRIFIÉE |
| H3 | mêmes ouvriers, camion, palettes, rampe de quai que v8 | identiques | 4 ouvriers ; palettes [[41.0, 46.9], [49.7, 46.7]] ; rampe de quai [1064, 1031, 1174, 1112] | OUI | VÉRIFIÉE |
| H4 | TRAPPES D'ACCÈS : 3 trappes coulissantes avec rampe sur le pignon visible, 2 par cabane (3 cabanes), ouvertures lisibles | 3 sur le pignon ; 6 sur les cabanes ; embrasure du pignon >= 250 px², cabanes >= 90 px² | 3 sur le pignon (aire 352 px²) ; 6 sur les cabanes (aire 138 px²) ; cotes pignon 1.4 x 0.8 m, seuil 0.3, rampe 2.3 m | OUI | VÉRIFIÉE |
| H5 | RAMPES en bois bien visibles (pixels de bois ajoutés dans le cadre de chaque rampe, comparés à v8) | pignon >= 400 px de bois en plus par rampe ; cabanes >= 100 px | minimum pignon 1271 px ; minimum cabanes 147 px ; détail (lieu, v9, v8) : [('pignon', 1298, 0), ('pignon', 1271, 0), ('pignon', 1298, 7), ('cabane0', 740, 477), ('cabane0', 532, 10), ('cabane1', 600, 290), ('cabane1', 512, 4), ('cabane2', 874, 727), ('cabane2', 522, 17)] | OUI | VÉRIFIÉE |
| H6 | poules qui empruntent les trappes : à l'embrasure, sur la rampe (qui monte / qui descend) et au pied | chaque trappe du pignon : embrasure + monte + descend ; chaque cabane : >= 1 poule sur la rampe ; >= 25 poules en tout | 30 poules aux trappes ; rôles ['descend', 'embrasure', 'monte', 'pied'] ; pignon complet : True ; toutes les rampes occupées : True | OUI | VÉRIFIÉE |
| H7 | clôture OUVERTE à chaque portillon (la lisse et les poteaux sont retirés devant chaque rampe du pignon, sinon les poules ne passeraient pas) | pixels de clôture retirés >= 80 par portillon | [878, 970, 982] | OUI | VÉRIFIÉE |
| H8 | les grappes de poules du parc de v8 sont conservées (indice de Clark-Evans < 0,80) et seules les poules gênées par une rampe sont retirées | Clark-Evans <= 0,80 ; >= 85 % des poules de v8 conservées | v8 : 0.72 (134 poules) ; v9 : 0.72 (119 poules, 15 retirées = 11 %) | OUI | VÉRIFIÉE |
| H9 | nombre total de poules (parc + trappes) | 100 à 200 | 149 (119 dans le parc + 30 aux trappes ; v8 : 134) | OUI | VÉRIFIÉE |
| H10 | échelle réaliste des poules aux trappes (hauteur poule debout / ouvrier, réel ~ 0,25) | 0,15 à 0,32 | 0.23 | OUI | VÉRIFIÉE |
