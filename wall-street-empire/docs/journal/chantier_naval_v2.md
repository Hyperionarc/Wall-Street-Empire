# Journal : chantier naval v2 (producteur 3D)

## Mission
Retour de Rémy sur le chantier naval : le chantier est « vraiment mieux » (cale, bateau en construction, portique jaune, hall, atelier : à garder), mais certains bâtiments
manquent de recul / ont un petit lag, et il y a des artefacts : « une espèce de bateau sous un ponton » (géométrie et usage absurdes) et un remorqueur amarré à l'arrière,
qui n'a pas de sens ; il devrait être au milieu de l'eau et ressembler à un vrai remorqueur.

Règle de la maison : `chantier_naval`, `chantier_travelift`, `port_remorqueur_ne` ne sont pas réécrits ; tout est livré en `_v2`, derrière l'interrupteur `?cn=v2`
(éteint par défaut, le rendu par défaut du jeu est inchangé).

## Comment tester
```
python3 wall-street-empire/tools/build.py          # city.html est périmé par rapport à game.template.html
ouvrir wall-street-empire/city.html?cn=v2          # sans ?cn=v2 : rendu d'avant, inchangé
```
Les chantiers sont à (85,33) (ville) et (86,27) (joueur, à poser avec l'outil Chantier naval). Commander un navire (cargo, yacht) : la coque apparaît à flot au quai
et le remorqueur vient se placer au milieu du bassin avec une aussière tendue vers la poupe. Sans commande à flot, il attend au large, sans aussière.
Planches : `assets/_apercus_jeu/chantier_naval_v2/` (`planche_avant_apres.png` 3 vues en 1280 × 800, `planche_repos_et_ancrage.png`, `planche_sprites_v2.png` à 100 %).
Captures brutes : `avant_*`, `apres_*`, `repos_proche_joueur`, `ancrage_*` (outil : `tools/capture_chantier_v2.js`).
Test : `tools/tests/t147_chantier_naval_v2.js`. Mesure : `tools/fps_chantier_v2.js`.

## Causes trouvées (pas d'hypothèse : lues dans le code et vues en capture à 100 %)
1. **« Bateau sous un ponton »** : deux sources cumulées.
   - Les coques à flot (`cnHullAfloat`) étaient posées à X = 30,6 m, soit **sous la tête du quai** (quai jusqu'à X = 30, jupe de quai à −1,55 m) : l'étrave disparaissait sous la dalle
     et on lisait une coque coincée sous le quai / le ponton.
   - L'élévateur à bateaux (`chantier_travelift`, portique bleu) : les sangles pendaient aux poutres à 2,9 m **à côté** du yacht (elles ne le touchaient pas) et le yacht de 8,4 m
     dépassait des jambes du portique : un bateau sans suspension, sous un cadre.
2. **Remorqueur** (`port_remorqueur_ne`, 105 px, un sprite d'avant le chantier HD) : collé à la poupe de la coque, en « poussée » contre le navire, sans aussière, sans ombre ni sillage,
   orienté au hasard ; trop petit (≈ 12 m à l'échelle de la case) et sans aucun trait de remorqueur.
3. **Texture « mouillée » du pied de quai** : le mur de quai immergé utilisait une texture à barres qui donnait des traits en pointillé / blocs (artefact visible sous la tête de quai).
4. **Recul / lag** : voir plus bas (mesures, ce qui est vérifié et ce qui ne l'est pas).


## Révision v3 (retour de l'audit indépendant, commit 0eb251e : A CORRIGER, 0 critique, 3 majeurs)
`?cn=v2` reste l'interrupteur ; il charge maintenant les sprites **v3** (les v2 restent sur disque, rien n'est réécrit ; `chantier_naval_v2` est conservé tel quel).
| Retour de l'audit | Cause | Correction v3 |
|---|---|---|
| Majeur 1 : pas d'eau visible entre l'arête de la tête de quai et l'étrave (recouvrement 5-15 px) | 4 m ne se lisent pas à l'écran : la dalle (jupe de quai) et le pont du navire se recouvrent en projection | proue à **X = 46 m** (16 m = 1,6 case d'eau libre, mesuré sur capture). Le ponton passe de 28 à **50 m** (`chantier_ponton_v3`, 5 × 1 cases : grue en x = 17 m, passerelle en x = 29 m) pour porter encore une coque de 28 m. Plus de poupe de yacht sous la passerelle |
| Majeur 2 : aussière = bâton rigide vers la superstructure | point d'arrivée à `X - 1,4 m` du tableau, donc dans le château ; segment quadratique à flèche 3,5 px | arrivée à une **bitte de poupe dessinée** (coin du tableau côté remorqueur, hauteur de pont), **courbe parabolique** à flèche proportionnelle à la longueur (`cnRope`), contour sombre + cordage clair ; départ au rouleau de l'arche du remorqueur |
| Majeur 3 : remorqueur aussi long et massif que le cargo de 27 m | tug 28 m x 8,4 m | `chantier_remorqueur_v3` : **19 m x 5,7 m** (même modèle, échelle 0,68, `TS` dans `chantier.js`) ; propulseurs azimutaux lisibles : deux tuyères sous la poupe (vues par transparence), deux nuages d'écume d'hélices |
| Majeur AAA : barge grise du yacht | stade 3 = coque d'apprêt grise + bloc blanc | `coque_yacht_3_v3` (à flot, armement) et `coque_yacht_4_v3` (livré) : coque peinte à liston bleu, hublots, rouf à vitrage continu et pare-brise incliné, pont de teck, plateforme de bain, flybridge à hard-top, arche radar, filières (stade 4). Le yacht sur cale (stade 3 d'apprêt) reste en apprêt |
| Mineur : sangles du travelift hors de la coque | portique trop large (5,8 m) pour un yacht de 1,9 m | `chantier_travelift_v3` : portique resserré (3,6 m), yacht 7,6 m, **élingues verticales le long du bordé et sous la quille**, étriers jaunes |
| Mineur : pas de remous autour des coques à quai | | ombre sur l'eau, liseré d'écume (dessiné sous la coque : le bord opposé n'apparaît plus sur le pont), deux rides qui s'écartent, moustache d'étrave (`cnHullWater`) |
| Mineur : pas d'amarres | | 4 amarres par coque contre le ponton (traversiers + gardes) vers les bittes du ponton, 2 traversiers vers la coque voisine pour la seconde (`cnMoor`) |
Fichiers : `chantier.js` (`chantier_remorqueur_v3`, `chantier_ponton_v3`, `chantier_travelift_v3`, `coque_yacht_{3,4}_v3`), `game.template.html` (`CN2_DIM`, `cnWater2`, `cnHullAfloat`, `cnHullWater`, `cnMoor`, `cnRope`), `pack_chantier_v2.py` (accepte `_v3`).
Planches : `planche_avant_apres_1.png` (normal + zoom ville), `planche_avant_apres_2.png` (zoom joueur + bassin), `planche_repos_et_ancrage.png`, `planche_sprites_v3.png` (v2 / v3 à 100 %).
Limites assumées : le remorqueur de 19 m reste plus large que la coque stylisée du cargo (4,6 m) ; le yacht à flot n'a pas de vitrage avant visible depuis la caméra ; les sangles du travelift sont en partie masquées par la poutre proche.

(Sections suivantes : état de la v2, conservé pour l'historique.)

## Corrections livrées
| Sprite (assets/phase2_hd/) | Taille | Contenu |
|---|---|---|
| `chantier_naval_v2.png` | 1200 × 912 (haut vide rogné : 1153 avant) | Même chantier (cale, navire en construction, portique, hall, atelier, parc à blocs), seul le mur de quai immergé change : béton immergé uni `#506a74`, plus de barres. |
| `chantier_remorqueur_v2.png` | 891 × 516, cadre 3,2 × 1,24 cases | Remorqueur portuaire ASD 28 m × 8,4 m (rapport 3,3) : coque rouge à tableau arrière, liston et **ceinture de défense** noire, **pneus d'étrave**, **timonerie haute à l'avant** (vitrage incliné, ailes de passerelle, feux rouge / vert), **deux cheminées**, mât radar, **treuil de remorquage et arche à rouleau à l'arrière**, guindeau, bittes, 2 monitors incendie, radeaux, filières, feux de mât et de poupe, étrave haute. Ombre portée dans le cadre. |
| `chantier_travelift_v2.png` | 408 × 362 | Yacht centré dans le portique, **sangles qui descendent des poutres sous la coque** (palonniers jaunes), la coque ne dépasse plus des jambes. |

Dans le jeu (`?cn=v2`, `game.template.html`, fonctions `cnWater2`, `cnTugPlan`, `CN_TUG`) :
- les coques à flot sont à X0 = **34 m** : 4 m de bassin libre entre la tête du quai et l'étrave (v1 : étrave sous le quai à 30,6 m) ;
- le remorqueur est **au milieu du bassin** (derrière la dernière coque + 10 m, à côté de l'axe), proue vers la mer, **aussière tendue** de l'arche arrière au bollard de poupe du navire
  (courbe légère, sombre + couleur de cordage) ; sans commande à flot, il attend au large avec une légère dérive ;
- **sillage / eau** : zone d'eau sombre de contact, mousse des deux hélices azimutales, traînée, liseré d'écume sur la flottaison, moustache d'étrave, ombre portée du sprite, léger tangage
  (`performance.now`) ;
- l'élévateur à bateaux du décor de quai (`CN_DECO`) passe en `chantier_travelift_v2` ;
- le remorqueur est visible tant que le chantier est à moins de 12 cases à l'ouest de la vue (marge élargie : sinon il disparaissait quand le chantier sortait du cadre).

Échelle : 1 case = 10 m ; remorqueur de port 28 m (brief : 28-32 m) ; la cale, le navire en construction et les coques commandées restent à leur échelle d'origine (cargo 27 m, pétrolier 28 m).

## Itérations visuelles (inspection à 100 %)
- Remorqueur : 3 versions. v1 trop sombre (la défense couvrait tout le franc-bord), bord libre trop court ; v2 plus clair, bande de défense réduite, timonerie raccourcie ; v3 largeur 9,2 → 8,4 m
  (proportions de remorqueur de port), arche arrière allégée, bas de coque. Un grand vide en haut du sprite venait de l'ombre qui sortait du cadre : corrigé, recadrage dans `pack_chantier_v2.py`.
- Élévateur : 2 versions (sangles, échelle du yacht, position des palonniers).
- Quai : barres en pointillé (v1) → dégradé (insuffisant, toujours des blocs) → béton uni (final) ; comparaison v1 / v2 en recadrage dans `planche_sprites_v2.png`.
- En jeu (dpr 2 puis dpr 1, 4 vues) : coque à 4 m du quai ; remorqueur en eau libre ; aussière ; marge de visibilité du remorqueur corrigée.

## Recul et lag : ce qui est mesuré
- **Cadrage / coupe** : aucun pixel non transparent sur les bords des sprites `chantier_naval`, portique, ponton, `_v2`, coques, stock, bloc, élévateur (aucune coupe par la bordure).
- **Ancrage** : `ancrage_proche_joueur.png` / `ancrage_proche_ville.png` superposent l'emprise 3 × 3 (losange magenta) au chantier : la dalle du sprite coïncide avec le losange à quelques pixels près
  (p2Fit0 centre le losange du sprite sur le centre de l'emprise pour tous les sprites du chantier ; aucun décalage d'une demi-case relevé). **Je n'ai pas trouvé d'écart d'ancrage à corriger.**
- **Images par seconde** : voir `tools/fps_chantier_v2.js`. Sous SwiftShader (rendu logiciel) et avec une machine à charge 30-40 sur 4 cœurs, le débit absolu (≈ 1-2 images/s) ne veut rien dire ;
  Relevé (1 passe, vue normale puis rapprochée, charge 36) : défaut 1,40 / 1,36 images/s, `?cn=v2` 1,33 / 1,21 images/s, soit un écart du même ordre que le bruit de la machine ; appels `drawImage` par image 305 → 309 (normal) et 141 → 196 (rapproché, scènes non identiques : le monde bouge entre deux chargements). v2 dessine 6 sprites de chantier par image pour 3,4 Mpx. **Le lag perçu par Rémy n'est donc ni confirmé ni infirmé par une mesure de fps réelle ; à mesurer sur une vraie machine avec `tools/fps_chantier_v2.js`.** (Le compteur de sprites du rendu par défaut est à 0 : ses sprites passent par l'atlas, non reconnu par le crochet ; seule la v2 est comptée.)
  Hypothèses plausibles à vérifier sur la machine de Rémy : le sprite du chantier ne pèse pas plus que d'autres bâtiments (1200 × 1153 px), mais il est dessiné deux fois par image (2 chantiers visibles)
  avec 6-8 sprites annexes ; le remorqueur v2 ajoute 1 sprite de 891 × 516 par chantier + quelques ellipses / courbes (négligeable).
- **« Recul »** : la phrase de Rémy peut viser le zoom de départ ou le fait que la hauteur du hangar / du portique sort du cadre en vue rapprochée ; aucun sprite n'est trop grand pour son emprise.
  Je n'ai pas modifié la caméra ni le zoom par défaut (hors périmètre).

## Défauts restants (honnêtes)
- À l'échelle, le remorqueur de 28 m écrase les coques commandées (cargo 27 m, pétrolier 28 m, stylisées courtes) : ce n'est pas un défaut du remorqueur, c'est l'échelle des coques ; à traiter dans le lot des coques.
- Le yacht du stade 3 se lit toujours comme une barge grise avec un bloc blanc (état du jeu, non touché).
- La géométrie d'aussière tire la coque par la poupe vers la sortie du bassin (poupe en premier) ; plausible pour un lancement en eau, à valider par l'audit.
- Le remorqueur n'a qu'une orientation (proue vers +X, la mer) ; pas de variantes selon le côté.
- Pas d'aussières d'amarrage sur les coques à quai.
- `city.html` committé est périmé : à reconstruire avant de tester ; le jeu par défaut n'est pas modifié.
- `t147` : 16 PASS / 0 FAIL, mais sur un build de test (`city_cn2_test.html`, non commité) et sous forte charge machine ; `t137` (chantier HD, rendu par défaut) : tous PASS sur ce même build.

## À faire vérifier par l'audit indépendant (le producteur ne se juge pas)
1. `?cn=v2` : plus aucune coque sous la tête du quai, plus de bateau sous un ponton, plus de pointillé sous le quai, travelift cohérent.
2. Remorqueur lisible comme un remorqueur (loupe 100 %), taille cohérente avec le quai, aussière plausible, sans aucune superposition au ponton ni aux coques.
3. Défaut inchangé : `avant_*` du dossier de planches identiques à un build sans mes changements (même octet pour octet n'est pas garanti : horloge du jeu).
4. fps sur une machine réelle, chantier de la ville et du joueur visibles à la fois.
