# Registre de défauts : 6 images de fermes (audit indépendant, 14 déc.)

Auditeur : agent indépendant, n'a produit aucune de ces images, n'a rien corrigé ni généré. Procédure : `tools/factory_ai/PROTOCOLE_AUDIT.md`, outil `tools/factory_ai/auditer_tuiles.py`.
Chaque tuile (6 par intérieur, 3 par extérieur, 512 px + 25 % de recouvrement, lue à ×2) a été ouverte une par une. Coordonnées = pixels de l'image d'origine (x0,y0,x1,y1). Étiquettes : [MESURE] chiffre du script, [OEIL] lu sur tuile/crop, [HYPOTHESE] non confirmé.
Dossiers de sortie : `assets/_apercus/audit/<image>/` (planche_controle.png, detecteurs.json, rapport_modele.md, crops/). Tuiles complètes conservées seulement pour `cochons_int/` (les autres se régénèrent en 10 s).

## Bilan

| Image | Critiques | Majeurs | Mineurs | Verdict |
|---|---|---|---|---|
| ferme_cochons_int.png (verrouillée à tort) | **6** | **9** | 5 | REFUSÉE |
| ferme_bovins_int.png (ancienne version) | **3** | 4 | 3 | REFUSÉE |
| ferme_poulets_int.png | **1** | 5 | 4 | REFUSÉE |
| ferme_cochons_ext_v2.png | 0 | 3 | 5 | ACCEPTÉE SOUS RÉSERVE |
| ferme_poulets_ext_v4.png | 0 | 2 | 5 | ACCEPTÉE SOUS RÉSERVE |
| ferme_bovins_ext_v2.png | 0 | 2 | 4 | ACCEPTÉE SOUS RÉSERVE |

Les 3 pires : (1) cochons int (porcs-jambons, fusions, ouvrier illisible, surcharge), (2) bovins int (plancher absent, objets flottants, vaches noires en bouillie), (3) poulets int (bâtiment coupé en escalier, poules en morceaux).
Constat transversal : les 3 extérieurs récents (sprites isolés recomposés) n'ont aucun critique ; les 3 intérieurs (scène peinte par FLUX puis détourée) en ont tous. Cause commune : tout animal ou personne peint dans la scène par FLUX est de qualité non maîtrisable.

---

## 1. Intérieur cochons : `assets/phase2_hd_cloud/pilote/ferme_cochons_int.png` (1280×800)

Origine de l'image [MESURE, lecture de `ferme_final.py` / commit f617512] : scène entière peinte par FLUX (animaux, ouvrier, rails, poteaux compris), puis détourée (`detoure_interieur`). « Porcs en sprites dans les courettes seulement » = extérieur uniquement. Donc tous les défauts ci-dessous sont **FLUX (peinture)**, sauf mention.
Mesures : silhouette alpha = pente exactement 26,57° (arête haute 0,500 ; bord bas 0,497) : la géométrie du coffre est propre. 33 blobs roses + ~9 porcs bruns à l'œil = ~42 porcs, ~13 plots jaunes, 2 grands rails + ~12 haubans obliques [OEIL, comptage].
Correspondance avec les marques bleues de Rémy : annotations recalées sur l'original (échelle 1,68, corrélation 0,986 [MESURE]) ; crops côte à côte `defauts/r1…r8_*.png` (gauche = original, droite = marque de Rémy).

### Critiques

