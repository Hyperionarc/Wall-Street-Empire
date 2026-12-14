# Rapport d'audit : ferme_bovins_int

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_int.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 28 blobs de couleur animal, aire mediane 559 px. Suspects : [2, 22, 23, 38, 43, 67, 76, 96, 103, 106, 113]
  - [HYPOTHESE] blob 2 (473,133)-(498,181) : FORME CREUSE/FUSIONNEE? solidite 0.65; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob002.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 22 (703,225)-(881,313) : FUSION? aire 2.2x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob022.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 23 (46,240)-(123,327) : FUSION? aire 7.2x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob023.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 38 (798,290)-(858,337) : FUSION? aire 2.3x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob038.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 43 (716,313)-(772,369) : FUSION? aire 3.0x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob043.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 67 (603,396)-(642,442) : FORME CREUSE/FUSIONNEE? solidite 0.63; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob067.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 76 (1031,414)-(1076,466) : FUSION? aire 2.7x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob076.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 96 (1016,462)-(1035,513) : FORME CREUSE/FUSIONNEE? solidite 0.69; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob096.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 103 (735,484)-(765,515) : FORME CREUSE/FUSIONNEE? solidite 0.67; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob103.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 106 (779,490)-(860,620) : FUSION? aire 7.3x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.59; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob106.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 113 (709,505)-(764,570) : FUSION? aire 3.0x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_blob113.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 10 blocs ; mediane var. Laplacien 1525.1
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.095 ; horizontale 0.016 ; verticale 0.045
- [MESURE] bord alpha : ratio de bord adouci 2.383 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 54.5 % opaque | (37, 72, 549, 584) | [ ] | | |
| tuile_L1_C2 [MESURE] 69.3 % opaque | (331, 72, 843, 584) | [ ] | | |
| tuile_L1_C3 [MESURE] 49.9 % opaque | (626, 72, 1138, 584) | [ ] | | |
| tuile_L2_C1 [MESURE] 39.4 % opaque | (37, 196, 549, 708) | [ ] | | |
| tuile_L2_C2 [MESURE] 65.5 % opaque | (331, 196, 843, 708) | [ ] | | |
| tuile_L2_C3 [MESURE] 66.4 % opaque | (626, 196, 1138, 708) | [ ] | | |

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
