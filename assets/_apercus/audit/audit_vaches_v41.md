# Audit independant : vaches_v41 (commits 1eb05f8 / 061ad1d)

Auditeur independant, rien corrige ni genere. 100 % (@1x brut) ET 300 % (@4x reduit x0,75), composite gris (60,64,72),
compare a v3 et v4. `[MESURE]` = script (`audit_vaches_v41/m.py`), `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie.
Preuves (JPEG) : `audit_vaches_v41/` (planches v3 / v4 / v41 en lignes).

## Verdict : LIVRABLE AVEC RETOUCHES

Progres net et visible sur les robes (c'est le vrai gain) et sur la tete (oeil lisible, museau plus court, cou plus present).
Mais trois defauts nouveaux ou aggraves : oeil « globuleux » trop blanc, roan en « semis de taches », texture laineuse
sur les robes uniformes (aspect mouton, bosses musculaires). Pas de regression d'ancrage ni d'animation.

## Reponse franche : a 100 % telephone (x3), l'ecart avec v3 est-il perceptible ?

- **Couleurs / robes : oui, tres.** Sur les 12 robes (planche `robes_100_...jpg`), 8 changent de teinte franchement
  (brun, gris ardoise, rouan, fauve, creme, acajou, chataigne) ; v3/v4 etaient 7 noir et blanc + 4 roux/blanc.
- **Oeil : oui.** Point blanc de 1-2 px visible sur r01 et r08 ; en v3/v4 aucun oeil lisible a 100 % [OEIL, `tetes_100_x5`].
- **Forme / nettete : non, a peine.** Silhouette, pattes, pis restent a l'echelle ; l'amelioration de forme (tete plus courte,
  cou plus epais) ne se voit qu'a 200-300 %. Sur v3 le grain/escalier etait deja peu visible a 100 %.
- Conclusion : Remy verra « des vaches de couleurs variees avec un oeil », pas « un autre niveau de rendu ».

## (1) Tete / oeil

- r01 et r08 : oeil visible a 100 % (point blanc) et a 300 % (disque blanc avec pupille sombre) [OEIL].
- **Reflet trop fort : confirme.** A 300 % l'oeil est une bille blanche saillante qui deborde de la silhouette en vue 3/4 haute
  (NE, poses `rumine`/`debout`) : regard « ecarquille / googly ». A reduire (~30-40 %) avec pupille/iris dominants.
- Museau : plus court et large que v4 (net progres), legerement conique/en bloc de profil (confirme l'auteur). Mufle
  rose/noir lisible, narine peu marquee [OEIL].
- Oreilles : lisibles, couleur de la robe, mieux inserees qu'en v4.

## (2) Encolure / fanon / tete non collee au garrot

- Debout et rumine : encolure nettement plus epaisse, creux entre tete et garrot lisible [OEIL @300 %].
- Mange / boit : la tete descend avec un cou visible, plus de « tete collee » ; en boit r09/r10 SE la tete passe sous la
  ligne d'epaule, acceptable. Fanon : plis legers visibles en vue 3/4, quasi nul en profil strict (confirme l'auteur) [OEIL].

## (3) Robes

- **Bords nets** : gradient 98e centile des taches 60 (v3) / 50 (v4) / 52 (v41) niveaux/px [MESURE] ; visuellement les taches
  sont maintenant franches, sans escalier (v3) ni flou (v4) [OEIL]. Gain reel mais modeste en chiffres.
- **Grain** : bruit en zones lisses v3 3,80 / v4 1,95 / **v41 4,40** [MESURE]. Le pelage micro-texture est revenu, plus fort
  que v3 : sur r03 (ardoise), r07 (fauve), r10 (creme) on lit « laine/mouton » plutot que poil ras [OEIL @300 %].
- **12 robes distinguables a 100 %** [OEIL + MESURE] : paires dont la couleur moyenne est < 25 de distance : 9 (v3) / 10 (v4) /
  **4 (v41)**. Restent proches : r04/r06 (Holstein blanches, 18), r01/r03, r07/r11 (10), r01/r02 (22). A 100 %, j'en compte
  10 vraiment distinctes (r04 ~ r06 et r09 ~ r11 restent des quasi-jumelles).
- **Palette** : credible dans l'ensemble (brun/blanc, fauve, creme, chataigne, acajou/blanc, noire), pas de rainbow.
  Reserves : r03 « bleue grise » tire sur le bleu-gris froid (peu courante en laitier, mais existe) ; **r05 « rouan »
  est faux** : c'est du blanc avec un semis dense de petites taches rouges concentre sur le dos et le cou, aspect
  « rougeole », pas des poils mêles uniformes [OEIL @300 %, `robes_300_v41_SE.jpg`].
- Bosses musculaires sur robes unies (r03, r07, r10, r12) : **confirmees**, ronds d'epaule et de hanche en relief, lisibles
  comme des « boules » sur r10/r12 en E et sur r08/r06 en SE/NE.

## (4) Veau et paire

- **12 robes** pour veau (debout/couche/marche/tete_*) et paire_biberon [MESURE index : 12/12 chacun].
- **Tetee** [MESURE metadonnees, minimum sur les 12 robes, px@1x] : bouche 12,0 / 11,8 / 11,3 / 11,5 (NE/SE/SO/NO),
  machoire 8,1 / 6,5 / **5,7 (SO)** / 7,8. Machoire SO >= 5 px : **OK** (v4 : 2,6). Pixels changeant entre frames : 120-408 px@1x,
  la scene bouge reellement.
- Pas de bande blanche au cou [OEIL @300 %] : seulement la liste de tete.
- Tete du veau tres relevee en `tete_levee` : visible mais pas aberrante ; en `tete_biberon` la tete suit bien le biberon [OEIL].
  Veau couche propre, sans membre flottant.

## (5) Cuisse / sabots

- Sabots : noirs et distincts a 300 % (v3/v4 : invisibles), a 100 % un point sombre [OEIL] : OK.
- Pli d'ombrage cuisse de v4 : disparu, remplace par la bosse de hanche ronde (voir 3) : deplace plus que resolu.

## (6) Marche / couchee / ancrage

- Marche (3 robes x 3 directions, 12 frames) [MESURE] : IoU consecutif min 0,783 (v4 0,784), saut de centroide <= 1,6 px@2x
  (identique), scintillement max 2,5 (v4 3,1). Pas d'artefact [OEIL, `marche_couchee_v41_300.jpg`].
- Couchee : 6 directions propres, pattes repliees, aucune partie flottante [OEIL].
- **Ancrage inchange** [MESURE v4 -> v41, 9 poses] : decalage de centroide <= 0,5 px@2x (<= 2,1 px@2x en mange/boit, tete
  qui bouge), pied bas <= 1 px, 0 cellule coupee sur 308.

## Defauts declares par l'auteur

| Declare | Verdict |
|---|---|
| museau un peu conique | Confirme, leger |
| reflet d'oeil fort | Confirme, a reduire (bille blanche saillante a 300 %) |
| encolure fine en profil strict | Confirme, fanon quasi nul de profil |
| bosses musculaires sur robes unies | Confirme, plus visibles que « un peu » |
| tete du veau tres relevee | Confirme en tete_levee, acceptable |

## Non mesure

Integration moteur, rendu de nuit, essai sur telephone reel (simule par reduction x3).

## Retouches demandees (ordre d'impact)

1. Robe r05 : vrai rouan (melange fin et uniforme de poils blancs/roux) ou la remplacer par une pie plus classique.
2. Texture de pelage : baisser le grain sur r03/r07/r10 (bruit 4,4 -> ~2), supprimer l'effet laine.
3. Lisser les bosses d'epaule/hanche sur robes unies (relief de normale plus faible).
4. Oeil : -35 % de taille, iris sombre dominant, catchlight plus petit, ne pas deborder du crane en 3/4.
5. Separer r04/r06 et r09/r11 (robes quasi jumelles a 100 %).
6. Fanon et epaisseur d'encolure en profil strict.
