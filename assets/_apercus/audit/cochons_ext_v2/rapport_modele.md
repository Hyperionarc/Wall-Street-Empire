# Rapport d'audit : ferme_cochons_ext_v2

Image : `assets/phase2_hd_cloud/pilote/ferme_cochons_ext_v2.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 9 blobs de couleur animal, aire mediane 374 px. Suspects : [11]
  - [HYPOTHESE] blob 11 (569,226)-(649,268) : FUSION? aire 3.2x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.56  -> crop `crops/ferme_cochons_ext_v2_blob011.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 2 groupes
  - [HYPOTHESE] identique, 259 votes, A=[489, 184, 544, 217] B=[601, 204, 656, 237] -> `crops/ferme_cochons_ext_v2_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 249 votes, A=[488, 185, 543, 218] B=[652, 275, 707, 308] -> `crops/ferme_cochons_ext_v2_doublon02_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 0 blocs ; mediane var. Laplacien 1998.5
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.118 ; horizontale 0.029 ; verticale 0.037
- [MESURE] bord alpha : ratio de bord adouci 0.958 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 53.7 % opaque | (32, 134, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 74.9 % opaque | (256, 134, 768, 617) | [ ] | | |
| tuile_L1_C3 [MESURE] 53.8 % opaque | (481, 134, 993, 617) | [ ] | | |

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
