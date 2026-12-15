# Rapport d'audit : ferme_bovins_int_v4

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_int_v4.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 14 blobs de couleur animal, aire mediane 449 px. Suspects : [11, 35, 72, 98, 107, 130, 147, 166, 194, 198]
  - [HYPOTHESE] blob 11 (792,289)-(1074,447) : FUSION? aire 8.9x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.62; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob011.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 35 (1075,333)-(1125,365) : FORME CREUSE/FUSIONNEE? solidite 0.62; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob035.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 72 (955,387)-(1008,427) : FORME CREUSE/FUSIONNEE? solidite 0.51; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob072.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 98 (883,421)-(949,464) : FUSION? aire 1.7x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.57; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob098.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 107 (532,431)-(791,575) : FUSION? aire 9.0x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.60  -> crop `crops/ferme_bovins_int_v4_blob107.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 130 (831,455)-(867,492) : FORME CREUSE/FUSIONNEE? solidite 0.51  -> crop `crops/ferme_bovins_int_v4_blob130.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 147 (794,481)-(831,509) : FORME CREUSE/FUSIONNEE? solidite 0.58  -> crop `crops/ferme_bovins_int_v4_blob147.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 166 (702,502)-(789,552) : FUSION? aire 2.4x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.48; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob166.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 194 (636,560)-(676,591) : FORME CREUSE/FUSIONNEE? solidite 0.52; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_int_v4_blob194.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 198 (604,565)-(640,601) : FORME CREUSE/FUSIONNEE? solidite 0.64  -> crop `crops/ferme_bovins_int_v4_blob198.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 20 blocs ; mediane var. Laplacien 1706.8
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.089 ; horizontale 0.019 ; verticale 0.055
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
