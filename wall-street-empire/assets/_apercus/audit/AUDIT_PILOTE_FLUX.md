# AUDIT PILOTE « 3D + FLUX » (gabarit Blender retravaillé par FLUX.2 klein 4B)

Auditeur indépendant, critère unique : « crédible face à un jeu AAA actuel (Anno 1800, Cities: Skylines II) », pas « mieux que les rendus Blender précédents ».
Entrées : `tools/factory_ai/flux_tout/travail/gabarits/*_gab(.png|_alpha.png|.json)`, `.../final/*.png` (livrés), `.../final_hd/*.png` (même sortie à l'échelle du gabarit), `etat.json`, `journal.jsonl`, `planche_pilote.png`.
Aucun fichier du dépôt modifié hors ce rapport ; aucun push. Les crops de travail étaient dans `/dev/shm` (supprimés).

## 0. Méthode et honnêteté

- Comparaison gabarit / sortie à 100 % (côte à côte, fond gris) et à 300 % (crops ciblés : toits, entrées, grues, mât, bords de tuile, têtes, pattes) avec PIL. Les 8 images ont été vues à 100 % ; 300 % sur les zones à risque seulement. Je n'ai PAS fait la lecture tuile par tuile du protocole (`auditer_tuiles.py`) : c'est un audit comparatif ciblé, pas une validation « LIVRABLE » au sens du protocole.
- [MESURE] IoU de silhouette : alpha de `final_hd` replacé dans le repère du gabarit (décalage du json) contre l'alpha du gabarit. ATTENTION : l'alpha livré semble dérivé du masque du gabarit (IoU des tuiles = 1,0000 exactement). L'IoU mesure donc surtout le masque, pas la fidélité propre de FLUX. La fidélité de contenu est mieux donnée par `structure_ncc` du QC maison (colonne ci-dessous, lue dans `etat.json`).
- [OEIL] : tout le reste.
- Pas de fond : les crops sont sur gris uni ou magenta pour voir l'alpha.

## 1. Mesures

| image | IoU silhouette vs gabarit | alpha hors gabarit | alpha manquant | pixels alpha partiel | structure_ncc (QC) | QC maison |
|---|---|---|---|---|---|---|
| aaa_eq_police_a | 0,983 | 1,6 % | 0,1 % | 4,6 % | 0,80 | REJET (ouvertures_ratio 1,556 ; 30,6 % d'ouvertures inventées) |
| aaa_mai_h_a | 0,979 | 2,0 % | 0,1 % | 5,9 % | 0,81 | ok |
| aaa_spc_port_a | 0,925 | 8,0 % | 0,1 % | 5,3 % | 0,68 | « ok » (à tort, voir port) |
| aaa_tw25_a | 0,980 | 1,9 % | 0,1 % | 6,2 % | 0,79 | REJET (ouvertures_ratio 5,65) |
| ta_herbe_0 | 1,000 (masque copié) | 0 | 0 | 4,5 % | 0,14 (à 0,25 selon la planche) | REJET (ncc, deltaE 26, bord_deltaE 28) |
| ta_route_croix_0 | 1,000 (masque copié) | 0 | 0 | 1,9 % | 0,92 | REJET (bord_deltaE 13,6 > 7) |
| vache_heros_s11 | 0,941 | 5,8 % | 0,4 % | 12,1 % | 0,85 | ok |
| vache_heros_s12 | 0,946 | 4,9 % | 0,7 % | 12,2 % | 0,83 | ok |

Texte/enseigne lisible parasite : `texte_n` = 0 partout (OCR) et rien vu à l'œil. Pas de logo, pas d'inscription sur les conteneurs, le tour, le commissariat. Bon point.
Les boîtes englobantes (hauteur, ancres) restent à 1-4 px du gabarit sur les bâtiments et les vaches : hauteur et emprise au sol conservées.

À noter : `ta_herbe_0` est dans `final/` alors que le journal le marque REJET QC (structure_ncc 0,14). Le dossier `final/` contient donc des images que le QC maison a refusées (herbe, route, police, tour).

## 2. Notes par image

### aaa_eq_police_a : 7/10
Ce qui marche : pierre appareillée crédible, patine, mousse/lierre sur le local technique, ombres cohérentes, auvent et haie propres, aucun texte. Au niveau d'un bon sprite de City-builder récent à 100 %.
Défauts :
- (majeur) fenêtres : la fenêtre éclairée (jaune) et la vitrine d'entrée du gabarit sont perdues ; la porte est devenue une porte en bois sous l'auvent ; plusieurs fenêtres ont changé de contenu (QC : 30 % d'ouvertures inventées). Le gabarit portait la vie (une fenêtre allumée), FLUX l'a effacée.
- (mineur, visible à 300 %) petit triangle noir parasite sur la façade droite près du bandeau bleu (corbeau inventé / artefact) ; dalle de toit du local technique redessinée plus large que ses murs, perspective de la dalle un peu fausse ; mât du drapeau qui change d'épaisseur.
- (majeur fonctionnel, pas FLUX) rien ne dit « commissariat » : drapeau bleu seul. Le gabarit n'avait pas plus, FLUX n'a rien ajouté.
- Détourage propre sur gris, halo faible (1,6 % d'alpha hors gabarit).

### aaa_mai_h_a : 8/10 (meilleure image du lot)
Ce qui marche : tuiles de toit lisibles et irrégulières, briques des cheminées, volets, arbre à feuillage individuel, trottoir en pierre. C'est le seul sprite qui approche vraiment le niveau « Anno ».
Défauts :
- (mineur) antenne de toit devenue une tache orange floue à 300 % (le gabarit avait une antenne fine) ;
- (mineur) arête arrière du toit en escalier / dentelée à 300 % (bord du masque, visible à l'œil au zoom proche) ;
- (mineur) fenêtre du rez-de-chaussée gauche : la porte-fenêtre ouverte noire du gabarit est devenue un volet sombre, lisible ;
- sol de la parcelle : gazon devenu terre sombre, donc moins vivant que le gabarit (perte de couleur) mais plus réaliste.
Pas d'objet inventé notable.

### aaa_spc_port_a : 5/10, bloquant
Défauts :
- (BLOQUANT, détourage) un panneau gris clair opaque et semi-flou remplit l'espace entre les pieds de la grue de gauche (x≈80-320, y≈420-700 dans le repère gabarit) : le fond FLUX n'a pas été détouré, il est resté dans l'alpha (alpha hors gabarit 8 %, le pire du lot bâtiments). En jeu : un « voile » blanc sur la ville. Visible sans zoom.
- (majeur) les grues bleues d'acier du gabarit sont devenues du béton beige, avec traverse massive : une grue de port en béton n'est pas crédible AAA ; changement de palette total (le port bleu/coloré devient beige terne), rupture avec le reste du port jeu.
- (majeur, objet inventé) le lampadaire blanc est devenu un mât en treillis surmonté d'une barre radar : objet nouveau, hauteur identique mais fonction différente.
- (majeur) bord supérieur du hangar à toit en dents de scie : détourage en dents (aliasing) à 300 %, visible à 100 % sur le toit du hangar.
- (mineur) les conteneurs sont très bons (ondulations, rouille, ombres) : c'est le meilleur élément de l'image.
- structure_ncc 0,68 (le plus bas des bâtiments) : la géométrie a le plus dérivé ; le QC l'a laissé passer, à tort.

### aaa_tw25_a : 6/10
Ce qui marche : silhouette conservée (IoU 0,98, hauteur identique à 4 px), socle en pierre propre, gradins du couronnement, lecture « tour des années 60 » à 100 %.
Défauts :
- (majeur) façade en bouillie à 300 % : vitrages bleu nuit devenus un patchwork aléatoire de teal, beige et rideaux orangés ; chaque travée est différente ; aucune fenêtre n'a l'air d'une fenêtre, plutôt une texture. À 100 % ça passe pour « fenêtres variées », à 300 % l'œil voit du bruit (QC : ratio d'ouvertures 5,65).
- (majeur) changement de palette : le gabarit sombre et vitré (type tour de bureaux) devient une tour beige-teal ; l'identité « tour de bureaux financiers » est atténuée.
- (mineur) antenne sans traverses, devenue un bâton segmenté ; sommet à bord légèrement dentelé.
- (mineur, résolution) `final/` fait 444×1313 alors que la sortie FLUX fait 390×1152 : agrandie ×1,14, donc plus molle que les autres.

### ta_herbe_0 : 2/10, bloquant
Défauts :
- (BLOQUANT, fidélité) FLUX a ignoré le gabarit (ncc 0,14) : au lieu d'une herbe homogène sans bordure, il a inventé un parterre encadré d'une bordure de pierre épaisse avec deux bandes de dallage blanc au milieu. Ce n'est plus une tuile de terrain, c'est un massif de jardin ; posée en grille elle dessinerait un quadrillage de cadres de pierre.
- (BLOQUANT, bords de losange) à gauche et en haut à droite, une bande de 15-25 px vert pâle lisse et flou (dégradé, aucune texture) dépasse hors de la dalle réelle, à l'intérieur du masque : c'est le « halo vert » demandé. Visible à 100 % (voir planche). Le bord de la dalle n'est pas sur le losange : le bord réel FLUX est décalé du masque, d'où la bande.
- (majeur) pas de raccord possible : aucune herbe ne se prolonge de tuile en tuile ; bord_deltaE 28 (seuil 10).
- l'herbe elle-même est belle (brins fins, pâquerettes), donc la texture serait utilisable SI on enlevait la bordure.

### ta_route_croix_0 : 7/10
Ce qui marche : bitume à gros grain très crédible, passages piétons, trottoirs aux dalles et joints, bordures arrondies propres. Sortie du losange nette : pas de halo (alpha = masque exact, pas de bande hors dalle).
Défauts :
- (majeur raccord) bord_deltaE 13,6 pour un seuil de 7 : la teinte du bitume au bord diffère nettement du gabarit (le gabarit est gris moyen, FLUX plus sombre et bleuté, grain plus gros). Entre deux tuiles route droite/carrefour au gabarit, le raccord se verra. Non testé contre une tuile voisine FLUX (il n'y en a qu'une).
- (majeur) ombre portée de bordure peinte dans le bitume (grande tache sombre en arc devant chaque trottoir) : ombre cuite dans la tuile, donc incohérente avec la direction d'une éventuelle ombre dynamique et répétée sur toutes les tuiles. Absente du gabarit.
- (mineur) certaines bandes de passage piéton sont blanc plat, une bleutée, sans usure, alors que le reste est très texturé.
- (mineur) un bord de caniveau sombre irrégulier sur le côté haut gauche, pas dans le gabarit.

### vache_heros_s11 : 8/10  /  vache_heros_s12 : 7,5/10
Ce qui marche : de loin, la meilleure image « photo » du lot : pelage avec poils, mamelle, fanons, yeux crédibles, sabots, boucle d'oreille. Anatomie correcte (4 pattes, 1 queue, pas de membre fusionné). Direction : sud-est comme le gabarit (corps), tête un peu plus tournée vers le spectateur que le gabarit (gabarit : museau vers le bas-droite). Cohérence de silhouette avec le gabarit (IoU 0,94).
Défauts :
- (majeur, détourage) halo gris clair autour des pattes et des sabots, surtout pattes avant droites et sabot arrière droit : restes d'ombre de fond conservés dans l'alpha (alpha hors gabarit 5-6 %, alpha partiel 12 %). Sur fond vert, un contour clair visible, y compris à 100 %.
- (majeur) tache beige en forme de queue/frange sur la patte arrière gauche à gauche du corps (fond flou ou poil) ; incertaine : à vérifier au retouche.
- (majeur, cohérence s11/s12) les deux têtes sont différentes : s11 museau noir avec fine liste blanche, deux oreilles dont une cachée, étiquette jaune ; s12 liste blanche large, museau rose et clair, oreille orange/jaune avec étiquette rouge. Le corps est quasiment le même mais les taches de l'épaule et du cou ne sont pas identiques. Si s11 et s12 sont des variantes, c'est acceptable ; si ce sont deux poses de la même vache (animation, doublon dans un troupeau), les deux têtes cassent l'identité.
- (mineur) reflets mouillés / satinés sur le dos, un peu « 3D gloss » ; sabot en doigt unique mal défini à 300 %.
- Pas d'ombre au sol dans l'alpha (normal pour un sprite, mais l'ombre devra venir d'ailleurs).

## 3. Cohérence de style entre les 8 images

- Maison, commissariat, tour, port, vaches : même famille (lumière chaude rasante venant de la gauche, ombres vers la droite, patine, desaturation). Pas de patchwork majeur entre les bâtiments.
- Écarts : (1) l'herbe (vert froid foncé, bordure de pierre) et la route (gris froid bleuté) n'ont pas la chaleur des bâtiments ; (2) le port est beige/terne alors que les autres sont chromatiques ; (3) la tour est passée d'un verre sombre à du teal/beige, plus pâle que ses voisins ; (4) les socles de trottoir des bâtiments (granit gris) ne sont pas de la même matière que les trottoirs clairs de la tuile route ; (5) niveau de détail : bâtiments à 100 % très détaillés, mais l'herbe est trop fine et trop dense (bruit) par rapport au bitume.
- Échelle de détail : cohérente pour les bâtiments, incohérente entre le grain du bitume (gros) et celui de l'herbe (très fin).

## 4. Verdict honnête face à l'AAA

Aucune de ces images n'est « Anno 1800 / Cities: Skylines II ». Le texturage matière est au niveau, mais il manque : définition de ~444 px de large (une maison AAA à l'écran utilise bien plus de pixels), vie (pas de fumée, pas d'habitants, pas de fenêtres allumées), et cohérence de pipeline (alpha, bords). La maison pilote est la plus proche, et clairement meilleure que le gabarit. Le rendu photoréaliste ajoute surtout de la patine ; il perd les repères fonctionnels que le gabarit portait (fenêtre allumée, lampadaire, couleurs de grue). La méthode échoue sur les surfaces plates sans structure (herbe) et sur les fonds (port, vache : détourage).

## 5. Défauts bloquants (liste)

1. Port : panneau gris opaque entre les pieds de la grue (détourage raté), alpha 8 % hors gabarit.
2. Herbe : bordure de pierre et chemins inventés, tuile non raccordable ; bande verte lisse hors dalle (halo) ; QC en rejet et pourtant dans `final/`.
3. Port : grues en béton beige, mât radar inventé, bord denté du hangar.
4. Tour : façade bruitée à 300 %, palette changée.
5. Vaches : halo gris autour des pattes/sabots ; têtes différentes entre s11 et s12.
6. Route : bord_deltaE 13,6 (raccord), ombres cuites dans le bitume.
7. Police : fenêtres/porte du gabarit effacées, pas d'identité de commissariat.

## 6. Verdict par famille

| famille | image | note | verdict | condition |
|---|---|---|---|---|
| maison | aaa_mai_h_a | 8/10 | GARDER | corriger l'antenne et l'arête dentelée du toit si le temps le permet |
| équipement | aaa_eq_police_a | 7/10 | RETOUCHER | rétablir fenêtre allumée / vitrine, supprimer le triangle noir, ajouter un signe de fonction |
| tour | aaa_tw25_a | 6/10 | RETOUCHER | refaire les vitrages (la façade est du bruit à 300 %), garder la palette sombre du gabarit, refaire à la taille native |
| port | aaa_spc_port_a | 5/10 | RETOUCHER (lourd) | détourer le panneau gris, rétablir l'acier bleu des grues, retirer le mât radar, corriger le bord denté ; sinon ABANDONNER |
| herbe | ta_herbe_0 | 2/10 | ABANDONNER (cette méthode pour ce type) | FLUX ignore le gabarit ; utiliser une texture d'herbe tuilable classique, ou FLUX avec bordure masquée et contrainte de ncc > 0,7 |
| route | ta_route_croix_0 | 7/10 | RETOUCHER | recaler le bord au gabarit (deltaE bord < 7), retirer l'ombre cuite, tester en grille avec les tuiles voisines |
| vache | s11 / s12 | 8 / 7,5 | RETOUCHER (proche de GARDER) | nettoyer l'alpha autour des pattes/sabots et la tache sur la patte arrière, choisir une seule tête si ce sont des poses d'une même vache |

## 7. Conclusion

La méthode « 3D + FLUX » apporte un vrai gain matière sur les objets compacts (maison, équipement, vache), pas sur les tuiles de terrain ni sans contrôle d'alpha. Le gain n'atteint pas l'AAA sans résolution et vie en plus. Priorités : (1) détourage/alpha automatique et contrôle des « ouvertures » avant de copier dans `final/`, (2) exclure de `final/` toute image en rejet QC, (3) ne pas utiliser FLUX tel quel sur les tuiles de terrain.
