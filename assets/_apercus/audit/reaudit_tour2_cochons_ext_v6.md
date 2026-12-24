# Réaudit tour 2 — ferme_cochons_ext_v6.png (commit 3163a2d)

Protocole : PROTOCOLE_AUDIT.md (forme + F+1..F+8). 3 tuiles à 100 % (x2), composite gris, détecteurs, crops. Aucune correction, aucun push.
Preuves : `reaudit_tour2/cochons_ext_v6/` (composite_gris.jpg, rapport_modele.md, `defauts/*.jpg`).

## VERDICT : À CORRIGER (0 critique, 1 majeur, mineurs) — très proche du livrable

## Diff vs v5 [MESURE]
brut 10,43 % ; seuil 12 : 4,81 % ; seuil 24 : 4,23 % ; seuil 48 : 3,41 % ; bbox (334,170)-(954,578) ; alpha 0. Le % annoncé correspond au seuil 24-48 ; changement localisé (camion, ouvriers, parc).

## Mes défauts précédents / demandes
- Camion de livraison d'aliment : il est maintenant blanc, citerne cylindrique avec trous d'homme, tuyau arrière tenu par un ouvrier devant les silos : lisible comme camion souffleur d'aliment, plus comme camion-laitier inox. Second camion à claire-voie (transport de porcs) au quai : cohérent. Statut : CORRIGÉ dans l'esprit, mais voir M1.
- Ouvriers (5 annoncés en action) : parc : un ouvrier avec seau orange près d'une auge, un ouvrier avec brouette de paille ; camion : ouvrier au tuyau ; réservoir lisier : ouvrier avec perche de prélèvement ; quai : ouvrier à moitié masqué derrière le camion. Pieds au sol avec ombres sur tous (F+2 PASS) (`defauts/ouvriers_parc_x8.jpg`, `quai_tracteur_x6.jpg`).
- 47 porcs en groupes : en groupes lâches autour des 6 auges et 6 abreuvoirs, nettement mieux que la répartition aléatoire (F+3 PASS partiel) ; sol piétiné/boueux crédible (empreintes, flaques sèches).

## Défauts (classés)
**MAJEUR**
- M1 [OEIL] Le tuyau du camion ne rejoint pas le silo : l'ouvrier tient un flexible noir qui tombe au sol derrière le camion ; les 3 silos sont ≈ 40 px à droite, avec leurs piquages de remplissage en haut à gauche, sans lien. F+6/F+4 : l'action "livraison d'aliment" n'est pas lisible. Crop `defauts/camion_silo_x8.jpg`. Reco : raccorder le flexible au piquage latéral (ou tuyau rigide vertical) du silo le plus proche, rapprocher le camion d'un silo (orientation arrière du camion vers le silo).

**MINEUR**
- m1 Citerne du camion : blanc/chrome très "inox" avec 3 trous d'homme ; un aliment pneumatique serait plutôt un tank blanc incliné/à trémie, tuyaux rigides sur rack latéral ; à ce niveau de détail la différence avec un camion-laitier est faible.
- m2 Humains debout peu lisibles : l'ouvrier à la benne (cassé derrière le conteneur), l'ouvrier du quai (masqué), l'ouvrier au lisier avec perche (silhouette minuscule) : 3 des 8 humains ne sont ni lisibles ni vraiment actifs à 100 %.
- m3 Échelle : ouvriers ≈ hauteur d'une voiture (≈ 16 px) alors que le réel serait ≈ 1,2x ; ouvrier/cabine camion ≈ 0,5 = correct. Ouvriers d'ici ≈ 2x plus petits que ceux de bovins ext : hétérogénéité d'échelle entre scènes.
- m4 Deux populations de porcs séparées par zone (rouges au centre, roses autour) : lecture "deux sprites sets" ; tous les porcs marchent, aucun couché/mangeant/boueux (`defauts/porcs_centre_x5.jpg`).
- m5 Bâtiment : grand toit gris uni, façade avec très peu d'ouvertures (stérile) ; herbe de la frange avant homogène.

## Checklist F+
F+1 PASS ; F+2 PASS ; F+3 PASS ; F+4 PARTIEL (M1, m2) ; F+5 PASS (nourrissage + brouette ; nettoyage non montré) ; F+6 PARTIEL (M1) ; F+7 PASS ; F+8 PARTIEL (m4, m5). Palette OK (3 familles max). Doublons 10 (porcs à poses identiques, acceptable mais visible).

## Recommandation tour 3
Corriger M1 puis varier les poses porcs (couchés, au repos) et regrouper les couleurs.
