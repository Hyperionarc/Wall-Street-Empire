# Audit indépendant : terrain AAA (?terrain=aaa) et bâtiments AAA (?batiments=aaa)

Auditeur visuel indépendant, volontairement sévère. 28 décembre 2026.
Objets : commit d7dc28e (terrain, 76 tuiles) et commit c7ebdbe (bâtiments, 12 sprites).
Critère : « crédible face à Anno 1800, Cities: Skylines II, SimCity 2013 » (décrits de mémoire, rien copié), pas « mieux qu'avant ». Référence interne : les fermes rendues dans Blender (cochons, bovins).

## Méthode

- Jeu reconstruit avec les DEUX interrupteurs (`python3 tools/build.py`, sortie dans /dev/shm, `city.html` du dépôt non touché), servi en http, capturé avec Playwright à 1280 x 900 @2x, même graine, mêmes cadrages : défaut, et `?terrain=aaa&batiments=aaa` (captures ville_large, centre, sud, zoom maison, zoom rapport).
- Captures des deux producteurs relues (avant/après terrain, avant/après/comparaison bâtiments, planche de tuiles, PNG des 12 sprites).
- Chaque image lue à 100 % (pixels natifs @2x) ET à 300 % (zoom x3 comme sur téléphone), plus mesures simples (saturation, luminance, parts de zones plates).
- Limites : pas de mesure de fluidité (navigateur sans GPU, ~4 images/s), pas de test jour/nuit, pas d'iPhone réel. Les seuils de la grille AAA restent des cibles de travail non calibrées.

## Verdict en deux lignes

- **TERRAIN : AVEC RETOUCHES.** Asphalte, bordures, dalles et marquages sont nettement meilleurs que l'ancien aplat gris, mais l'herbe est ratée à l'échelle du jeu et l'ensemble reste loin des fermes. Note moyenne 4,2 / 10.
- **BÂTIMENTS : AVEC RETOUCHES (limite « à refaire » pour la variété).** La matière d'un sprite pris seul (brique, tuile, volets, cheminées) est bonne et proche de l'esprit des fermes ; mais la ville obtenue est une armée de clones, deux fois plus haute, plus froide et plus sombre. Note moyenne 5,0 / 10.
- Aucun des deux n'est à activer par défaut. Les deux restent « en option » tant que les bloquants ci-dessous ne sont pas levés.

## Notes /10 (sévères)

| Axe | Terrain | Bâtiments | Fermes (référence) |
|---|---|---|---|
| Matière | 5 | 7 | 9 |
| Lumière et ombres | 4 | 6 | 9 |
| Variété | 4 | 3 | 7 |
| Cohérence | 4 | 4 | 8 |
| Finition | 4 | 5 | 9 |
| **Moyenne** | **4,2** | **5,0** | **8,4** |

Les fermes sont des objets uniques rendus en grande scène : la comparaison de variété est un peu flatteuse pour elles. Sur la matière, la lumière et la finition, l'écart est réel et grand.

## Ce que j'ai vérifié chez les producteurs (confirmé, et complété)

Confirmé :
- **Herbe en aplat à l'échelle d'ensemble.** Oui. Sur la planche, la tuile d'herbe a de vraies touffes ; dans le jeu à zoom 0,42 à 0,8 elles disparaissent : on voit un vert lisse avec un faible treillis de losanges (mosaïque de 6 variantes). Voir image 2.
- **Parcelles en motif répété.** Oui : 5 bétons, 5 pavés, 3 asphaltes seulement ; les lots sont des rectangles de matière différente collés (dalles lisses ici, pavés sombres là), sans logique de quartier. Dans la vue d'ensemble ça lit « damier de plaques ».
- **Occlusion sous bâtiments discrète.** Oui : un liseré, pas d'ombre portée au sol.
- **Bâtiments : clones, hauteur trop grande, ton plus sombre, toits zinc « jouet ».** Oui, tout est exact (voir image 3 et 4). Mesure : luminance moyenne 139,6 contre 152,8 avant (environ -9 %), noirs plus profonds (p5 43 contre 62). L'immeuble de rapport sort à 6 étages (`spots.json`), contre 2 à 3 pour les maisons qu'il remplace.

