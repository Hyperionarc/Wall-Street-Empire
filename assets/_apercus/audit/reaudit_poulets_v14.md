# Re-audit independant poulets ext v14 + int v10 (commit a17ea1d)

Images sur gris 226. [MESURE] = mon script (je n'ai utilise aucun controle du producteur, K5 ni ecart-type de groupes) ; [OEIL] = lecture, comptage manuel sur 2 echantillons.

## Verdicts
- **EXT v14 : A CORRIGER LEGEREMENT** (0 critique, 1 majeur, 3 mineurs).
- **INT v10 : LIVRABLE** (0 critique, 0 majeur, 1 mineur).

## Exterieur v14
- Diff vs v13 [MESURE] : 21 % des pixels du parcours changent ; hors parcours 0,21 % (4621 px), tous sur la bordure sud-est parcours/batiment (clôture, bande de sol) : batiment, silo, tracteur, route, camion, quai, poulaillers inchanges.
- Bains de poussiere : AMELIORES. 4 cuvettes claires de poussiere avec 1-2 poules dedans (echantillons A et B) [OEIL] ; plus de pave. Reste 1-2 plaques claires craquelees sans poule (echantillon A, centre-bas) qui se lisent encore comme de la boue seche / dalle : mineur.
- Touffes d'herbe : bordures et abords des 3 poulaillers ; centre de parcours propre dans l'echantillon A. Dans B une touffe en plein champ pres d'un abreuvoir et une couronne dense autour des poulaillers : acceptable mais pas "bords seulement" : mineur.
- Poules : variees (blanches, rousses, noires, coqs a crete rouge visibles), 361 detectees contre 364 en v13. Poses : majoritairement tete baissee (picorer) ou debout ; couchees/au repos : je n'en vois aucune ; grattage : traces au sol mais peu de poules en pose de grattage.
- **MAJEUR M1 : pas de groupes aux mangeoires / abreuvoirs.** [MESURE] part des poules a moins de R du centre d'une mangeoire ou d'un abreuvoir (ellipse sol, 10 mangeoires + 7 abreuvoirs detectes) : R = 40 px : 7 % (v13 : 9 %) contre 10 % attendu si les poules etaient placees au hasard ; R = 60 px : 18 % (21 %) contre 22 % ; R = 80 px : 35 % (38 %) contre 38 %. Donc la repartition est STATISTIQUEMENT UNIFORME, voire legerement evitee : aucun effet d'attraction, et aucune amelioration par rapport a v13. [OEIL] confirme : echantillon A, aucune poule contre les 5 mangeoires jaunes ; echantillon B, 2 petits groupes (3-5 poules) pres d'un abreuvoir et d'une mangeoire, c'est tout. L'assouplissement des seuils du producteur masque cette absence.
- Mineurs : e1 plaques craquelees vides ; e2 touffes en plein champ ; e3 poses repetitives (meme sprite tete baissee), aucune poule couchee.

## Interieur v10
- Non-regression [MESURE] : diff v9/v10 = 2121 px (0,05 %), tous dans les 3 trappes ; reste de l'image identique.
- Trappes : on voit maintenant de la TERRE (fond brun ocre pique de cailloux/herbe seche) par l'embrasure, avec la rampe en bois ; vert total de l'image inchange (0,146 %). [OEIL/MESURE]
- Mineur i1 : l'embrasure est petite et en partie occupee par une poule : la terre se lit mais peu.

## 3 lignes
1. EXT v14 : A CORRIGER LEGEREMENT : terre battue credible, bains de poussiere maintenant en cuvettes avec poules (4), touffes surtout en bordure, diff hors parcours 0,2 %.
2. Reste le majeur : poules reparties au hasard (7 % a moins de 40 px d'un poste pour 10 % attendus, comme v13), pas de groupes aux mangeoires/abreuvoirs, pas de poules au repos.
3. INT v10 : LIVRABLE : seules les 3 trappes changent (0,05 %), on y voit de la terre et plus d'herbe.

Preuves : `reaudit_poulets_v14/` (z_A.jpg, z_B.jpg, z_int_trappe*_v10.jpg).
