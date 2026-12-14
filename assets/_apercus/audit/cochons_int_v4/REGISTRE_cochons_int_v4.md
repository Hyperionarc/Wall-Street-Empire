# Registre producteur - cochons int v4 (coin sud-est refait, audit cochons_v4.md)

Pas de FLUX. Seule la zone du coin sud-est (rectangle 1040-1224 x 510-708) change par rapport a int v3 : porcs, ouvriers, caillebotis identiques. v3 reste intact. Verdict final a l'auditeur independant.
Fichier : `pilote/ferme_cochons_int_v4.png`. Script : `tools/factory_ai/porcs_v5_int_compose.py`. Tuiles x2 dans `tuiles/`.

| Defaut audit v3 | Traitement | Resultat |
|---|---|---|
| bord de dalle coupe et decale (marche en (1058,680-695) et (1204,619)) | rebord (levre + brique) recopie colonne par colonne le long de l'arete, pente 2:1 exacte (decalages 2n, n) | arete continue, sans marche |
| cloison en dents de scie (1090-1116,639-669) | seuls les barreaux sont retires ; face prolongee par UN decalage de 30 px le long de u ; bout coupe net (arete verticale) | barriere droite, bout net |
| tache lisse floue au pied du mur (1170-1200,575-590) | sol clone de beton sain (lisse) et mur clone de brique (3 bandes, decalages 20/40/60 px, gain +-3 % et grain) ; frontiere mur/sol mesuree sur l'image (y = 0,5x - 6,6) | pied de mur propre, joints de mortier continus |
| soubassement brique remplace par du gris plat | bande du rebord clonee depuis le soubassement sain | brique visible le long du rebord |

Preuve par diff pixel int v3 -> v4 : 15 028 px changes (1,5 %), tous dans le coin ; 0 hors zone : `pilote/_meta/diff_pixels_int_v3_v4.json`. Controles I1..I9 OK.
Detecteur de copies : 3 -> 4 doublons (1 de plus : 56 votes, barriere clonee a 30 px). Le mur clone est modifie (gain/grain), donc plus identique au bit.
Defauts restants honnetes : le rebord brique du coin a un motif regulier (bande fine) ; leger halo clair au-dessus de la lisse de la barriere clonee ; mur du coin repete des motifs voisins (decalages 20-60 px) ; 1 064 px remplis par interpolation.
