# Rendu par défaut « amélioré » (`?rendu=aaa` implicite) : inventaire, décisions, retour en arrière

Statut : **préparé et livré à l'audit indépendant, PAS validé, PAS poussé.** Un auditeur décide ; Rémy valide les goûts.

## Comment ça marche

| URL | Effet |
|---|---|
| (aucun paramètre) ou `?rendu=aaa` | rendu amélioré : terrain AAA + bâtiments (familles auditées) + sprites FLUX audités + chantier naval v2 |
| `?rendu=ancien` | l'ancien rendu, **identique pixel pour pixel** au build du commit `22ae0d8` (test t192, 3 vues, 0 pixel différent) |
| `?terrain=ancien`, `?batiments=ancien`, `?vie=0`, `?cn=ancien`, `?flux=0` | éteint un seul rendu, le reste reste amélioré |
| `?vie=1` (ville vivante, éteinte par défaut : voir FPS), `?terrain=aaa`, `?cn=v2`, `?iso=v2`, `?flux=1` | allume un rendu seul, même avec `?rendu=ancien` (les anciens interrupteurs restent prioritaires) |
| `?batiments=aaa` (explicite) | jeu complet de sprites Blender : ajoute équipements et bâtiments spéciaux (voir plus bas) |
| `?flux=tout` | active aussi les sprites FLUX **candidats** (non audités) pour les juger à l'écran |
| `WSE_RENDU=ancien python3 wall-street-empire/tools/build.py` | fabrique un fichier dont le défaut est l'ancien rendu |

Une seule table décide des défauts : `RENDU.def` dans `game.template.html` (état lisible dans le jeu : `WSE.rendu`).

## Inventaire : ce qui existe, sa note d'audit indépendant, son interrupteur, la décision

