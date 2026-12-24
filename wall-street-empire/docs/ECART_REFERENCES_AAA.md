# Écart du jeu actuel avec les références (grille « niveau AAA »)

Application de `GRILLE_VISUELLE_AAA.md` (34 critères, Anno en tête : 14 critères ★ comptés double) à **12 captures du jeu réel**. Aucun fichier du jeu n'a été modifié ; seuls des documents, 2 scripts de mesure (`tools/factory_ai/metriques_aaa.py`, `tools/factory_ai/ecart_aaa/`) et les captures ont été ajoutés.

## 0. Verdict en une phrase

**Note pondérée : 1,71 / 3 → « insuffisant » au sens de la grille** (AAA ≥ 2,6 ; acceptable ≥ 2,0). Sur 256 notes : **28 A, 126 B, 102 C**. **25 critères sur 34 ont au moins un C ; 19 critères n'ont aucun A.** Le jeu est solide sur l'information (interface), la lisibilité des silhouettes et le détail des bâtiments phares (Mall) ; il est **le plus loin d'Anno / SimCity sur la lumière (1,43), la profondeur et l'atmosphère (1,40) et la vie animée (1,40)**. Ce sont précisément les groupes qui font « rendu magnifique » chez Anno.

| Groupe | Note pondérée (sur 3) |
|---|---|
| A Silhouette et lisibilité | 2,11 |
| B Échelle et proportions | 1,92 |
| C Matériaux et textures | 2,02 |
| **D Lumière et ombres** | **1,43** |
| **E Profondeur et atmosphère** | **1,40** |
| **F Vie et animation** | **1,40** |
| G Densité de détails | 1,97 |
| H Cohérence de style | 1,63 |
| I Interface | 2,00 |
| J Couleur et palette | 1,67 |

Par capture (pondérée) : ferme extérieure 2,02 et rue proche 2,03 sont les meilleures ; **port proche 1,17, usine extérieure 1,32 et port large 1,34 sont les pires**.

## 1. Conditions de prise de vue (à connaître pour juger)

- Jeu : `wall-street-empire/city.html` du dépôt (build du 24/12 à 09:57, 24 Mo), servi par `python3 -m http.server` sur le port 8765. **L'arbre de travail contenait d'autres modifications non commitées par d'autres agents** (`game.template.html`, `build.py`, `chantier.js`) : ces captures montrent le build existant, pas ces modifications.
- Playwright headless Chromium (swiftshader), **1280 x 800, dpr 1**. Partie « Round », départ « ville de 100 000 habitants », jour 7 de l'an 1, trésorerie 5 Md$ (test), bâtiments posés pour la prise de vue : usines f2 et f3, entrepôt, fermes de blé, bovins et poulets (port, ferme), supermarché.
- Capture 12 = fiche d'un supermarché ; 13 (bonus, `brut/13_interface_finances_bonus.jpg`) = Finances. Les 12 images annotées sont dans `wall-street-empire/assets/_apercus_jeu/ecart_aaa/` (rouge = écart, orange = moyen, vert = point fort ; codes = critères de la grille). Les 12 images brutes sont dans `ecart_aaa/brut/`.
- **Limite majeure** : le headless de ce poste tourne à ~4,5 images/s (mesuré). Les mesures d'animation (F1) sont **sous-estimées** ; les « 0,0 % » de la ferme, de l'usine et des intérieurs sont **[HYPOTHESE] à confirmer hors headless** (sur le Mac). La ville proche (2,9 %) prouve que le moteur anime bien ce qu'il anime.

## 2. Les 12 captures

