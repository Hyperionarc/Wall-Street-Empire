# Reaudit independant : laiterie int v17 / ext v13 (vaches v42 en 3D directe), commit feb4a47

Auditeur independant, rien corrige ni genere. Lu a 100 % (PNG 1x) ET 300 % (recadrages du @2x x1,5), composite gris (60,64,72), compare a v16/v12.
`[MESURE]` = script (`reaudit_laiterie_v17_v13/ouv.py`, BFS), `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie.
Preuves JPEG : `reaudit_laiterie_v17_v13/`.

## Verdict : LIVRABLE (montrable a Remy), avec reserves mineures

Progres reel et visible sur ce que Remy reproche : troupeau enfin varie et lisible, ouvertures coherentes, paire veau+eleveur
degagee. Reserves : biberon illisible, yeux tres petits, bras de traite bleus visibles sur ~8 des 12 vaches du carrousel.

## (a) Vaches en scene

- **Variete [OEIL, 100 % et 300 %]** : v16 = troupeau noir-blanc / rouge-blanc repetitif (vaches v3). v17 = noir-blanc, brun-blanc,
  acajou, chataigne, fauve, creme, gris ardoise, blanc a taches orangees, melanges dans chaque rangee, sans deux voisines
  identiques (`centre_300_...`, `nord_300_...`). Palette credible, pas de rainbow. Reste une dominante Holstein/roux (~60-70 %),
  normal. r05 (rose) et r08 (noire) exclues par la scene : aucune vache rose, aucune tout-noire.
- 92 instances, 67 maillages uniques (v16 : 77) [MESURE meta] : 25 vaches partagent un maillage avec une autre ; je n'ai vu
  aucun doublon voisin identique [OEIL]. Detecteur de doublons de pixels : 0.
- **Lisibilite 300 %** : tete, oreilles, museau, 4 pattes, pis lisibles. Oeil = petit point blanc/sombre (quelques px), sans
  bille ni debordement. Pas de « bloc » informe.
- **Lumiere / ombres** : vaches rendues dans la meme scene 3D : ombres portees au sol dans la meme direction que les humains et
  barrieres, eclairage et teintes harmonises avec le decor [OEIL] (net progres sur l'ancien collage de sprites).
- 100 % : vaches petites mais distinctes par la couleur ; l'effet est perceptible des l'apercu global (`int_v17_100_gris.jpg`
  contre `int_v16_100_gris.jpg`).

## (b) Ouvertures int / ext : 37/37

[MESURE] pour chaque ouverture, projection exacte (cam_int / _camera_ext) puis contraste interieur-du-quad contre mur voisin :
- Murs lointains en interieur (N1-N3, FN1-4, FO1-5, FB1-3) : contraste 56-160 en int (ouverture/vitrage franc), ~0-17 en ext = non
  visibles de l'exterieur car du cote cache de la camera : coherent par geometrie, pas une incoherence.
- Murs proches (E1-E3, S1, A1, R1, FE, FS, FA, FR1) : contraste 80-185 en ext (ouverture ou fenetre nette), faible en int
  (mur decoupe, remplace par cadres vitres/portes ouvertes, bord a bord) : coherent.
- **FA3-5 (fenetres hautes de l'aile sud decalees)** : v16/v12 FA3 non visible a l'ext (contraste 5), FA4 98,9 ; v17/v13 : 158 / 155 / 152
  partout nettes [MESURE] et placees pareil en int [OEIL, `ext_fenetres_quads.jpg`]. Corrige.
- **N1-N3 fermees** [OEIL, `int_portes_quads.jpg`] : trois grands vantaux verts pleins, plus de vide ; N1 et N2 masquees en
  partie par des balles de foin (normal). Aucune des 37 ouvertures n'ouvre sur du noir/transparent sans raison ; E1, E2, E3, A1, R1
  sont des portes ouvertes voulues, identiques int/ext (`ext_portes_quads.jpg`).
- Reserve mineure : FA1 est cachee en ext par le camion citerne [OEIL].
- `inventaire_ouvertures_v17_v13.md` : 37 lignes, concordant avec les positions projetees.

## (c) Circulation

- BFS [MESURE, 76 logettes] : humains seuls 0 rupture a 0,3 / 0,4 / 0,5 m ; vaches mobiles une par une : chaque vache « recule » ne
  bloque que sa propre logette ; test « tout fige » = 76 (artefact connu : une vache « marche » sur la sortie du carrousel).
- Couloirs : 2 vaches en marche, 0 humain fixe, 0 vache arretee [meta producteur C10, confirme a l'oeil `centre_300` : l'allee
  centrale n'a que le tracteur et un ouvrier] ; 0 equipement dans les couloirs.
- **Vache de E2** : sur ses quatre pattes, pieds au sol, devant la barriere de sortie [OEIL, `int_E2_300.jpg`] . A l'ext, une vache se tient sur la rampe E2 [OEIL].
- **Carrousel** [OEIL `int_carrousel_v17_300.jpg`] : 12 vaches dans 12 postes, tete vers l'exterieur. Bras de traite bleus visibles
  sur environ 8 (cote interieur/fond et lateral) ; ceux des vaches de premier plan sont masques par leur propre corps et la lisse.
  Equivalent a v16 (composantes bleues 33 -> 31 [MESURE]) : pas de regression, mais pas « 12 sur 12 visibles ».

## (d) Paire veau + eleveur + biberon (aile nord-ouest)

[OEIL, `paire_veau_eleveur_300_v16_gauche_v17_droite.jpg`] : en v16 un cadre vitre vert barrait la paire ; en v17 elle est
**degagee** (fenetres hautes decalees, plus de cadre dessus). L'eleveur accroupi tient le veau, mains vers la tete du veau ; le
veau est a cote d'un 2e veau en case. Le biberon n'est **pas identifiable** a 300 % (objet de quelques px). Pas masque par l'arbre ni
les fenetres. Lisible comme « un homme soigne un veau », pas comme « tetee au biberon ».

## (e) Levitation, flou, maillage

- Levitation : aucune vue sur les 7 zones lues a 300 % (carrousel, logettes N/centre/E, nurserie, E2, paddock ext) ; producteur C3 : 0 [non
  re-mesure].
- Blocs mous : **31 annonces = 31 fausses alertes** [OEIL, `blocs_mous_31.jpg`] : tous sont des pans de mur lisses/degrades,
  aucun sur une vache, un humain ou un equipement (v16 : 29).
- Artefacts de maillage ou d'instances (vache coupee, fantome, bande, fusion de corps) : aucun vu ; vaches se touchent legerement
  (2 par logette) sans fusion.

## Exterieur v13

Paddock [OEIL `ext_paddock_300.jpg`] : 8 vaches en 4 robes (noir-blanc, rouge, rouge-blanc, brune) ; plus varie qu'en v12, mais moins
qu'a l'interieur (pas de fauve/creme/gris). Eleveur et veaux sous igloos visibles, non masques. Fenetres de l'aile reajustees. Aucun
defaut bloquant.

## Comparaison v16/v12 : progres reel ?

**Oui.** Gains nets : diversite des robes, coherence lumiere/ombres, paire degagee, fenetres hautes alignees int/ext. A l'identique :
plan, circulation, humains, equipements (0 regression de circulation, couloirs toujours vides).

## Non mesure

Levitation point par point, integration moteur du jeu, rendu sur telephone reel, la perception de Remy.

## Retouches mineures

1. Rendre le biberon lisible (couleur contrastee, un peu plus gros) a 300 %.
2. Autoriser un peu de fauve/creme/gris dans le paddock ext.
3. Verifier que les 12 bras de traite sont visibles (ou accepter l'occlusion des vaches de premier plan).
4. Deplacer le camion citerne pour decouvrir FA1.
