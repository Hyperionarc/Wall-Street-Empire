# Rapport d'audit : ferme_cochons_ext_v9

Image : `travail/v3/v9/ferme_cochons_ext_v9.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 0 blobs de couleur animal, aire mediane 0 px. Suspects : aucun
- [MESURE] doublons de sprites : 11 groupes
  - [HYPOTHESE] identique, 257 votes, A=[401, 231, 762, 575] B=[473, 267, 834, 611] -> `crops/ferme_cochons_ext_v9_doublon01_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 243 votes, A=[127, 209, 726, 556] B=[183, 237, 782, 584] -> `crops/ferme_cochons_ext_v9_doublon02_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 192 votes, A=[429, 222, 477, 254] B=[837, 366, 885, 398] -> `crops/ferme_cochons_ext_v9_doublon03_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 177 votes, A=[429, 222, 477, 253] B=[645, 374, 693, 405] -> `crops/ferme_cochons_ext_v9_doublon04_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 98 votes, A=[67, 209, 713, 464] B=[195, 273, 841, 528] -> `crops/ferme_cochons_ext_v9_doublon05_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 75 votes, A=[429, 221, 476, 253] B=[617, 299, 664, 331] -> `crops/ferme_cochons_ext_v9_doublon06_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 62 votes, A=[466, 179, 485, 197] B=[648, 268, 667, 286] -> `crops/ferme_cochons_ext_v9_doublon07_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 60 votes, A=[466, 179, 485, 196] B=[790, 437, 809, 454] -> `crops/ferme_cochons_ext_v9_doublon08_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 55 votes, A=[466, 179, 486, 197] B=[538, 255, 558, 273] -> `crops/ferme_cochons_ext_v9_doublon09_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 52 votes, A=[466, 179, 486, 195] B=[598, 345, 618, 361] -> `crops/ferme_cochons_ext_v9_doublon10_identique.png` | [OEIL] confirme ? __
  - [HYPOTHESE] identique, 52 votes, A=[466, 179, 485, 197] B=[798, 397, 817, 415] -> `crops/ferme_cochons_ext_v9_doublon11_identique.png` | [OEIL] confirme ? __
- [MESURE] zones molles : 0 blocs ; mediane var. Laplacien 2888.6
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.082 ; horizontale 0.03 ; verticale 0.046
- [MESURE] bord alpha : ratio de bord adouci 0.549 (ok)
- [HYPOTHESE] F+ palette : 3 familles de teinte saturees dans la meilleure fenetre (256, 320, 512, 576)
- [MESURE] F+5/F+8 sol : ecart-type luminance 13.69, salissure max 0.241

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 53.7 % opaque | (32, 130, 544, 617) | [ ] | | |
| tuile_L1_C2 [MESURE] 74.0 % opaque | (256, 130, 768, 617) | [ ] | | |
| tuile_L1_C3 [MESURE] 53.2 % opaque | (481, 130, 993, 617) | [ ] | | |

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

**Coherence fonctionnelle et vie (F+1 a F+10)**
- [ ] F+1 aucun objet pose sur un toit sans raison (balles, bois, vehicule) : regarder chaque toit
- [ ] F+2 chaque humain/animal a les pieds sur un sol plan plausible avec ombre ; pas a cheval sur cloture/barriere/rail
- [ ] F+3 animaux repartis de facon plausible sur la surface utile (pas de grappes haut/bas, cotes vides, confetti uniforme sans lien avec auges/abris)
- [ ] F+4 fonction/pose : salle de traite = gobelets branches a chaque vache ; humains en action (pas de pose debout les bras ballants)
- [ ] F+5 elevage interieur : nourriture visible dans les auges, humain qui nourrit ET humain qui nettoie, enclos propres ET sales
- [ ] F+6 chaque vehicule correspond a sa fonction (camion-silo pneumatique pour l'aliment, citerne inox pour le lait, bétaillère au quai)
- [ ] F+7 densite d'animaux par enclos/zone realiste (pas 1-2 porcs dans un enclos de 12 m2)
- [ ] F+8 niveau AAA : traces, salissures, reflets, desordre controle ; scene ni sterile ni symetrique
- [ ] F+9 circulation : tracer les fleches de flux ; chaque animal a un chemin credible vers ses zones ; aucun animal dos a un mur plein sans pouvoir sortir en reculant ; aucune impasse ; couloir de liaison etable -> aire d'attente -> carrousel -> retour ; porcs : portillons/couloirs/quai ; poulets : trappes vers le parcours
- [ ] F+10 proportions interieur/exterieur : meme echelle dedans/dehors ; mesurer vache/camion/humain/largeur batiment en metres (--echelle) ; interieur plus petit que l'exterieur = defaut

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
