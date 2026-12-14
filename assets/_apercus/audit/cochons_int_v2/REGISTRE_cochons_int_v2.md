# Registre de défauts : ferme_cochons_int_v2.png (1280x800, fond transparent)

Producteur : agent de génération (auto-contrôle, protocole `PROTOCOLE_AUDIT.md` appliqué ; **un vérificateur indépendant doit encore confirmer** avant tout verrouillage).
Version contrôlée : celle de `assets/phase2_hd_cloud/pilote/ferme_cochons_int_v2.png` (24 porcs, 2 ouvriers). Les 6 tuiles `tuiles/tuile_L{1,2}_C{1,2,3}_x2.png` ont été ouvertes une par une avec Read (L2_C1 et L1_C3 sont à moitié vides : lues quand même).
Étiquettes : [MESURE] script, [OEIL] lecture de tuile, [HYPOTHESE] non confirmé.

## Ce qui a changé par rapport à la v1 (6 critiques, 9 majeurs)
- Coquille VIDE peinte par FLUX (aucun animal, aucune personne) : seed 401, gabarit `scenes_porcs3_int.py` (même bâtiment 48 x 16 m, même brique, même porte de quai que l'extérieur v3). Plus de haubans, de gros tubes, de plots jaunes ni de rampe.
- 24 porcs = sprites isolés de `pilote/porcs/` (poses_u_3 et poses_v_3 exclus : 2e tête), 1 à 2 par case (21 en cases, 3 au parc de tri), tous entièrement dans leur case, jamais sous une cloison ni une auge.
- 2 ouvriers = sprites `factory_hd` (ouvrier_h2 marche dans l'allée, ouvrier_gilet_bleu debout à l'aire de chargement), échelle 1,75 m.
- Géométrie 2:1 mesurée : arête haute +0,497, bord bas +0,500 [MESURE].

## Registre

| # | gravité | position (x,y,x2,y2) | description | mesure / oeil | origine | correction possible |
|---|---|---|---|---|---|---|
| 1 | mineur | 61,293,350,442 et 342,434,631,583 | Caillebotis des 3 premières cases avant = copie (décalage 15 m) du caillebotis des cases voisines : FLUX l'avait peint en nappe d'eau sombre | [MESURE] doublon 4137 votes ; [OEIL] la copie ne se voit pas à l'échelle du jeu | détourage / retouche | refaire un tirage FLUX (seed 402 en pause dans `queue_pause`) |
| 2 | mineur | 448,291,473,313 / 643,388,668,410 / 720,434,746,455 / 848,494,872,515 | 3 paires de porcs = même sprite, même couleur, même échelle (copie au bit près, une est en miroir) | [MESURE] doublons 54-75 votes ; [OEIL] 24 porcs avec seulement 5 poses de base | sprite composé | ajouter des poses ou une échelle aléatoire par porc |
| 3 | mineur | 1060,520,1200,660 | Deux portillons métalliques peints par FLUX dans l'ouverture de la porte du quai (pas dans le gabarit) | [OEIL] plausibles (portes de chargement), mais non demandés | FLUX (peinture) | à garder, ou re-tirer |
| 4 | mineur | global | Les ouvriers (style 3D lisse de factory_hd) sont plus « jeu » que les porcs photoréalistes | [OEIL] lisibles (casque, gilet, 2 jambes, 2 bras, visage de face pour le 2e, marche pour le 1er) mais d'un style légèrement différent | sprite composé | générer un ouvrier FLUX dans le style des porcs (sprite `ouvrier` du pilote ext v3) |
| 5 | mineur | 715,500,1050,720 | Grande aire de chargement en béton lisse (voie vers la porte) peu occupée : voulu (voie de chargement libre ; 3 porcs en attente dans le parc de tri à côté) | [OEIL] | gabarit | raccourcir l'aire si Rémy la juge trop vide |

Aucun défaut critique ni majeur relevé [OEIL, 6 tuiles]. Contrôle des cases à cocher : têtes avec yeux, oreilles et museau lisibles sur tous les porcs ; 4 pattes ou pattes cachées plausibles ; aucun porc fusionné, coupé par une cloison ni dans un mur ; ombre portée présente (ellipse douce, même direction) ; pas de halo clair visible à ×2 ; aucun objet flottant ; textures finies (brique, béton, caillebotis, inox).

## Détecteurs lus (`detecteurs.json`)
- Blobs « animal » : 14 blobs, 0 suspect ; aucune fusion (aire max < 1,7 x médiane), aucun « jambon » [MESURE + OEIL].
- Doublons : 4 (voir 1 et 2) [MESURE]. Zones molles : 5, toutes du béton lissé [OEIL].
- Pente 2:1 : 0,149 d'énergie à ±26,57° (indicatif : le sujet est surtout des cloisons) ; silhouette alpha mesurée à part : exacte [MESURE].

## Verdict
**ACCEPTÉ** (seulement des mineurs) selon l'auto-contrôle du producteur. Non verrouillé : en attente du verdict d'un vérificateur indépendant (règle §5).
