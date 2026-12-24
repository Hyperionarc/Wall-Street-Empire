# Rapport d'audit : ferme_poulets_ext_v7

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v7.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] doublons de sprites : 8 groupes
  - [HYPOTHESE] identique, 1456 votes, A=[636, 1025, 810, 1100] B=[860, 1137, 1034, 1212] -> `crops/ferme_poulets_ext_v7_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 233 votes, A=[1042, 380, 1073, 408] B=[1138, 685, 1169, 713] -> `crops/ferme_poulets_ext_v7_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 232 votes, A=[1040, 382, 1071, 408] B=[888, 386, 919, 412] -> `crops/ferme_poulets_ext_v7_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 224 votes, A=[1040, 380, 1071, 408] B=[1056, 532, 1087, 560] -> `crops/ferme_poulets_ext_v7_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 218 votes, A=[1042, 382, 1073, 406] B=[1602, 775, 1633, 799] -> `crops/ferme_poulets_ext_v7_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 206 votes, A=[1042, 382, 1071, 406] B=[1490, 671, 1519, 695] -> `crops/ferme_poulets_ext_v7_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 195 votes, A=[1040, 382, 1071, 406] B=[1360, 510, 1391, 534] -> `crops/ferme_poulets_ext_v7_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 70 votes, A=[1369, 617, 1389, 636] B=[1551, 813, 1571, 832] -> `crops/ferme_poulets_ext_v7_doublon08_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 13 blocs ; mediane var. Laplacien 568.5
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.082 ; horizontale 0.021 ; verticale 0.041
- [MESURE] bord alpha : ratio de bord adouci 3.532 (ok)
- [HYPOTHESE] F+ palette : 4 familles de teinte saturees dans la meilleure fenetre (832, 192, 1088, 448)
- [MESURE] F+5/F+8 sol : ecart-type luminance 26.6, salissure max 0.203

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 53.5 % opaque | (63, 257, 863, 1057) | [ ] | | |
| tuile_L1_C2 [MESURE] 87.8 % opaque | (625, 257, 1425, 1057) | [ ] | | |
| tuile_L1_C3 [MESURE] 51.4 % opaque | (1187, 257, 1987, 1057) | [ ] | | |
| tuile_L2_C1 [MESURE] 53.5 % opaque | (63, 435, 863, 1235) | [ ] | | |
| tuile_L2_C2 [MESURE] 87.4 % opaque | (625, 435, 1425, 1235) | [ ] | | |
| tuile_L2_C3 [MESURE] 51.2 % opaque | (1187, 435, 1987, 1235) | [ ] | | |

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

**Coherence fonctionnelle et vie (F+1 a F+8)**
- [ ] F+1 aucun objet pose sur un toit sans raison (balles, bois, vehicule) : regarder chaque toit
- [ ] F+2 chaque humain/animal a les pieds sur un sol plan plausible avec ombre ; pas a cheval sur cloture/barriere/rail
- [ ] F+3 animaux repartis de facon plausible sur la surface utile (pas de grappes haut/bas, cotes vides, confetti uniforme sans lien avec auges/abris)
- [ ] F+4 fonction/pose : salle de traite = gobelets branches a chaque vache ; humains en action (pas de pose debout les bras ballants)
- [ ] F+5 elevage interieur : nourriture visible dans les auges, humain qui nourrit ET humain qui nettoie, enclos propres ET sales
- [ ] F+6 chaque vehicule correspond a sa fonction (camion-silo pneumatique pour l'aliment, citerne inox pour le lait, bétaillère au quai)
- [ ] F+7 densite d'animaux par enclos/zone realiste (pas 1-2 porcs dans un enclos de 12 m2)
- [ ] F+8 niveau AAA : traces, salissures, reflets, desordre controle ; scene ni sterile ni symetrique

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
