# Rapport d'audit : ferme_cochons_ext_v3

Image : `tools/factory_ai/travail/v3/v3/ferme_cochons_ext_v3.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 11 blobs de couleur animal, aire mediane 391 px. Suspects : [22]
  - [HYPOTHESE] blob 22 (780,347)-(829,366) : FORME CREUSE/FUSIONNEE? solidite 0.69  -> crop `crops/ferme_cochons_ext_v3_blob022.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 11 groupes
  - [HYPOTHESE] identique, 592 votes, A=[401, 231, 770, 575] B=[473, 267, 842, 611] -> `crops/ferme_cochons_ext_v3_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 327 votes, A=[127, 217, 723, 556] B=[183, 245, 779, 584] -> `crops/ferme_cochons_ext_v3_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 192 votes, A=[428, 223, 481, 255] B=[836, 367, 889, 399] -> `crops/ferme_cochons_ext_v3_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 180 votes, A=[429, 223, 481, 254] B=[645, 375, 697, 406] -> `crops/ferme_cochons_ext_v3_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 174 votes, A=[429, 223, 481, 254] B=[617, 301, 669, 332] -> `crops/ferme_cochons_ext_v3_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 80 votes, A=[67, 221, 706, 464] B=[195, 285, 834, 528] -> `crops/ferme_cochons_ext_v3_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 59 votes, A=[466, 179, 486, 196] B=[648, 268, 668, 285] -> `crops/ferme_cochons_ext_v3_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 58 votes, A=[465, 179, 485, 196] B=[797, 397, 817, 414] -> `crops/ferme_cochons_ext_v3_doublon08_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 48 votes, A=[616, 299, 672, 332] B=[836, 365, 892, 398] -> `crops/ferme_cochons_ext_v3_doublon09_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 48 votes, A=[466, 181, 485, 196] B=[790, 439, 809, 454] -> `crops/ferme_cochons_ext_v3_doublon10_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 43 votes, A=[466, 181, 486, 196] B=[538, 257, 558, 272] -> `crops/ferme_cochons_ext_v3_doublon11_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 0 blocs ; mediane var. Laplacien 2394.0
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.102 ; horizontale 0.023 ; verticale 0.051
- [MESURE] bord alpha : ratio de bord adouci 0.601 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 54.2 % opaque | (32, 126, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 74.2 % opaque | (256, 126, 768, 617) | [ ] | | |
| tuile_L1_C3 [MESURE] 53.5 % opaque | (481, 126, 993, 617) | [ ] | | |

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
