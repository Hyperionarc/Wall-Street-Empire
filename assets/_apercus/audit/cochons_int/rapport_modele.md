# Rapport d'audit : ferme_cochons_int

Image : `assets/phase2_hd_cloud/pilote/ferme_cochons_int.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 33 blobs de couleur animal, aire mediane 702 px. Suspects : [2, 24, 25, 32, 33, 34, 45]
  - [HYPOTHESE] blob 2 (339,199)-(389,223) : JAMBON? rose lisse sans detail (texture 7.9 vs mediane 16.5); sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_int_blob002.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 24 (667,355)-(741,406) : FUSION? aire 1.9x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_int_blob024.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 25 (321,371)-(397,417) : FUSION? aire 2.3x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_int_blob025.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 32 (427,442)-(466,482) : FORME CREUSE/FUSIONNEE? solidite 0.70; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_int_blob032.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 33 (509,468)-(567,516) : FUSION? aire 1.7x la mediane  -> crop `crops/ferme_cochons_int_blob033.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 34 (886,472)-(965,520) : FORME CREUSE/FUSIONNEE? solidite 0.62  -> crop `crops/ferme_cochons_int_blob034.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 45 (646,550)-(694,604) : FUSION? aire 1.8x la mediane  -> crop `crops/ferme_cochons_int_blob045.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 8 blocs ; mediane var. Laplacien 537.3
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.157 ; horizontale 0.023 ; verticale 0.041
- [MESURE] bord alpha : ratio de bord adouci 2.344 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 63.6 % opaque | (37, 71, 549, 583) | [ ] | | |
| tuile_L1_C2 [MESURE] 67.3 % opaque | (384, 71, 896, 583) | [ ] | | |
| tuile_L1_C3 [MESURE] 37.1 % opaque | (731, 71, 1243, 583) | [ ] | | |
| tuile_L2_C1 [MESURE] 30.0 % opaque | (37, 288, 549, 800) | [ ] | | |
| tuile_L2_C2 [MESURE] 74.7 % opaque | (384, 288, 896, 800) | [ ] | | |
| tuile_L2_C3 [MESURE] 62.7 % opaque | (731, 288, 1243, 800) | [ ] | | |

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
