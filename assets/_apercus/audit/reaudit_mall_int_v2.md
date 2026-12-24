# Audit independant : interieur du Mall v2 (commit 0ef93f4) — § 8 AAA, F+10, § 9 commerce

Aucune correction, aucun push. Preuves : `reaudit_mall_int_v2/` (sprites sur gris 226, `ancres_surimpression.jpg` = quads du json dessines sur l'image, crops x3-x4). Planche producteur lue.

## VERDICT : LIVRABLE (0 critique, 0 majeur ; 5 reserves mineures)

## Mesures et lectures
- **Echelle** [MESURE +-10 %] : adulte debout (fontaine, banc) 59-62 px = 1,75 m, coherent avec le 59 px annonce ; hauteur d'etage ≈ 176 px ≈ 5,2 m (double hauteur de galerie marchande, plausible) ; portes vitrees et enseignes a l'echelle des humains. F+10 PASS.
- **Ancres** [MESURE visuelle] : les 16 cellules + 2 extras (`mall_int_v2_ancres.json`, 1240 x 800 comme les PNG) se superposent aux 18 bandeaux d'enseignes (cellules 0-6 et 8-13 sur les facades, 7, 14, 15 sur le mur gauche, 16 et 17 sur les extras) sans decalage visible : alignement OK.
- **Escalator** : 26 marches lisibles, 2 files, balustrades verre, 4 personnes dessus (2 par file), haut raccorde a la galerie, bas au hall (`escalator_x3.jpg`) : PASS. Verriere, fontaine a 2 vasques avec jets, terrasse a 4 parasols, kiosque a store rouge/blanc, arbres en bac, ascenseur vitre : tous presents, ombres de contact et ombres portees coherentes ; lumiere chaude/froide, halos d'enseignes (AAA D5, D4).
- **Personnages** (≈ 57 annonces, lecture a 100 %) : aucune levitation, pieds et ombres au sol ; aucune fusion (3 enfants contre un adulte pres de la fontaine se chevauchent sans se confondre, `foule_fontaine_x3.jpg`) ; clients tournes vers les vitrines (6 a 8), groupes assis sur banc, marcheurs, enfant qui court, porteurs de sacs ; circulation hall -> escalator -> galerie crédible ; repartition par groupes, quelques zones vides (coin gauche et bas). F+2, F+3, F+4, F+8 PASS.
- **Vitrines / enseignes** : 14 themes lisibles (livres, tech, marche, mode, jouets, fleurs, pharma, etc.) avec mannequins, rayonnages, ecran violet ; **enseignes = bandeaux blancs neutres, aucun texte, aucune marque** (les noms sont poses par le jeu) : conforme F2/F+14.
- **Qualite / bruit** [MESURE + OEIL] : 5 crops a 100 % + 7 zones mesurees (sol, murs, verriere, plafond) : aucun grain, aucun pixel mort, aucun halo ; contour alpha propre (7 295 px semi-transparents) ; rendu un peu doux (Blender, pas de netteté « photo »).
- **Avant / apres des passants** : avant = 25 px, aplats vifs, sans ombre portee ; apres = 59 px, proportions, poses variees, ombres, plis : **net progres de realisme et d'echelle** ; reserve : couleurs plus sobres (≈ 40 % de vetements sombres), donc moins lisibles que les anciens aplats vifs a zoom de jeu ; a surveiller a zoom 1.

## Reserves mineures
1. **Grand ecran de gauche** : texture de nuages bleu/blanc floue (bruit procedural agrandi), ne ressemble ni a une pub ni a un contenu ; a remplacer par un degrade neutre ou un visuel net (`ecran_gauche_x4.jpg`).
2. **Variante `_fermee`** : rideaux baisses sur toutes les boutiques mais **les memes clients restent a leurs vitrines, bras tendus vers des rideaux** (F+3/F+4) : retirer ou deplacer les personnages devant les rideaux.
3. Objet vert translucide (tapis/pouf) sous la balustrade de la galerie droite, peu lisible (`galerie_haut_x3.jpg`).
4. Au moins 1 femme vue de dos au haut couleur chair : on dirait un dos nu (`ecran_gauche_x4.jpg`).
5. Aucune entree / sortie du hall ni issue de secours lisible dans la coupe (F+14, mineur).
