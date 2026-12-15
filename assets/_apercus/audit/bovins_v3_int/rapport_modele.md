# Rapport d'audit : ferme_bovins_int_v3

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_int_v3.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 13 blobs de couleur animal, aire mediane 729 px. Suspects : [10, 40, 105, 121, 170]
  - [HYPOTHESE] blob 10 (793,289)-(1074,447) : FUSION? aire 7.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.31; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v3_blob010.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 40 (776,335)-(834,371) : FORME CREUSE/FUSIONNEE? solidite 0.62  -> crop `crops/ferme_bovins_int_v3_blob040.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 105 (912,414)-(959,451) : FORME CREUSE/FUSIONNEE? solidite 0.48  -> crop `crops/ferme_bovins_int_v3_blob105.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 121 (532,430)-(792,575) : FUSION? aire 5.5x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.59; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v3_blob121.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 170 (654,483)-(829,586) : FUSION? aire 3.3x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.45  -> crop `crops/ferme_bovins_int_v3_blob170.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 22 blocs ; mediane var. Laplacien 2123.7
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.085 ; horizontale 0.019 ; verticale 0.051
- [MESURE] bord alpha : ratio de bord adouci 2.338 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 46.2 % opaque | (71, 147, 583, 635) | [ ] | | |
| tuile_L1_C2 [MESURE] 62.4 % opaque | (385, 147, 897, 635) | [ ] | | |
| tuile_L1_C3 [MESURE] 55.7 % opaque | (698, 147, 1210, 635) | [ ] | | |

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
