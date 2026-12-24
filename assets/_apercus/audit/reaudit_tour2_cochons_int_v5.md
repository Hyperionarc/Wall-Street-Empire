# Réaudit tour 2 — ferme_cochons_int_v5.png (commit 775c4cf)

Protocole : PROTOCOLE_AUDIT.md (forme + F+1..F+8). 6 tuiles à 100 % (x2), composite gris, détecteurs. Aucune correction, aucun push.
Preuves : `reaudit_tour2/cochons_int_v5/` (composite_gris.jpg, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : À CORRIGER (0 critique, 2 majeurs, mineurs) — très proche du livrable

## Diff vs v4 [MESURE]
brut 14,07 % ; seuil 12 : 11,02 % ; seuil 24 : 9,98 % ; seuil 48 : 8,09 % ; bbox (92,100)-(1206,715) ; alpha 0.

## Mes défauts précédents
| Défaut v4 | Statut v5 |
|---|---|
| Auges vides (F+5) | CORRIGÉ : auges garnies de pâtée brune dans les enclos |
| Aucun humain nourrissant/nettoyant | CORRIGÉ : ~7 humains actifs : lavage au tuyau avec enrouleur bleu (`defauts/ouvriers_x6.jpg`), nourrissage au seau, raclage d'un tas de fumier, 2 chariots d'aliment, 1 vétérinaire en blouse |
| Tous les enclos propres | CORRIGÉ : flaques, taches, enclos sales et propres, sol d'allée taché |
| Densité | 129 porcs / 12 enclos, correct ; groupes plausibles |

Plus : panneau de contrôle, extincteur, tuyauterie, siphon de sol, 2 palettes de sacs : bonne vie de détail. Palette sans arc-en-ciel (2 familles max).

## Défauts (classés)
**MAJEUR**
- M1 [OEIL] Dernier enclos à droite (~(960-1100, 520-620) composite ; `defauts/dernier_enclos_x5.jpg`) : 6 porcs sur un grand sol nu, SANS auge, SANS abreuvoir, SANS caillebotis : enclos sans ressources (F+5/F+7). Reco : auge + tétine d'eau + zone de couchage/paille, ou remplacer par un enclos "quarantaine/infirmerie" avec porc couché et ouvrier.
- M2 [OEIL] Vide d'avant-plan : environ 40 % du bas de l'image = dalle grise vide (2 palettes, 1 siphon, 2 seaux) ; 2 humains y marchent/stagnent sans tâche (vétérinaire debout les bras ballants, ouvrier marchant sans outil) : F+4 partiel et F+7. Reco : y placer l'activité (pesée des porcs, chargement, nettoyage au karcher, ouvrier avec planche de tri), ou recadrer.

**MINEUR**
- m1 Jet du tuyau (lavage) = trait blanc plat "peint", flaque lisse aplatie, pas de ruissellement (`ouvriers_x6.jpg`).
- m2 Porcs trop uniformes : même rose, mêmes poses répétées (doublons détectés : 2 groupes) ; quelques chevauchements de 2-3 porcs collés (`enclos_haut_x6.jpg`) sans fusion grave.
- m3 Têtes de porcs avec petits artefacts FLUX (yeux pixellisés) vues à 100 %.
- m4 Brouette de pâtée côté droit : contenu illisible ; caillebotis répétitif.

## Checklist F+
F+1 PASS ; F+2 PASS (pieds au sol + ombres sur les 7 humains) ; F+3 PASS ; F+4 PARTIEL (M2) ; F+5 PASS sauf dernier enclos (M1) ; F+6 sans objet ; F+7 PARTIEL (M2) ; F+8 PASS. Blobs 33 (12 suspects) : vérifiés = flaques/taches voulues, pas de fusion.

## Recommandation tour 3
M1 et M2 sont des ajouts locaux (pas de re-génération globale) : un tour suffit.
