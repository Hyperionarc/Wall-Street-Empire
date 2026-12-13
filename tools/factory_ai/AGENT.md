# Sprites HD de l'usine : consignes pour Claude Code

Ce dossier produit les sprites « rendu maquette 3D » du jeu avec un modèle d'images local,
FLUX.2 [klein] 4B (licence Apache 2.0, usage commercial permis) piloté par mflux.
Trois rôles. Commence par déterminer le tien : `uname -sm`.

- `Darwin arm64` (le MacBook de Rémy) : tu es le **PRODUCTEUR** (mflux).
- Linux (session cloud) : tu es l'**INTÉGRATEUR**, et tu peux aussi être **PRODUCTEUR CLOUD**
  (moteur `diffusers` sur CPU, voir plus bas : faisable, lent). mflux ne tourne pas sous Linux,
  n'essaie pas de l'installer.

Le lien entre les agents est le dépôt, branche `assets/factory-sprites`. Personne ne copie-colle.
Fais `git pull` avant chaque lot et lis `RETOURS.md` s'il existe : il contient les corrections à appliquer.

## Ce que tu as le droit de faire sans demander

- Tout dans `tools/factory_ai/` et `assets/factory_hd/` : installer, générer, relancer, corriger les
  scripts, committer et pousser sur `assets/factory-sprites`.
- Ajuster `config.json` (taille, steps, quantize, texte du style) et les sujets dans `build_manifest.py`
  quand un rendu est raté. Note chaque changement dans `JOURNAL.md`.
- Décharger un modèle Ollama resté en mémoire (`--arreter-ollama`) si la génération dépasse 60 s par image.

## Ce que tu ne fais pas

- Ne modifie pas `assets/factory/` (gabarits procéduraux : ils fixent forme, angle, ancre, ombre).
- Ne touche pas au reste du dépôt, ne fusionne pas dans `master`.
- Ne change pas de modèle pour un modèle à licence non commerciale (FLUX.2 dev, klein 9B, Qwen-Image 2.x).
- Ne committe ni `.venv/` ni `travail/`.

## PRODUCTEUR : marche à suivre

1. `cd tools/factory_ai && ./install.sh` (premier lancement : téléchargement des poids, plusieurs Go).
2. Essai : `.venv/bin/python batch.py --lot test` (3 sprites). Ouvre la planche dans
   `assets/factory_hd/_apercus/` : à gauche le gabarit, à droite le rendu.
   - Si mflux refuse une option, `batch.py` la retire tout seul. Si une commande échoue encore,
     lis `mflux-generate-flux2-edit --help`, corrige `batch.py`, note-le dans `JOURNAL.md`.
   - Note dans `JOURNAL.md` les secondes par image (champ `secondes` de `etat.json`).
3. Committe et pousse l'essai, puis **arrête-toi** : Rémy valide le style sur la planche.
4. Après validation : copie 1 ou 2 rendus bruts réussis (`travail/brut/*.png`) dans `style/`,
   puis `.venv/bin/python batch.py --lot lot1`, ensuite `--lot lot2`.
   Committe et pousse après chaque planche d'aperçu (20 sprites).
5. Pour chaque lot, relis les planches toi-même. Refais (`--seul <nom> --forcer`, en changeant `seed`
   ou le sujet) tout sprite qui : change d'angle, sort du cadre, garde du fond, porte du texte ou un logo,
   jure avec ses voisins, ou est orienté autrement que ne le dit `ORIENTATIONS.md`. Trois essais ratés : laisse-le, liste-le dans `JOURNAL.md`.
6. Les variantes de couleur ne se génèrent pas : elles se déclinent par code à partir d'un sprite validé.

Fin de lot : `JOURNAL.md` contient date, lot, nombre produit, échecs, secondes par image, changements faits.

## PRODUCTEUR CLOUD (Linux, CPU, sans GPU) : faisable, lent

Mesuré sur 4 CPU / 15 Go de RAM : **~50 s par image 768 en texte-vers-image une fois les poids en cache disque (82 à 130 s pour la première),
210 à 230 s en édition avec gabarit** ; 1024 : 109 s en texte-vers-image ; raffinage 1024 : 211 s. Détourage : 16 à 21 s par sprite.
Une planche de 19 sprites à 3 candidats = 40 min de génération + 5 min de détourage. Tout tourne en arrière-plan.
Ne lancer le détourage (BiRefNet, 8 Go) qu'**après** la génération (ou dans un processus séparé : `--retenir`), jamais en même temps qu'une génération longue.

- Environnement : `/root/imggen/venv` (torch CPU, diffusers 0.43 `Flux2KleinPipeline`, rembg + onnxruntime), poids dans
  `HF_HOME=/root/imggen/hf` (23 Go, hors dépôt). Ne committe ni le venv ni les poids. Lancer avec `/root/imggen/venv/bin/python`.
- `moteur_diffusers.py` charge le modèle **en deux temps** (obligatoire : l'encodeur de texte et le transformeur pèsent ~8 Go chacun) :
  1) embeddings de tous les textes du lot (cache `travail/emb/`), encodeur libéré ; 2) transformeur + VAE, gardés en mémoire pour tout le lot
  (processus long). Garde-fou à 13 Go de RAM (pic mesuré 9,8 Go). Avant le détourage, le transformeur est déchargé.
