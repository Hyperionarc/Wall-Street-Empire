# Rapport d'audit : ferme_cochons_int_v10

Image : `travail/v3/int_v10/ferme_cochons_int_v10.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 5 blobs de couleur animal, aire mediane 482 px. Suspects : [28, 59, 69]
  - [HYPOTHESE] blob 28 (576,355)-(612,384) : FORME CREUSE/FUSIONNEE? solidite 0.66  -> crop `crops/ferme_cochons_int_v10_blob028.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 59 (746,452)-(790,474) : FORME CREUSE/FUSIONNEE? solidite 0.64  -> crop `crops/ferme_cochons_int_v10_blob059.png`  | [OEIL] confirme ? __
  - [HYPOTHESE] blob 69 (632,489)-(681,517) : FORME CREUSE/FUSIONNEE? solidite 0.59  -> crop `crops/ferme_cochons_int_v10_blob069.png`  | [OEIL] confirme ? __
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 2 blocs ; mediane var. Laplacien 3686.2
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.101 ; horizontale 0.018 ; verticale 0.075
- [MESURE] bord alpha : ratio de bord adouci 2.329 (ok)
- [HYPOTHESE] F+ palette : 2 familles de teinte saturees dans la meilleure fenetre (128, 64, 384, 320)
  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (427,490)-(584,583), anneau gris 0.27 | [OEIL] confirme ? __
  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (635,593)-(718,648), anneau gris 0.39 | [OEIL] confirme ? __
- [MESURE] F+5/F+8 sol : ecart-type luminance 36.78, salissure max 0.248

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
