# Re-audit indépendant — CHANTIERS animés, MISE À JOUR après correction (commit a389e1f)

## Verdict : LIVRABLE (0 critique, 0 majeur ; mes 2 majeurs sont levés)
- **Durées [MESURE code + test t160]** : 20 / 30 / 45 / 60 jours (ville 20 / 40 / 60), enregistrées dans la sauvegarde (`sv`, rechargement testé) : 1 case = 15 s en round, 40 s en Libre, lisible ; étapes d'environ 3 à 8 s. Chantiers d'ambiance sur les lots d'extension et les blocs annoncés (environ la moitié, décor) : la carte de 60 chantiers et les vues d'extension sont denses sans étouffer la ville ; au jour 41 le centre reste beau et jouable. Blocs annoncés désormais lisibles (terre décapée brun-orange, cônes, piquets, panneaux) : levé.
- **Sprites [MESURE]** : pente 0,500 / -0,500 et emprise = losange à 1 px près pour n2, n3, n4 ; n1 identique à la v1 (panneau 11 px sous le losange, mineur). Engins refaits : pelleteuse articulée sur chenilles (flèche, balancier, godet à dents), toupie à tambour spiralé sur 3 essieux, benne à 3 essieux, tous à UNE cabine [OEIL, planche x2 `reaudit_chantiers/engins_v2_x2.jpg`] ; nette montée de gamme, cohérents avec la grue. Étalonnage plus chaud, proche SimCity, sans artefact vu.
- **Réserves (mineures)** : ouvriers ×1,4 (≈ 20 px, soit ≈ 2,5 m sur l'échelle de 8,09 px/m des bâtiments) : lisibles et vivants, un peu gros face aux immeubles (cohérents avec les piétons 22 px), jusqu'à 5-6 par site 1 case donc dense ; étape 5 toujours un bloc générique ; palette encore plus sobre qu'Anno ; gisements rose « viande » préexistants en bord de lot (hors chantier). Non testé : charge réelle d'une partie avancée avec beaucoup de lots NPC en chantier (durées triplées).

---
# (Audit initial, commit c2fda43)

Étiquettes : [MESURE] script, [OEIL] lecture visuelle, [HYPOTHESE]. Je n'ai rien corrigé. Lu : 51 PNG (sur gris 226), planches séquences et carte, 7 captures de jeu, journal, code du bloc `CH` de `game.template.html`.

## Verdict : LIVRABLE (sprites et rendu en jeu), avec 2 réserves majeures de réglage à traiter avant d'allumer par défaut

## Mesures
- [MESURE] Pente de dalle : n1 0,500/-0,500 (la mesure à droite de n1, -0,706, vient du panneau de chantier qui dépasse de 11 px sous le losange, mineur) ; n2, n3, n4 : 0,500/-0,500 pour les étapes 1 et 5. Emprise x 16-279/543/807/1071 = losange meta à 1 px près (hors n1 : panneau). Ancrage et emprise = celle du bâtiment final (cases n×n).
- [MESURE] 51 sprites : 20 sites (n1..n4 × 5 étapes), grues 24 (12 caps × mât bas/haut), pelle 4, toupie 2, benne 1. Échelle jeu : 8,09 px monde/m en hauteur ; ouvrier canevas 14 px = 1,75 m (cohérent avec les bâtiments).
- [MESURE] Durées visuelles : 6 / 10 / 14 / 18 jours (sites 1 à 4 cases), ville 10 / 16 / 24 j. Un jour = 2 s en Libre, 0,75 s en scénario/round (`DAY_MS`, `DAY_MS_RND`) : un site 1 case dure 12 s en Libre mais 4,5 s en round à ×1, soit 0,9 s par étape (illisible), 1,5 s par étape à 10 j.

## Par critère
1. Séquence en 5 étapes [OEIL] : piquetage (clôture, base-vie, cordeau rouge, piquets) / terrassement (fouille à gradins, talus, tas de terre) / fondations (radier, quadrillage de ferraillage, attentes) / structure (poteaux, dalles, noyau, échafaudage, monte-matériaux) / façade (remplissage, filet, goulotte jaune, toit-terrasse). Progression claire et lisible, bien meilleure qu'un sprite unique.
2. Échelle et engins : grue à tour très crédible (treillis, flèche et contre-flèche, contrepoids, cabine, haubans, câble et crochet, mât ≈ 35 m en version haute). **Engins faibles** : pelleteuse (bras d'un seul tenant, godet en cube gris), toupie (tambour en tranches empilées rayées, roues en blocs sombres), benne (plateau marron sur bloc) : très blocs, un cran sous la grue et le site ; benne et toupie à UNE cabine (OK). Dimensions plausibles (4,8 à 5 m de large projetés).
3. Ouvriers [OEIL, code] : canevas de 14 px avec tâche (porte, brouette, marteau, maçon, soudeur avec étincelles, relevé), pieds posés à la cote z du plancher, pas de lévitation constatée sur les captures. Un point à 14 px est la bonne échelle bâtiment mais **plus petit que les piétons 3D (≈ 22 px)** : à côté d'un passant ils paraissent des enfants ; points seulement sous le zoom 0,8.
4. Grue plausible : oui, pied sur massif béton au coin de l'emprise (légèrement sur le trottoir à n2). 12 caps = rotation par paliers de 30°, visible mais acceptable.
5. Raccord : même emprise, mais le sprite étape 5 est un bloc générique (3 niveaux en n1, jusqu'à ≈ 9 en n3/n4, toit plat gris) qui ne ressemble pas au bâtiment livré : le « pop » final se fait derrière un nuage de poussière (2,4 s), acceptable. Pas d'incohérence de hauteur flagrante constatée.
6. Densité / variété : 60 chantiers à la carte (z0,9) : sites tous de la même famille (même base-vie, mêmes tas de terre, même palette), la variété vient des tailles, des étapes, des grues et des engins. Pas 60 clones visibles, mais la répétition de la base-vie et des fouilles est notable.
7. Palette : béton, bois, terre, une teinte vive (ambre). Sobre, cohérente avec la charte, **plus claire et plus sobre que Anno** (peu de brique, bois patiné, bâches, déblais colorés) : le producteur l'avoue. Aucun artefact de découpe, de fond ou de texte relevé.
8. Extension de ville [OEIL] : voirie en pose (terre décapée, enrobé frais, cônes, panneaux sans texte) et parcelles piquetées crédibles ; **les blocs annoncés sont presque invisibles** (carrés vert foncé à peine plus sombres que l'herbe), les gros blocs rose « viande » des captures sont des gisements préexistants [HYPOTHESE], pas des chantiers. Dans `ville_npc.png` (jour 41) on ne voit qu'un seul immeuble en construction à l'écran : la demande « voir plus de chantiers » est satisfaite sur la carte test à 60 chantiers, pas dans une ville vivante.

## Majeurs
1. **Durées trop courtes** pour être regardées (voir mesure) : en round, 4,5 s pour 5 étapes ; mon avis : ≥ ×3 (1 case ≈ 20 j, 2 cases 30, 3 cases 45, 4 cases 60) et ville 20 / 40 / 60 j, plus un fondu entre étapes. Les durées non sauvegardées au rechargement (bâtiments récents finis) restent acceptables (esthétique seule).
2. **Peu de chantiers dans la ville de départ** : 1 visible à l'écran au jour 41. À régler par une cadence d'extension ou des surélévations plus fréquentes, pas par les sprites.

## Mineurs
Engins blocs ; ouvriers plus petits que les piétons ; panneau 11 px hors losange à n1 ; grue au bord du trottoir ; sprite étape 5 générique ; palette sobre ; blocs annoncés illisibles ; 12 caps de grue.

Preuves : `reaudit_chantiers/` (n1_seq_gris.jpg, n2_seq_gris.jpg, engins_x2.jpg, grues_h.jpg, captures jeu).
