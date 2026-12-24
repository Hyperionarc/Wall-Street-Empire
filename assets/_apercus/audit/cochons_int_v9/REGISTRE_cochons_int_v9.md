# Registre producteur - cochons int v9 (audit int v8 / ext v9 : F+10 quai, portillons, niveau Anno)

int v8 intacte. Fichier `pilote/ferme_cochons_int_v9.png` (+ `_meta/ferme_cochons_int_v9_avant_etalonnage.png` = rendu sans etalonnage). Scripts `int9_*.py`, `grade_anno.py`, `verifier_int_v9.py`. Tuiles x2 + crops lus. Verdict a l'auditeur independant.

| Defaut (audit) | Traitement | Resultat |
|---|---|---|
| MAJEUR leger : ouverture du quai 8 m dedans vs 4,5 m dehors | portique de quai ramene a u 40,0-44,5 (4,5 m), pont de quai et butoirs recales | 4,5 m (V21) |
| mineur : portillons petits | largeur 0,85 -> 1,0 m, hauteur 1,02 -> 1,2 m, poteaux 1,34 m, lisses et barreaux plus epais, loquet jaune plus gros | lisibles a 100 % |
| mineur : presque tous fermes | 4 portillons ouverts (2 enclos arriere, 2 enclos avant) avec 4 porcs qui les franchissent + 1 porc a la porte de tri + 2 a la porte du couloir | V17 : 4 ouverts, 7 porcs en passage |
| Anno : plage dynamique 0,49 -> >= 0,60 | etalonnage : courbe en S (ombres creusees, hautes lumieres tenues), virage chaud / ombre froide, saturation +14 %, vignettage | plage_dynamique 0,622 (mesure metriques_aaa.py) |
| Anno : lumiere interieure plate | 4 appliques murales dessinees (u 6/18/30/42), poches de lumiere chaude sur l'allee et lavis de lumiere sur le mur | lumiere dirigee |
| Anno : pas de calque d'emission | halos + coeurs : appliques, bloc « sortie », ecran de l'armoire, feux du quai, afficheur de la balance | 7 types de sources |
| Anno : aucun reflet sur la dalle humide | masque des sols mouilles (enclos laves / en lavage, quai, allee du jet) : assombrissement froid, reflets verticaux des appliques, paillettes discretes | reflets lisibles |
Defauts restants : l'etalonnage est un post-traitement 2D (les poches de lumiere n'epousent pas la 3D du mur) ; plage 0,62 reste en categorie B de la grille D3 (A >= 0,80) ; portillons de 19 px ; sprites de porc toujours 22 ; portiques du quai et du couloir sans battant plein (mur coupe a 0,75 m).
