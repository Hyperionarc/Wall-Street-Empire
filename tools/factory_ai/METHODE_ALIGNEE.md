# Méthode « sprites alignés sur le jeu » (pilote du 2026-12-13)

Directive du patron : « de la génération d'image sous contrainte du jeu, et que tout s'imbrique parfaitement ».
Principe : **le jeu fixe la géométrie, le modèle d'image ne fixe que la matière**. Rien n'est jugé à l'œil : chaque règle ci-dessous a un énoncé, un seuil chiffré, un script qui la mesure et le résultat réel de ce script.

Pilote : `fpig_6x6` (ferme de cochons 6×6, à plat), `usine_petite_f1`, `eolienne`. Sorties : `assets/phase2_hd_cloud/pilote/` (aucun sprite existant n'est remplacé).
Planche dans le jeu : `assets/phase2_hd_cloud/pilote/_apercus/pilote_aligne.png`. Mesures complètes : `_apercus/regles_mesurees.md` / `.json`.

## 1. Chaîne

```
game.template.html + build.py ──extraire_contrat.py──▶ contrat_jeu.json      (seule source de géométrie)
contrat_jeu.json ──scenes_pilote.py / gabarit_iso.py──▶ gabarit (volumes simples, projection du jeu, sol plat de zéro épaisseur)
gabarit ──FLUX.2 klein 4B, mode édition (image=) + prompts_pilote.py──▶ rendu brut          (pilote_gen.py)
rendu brut ──pilote_final.py (détourage géométrique)──▶ sprite PNG palette + ancres.json + _meta/
sprite ──verifier_regles.py (R1…R15)──▶ CONFORME / REJETÉ        ; pilote_choisir.py : ne garde que les conformes
sprites ──test_imbrication.py / imbrication.py──▶ raccords (trous de sol, recouvrement, niveau du sol, centre)
sprites ──apercu_jeu.py + apercu_jeu.js (Playwright, copie de test hors dépôt)──▶ captures dans le jeu ──planche_pilote.py──▶ planche
```
Tout d'un trait : `nohup ./pilote_tout.sh > travail/pilote/tout.log 2>&1 &` (CPU, en arrière-plan).

Blender n'est pas installé sous Linux (`blender/` ne sert que sur le Mac) : le gabarit est calculé en Pillow/numpy, avec la **même formule** que le jeu (`iso = (x, y) => ({ x: (x − y)·TW/2, y: (x + y)·TH/2 })`).

## 2. Le contrat de jeu (`contrat_jeu.json`, extrait par `extraire_contrat.py`)

Aucune valeur n'est écrite à la main : le script lit le code du jeu et échoue si un motif a disparu (le contrat ne peut donc pas dériver en silence). Le générateur et les contrôleurs ne lisent que ce fichier (`contrat.py`).

| Champ | Valeur extraite | Source (dans le contrat : `source`) |
|---|---|---|
| Projection | TW = 132, TH = 66 → **pente 0,5**, angle 26,565° | `game.template.html` ligne 1853 (`TW`, `TH`) et `iso()` |
| Case | losange 132 × 66 px ; parcelle n×m cases = losange de (n+m)·66 px de large | idem |
| Métrage | étage de 3,3 m = 26,7 px → **8,091 px par mètre de hauteur** ; caméra 2:1 (30°) → **1 case = 9,99 m ≈ 10 m** | `FARM_M` (commentaire) ; `HA_CASE` (150 m, barème économique : **incompatible avec les pixels, non utilisé** : noté dans le contrat) |
| Emprises | 56 types (f1 1×1, wind 1×1, élevages 2×2 par défaut…) ; **fermes extensibles de 2 à 100 cases de côté** | `FP_BAREME`, `FARM_MAX` (passe 88) |
| Ancrage | le jeu cale chaque sprite sur la **rangée la plus large** (`_diamond`) ; centre de case = centre de cette rangée ; échelle k = TW·(w+h)/2 / largeur du losange | `build.py` `_diamond`, `p2Fit` |
| Niveau du sol | z = 0 au centre du losange ; rien sous l'arête basse (`sprFit`, passe 57) | `game.template.html` ligne 25684 |
| Écrasement | si la pente mesurée est dans ]0,52 ; 0,9[ le build écrase lui-même le sprite de 0,5/pente | `build.py` `_sy` |
| Recouvrement | pente 0,44–0,58, débord ≤ 3 %, décentrage ≤ 0,08, épaisseur de sol 0 | `asset_qa.py` |
| Profondeur | d = x + y croissant, puis x décroissant | `game.template.html` (`cand.sort`) |
| Lumière | haut-gauche, ombre vers le bas-droite | `batch.py` (`ombre_auto`) |
| Hauteurs | plus haut sprite du jeu : 1,47 case au-dessus du sommet haut du losange (centrale nucléaire) ; référence mesurée par type | `assets/phase2_hd/*.png` |
| Miroir du build | liste `P2_FLIP` (dont `eolienne`) : le fichier livré doit être **pré-miroité** | `build.py` ligne 419 |
| PROC_META | `build.py` impose à `fpig` le losange de `meta.json` : **un nouveau sprite `fpig` doit retirer cette entrée** (fait dans la copie de test) | `build.py` ligne 472 |

Limite assumée : le contrat donne 1 case = 10 m pour **dessiner**, alors que le barème économique du jeu dit 150 m. Le jeu n'est pas métriquement cohérent sur ce point ; la planche suit les pixels (étage 3,3 m = 26,7 px).

## 3. Règles vérifiées (résultats du 2026-12-13, pilote : 3 sprites + démo porcs)

Chaque ligne : énoncé · seuil · test (`verifier_regles.py`, fonction/code) · **mesure réelle** sur les sprites pilotes (fpig_6x6 / usine / éolienne) · verdict. Sprites « avant » mesurés avec le même script.

| Code | Énoncé | Seuil | Mesure après (fpig/usine/éol.) | Mesure avant | Verdict |
|---|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0,5 ± 0,03 | 0,500 / 0,500 / 0,500 | fchicken 0,797 ; fpig grande échelle 0,742 ; usine cloud 0,616 (Mac 0,67) ; éolienne cloud 0,726 | OUI |
| R2 | largeur du losange = emprise (w+h)/2 × largeur de case déclarée | ± 2 % | 959/960 px ; 704/704 px ; 420/420 px | non mesurable (pas de largeur déclarée) | OUI |
| R3 | rapport largeur/hauteur du losange = 2 | 2 ± 0,06 | 1,998 / 1,994 / 1,991 | fchicken 1,15 ; fpig g.é. 1,08 ; usine cloud 1,39 ; éolienne cloud 1,32 | OUI |
| R4 | sol sans épaisseur : aucune colonne ne dépasse l'arête basse | épaisseur ≤ 1,5 px, 0 colonne | 0,5 px, 0 colonne (×3) | fchicken 153 px ; fpig g.é. 170 px ; usine cloud 58 px ; éolienne cloud 37 px | OUI |
| R5 | aucun pixel au-delà des pointes gauche/droite | 0 px | 0 (×3) | usine Mac : 283 px ; éolienne Mac : 1808 px ; éolienne cloud : 124 px | OUI |
| R6 | sprite centré, non coupé | décentrage ≤ 0,08, 0 px au bord | 0,000 (×3) | — | OUI |
| R7 | ancre = pointe basse du losange | ± 2 px | 0,5 / 0 / 0 px | — | OUI |
| R8 | hauteur du plus haut volume = gabarit | ± 3 % de la largeur du losange | écart 0 px (fpig, usine, éolienne) | — | OUI |
| R9 | hauteur ≤ plus haut sprite du jeu | ≤ 1,47 case | 0,05 / 0,41 / 1,38 | — | OUI |
| R10 | silhouette = silhouette du gabarit (IoU) | ≥ 0,90 | 0,995 / 0,989 / 0,943 | — | OUI |
| R11 | lumière haut-gauche : faces gauches plus claires que faces droites | rapport ≥ 1,03 | 2,4 / 1,95 / sans objet | — | OUI |
| R12 | losange entièrement rempli | ≥ 99,5 % | 100 % / 99,99 % / 99,89 % | — | OUI |
| R13 | flanc du rendu brut FLUX (avant correction) | ≤ 3 % (> 0,5 % = corrigé par découpe) | 0,00 % / 0,89 % / 1,62 % | — | OUI |
| R14 | poids du PNG | ≤ 150 Ko (170 Ko si ≥ 3 cases) | 134 / 64 / 29 Ko | usine Mac 293 Ko ; fpig Mac 234 Ko | OUI |
| R15 | PNG palette ≤ 256 couleurs | ≤ 256 | 256 / 214 / 228 | — | OUI |
| P1 | échelle des porcs = 1,6 m × px/m du contrat | ± 15 % | 17,1 px pour 15,7 px attendus (+9 %) | — | OUI |
| P2 | aucun chevauchement visible entre porcs | 0 paire | 0 | — | OUI |
| P3 | distance minimale entre porcs | ≥ 1,6 m | 2,71 m | — | OUI |
| P4 | effectif affiché | 65 à 100 | 69 | — | OUI |
| I1–I11 | imbrication ferme 6×6 + route + usine + éolienne (voir §4) | voir §4 | 11 / 11 | « avant » : 2 / 11 | OUI |

Règles de génération, vérifiées par mesure :
- **Le gabarit en image de référence impose la géométrie** : sur 6 rendus (3 sprites × 2 seeds), IoU de silhouette 0,87 à 0,995 ; sommet identique au gabarit à 0 px (fpig, usine). Un rendu par seed : sorties conformes = 4 sur 6 ; les 2 rejetés par le script : usine seed 143 (R13 : 6,1 % de flanc brut) et éolienne seed 143 (R10 : IoU 0,869, pales hors gabarit). **Seuls les conformes sont gardés** (`pilote_choisir.py`).
- **La phrase « sol plat d'épaisseur nulle » du prompt est inutile** : contrôle négatif (même prompt sans cette phrase, seed 143) : flanc brut **0,00 %**, IoU 0,995, comme avec la phrase. C'est le gabarit (sol plat sans épaisseur) qui supprime la couche géologique, pas le texte. (Ancienne hypothèse « écrire la phrase anti-flanc » : réfutée.)
- **Fond magenta d'incrustation : à éviter.** Mesure sur le même gabarit d'usine, mur droit : G = 48 avec fond magenta contre G = 73 avec fond gris neutre (R, B identiques) : le magenta teinte les matières en violet. Fond retenu : gris clair neutre (205) ; blanc pour la ferme.
- **Le fond n'est pas uniforme** (dégradés, ombre portée sur le fond, dalle de la même couleur que le fond) : le détourage géométrique (losange exact du contrat + silhouette du gabarit dilatée de 10 px + fond estimé par lissage) a donné 0 pixel sous les arêtes basses sur 3 sprites sur 3.

Temps mesurés (CPU 4 cœurs, 4 pas) : chargement unique à froid de l'encodeur de texte 491 s (disque froid ; ~20 s ensuite), transformeur 26 s ; rendu **152–224 s** (fpig 6×6, 1024×640), **148–173 s** (usine 768×704), **108–130 s** (éolienne 512×864) ; finalisation + contrôle < 10 s par sprite ; construction des deux copies du jeu ≈ 4 min (une fois par lot). Soit **≈ 5 à 6 min par sprite avec 2 seeds**.

## 4. Test d'imbrication (`test_imbrication.py`, `imbrication.py`)

Pose les sprites comme le jeu (formule `iso`, calage sur la rangée la plus large, échelle TW·(w+h)/2/largeur, écrasement `sy` du build) : ferme 6×6 | 6 cases de route (tuile `route_droite_ne` du jeu) | usine et éolienne de l'autre côté ; sur 2× pour mesurer au demi-pixel.

| Code | Règle | Seuil | Après | Avant (sprites cloud actuels, calage réel du jeu lu dans `city.html`) |
|---|---|---|---|---|
| I1 | trou de sol (px du losange théorique non couverts) | ≤ 0,5 % | 0,029 % | 4,45 % (NON) |
| I2 | recouvrement de sol entre sprites voisins | 0 px | 0 px | 734 px (NON) |
| I3, I6, I9 | débord sous les arêtes basses (par sprite) | ≤ 1,5 % | 0 / 0 / 0 % | fpig 3,0 % ; usine 59,7 % ; éolienne 71,8 % (NON) |
| I4, I7, I10 | niveau du sol (sommet bas vs théorique) | ± 2 px | −0,02 / −0,52 / −0,52 px | +2,1 ; +28,6 ; +39,6 px (NON) |
| I5, I8, I11 | centre du losange vs centre de case | ± 2 px | ≤ 0,27 px | ≤ 1,1 px (OUI) ; éolienne 22 px (NON) |

Verdict : après 11/11, avant 2/11. Planche : `_apercus/imbrication_apres.png` et `imbrication_avant.png`.
Lumière cohérente entre voisins : R11 (rapport faces gauche/droite ≥ 1,03) sur chaque sprite ; la lumière est celle du gabarit (haut-gauche), pas redemandée au modèle.
Non vérifié : ombres portées sur la case voisine (les sprites cuisent leur ombre dans leur propre losange : aucune ombre ne franchit l'arête, R5 = 0).

## 5. Rendu dans le jeu

`apercu_jeu.py` fabrique deux copies du jeu hors dépôt (build.py du jeu, `WSE_HD_DIR`) ; `apercu_jeu.js` (Playwright, chromium, `--use-gl=swiftshader`) y place ferme, route, usine, éolienne et prend la capture (`page.evaluate`). Planche : `pilote_aligne.png` (avant | après). Dans la copie « après », la ferme est une emprise 6×6 (`TYPES.fpig.w = h = 6`) et le dessin vectoriel des bêtes du jeu est coupé (les porcs sont dans le sprite de démo).
Constat dans le jeu : l'avant montre le flanc de terre et des sprites trop grands pour leur case ; l'après est posé à plat, arêtes sur la grille.

## 6. Ce qui reste hypothèse ou limite (non vérifié)

- **Correction par écrasement/cisaillement** (`corrige_geometrie.py`) : ramène la pente à 0,500 (usine cloud 0,616 → 0,500 ; fchicken 0,797 → 0,500) mais ce chiffre est trivial (la découpe impose la pente) et le flanc épais n'est PAS résolu (colonnes en flanc : 502 et 791 restantes). **Hypothèse : mauvaise méthode pour les sprites hérités ; régénérer avec gabarit.** Elle n'a jamais été déclenchée dans le pilote (0 rendu sur 6 hors tolérance).
- Seulement 3 sprites carrés et une ferme carrée testés : les emprises rectangulaires (w ≠ h, ex. 2×1) ne sont pas essayées ; `build.py` y détecte mal le losange (commentaire du build sur `PROC_META`).
- Personnages, véhicules, bêtes, tuiles de sol, intérieurs : le contrat n'a pas de règle d'ancrage « losange » pour eux ; non couverts par ce pilote.
- Le jeu pose lui-même ses bêtes vectorielles et ne lit pas les porcs du sprite : la démo coupe ce dessin dans la copie de test.
- Qualité de matière (briques, toits) : aucun test chiffré (jugement visuel exclu de la validation).

## 7. Généralisation aux ~190 sprites

- **Ce qui se généralise tel quel** : contrat, contrôleur (R1–R15), imbrication, rendu dans le jeu, détourage, choix automatique. Coût mesuré ≈ 5–6 min par sprite (2 seeds) soit ≈ 16 à 19 h de CPU pour 190 (≈ 8 h avec 1 seed).
- **Ce qui ne se généralise pas encore** : chaque type demande un gabarit de volumes (30–60 lignes dans `scenes_pilote.py`). Pour les bâtiments sur emprise carrée on peut le produire par recette paramétrique (halls, tours, silos, cours) à partir des emprises du contrat ; les sprites sans emprise (personnages, bêtes, véhicules, sols) ont besoin d'un contrat d'ancrage séparé. Estimation du nombre de sprites « emprise » : non mesurée.
- Avant de lancer un lot, retirer de `PROC_META` les noms remplacés (sinon le jeu garde l'ancien losange) et respecter `miroir_build`.

## 8. Fermes d'élevage : dossier de conception, extérieur + intérieur (2026-12-13, session « trois fermes »)

**Principe.** Un seul « dossier de conception » par ferme (`dossiers_fermes.py`, tableau lisible dans `DOSSIERS_FERMES.md`, colonnes « visible dehors / visible dedans ») alimente les DEUX gabarits
(`scenes_fermes.py` : `exterieur()` à la projection du jeu, sol plat 6x6 ; `interieur()` : coupe iso, toit et murs avant retirés, fiche 16:10). Mêmes dimensions du bâtiment, mêmes portes, même quai
(mêmes x0..x1 le long du long pan avant, même rampe), mêmes silos : c'est le même bâtiment. FLUX.2 klein en mode référence : l'extérieur reçoit le gabarit ; la coupe reçoit le gabarit de coupe
ET l'image extérieure retenue (2 références, ~350 s au lieu de ~160 s).

**Véhicules et tracteur = sprites séparés** (`scenes_objets.py`, `prompts_objets.py`) générés en 1024x768 sur un gabarit de camion à UNE cabine (1 pare-brise dessiné), détourés (`fermes_post.finalise_objet`),
puis posés à l'échelle métrique avec ombre. Raison mesurée : dans la scène 1024x640 un camion ne fait que 64 px, le modèle en inventait une 2e cabine. Facteur de lisibilité documenté (dossier) :
tracteur et remorque x1,4, camion x1,1 ; porcs x1,8 dans la scène (1,6 m réel = 13 px à 8 px/m : illisible).

**Corrections automatiques** (`fermes_post.py`) : (1) herbe calée sur le sol du jeu (Lab moyen mesuré sur capture du jeu : L 58,3 a -14,5 b 32,4 ; écart Delta E76 des sprites avant calage 20 à 30, après 2 à 6) ;
(2) bande d'accès route -> cour recouverte par la texture de la cour si le modèle a fermé le portail (`forcer_acces`, noté dans le meta) ; (3) coupe intérieure détourée (fond transparent, ombre au sol retirée,
`detoure_interieur`) ; (4) rien ne dépasse sous les arêtes basses du losange (clôtures au bord coupées, pilote_final).

**Qualité maximale (ordre du patron).** Phase créative sans contrainte de poids : PNG RGBA pleine couleur (pas de palette 256), aucune recompression destructive. Les règles R14 (poids) et R15 (palette)
de `verifier_regles.py` restent mesurées A TITRE D'INFO et ne bloquent plus ; l'optimisation de taille (150 Ko, 16 Mo du build) viendra séparément.

**Contrôles de contenu** (`verifier_fermes.py`, tourne avec le venv : scipy, skimage, rapidocr) : F1a/b/c un seul bâtiment d'élevage avec vrai toit ; F2 pas de texte/logo (OCR rapidocr, confiance >= 0,45) ;
F3 une seule cabine (heuristique vitrage : surfaces gris sombre compactes hors zone cabine) ; F5a/b régularité du bétail (CV du plus proche voisin >= 0,35, groupés + isolés) ; F5c idem sur les porcs rendus ;
F6 accès continu bord -> cour ; F7 écart de teinte du sol avec le jeu <= 6 ; F8a/b/c/d équilibre et taux d'occupation (emprise bâtie >= 30 % du losange, >= 8 % par quart) ; F9 mêmes murs dehors/dedans
(écart a*b* <= 14) ; F9b format 16:10.
**Non mesurables automatiquement** (candidats fournis, 2 par vue) : cohérence fine des équipements entre les deux vues, objets en trop (ex. silos fantômes derrière le bâtiment : FLUX en a ajouté dans 3 rendus
sur 3 quand le gabarit contenait des arbres en cylindres ; arbres retirés du gabarit), plausibilité des détails, logo sans lettres.

### 8 bis. Fermes d'élevage : état final et tests ajoutés (cochons, poulets, bovins)

- **Porcs = sprites, jamais dessinés par FLUX** : l'extérieur est généré sans animaux (gabarit « vide »), puis les porcs sont posés par `porcs_lib.py` (découpés des feuilles du porc héros, 4 caps par miroir, robes rose / rose clair / brun par recoloration, passage derrière bâtiment et silos par enveloppe convexe du gabarit). Résultat : aucun porc hors du parc, nombre et poses maîtrisés. Limites : cycle de marche presque statique sur les feuilles FLUX, pas de pose « s'ébrouer », silos fantômes ajoutés parfois par FLUX (pas de masque exact). À remplacer par le cochon 3D+FLUX verrouillé (`ASSETS_VERROUILLES.md`) quand il est disponible.
- **Cochons (ext)** : un seul bâtiment, grand parc de terre battue en partie haute (≈ 36 % du losange, ≈ 50 porcs, 4 poses), logistique en bas (silos + vis, camion une cabine au quai, balles rondes, cuve), pas de tracteur. La coupe intérieure est verrouillée (non régénérée).
- **Tests ajoutés** : F10a (aucun porc sur la cour de gravier), F10b/F10c (pas de porc pie noir et blanc, proxy couleur), F11a/F11b (même quai, même porte et même rampe dedans et dehors), F12a (parc ≥ 35 % du losange), F12b (≥ 40 porcs visibles à 792 px), F12c (≥ 4 poses), F12d (longueur d'un porc à l'écran ≥ 14 px). F8a ne borne plus le haut (le parc remplit le haut par conception).
- **Bovins** : F5b normalisé par la longueur d'une vache (2 m), F1b à 6 % (aile laiterie et bâche noire), cour d'accès = gravier ; tracteur et remorque déplacés sur la cour de gravier (plus dans le parc des vaches).
- **Mode qualité maximale** : poids (R14) et palette (R15) restent en information seulement.

## 8 ter. Bovins : salle de traite rotative (ordre patron)
- Gabarit 3D : un seul bâtiment (stabulation L=36) + parloir rotatif circulaire (r=9.5, toit conique à 12 nervures, 20 postes, moyeu, ouvrier central, cuve inox), grand pré (parc >= 35 %) avec 30 à 40 vaches (poses debout, marche, broute, couchée), camion-citerne au quai, silo et balles rondes ; pas de tracteur. Intérieur : coupe montrant stabulation (logettes, table d'alimentation) + carrousel.
- Vaches dessinées par FLUX (pas de sprites verrouillés) : contrôle F12b/F12e par comptage de taches dans le pré (>= 30, CV de répartition >= 0.30). Échelle de lisibilité E_vache=1.5.
- Limites : F12b = 30 (limite), F9 (écart de teinte des murs) 33.2 pour l'intérieur retenu (graine 43, choix visuel ; candidate B = 42 à 20.5, aussi hors seuil).

## 8 quater. Poulets v2 (ordre patron : un seul bâtiment, grand parc d'herbe, > 100 poules)
- Dossier `poulets_v2` (`dossiers_fermes.py`) : même poulailler que la coupe verrouillée (50 x 12 m, mêmes murs et toit), placé à v = 33..45 ; parc d'herbe clôturé (polygone en L, 53 % du losange) en haut et à droite ; cour de gravier, silo unique, quai, palettes de caisses d'oeufs, balles, cuve en bas. Gabarit : `scenes_poulets2.py` (cabanes, mangeoires et abreuvoirs ronds agrandis pour la lisibilité).
- Chaîne : `lance_poulets2.py` (jobs FLUX) -> `ferme_poulets2.py` (détourage, sol, accès, porte de quai, effacement des animaux peints par FLUX, grillage clair, **poules en sprites** `poules_lib.py`, camion une cabine) -> `verifier_poulets2.py` (R1..R15 + F1, F2, F6, F7, F13a..o) -> `ferme_poulets2_livrer.py` -> `planche_poulets2.py`.
- Poules : sprites `assets/phase2_hd_cloud/poule_blanche|poule_brune|coq _1..4`, échelle 0,45 m x 4,2, ombre douce, ordre de profondeur u + v, aucune sur un volume (enveloppe convexe, 22 px autour du bâtiment), grappes autour des mangeoires / abreuvoirs / cabanes + isolées.
- Résultat : voir `REGLES_PROMPT.md` section F et `assets/phase2_hd_cloud/pilote/_apercus/regles_ferme_poulets_v2.md` (tout OUI sur le fichier livré). Temps : 157 à 172 s par rendu FLUX (4 rendus), 8 min de chargement à froid.

## 8 quinquies. Poulets v3 (quai, mangeoires et abreuvoirs, aucun accessoire inutile)
- Dossier `poulets_v3`, gabarit `scenes_poulets3.py` : même bâtiment, même parc et même silo que la v2 ; QUAI surélevé (10 x 3,5 m, haut 1,3 m, face verticale, 2 butoirs, escalier) à la place de la rampe, porte au niveau du quai ; 8 mangeoires rondes à assiette galvanisée sur poteau (trémie rouge), 2 longues auges galvanisées, 7 abreuvoirs ronds (cuvette grise, cloche bleue), 4 cabanes ; plus aucune palette, caisse, balle ni cuve ; gravier réduit à l'aire de service.
- Chaîne : `lance_poulets3.py` -> `ferme_poulets3.py` (poules posées d'abord autour de chaque poste : `placer(..., par_poste=7)`) -> `verifier_poulets3.py` (v2 + F14) -> `ferme_poulets3_livrer.py` -> `planche_poulets_v2_v3.py`. Camion : même sprite, posé à (27 ; 53,4), arrière à 0,4 m de la face du quai.
- Résultat : graine 404 conforme (4 rendus, 3 écartés pour camion ou poules peints dans la cour). Tableau : `assets/phase2_hd_cloud/pilote/_apercus/regles_ferme_poulets_v3.md`.

## 8 sexies. Poulets v4 (retours patron sur la v3)
- Dossier `poulets_v4`, gabarit `scenes_poulets4.py` : poulailler 52 x 14 m (+21 %), 2 portes côté cour (quai + une), quai côté route (u 40..52), ROUTE d'asphalte le long du bord bas, camion sprite réparé tout à l'entrée (cabine vers la route, arrière à 0,4 m du quai), silo à grains (r 2,4 m, h 9 m) collé au bâtiment avec vis inclinée, tracteur sprite sur l'herbe à côté, mangeoires et auges JAUNES (abreuvoirs gris-bleu inchangés).
- Chaîne : `repare_camion.py` -> `lance_poulets4.py` -> `ferme_poulets4.py` -> `verifier_poulets4.py` -> `ferme_poulets4_livrer.py` -> `planche_poulets_v3_v4.py`. Graine 501 conforme au premier rendu (4 lancés, 1 seul nécessaire).
- Résultat : `assets/phase2_hd_cloud/pilote/_apercus/regles_ferme_poulets_v4.md`.

## Annexe : intérieur sans FLUX (poulets int v2)
Mêmes axes et même projection que la méthode alignée (x = ox + (u-v)·kx ; y = oy + (u+v)·kx/2 - z·1,225·kx), mais kx = 37,6 px/m, rendu 2x sur-échantillonné puis réduit. Contrôles : `verifier_poulets_int2.py` (I1-I20). Livraison : `ferme_poulets_int2_livrer.py`. Recherche : `RECHERCHE_POULETS.md`.

## Ajout v6 : protéger le bâtiment dans les masques d'effacement
Les masques d'effacement d'équipements posés près du bâtiment sont intersectés avec le complément de l'occulteur `batiment` (marge 24 px) et cette zone est ajoutée à `interdit` pour la pose. Le toit d'origine est ensuite restauré (pixels bleu-gris) dans la zone bâtiment avant de poser poules et véhicules. Les objets dessinés peuvent être réduits autour de leur point au sol (`CamEch`, objets_nets6.py) pour tenir l'échelle réelle sans changer la géométrie alignée.