| # | Fichier | Zoom / contenu | Mesures clés (zone carte) |
|---|---|---|---|
| 01 | `01_ville_large_annote.jpg` | zoom 0,42, Mall et quartiers | plage dynamique 0,61 ; neutres 59 % ; plats 10 % ; animés 0,3 % |
| 02 | `02_ville_centre_annote.jpg` | zoom 0,8, esplanade du Mall | plage 0,70 ; neutres 62 % ; animés 1,0 % |
| 03 | `03_ville_rue_proche_annote.jpg` | zoom 1,4, passants et façades | plage 0,65 ; plats 34,5 % (parvis) ; animés 2,9 % ; passant = 25 px |
| 04 | `04_usine_ext_annote.jpg` | zoom 1,2, usines f2/f3 + entrepôt | plage 0,50 ; plats 16 % ; animés 0,0 % |
| 05 | `05_ferme_ext_annote.jpg` | zoom 1,0, ferme de bovins 6 x 6 | plage 0,66 ; S > 0,6 : 8 % ; plats 4 % ; animés 0,0 % (à confirmer) |
| 06 | `06_port_large_annote.jpg` | zoom 0,45, terminal à conteneurs | plage 0,49 ; plats 42 % ; neutres 67 % ; animés 0,1 % |
| 07 | `07_port_proche_annote.jpg` | zoom 1,4, dalle et conteneurs | plage 0,52 ; plats 45 % ; neutres 81 % ; animés 0,0 % |
| 08 | `08_interieur_ferme_annote.jpg` | onglet Intérieur, ferme de bovins | 56 % de pixels sombres (fond uni) ; fenêtre 47 % de l'écran |
| 09 | `09_interieur_usine_annote.jpg` | onglet Intérieur, usine | S > 0,6 : 38 % ; fenêtre 89 % de l'écran |
| 10 | `10_usine_immersive_annote.jpg` | « Entrer dans l'usine » (plein écran) | S > 0,6 : 24 % ; plage 0,62 |
| 11 | `11_interface_produits_annote.jpg` | fenêtre Produits | tableau Local / Moyenne / Pondération, camemberts |
| 12 | `12_interface_fiche_annote.jpg` | fiche d'un supermarché | comparaison de fournisseurs ; fenêtre 57 % de l'écran |

## 3. Notation critère par critère

A = AAA, B = acceptable, C = insuffisant, `·` = non applicable à cette capture. Note = moyenne sur 3 (non pondérée) ; ★ = critère Anno.

| ID | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | Note | A/B/C |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | B | A | A | C | A | B | B | B | B | B | · | · | 2.20 | 3/6/1 |
| A2 | B | · | · | · | · | B | · | · | · | · | · | · | 2.00 | 0/2/0 |
| A3 | B | A | B | B | B | B | B | · | · | · | · | · | 2.14 | 1/6/0 |
| B1 ★ | B | A | A | C | C | C | C | B | B | B | · | · | 1.80 | 2/4/4 |
| B2 | B | B | A | C | B | C | C | B | B | B | · | · | 1.80 | 1/6/3 |
| B3 | B | B | A | B | A | B | B | · | · | · | · | · | 2.29 | 2/5/0 |
| B4 | B | B | B | C | A | C | C | A | B | B | · | · | 1.90 | 2/5/3 |
| C1 ★ | B | A | A | B | A | B | B | A | B | B | · | · | 2.40 | 4/6/0 |
| C2 ★ | C | B | B | C | B | C | C | B | B | B | · | · | 1.60 | 0/6/4 |
| C3 | B | B | B | B | A | B | C | A | B | B | · | · | 2.10 | 2/7/1 |
| D1 | C | C | B | C | B | C | C | C | C | B | · | · | 1.30 | 0/3/7 |
| D2 | C | C | B | C | B | C | C | B | C | B | · | · | 1.40 | 0/4/6 |
| D3 | B | B | B | C | B | C | C | B | B | B | · | · | 1.70 | 0/7/3 |
| D4 ★ | C | C | C | C | C | C | C | C | C | C | · | · | 1.00 | 0/0/10 |
| D5 ★ | B | B | B | C | A | C | C | B | B | B | · | · | 1.80 | 1/6/3 |
| E1 | C | C | C | C | C | C | C | · | · | · | · | · | 1.00 | 0/0/7 |
| E2 ★ | C | C | C | C | C | C | C | · | · | · | · | · | 1.00 | 0/0/7 |
| E3 ★ | · | · | · | · | · | B | · | · | · | · | · | · | 2.00 | 0/1/0 |
| F1 | C | B | B | C | C | C | C | C | · | C | · | · | 1.22 | 0/2/7 |
| F2 ★ | · | · | · | C | C | C | C | B | B | B | · | · | 1.43 | 0/3/4 |
| F3 ★ | · | · | · | C | B | B | C | B | B | B | · | · | 1.71 | 0/5/2 |
| F4 ★ | C | C | C | C | C | B | C | C | C | C | · | · | 1.10 | 0/1/9 |
| F5 | C | B | · | · | · | · | · | · | · | · | · | · | 1.50 | 0/1/1 |
| G1 ★ | B | A | A | C | B | C | C | A | B | B | · | · | 2.00 | 3/4/3 |
| G2 | A | B | C | B | A | C | C | · | · | · | · | · | 1.86 | 2/2/3 |
| G3 ★ | B | B | B | B | A | C | · | · | · | · | · | · | 2.00 | 1/4/1 |
| H1 | B | B | B | B | A | B | B | B | B | B | B | · | 2.09 | 1/10/0 |
| H2 ★ | · | · | · | C | B | · | · | B | C | C | · | · | 1.40 | 0/2/3 |
| I1 | B | · | · | · | · | · | · | · | · | · | B | B | 2.00 | 0/3/0 |
| I2 | · | · | · | · | · | · | · | · | · | · | B | A | 2.50 | 1/1/0 |
| I3 | · | · | · | · | · | · | · | B | C | · | B | C | 1.50 | 0/2/2 |
| I4 | B | · | · | · | · | · | · | · | · | · | B | · | 2.00 | 0/2/0 |
| J1 | B | C | B | A | A | C | C | B | C | B | · | · | 1.80 | 2/4/4 |
| J2 ★ | B | B | B | B | B | C | C | B | C | C | · | · | 1.60 | 0/6/4 |

