# Rapport d'audit : ferme_cochons_int_v7

Image : `travail/v3/int_v7/ferme_cochons_int_v7.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 44 blobs de couleur animal, aire mediane 340 px. Suspects : [3, 5, 14, 32, 33, 34, 38, 42, 47, 61, 65, 71, 88, 96]
  - [HYPOTHESE] blob 3 (251,192)-(290,222) : FORME CREUSE/FUSIONNEE? solidite 0.67; sans tache sombre interne (oeil/oreille/narine absents ?)  -> crop `crops/ferme_cochons_int_v7_blob003.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 5 (303,196)-(352,216) : FORME CREUSE/FUSIONNEE? solidite 0.69  -> crop `crops/ferme_cochons_int_v7_blob005.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 14 (112,276)-(193,323) : FUSION? aire 3.8x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.59  -> crop `crops/ferme_cochons_int_v7_blob014.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 32 (570,337)-(642,393) : FUSION? aire 4.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.56  -> crop `crops/ferme_cochons_int_v7_blob032.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 33 (216,338)-(285,371) : FUSION? aire 3.4x la mediane  -> crop `crops/ferme_cochons_int_v7_blob033.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 34 (343,345)-(421,387) : FUSION? aire 3.3x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.62  -> crop `crops/ferme_cochons_int_v7_blob034.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 38 (269,377)-(361,422) : FUSION? aire 4.6x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.57  -> crop `crops/ferme_cochons_int_v7_blob038.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 42 (665,388)-(734,429) : FUSION? aire 3.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.58  -> crop `crops/ferme_cochons_int_v7_blob042.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 47 (402,425)-(441,465) : FUSION? aire 2.1x la mediane  -> crop `crops/ferme_cochons_int_v7_blob047.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 61 (885,471)-(949,500) : FUSION? aire 2.4x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.60  -> crop `crops/ferme_cochons_int_v7_blob061.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 65 (811,484)-(868,509) : FUSION? aire 2.3x la mediane  -> crop `crops/ferme_cochons_int_v7_blob065.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 71 (566,504)-(619,567) : FUSION? aire 3.0x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.60  -> crop `crops/ferme_cochons_int_v7_blob071.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 88 (1080,557)-(1127,616) : FUSION? aire 4.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.68  -> crop `crops/ferme_cochons_int_v7_blob088.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 96 (874,636)-(941,661) : FUSION? aire 2.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.59  -> crop `crops/ferme_cochons_int_v7_blob096.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 1 groupes
  - [HYPOTHESE] identique, 41 votes, A=[250, 394, 350, 437] B=[625, 582, 725, 625] -> `crops/ferme_cochons_int_v7_doublon01_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 3 blocs ; mediane var. Laplacien 1694.4
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.11 ; horizontale 0.018 ; verticale 0.031
- [MESURE] bord alpha : ratio de bord adouci 2.334 (ok)
- [HYPOTHESE] F+ palette : 2 familles de teinte saturees dans la meilleure fenetre (128, 192, 384, 448)
- [MESURE] F+5/F+8 sol : ecart-type luminance 20.93, salissure max 0.187

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 59.7 % opaque | (39, 72, 551, 584) | [ ] | | |
| tuile_L1_C2 [MESURE] 67.3 % opaque | (386, 72, 898, 584) | [ ] | | |
| tuile_L1_C3 [MESURE] 37.0 % opaque | (733, 72, 1245, 584) | [ ] | | |
| tuile_L2_C1 [MESURE] 37.0 % opaque | (39, 253, 551, 765) | [ ] | | |
| tuile_L2_C2 [MESURE] 67.3 % opaque | (386, 253, 898, 765) | [ ] | | |
| tuile_L2_C3 [MESURE] 59.3 % opaque | (733, 253, 1245, 765) | [ ] | | |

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
