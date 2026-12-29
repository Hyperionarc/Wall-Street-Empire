# Vaches : méthode « 3D + FLUX » (comme le cochon)

## Ce qui a été retrouvé du cochon (dépôt, `lance_porcs.py`, `prompts_objets.py`, `porcs_lib.py`, `moteur_diffusers.py`)
1. **Gabarit** : `porc_hero` = un modèle 3D RUDIMENTAIRE (ellipsoïdes et cylindres), caméra du jeu, fond gris uni, sans sol, 1024 x 768.
2. **FLUX.2 klein 4B en mode édition** (`image=` gabarit, 4 pas, guidance 1.0, `mflux-generate-flux2-edit` sur Mac), prompt : « Transform this simple 3D template into a highly detailed photorealistic 3D game render, from exactly the same camera, isometric angle, proportions and layout. Subject: one realistic adult domestic pig … same pose as the template. Plain flat light grey background… ». **3 graines** (11, 12, 13) -> choix humain -> `choisi/porc_adulte.png` (le résultat obtenu est un cochon net et réaliste à partir d'un gabarit très grossier).
3. **Poses / directions** : planches 3 x 2 de gabarits (marche à 6 phases, debout/broute/couché/dort, 2 caps 0 et pi) ; FLUX reçoit **2 images** [planche, héros choisi] + « the SAME pig as in the second reference image » (graine 31), puis découpe par cellule (peau rose ∧ gabarit dilaté, ancre au sol).
4. **4 caps par miroir** (les feuilles n'ont que les caps 0 et pi), **robes par recoloration** multiplicative pondérée par la teinte de peau (`porcs_lib.recolore`) ; variantes truie/porcelet/Duroc : 2 références [gabarit, héros], graine 21.
5. **Non retrouvé** : le script Mac qui a produit `pilote3d/cochon_flux_SE.png` (`chaine_fermes/suite_flux.py`, cité dans `BOUCLE_NUIT.md`) n'est pas dans le dépôt ; le prompt exact et la graine du fichier verrouillé sont donc inconnus. La chaîne ci-dessus est celle du dépôt, la plus proche.

## Adaptation aux vaches
- Gabarit = **rendu Blender v8** (anatomie réelle, 12 robes), pas un gabarit rudimentaire : la géométrie FLUX reste plus fidèle. `rendre_refs_vaches.py` : caméra 60° / 45°, soleil (0,80 ; 0,35 ; -0,70), fond 205, sans ombre au sol, 1024 x 768, ancre au sol enregistrée. `refs/` : 4 poses (debout, broute, couchée, marche à 2 phases) x 8 directions (+ `_alpha.png` pour le contrôle) + 4 robes unies debout SE (r03, r07, r10, r12).
- Prompt : `style_ville.prompt_vache` (pis à 4 trayons, 2 onglons par patte, poil ras, mufle humide, oeil de bovin, queue à houppe) + « same pose and same heading as the template ».
- **Héros** : 4 graines (11 à 14) sur `gab_debout_SE_r01` -> `orchestrateur.py choisir <job>`. **Poses et caps** : jobs à 2 références [gabarit, héros] (graines 21, 22, 23 si rejet). Une image par job (pas de planche : une vache de 512 px par cellule perdrait les détails demandés).

## Décliner (sans FLUX, commandes sur le Mac)
```
# 1. après `run --famille vache` : copier les rendus retenus sous le nom flux_<pose>_<CAP>_r01.png dans flux_tout/vaches/flux_choisis/ (le nom reprend celui du gabarit : gab_ -> flux_)
.venv/bin/python flux_tout/vaches/qc_vaches.py --flux flux_tout/vaches/flux_choisis --refs flux_tout/vaches/refs      # contrôle série
.venv/bin/python flux_tout/vaches/declinaison.py bibliotheque --flux flux_tout/vaches/flux_choisis --refs flux_tout/vaches/refs --sortie flux_tout/vaches/biblio --robes r01,r02,r05,r08,r09,r11
.venv/bin/python flux_tout/vaches/declinaison.py essai-robes flux_tout/vaches/biblio/debout_SE_r01.png flux_tout/vaches/essai   # planche des robes
```
Caps : SE, NE, E, S, N par FLUX ; **SO, NO, O = miroirs** de SE, NE, E (comme les porcs ; défaut connu : la lumière passe à droite sur ces 3 caps. Parade : `run --famille vache --options` rend ces 3 caps par FLUX). Robes : recoloration pour les robes BICOLORES (Holstein = héros ; brun/blanc r02, rouan r05, presque noire r08, acajou r09, orangée r11) : mufle rose, pis, sabots, oeil et grain du poil gardés (essai fait sur le gabarit Blender : propre). **Robes UNIES (gris r03, fauve r07, crème r10, châtaigne r12) : la recoloration garde un fantôme des taches** (constaté sur planche) : elles ont leur gabarit `gab_debout_SE_<robe>` et un job FLUX dédié `vache_robe_*` (option `--options`, 2e référence = héros), puis directions à décider après le pilote.
Contrôle (`qc_vaches.py`) : détourage guidé, taches (Holstein 3 à 16, unie 0 à 2), part sombre 25-75 %, **échelle identique entre directions** (écart <= 12 %), robe identique au héros (part sombre <= 12 points, teinte <= 14 dE), + toute la géométrie (`controle_geometrie`, famille `vache`). Reste humain : pis à 4 trayons, 2 onglons, 4 pattes, oeil de bovin.