Ajouté par moi (non signalé) :
1. **Fossé de palette.** Herbe devenue plus saturée (saturation moyenne 0,49 contre 0,40 avant) face à une ville grise (0,16) : prairie « citron vert » façon SimCity 4 contre une ville terne. Elle était plus crédible en olive avant. Aucune transition herbe / trottoir : bord net en losange.
2. **Ville plus pauvre, pas plus riche.** Les maisons individuelles et leurs jardins variés (ouest, sud) deviennent des files d'immeubles identiques. La variété de silhouettes baisse (12 sprites pour 6 types, 2 teintes). Le tissu urbain passe de « quartier pavillonnaire + centre » à « bloc d'immeubles partout ».
3. **Joints noirs** : petits traits sombres aux angles des façades des immeubles (visibles à 100 %, nets à 300 %), 3 à 5 par immeuble. Défaut de rendu des sprites, il se répète sur chaque clone.
4. **Toits delavés** : zinc bleu-blanc surexposé et tuile rose pâle, saturation basse ; ils jurent avec la tuile ocre et les ardoises sombres des anciens sprites.
5. **Mélange de deux styles.** Hôpital, Mall, parc de l'hôtel de ville, pavillons restants, arbres en boules et esplanade du Mall gardent l'ancien rendu (aplats propres, sans grain ni salissures) à côté de pavés et façades rendus en Blender : on voit les deux langages côte à côte. Les parcelles de ferme au nord (noir, rouge, pierre claire, hexagones bleus) n'ont pas reçu le terrain AAA et ressemblent à des tuiles de jeu mobile.
6. **Les ombres des bâtiments ne tombent pas sur le sol** : chaque sprite a un petit socle clair avec ses ombres cuites à l'intérieur, mais la chaussée et les trottoirs voisins ne reçoivent aucune ombre longue (contrairement aux fermes). Les façades sont éclairées et ombrées correctement ; c'est le contact avec le terrain qui reste autocollant.
7. **Carrefours** : le centre de l'intersection est étroit et les passages piétons semblent collés ; correct, sans plus. Les voitures roulent bien sur les voies (pas de décalage observé).
8. **Joints entre sprites** voisins : par endroits, un liseré noir entre deux façades jointives (chevauchement de bords).
9. **Définition** : sprites de 444 px de large pour une case ; au zoom maximum, environ 1 pixel source pour 1 pixel écran : aucune marge pour un iPhone @3x ou un zoom plus fort. Un zoom x3 montre un flou doux, alors que les fermes tiennent à x3.

Points positifs à reconnaître : asphalte avec fissures et marquages lisibles, trottoirs en dalles avec bordure en relief, parking avec places tracées, un jeu de bâtiments dont les briques, tuiles, volets et plates-bandes sont crédibles à x3. Composition combinée à zoom moyen (image `3_ville_avant_apres_ensemble`, au centre) : lisible et plus riche que l'ancien.

## Poids des fichiers et chargement

- Terrain : 76 tuiles WebP, 1,5 Mo au total, chargées à la demande seulement si `?terrain=aaa`. Léger.
- Bâtiments : 12 PNG, 3,6 Mo, mais embarqués en base64 dans `donnees.js` (5,4 Mo), chargé à la demande seulement avec `?batiments=aaa`. `city.html` ne grossit pas (environ 25 Mo, inchangé).
- Défaut inchangé dans les deux cas : aucun risque pour la version actuelle.
- Fluidité réelle non mesurée ici. Le dessin tuile par tuile avec 76 variantes est a priori sans souci ; à vérifier sur iPhone avant d'activer par défaut.

## Bloquants et mineurs

