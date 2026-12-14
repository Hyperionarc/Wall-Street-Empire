# Rapport d'audit : ferme_cochons_ext_v5

Image : `assets/phase2_hd_cloud/pilote/ferme_cochons_ext_v5.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 9 blobs de couleur animal, aire mediane 2683 px. Suspects : [1, 2, 6, 7, 12]
  - [HYPOTHESE] blob 1 (338,131)-(652,316) : FUSION? aire 7.2x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.56  -> crop `crops/ferme_cochons_ext_v5_blob001.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 2 (643,195)-(980,476) : FUSION? aire 7.2x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.41  -> crop `crops/ferme_cochons_ext_v5_blob002.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 6 (656,262)-(753,351) : FORME CREUSE/FUSIONNEE? solidite 0.47  -> crop `crops/ferme_cochons_ext_v5_blob006.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 7 (197,287)-(504,463) : FUSION? aire 2.7x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.67  -> crop `crops/ferme_cochons_ext_v5_blob007.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 12 (523,307)-(662,352) : FORME CREUSE/FUSIONNEE? solidite 0.58; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_ext_v5_blob012.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 11 groupes
  - [HYPOTHESE] identique, 513 votes, A=[401, 231, 762, 575] B=[473, 267, 834, 611] -> `crops/ferme_cochons_ext_v5_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 448 votes, A=[127, 209, 726, 556] B=[183, 237, 782, 584] -> `crops/ferme_cochons_ext_v5_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 195 votes, A=[428, 223, 481, 256] B=[836, 367, 889, 400] -> `crops/ferme_cochons_ext_v5_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 180 votes, A=[429, 223, 481, 254] B=[645, 375, 697, 406] -> `crops/ferme_cochons_ext_v5_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 170 votes, A=[429, 223, 481, 254] B=[617, 301, 669, 332] -> `crops/ferme_cochons_ext_v5_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 162 votes, A=[67, 209, 713, 464] B=[195, 273, 841, 528] -> `crops/ferme_cochons_ext_v5_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 59 votes, A=[466, 179, 486, 196] B=[648, 268, 668, 285] -> `crops/ferme_cochons_ext_v5_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 59 votes, A=[465, 179, 485, 196] B=[797, 397, 817, 414] -> `crops/ferme_cochons_ext_v5_doublon08_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 49 votes, A=[616, 299, 672, 332] B=[836, 365, 892, 398] -> `crops/ferme_cochons_ext_v5_doublon09_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 48 votes, A=[466, 181, 485, 196] B=[790, 439, 809, 454] -> `crops/ferme_cochons_ext_v5_doublon10_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 43 votes, A=[466, 181, 486, 196] B=[538, 257, 558, 272] -> `crops/ferme_cochons_ext_v5_doublon11_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 0 blocs ; mediane var. Laplacien 2627.7
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.088 ; horizontale 0.03 ; verticale 0.041
- [MESURE] bord alpha : ratio de bord adouci 0.55 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 53.8 % opaque | (32, 130, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 53.2 % opaque | (481, 130, 993, 617) | [ ] | | |

## 3. Checklist (cocher apres lecture ; toute case non cochee = audit incomplet)

**Animaux**
- [ ] chaque animal a tete, 2 yeux (ou 1 en profil), oreilles, museau/bec, 4 pattes (ou 2) lisibles
- [ ] pas de formes fusionnees (deux corps dont les contours se confondent) ; pas de membre manquant ou en trop
- [ ] pas de 'jambon' : corps rose lisse sans tete ni pattes identifiables
- [ ] ombre portee presente, meme direction que les voisins, pieds au sol (pas de flottement)
- [ ] decoupe propre : pas de halo, pas de bord en escalier, pas de morceau de fond
- [ ] pas de doublons identiques cote a cote ; poses et tailles variees

**Personnes**
- [ ] proportions (tete 1/7 a 1/8 de la taille), deux bras, deux jambes, deux mains
- [ ] visage lisible (ou volontairement de dos), vetements lisibles, posture naturelle, pieds au sol
- [ ] echelle coherente avec l'animal et la porte (adulte ~ 1,75 m)

**Objets**
- [ ] chaque accessoire a un usage evident et plausible (pas d'objet decoratif flottant)
- [ ] aucun objet coupe par un bord ou un mur ; textures finies (pas de bouillie)
- [ ] pas de flou local, pas de texte/logo illisible

**Composition**
- [ ] pas de surcharge : on distingue le sujet principal en 1 seconde
- [ ] pas de vide inutile ; echelle coherente entre batiment, animaux, objets
- [ ] profondeur : ordre d'affichage correct (rien devant ce qui devrait etre derriere)
- [ ] rien d'irrealiste (animal dans un mur, objet traversant un autre)

**Geometrie**
- [ ] pente 2:1 respectee (aretes du sol a +-26.57 deg)
- [ ] sol plat (pas de bosse/ondulation parasite), murs verticaux, emprise rectangulaire
- [ ] ombres coherentes (une seule source de lumiere)

## 4. Registre des defauts

| # | gravite (critique/majeur/mineur) | position image (x,y) | description | mesure ou oeil | origine | correction possible |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

## 5. Verdict

[ ] ACCEPTE  [ ] REFUSE (>= 1 critique, ou >= 3 majeurs)  | Motif : ______
