# Re-rendu Blender des sprites de bâtiments : projection isométrique exacte (pente 0,500)

Généré par `tools/factory_ai/iso_audit.py --rerendu` à partir de `iso_audit.csv` ; ne pas éditer à la main (relancer l'outil). Aucun sprite existant n'est remplacé : chaque sortie prend le suffixe `_v2` (règle de `ASSETS_VERROUILLES.md`).

## 1. Pourquoi

Le jeu dessine la grille à la pente 0,500 (case 132 × 66 px). Les sprites actuels sont rendus avec une caméra plus haute (pente 0,60 à 0,79) : le build les écrase de 0,5 / pente, ce qui rend la dalle juste mais raccourcit les volumes de 20 à 38 %. Un rendu à la bonne caméra supprime le problème à la source, sans écrasement (`sy = 1`) et sans flanc de terre. Le correctif logiciel `?iso=v2` (voir `docs/journal/iso_audit.md`) récupère une partie de la hauteur perdue ; ce qu'il ne peut pas faire (hauteur cible, matière, flanc réel) passe par ce re-rendu.

## 2. Gabarit de caméra (testé : `python3 tools/factory_ai/blender_iso_gabarit.py --sans-blender`, test `t146_iso_v2.js`)

| Réglage | Valeur |
|---|---|
| Type de caméra | Orthographique |
| Rotation (X, Y, Z) | 60°, 0°, 45° (élévation 30° : pente de dalle = sin 30° = 0,500) |
| Position (cible à l'origine) | (61.2372 ; -61.2372 ; 50.0) m, soit 100 m × (0,6124 ; −0,6124 ; 0,5) |
| Pixels par mètre de sol (écran) | ppc / (10 m × √2) = **28.00** pour ppc = 396 (3 px par px du jeu ; ppc = pixels par case) |
| Pixels par mètre de hauteur | 8,091 × ppc / 132 = **24,27** pour ppc = 396 (étage de 3,3 m = 80 px) |
| Échelle orthographique | max(largeur_px, hauteur_px) / px_par_m (ex. 1 × 1 case, 444 × 489 px : 17.4634 m) |
| Décalage vertical (`shift_y`) | calculé pour que le centre de dalle soit à la rangée `yc` ; le script le vérifie par projection (signe corrigé automatiquement) |
| Axes | case du jeu (u, v) = (X Blender, −Y Blender) ; écran-droite = (X + Y)/√2 |
| Soleil | direction de propagation (0,80 ; 0,35 ; −0,70) : flanc gauche clair, flanc droit sombre, ombre vers le bas-droite |
| Sol | plan de la dalle sans épaisseur (aucun flanc de terre), fond transparent, couleur « Standard » |
| Largeur de dalle | (l + p) / 2 × ppc ; hauteur de l'image : marge + hauteur cible × 24,27 + dalle (colonne « Rendu conseillé ») |

Sur le Mac (Blender installé) : `blender -b -P tools/factory_ai/blender_iso_gabarit.py -- --cases 2x2 --ppc 396 --haut-m 12 --rendre --out /tmp/gabarit` crée la scène de test (dalle + cube de 10 m), vérifie par projection puis sur l'image rendue la pente (0,500 ± 0,005), la largeur du losange et les 24,27 px par mètre vertical, et sort en code 1 sinon. **Non exécuté ici** (Blender n'est pas installé dans le conteneur) : le même calcul est testé en numpy, la partie `bpy` reste à lancer une fois sur le Mac.

## 3. Contrôles de livraison (avant de brancher)

- `python3 tools/factory_ai/asset_qa.py <dossier>` : pente 0,50 ± 0,03, aucun flanc (colonnes sous l'arête basse), image non coupée, dalle centrée ;
- `python3 tools/factory_ai/iso_audit.py` : hauteur affichée à ± 15 % de la cible, `flanc_px` = 0 ;
- relecture indépendante (leçon 7) avec diff pixel contre l'ancienne version (leçon 9) ; rien n'est branché dans le jeu sans la validation de Rémy.

Question ouverte : pour les emprises rectangulaires (2 × 1, 3 × 2…) le jeu dessine aujourd'hui le sprite à `min(l, p)` cases de large (`p2Draw`, `Math.min(a.w, a.h)`), alors que la méthode alignée (`METHODE_ALIGNEE.md` R2) demande (l + p) / 2 cases. À trancher avant de re-rendre les usines moyennes et les centrales (colonne « Emprise »).

## 4. À re-rendre en priorité (volume trop bas même après `?iso=v2`)

| Prio | Sprite actuel | Sortie | Types | Emprise | Pente actuelle | h actuelle (m) | h après v2 (m) | h cible (m) | Rendu conseillé (px, ppc 396) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `data_center_campus` | `data_center_campus_v2.png` | dc | 5x4 | 0.499 | 6.7 | 6.7 | 12 | 1830 × 1231 | - |
| 2 | `terminal_portuaire` | `terminal_portuaire_v2.png` | port | 2x2 | 0.64 | 6.6 | 9.6 | 20 | 840 × 930 | - |
| 3 | `mega_centre_commercial` | `mega_centre_commercial_v2.png` | s4 | 3x3 | 0.5 | 7.5 | 7.5 | 14 | 1236 × 982 | - |
| 4 | `usine_grande_f3` | `usine_grande_f3_v2.png` | f3 | 2x2 | 0.677 | 4.3 | 6.9 | 11 | 840 × 712 | - |
| 5 | `station_tv` | `station_tv_v2.png` | telecom, tv | 1x1 | 0.614 | 7.8 | 10.5 | 30 | 444 × 975 | - |
| 6 | `centrale_charbon` | `centrale_charbon_v2.png` | plant | 2x1 | 0.787 | 6.3 | 14.0 | 24 | 642 × 928 | - |
| 7 | `mine_or` | `mine_or_v2.png` | mgold | 1x1 | 0.631 | 4.5 | 6.4 | 18 | 444 × 683 | flanc de terre 19 px : sol plat sans flanc |
| 8 | `carriere` | `carriere_v2.png` | qgravel, qlime | 1x1 | 0.663 | 2.7 | 4.1 | 10 | 444 × 489 | - |
| 9 | `mine_fer` | `mine_fer_v2.png` | miron | 1x1 | 0.627 | 2.9 | 4.0 | 20 | 444 × 732 | flanc de terre 24 px : sol plat sans flanc |
| 10 | `mine_charbon` | `mine_charbon_v2.png` | mcoal | 1x1 | 0.685 | 3.4 | 5.6 | 18 | 444 × 683 | - |
| 11 | `centre_rd` | `centre_rd_v2.png` | rd | 1x1 | 0.67 | 4.5 | 7.0 | 14 | 444 × 586 | - |
| 12 | `mine_cuivre` | `mine_cuivre_v2.png` | mcopper | 1x1 | 0.645 | 3.6 | 5.3 | 18 | 444 × 683 | - |
| 13 | `puits_petrole` | `puits_petrole_v2.png` | well | 1x1 | 0.539 | 14.8 | 16.4 | 25 | 444 × 853 | - |
| 14 | `caserne_pompiers` | `caserne_pompiers_v2.png` | fire | 1x1 | 0.499 | 4.7 | 4.7 | 10 | 444 × 489 | - |

## 5. À re-rendre ensuite (pente hors 0,44-0,58, hauteur correcte après `?iso=v2`)

| Prio | Sprite actuel | Sortie | Types | Emprise | Pente actuelle | h actuelle (m) | h après v2 (m) | h cible (m) | Rendu conseillé (px, ppc 396) | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 15 | `data_center` | `data_center_v2.png` | dc | 5x4 | 0.648 | 29.6 | 43.6 | 12 | 1830 × 1231 | dalle mal détectée (toit en surplomb) : cadrer la dalle visible ; volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 16 | `centrale_solaire` | `centrale_solaire_v2.png` | solar | 5x4 | 0.753 | 10.1 | 20.1 | 4 | 1830 × 1037 | volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 17 | `centrale_nucleaire` | `centrale_nucleaire_v2.png` | nuclear | 3x3 | 0.741 | 17.0 | 32.5 | 40 | 1236 × 1613 | - |
| 18 | `usine_f4_mega` | `usine_f4_mega_v2.png` | f4 | 3x3 | 0.703 | 10.8 | 18.6 | 20 | 1236 × 1128 | - |
| 19 | `siege_hq_n3` | `siege_hq_n3_v2.png` | siege_hq_n3 | 2x2 | 0.693 | 25.8 | 42.9 | 60 | 840 × 1901 | - |
| 20 | `siege_hq_n2` | `siege_hq_n2_v2.png` | siege_hq_n2 | 2x2 | 0.731 | 21.1 | 39.2 | 40 | 840 × 1415 | - |
| 21 | `stade_sport` | `stade_sport_v2.png` | sport, stadium, stadium2 | 2x2 | 0.697 | 5.1 | 8.5 | ? | 840 × 687 | - |
| 22 | `entrepot` | `entrepot_v2.png` | ewh, wh | 2x2 | 0.653 | 5.6 | 8.4 | 10 | 840 × 687 | - |
| 23 | `petit_marche_n1` | `petit_marche_n1_v2.png` | s1 | 1x1 | 0.713 | 7.8 | 13.8 | 5 | 444 × 368 | dalle mal détectée (toit en surplomb) : cadrer la dalle visible ; volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 24 | `puits_gaz` | `puits_gaz_v2.png` | gwell | 1x1 | 0.645 | 11.2 | 16.3 | 8 | 444 × 441 | volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 25 | `banque` | `banque_v2.png` | bank | 1x1 | 0.658 | 7.8 | 11.8 | 14 | 444 × 586 | - |
| 26 | `agence_immo` | `agence_immo_v2.png` | immo | 1x1 | 0.603 | 12.4 | 16.2 | 9 | 444 × 465 | dalle mal détectée (toit en surplomb) : cadrer la dalle visible ; volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 27 | `fonderie` | `fonderie_v2.png` | foundry | 1x1 | 0.674 | 6.3 | 9.9 | 10 | 444 × 489 | - |
| 28 | `usine_moyenne_f2` | `usine_moyenne_f2_v2.png` | f2 | 2x1 | 0.668 | 4.2 | 6.6 | 9 | 642 × 564 | - |
| 29 | `station_recharge_electrique` | `station_recharge_electrique_v2.png` | scharge | 1x1 | 0.742 | 4.5 | 8.6 | 5 | 444 × 368 | volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 30 | `mine_phosphate` | `mine_phosphate_v2.png` | mphos | 1x1 | 0.629 | 3.4 | 4.8 | ? | 444 × 489 | flanc de terre 37 px : sol plat sans flanc |
| 31 | `camp_bucherons` | `camp_bucherons_v2.png` | logging | 1x1 | 0.649 | 3.4 | 5.0 | 6 | 444 × 392 | - |
| 32 | `carriere_argile` | `carriere_argile_v2.png` | qclay | 1x1 | 0.642 | 2.7 | 4.0 | ? | 444 × 489 | flanc de terre 32 px : sol plat sans flanc |
| 33 | `mine_bauxite` | `mine_bauxite_v2.png` | mbauxite | 1x1 | 0.648 | 1.9 | 2.7 | ? | 444 × 489 | flanc de terre 32 px : sol plat sans flanc |
| 34 | `station_service` | `station_service_v2.png` | sfuel | 1x1 | 0.678 | 6.3 | 10.1 | 6 | 444 × 392 | volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 35 | `mine_zinc` | `mine_zinc_v2.png` | mzinc | 1x1 | 0.682 | 4.8 | 7.8 | ? | 444 × 489 | - |
| 36 | `mine_graphite` | `mine_graphite_v2.png` | mgraphite | 1x1 | 0.696 | 4.6 | 7.8 | ? | 444 × 489 | - |
| 37 | `chantier_moyen` | `chantier_moyen_v2.png` | btp | 2x1 | 0.64 | 6.3 | 9.1 | 7 | 642 × 515 | - |
| 38 | `usine_petite_f1` | `usine_petite_f1_v2.png` | f1 | 1x1 | 0.676 | 6.0 | 9.6 | 6 | 444 × 392 | dalle mal détectée (toit en surplomb) : cadrer la dalle visible ; volume plus haut que la cible : le sprite actuel est un grand volume sur petite emprise |
| 39 | `mine_sel` | `mine_sel_v2.png` | qsalt | 1x1 | 0.706 | 2.5 | 4.4 | ? | 444 × 489 | - |
| 40 | `mine_nickel_chrome` | `mine_nickel_chrome_v2.png` | mnicr | 1x1 | 0.661 | 1.9 | 3.0 | ? | 444 × 489 | - |
| 41 | `mine_potasse` | `mine_potasse_v2.png` | mpotash | 1x1 | 0.647 | 4.8 | 7.1 | ? | 444 × 489 | - |
| 42 | `mine_lithium` | `mine_lithium_v2.png` | mlithium | 1x1 | 0.678 | 1.3 | 2.1 | ? | 444 × 489 | - |
| 43 | `carriere_silice` | `carriere_silice_v2.png` | qsilica | 1x1 | 0.624 | 3.1 | 4.2 | ? | 444 × 489 | - |

Hors liste : les fermes (cultures, élevages 6 × 6, algues), l'aéroport et les enseignes de façade sont lus en pixels par le code du jeu et suivent leurs propres consignes (`CONSIGNES_FERMES.md`) ; les sprites verrouillés de `ASSETS_VERROUILLES.md` ne sont jamais écrasés. Les hauteurs cibles sont des propositions (table `CIBLES_H` de `iso_audit.py`, 10 m par case) à faire valider par Rémy.