| ID | Position | Défaut | Origine / mesure | Correction possible | Crop |
|---|---|---|---|---|---|
| D01 | 385,215,470,295 (Rémy 2) | 2-3 porcs enchevêtrés derrière un rail : un museau sous un corps, une tache sombre sur le flanc, contours fondus | FLUX. [OEIL] ; blob 2 « jambon » [HYPOTHESE confirmée] | remplacer par 1 sprite isolé dans l'enclos ; ne jamais placer sous un rail | `defauts/D01_fusion_haut.png`, `r2_…` |
| D02 | 650,330,765,425 (Rémy 4) | « Saucisse » rose : deux corps soudés, aucune tête lisible, oreille/queue au bout | FLUX. [MESURE] blob 24 aire 1,9× médiane ; [OEIL] | idem : supprimer, 1 sprite par case | `defauts/D02_saucisse_rail.png`, `r4_…` |
| D03 | 312,362,408,438 (Rémy 6) | Porc de 2,3× la taille normale, corps pincé au milieu (deux porcs fusionnés), tête non identifiable | FLUX. [MESURE] blob 25 aire 2,3× médiane, solidité 0,88 ; [OEIL] | idem | `defauts/D03_saucisse_longue.png`, `r6_…` |
| D04 | 565,388,620,492 (Rémy 7, la croix) | Ouvrier : ~100 px, visage absent (crâne chauve lisse), une « jambe » noire détachée à côté d'un objet jaune qui n'est pas dans sa main, anatomie incohérente | FLUX. [OEIL] | remplacer par un sprite propre (`assets/factory_hd/ouvrier_h2.png`, `ouvrier_gilet_bleu.png` + ombre) à l'échelle 1,75 m ≈ la porte | `defauts/D04_ouvrier.png`, `r7_…` |
| D06 | 660,490,720,540 (Rémy 5) | Masse brune floue sans tête ni pattes, à moitié dans une cloison : « bout de jambon » sombre | FLUX. [OEIL] (crop flou, aucun détail) | supprimer ou 1 sprite brun propre | `defauts/D06_bloc_brun_sombre.png`, `r5_…` |
| D07 | image entière | Surcharge : ~42 porcs, ~13 plots jaunes, 2 tubes diagonaux géants, ~12 haubans, portique noir, rampe : on ne lit pas le sujet ; 2 à 4 porcs par case | FLUX. [OEIL] (comptage) ; mot de Rémy « trop de choses » | désencombrer (§ recommandation) | `defauts/_localisation_defauts.png` |

### Majeurs

| ID | Position | Défaut | Origine | Correction | Crop |
|---|---|---|---|---|---|
| D05 | 640,532,750,620 (Rémy 5 bas) | Deux porcs superposés sous le portique ; le second n'a pas de tête, fondu dans le premier ; poteau noir au milieu | FLUX. [OEIL] ; blob 45 aire 1,8× | sprites isolés, hors portique | `D05_porcs_sous_portique.png` |
| D08 | 620,295,715,370 (Rémy 3) | Porc crème dont la tête porte une grosse tache noire en « calotte », corps de la couleur du mur (se confond avec le mur), tube qui le traverse | FLUX. [OEIL] | sprite pie propre devant fond contrasté | `D08_masque_et_mur.png`, `r3_…` |
| D09 | 118,252,188,308 (Rémy 1) | Haubans/mât qui traverse la tête du porc : tête illisible | FLUX. [OEIL] | supprimer le hauban ou décaler le porc | `D09_mat_dans_tete.png`, `r1_…` |
| D10 | 556,488,604,552 (Rémy 8) | Porc découpé par une cloison/poteau noir à l'arrière, posé « à cheval » sur la cloison | FLUX. [OEIL] | sprite placé entièrement dans une case | `D10_porc_coupe_cloison.png`, `r8_…` |
| D11 | 765,565,905,670 | 5 porcelets entassés dans l'enclos avant, haubans à travers, un arrière-train sans tête | FLUX. [OEIL] | 1-2 sprites | `D11_groupe_avant_droit.png` |
| D16 | 855,432,975,528 | 3 porcs entremêlés derrière un rail, celui du bas = croupe ronde sans tête | FLUX. [MESURE] blob 34 solidité 0,62 ; [OEIL] | sprites isolés | `D16_porcs_entremeles_droite.png` |
| D13 | 13 points (176,243), (238,213), (341,262), (379,345), (480,393), (683,495), (786,543), (886,598)… | ~13 plots jaunes identiques sans usage lisible (ni auge ni distributeur) | FLUX. [OEIL] | supprimer, ou remplacer par de vrais nourrisseurs dans chaque case | `_localisation_defauts.png` |
| D17 | tout le coffre | 2 tubes de ~900 px et ~12 haubans obliques traversent les enclos et passent devant les animaux : irréalistes, créent les fusions visuelles | FLUX. [OEIL] | en retirer la plupart ; garder au plus un lit de rails au plafond hors champ | `_localisation_defauts.png` |
| D14 | 515,600,985,800 | Rampe/allée béton lisse, floue (aplat, ~700×190 px), hors d'échelle par rapport aux porcs : vide inutile | FLUX. [OEIL] ; [MESURE] 8 blocs mous = sol/pan de toit | réduire/raccourcir ou texturer | `D14_rampe_vide.png` |

