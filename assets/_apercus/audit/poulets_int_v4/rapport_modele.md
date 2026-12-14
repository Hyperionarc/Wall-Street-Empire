# Rapport d'audit : ferme_poulets_int_v4

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_int_v4.png`  |  auditeur : ______  |  date : ______

Etiquettes : [MESURE] chiffre du script, [HYPOTHESE] alerte a confirmer, [OEIL] jugement apres lecture.

## 1. Detecteurs automatiques (a recopier / confirmer)

- [MESURE] doublons de sprites : 0 groupes
- [MESURE] zones molles : 25 blocs ; mediane var. Laplacien 3041.1
- [MESURE] energie de contours sur pente 2:1 (+-26.57 deg) : 0.082 ; horizontale 0.01 ; verticale 0.059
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
