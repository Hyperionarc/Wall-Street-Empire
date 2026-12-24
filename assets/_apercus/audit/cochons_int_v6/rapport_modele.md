# Rapport d'audit : ferme_cochons_int_v6

Image : `travail/v3/int_v6/ferme_cochons_int_v6.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 33 blobs de couleur animal, aire mediane 593 px. Suspects : [15, 16, 17, 18, 23, 27, 32, 34, 35, 41, 46, 50, 59, 65, 66, 75, 86]
  - [HYPOTHESE] blob 15 (155,251)-(211,314) : FUSION? aire 3.3x la mediane  -> crop `crops/ferme_cochons_int_v6_blob015.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 16 (507,257)-(555,281) : FORME CREUSE/FUSIONNEE? solidite 0.70  -> crop `crops/ferme_cochons_int_v6_blob016.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 17 (437,281)-(517,321) : FUSION? aire 2.1x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.61  -> crop `crops/ferme_cochons_int_v6_blob017.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 18 (91,286)-(153,317) : FORME CREUSE/FUSIONNEE? solidite 0.68  -> crop `crops/ferme_cochons_int_v6_blob018.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 23 (226,299)-(300,361) : FUSION? aire 2.6x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.58  -> crop `crops/ferme_cochons_int_v6_blob023.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 27 (568,314)-(618,392) : FUSION? aire 2.3x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.56  -> crop `crops/ferme_cochons_int_v6_blob027.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 32 (360,350)-(418,390) : FUSION? aire 1.9x la mediane  -> crop `crops/ferme_cochons_int_v6_blob032.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 34 (670,356)-(726,410) : FUSION? aire 2.2x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.61  -> crop `crops/ferme_cochons_int_v6_blob034.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 35 (267,370)-(358,411) : FUSION? aire 2.9x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.59  -> crop `crops/ferme_cochons_int_v6_blob035.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 41 (439,391)-(510,435) : FUSION? aire 2.1x la mediane  -> crop `crops/ferme_cochons_int_v6_blob041.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 46 (761,419)-(816,460) : FORME CREUSE/FUSIONNEE? solidite 0.65  -> crop `crops/ferme_cochons_int_v6_blob046.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 50 (715,428)-(787,486) : FUSION? aire 2.8x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.67  -> crop `crops/ferme_cochons_int_v6_blob050.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 59 (626,487)-(691,527) : FUSION? aire 2.0x la mediane  -> crop `crops/ferme_cochons_int_v6_blob059.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 65 (925,500)-(1012,559) : FUSION? aire 2.5x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.58  -> crop `crops/ferme_cochons_int_v6_blob065.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 66 (591,509)-(658,546) : FUSION? aire 2.1x la mediane  -> crop `crops/ferme_cochons_int_v6_blob066.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 75 (1089,555)-(1130,592) : FORME CREUSE/FUSIONNEE? solidite 0.64  -> crop `crops/ferme_cochons_int_v6_blob075.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 86 (1081,576)-(1168,637) : FUSION? aire 2.6x la mediane; FORME CREUSE/FUSIONNEE? solidite 0.53  -> crop `crops/ferme_cochons_int_v6_blob086.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 1 groupes
  - [HYPOTHESE] identique, 41 votes, A=[250, 394, 350, 437] B=[625, 582, 725, 625] -> `crops/ferme_cochons_int_v6_doublon01_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 0 blocs ; mediane var. Laplacien 1711.0
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.11 ; horizontale 0.018 ; verticale 0.03
- [MESURE] bord alpha : ratio de bord adouci 2.334 (ok)
- [HYPOTHESE] F+ palette : 2 familles de teinte saturees dans la meilleure fenetre (256, 192, 512, 448)
- [MESURE] F+5/F+8 sol : ecart-type luminance 22.47, salissure max 0.179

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
