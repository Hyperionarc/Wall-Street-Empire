# Rapport d'audit : ferme_bovins_ext_v3

Image : `assets/phase2_hd_cloud/pilote/ferme_bovins_ext_v3.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 4 blobs de couleur animal, aire mediane 359 px. Suspects : [19, 41, 48]
  - [HYPOTHESE] blob 19 (612,249)-(628,269) : JAMBON? rose lisse sans detail (texture 7.7 vs mediane 18.0); sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_ext_v3_blob019.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 41 (321,339)-(353,363) : FORME CREUSE/FUSIONNEE? solidite 0.60  -> crop `crops/ferme_bovins_ext_v3_blob041.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 48 (455,528)-(560,589) : FUSION? aire 8.4x la mediane; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_bovins_ext_v3_blob048.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 1 blocs ; mediane var. Laplacien 1961.2
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.07 ; horizontale 0.029 ; verticale 0.081
- [MESURE] bord alpha : ratio de bord adouci 0.431 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 57.8 % opaque | (32, 116, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 75.1 % opaque | (256, 116, 768, 617) | [ ] | | |
| tuile_L1_C3 [MESURE] 53.5 % opaque | (481, 116, 993, 617) | [ ] | | |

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
