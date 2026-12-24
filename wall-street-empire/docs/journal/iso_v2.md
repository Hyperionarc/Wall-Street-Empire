# Isométrie v2 : correctif logiciel derrière `?iso=v2` (désactivé par défaut)

Statut : **interrupteur éteint**. Sans `?iso=v2` dans l'adresse, le jeu dessine exactement comme avant (test `t146_iso_v2.js` : aucun sprite remplacé, entrées `P2DIM` d'origine). Rien n'est à valider côté code tant que Rémy n'a pas regardé la planche.

## Ce qui est faux aujourd'hui (mesuré, `iso_audit.md` / `iso_audit.csv`)

- La grille est juste (pente 0,500). 44 des 82 couples (type, sprite) posés sur une dalle ont une pente de dalle hors 0,44-0,58 (0,60 à 0,79).
- Le build écrase ces sprites en entier de `sy = 0,5 / pente`. La dalle redevient juste, mais **les verticales aussi sont écrasées**, alors qu'un sprite rendu à l'élévation `e` doit passer à 30° avec un facteur vertical `cos30° / cos e` (1,18 pour une pente de 0,68) : le volume perd 20 à 38 % de sa hauteur (centrale 6,3 m affichés pour 14 m dessinés ; entrepôt 2,8 m pour 4,2 m ; banque 7,8 m pour 11,8 m).
- Correction à la mesure de l'inventaire : « ~70 sprites avec un flanc de terre brun » était surestimé : `asset_qa.py` calcule l'épaisseur en supposant une pente de 0,5, ce qui prend la pente trop forte pour de l'épaisseur. Avec la vraie pente, seuls **13 couples** gardent un flanc de terre de plus de 2 % de la largeur : 5 mines et carrières (fer, or, phosphate, argile, bauxite : traités par v2), 7 cultures et l'aéroport (hors périmètre v2, à traiter au re-rendu) ; les autres « flancs » sont des socles gris de 1 à 4 %.

## Le correctif (`game.template.html`, bloc « Isométrie v2 », `tools/factory_ai/iso_geom.py`, `tools/build.py`)

Remappage par rangées autour du centre de dalle `yc` (horizontales inchangées) :

| Zone du sprite | Facteur | Raison |
|---|---|---|
| sous `yc` (avant de la dalle, bases des murs) | `sy = 0,5 / pente` | comme aujourd'hui : la dalle redevient 2:1 |
| au-dessus de `yc` (volume) | `su` calculé par sprite | les murs reprennent leur hauteur ; `su = (0,5·φ + f·(R − p·φ)) / R` avec `R = (yc − haut) / demi-largeur`, `f = 0,866 / √(1 − p²)`, `φ = 0,55` (part de l'emprise occupée par le volume), borné entre `sy` et `f` |
| flanc de terre (sous l'arête basse de la dalle, teinte ocre/brun ≥ 50 % des pixels, épaisseur ≥ 2,5 %) | effacé avant le remappage | sol plat sans flanc « diorama » |

Le build calcule les paramètres de chaque sprite de bâtiment (`ISO2`, 40 sprites ; le build échoue en silence vers « table vide » si `iso_geom` manque : le jeu reste alors inchangé). Au chargement, avec `?iso=v2` seulement, le sprite est remplacé par un canevas remappé et son entrée `P2DIM` par la nouvelle (sy = 1) : **tout le reste du dessin est inchangé** (ancrage, recalage `sprFit`, enseignes, ordre de profondeur).
Non touchés : fermes et cultures, ferme d'algues, aéroport (le code lit ces images en pixels : `agBarnCut`, etc.), le petit marché (enseigne de façade peinte en fractions de l'image), l'éolienne et le pylône (pas de dalle), les gisements (un rocher non écrasé masquerait la mine voisine : constaté en capture).

## Preuve que c'est mieux (et sa limite)

- **Vérité terrain** (`tools/factory_ai/test_iso_synth.py`) : des volumes (boîtes pleines, boîtes de 60 %, tours centrales ; pentes 0,60 / 0,68 / 0,78 ; hauteurs 0,4 à 3 demi-largeurs) sont rendus à la pente source ET à la pente 0,5 (la vérité), puis traités par l'écrasement actuel et par v2. IoU de silhouette contre la vérité : **actuel 0,764 → v2 0,946** (36 volumes) ; erreur d'ombrage 4,71 → 1,51 ; v2 n'est moins bon dans aucun cas. Hors calibrage (pentes 0,64 / 0,72, largeurs 0,35 et 0,8, hauteurs jamais vues) : 0,748 → 0,935.
- **Limite honnête** : `φ = 0,55` a été réglé sur le premier jeu de volumes ; le second jeu le valide mais reste synthétique. Sur les vrais sprites (planche), le résultat est lisible, mais un remappage par rangées ne peut pas séparer toit (à écraser) et murs (à allonger) quand ils partagent les mêmes rangées : le toit reste un peu plus relevé qu'à 0,5 (écart résiduel de pente de dalle nulle, de toit non nul). Seul un re-rendu Blender (`RERENDU_BLENDER_ISO.md`) règle tout, y compris la hauteur cible (v2 ne grandit jamais un volume au-delà de ce que le sprite représente).

## Avant / après

`assets/_apercus_jeu/iso_avant_apres/planche_avant_apres.png` : usine, centrale, entrepôt, mine, éolienne, banque, captures réelles 1280 × 800 du jeu (`tools/capture_iso.js`), mêmes cases (`spots.json`). L'éolienne est inchangée (affichée 29,7 m : le chiffre de l'inventaire, 10,7 m, ne correspond pas à ce que le jeu dessine ; cible proposée 35 m).

## Essayer

`city.html?iso=v2` (rebuild : `python3 wall-street-empire/tools/build.py`). Pour revenir : retirer le paramètre. Audit : `python3 tools/factory_ai/iso_audit.py [--rerendu]`.
