# Rapport d'audit : ferme_bovins_ext_v2

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_ext_v2.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 9 blobs de couleur animal, aire mediane 620 px. Suspects : [9, 52, 68]
  - [HYPOTHESE] blob 9 (372,216)-(471,238) : FORME CREUSE/FUSIONNEE? solidite 0.55; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_ext_v2_blob009.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 52 (253,350)-(434,454) : FUSION? aire 7.6x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.64  -> crop `crops/ferme_bovins_ext_v2_blob052.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 68 (430,376)-(533,468) : FUSION? aire 3.4x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.55; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_ext_v2_blob068.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 1 blocs ; mediane var. Laplacien 3011.6
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.095 ; horizontale 0.032 ; verticale 0.039
- [MESURE] bord alpha : ratio de bord adouci 0.841 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 55.2 % opaque | (32, 136, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 74.4 % opaque | (256, 136, 768, 617) | [ ] | | |
| tuile_L1_C3 [MESURE] 53.1 % opaque | (481, 136, 993, 617) | [ ] | | |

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