Bloquants (à lever avant toute activation par défaut) :
1. Clones : 2 variantes par type, tirées par case, d'où files d'immeubles identiques et blocs de maisons à toit bleu strictement dupliqués.
2. Hauteur : 6 étages (et jusqu'à 15 pour la tour) à la place de 2 à 3, ce qui change l'échelle de la ville, masque les étiquettes (« HÔPITAL ») et cache les parcelles.
3. Herbe : verte, lisse, saturée, sans transition ; contredit le « niveau fermes ».
4. Palette / tonalité : ville plus froide et plus sombre, toits bleu-blanc surexposés, face à un sol saturé.
5. Joints noirs aux angles des façades (artefact de rendu répété sur chaque clone).

Mineurs :
- Ombres portées au sol absentes, occlusion discrète.
- Parcelles : motif de patchs, 3 à 5 variantes par matière, peu de salissures.
- Raccords de tuiles : pas de rupture franche vue sur route/trottoir ; léger losange sur l'herbe.
- Parcelles de ferme et anciens sprites non convertis (cohérence).
- Carrefour étroit ; passages piétons collés.

## Cinq priorités, classées par gain visuel

1. **Variantes de forme des bâtiments** (gain le plus fort). Au moins 4 à 6 volumétries par type (gabarit, toit, lucarnes, balcons, rez-de-chaussée), des teintes de brique et de pierre, un tirage par quartier ; hauteurs mélangées (2, 3, 4, 6 étages) selon la zone. Vise la fin de l'effet « armée de clones ».
2. **Herbe et transitions du sol.** Rerendre l'herbe avec des lames lisibles à l'échelle du jeu (touffes plus grosses, couleur olive-sauge désaturée), ajouter des bords herbe/trottoir/terre, des chemins et des plates-bandes ; supprimer la lattice de losanges (plus de variantes ou dérive de teinte au sol).
3. **Toits, teintes et joints.** Zinc et ardoise plus sombres et moins bleus, tuile ocre variée, pierre plus chaude ; corriger les joints noirs ; recaler la luminosité d'ensemble (-9 % actuellement).
4. **Ombres portées au sol et contact.** Un calque d'ombre longue (soleil haut-gauche) cuit pour chaque sprite et posé sur trottoir et chaussée, plus une occlusion de contact plus marquée aux pieds de façade, comme dans les fermes.
5. **Parcelles vivantes et cohérence totale.** Zonage par quartier (cours, parkings avec voitures, jardins, mobilier, rustines d'asphalte, flaques), conversion des derniers éléments anciens (parcelles de ferme, esplanade, hôpital) au même rendu.

## Ce qu'il faudrait (matériel et production)

- **Mac avec GPU Metal** (la machine de Rémy : 10 cœurs, 32 Go) : Cycles sur Metal permet de passer de 48 (terrain) et 96 (bâtiments) échantillons à 256 à 512, avec rendu à 2x la résolution (puis réduction) : bords nets, moins de grain, joints propres. Le conteneur actuel (4 cœurs, CPU, disque presque plein) ne permet pas cela.
- **Plus de variantes** : 12 sprites aujourd'hui ; viser 40 à 60 sprites (6 types x 6 variantes x 2 teintes), 10 à 12 tuiles par matière de sol, avec un assemblage en fonction du voisinage.
- **Définition** : sprites rendus à environ 1,5 à 2x leur taille d'affichage, pour tenir un zoom x3 ou un écran @3x.
- **Pipeline lumière commun** : même soleil, même ciel, même exposition que les fermes (réglages à reprendre dans `blender_bat_lib.py`), et un calque d'émission pour la nuit.

## Conclusion franche

Le terrain et les bâtiments sont des tranches verticales honnêtes, techniquement propres, qui montrent que la voie Blender fonctionne dans le jeu. Mais ils ne sont pas au niveau des fermes : sol sans lumière ni ombres, herbe aplatie, ville clonée et trop haute. Le jugement « niveau 0 » de Rémy est excessif pour l'asphalte et pour la matière des façades à x3 ; il est justifié pour la vue d'ensemble, où l'on voit des répétitions et une palette incohérente.

## Fichiers

Images à montrer (dossier `assets/_apercus/audit/audit_terrain_batiments_aaa_auditeur/`) :
1. `1_terrain_avant_apres_x3.png` : asphalte, bordure et dalles avant / après, zoom x3.
2. `2_matiere_ferme_vs_terrain.png` : matière de la ferme rendue contre l'herbe du jeu, même échelle.
3. `3_ville_avant_apres_ensemble.png` : ville défaut contre terrain + bâtiments AAA (mêmes cadrages).
4. `4_defauts_releves.png` : clones, joints noirs, toits délavés, fossé de palette.

Aucune modification du code ni du jeu ; build et captures intermédiaires dans /dev/shm (supprimables).
