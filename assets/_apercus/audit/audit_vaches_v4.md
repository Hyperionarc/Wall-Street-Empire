# Audit independant : vaches_v4 (commit 9f44ce1 / 7453db2)

Auditeur independant, rien corrige ni genere. Lecture a 100 % ET 300 %, composite sur gris (60,64,72).
`[MESURE]` = script (`audit_vaches_v4/metr.py`, `metr2.py`), `[OEIL]` = lecture des images, `[HYPOTHESE]` = non verifie.
Preuves (JPEG) : `audit_vaches_v4/`.

## Verdict : LIVRABLE AVEC RETOUCHES

v4 est meilleure que v3 (plus propre, plus lisse, oreilles et pis mieux formes), mais le gain est modere
et ne regle pas ce que Remy a juge « nul » : tete, encolure, yeux, robes en aplats flous. A 100 % (taille du jeu)
v3 et v4 sont quasi indiscernables (planche `x100`, [OEIL]). A garder comme base, pas comme « rendu AAA ».

## Ce qui est mieux (v4 vs v3)

- Nettete / proprete [MESURE, @2x, 12 robes x 4 directions] :
  bruit dans les zones lisses 3,80 -> 1,95 (divise par 2) ; transition d'alpha au bord 0,96 -> 0,77 px ;
  @4x natif : 0,42 px. Plus de pixels « escalier » ni de grain sur le pelage a 300 % [OEIL] (`E_r01_x2_...jpg`).
- Silhouette : oreille = vrai pavillon lisible, plus de « cheveu » parasite a l'oreille ; mufle rose/noir lisible ;
  pis avec trayons visibles de profil (v3 : bloc rose sans trayons) [OEIL].
- Marche : 12 frames, vitesse de pied d'appui identique a v3 (6,4 px@2x/frame, ecart 0,2) = pas de glissement
  [MESURE sur metadonnees de rig, identiques a v3] ; saut de centroide <= 1,4 px, IoU consecutif min 0,78 / 0,81 / 0,94,
  scintillement couleur 1,0-2,2 (v3 : 1,2-2,6) ; frames contigues sans artefact [OEIL] (`marche_v4_zoom.jpg`).
- Couchee : 6 directions, pattes repliees, tete posee, aucun membre flottant ni decoupe [OEIL] (`couchee_v4_300.jpg`).
- Ombre : fichier separe, RGB moyen 16 (noir), alpha moyen 62 / max 118 (v3 : 68 / 108). Elle n'est donc pas « grise »
  dans l'asset ; si elle parait grise en jeu c'est l'opacite d'affichage, pas le fichier [MESURE].