### Mineurs

| ID | Position | Défaut | Origine |
|---|---|---|---|
| D12 | 1080,595,1180,665 | Rail avant qui finit dans le vide, sans appui ni mur | FLUX [OEIL] |
| D15 | 268,352,322,418 | Porc brun aux pattes raides façon chaise, boueux, taille minuscule | FLUX [OEIL] |
| D18 | 880-1200,570-700 | Ombres très douces/floues sur la dalle droite (mesure : blocs mous) | FLUX [MESURE+OEIL] |
| D19 | 45-190,80-215 | Pignon gauche = triangle gris vide sans épaisseur | FLUX/détourage [OEIL] |
| D20 | global | Détails des porcs ~60 px : textures molles, poses voisines répétées ; [MESURE] 0 copie exacte de pixels, donc pas de doublons collés | FLUX [MESURE+OEIL] |

### Recommandation de correction (intérieur cochons)
1. **Ne pas retoucher l'image existante** : 6 critiques viennent de la peinture FLUX des animaux et de l'ouvrier, non réparables en local.
2. **Même méthode que les 3 extérieurs réussis** : (a) obtenir une coquille d'intérieur SANS animaux ni ouvrier (FLUX vide ou inpainting, géométrie 2:1 actuelle conservée : mesurée exacte) et DÉSENCOMBRÉE : retirer ~12 haubans et les 2 gros tubes, enlever les plots jaunes (ou les remplacer par de vrais nourrisseurs), raccourcir la rampe ; (b) recomposer les porcs depuis `assets/phase2_hd_cloud/pilote/porcs/` (sprites propres, ombres) : 16 à 24 porcs au total, 1 à 2 par case, tous entièrement dans leur case, jamais sous un rail, tailles/poses variées ; (c) ouvrier = sprite de `assets/factory_hd/` (ouvrier_h2, ouvrier_gilet_bleu) à 1,75 m ; (d) repasser le protocole complet (6 tuiles lues).
3. **Avant réutilisation, trier la bibliothèque de porcs** : `porcs/poses_u_3.png` contient une **deuxième tête détachée** (crop `assets/_apercus/audit/bibliotheque_porcs/poses_u_3_tete_en_double.png`) : à exclure ; `poses_u_1.png` a un cran blanc à l'oreille [OEIL] ; les 3 `marche_v_*` sont presque identiques [OEIL].

---

## 2. Extérieur cochons : `ferme_cochons_ext_v2.png` (1024×640) : 0 critique, 3 majeurs, 5 mineurs
Origine : décor FLUX + 49 porcs en sprites + auges/abreuvoirs [lecture des commits].
Mesures : 3 auges strictement identiques (copie exacte de pixels, 259 et 249 votes) ; 1 amas de porcs au contact blob 11 (569,226,649,268) aire 3,2× médiane.

