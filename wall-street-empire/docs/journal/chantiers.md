# Chantiers animés : la ville qui construit (interrupteur `?chantiers=1`)

Demande de Rémy : « On doit voir plus de travaux d'extension de la ville au fur et à mesure : des chantiers en cours de construction. Il faut que la ville vive. » Cible esthétique précisée : **Anno** (1800 / 2205), rendus riches en détails de métier.
Interrupteur : `city.html?chantiers=1`. **Éteint par défaut** : à n'allumer par défaut que si Rémy valide l'esthétique. Aucune durée de travaux ni aucun prix du jeu n'est modifié.

## 1. État des lieux (avant)
- Joueur : un bâtiment posé apparaît instantanément (animation de croissance de 600 ms). Seuls existants : les logements du promoteur (`c.works` : sprite `chantier_petit` ou bâtiment à 45 % + cadre orange + jauge), les paliers de boutique (`c.pal` : une petite jauge), le concasseur (`c.crb`).
- Ville (PNJ) : un lot bâti ou surélevé montre `chantier_petit` / `immeuble_en_construction` 6 jours (une case, sans ouvriers).
- Extension de la ville (`cityExtend`, bloc de 6 × 6 cases) : le bloc apparaît d'un coup, sans annonce ni travaux de voirie.
- Aucun ouvrier, engin, poussière ni circulation de chantier.