### Valeurs mesurées derrière les notes

| Critère | Mesure (captures 01 à 07, zone carte) | Lecture |
|---|---|---|
| A3 contraste | écart-type de luminance : 0,185 / 0,211 / 0,200 / 0,164 / 0,199 / 0,172 / 0,173 | seule la capture 02 atteint A (≥ 0,21) |
| D3 plage dynamique (p95 − p5) | 0,61 / 0,70 / 0,65 / 0,50 / 0,66 / 0,49 / 0,52 (intérieurs 0,72 / 0,72 / 0,62) | aucune capture n'atteint 0,80 : pas de vrais noirs (p5 = 0,22 à 0,34 en ville) |
| G2 blocs plats | 10,2 / 16,6 / 34,5 / 16,3 / 4,3 / 41,8 / 45,4 % | le port est vide de contenu (42 à 45 %) ; le parvis du Mall (03) compte comme plat mais est un lieu de vie |
| J1 neutres / vifs (S > 0,6) | 59 / 62 / 51 / 38 / 8 / 67 / 81 % ; vifs 0,4 / 0,6 / 0,7 / 0,4 / 8,1 / 1,2 / 2,0 % ; intérieurs 8, 9, 10 : vifs 17, 38, 24 % | **ville grise, intérieurs et fermes saturés : deux palettes qui se battent** |
| F1 pixels animés en 0,5 s | 0,3 / 1,0 / 2,9 / 0,0 / 0,0 / 0,1 / 0,0 % | seuil A = 4 % ; headless lent, à refaire hors headless |
| C1 arêtes (indicatif, toute la capture) | 26,5 / 16,5 / 9,0 / 10,8 / 22,5 / 11,6 / 8,2 % | C1 noté à l'oeil sur les bâtiments ; la mesure globale est abaissée par les zones plates |
| Code | `tilt`, `haze`, `brume`, `bloom`, `dayNight`, `isNight` : **0 occurrence** dans `game.template.html` ; `vignette` : 13 occurrences, celles lues sont des vignettes de produit ou d'interface, aucune un effet de bord d'écran | E1, E2, D4 : C **par construction**, pas par accident |

## 4. Les 10 plus grands écarts, classés

Classement : poids Anno (★) d'abord, puis visibilité immédiate sur une capture normale, puis nombre de captures touchées. « Voie » = où le corriger : **Blender** (sprites), **code** (rendu, agents, simulation), **réglage** (paramètre, gradeur, CSS). Effort : S ≤ 1 jour, M 2 à 5 jours, L > 1 semaine.

### 1. Aucune profondeur ni atmosphère : monde plat, net partout (E1 C, E2★ C, D3 C)
- **Preuve** : 01 à 07, netteté uniforme du haut au bas ; aucun voile avec la distance ; plage dynamique 0,49 à 0,70 ; 0 occurrence de `tilt`, `haze`, `bloom` dans le code.
- **Référence** : SimCity 2013 (flou haut et bas renforcé au zoom, effet maquette) ; Anno (perspective atmosphérique, vue éloignée soignée).
- **Voie** : **code / réglage**. Post-traitement du canevas carte : copie floutée à demi-résolution mélangée par un masque (bandes haut et bas, force liée au zoom), voile bleuté croissant avec la distance, vignettage doux, courbe de contraste pour descendre les noirs (p5 ≤ 0,1). Coût CPU faible (une seule passe, copie réduite). Aucune retouche de sprite. **Effort S à M. Gain : le plus gros rapport effet / coût de toute la liste.**

