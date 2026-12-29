# FLUX pour bâtiments, équipements et vaches (terrain : Blender, pas de FLUX)

**Décision du 29/12 (audit indépendant du pilote, `wall-street-empire/assets/_apercus/audit/AUDIT_PILOTE_FLUX.md`)** : FLUX pour les bâtiments, équipements et vaches ; **le terrain reste en Blender** (herbe 2/10 : FLUX ignore le gabarit). Le code terrain est conservé mais désactivé (`FLUX_TERRAIN=1` pour le réactiver).

**Principe.** Chaque rendu Blender est le gabarit de géométrie ; FLUX.2 klein 4B (Apache 2.0, déjà installé dans le conteneur : `/root/imggen/venv/bin/python`, modèle `/root/imggen/hf`, moteur `../moteur_diffusers.py` = celui du cochon 3D+FLUX) le rend photoréaliste en mode édition, avec **un seul style verrouillé** (`style_ville.py`, STYLE_VERSION 3) et les **couleurs nommées d'après le gabarit** dans le prompt (anti-dérive de palette).

| Fichier | Rôle |
|---|---|
| `orchestrateur.py` | 174 jobs (146 bâtiments, 28 vaches dont 7 optionnels), reprise, journal, verrou (un seul FLUX), `nice`, estimation |
| `lot.sh` | le grand lot par tranches de 12 images (reprenable ; encodage des textes et détourage hors de la RAM de FLUX) |
| `style_ville.py` | prompt de style unique, couleurs du gabarit, contraintes par famille (tour, commissariat, port, maison) |
| `controle_geometrie.py` | QC **bloquant** : IoU, contour, ancre, hauteur, objets en trop, ouvertures, teinte conservée, texte (OCR), alpha (hors gabarit, panneau opaque, halo, fragments, netteté) |
| `vaches/` | rendu Blender des références, déclinaison (miroirs, robes), QC vaches (voir `vaches/README.md`) |
| `terrain_couture.py`, `gabarits.py` | terrain (désactivé) ; préparation du gabarit |

## Règle qui change tout : QC bloquant avant `final/`
Un rendu n'est copié dans `travail/final/` (taille du jeu) et `travail/final_hd/` (taille de génération, à préférer) **que si** le contrôle de forme ET le contrôle de l'alpha sont OK. Sinon : `travail/rejets/` (meilleur essai, pour regarder) ; 3 graines par job, puis `a_revoir`. `orchestrateur.py requalifier` rejoue tout sans FLUX et **reconstruit** `final/`.
Détourage : borné au gabarit (bâtiments et vaches debout : la silhouette Blender fait foi, plus de panneau de fond ni de halo) ; poses de vache libres (broute, couchée, marche) : BiRefNet (MIT, poids locaux), phase `decouper` séparée de FLUX car il demande ~9 Go de RAM.

## Commandes
Conteneur (depuis `tools/factory_ai`) :
```
nohup flux_tout/lot.sh > flux_tout/travail/lot.log 2>&1 &         # grand lot, reprenable (relancer la même ligne)
touch flux_tout/travail/STOP                                      # arrêt propre après l'image en cours
/root/imggen/venv/bin/python flux_tout/orchestrateur.py etat      # avancement, rejets, secondes mesurées
/root/imggen/venv/bin/python flux_tout/orchestrateur.py planche   # travail/planche.png : gabarit | FLUX | final
```
Mac (plus tard, plus rapide) : `MOTEUR=mflux PY=.venv/bin/python caffeinate -i flux_tout/lot.sh` (mflux : voir `orchestrateur.py env`). **Rien n'est installé sur le Mac par ces fichiers.**
Bibliothèque vaches : `vaches/declinaison.py bibliotheque-finale --final-hd flux_tout/travail/final_hd --refs flux_tout/vaches/refs --sortie flux_tout/travail/biblio_vaches`.

## Durées mesurées au conteneur (CPU libre ; ~2,5 fois plus quand d'autres agents rendent sous Blender)
- bâtiment 0,8 à 1,0 Mpx, 1 référence : **60 à 220 s** (tour 528x1536 : 62 s ; commissariat 896x1152 : 187-217 s) ;
- vache 1024x768, 2 références (gabarit + héros) : **180 à 330 s** ; héros seul : ~190 s libre, 510-550 s sous charge ;
- chargement : encodeur 25-30 s, transformeur 21-26 s par tranche.
Estimation : ~120 bâtiments x ~120 s + ~40 vaches x ~250 s + 25 % de reprises = **~7 h** au conteneur ; tout le lot n'est pas fini dans cette session (voir `etat`).

## Limites connues (honnêtement)
- Résolution : la génération est plafonnée à ~1 Mpx (maison 896x960 = x2 de la source 444 px ; tour 528x1536 = x1,17). Aucun surréchantillonneur sous licence permise n'est installé dans le conteneur (rien n'a été installé) ; le contrôle de netteté (laplacien) rejette seulement les rendus mous.
- Poses libres de vache : FLUX corrige l'anatomie du gabarit (pattes de « broute » en lames) ; la silhouette s'écarte donc du gabarit (seuils plus larges `vache_pose`), l'ancre au sol peut bouger de quelques dizaines de px : à vérifier avec `vaches/qc_vaches.py`.
- Détecteur de fenêtres inventées : inactif sur les façades vitrées (tours, bureaux) ; la régularité des travées est tenue par le prompt et par l'oeil.
- Robes par recoloration : bicolores propres ; unies (r03 r07 r10 r12) gardent un fantôme des taches (jobs optionnels `--options`).
- Seuils du QC calibrés sur ~10 rendus FLUX seulement.

## Audit du lot 1 (29/12) : ce qui a été corrigé et ce qui reste
Corrigé : détourage (érosion 1 px, defringe 3 px, trous de fond gris laissés transparents, composantes grises et brindilles retirées, `composantes_grises` bloquant au QC alpha) ; prompt vache : tête unique (noire, liste étroite, mufle rose), bouche fermée, ni langue ni bave ; prompt habitat (baies vitrées avec reflets, patine variée) et commissariat (gyrophare, écusson sans lettre) ; vaches couchee_E/NE/SE, debout_E/NE, marchef0_NE régénérées.
Reste : `tete_vache.py` + `vaches/tetes_refs.py` (position de la tête par gabarit) mesurent blanc/mufle/langue mais NE SONT PAS bloquants (mal calibrés : le héros lui-même échoue au critère « mufle rose ») ; identité de tête encore variable à l'oeil ; brindille de `vache_broute_E` non retirée ; port : gabarit refait (29/12, v3) : quai en béton surélevé (bollards, défenses, ligne jaune, rails), eau, navire porte-conteneurs amarré, deux portiques à conteneurs réels (4 jambes, flèche en treillis, mât à haubans, cabine, câbles, palonnier), parc de conteneurs, bâtiment d'exploitation. Source : `batiments_aaa_paquet/src/blender_port_v3.py` (`python3 ... --ppc 792 --samples 96 --out aaa_spc_port_a.png`, CPU, ~5 min) ; gabarit livré : `gabarits_v3/aaa_spc_port_a.png` (1680x1129, 1264x848 pour FLUX), contrôle `wall-street-empire/assets/_apercus/port_gabarit_v3.png`. `migrer_gabarits_v3()` (orchestrateur) passe le job `aaa_spc_port_a` de `gabarit_a_refaire` à `a_faire` au début de la prochaine tranche (nouveau prompt dans `style_ville.EXTRA_BAT`, anciens essais archivés dans `travail/avant_port_v3/`). Non encore passé par FLUX : à juger.
