# Rapport d'audit : ferme_cochons_int_v2

Image : `assets/phase2_hd_cloud/pilote/ferme_cochons_int_v2.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 14 blobs de couleur animal, aire mediane 537 px. Suspects : aucun
- [MESURE] doublons de sprites : 4 groupes
  - [HYPOTHESE] identique, 4137 votes, A=[61, 293, 350, 442] B=[342, 434, 631, 583] -> `crops/ferme_cochons_int_v2_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 75 votes, A=[448, 291, 473, 313] B=[643, 388, 668, 410] -> `crops/ferme_cochons_int_v2_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 67 votes, A=[447, 292, 473, 313] B=[720, 434, 746, 455] -> `crops/ferme_cochons_int_v2_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 54 votes, A=[564, 357, 588, 378] B=[848, 494, 872, 515] -> `crops/ferme_cochons_int_v2_doublon04_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 5 blocs ; mediane var. Laplacien 1095.2
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.149 ; horizontale 0.011 ; verticale 0.029
- [MESURE] bord alpha : ratio de bord adouci 2.334 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 59.7 % opaque | (39, 72, 551, 584) | [ ] | | |
| tuile_L1_C2 [MESURE] 67.3 % opaque | (386, 72, 898, 584) | [ ] | | |
| tuile_L1_C3 [MESURE] 37.0 % opaque | (733, 72, 1245, 584) | [ ] | | |
| tuile_L2_C1 [MESURE] 53.4 % opaque | (39, 162, 551, 674) | [ ] | | |
| tuile_L2_C2 [MESURE] 73.4 % opaque | (386, 162, 898, 674) | [ ] | | |
| tuile_L2_C3 [MESURE] 53.0 % opaque | (733, 162, 1245, 674) | [ ] | | |
| tuile_L3_C1 [MESURE] 37.0 % opaque | (39, 253, 551, 765) | [ ] | | |
| tuile_L3_C2 [MESURE] 67.3 % opaque | (386, 253, 898, 765) | [ ] | | |
| tuile_L3_C3 [MESURE] 59.3 % opaque | (733, 253, 1245, 765) | [ ] | | |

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
