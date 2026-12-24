# Re-audit independant VACHES 3D v2 (7e511f9) : `wall-street-empire/assets/vaches_v2/`, planches, `blender_vaches_v2.py`, t176

[MESURE] = script numpy sur les atlas (index.json, pieds/machoires du producteur contre-verifies dans les pixels : 93 % des 1024 sabots tombent sur des pixels sombres, le reste = sabots caches en vue N/S) ; [OEIL] = 100-400 % sur gris 226 + copie de test du jeu (`vaches_v2_test_build.py`, comparatif moteur) ; scripts et preuves JPEG dans `reaudit_vaches_v2/` (lib.py, marche.py, vie.py).

## Verdict par pose / espece (v1 -> v2)
| Pose | Verdict | Mesure |
|---|---|---|
| marche (8 dir, 8 fr, 6 fps) | LIVRABLE (reserve) | appui sans patinage : <= 3 cm entre sabots poses ; plus de saut unique : le sabot avant avance en 0,23 + 0,56 + 0,45 m sur 3 frames (max 31 px@2x en E/O, 42 px en S ; v1 : 40 px en 1 frame puis tenu) ; vitesse du corps 0,87-0,98 m/s (v1 1,54) |
| recule (4 fr, 4 fps) | LIVRABLE | recontrole : 0,83 m/s, appui sans patinage (<= 3,7 cm), plus grand pas de sabot 0,46-0,61 m (26-34 px@2x) en 1-2 frames |
| debout (2 fr) / traite | LIVRABLE | debout : 2-10 % de pixels changent (souffle) ; traite 5-10 % |
| mange (4 fr) | LIVRABLE | 12-20 % de pixels changent (v1 6 %), machoire/tete 9-13 px@1x (v1 2) |
| rumine (4 fr) / leche (3 fr) | LIVRABLE | 5-12 % et 4-19 % (v1 14 %/-), machoire 5-8 px@1x ; langue visible |
| boit (4 fr) | A CORRIGER LEG. | seulement 3-5 % de pixels, machoire 1,3-2,0 px@1x : toujours quasi identique a v1 (2,3 px) et peu lisible |
| couchee (4 fr, 2 fps) | LIVRABLE (reserve) | respiration lisible : dos monte et descend de 5,5-8,8 px@2x (11-18 cm), sinusoide lisse ; exagere (reel 2-4 cm) |
| veau debout/couche/tete levee | LIVRABLE (a l'oeil) | regardes sur planche, non mesures |
| veau marche (8 fr) | A CORRIGER LEG. | 0,40 m/s (v1 0,78), appui sans patinage (<= 2,4 cm en S/NE) mais pattes en diagonale qui se posent par bonds de 0,38-0,45 m (35-40 % de la longueur du veau) en 1-2 frames |
| veau tete_biberon (3 fr, 5 fps) | LIVRABLE (reserve) | machoire 3,3 px@1x (v1 2,1) ; en vue SE la tete du veau est masquee par le dos de l'eleveur |
| paire veau + eleveur (4 dir) | LIVRABLE (reserve) | eleveur accroupi, biberon a hauteur de museau, tete visible dans NE/SO/NO ; SE : tete du veau + biberon caches ; frange blanche pointillee autour du cou du veau en NO (3x) |
| eleveur_biberon (2 poses, 8 dir) | LIVRABLE | non fige : 105-533 px (7-36 %) de la silhouette changent entre frames dans les 8 directions (v1 : 0 sur 16/16), accroupi, plus de torse penche en arriere, tete visible a N/NO (de dos) ; amplitude faible en NE/N (7-25 %) |

## Tes defauts de v1, un a un
- **Saut de patte +40 px** : corrige en partie. Le saut unique a disparu (3 frames de balancement), mais 83 % de la foulee (1,35 m) se fait en 2 frames (0,56 et 0,45 m) : vitesse de sabot en l'air 3,4 m/s = 3,7 x celle du corps, a 6 fps. Producteur : « envol sur 2 frames seulement » = CONFIRME ; hauteur de lever 15 cm (correct). A lisser (ajouter 2 frames) si on vise la qualite AAA ; a 1x les pattes avant bougent de 15 px par frame.
- **Vitesse** : 0,91 m/s (g2) contre 1,54 : plausible pour un couloir. En jeu (`HERD fcattle`), le herd marche a ~0,04 case/s : la cadence du sprite en jeu depend de `ph` et n'a pas de rapport mesure avec la vitesse du corps (non mesure en detail).
- **Vie a 1x** : mange/rumine/lèche nettement mieux (voir tableau) ; **boit reste faible** ; couchee respire (trop).
- **Dos plat / tete en coin / coutures blanches** : hanches et bassin visibles (OEIL), relief du dos 10-12 cm (v1 8 cm, ecart-type 3 cm contre 1,9) : toujours quasi plat mais lisible ; tete plus large, oreilles en feuille (visibles de N), museau rose, boucle d'oreille jaune (SE, 4x ; 0 pixel jaune retrouve par mon seuil strict a 1x) ; coutures : plus de lame blanche, un collier blanc au cou reste mais c'est la robe.
- **12 robes = clones** : PARTIELLEMENT CORRIGE. **4 gabarits** (2,55 / 2,73 / 2,84 / 2,86 m de long avec tete, hauteur 76-85 px@2x), IoU entre gabarits 0,61-0,85 (moy 0,76) ; **dans un meme gabarit les 3 robes restent des clones exacts (IoU 1,000, toutes poses et directions)** : un troupeau de 76 vaches aura 4 silhouettes seulement.
- **Libelles** : r12 « Montbeliarde foncee » (luminance 138, roux 51 %) est maintenant plus sombre que r11 (170) : OK ; r06 « blanche a croupe noire » (blanc 38 %, noir 18 %) : OK ; r07 « tete blanche » est plus sombre que r03 (121 contre 187), a verifier de pres.
- **Contraste** : luminance moyenne +20 a +28 (r01 106 -> 133, r03 159 -> 187), ecart-type local +5 a +10, gradient p95 +3 a +13 : plus clair, plus net ; plus de noir profond (0 % < 40).
- **Veau + tetee** : voir tableau (0,40 m/s confirme ; bonds de pattes). **Eleveur** : « pas fige » CONFIRME dans les pixels (0,32 vs 0,3 du producteur ne reflete pas la realite : 7-36 % de pixels changent) mais amplitude moderee.

## En jeu (copie de test) et a 100 %
[OEIL] Comparatif moteur (`comparatif_vaches_v2.js`, aux 3 echelles de lvCow) : a m = 20/40 les vaches 3D sont nettement plus riches que les aplats vectoriels, 12 robes lisibles. Defauts de **branchement** (pas des sprites) : le patch ne choisit que E/O (ou SE/SO) selon `f`, donc la vache couchee est vue en diagonale, penchee, tete en bas (SE) ; la vache ne s'oriente jamais selon l'axe de marche ; et a l'echelle carte (`FARM_M` 8,5 px/m) une vache = ~19 px de long (sprite reduit a ~0,14 du @2x), tete ~3 px : tout le gain de detail est invisible a ce zoom (utile seulement en vue interieure / zoom max). Le jeu par defaut reste inchange (t176 : pas de branchement dans city.html).

## 6 lignes
1. GLOBAL : A CORRIGER LEGEREMENT. Gros progres vs v1 (marche sans saut unique, vie lisible a 1x, anatomie, eleveur anime), utilisable pour la laiterie apres 4 retouches.
2. Marche : appui sans patinage, 0,91 m/s ; 83 % de la foulee en 2 frames (0,56 + 0,45 m, 31 px@2x) : encore saccade ; envol sur 2 frames confirme ; veau 0,40 m/s avec bonds de 0,4 m.
3. Vie : mange/rumine/lèche/couchee OK (couchee exageree, 11-18 cm) ; boit toujours quasi statique (3-5 % de pixels, 1,3-2 px).
4. Gabarits : 4 silhouettes seulement ; les 3 robes d'un meme gabarit sont des clones (IoU 1,000) ; libelles r12/r06 corriges, r07 a verifier.
5. Veau/eleveur : eleveur anime et accroupi, biberon au museau ; en SE la tete du veau est cachee par l'eleveur, frange blanche en NO ; veau marche par bonds.
6. En jeu : branchement E/O/SE/SO seulement (couchee penchee), vache de 19 px a l'echelle carte (detail perdu) ; defaut du jeu inchange.