- Poids : @4x natif, @2x/@1x par reduction (jamais d'agrandissement) : coherent avec ce qu'annonce `index.json`.

## Ce qui reste insuffisant

1. **Tete / yeux** [OEIL @300 %] : l'oeil est un point minuscule, sombre, souvent invisible sur robes foncees (r01, r08) ;
   v3 avait au moins un reflet blanc. Mufle et oreilles lisibles, mais la tete de profil est longue et plate
   (confirme la remarque de l'auteur), fine par rapport au corps. En vue 3/4 (SE) la tete est un bloc sans traits.
2. **Encolure** : mince et sans fanon/pli, la tete semble « collee » au garrot, surtout en poses `mange`/`boit`
   (tete baissee) [OEIL]. Confirme.
3. **Robes** : 12 robes, mais les limites de taches sont plus molles qu'en v3 (gradient 98e centile des bords
   de taches 60 -> 50 niveaux/px [MESURE]) : couleurs de sommets interpolees = taches floues, pas de poils ni
   de relief. Cote AAA : on lit « peluche lisse ». Pli d'ombrage a la cuisse visible en SE/E sur r01 et r12 [OEIL].
4. **Distinction des 12 robes** [MESURE, difference moyenne de couleur entre robes, 0-255, meme direction] :
   toutes distinctes en silhouette+couleur (min 33), mais 4 paires proches : r04/r06 (32,5), r02/r08 (33,2),
   r09/r11 (36,4), r03/r10 (37,7). Sur 12 robes, 7 sont noir et blanc (r01, r02, r04, r05, r06, r07, r08) :
   a 100 % on en distingue environ 6-7 reellement differentes [OEIL]. Amelioration : r08 est maintenant
   vraiment sombre (39 % de pixels < 70 contre 18 % en v3), donc r02/r08 s'ecartent un peu (26 -> 33).
5. **Sabots** : petits blocs sombres, lisibles a 300 %, invisibles a 100 % ; pas de detail (fente, usure) [OEIL].
6. **Veau** : meilleur que v3 (tete plus grosse, oreilles, poses couche et tete_levee sans bavure), mais seulement
   6 robes sur 12 (r01 r03 r04 r06 r09 r10) [MESURE index]. Robe r04 couche : grosses plaques noires a bord flou.
7. **Poses sans direction E/O** : `traite` et `leche` n'existent qu'en 4 directions (NE/SE/SO/NO) [MESURE index],
   comme en v3 ; rien de nouveau.

## Veau + eleveur + biberon (paire_biberon)

- 3 frames, 4 directions, robes r01/03/04/06/09/10 [MESURE].
- Amplitude de la tetee [MESURE sur metadonnees bouche/machoire, px@1x] : bouche 8,6 / 7,2 / 6,0 / 8,2
  (NE/SE/SO/NO), machoire 5,6 / 4,5 / 2,6 / 5,5. Mouvement visible >= 5 px dans les 4 directions pour la bouche ;
  pour la machoire seules NE et NO atteignent 5 px (SO 2,6). Changements de pixels entre frames : 99 a 530 px,
  bbox 31-52 x 34-51 px@1x [MESURE] : la scene bouge reellement.
- Pas de bande blanche au cou du veau [OEIL @300 %] : le cou est de la couleur de la robe ; une bande blanche existe
  seulement sur la liste de la tete (marquage normal, r01) et non en collier.
- Biberon : au contact du mufle dans les 4 directions, tenu en main par l'eleveur (humain v2 3D, bleu, bandeau rouge,
  bottes vertes) [OEIL] ; ameliore par rapport a v3 (veau plus lisible, plus de grain). L'eleveur est tres proche
  de v3 (meme modele).

## Defauts declares par l'auteur : confirme / infirme

| Declare | Verdict |
|---|---|
| sprite un peu mou | Confirme sur les taches (gradient -17 %), mais bords et grain nettement meilleurs ; mou != flou |
| tete longue de profil | Confirme [OEIL] |
| encolure mince | Confirme [OEIL] |
| pli d'ombrage cuisse | Confirme sur r01/r12 |
| ombre devenue grise | Non confirme dans l'asset (noir, alpha 62) ; verifier l'opacite cote moteur [HYPOTHESE] |
| veau 6 robes | Confirme [MESURE] |

## Non mesure

- Integration moteur (le jeu charge-t-il bien vaches_v4 ?) : non audite, uniquement les assets et planches.
- Lisibilite sur telephone reel : simulee par reduction 300 % (x3 du 1x), pas testee sur appareil.
- Distinction des robes en conditions de jeu (eclairage, nuit) : non testee.

## Retouches demandees (par ordre d'impact)

1. Tete : raccourcir le museau, elargir le front, oeil plus gros avec reflet clair (>= 2 px@1x), repli de paupiere.
2. Encolure : epaissir et ajouter fanon + creux d'epaule ; raccorder tete/garrot en poses tete basse.
3. Robes : bords de taches plus nets (texture et non seulement couleurs de sommets), micro-relief de poils ;
   differencier r04/r06 et r02/r08 (tailles de plaques, teinte de fond).
4. Veau : passer a 12 robes ou au moins 9 ; fixer la machoire en SO (>= 5 px).
5. Corriger le pli d'ombrage de la cuisse.