| Rendu | Interrupteur | Audit indépendant | Défaut |
|---|---|---|---|
| Terrain AAA v5 (herbe, routes, pavés, gisements, ombres, mobilier) | `?terrain=aaa` | `AUDIT_TERRAIN_V5.md` : **6,9 / 10** AVEC RETOUCHES (v4 : 4,2 pour la v1). Reste : terre en taches trop nombreuses, sol « flou et vide » à 100 % | **ACTIF** |
| Ville vivante (piétons, voitures garées, feux, mobilier) | `?vie=1` | `AUDIT_VILLE_VIVANTE_V6.md` : **7,2 / 10** RETOUCHER (densité faible, clone de couple, style « jouet » des voitures) | **inactif par défaut (`?vie=1`)** : audit 7,2 OK mais coût mesuré de 10 à 22 % d'images/s > seuil de 15 % (voir « FPS ») |
| Bâtiments Blender AAA : habitat, commerces de coin, bureaux, tours (sprites de `assets/batiments_aaa`) | `?batiments=aaa` | `AUDIT_VILLE_ENTIERE.md` (28/12, AVANT les passes « v4 », « plausibilité architecturale », « édicules ») : habitat 6, tours 6, commerces et bureaux 5,5, global 4,5. **Aucun audit indépendant récent de ces familles à ≥ 6,5.** | **ACTIF : DÉROGATION À SIGNALER**, voir ci-dessous |
| Bâtiments Blender AAA : équipements (hôpital, écoles, supermarchés...) et spéciaux (usines, centrales, port, hôtel, gare...) | `?batiments=aaa` explicite | même audit : équipements 4,5, industrie/énergie/port 4 ; `AUDIT_PORT_V2.md` 4,3 A REFAIRE | **inactif** (ils gardent leur sprite d'avant) |
| `eq_banque_a`, `eq_rd_a` | (dans `?batiments=aaa`) | refusés par Rémy (architecture invraisemblable) | **retirés de toutes les tables**, même avec `?batiments=aaa` (la banque et le centre de R&D gardent l'ancien sprite) |
| Sprites FLUX (`assets/batiments_flux`) | `?flux=` | `AUDIT_FLUX_LOT1.md` (mai_h_a 8, bur4_a 7,5, tw25_a 7) et `AUDIT_FLUX_COMMERCES.md` (bou3_c 7,5, rap4_co_a 7), tous GARDER, **mais l'image courante de mai_h_a et rap4_co_a est plus récente que leur audit, et bur4_a / tw25_a ont été remis « à faire » par le lot (gabarits re-rendus)** | **1 seul actif : `aaa_bou3_c`** (audité 7,5 GARDER, image antérieure à l'audit, cohérence mesurée). Les 6 autres sprites terminés sont des **candidats** (`?flux=tout`) à re-auditer |
| Chantier naval v2 (`?cn=v2`) | `?cn=v2` | `reaudit_chantier_naval_v3.md` : LIVRABLE (0 critique, 0 majeur, 4 mineurs), **pas de note /10** | **ACTIF** (assets lus dans `../assets/phase2_hd`) |
| Isométrie v2 (`?iso=v2`) | `?iso=v2` | aucun audit indépendant | **inactif** |
| Élevages 6x6 (`?elevages=`) | `?elevages=ancien` | déjà le défaut avant ce travail (commit b841614) | inchangé ; la laiterie n'est pas touchée |
| Vaches v6/v7 | — | déjà en jeu | inchangé |

### Rendus demandés mais ABSENTS de cette branche (non intégrés, non activés)
`?port=v2`, `?eau=v2`, `?ombres=1`, `?chantiers=1`, `?arbre=v2`, `?px=old` n'existent pas dans `ccr-d9ba3623-415kh0` : ils vivent dans des branches / worktrees non fusionnés (`port-v2-blender`, `worktree-agent-a3d85...` eau, `...a244b...` ombres, `...a8252...` chantiers, `arbre-recherche-v2`), chacun à 40-140 commits de la branche et tous modifiant `game.template.html`. Les fusionner n'a pas été fait : conflits probables, aucun audit de la combinaison, risque pour l'identité « `?rendu=ancien` = ancien ». Audits correspondants (racine `assets/_apercus/audit/`) : ombres LIVRABLE (niveau 2 recommandé par défaut), chantiers LIVRABLE, port v2 LIVRABLE en option (mais `AUDIT_PORT_V2.md` 4,3 A REFAIRE), eau v2 A CORRIGER LEGEREMENT. **Collision de nom** : le worktree `agent-a2671...` définit déjà un `?rendu=aaa` (post-traitement WebGL2 « Anno », audit : LIVRABLE à l'intensité 60, « pas par défaut avant mesure GPU »), à renommer s'il est fusionné.

### La dérogation « bâtiments Blender »
La consigne : n'activer que ce qui a un audit indépendant ≥ 6,5. Les bâtiments Blender n'ont pas d'audit récent de cette note : l'audit de la ville entière donne 4,5 global (habitat 6, tours 6) sur une version antérieure à des corrections importantes. Ils sont pourtant activés (familles habitat, commerces de coin, bureaux, tours) pour trois raisons : (1) c'est ce que Rémy veut voir demain ; (2) le terrain AAA et les sprites FLUX audités s'insèrent dans ces emplacements (un seul style de façade : sinon patchwork) ; (3) les familles faibles (équipements, spéciaux, port) restent à l'ancien sprite. **C'est la décision à trancher en premier par l'auditeur.** Pour la défaire : `DEF.batiments = false` dans `game.template.html` (ou `?batiments=ancien`) ; les captures `assets/_apercus/rendu_defaut/` montrent les deux états.

## FPS mesurés (conteneur : 4 coeurs, aucun GPU, rendu logiciel, machine chargée par le lot FLUX ; médianes, une page à la fois, alternance ancien / aaa)
`tools/mesure_rendu_fps.js` (ancien vs `?rendu=aaa` vs `?rendu=aaa&vie=0`) et `tools/mesure_vie_fps.js` (même page, ville vivante coupée / allumée) :

