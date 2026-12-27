# Audit independant : tests foin / litiere / balles / fumier (int v18 en test, commit ba18433)

Auditeur independant, rien corrige ni genere. Zones A (NE, table d'alimentation + balles rondes) et B (milieu) du dossier
`laiterie_v9/foin_v18_tests/`, comparees a int v17 (`ferme_bovins_int_v17@2x.png`) **aux memes pixels** : recalage par correspondance de
gabarit (A = (864,72), B = (576,144) en 1x, 316x230 px). Lu a 100 % (= telephone x3) ET 300 %, gris (60,64,72).
`[MESURE]` = script, `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie. Preuves JPEG : `audit_foin_v18_tests/`.

## Verdict : LIVRABLE AVEC RETOUCHES (direction validee, a re-rendre avec les corrections)

Le foin, la paille et les balles rondes passent de « boudins jaunes en cubes » a du fourrage credible. Le fumier est encore un blob.
Les balles carrees ne sont dans aucune des deux zones testees : non jugeables. Aucune regression dans les zones.

## (1) Foin / ensilage en table d'alimentation

- **v17** : mur continu jaune uni, bord a cubes (voxels), aucune texture : « boudin » [OEIL]. **v18** : monticule de brins fins orientes, melange
  or / paille / olive, volume irregulier, ombres portees sur le sol, extremite gauche du tas plus sombre/olive (ensilage ou foin humide : [HYPOTHESE]) [OEIL @300 %].
- Detail [MESURE, variance du Laplacien, zone table A, @300 %] : 238 -> **1783** (x7,5) ; zone paille : 93 -> 618 ; balles 39 -> 519.
  Pas de flou : les brins sont nets a 300 %.
- **Pas de bruit colore** : ecart-type de teinte 27 -> 33 sur la table, dans la gamme or / olive ; aucune teinte hors fourrage
  visible a l'oeil [MESURE + OEIL].
- Limites : (i) le tas est regulier sur toute la longueur (boudin allonge) : on ne voit **pas de gradient « consomme » cote cornadis**
  (pas de bande de beton nu devant les cornadis, pas de decroissance) [OEIL] ; (ii) teinte un peu terne/sombre a 100 % vs le jaune vif
  de v17 : plus realiste mais moins « lisible » comme foin pour un joueur ; (iii) l'ensilage ne se distingue du foin que par le
  bout olive.

## (2) Litiere

- v17 : dalles jaune lisse bien decoupees (plaques) ; v18 : **paille en brins** epandue, bords irreguliers, quelques brins debordent sur
  l'allee (naturel), sol visible entre les brins, vaches couchees/debout dessus sans interpenetration visible [OEIL @300 %].
- Reste : l'epaisseur est homogene sur toute la logette, pas de creux de couchage marque ni de zone souillee/propre contrastee dans
  les logettes testees (le code prevoit `souillure`, non visible).

## (3) Balles

- **Rondes (A, fond)** : v17 cylindres lisses sans relief ; v18 filet/ficelles en spirale, brins qui depassent, bords irreguliers [OEIL].
  Proportions realistes : diametre ~1,2-1,3 m, largeur ~1,2 m (R 0,62 / L 1,2 par defaut dans le code ; a l'echelle de la vache de 1,45 m au garrot, un peu petites pour des balles rondes courantes de 1,2-1,5 m, acceptable) ; deux balles
  accolees, ombre de contact presente. Texture lisible a 300 % et a 100 %.
- **Carrees** : **aucune dans les crops A/B** (le code place les piles en zone u 44-46 / v 38-41, hors des crops fournis) : non jugees.
  Dimensions codees 0,40 x 1,15 x 0,43 m : un peu longues pour une petite balle carree standard (~0,9 m) [lecture du code].

## (4) Fumier

- v17 : polygones plats, bords anguleux, translucides : « blobs » faceted. v18 : forme arrondie, grain, reflet leger, bord un peu
  irregulier [OEIL @300 %].
- **Encore un blob** : zone B, deux galettes fusionnees en forme de « Mickey » ~3 m de large, uniformes, plates, sans pailles ni
  relief ni eclaboussure ; trop grandes pour une bouse. Les petites galettes ovales (a droite) sont correctes. L'auteur dit l'avoir
  corrige dans le code sans re-rendu : **non verifiable ici**.

## (5) Ombres de contact / lumiere

Paille et tas projettent une ombre dans la meme direction que les vaches et les humains, assombrissement au pied des tas et sous les
balles ; teintes coherentes avec les vaches v42 [OEIL]. Les vaches sont pixel-identiques a v17 dans les zones (voir 6).

## (6) Regressions [MESURE]

Difference de pixels v17 -> v18 (|delta| > 40) : A 7,2 %, B 4,3 %, **toutes situees sur le foin, la paille, les balles et le fumier**
(`diff_A/B_px_change_40.jpg`) ; murs, sols, humains, vaches, barrieres, cornadis : inchanges. Plan et circulation identiques ;
couloirs restent vides (seuls tracteur, ouvrier et brouette, comme en v17) [OEIL]. La paille debordant sur l'allee ne l'encombre pas.

## (7) Progres perceptible face a v17 ?

- **A 300 % : oui, net** (foin, paille, balles : un autre niveau).
- **A 100 % telephone (x3) : oui, modere mais perceptible** : les boudins jaunes uniformes laissent place a des tas de brins plus sombres,
  a une paille visible dans les logettes et a des balles texturees (`zones_A_B_100_...jpg`). Moins spectaculaire que sur les vaches (v42),
  surtout parce que le jaune vif de v17 etait plus voyant.

## Non mesure

Balles carrees, zone sud-est (cage de parage), ensilage distinct, rendu complet de l'image v18, performance, correctifs post-rendu de l'auteur.

## Retouches classees

1. **Fumier** : re-rendre avec les galettes corrigees ; eviter les fusions, reduire la taille (0,5-1,0 m), ajouter paille/relief.
2. **Table d'alimentation** : creer un gradient de consommation (tas bas / bande nue devant les cornadis), par un profil decroissant.
3. **Litiere** : creux de couchage, alternance propre / souillee.
4. **Teinte du foin** : un peu plus doree et claire pour garder la lisibilite a 100 %.
5. **Balles carrees** : verifier au re-rendu (longueur ~0,9 m, texture non terne) ; non jugees ici.
6. **Ensilage** : differencier du foin (teinte olive plus marquee, surface lisse tassee).