| Gravité | Position | Défaut | Origine |
|---|---|---|---|
| Majeur | 481,536,606,599 | Auvent gris plat sans texture (aplat dégradé, un seul poteau), recouvre des bottes de foin | FLUX (composition) [OEIL] |
| Majeur | 331,209,412,231 | Bord nord-ouest de la cour irrégulier/cassé (le losange propre est mangé par une frange de terre déchirée) | détourage [OEIL] |
| Majeur | 641,184,656,196 ; 731,236,756,254 | Petits volumes sombres « maison » au bout des longues mangeoires : objets non finis | FLUX [OEIL] |
| Mineur | 489,184,544,217 ; 601,204,656,237 ; 652,275,707,308 | 3 auges identiques copiées | sprite composé [MESURE] |
| Mineur | 569,226,649,268 | Porcs au contact : silhouettes soudées | sprite composé [MESURE+OEIL] |
| Mineur | global | Porcs ~25 px de long à côté d'un camion de ~100 px : ~1,5 fois trop grands [HYPOTHESE] | sprite composé |
| Mineur | 701,474,841,514 | Bord du losange pointillé (pixels sombres isolés) | détourage [OEIL] |
| Mineur | global | Peu d'ombre de contact sous les porcs | sprite composé [OEIL] |

## 3. Extérieur poulets : `ferme_poulets_ext_v4.png` (1024×640) : 0 critique, 2 majeurs, 5 mineurs
Mesure : seule copie exacte trouvée = traits de la route (normal).

| Gravité | Position | Défaut | Origine |
|---|---|---|---|
| Majeur | 566,219,606,249 ; 561,214,611,259 ; 601,339,656,354 | Poules brunes en grappes soudées (4-6 poules qui se chevauchent) : silhouettes fusionnées | sprite composé [OEIL] |
| Majeur | global | Poule ≈ 25 px pour un camion de 130 px (8 m) : poule ≈ 1,5 m, 3× trop grosse ; à valider comme choix de lisibilité | sprite composé [HYPOTHESE] |
| Mineur | 511,519,526,534 | Objet noir isolé au pied du quai : usage inconnu | FLUX [OEIL] |
| Mineur | 219,226,282,235 | Faîte du toit en dents de scie (découpe grossière) | détourage [OEIL] |
| Mineur | plusieurs, dans le parc | Cylindres gris/bleu sans usage évident (abreuvoirs ?) ; position non relevée | sprite composé [OEIL] |
| Mineur | bord droit et bas du losange | Bord pointillé herbe/vide ; position non relevée | détourage [OEIL] |
| Mineur | pignon droit du bâtiment | Pignon aveugle, sans porte ni fenêtre | FLUX [OEIL] |

## 4. Intérieur poulets : `ferme_poulets_int.png` (1280×800) : 1 critique, 5 majeurs, 4 mineurs
Origine : scène FLUX (poules, ouvrier, matériel) détourée.

| Gravité | Position | Défaut | Origine |
|---|---|---|---|
| **Critique** | 260,440,560,660 | Bâtiment coupé en escalier : plancher et muret avant manquants en L, arête déchirée ; la coupe n'est pas un rectangle fermé | FLUX + détourage [OEIL] ; vérifier sur `poulets_int/planche_controle.png` |
| Majeur | 694,605,734,635 ; 257,374,272,402 | Poules en morceaux (têtes seules, moitiés) tronquées par la découpe | détourage [OEIL] |
| Majeur | 357,294,437,337 | Poules blanches fusionnées l'une dans l'autre | FLUX [OEIL] |
| Majeur | global | Poules (~85 px de haut) presque de la taille de l'ouvrier (~105 px) : échelle fausse | FLUX [OEIL] |
| Majeur | global | Surcharge aérienne : 3 poutres/tubes, ~20 crochets, chaînes, 4 diagonales bois, seaux suspendus | FLUX [OEIL] |
| Majeur | 634,532,669,597 | Ouvrier minuscule, visage absent | FLUX [OEIL] |
| Mineur | 1036,625,1116,695 | Caisse en bois isolée sans usage | FLUX [OEIL] |
| Mineur | 871,425,911,455 | Rouleau brun dans un nid : objet non identifiable | FLUX [OEIL] |
| Mineur | 47,287,137,327 | Mur gauche à bord déchiré | détourage [OEIL] |
| Mineur | pignon / toit blanc | Zones lisses : 7 blocs mous [MESURE], sans gravité | FLUX [MESURE] |