- Détourage : rembg / BiRefNet (MIT). Il écarte déjà l'ombre portée ; `retire_ombre()` retire en plus les plages d'ombre grise minces restées
  collées au socle. Si rembg manque : repli sur la clé de fond (`detoure_cle`) puis `retire_ombre`.
- Contrat inchangé : PNG palette 256 couleurs, `ombres/<nom>.png`, `ancres.json`, mêmes tailles. `etat.json` garde par seed les secondes et la RAM
  (`generations`) ; relancer saute les sprites `ok` et les rendus bruts déjà présents (`travail/brut/`).
- Commandes (toujours `nohup … > journal.log 2>&1 &`, puis surveiller le journal sans `sleep` en chaîne) :
  - `batch.py --moteur diffusers --lot test` : 3 sprites (clé `test_cloud` du manifeste, pour ne pas écraser les sprites du Mac).
  - `batch.py --moteur diffusers --lot plastiques` : lot de l'usine « plastiques et composants » (19 sprites), essais automatiques (3 seeds max).
  - **Boucle d'amélioration** (niveau visé : jeu de stratégie récent, matières lisibles, petits détails crédibles, lumière haut-gauche) :
    1. `--candidats 3` : 3 seeds par sprite, planche de choix dans `travail/cand/<nom>_tour<N>.png` ;
    2. regarder les candidats (Read) et noter /10 : matières, détails, lumière, netteté, silhouette, angle 2:1, ni texte ni ombre au sol ;
    3. `--retenir nom=seed:note` finalise le meilleur (détourage, cadrage, écriture) ; si aucun n'atteint 8/10, réécrire le sujet dans
       `prompts_cloud.json` (`{nom: [sujet tour 1, sujet tour 2, ...]}`) et relancer `--tour 1` (seeds décalées de 1000 par tour), 3 tours max ;
    4. expérimental : `--retenir nom=seed --raffiner` (agrandit à 1024 puis édition « ajoute du détail »), `--taille 1024`.
- Contrôle de la planche avant de pousser : `python3 asset_qa.py assets/factory_hd` (pente 0,50 ± 0,03 pour les bâtiments sur socle), sprite > 150 Ko à signaler.
- Leçons du premier lot (détail dans `JOURNAL.md`) : écrire la matière et les petits détails dans le sujet ; ne pas demander de dalle de sol
  (BiRefNet la découpe de façon irrégulière : mieux vaut « no floor, no base slab » pour les petits objets) ; « bac » donne un seau, il faut
  « square steel box container with straight riveted walls, not a bucket » ; l'angle de caméra dérive (pente 0,33 à 0,75, pas 0,50) et le modèle
  ne sait pas le corriger par le texte seul ; les échelles en pixels sont celles de `contenu_px`, pas des mètres : l'intégrateur doit les recaler.
- Limites assumées : modèle 4B distillé en 4 pas, 768 px, pas de cohérence de style entre sprites ; voir `JOURNAL.md` pour le bilan honnête.

### Lot complet cloud (manifeste cloud, sans supervision image par image)

- `manifest_cloud.json` (généré par `build_manifest_cloud.py`, prompts par `regles_prompt.py`, règles dans `REGLES_PROMPT.md`) liste les sprites à refaire d'après `AUDIT_ASSETS.md`.
  Sorties **sans écraser les sprites du Mac** : `assets/factory_hd_cloud/` (noms de factory_hd) et `assets/phase2_hd_cloud/` (noms de phase2_hd), même structure
  (`<nom>.png`, `ombres/`, `ancres.json`, `_apercus/`). Canevas et ancre = ceux du sprite d'origine (champ `ref`). L'échange se fait par simple copie, sprite par sprite, quand Rémy a tranché.
- État : `etat_cloud.json` (reprise). Un batch : `./produire_cloud.sh <lot> <candidats>` en tâche de fond (`nohup`), le journal se termine par `FIN <lot>` : une seule attente.
  `--choix-auto N` génère N seeds, note chaque rendu brut (`score_brut` : détail, cadrage), détoure le meilleur, refuse un détourage en morceaux ou coupé et passe au suivant.
- Contrôle humain : une seule planche d'ensemble par batch (`<sortie>/_apercus/`), puis reprise des seuls sprites fautifs (`--seul nom --forcer --tour 1`, max 2 tours) après ajout des défauts dans `REGLES_PROMPT.md`.
- Les sprites du lot « plastiques » et les scieries (noms nouveaux) sont dans `assets/factory_hd/` : aucun nom du Mac n'est écrasé.

### Sprites alignés sur le jeu (pilote du 2026-12-13) : méthode à suivre pour tout nouveau sprite cloud
Contrat extrait du code du jeu (`extraire_contrat.py` → `contrat_jeu.json`), gabarit à la projection du jeu, FLUX en mode référence, contrôle automatique (`verifier_regles.py`), test d'imbrication, aperçu dans le jeu. Détail et résultats chiffrés : `METHODE_ALIGNEE.md` ; règles vérifiées : `REGLES_PROMPT.md` section A.

