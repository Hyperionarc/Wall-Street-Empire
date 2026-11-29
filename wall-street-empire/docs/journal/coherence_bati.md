# Journal : cohérence architecturale du bâti résidentiel

Responsable : le bâti résidentiel de la ville (maisons, pavillons, immeubles de logements, petits bureaux PNJ, logements du joueur) forme un tissu urbain homogène et crédible, celui d'une ville française contemporaine. Hors domaine (non touchés) : extérieur et enseigne du Mall, marina, plage, Hôtel du Port, port, aéroport, chantier naval, équipements publics, services de quartier (cafés, boulangeries…).

Verdict de Rémy (nouvelle partie, zoom rapproché autour du Mall) : « Les maisons ne sont pas cohérentes et homogènes en termes de style. »

## Diagnostic (captures `captures/coherence_bati_avant_*.jpg`)

- `cityHouse` : chaque maison PNJ tirait par sa graine un style parmi sept : maison cubique, pavillon à toit rouge vif saturé (S 0,9), maison de ville en brique orange, **chalet savoyard, maison japonaise, villa méditerranéenne à piscine, maison nordique en bois rouge**. 30 % des maisons prenaient en plus l'un des trois pavillons gris de la phase 2 (`maison_pnj_*`).
- `citySpr` : chaque immeuble prenait par sa graine un sprite d'une liste « mondiale » rangée par étages : **brownstone new-yorkais à escalier de secours, immeuble art déco doré**, immeuble londonien, haussmannien, immeuble moderne à panneaux solaires et balcons orange ; 30 % des immeubles de R+2 à R+7 prenaient `immeuble_pnj_a/b`. Les petits bureaux PNJ prenaient la liste « tech/banque » : **cubes vitrés bleus** au milieu des pavillons, banque à pièce d'or.
- Résultat : dans un même îlot, cinq ou six esthétiques sans rapport (matière, couleur de toit, saturation, échelle des fenêtres, hauteur) ; aucune logique de quartier : le hasard de la graine décidait de tout.
- Logements du joueur : échelle de niveaux maison à toit rouge → pavillon gris → cube blanc → brique → tour blanche, sans rapport avec les voisins.

## Décisions

1. **Le style suit l'emplacement** (`batiQuartier`) : l'unité est l'îlot (bloc de 6 cases entre avenues). Quartier et matière tirés par `hash()` sur l'indice du bloc, jamais `rnd()` ni la graine de la case : centre ancien (îlots autour du Mall), faubourg (couronne), pavillonnaire (bord de la ville d'origine), moderne (une extension sur deux hors de la ville d'origine). Matière par îlot : pierre/enduit ou brique au centre et au faubourg ; ardoise ou tuile en pavillonnaire ; enduit blanc en moderne. Tableau et seuils : `docs/STYLE_BATIMENTS.md` § 8.
2. **Familles** (`BATI_FAM`, variantes `BATI_V`) : chaque îlot pioche dans sa seule famille ; le sprite est choisi au plus près du nombre d'étages réel de la case (gabarit), la graine de la case départage. Une maison prend le gabarit de son îlot : maison de ville R+2/R+3 au centre, pavillon R+1 en périphérie. Les petits bureaux PNJ (≤ R+7) prennent un immeuble de ville de l'îlot (bureaux dans un immeuble de pierre, comme en France), les bureaux vitrés seulement en quartier moderne.
3. **Une seule palette, sans nouvel octet d'image** (`batiGrade`) : re-teinte à l'exécution (canvas, une fois par variante, préparée en tâche de fond toutes les 40 ms) : saturation plafonnée à 0,53 ; tuile rouge vif → terre cuite naturelle ou ardoise ; briques et terres cuites → rouge-brun naturel ; brique → enduit clair (masque des briques et de leurs joints, luminance lissée par face : l'ombrage reste, la texture des joints s'efface) ; ardoise → tuile dans les îlots de tuile ; enduit saumon de `immeuble_pnj_b` → crème. 30 variantes à partir de 16 sprites.
4. **Styles retirés** : chalet savoyard, maison japonaise, villa méditerranéenne, maison nordique, brownstone, art déco : ni embarqués (`CITY_NAMES` de `build.py`) ni dessinés. Pas de zone de villégiature où les cantonner : le front de mer a déjà ses propres façades de quai (autre responsable). `CITY_HOUSES` ne garde qu'un repli.
5. **Logements du joueur** (`batiPlayer`) : famille de l'îlot où ils sont posés, au nombre d'étages réel, sur une case (même calage `cityBox` / `vvDraw` que les voisins) ; au-delà de R+10, la tour de logements (inchangé). Sans position (aperçu), l'échelle des niveaux d'origine (t50).
6. **Tours** (au-delà de R+10, bureaux au-delà de R+7) : sprites d'origine, re-teintés avec la même saturation (`batiCity`), y compris les immeubles de bureaux des rivaux et du joueur.