## 5. Extérieur bovins : `ferme_bovins_ext_v2.png` (1024×640) : 0 critique, 2 majeurs, 4 mineurs
Mesures : blob 9 (372,216,471,238) solidité 0,55 = vaches en chaîne ; blobs 52/68 « fusion 7,6× » = fausse alerte (le masque brun capte le bardage bois du bâtiment).

| Gravité | Position | Défaut | Origine |
|---|---|---|---|
| Majeur | 363,216,471,248 | 3 vaches rousses en chaîne, corps qui se chevauchent | sprite composé [MESURE+OEIL] |
| Majeur | 463,188,501,201 ; 551,182,586,191 ; autres vaches couchées | Halo blanc elliptique autour des vaches couchées (découpe/ombre mal fondue) | détourage [OEIL] |
| Mineur | zone prairie | Même sprite de vache couchée répété 6+ fois (redimensionné : pas de copie exacte) | sprite composé [OEIL] |
| Mineur | 322,213,332,231 | Pointe de toit en bec | détourage [OEIL] |
| Mineur | bord bas-gauche du losange | Liseré noir dur ; bords pointillés vers 456,516,486,531 | détourage [OEIL] |
| Mineur | dalle devant la citerne | Grande dalle claire vide, 1 bloc mou [MESURE] | FLUX [OEIL] |

## 6. Intérieur bovins (ancienne version) : `ferme_bovins_int.png` (1280×800) : 3 critiques, 4 majeurs, 3 mineurs
Origine : scène FLUX détourée. [MESURE] 11 blobs suspects de fusion (aires 2,2× à 7,3× la médiane).

| Gravité | Position | Défaut | Origine |
|---|---|---|---|
| **Critique** | 37,250,560,590 (moitié avant) | Plancher absent : aucune dalle devant les stalles, vide transparent ; 3 pneus avec foin **flottent** à 172,292,227,327 ; 317,359,362,395 ; 457,434,507,465 | FLUX + détourage [OEIL] |
| **Critique** | 369,477,527,572 | Poutre isolée, bottes de paille et petit ouvrier en dehors du bâtiment, dans le vide | FLUX [OEIL] |
| **Critique** | 187,172,537,422 | Vaches noires et stalles fondues en masse indistincte (têtes/pattes non séparables) | FLUX [MESURE blobs + OEIL] |
| Majeur | 57,82,477,272 | Toit translucide sans épaisseur, plaques flottantes | FLUX [OEIL] |
| Majeur | 876,541,1136,696 | Grande ellipse grise lisse en bas à droite (fond mal détouré) | détourage [OEIL] |
| Majeur | 706,626,726,656 ; 1091,441,1121,476 ; 252,442,307,467 | Fragments de découpe qui flottent (brun, noir) | détourage [OEIL] |
| Majeur | global | Ouvriers minuscules et fantomatiques, certains debout dans le vide | FLUX [OEIL] |
| Mineur | global | Chaînes et 10 diagonales en bois : surcharge | FLUX [OEIL] |
| Mineur | vaches | Franges claires autour de certaines vaches | détourage [OEIL] |
| Mineur | 10 blocs mous [MESURE] | Zones lisses (béton, toit) | FLUX |

---
Limites de cet audit : jugement visuel d'un seul auditeur sur des tuiles ×2 ; coordonnées lues sur tuile (précision ~±10 px) ; les détecteurs automatiques n'ont servi qu'à désigner des candidats ; aucune image n'a été modifiée.
