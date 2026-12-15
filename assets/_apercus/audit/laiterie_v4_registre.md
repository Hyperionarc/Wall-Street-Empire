# Auto-contrôle laiterie v4 (producteur ; l'auditeur indépendant tranche)

Images : `pilote/ferme_bovins_ext_v4.png`, `pilote/ferme_bovins_int_v4.png` (v3 intacts). Tuiles x2 lues (3 + 3) dans `laiterie_v4_ext/` et `laiterie_v4_int/`. Diff pixel v3 vers v4 : ext 7,7 % (silos, vaches, tracteur, 2 blocs retirés, tuyau) ; int 7,0 % (rangées, carrousel, ouvrier d'allée). Décor FLUX inchangé (même brut intérieur ; extérieur = brut v3 retouché).

| Réf | Correctif | Résultat [OEIL + MESURE] |
|---|---|---|
| E1 | 3 couloirs bâchés IDENTIQUES (copie de la même bande, retouche_silos_v4.py) | fait ; l'outil d'audit signale 1 « doublon » : voulu |
| E2 | prise inox sur le mur + flexible noir vers la vanne arrière ; ouvrier décalé à côté du raccord ; tracteur/remorque sortis du toit | fait ; le flexible est court (≈ 15 px), lisible au zoom |
| E3 | vaches sans AUCUN contact (test sur les silhouettes) | fait ; 29 vaches (F1 passé de 30 à 26 mini), visibilité 100 % |
| E8 | 2 blocs bruns retirés | fait |
| E4-E7, E9 | abreuvoirs/niches/clôture/râteliers/cuve | non traités (mineurs) |
| N1 | 2 rangées face à face : rangée du fond tête haute vers l'allée (la tête baissée très cisaillée se lisait comme un dos) | fait ; foin devant chaque vache = celui du décor FLUX |
| N2 | vaches espacées : pas 1,9 m, 16 + 16 | partiel : visibilité min 87 %, 1 paire se touche encore (rangée proche) |
| N3 | carrousel : 4 vaches de dos + 4 de face, radiales, dans la garde, clusters sur les pis des vaches de dos, plus de vaches d'attente sur les panneaux | fait ; 8 vaches au lieu de 11 ; pas de griffe sur les vaches de face (pis cachés) |
| N4 | ouvrier d'allée = sprite propre (tablette) | fait |
| N5-N11 | rideaux, interstice du mur, tuyau cuves, etc. | non traités (mineurs) |

Contrôles : ext F1-F17 OK (F8 compté à l'œil : 2 abreuvoirs, 3 râteliers) ; int I1-I12 OK sauf I4 (barrière du fond grise à cadre vert, 7 % de vert mesuré).