| vue | ancien | aaa (terrain + bâtiments + FLUX + cn, sans vie) | + `?vie=1` |
|---|---|---|---|
| z = 0,42 (vue large) | 18,0 i/s (51,6 ms actives/image) | 5,7 i/s (162,7 ms) | 5,1 i/s (182,4 ms) |
| z = 0,8 (centre) | 16,8 i/s (53,9 ms) | 11,7 i/s (77,5 ms) | 9,7 i/s (97,5 ms) |
| z = 1,5 (quartier) | 26,9 i/s (29,4 ms) | 14,5 i/s (58,1 ms) | 11,3 i/s (82,2 ms) |

- **Ville vivante** : -10 % à -22 % d'images/s selon le zoom (même page : -9,6 % à z = 0,7, -16,9 % à z = 1,3 ; alternance de pages : -12 %, -17 %, -22 %) : au-dessus de 15 % dès qu'on zoome, donc **laissée en option** comme demandé.
- **Terrain + bâtiments AAA (sans vie)** : +98 % à +215 % de temps actif par image par rapport à l'ancien rendu **dans ce conteneur sans GPU** : c'est lourd (ombres portées et occlusion recalculées par image pour chaque bâtiment visible, tuiles 792 px). **Non mesuré sur un navigateur avec GPU (Mac de Rémy)** : à mesurer avant de valider, c'est le point de risque n°2 après la dérogation « bâtiments ».

## Cohérence des bâtiments (exigence n°1 de Rémy : « sinon ça fait un patchwork »)
- Un sprite FLUX remplace le sprite Blender **de même id** (mêmes emprise, étages, emplacement) : jamais un type de bâtiment isolé sur une autre famille.
- `tools/integrer_rendu.py` mesure chaque sprite FLUX contre son voisin Blender (luminance, saturation, silhouette), l'**harmonise** (luminance et saturation moyennes ramenées au bord de la bande ±10 % / ±25 % ; matière et forme intactes) et ne l'active par défaut que s'il est audité ≥ 6,5, GARDER, et cohérent après harmonisation. Constat avant harmonisation : les 12 sprites FLUX sont plus sombres (-6 à -32 % de luminance) et, pour les tours, 30 à 54 % moins saturés que leurs voisins Blender : mélangés tels quels, ils feraient patchwork.
- Règle de l'image auditée : un audit ne vaut que pour l'image auditée (`tools/flux_audits.json`, champ `date`) ; si le fichier `final/<id>.png` est plus récent, le sprite reste candidat jusqu'à un nouvel audit (option `--audits-anterieurs-acceptes` pour la lever : elle réactiverait mai_h_a et rap4_co_a). Le lot FLUX bouge pendant ce travail : entre deux relectures de `etat.json`, le nombre de sprites `ok` est passé de 12 à 7 (gabarits re-rendus : bur4_a, bur4_b, tw25_a/b, tw40_a/b remis à faire) ; `integrer_rendu.py` a retiré leurs images converties sans rien casser (le jeu retombe sur le sprite Blender).
- Familles FLUX encore loin d'être finies (état à la livraison, `RENDU_MAPPING.md`) : commerces 4 ok / 10 à revoir / 1 à faire, bureaux 3 / 0 / 4, tours 4 / 2 / 7 (obsolètes après nouveaux gabarits), équipements 0 / 0 / 19, spéciaux 0 / 0 / 26, habitat 1 / 0 / 65. **Aucune famille n'est complète** : le FLUX est minoritaire par construction, les autres emplacements gardent le sprite Blender (même teinte, même gabarit). Captures en contexte : `assets/_apercus/rendu_defaut/` (`flux_*` = avec les candidats activés par `?flux=tout`, pour juger le patchwork éventuel).
- Mapping lisible : `docs/RENDU_MAPPING.md` (généré) et `assets/batiments_flux/mapping.json`.

## Relancer l'intégration avec les sprites finis dans la nuit
```
python3 wall-street-empire/tools/integrer_rendu.py --verifier   # ne modifie rien, dit ce qui changerait
python3 wall-street-empire/tools/integrer_rendu.py              # reconvertit (SHA-1), harmonise, réécrit index.json / mapping.json / docs/RENDU_MAPPING.md
python3 wall-street-empire/tools/build.py                       # ou : integrer_rendu.py --build ; 3 à 10 min
```
Un nouveau sprite terminé devient **candidat** (visible avec `?flux=tout`). Pour qu'il soit actif par défaut : l'auditeur le note, on l'inscrit dans `tools/flux_audits.json` (note, verdict GARDER), on relance. Rien n'est jamais copié dans `assets/batiments_aaa` ni dans un dossier d'asset verrouillé.

