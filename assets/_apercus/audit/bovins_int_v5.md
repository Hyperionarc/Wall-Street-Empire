# Audit bovins int v5 (commit producteur e7c223d, ext v4 non touchée)

Auditeur indépendant. Lecture des 3 tuiles à 100 % (x2) sur composite gris, crops avant/après dans `bovins_int_v5/defauts/` (haut v4, bas v5). [MESURE] = script, [OEIL] = lecture visuelle.

## Verdict : ferme_bovins_int_v5 = LIVRABLE avec réserves
0 critique, 0 majeur, 7 mineurs. Mes 2 majeurs v4 sont levés.

## Diff vs v4 [MESURE]
Somme |dRGBA| : brut 7,13 %, seuil 12 : 5,93 %, seuil 24 : 5,18 %, seuil 48 : 3,78 %. L'annonce de 4,9 % correspond à un seuil ~24 à 48 (écart minime). Alpha : 0 pixel. Bbox (169,238)-(1012,536) : cuves, carrousel, rangée du fond. 0 pixel changé dans le rang proche (y>536) ni dans les murs hors zone des vaches du fond. Rien d'inattendu.

## Majeurs v4
| id | v5 | état |
|---|---|---|
| N1 rangées face à face | Rang du fond refait : 1 vache par box, tête baissée vers la lisse/allée, foin devant ; rang proche tête vers l'allée. Les deux rangées se font maintenant face [OEIL]. À 100 % ça se lit tête vers l'allée. À x10 la pose reste ambiguë (bloc sombre côté mur qui ressemble aussi à une tête ; pattes qui passent devant la lisse) | CORRIGÉ (réserve lisibilité) |
| N3 carrousel | Barres bleues flottantes toutes supprimées. 8 vaches radiales (4 de dos, griffes + manchon bleu aux pis ; 4 de face, sans griffe, admis). Vaches inchangées | CORRIGÉ (réserve artefacts de plate-forme) |

Aussi : 2 panneaux gris au sol près du carrousel retirés (confirmé tuile C1) ; 3 jauges de niveau ajoutées sur les cuves (une par cuve).

## Défauts v5 (tous mineurs)
- M1 plate-forme du carrousel refaite par FLUX : stries radiales sombres seulement sur la moitié droite, moitié gauche lisse avec rails intérieurs fantômes qui se croisent. Se lit quand même comme un manège avec rails. Crop `n3_carrousel_v4_haut_v5_bas.jpg`, zooms `carrousel_zoom_gauche_v5.jpg`, `carrousel_zoom_droite_v5.jpg`.
- M2 ouvrier gauche du carrousel : pieds flous qui se fondent dans le sol, bottes non lisibles ; ouvrier droit : pied droit = grosse tache blanche (déjà en v4).
- M3 jauges de niveau : 3 tubes gris collés à la paroi, plats, sans ombre, petits ; elles disent « niveau » sans indiquer de remplissage lisible. Crop `cuves_v4_haut_v5_bas.jpg`.
- M4 rang du fond : pose unique répétée (même 3/4 tête basse sur ~17 vaches, 1 brune par recoloration) ; pattes qui pendent devant la lisse. Crop `n1_rang_loin_a/b_...`, `vache_loin_zoom10.jpg`. Pas de chevauchement, pas de fusion.
- M5 carrousel : [MESURE] 4 groupes de pixels identiques (45 à 57 votes, ~15x33 px) entre les vaches de face (copies), et en miroir vers les vaches de dos. Sprite réutilisé, admis.
- M6 restes v4 : barrière du fond grise avec cadre vert ; 1 paire qui se touche au rang proche ; cuves sans remplissage animé.
- M7 ~46 vaches (F1 assoupli), box vides en bout de rang loin : acceptable.

Aucune régression sur murs, rang proche, allée, ouvrier d'allée (inchangé). Détecteurs : 16 blobs (brun, non significatif sur bois/vaches), 27 blocs mous (murs unis), pente 2:1 0,087.
