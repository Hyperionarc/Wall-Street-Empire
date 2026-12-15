# Rapport d'audit : ferme_bovins_int_v5

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_int_v5.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 16 blobs de couleur animal, aire mediane 496 px. Suspects : [14, 15, 33, 74, 76, 95, 103, 158, 183, 187]
  - [HYPOTHESE] blob 14 (792,289)-(1074,447) : FUSION? aire 8.0x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.62; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob014.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 15 (857,294)-(909,332) : FORME CREUSE/FUSIONNEE? solidite 0.60; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob015.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 33 (1075,333)-(1125,365) : FORME CREUSE/FUSIONNEE? solidite 0.62; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob033.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 74 (955,387)-(1008,427) : FORME CREUSE/FUSIONNEE? solidite 0.51; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob074.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 76 (675,390)-(723,423) : FORME CREUSE/FUSIONNEE? solidite 0.60; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob076.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 95 (883,421)-(949,464) : FORME CREUSE/FUSIONNEE? solidite 0.57; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob095.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 103 (532,431)-(791,575) : FUSION? aire 8.2x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.60  -> crop `crops/ferme_bovins_int_v5_blob103.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 158 (702,502)-(789,552) : FUSION? aire 2.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.48; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob158.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 183 (636,560)-(676,591) : FORME CREUSE/FUSIONNEE? solidite 0.52; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v5_blob183.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 187 (604,565)-(640,601) : FORME CREUSE/FUSIONNEE? solidite 0.64  -> crop `crops/ferme_bovins_int_v5_blob187.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 4 groupes
  - [HYPOTHESE] identique, 57 votes, A=[365, 398, 381, 429] B=[389, 398, 405, 429] -> `crops/ferme_bovins_int_v5_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 46 votes, A=[345, 393, 357, 427] B=[413, 393, 425, 427] -> `crops/ferme_bovins_int_v5_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] miroir, 45 votes, A=[365, 400, 380, 433] B=[412, 397, 427, 430] -> `crops/ferme_bovins_int_v5_doublon03_miroir.png` | [OEIL] confirme ? __
  - [HYPOTHESE] miroir, 45 votes, A=[343, 397, 357, 426] B=[391, 400, 405, 429] -> `crops/ferme_bovins_int_v5_doublon04_miroir.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 27 blocs ; mediane var. Laplacien 1762.2
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.087 ; horizontale 0.018 ; verticale 0.07
- [MESURE] bord alpha : ratio de bord adouci 2.334 (ok)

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
