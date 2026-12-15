# Rapport d'audit : ferme_poulets_int_v5

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_int_v5.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 27 blocs ; mediane var. Laplacien 3158.1
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.083 ; horizontale 0.01 ; verticale 0.058
- [MESURE] bord alpha : ratio de bord adouci 1.1 (ok)

## 2. Lecture tuile par tuile (obligatoire : un Read par tuile)

| Tuile | box (x0,y0,x1,y1) | Lue ? | Defauts vus [OEIL] (coordonnees tuile + gravite C/M/m) | Origine (FLUX peinture / sprite compose / autre) |
|---|---|---|---|---|
| tuile_L1_C1 [MESURE] 74.9 % opaque | (39, 91, 839, 891) | [ ] | | |
| tuile_L1_C2 [MESURE] 72.4 % opaque | (604, 91, 1404, 891) | [ ] | | |
| tuile_L1_C3 [MESURE] 37.4 % opaque | (1168, 91, 1968, 891) | [ ] | | |
| tuile_L1_C4 [MESURE] 7.3 % opaque | (1733, 91, 2533, 891) | [ ] | | |
| tuile_L2_C1 [MESURE] 7.7 % opaque | (39, 750, 839, 1550) | [ ] | | |
| tuile_L2_C2 [MESURE] 38.1 % opaque | (604, 750, 1404, 1550) | [ ] | | |
| tuile_L2_C3 [MESURE] 73.0 % opaque | (1168, 750, 1968, 1550) | [ ] | | |
| tuile_L2_C4 [MESURE] 69.3 % opaque | (1733, 750, 2533, 1550) | [ ] | | |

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
