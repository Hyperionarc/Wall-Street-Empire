# Réaudit tour 2 — ferme_poulets_int_v6.png (commit 33dfbe4)

Protocole : PROTOCOLE_AUDIT.md (forme + F+1..F+8). 8 tuiles à 100 % (toutes lues), composite gris, détecteurs, crops. Aucune correction, aucun push.
Preuves : `reaudit_tour2/poulets_int_v6/` (composite_gris.jpg, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : LIVRABLE (0 critique, 0 majeur ; réserves mineures pour le niveau AAA)

## Diff vs v5 [MESURE]
brut 3,65 % ; seuil 12 : 2,73 % ; seuil 24 : 2,44 % ; seuil 48 : 2,04 % ; bbox (132,516)-(2141,1477) ; alpha 0. Changement modeste mais ciblé (humains, litière, calibreuse).

## Mes défauts précédents
| Défaut v5 | Statut v6 |
|---|---|
| Humains figés | CORRIGÉ : 11 ouvriers, gestes variés : raclage de litière avec brouette (`defauts/racleur_litiere_x5.jpg`), emballage d'œufs, mirage (table avec plateau), collecte au tapis, chariot de caisses jaunes, poste de contrôle, maintenance, calibrage (`defauts/calibreuse_x4.jpg`) |
| Confetti de poules | CORRIGÉ : poules dans les pondoirs, sur les tiers, autour des mangeoires jaunes (`poules_pondoirs_x4.jpg`) ; densité plausible |
| Litière uniforme | CORRIGÉ : litière propre (paille claire) à gauche, zone sale à fientes brunes (taches nettes) à droite |
| Look inox | CORRIGÉ : calibreuse en inox brossé, plaquettes de calibre XL/L/M/S/XS/D lisibles |
| Arc-en-ciel | PASS : d_palette 3 familles max, aucune alerte (v4 : 6, v5 : 3) |

Pieds au sol et ombres sur tous les humains (F+2 PASS). Aucun objet sur toit (le détecteur signale 2 candidats près du local froid = cartons au sol, faux positifs).

## Défauts mineurs (classés, pour viser le "AAA")
- m1 Poule qui se tient à la pointe du râteau et chevauche la brouette (`racleur_litiere_x5.jpg`) : sprite superposé, lit comme un collage.
- m2 Sprites ouvriers répétés : même pose "porteur de caisse jaune" x2 et "chariot" x1 en miroir ; mêmes casques/vestes.
- m3 Œufs sur tapis très gros (≈ 1/3 de la taille d'une poule) et trop réguliers (alternance blanc/brun régulière).
- m4 Poules debout sur le dessus des rangées de pondoirs : lisible comme volière à étages mais l'ancrage pied/plan est approximatif sur 3-4 d'entre elles.
- m5 Local froid : gros bloc très sobre (un seul ouvrier à proximité, 4 caisses) ; murs latéraux avec traînées verticales répétitives ; fumée/poussière absentes.
- m6 Plusieurs blocs mous (39) = parois/béton lisses, sans problème visible ; aucune fusion.

## Checklist F+
F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PASS ; F+5 PASS (propre/sale, humains grattant, collectant) ; F+6 sans objet ; F+7 PASS ; F+8 PASS (m5 mineur). Qualité visuelle : style homogène, découpage net, échelle humain/poule correcte à l'intérieur.

## Recommandation
Livrer ; les points m1-m3 sont des finitions pour un éventuel tour 3 si on veut grimper au niveau "jeu AAA".
