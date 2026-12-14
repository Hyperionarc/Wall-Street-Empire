# Registre producteur - cochons int v3 (retouches ciblees apres l'audit independant cochons_v3.md)

Pas de FLUX : meme base (seed 401), memes positions de porcs (24) et memes ouvriers. Verdict final a l'auditeur independant (rien n'est verrouille).
Tuiles : 6 tuiles x2 (`tuiles/`), detecteurs dans `detecteurs.json` (14 -> 15 blobs, 0 suspect ; doublons 4 -> 3 ; blocs mous 5 -> 4).

| Defaut audit | Traitement | Resultat |
|---|---|---|
| I1 : 2 cadres de portail semi-transparents (1050-1195, 520-690) | effaces : mur de brique, dalle et rebord reconstitues par clonage le long de u (guide par le gabarit : classes mur / sol / barriere / muret) ; barriere de tri prolongee jusqu'a son bout ; 2 petites traces nettoyees | cadres absents ; l'ouverture du quai montre le sol jusqu'au bord (comme dans le gabarit : trou du muret entre u 36 et 46). Defauts : bout de la barriere de tri un peu net, petite tache brune douce au pied du mur (1180-1200, 580-590) |
| I2 : paires de porcs identiques | sprites varies dans la meme famille de cap, echelle +-3 a 7 % sur les reutilisations, jamais poses_u_3 / poses_v_3 | 21 sprites distincts (sprite + miroir) pour 24 porcs, reutilisation max 2 (couches) ; plus aucune paire identique a l'ecran |
| I6 : caillebotis clones | les 3 cases clonent chacune une case saine differente (+25, +10, +20 m) avec gain de luminosite 1,03 / 0,97 / 1,0 | votes de doublon 4137 -> 1251 (un seul decalage restant, 20 m) ; reste detectable au detecteur de copies |
| I3 : ouvriers | inchange : aucun sprite de factory_hd avec visage lisible a l'echelle de la scene (tous des figurines 51 px de large) | inchange |

Non traites (hors liste) : I4 porc couche en boudin, I5 plot de brique au coin avant, I7 ecarts de style avec l'exterieur.
Preuve par diff pixel v2 -> v3 : 45 843 px changes sur 1 024 000 (4,5 %), tous dans les zones declarees (porcs + ombres, cadres, caillebotis des 3 cases) ; 0 pixel change hors zones (`pilote/_meta/diff_pixels_int_v2_v3.json`).
Controles I1..I9 OK (`pilote/_meta/regles_ferme_cochons_int_v3.md`).
