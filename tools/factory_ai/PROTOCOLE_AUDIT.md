# PROTOCOLE D'AUDIT D'IMAGE (obligatoire)

S'applique à TOUT agent qui produit une image (extérieur, intérieur, sprite, planche). Une image non auditée selon ce protocole n'est pas livrée, ni verrouillée, ni montrée à Rémy.
Règle de fond : **le producteur ne valide pas son propre travail seul.** Un second agent (vérificateur indépendant, sans avoir généré l'image, sans droit de la corriger) applique ce protocole et rend un registre de défauts. Le producteur corrige, le vérificateur re-contrôle.

Origine de la règle (14 déc.) : l'intérieur de la ferme de cochons a été livré « verrouillé » alors qu'il contenait des porcs-jambons, des porcs fusionnés et un ouvrier sans visage. Contrôles de l'époque = vue d'ensemble seulement.

## 1. Procédure (dans l'ordre, sans raccourci)

1. **Lancer l'outil** : `python3 tools/factory_ai/auditer_tuiles.py IMAGE.png --sortie assets/_apercus/audit/<nom>/`
   - défaut : tuiles de 512 px avec recouvrement de 25 %, agrandies ×2 (fichiers `_x2`) pour la lecture ; 5-10 s, CPU léger (pas de GPU, compatible avec une génération en cours).
   - grande image (≥ 2048 px) : `--tuile 1024 --grille 4x4` (5x5 au-delà de 4096 px ; l'outil avertit si le recouvrement < 10 %).
   - `--cible rose` (porcs, défaut), `brun` (vaches/bœufs), `aucune` (poulets, ou tout le reste).
2. **Lire CHAQUE tuile avec Read, une par une** (fichier `tuiles/tuile_Lx_Cy_x2.png`). Lire seulement la vue d'ensemble ou la planche de contrôle ne compte pas : les défauts de Rémy (jambons, fusions, visage) ne se voient pas à 25 %. Une tuile quasi vide (< 3 % opaque, signalée dans le rapport) peut être lue à 100 %, mais lue.
3. **Pour chaque défaut** : noter coordonnées dans l'image d'origine (= origine de la tuile + coordonnée/zoom), faire un crop agrandi ×4 à ×6 enregistré dans `assets/_apercus/audit/<nom>/defauts/`, et le regarder (Read) avant de le classer.
4. **Passer la checklist (§3)** : chaque case cochée = vérifiée sur les tuiles, pas supposée.
5. **Lire les détecteurs (§2)** et confirmer ou infirmer chaque alerte à l'œil sur son crop. Un détecteur muet ne prouve rien.
6. **Rendre le registre (§4)** et le verdict (§5). Une image avec ≥ 1 défaut critique ou ≥ 3 majeurs est REFUSÉE.
7. Après correction par le producteur : refaire les étapes 1 à 6 sur la nouvelle version (pas seulement sur la zone corrigée : une correction casse souvent ailleurs).

## 2. Ce qui est mesuré et ce qui est vu à l'œil (honnêteté)

Chaque ligne d'un rapport porte une étiquette :
- **[MESURE]** : chiffre calculé par le script, reproductible. Fiable pour ce qu'il mesure, rien de plus.
- **[HYPOTHESE]** : alerte automatique ; peut être un faux positif ; à confirmer sur le crop.
- **[OEIL]** : jugement après lecture de la tuile. C'est la source principale des défauts d'animaux, de personnes et de composition.

Détecteurs fournis (`auditer_tuiles.py`) et leurs limites réelles :

| Détecteur | Ce qu'il mesure | Limites connues (testées) |
|---|---|---|
| Doublons exacts | fenêtres 10×10 px identiques au bit près, même décalage (copie) ou en miroir | Retrouve un sprite collé 2 fois sans retouche (testé : copie et copie miroir détectées, plusieurs milliers de votes). Ne voit PAS un doublon redimensionné, recoloré ou avec ombre/alpha différents. Sort aussi des faux positifs légitimes : traits de route répétés, auges identiques. |
| Blobs « animal » (composantes connexes sur masque couleur) | aire, solidité (aire / enveloppe convexe), texture interne, taches sombres ; alerte FUSION (aire > 1,7× médiane), FORME CREUSE (solidité < 0,70), JAMBON (rose lisse) | Les barrières et rails qui cachent une partie d'un animal font baisser la solidité : faux positifs fréquents. Masque « rose » = peau claire seulement ; « brun » capte aussi les murs en bois (faux positifs). Ne détecte pas qu'une tête manque. |
| Zones molles | blocs 48 px à contraste mais variance de Laplacien < 12 % de la médiane | Sur l'intérieur cochons, les 8 blocs « mous » sont du béton et du pan de toit lissés : pas des animaux. Ne remplace pas la lecture. |
| Pente 2:1 | part de l'énergie de contours à ±26,57° (±3°) ; histogramme d'angles | Indicatif (les rails, cloisons et animaux ont d'autres angles). Pour la géométrie du bâtiment, mesurer la silhouette alpha (arêtes de la coupe : régression sur le bord haut/bas, ex. cochons int = 26,57° exact). |
| Bord alpha | part de pixels de bord à alpha partiel | Détecte un bord « escalier » (ratio < 0,25) ; ne juge pas un halo clair. |
| Tuiles | % de pixels opaques | Signale les tuiles vides. |

Ne PAS annoncer « vérifié » pour : tête/yeux/oreilles présents, anatomie correcte, humain lisible, usage des accessoires, surcharge. Ce sont toujours des [OEIL].

## 3. Checklist de défauts

**Animaux** (chaque animal, pas un échantillon)
- tête visible avec yeux, oreilles, museau/bec ; 4 pattes (2 pour une poule) lisibles ou cachées de façon plausible
- formes fusionnées : deux corps dont les contours se confondent ; un corps « pincé » ou deux fois trop long
- « jambon » : masse rose ou brune lisse sans tête ni pattes identifiables
- membres manquants ou en trop, tête en double, queue/oreille au mauvais endroit
- ombre portée présente, même direction que les voisins ; pieds posés au sol (pas de flottement)
- découpe : halo clair, bord en escalier, morceaux de fond, animal coupé par un bord ou une cloison
- doublons : même sprite répété à l'identique côte à côte (mesure + œil), mêmes poses en série
- animal dans un mur, derrière un objet qui le traverse (mât, rail passant dans la tête)

**Personnes**
- proportions (tête ≈ 1/7-1/8 de la taille), deux bras, deux jambes, deux mains, pieds visibles
- visage lisible (ou clairement de dos), vêtements lisibles, posture naturelle, activité plausible
- échelle : adulte ≈ 1,75 m, cohérent avec la porte et les animaux ; pas de membre « détaché » du corps

**Objets**
- chaque accessoire a un usage évident et plausible ; pas d'objet décoratif répété sans fonction (poteaux jaunes, crochets, haubans)
- aucun objet coupé par un bord, flottant, ou se terminant dans le vide
- textures finies, pas de flou local, pas de bouillie, pas de texte/logo illisible

**Composition**
- surcharge : le sujet principal se lit en 1 seconde ? Compter les éléments (animaux, rails, poteaux, accessoires) ; trop d'éléments qui se croisent = défaut
- vide inutile (grande dalle ou rampe lisse hors échelle), échelle incohérente entre bâtiment, animaux, personnes, véhicules
- profondeur : ordre d'affichage (rien devant ce qui devrait être derrière), occultations plausibles
- éléments irréalistes (poutres obliques traversant les enclos, rail se terminant en l'air)

**Géométrie**
- pente 2:1 : arêtes du sol et des murs à ±26,57° (mesurer la silhouette)
- sol plat, murs verticaux, emprise rectangulaire fermée (pas d'encoche, pas de plancher absent)
- lumière : une seule source, ombres dans le même sens, pas de zone plate décorrélée

## 4. Registre de défauts : format et gravité

| # | gravité | position image (x,y,x2,y2) | description | mesure / œil | origine | correction possible | crop |
|---|---|---|---|---|---|---|---|

Gravité :
- **critique** : visible à l'échelle du jeu, rend l'image refusable à lui seul (animal-jambon, fusion, humain illisible, sol absent, objet flottant, géométrie cassée) ; il faut régénérer ou remplacer l'élément
- **majeur** : visible sans zoom et dégrade nettement (surcharge locale, échelle fausse, objet sans usage, halo, coupure)
- **mineur** : visible seulement en zoom (bord pointillé, pose répétée, flou léger)

Origine à indiquer pour chaque défaut : **FLUX (peinture)** = généré dans la scène ; **sprite composé** = sprite isolé collé (défaut de découpe, d'échelle, d'ombre, de placement) ; **gabarit/géométrie** ; **détourage**. C'est elle qui dit comment corriger : un défaut de peinture se corrige en remplaçant l'élément par un sprite propre ou en désencombrant, pas en re-tirant toute la scène.

## 5. Verdict et circulation

- REFUSÉ si ≥ 1 critique ou ≥ 3 majeurs. ACCEPTÉ SOUS RÉSERVE si 1-2 majeurs listés. ACCEPTÉ si seulement des mineurs.
- Le vérificateur écrit le registre dans `assets/_apercus/audit/REGISTRE_DEFAUTS.md` (ou le sous-dossier de l'image) avec les crops ; il ne modifie pas l'image, ne relance pas de génération.
- Le producteur ne peut pas verrouiller (`ASSETS_VERROUILLES.md`) une image sans verdict ACCEPTÉ d'un vérificateur datant de la version courante.
- Les sprites isolés (bibliothèque) passent aussi le protocole AVANT d'être réutilisés : une tête en double dans un sprite (ex. `porcs/poses_u_3.png`) se retrouve dans 40 copies.

## 6. Modèle de rapport

`auditer_tuiles.py` écrit `rapport_modele.md` dans le dossier de sortie : détecteurs pré-remplis, une ligne par tuile (case « lue »), checklist à cocher, tableau de registre, verdict. Le rapport est rendu rempli : toute case « lue » vide = audit incomplet.