## 2. Ce que fait `?chantiers=1`
**Cinq étapes** par bâtiment (sprites Blender à la projection exacte du jeu, pente 0,500, dalle calée sur l'emprise) : 1 piquetage et clôture, 2 terrassement (fouille, talus, engin), 3 fondations (radier, ferraillage, attentes de poteaux), 4 structure béton (poteaux, planchers, échafaudage, monte-matériaux, grue à tour), 5 façade et finitions (remplissage, filet, goulotte à gravats, toit-terrasse), puis le bâtiment réel apparaît (nuage de poussière 2,4 s + animation de croissance existante).
- **Quatre tailles** de site (emprises 1, 2, 3, 4 cases) : `chantier_n{1..4}_e{1..5}` (20 sprites). Emprise rectangulaire : sprite carré au fond + cour de chantier dessinée sur les cases en trop (terre battue, clôture).
- **Animations légères** : ouvriers dessinés en canevas (portent, brouettent, martèlent, maçonnent, soudent avec étincelles, relevé du géomètre), pelleteuse (4 poses), toupie (tambour 2 poses), benne, **grue à tour** (12 caps, rotation lente, feu), poussière.
- **Profondeur** : le site est dessiné à la place du bâtiment (même case avant, même file `PB`), les grues et leurs chaînes après tout le bâti (`CH.flush`).
- **Avancement lié à la durée** :
  - travaux réels du jeu (promoteur `c.works`, paliers `c.pal`, concasseur `c.crb`) : `(jour − début) / (fin − début)` ;
  - bâtiments posés (joueur, rivaux) : le jeu n'a aucune durée de travaux → durée **visuelle** seulement (`c.sd`, `c.sdur`) : 1 case 20 j, 2 cases 30 j, 3 cases 45 j, 4+ cases 60 j (un jour = 2 s en Libre, 0,75 s en round : 1 case ≥ 15 s en round, 3 s par étape) ; **rien n'est retenu dans l'économie** : le bâtiment est déjà « fonctionnel » (économie inchangée) ;
  - chantiers de la ville (`c.cd`) : 20 j (maison), 40 j (immeuble), 60 j (≥ 6 étages) au lieu de 6 j.
  - **persistance** : `c.sd` et `c.sdur` sont enregistrés (champ facultatif `sv` de la case) et relus ; effacés à la fin du chantier.
- **Extension de la ville** : `cityExtend` enregistre le jour (3e élément de `cityExt`, ancien format accepté). Pendant 36 jours : voirie en pose (terre décapée, enrobé frais, cônes, rouleau compresseur) ; parcelles piquetées (piquets, cordeau, panneaux sans texte) ; les **deux prochains blocs** que la ville viabilisera sont annoncés (plate-forme décapée, cônes, piquets) autour du centre.
- **Chantiers d'ambiance** (re-audit) : sur ~50 % des lots viabilisés d'un bloc d'extension et ~22 % des lots des blocs annoncés, un petit chantier tourne 30 jours sur 70 (décalé par lot) ; ils disparaissent dès que la ville construit réellement sur le lot. Blocs annoncés plus lisibles : plate-forme de terre décapée contrastée, 5 cônes par case de voie, piquets et plaques de terre sur chaque lot.
- **Camions de chantier** : un utilitaire existant de la circulation (camion, fourgon, camionnette, pickup) est guidé vers un chantier actif (champ de distance par les routes, comme l'aéroport `c.ap`), sans nouveau véhicule.
- Exclus : routes, pylônes, câbles, pipelines, port, marina, chantier naval, fermes, extracteurs, éléments `part`.

## 3. Fichiers
- `tools/chantiers/blender_chantiers.py` : générateur Blender (`import bpy`, Cycles CPU 2 threads, `nice -n 10`, 20 samples + OIDN) → `assets/phase2_hd/chantier_*.png` (51 sprites) + `tools/chantiers/meta_chantiers.json` (losange, ancre, tailles). Déterministe ; `--only nom` pour un sprite.
- `tools/build.py` : lit le méta (emprises `P2_FP`, losanges, ancres des accessoires).
- `game.template.html` : bloc `CH` (avant `drawTileOf`), crochets `drawTileOf`, `drawOverlay`, passe 2 (`CH.cell`), `CH.flush` après `bFlush(1e9)`, `place()` (`CH.start`), `cityExtend` (jour), `carNext` (guidage), `signCollect` (pas d'enseigne pendant le chantier).
- `tools/tests/t160_chantiers.js` (14 contrôles), `tools/capture_chantiers.js` + `tools/chantiers/planche.py` (captures et planches).
- Captures : `assets/_apercus_jeu/chantiers/` (`planche_sequences.png` : 3 tailles × 5 étapes ; `planche_carte.png` : carte à 3 zooms, annonce de blocs, voirie en pose, ville).

## 4. Mesures
- Ouvriers agrandis ×1,4 (≈ 20 px, proche des piétons 3D) ; engins refaits (chenilles à galets, balancier et godet à dents, vérins ; toupie à tambour tronconique rayé, cabine à pare-brise incliné, roues rondes ; benne à nervures et ridelles) ; sites étalonnés plus chauds et plus saturés (`tools/chantiers/grade.py`, couleurs seulement, alpha et pente inchangés).
- Rendu : 60 chantiers à l'écran, médiane du temps de rappel `requestAnimationFrame` (Chromium headless, rendu logiciel, machine à 4 cœurs saturée, charge 30-39) : interrupteur éteint 399 / 261 / 226 / 212 ms, allumé 366 / 240 ms. Bruit de charge ≫ écart : **aucune régression mesurable** (les sites remplacent des bâtiments complexes ; les ouvriers sont des traits canevas). Mesure absolue impossible sur cette machine.
- Coût par case sans chantier : un test d'un octet (`MASK[i]`) dans la passe 2, rien d'autre ; interrupteur éteint : un booléen testé.

## 5. Limites connues (honnêtes)
- **Esthétique non validée** : la palette des sprites reste plus claire et plus sobre que la cible Anno (peu de couleurs, pas de brique ni de bois patiné) ; ouvriers de 14 px (lisibles au zoom ≥ 0,8, des points en dessous). C'est à Rémy de juger ; relecture indépendante demandée.
- Le sprite de l'étape 5 est un bloc générique (silhouette du bâtiment final non reprise : demanderait un rendu Blender par bâtiment) ; le nuage de poussière masque le raccord. Palette encore plus sobre qu'Anno (pas de brique ni de bâches colorées dans les sites).
- Les chantiers d'ambiance ne sont pas des bâtiments : décor pur, ne se sauvegardent pas.
- Les emprises ≥ 5 cases (solaire, centre de données) sont dessinées avec un site 4 cases au fond et une cour ; pas de grue sur les 1 × 1 sauf logements du promoteur.
- Travaux « sur bâtiment existant » (paliers, étage du promoteur) : simple échafaudage, ouvriers et grue de toit dessinés en canevas, pas de séquence en cinq étapes.
- Sprites de grue : 12 caps seulement (rotation par paliers de 30°).
- Camions de chantier : guidage par routes, ils repartent ensuite dans la circulation (pas d'arrêt animé devant le site).

## Carte doublée, gisements et corrections après audit (30 décembre)
- (Remplacée le jour même par la carte carrée 142 × 142 : `carte_carree.md`.) Carte 100 × 200 (`N` = 100, `NY` = 200) : tout l'ajout est au sud, `idx = y * N + x` inchangé ; anciennes sauvegardes complétées par `genSud()`.
- Gisements : tuiles `ta_gm_<minerai>_<0..3>` (`tools/teinter_gisements.py`), sol continu et bords fondus peints dans `gtBake`.
- Chantiers bas : `chantier_n*_b4` / `_b5` (deux niveaux, sans grue) pour tout ce qui n'est pas dans `HAUT` ; équipements de `OUVERT` arrêtés aux fondations ; aucune ferme, mine ou puits en chantier.
- La grue est dessinée avec son site, dans le tri du bâti (plus de couche finale).