## INTÉGRATEUR : marche à suivre

- Les sprites HD arrivent dans `assets/factory_hd/` avec le même contrat que `assets/factory/` :
  `<nom>.png`, `ombres/<nom>.png`, `ancres.json` (mêmes champs). Pour un sprite du lot 1, nom, cadrage
  et ancre sont ceux du gabarit à 1 px près : il se substitue sans retouche.
- Charge `assets/factory_hd/<nom>.png` s'il existe, sinon `assets/factory/<nom>.png`, sinon le vectoriel.
- Les sprites du lot 2 sont à l'échelle commune de 64 px par mètre ; certains dépassent 256 px
  (camions de 12 m : 1024 px), `ancres.json` donne la largeur réelle.
- Si un sprite pose un problème d'intégration (ancre, échelle, orientation), écris-le dans `RETOURS.md`
  à la racine de ce dossier, committe, pousse : le PRODUCTEUR le lira au prochain `git pull`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `install.sh` | installe mflux, rembg, Pillow dans `.venv/` |
| `build_manifest.py` → `manifest.json` | liste des sprites : nom, sujet, gabarit, taille, lot |
| `config.json` | modèle, taille, steps, texte du style, palette PNG |
| `ORIENTATIONS.md` | sens exact de chaque suffixe (nord_est, coin_ne, face, dos…) |
| `batch.py` | génération, détourage, cadrage sur l'ancre, ombre, planches, reprise |
| `etat.json` | avancement (créé au premier lot) |
| `style/` | 1 à 2 références de style validées |


## Phase 1 : l'usine, banc d'essai complet (état au 15 nov.)

Objectif : valider la vue Dessus de la méga-usine entièrement assemblée, pas des sprites isolés. Aucune image hors usine n'est générée avant le « oui » de Rémy.

- **Manifeste** : 139 entrées. `phase1` = `lot1` (33, gabarits procéduraux) + `lot2` (95) ; `optionnel` (11) : camions de dos, remorques, convoyeurs chargés (le jeu pose des pièces vides et anime les cartons lui-même). Ne pas les produire sans demande.
- **Gabarits** : tout sprite du lot 2 qui a un dessin dans le jeu part d'un gabarit exporté du vectoriel (`gabarits/gab_*.png`, ancre = centre de l'emprise au sol, 64 px par mètre dans la convention du jeu). Seuls restent libres : bras de robot, employés de bureau, ingénieur, petits accessoires. Si le jeu change un dessin : `python3 wall-street-empire/tools/build.py` puis `NODE_PATH=$(npm root -g) node tools/factory_ai/export_gabarits.js`, puis committer `gabarits/`.
- **PRODUCTEUR (Mac)** : `./produire.sh` (pull, lot suivant de 20 images, commit, push). `./produire.sh phase1 20` fait la même chose ; relancer enchaîne le lot suivant (les sprites `ok` sont sautés). Le script affiche `RETOURS.md` : appliquer ce qui y est écrit avant de produire. Premier lancement : `./produire.sh test` (3 sprites) et s'arrêter pour validation du style.
- **Contrôle de rendu** (chaque planche d'aperçu, avant de pousser) : même angle que le gabarit, objet entier et centré, pas de fond, pas de texte ni de logo, couleur de la marchandise reconnaissable (fer rouille, charbon noir, sable jaune...), style homogène avec les voisins. Refaire avec `--seul <nom> --forcer` (autre `seed`) ; trois échecs : lister dans `JOURNAL.md`.
- **INTÉGRATEUR (cloud)** : assemble la vue (`WSE_HD_DIR=<dossier> python3 wall-street-empire/tools/build.py`), contrôle ordre d'affichage, ancres, échelles, boucle de convoyeurs, camions au quai, ombres ; consigne les écarts dans `RETOURS.md` et la liste des images à refaire.
- Le jeu pose déjà les sprites HD de : machines par filière (`four_industriel`, `four_rotatif_ciment`, `reacteur_chimique`, `malaxeur_industriel`, `scie_industrielle`, `bobineuse_filature`, `ligne_conditionnement`), marchandises (une par bien), convoyeurs vides et coudes, camions `_face`. Murs, coins de mur, ouvriers HD, bras de robot, employés et accessoires seront branchés après la première planche validée.


## Scènes haute définition (centre de R&D, écrans immersifs)
Voir `SCENES.md` : `./produire_scenes.sh brouillons 45` puis choix de la graine sur la planche de contact, puis `./produire_scenes.sh finale <scène>:<graine>`. Jusqu'à une heure de calcul autorisée ; sortie `assets/scenes_hd/<scène>.jpg`.

## Poids / mémoire (décision de Rémy)
Aucune contrainte de poids en phase créative : qualité maximale d'abord (pas de limite 150 Ko, pas de plafond 16 Mo du build publiable : cette limite venait d'une règle d'artefact, pas d'une exigence du jeu). L'optimisation de taille se fait plus tard, séparément, par une passe dédiée (chargement à la demande, compression finale).
