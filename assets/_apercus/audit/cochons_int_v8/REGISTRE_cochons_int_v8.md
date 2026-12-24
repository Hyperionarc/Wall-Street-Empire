# Registre producteur - cochons int v8 (demande Remy : portes lisibles ; recos tour 4)

int v7 intacte, ext v8 inchange. Fichier `pilote/ferme_cochons_int_v8.png`. Scripts `int8_scene.py`, `int8_build.py`, `int8_props.py`, `int8_pigs.py`, `verifier_int_v8.py` (15 regles v5 + V16-V20 portes). Tuiles x2 lues + crops x4. Verdict a l'auditeur independant.

| Demande | Traitement | Resultat |
|---|---|---|
| portillon metallique dans chaque enclos sur l'allee | 14 portillons a barreaux (acier bleu-gris fonce, poteau a 2 charnieres, loquet jaune) places a 0,85 m de la cloison, hors auges | 14/14 (V16) |
| circulation (F+9) : portes ouvertes avec porcs qui les franchissent | 2 portillons ouverts (enclos arriere 4 et avant 5) avec 1 porc qui sort et 1 qui entre ; 1 porc dans l'ouverture de la porte de tri ; 2 porcs vers la porte du couloir | 5 porcs en passage (V17) |
| portes de tri coulissantes | rail porteur a 1,5 m sur poteaux, 2 panneaux a barreaux sur chariots, un ferme, un repousse | present (V18) |
| porte de service double au fond | double battant gris-bleu dans le mur du fond, axe de l'allee (v 7-9), hublots, barres anti-panique, bloc « sortie » vert | present |
| sas d'entree + pediluve | pediluve (liquide vert, rebord jaune, tapis), marquage jaune, portique de sas a travers l'allee | present |
| porte du quai | portique a bandes jaune/noir, caisson de rideau, feux rouge/vert, butoirs, pont de quai en tole larmee + bord hachure, devant la zone de chargement (u 36,5-45,5) | present |
| porte vers le couloir exterieur coherente avec l'ext | pignon u=48, axe v 14,0-15,5 = ext (v 41,0-42,5) ; portique + rideau a lanieres ; 2 porcs s'en approchent | meme axe (V19) |
| reco : diversite des porcs | 10 robes (dont tres claire, gris-rose, duroc fonce), marbrures de peau, taches sombres sur ~20 % des porcs, plus de boue sur les enclos « normaux » | rose moins dominant |
| reco : sol nu de l'enclos du fond | litiere de paille (1 100 brins + zones d'ombre) dans le parc de tri | sol couvert |
| reco : jet d'eau en traits plats | nouveau jet (filet qui s'evase, arc, 140 gouttes, couronne d'eclaboussures, flaque irreguliere) sur les 2 jets | jet realiste a 100 % |
| reco : contacts museau-flanc | espacement x1,9 (au lieu de x1,75), 8-9 porcs par enclos | contacts rares |
Defauts restants : les portes du quai et du couloir sont des portiques (le mur d'enceinte est coupe a 0,75 m dans cette vue, pas de battant plein) ; la rampe du pignon cote exterieur est hors silhouette (alpha inchange) ; le portique du sas est un cadre sans battant ; portillons petits (0,85 m = 16 px) ; sprites de porc toujours 22.
