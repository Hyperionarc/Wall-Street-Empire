### Ferme de poulets, extérieur v9 (v8 + trappes d'accès avec rampes, poules qui les empruntent) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v10.png` (2048 x 1280). H1-H10 + diff contre v8.

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| H1 | taille et alpha identiques à v8 | 2048 x 1280 RGBA | 2048 x 1280 | OUI | VÉRIFIÉE |
| H2 | RIEN d'autre n'a changé : pixels différents (> 6/255) hors des cadres de trappes, des poules ajoutées / retirées et des portillons | = 0 | 0 hors zones ; 5131 au total (0.20 %) | OUI | VÉRIFIÉE |
| H3 | mêmes ouvriers, camion, palettes, rampe de quai que v8 | identiques | 4 ouvriers ; palettes [[41.0, 46.9], [49.7, 46.7]] ; rampe de quai [1064, 1031, 1174, 1112] | OUI | VÉRIFIÉE |
| H4 | PIGNON (côté emballage) identique à v8 : aucune trappe, rampe ni portillon ; clôture intacte | 0 trappe au pignon ; 0 pixel différent de v8 sur le pignon et sa bande de clôture | 0 trappe au pignon ; 0 pixels différents dans le cadre du pignon | OUI | VÉRIFIÉE |
| H5 | TRAPPES À POULES À L'ÉCHELLE sur les 3 abris : 2 par abri (face longue + pignon de l'abri), cotes 0,40 x 0,45 m, rampe 1,5 m de long x 0,55 m de large (au lieu de 0,8 m et 1,0 m) | 6 trappes ; cotes 0,40 x 0,45 ; rampe <= 2 m ; embrasure >= 20 px² | 6 trappes ; cotes 0.4 x 0.45 m ; rampe 1.5 m ; aire embrasure min 57 px² | OUI | VÉRIFIÉE |
| H6 | RAMPES en bois visibles (pixels de bois ajoutés dans le cadre de chaque rampe, comparés à v8) ; poules qui les empruntent (embrasure, rampe, pied) | >= 60 px de bois en plus par rampe ; chaque trappe : embrasure + rampe + pied | minimum 87 px ; 18 poules aux trappes ; rôles ['descend', 'embrasure', 'pied'] | OUI | VÉRIFIÉE |
| H7 | les 6 trappes sont sur les faces visibles des abris (face longue +v et pignon +u) et l'intérieur v7 reste tel quel (trappes intérieures = trappes coulissantes d'élevage 1,4 x 0,8 m dans le mur côté parc) | abris : 3 ; trappes : 6 | 3 abris, faces ['+u', '+v'] | OUI | VÉRIFIÉE |
| H8 | les grappes de poules du parc de v8 sont conservées (indice de Clark-Evans < 0,80) et seules les poules gênées par une rampe sont retirées | Clark-Evans <= 0,80 ; >= 85 % des poules de v8 conservées | v8 : 0.72 (134 poules) ; v9 : 0.72 (122 poules, 12 retirées = 9 %) | OUI | VÉRIFIÉE |
| H9 | nombre total de poules (parc + trappes) | 100 à 200 | 140 (122 dans le parc + 18 aux trappes ; v8 : 134) | OUI | VÉRIFIÉE |
| H10 | échelle réaliste des poules aux trappes (hauteur poule debout / ouvrier, réel ~ 0,25) | 0,15 à 0,32 | 0.23 | OUI | VÉRIFIÉE |
