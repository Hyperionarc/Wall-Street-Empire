# Rapport d'audit : ferme_bovins_int_v13

Image : `/home/user/U2/assets/phase2_hd_cloud/pilote/ferme_bovins_int_v13.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] 0 blobs de couleur animal, aire mediane 0 px. Suspects : aucun
- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 42 blocs ; mediane var. Laplacien 1490.8
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.094 ; horizontale 0.019 ; verticale 0.08
- [MESURE] bord alpha : ratio de bord adouci 1.204 (ok)
- [HYPOTHESE] F+ palette : 5 familles de teinte saturees dans la meilleure fenetre (768, 256, 1024, 512) -> ALERTE ARC-EN-CIEL
  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (621,355)-(686,406), anneau gris 0.54 | [OEIL] confirme ? __
  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (965,452)-(1045,506), anneau gris 0.7 | [OEIL] confirme ? __
  - [HYPOTHESE] F+1 gros objet chaud entoure de gris (toit/gravier) (710,573)-(817,662), anneau gris 0.79 | [OEIL] confirme ? __
- [MESURE] F+5/F+8 sol : ecart-type luminance 15.64, salissure max 0.275

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 43.3 % opaque | (37, 42, 549, 554) | [ ] | | |
| tuile_L1_C2 [MESURE] 60.3 % opaque | (323, 42, 835, 554) | [ ] | | |
| tuile_L1_C3 [MESURE] 80.3 % opaque | (609, 42, 1121, 554) | [ ] | | |
| tuile_L1_C4 [MESURE] 65.7 % opaque | (895, 42, 1407, 554) | [ ] | | |
| tuile_L2_C1 [MESURE] 47.2 % opaque | (37, 208, 549, 720) | [ ] | | |
| tuile_L2_C2 [MESURE] 77.5 % opaque | (323, 208, 835, 720) | [ ] | | |
| tuile_L2_C3 [MESURE] 79.5 % opaque | (609, 208, 1121, 720) | [ ] | | |
| tuile_L2_C4 [MESURE] 49.7 % opaque | (895, 208, 1407, 720) | [ ] | | |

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
