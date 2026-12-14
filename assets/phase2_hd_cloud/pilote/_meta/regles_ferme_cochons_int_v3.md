| code | énoncé | seuil | mesure | ok | source |
|---|---|---|---|---|---|
| I1 | fond transparent (4 coins alpha 0), emprise opaque 20-45 % de la fiche | coins = 0 | coins [np.uint8(0), np.uint8(0), np.uint8(0), np.uint8(0)], opaque 37.1 % | OK | MESURE alpha |
| I2 | pente 2:1 de la silhouette (mur arrière long pan, soubassement avant) = ±0,5 | 0,48..0,52 | haut +0.497, bas +0.500 | OK | MESURE régression bord alpha |
| I3 | porcs : 16 à 24, tous sprites isolés | 16..24 | 24 | OK | plan de pose |
| I4 | chaque porc entièrement dans sa case (≥ 1,9 m de la cloison +u, hors allée, hors auge) | 0 violation | 0 [] | OK | MESURE plan |
| I5 | distance mini entre deux porcs ≥ 1,4 m ; 1 à 2 porcs par case | ≥ 1,4 m, 1..2 | 2.10 m ; par case 1..2 ; 3 au parc de tri | OK | MESURE plan |
| I6 | au moins 2 humains lisibles (sprites factory_hd, 1,75 m) | ≥ 2 | 2 | OK | plan de pose |
| I7a | coquille sans plots jaunes : amas jaune vif ≥ 25 px | 0 | 0 amas (0 px) | OK | MESURE couleur (hypothèse, à confirmer à l'oeil) |
| I7b | coquille sans animal peint : amas rose-peau ≥ 150 px dans l'image sans vivants | 0 | 0 amas [] | OK | MESURE couleur (hypothèse, à confirmer à l'oeil) |
| I8 | aucun texte / logo lisible (OCR) | 0 | aucun | OK | MESURE OCR |
| I9 | mur arrière en brique de la même teinte que l'extérieur (ΔE Lab de la médiane à la brique de l'extérieur ≤ 25 : l'intérieur est plus éclairé, toit ouvert) | ≤ 25 | 17.5 | OK | MESURE Lab |