Déterminisme : tout par `hash()` sur l'îlot et la case. Sauvegarde `wse-city-v8` : aucun champ nouveau ; une ancienne partie garde ses cases (type, étages, propriétaire), seule leur apparence s'harmonise. Économie inchangée (purement visuel).

Emprunté comme principe : le découpage d'une ville française en tissus (centre ancien d'immeubles de rapport, faubourgs de maisons de ville, couronne pavillonnaire, quartiers récents) et l'unité d'îlot. Conçu pour le jeu : l'assignation, les familles et la re-teinte.

## Poids

Version publiable (`WSE_PUB_Q=54 WSE_PUB_PQ=66 WSE_PUB_JQ=64`) : **16 657 037 → 16 455 238 octets** (−202 Ko, marge 322 Ko sous 16 777 216) : six sprites retirés, aucune image ajoutée.

## Tests

- Nouveau `t138_coherence_bati.js` (11 contrôles) : aucun style exotique embarqué ni choisi ; chaque case dans la famille de son îlot ; un seul quartier et une seule matière par îlot ; centre autour du Mall, pavillonnaire au bord, moderne hors de la ville, déterministe ; gabarits (≤ R+1 en pavillonnaire, ≥ R+2 au centre) ; re-teinte (≤ 2 % de pixels vifs, ≤ 0,5 % de rouge vif par variante) ; maisons à l'écran dessinées avec le sprite de leur îlot ; logements du joueur ; sauvegarde rechargée avec le même tissu ; 0 erreur de page.
- Lancés (un fichier à la fois) : t01 7/0, t05 6/0, t44 45/0, t99 10/0 (après marquage `_hd` des variantes, comme `p2Recolor`), t125 18/0, t128 20/0, t130 18/0, t131 14/0, t135 13/0, t98 30/0, t80 7/0, t138 11/0. t50 : 16/4, les quatre mêmes échecs sur la version d'avant ce travail (échec connu ; le contrôle de l'échelle des niveaux du joueur y passe).
- Version publiable finale : 16 455 459 octets.

## Captures (deviceScaleFactor 2, `tools/capture_bati.js <dossier> [prefixe]`)

`captures/coherence_bati_avant_*.jpg` et `captures/coherence_bati_apres_*.jpg` : vue large (zoom 0,5), centre, couronne, périphérie au zoom 0,9 et 1,5.

## Reste imparfait

- Les sprites restent ceux de deux sources (rendus de l'usine d'images à 256-320 px, sprites de la phase 2 à 408 px) : la finesse des fenêtres diffère encore un peu d'un sprite à l'autre ; la hauteur d'étage aussi (l'haussmannien est un peu « tassé »).
- Répétition : un îlot de brique en faubourg aligne plusieurs maisons de ville identiques (variation par teinte non faite : elle coûterait un canvas par nuance).
- L'orientation des faîtages est celle de chaque sprite (pas de miroir : la lumière vient de gauche).
- Les services de quartier (cafés, boulangeries, boutiques, pharmacie, barre HLM) gardent leurs sprites ; les équipements publics et le stade ne sont pas re-teintés (autres responsables).
- Bureaux vitrés du joueur et des rivaux en centre ancien : re-teintés (moins bleus) mais toujours vitrés : c'est l'identité de leur type.
