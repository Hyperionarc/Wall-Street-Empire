# Lot FLUX sur le Mac (pour le Claude Code qui tourne sur le Mac)

**Mission** : produire en « 3D + FLUX » (gabarit Blender -> FLUX.2 klein 4B, style unique) les 58 ids de `mac/ids_mac.txt` : spéciaux (usines, centrales, port, stade, gare, église, hôtel...), tours, équipements. Le conteneur garde commerces, bureaux, habitat.

## Règles (non négociables)
- Travailler UNIQUEMENT sous le dossier `u2-rendus` (`$U2_RENDUS`, défaut `~/Documents/u2-rendus`) : venv, poids, état, sorties. Ne toucher ni à `~/Wall-Street-Empire`, ni au projet Liftbot, ni à rien d'autre.
- Aucun secret, aucun service externe (hors téléchargement anonyme des poids Apache 2.0 par `installer.sh`).
- **Rien n'est poussé depuis le Mac (ni git push, ni envoi) sans l'accord explicite de Rémy.** Les images restent sur le Mac, dans `u2-rendus/sorties/`.
- Ne pas modifier le code du paquet : en cas de problème, lire `u2-rendus/travail/journal.jsonl`, noter l'erreur exacte et la remonter.
- Ne rien déclarer « livrable » : les sorties sont des candidats à juger par Rémy.

## Installation (une fois, ~15 Go de poids)
Prérequis : Apple Silicon, **macOS 14 minimum**, `uv` installé, 45 Go libres.
```
bash <dossier du paquet>/tools/factory_ai/flux_tout/mac/installer.sh
```
Crée `u2-rendus/venv` (Python 3.13, torch 2.15 MPS, diffusers 0.43.0, transformers 5.27.0 : mêmes versions que le conteneur) et télécharge `black-forest-labs/FLUX.2-klein-4B` dans `u2-rendus/hf`, puis lance `verifier_mps.py` (versions, MPS bf16, poids). Relançable.

## Lancer
1. **Essai d'abord** (une image, pour mesurer la cadence et vérifier MPS) : `mac/lancer_mac.sh aaa_tw25_a`
2. **Lot complet** (reprenable, tranches de 6, `caffeinate`) : `mac/lancer_mac.sh` (tous les ids de `ids_mac.txt`) ou `mac/lancer_mac.sh id1,id2`
3. Arrêt propre : `touch u2-rendus/travail/STOP`. Relancer la même commande reprend à l'image suivante (état : `u2-rendus/travail/etat.json`).
4. Suivi : `python orchestrateur.py etat` (avec `u2-rendus/venv/bin/python`, `FLUX_TOUT_TRAVAIL=u2-rendus/travail`) ou `u2-rendus/sorties/etat_mac.json`.

**Sorties** : `u2-rendus/sorties/<id>.png` (sprite final détouré, RGBA, contrôles passés), `u2-rendus/sorties/rejets/` (meilleur rendu rejeté par le contrôle), `u2-rendus/sorties/etat_mac.json`.

## Contrôle de qualité
Par défaut il tourne sur le Mac (numpy, scipy, Pillow, rapidocr-onnxruntime : légers, CPU, installés par `installer.sh`) : même contrôle que le conteneur. BiRefNet/rembg ne sont PAS utilisés (réservés aux vaches).
**Mode « générer seulement »** (contrôle côté conteneur) : `mac/lancer_mac.sh --generer-seul` écrit des rendus bruts dans `u2-rendus/sorties/brut/<id>_s<graine>.png`, sans contrôle. Le conteneur les contrôle avec `mac/importer_cote_conteneur.sh <dossier>`. 2e passe pour les rejets : `--graine-idx 1`.

## Mémoire
Mac 32 Go : garde-fou à 85 % de la RAM (`U2_RAM_MAX_MO` pour le changer) ; arrêt code 4 si dépassé. Un seul lot à la fois (verrou). Fermer les applications lourdes pendant le lot.

## Non vérifié (écrit sans Mac, à constater au premier essai)
Installation, MPS bf16 sur ce modèle, cadence (mflux : ~50 s/image 768 ; diffusers+MPS : inconnue), taille mémoire réelle.