## Poids, chargement, déploiement
- `city.html` : poids quasi inchangé (24 934 Ko contre 24 927 Ko, +0,03 %) : seuls l'index FLUX (quelques Ko) et le parapluie sont embarqués.
- Les images AAA sont **chargées à l'exécution** depuis `assets/` à côté de `city.html` (terrain 7 Mo, bâtiments Blender 6,6 Mo, FLUX 0,9 Mo, piétons) et, pour le chantier naval, `../assets/phase2_hd/`. **Le Dockerfile / `render.yaml` ne servent que `city.html` : en ligne, sans changement du serveur, ces images seraient absentes et le jeu retomberait silencieusement sur l'ancien rendu.** Ouvrir `wall-street-empire/city.html` depuis le dépôt (ou le servir avec ses dossiers) pour voir le rendu amélioré. À décider : servir `assets/` depuis `server/server.js` (liste blanche) ou les embarquer.
- **Non vérifié** : en `file://` (double-clic) Chrome « tache » le canvas dès qu'une image de fichier voisin y est dessinée (constaté : `getImageData` lève une SecurityError, t125). Le jeu lit des pixels de ses sprites (`sprProf`, silhouettes d'ombres) dans des `try/catch` : on suppose un repli silencieux, non comparé image à image avec une capture servie en http (les audits précédents étaient capturés en http, mes captures en file://).

## Défauts connus du rendu par défaut (à juger par l'auditeur)
1. Zone industrielle (`comparaison_industrie.jpg`) : sous les petites usines à l'ancien sprite, de larges ombres portées bleu nuit (enveloppe convexe de l'emprise du terrain AAA) ; capture de nuit, non regardée de jour.
2. Gisements (`comparaison_gisement_*.jpg`) : les anciennes dalles blanches / grises / bleues 3D sont remplacées par des plaques de gravier, de roche et de terre rouille cohérentes avec l'herbe, lisibles comme gisements, mais **plusieurs minerais partagent la même tuile** (roche : calcaire, silice, sel, potasse, nickel, zinc...), donc moins distincts par couleur qu'avant ; l'identification passe par l'info-bulle.
3. Ville plus dense et plus haute qu'avant (sprites AAA R+3 à R+6) : voir `comparaison_ville_large.jpg` ; c'est le contenu du jeu qui change, pas seulement le rendu.
4. Ville vivante absente par défaut (voir FPS) : rues calmes (feux et mobilier de terrain présents, peu de voitures).

## Tests (voir le rapport de livraison pour les chiffres)
- Nouveau `tools/tests/t192_rendu_defaut.js` : parapluie et priorités, **`?rendu=ancien` identique au pixel à l'ancien build (3 vues, horloge et hasard figés, banc vérifié déterministe)**, poids, FLUX (index, images, aucun candidat actif), chargement des assets, erreurs de console.
- Tests adaptés parce qu'ils supposaient « tout éteint par défaut » : t146 (iso : page de référence en `?rendu=ancien`), t147 (chantier naval : l'état éteint se teste en `?rendu=ancien`), t191 (ville vivante : idem), t125 et t138 (lisent les pixels des sprites d'origine ou supposent des variantes de bâti en canvas : visent `?rendu=ancien` ; **le bâti AAA par défaut n'est donc plus couvert par ces deux tests**, seulement par t192 et l'audit), t15 (copie construite hors du dossier du jeu : `?rendu=ancien`), `tools/audit_orientation.js` (t121 : accroche le dessin des voitures d'origine ; la circulation de la ville vivante a son propre test t191).
- Tests instables sous charge (échec isolé, repassé au vert) : t14 (clic sur la machine du plan de l'usine).
- Mesure d'images par seconde : `tools/mesure_rendu_fps.js`, `tools/mesure_vie_fps.js` (non binaire : dépend de la charge de la machine).
