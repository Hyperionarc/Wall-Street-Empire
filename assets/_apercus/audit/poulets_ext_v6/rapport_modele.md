# Rapport d'audit : ferme_poulets_ext_v6

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v6.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] doublons de sprites : 11 groupes
  - [HYPOTHESE] identique, 1275 votes, A=[636, 1025, 800, 1099] B=[860, 1137, 1024, 1211] -> `crops/ferme_poulets_ext_v6_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 273 votes, A=[1255, 406, 1297, 440] B=[1533, 800, 1575, 834] -> `crops/ferme_poulets_ext_v6_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 233 votes, A=[1042, 380, 1073, 408] B=[1138, 685, 1169, 713] -> `crops/ferme_poulets_ext_v6_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 232 votes, A=[1040, 382, 1071, 408] B=[888, 386, 919, 412] -> `crops/ferme_poulets_ext_v6_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 224 votes, A=[1040, 380, 1071, 408] B=[1056, 532, 1087, 560] -> `crops/ferme_poulets_ext_v6_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 218 votes, A=[1042, 382, 1073, 406] B=[1602, 775, 1633, 799] -> `crops/ferme_poulets_ext_v6_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 207 votes, A=[1268, 413, 1304, 440] B=[1364, 611, 1400, 638] -> `crops/ferme_poulets_ext_v6_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 206 votes, A=[1042, 382, 1071, 406] B=[1490, 671, 1519, 695] -> `crops/ferme_poulets_ext_v6_doublon08_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 195 votes, A=[1040, 382, 1071, 406] B=[1360, 510, 1391, 534] -> `crops/ferme_poulets_ext_v6_doublon09_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 188 votes, A=[1362, 614, 1393, 647] B=[1544, 810, 1575, 843] -> `crops/ferme_poulets_ext_v6_doublon10_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 72 votes, A=[1368, 486, 1406, 506] B=[1294, 584, 1332, 604] -> `crops/ferme_poulets_ext_v6_doublon11_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 26 blocs ; mediane var. Laplacien 715.6
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.081 ; horizontale 0.021 ; verticale 0.039
- [MESURE] bord alpha : ratio de bord adouci 3.532 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 53.2 % opaque | (63, 257, 831, 1025) | [ ] | | |
| tuile_L1_C2 [MESURE] 84.7 % opaque | (448, 257, 1216, 1025) | [ ] | | |
| tuile_L1_C3 [MESURE] 84.0 % opaque | (834, 257, 1602, 1025) | [ ] | | |
| tuile_L1_C4 [MESURE] 50.9 % opaque | (1219, 257, 1987, 1025) | [ ] | | |
| tuile_L2_C1 [MESURE] 53.0 % opaque | (63, 467, 831, 1235) | [ ] | | |
| tuile_L2_C2 [MESURE] 84.4 % opaque | (448, 467, 1216, 1235) | [ ] | | |
| tuile_L2_C3 [MESURE] 83.6 % opaque | (834, 467, 1602, 1235) | [ ] | | |
| tuile_L2_C4 [MESURE] 50.6 % opaque | (1219, 467, 1987, 1235) | [ ] | | |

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
