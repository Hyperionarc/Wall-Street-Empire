# Réaudit tour 2 — ferme_bovins_ext_v5.png (commit 17e1623)

Protocole : PROTOCOLE_AUDIT.md (forme §3 + F+1..F+8 §7). Tuiles à 100 % (x2), composite gris 226, détecteurs, inventaire humains/objets/animaux. Aucune correction faite, aucun push.
Dossier de preuves : `reaudit_tour2/bovins_ext_v5/` (composite_gris.jpg, detecteurs.json, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : À CORRIGER (0 critique, 2 majeurs, mineurs)

## Diff vs v4 [MESURE] (pixels RGBA, somme des écarts)
brut 9,47 % ; seuil 12 : 5,30 % ; seuil 24 : 4,93 % ; seuil 48 : 4,36 % ; bbox (235,130)-(930,435) ; alpha 423 px. Le % annoncé par le producteur correspond au seuil 24-48. Changement réel mais localisé (zone silo/balles/parc gauche + 3 ouvriers).

## Mes défauts précédents
| Défaut v4 | Statut v5 |
|---|---|
| Balles rondes sur le toit (F+1) | CORRIGÉ : plus rien sur le toit (d_objets_sur_toit : 2 candidats = les balles, voir N1) |
| Ouvrier en sustentation sur la barrière (F+2) | CORRIGÉ (`defauts/ouvrier_pature_x8.jpg` : pieds au sol, ombre) |
| Humains sans action (F+4) | CORRIGÉ : 3 ouvriers actifs (brouette de foin, tuyau au camion-citerne, marche dans le pâturage) |
| Auges illisibles | CORRIGÉ : 2 auges lisibles + râteliers ronds |
| Vaches concentrées / répartition | AMÉLIORÉ : ~40 vaches sur toute la surface ; reste dense en haut-gauche, clairsemé en bas-droite (mineur) |

## Défauts restants / nouveaux (classés)
**MAJEUR**
- N1 [OEIL] Pile d'environ 15 balles rondes en (265-325, 245-300) : posée sur une étagère maintenue par deux fines perches (échasses), à cheval sur le mur du silo d'ensilage et recouvrant le premier couloir bâché. Rendu "bûches de bois" plus que foin. Objet non supporté / collage visible (F+1/F+2 de fait). Crop `defauts/balles_pile_x6.jpg`. Reco : poser les balles au sol sur dalle béton en pyramide 3-2-1, ombre portée, texture paille (anneaux dorés), dégager le couloir bâché.
- N2 [MESURE+OEIL] Échelle humaine : ouvrier ≈ 40 px de haut, cabine camion ≈ 27 px, porte ≈ 40 px, vache ≈ 17x18 px (hauteur vache ≈ moitié de l'ouvrier). Les ouvriers sont ≈ 1,8x trop grands vs véhicules/bâtiments/vaches. Cohérent à l'intérieur mais pas dehors : échelle hétérogène entre scènes (cochons ext : ouvrier ≈ cabine x0,5 = correct). Reco : régénérer ou réduire les 3 sprites à ≈ 0,55 x cabine camion (≈ 22 px) et renormer les vaches.

**MINEUR**
- N3 Ouvrier du pâturage chevauche une vache (corps de la vache passe derrière son torse, main sur le flanc) : empilement sprite brouillon (`ouvrier_pature_x8.jpg`).
- N4 Tuyau du camion-citerne : l'ouvrier tient un flexible noir qui traîne au sol, non raccordé à un orifice visible (F+4/F+6 partiel). Reco : raccord à la vanne arrière + ouvrier regardant le compteur.
- N5 Veaux : 5 niches blanches identiques vides et floues, pas de veau (F+8).
- N6 Fosse à lisier sans activité, pas de traces/boue devant l'abreuvoir et les auges (F+8, sol trop propre).
- N7 Frange pointillée herbe/clôture toujours présente en bord de parcelle (qualité).

## Checklist F+
F+1 PASS (hors N1) ; F+2 PASS ; F+3 PASS partiel (N déséquilibre mineur) ; F+4 PASS ; F+5 sans objet (extérieur) ; F+6 PASS partiel (N4) ; F+7 PASS ; F+8 partiel (N5-N6). Palette : pas d'arc-en-ciel (max 3 familles/fenêtre). Doublons 1, blocs mous 1 (ceux des niches).

## Recommandation tour 3
Priorité 1 : N1 (balles) ; priorité 2 : N2 (échelle des ouvriers) ; puis N4/N5/N6 pour le niveau AAA.