### 2. Aucune lumière : ni heure dorée, ni nuit, ni fenêtres allumées (D4★ C, D5★ C partiel)
- **Preuve** : jour 7 comme jour 300, même éclairage plat ; seules les vitrines chaudes du Mall sont cuites dans le sprite ; aucune occurrence de cycle jour/nuit dans le code (`PARITE_SIMCITY_CAPITALISM.md` ligne S19 le confirmait déjà).
- **Référence** : Anno (lumière dorée, ambiance), SimCity (fenêtres qui s'allument selon la vie des habitants).
- **Voie** : **code** pour le cycle (teinte multiplicative selon l'heure du jeu, aube dorée, nuit bleutée), **Blender** pour un **calque d'émission** par sprite (fenêtres, lanternes, hauts fourneaux), rendu en même temps que le sprite. **Effort M (cycle) puis L (émission sur le catalogue).**

### 3. Les bâtiments et les arbres ne portent pas d'ombre au sol (D1 C, D2 C)
- **Preuve** : 01, 02, 04, 06, 07 : aucune ombre portée de bâtiment, arbres en simple tache ronde ; seuls les passants du Mall (03) ont une ombre de contact, preuve que le moteur sait faire. Effet « autocollant » (I5 de `LISTE_AMELIORATIONS_VISUELS.md`).
- **Référence** : Anno, SimCity, AoE IV.
- **Voie** : **Blender** (calque d'ombre séparé par sprite ; le dossier `assets/factory_hd/ombres/` existe déjà) + **code** (projeter selon l'heure, adoucir le bord). Occlusion de contact de 12 % au pied des murs. **Effort M.**

### 4. Un monde sans ouvriers ni activité : sites morts (F1 C, F2★ C, F3★ C, F4★ C, B1★ C sur 4 à 7)
- **Preuve** : 04 (usines), 05 (ferme), 06 et 07 (port) : aucun humain, aucun camion qui charge, aucune fumée sur les cheminées ; 0,0 % de pixels animés (à confirmer hors headless). Les rues de la ville (01, 02) n'ont pas de piéton hors du parvis du Mall.
- **Référence** : Anno (ouvriers visibles, bâtiments animés avec aléa, chaînes de production lisibles).
- **Voie** : **code** (agents piétons sur les trottoirs, camions entre ferme / usine / port selon la production réelle, particules de fumée liées à `c.out`) + **Blender** (acteurs en 8 directions : `humains_acteurs.py`, 3 à 6 métiers, cycles de travail). **Effort L, mais à découper : fumée et camions d'abord (S), ouvriers ensuite.**

### 5. Lots et dalles vides, usines minuscules sur de grands terrains (G2 C, B4 C, G3 C)
- **Preuve** : 06 et 07 : 42 à 45 % de blocs plats ; 04 : trois petits hangars et un entrepôt sur un terrain où le lot d'asphalte voisin est vide (marquage seul). `LISTE_AMELIORATIONS_VISUELS.md` I7 le notait déjà (« grandes dalles d'asphalte uniformes »).
- **Référence** : Anno (parcelles pleines de détails narratifs), Cities: Skylines (densité partout).
- **Voie** : **Blender** (kit de props de lot : conteneurs empilés, citernes, hangars, camions, palettes) + **code** (remplissage procédural des lots selon le type de site). **Effort M à L.**

### 6. La ville ne se construit pas sous les yeux (F5 C)
- **Preuve** : 1 grue et 1 échafaudage sur 200 bâtiments environ (01, 02), soit < 1 % ; la croissance est une apparition, pas un chantier. Demande explicite de Rémy (« voir des chantiers en cours de construction »).
- **Référence** : SimCity, Anno, Skylines.
- **Voie** : **code** (état « chantier » en 3 phases avant chaque densification, avec durée visible) + **Blender** (gabarits de chantier par emprise ; `tools/sprites_procedural/chantier.js` existe déjà). **Effort M.**

### 7. Deux palettes qui se battent : ville grise, intérieurs et fermes très saturés (J1 C, J2★ C)
- **Preuve** : ville 01 à 03 : 51 à 62 % de pixels gris neutres, saturation moyenne 0,09 à 0,12 ; usine immersive 10 : 24 % de pixels très saturés, pelouse 09 : 38 % ; le port 07 : 81 % de gris.
- **Référence** : Anno (palette harmonisée, couleurs chaudes), SimCity (sursaturation douce), Civ VI.
- **Voie** : **réglage** (gradeur de saturation du build : courbe plus riche en ville, dominante chaude, vert désaturé dans les intérieurs pour respecter la charte). **Effort S, gain immédiat sur toutes les captures.**

### 8. Patine, matières et variété : des clones lisses (C2★ C, C1, A1 C pour les usines)
- **Preuve** : 04 : `f2` et `f3` partagent le même sprite (`AUDIT_ESTHETIQUE.md` : « Grande usine (f3) → usine_moyenne_f2 ») ; surfaces lisses de l'asphalte du port ; peu de traces d'usage.
- **Référence** : Anno (petits détails narratifs, aléa).
- **Voie** : **Blender** (variantes par bâtiment, 3 traces d'usage minimum, textures de salissure, sprites f2 / f3 distincts). **Effort L.** Cadre : § « Cap Anno » 3 et 6 de la grille.

### 9. Eau et conteneurs du port : motif d'écailles et voxels flous (E3★ B, C3 C à zoom 1,4)
- **Preuve** : 06 : l'eau est un motif d'écailles sans reflet ; 07 : conteneurs en blocs flous (définition < 0,6 pour plusieurs sprites du port dans `AUDIT_ESTHETIQUE.md`).
- **Référence** : Anno (eau et ports soignés), Skylines.
- **Voie** : **code** (shader d'eau : reflets du ciel, écume au quai, sillage des navires, mouvement lent) + **Blender** (conteneurs re-rendus à 396 px par case, textures de tôle ondulée). **Effort M.**

### 10. Intérieur et extérieur ne racontent pas le même bâtiment ; fenêtres qui mangent l'écran (H2★ C, I3 C, T1)
- **Preuve** : 04 vs 09 : dehors, de petits hangars à cheminée ; dedans, une grande halle avec bureau vitré et quais. 09 : la fenêtre couvre 89 % de l'écran, 12 : 57 % ; 08 : fond bleu nuit uni sans lieu (56 % de pixels sombres).
- **Référence** : Anno (même bâtiment partout), Capitalism Lab (la carte reste libre).
- **Voie** : **Blender** (sprite extérieur dérivé de la scène intérieure : mêmes volumes, quais, cheminées) + **réglage CSS** (fenêtre latérale ≤ 40 %, fond de scène = carte floutée au lieu d'aplat bleu nuit). **Effort M.**

## 5. Ce qui est déjà au niveau (à ne pas casser)

- **Passants du Mall (02, 03)** : 25 px pour 1,75 m (ratio 1,25 : A), ombre de contact, poses variées, poussettes, achats : c'est le niveau Anno/SimCity. À étendre à tout le jeu (écart n° 4).
- **Ferme de bovins (05)** : toit, citerne, balles, clôtures, animaux dispersés, camion à quai : C1 A, G1 B.
- **Interface d'achat (12)** : comparaison de fournisseurs (Livré / Qualité / Délai / Fret) et prix de marché : A sur I2, au niveau Capitalism Lab ; tableau Local / Moyenne (11) : B, avec un camembert « Production » vide à corriger.
- **Silhouettes (A1)** : Mall, hôpital, tours, parking : lisibles à tout zoom.

## 6. Limites de cet audit

- 12 captures d'un début de partie, jour 7 : pas de nuit (elle n'existe pas), pas de saison, ville peu construite hors centre.
- Headless à 4,5 images/s : F1 sous-estimé. D1, D2, D5, F2, F3, F4, G1, G3 sont des [ŒIL] sur capture et crop, étiquetés ainsi.
- **Les seuils ne sont pas calibrés sur des captures de SimCity, Anno ou Civilization** (aucune image sous droit n'a été téléchargée) : les A/B/C sont des classements internes, pas des mesures de distance à Anno. Prochaine étape utile : Rémy prend 12 captures de ses références à 1280 x 800, on les passe dans `metriques_aaa.py` et on recale les seuils.
- Fermes de poulets et de blé, Mall intérieur, aéroport, marina, mines : non captés ici (hors des 12 contextes demandés).

## 7. Reproduire

```
cd <racine du dépôt> && python3 -m http.server 8765 --bind 127.0.0.1 &
NODE_PATH=$(npm root -g) node tools/factory_ai/ecart_aaa/capture_12.js     # écrit brut/*.png (puis conversion .jpg q90)
python3 -I tools/factory_ai/ecart_aaa/annoter.py                           # *_annote.jpg
python3 -I tools/factory_ai/metriques_aaa.py wall-street-empire/assets/_apercus_jeu/ecart_aaa/brut/02_ville_centre.jpg --carte
```
