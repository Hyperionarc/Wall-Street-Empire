# Rapport d'audit : ferme_poulets_int_v2

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_int_v2.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] doublons de sprites : 12 groupes
  - [HYPOTHESE] identique, 3667 votes, A=[525, 325, 1919, 1043] B=[367, 404, 1761, 1122] -> `crops/ferme_poulets_int_v2_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 2951 votes, A=[518, 162, 1392, 621] B=[1364, 585, 2238, 1044] -> `crops/ferme_poulets_int_v2_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 1932 votes, A=[636, 162, 723, 246] B=[2328, 1008, 2415, 1092] -> `crops/ferme_poulets_int_v2_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 1907 votes, A=[585, 164, 2243, 1160] B=[773, 258, 2431, 1254] -> `crops/ferme_poulets_int_v2_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 1131 votes, A=[575, 265, 1565, 766] B=[1515, 735, 2505, 1236] -> `crops/ferme_poulets_int_v2_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 793 votes, A=[156, 173, 1856, 817] B=[532, 361, 2232, 1005] -> `crops/ferme_poulets_int_v2_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 789 votes, A=[628, 201, 2457, 1322] B=[666, 220, 2495, 1341] -> `crops/ferme_poulets_int_v2_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 713 votes, A=[496, 83, 561, 121] B=[308, 98, 373, 136] -> `crops/ferme_poulets_int_v2_doublon08_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 704 votes, A=[236, 265, 1942, 1070] B=[48, 359, 1754, 1164] -> `crops/ferme_poulets_int_v2_doublon09_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 628 votes, A=[440, 87, 504, 125] B=[365, 93, 429, 131] -> `crops/ferme_poulets_int_v2_doublon10_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 586 votes, A=[445, 82, 564, 124] B=[420, 84, 539, 126] -> `crops/ferme_poulets_int_v2_doublon11_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 569 votes, A=[262, 277, 2262, 1411] B=[224, 296, 2224, 1430] -> `crops/ferme_poulets_int_v2_doublon12_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 18 blocs ; mediane var. Laplacien 1045.5
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.086 ; horizontale 0.014 ; verticale 0.077
- [MESURE] bord alpha : ratio de bord adouci 1.1 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 62.2 % opaque | (39, 91, 1063, 1115) | [ ] | | |
| tuile_L1_C2 [MESURE] 68.3 % opaque | (529, 91, 1553, 1115) | [ ] | | |
| tuile_L1_C3 [MESURE] 52.6 % opaque | (1019, 91, 2043, 1115) | [ ] | | |
| tuile_L1_C4 [MESURE] 28.9 % opaque | (1509, 91, 2533, 1115) | [ ] | | |
| tuile_L2_C1 [MESURE] 56.1 % opaque | (39, 236, 1063, 1260) | [ ] | | |
| tuile_L2_C2 [MESURE] 69.7 % opaque | (529, 236, 1553, 1260) | [ ] | | |
| tuile_L2_C3 [MESURE] 63.3 % opaque | (1019, 236, 2043, 1260) | [ ] | | |
| tuile_L2_C4 [MESURE] 42.9 % opaque | (1509, 236, 2533, 1260) | [ ] | | |
| tuile_L3_C1 [MESURE] 43.7 % opaque | (39, 381, 1063, 1405) | [ ] | | |
| tuile_L3_C2 [MESURE] 63.6 % opaque | (529, 381, 1553, 1405) | [ ] | | |
| tuile_L3_C3 [MESURE] 69.6 % opaque | (1019, 381, 2043, 1405) | [ ] | | |
| tuile_L3_C4 [MESURE] 54.7 % opaque | (1509, 381, 2533, 1405) | [ ] | | |
| tuile_L4_C1 [MESURE] 29.5 % opaque | (39, 526, 1063, 1550) | [ ] | | |
| tuile_L4_C2 [MESURE] 53.1 % opaque | (529, 526, 1553, 1550) | [ ] | | |
| tuile_L4_C3 [MESURE] 68.5 % opaque | (1019, 526, 2043, 1550) | [ ] | | |
| tuile_L4_C4 [MESURE] 58.7 % opaque | (1509, 526, 2533, 1550) | [ ] | | |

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
