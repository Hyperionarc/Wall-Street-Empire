# Re-audit independant du PLAN P1 laiterie int v11 / ext v9 (avant rendu) -- plan rev2 (c963819, nurserie deplacee)

[MESURE] = mon propre test (numpy, disque d'erosion + remplissage 4-connexe, grille 10 cm, logettes fermees, tables de fourrage non marchables) sur `scenes_laiterie_axe.py` ; [OEIL] = lecture du schema ; [HYPOTHESE] = ordre de grandeur de metier.

## Verdict : **PLAN A CORRIGER (legerement)** : la circulation de base est saine, mais 3 points contredisent la consigne "corridor VIDE" ou la lisibilite ; aucun ne casse le plan.

## Mes tests de circulation (aller ET retour de chacune des 76 logettes, depart 0,55 m derriere la logette = vache qui a recule)
| Cas | erosion 0,3 | 0,4 | 0,5 |
|---|---|---|---|
| plan P1 tel quel | 0 rupture | 0 | 0 |
| caniveau central 0,5 m non franchissable dans A1 + A2 | 0 | 0 | 0 |
| + racleur-chariot 1,2 x 1,5 m au milieu de A1 et A2 (pire cas statique) | 0 | 0 | **44 ruptures** |
| + caniveau infranchissable + 2 ouvriers statiques de 0,6 m dans A1 et A2 | **6** | **6** | **6** |
| ouvrier de poste statique dans un ruban d'entree (sensibilite) | 0 | 0 | 0 |
Lecture : la geometrie fournie par le producteur (couloirs 3,0-3,2 m, goulot 1,4 m) tient. Le danger vient de ce que P1 met dans A1/A2 un caniveau + un racleur + des ouvriers a poste : s'ils sont statiques et le caniveau n'est pas franchissable, la vache n'a plus que 2 voies de 1,35 m (0,75 m a hauteur de l'ouvrier).

## Les 5 verifications demandees
1. **Reculer est faisable** [MESURE] : alle A1 = A2 = 3,2 m (>= 3,0), 2 rangs en vis-a-vis dos a dos de part et d'autre. Une vache (2,4 x 0,75 m) qui a recule de sa logette tourne de 90 deg dans un cercle de 2,51 m : marge 0,7 m. OK a UNE vache a la fois par section ; deux vaches opposees qui reculent au meme endroit se genent (a gerer par le flux, pas par la geometrie).
2. **Corridors vides** : les 2 couloirs d'entree 3,2 m, goulot 1,4 m, sortie du carrousel, couloirs ouest, sud, paddock : vides dans le plan, humains de poste en poche a cote (j'ai teste un ouvrier statique dans le ruban : 0 rupture). **Mais A1/A2** (la vache y recule et les emprunte sur toute leur longueur) contiennent caniveau + racleur + 2 ouvriers (jet, raclage manuel) : ce n'est pas un corridor vide.
3. **Fourrage vs circulation** [OEIL + MESURE] : les tables de fourrage (F1, F2, F3) sont paralleles aux rangs et ne croisent pas les flux de traite (aller / retour). Points de croisement restants : F1/F2/F3 x passages 1 et 2 (6 jonctions, mais seul le passage 2 vers la porte paddock s'en sert : un croisement avec F3), et les 3 bouts des F contre l'allee de bout (la melangeuse y est en cul-de-sac et doit reculer 30 m : prevoir la sortie par la grande porte est). Le texte dit "table continue sans trous" : si elle traverse les passages, elle coupe le chemin du paddock (mon test : avec F3 bloque dans le passage 2, la porte paddock reste atteignable depuis A2 mais seulement par le detour de sortie du carrousel -> couloir sud -> couloir est -> portail, donc a travers la salle de traite : le chemin direct hors traite disparait). A preciser : table interrompue aux passages. La melangeuse (2,5 m) dans F2 (3,8 m) avec les 2 tables de 0,5 m ne laisse que 0,15 m de chaque cote : un ouvrier ne peut pas travailler a cote d'elle dans la meme section.
4. **Cuves** [MESURE] : 3 x pi x 1,5^2 x 5,2 = 36,8 m3 pieces = **110,3 m3** (110 000 L), conforme au plan. Ordre de grandeur reel : 76 vaches x ~28 L = ~2,1 m3/jour -> **52 jours de stockage** ; un tank de ferme de 80 vaches fait 5-10 m3 (2-4 jours). 110 m3 correspond a un troupeau de ~1 300 vaches ou a un centre de collecte. C'est coherent avec la demande "dizaines de milliers de litres" et "enormes", mais c'est x15 la realite : acceptable en jeu, a signaler. Les 3 tanks sont a 0,4 m les uns des autres (entraxe 3,4 m pour Ø3,0) et le robinet est a 0,6 m du mur ouest et du tank 1 : trop serre pour un acces humain (mineur). Conduite de lait a 4,6 m (>= 3 m) au-dessus du bord sud de la sortie du carrousel : OK, elle ne gene aucun couloir au sol.
5. **Veaux** (rev2) : bon reflexe de les sortir du local des tanks. Un local de tanks doit etre nettoyable, sans paille, sans animaux (reglement hygiene lait : local de stockage separe des locaux animaux). La nurserie attenante a l'ouest (0,9-6,0 x 44-53,5 m, 6 cases de 1,5 x 1,3 m le long du mur ouest, couloir de service ~3,3 m, table de preparation) est correcte, avec la table posee dans le couloir (reste 1,1 m a l'est et 0,4 m aux cases) : mineur. Le passe-lait est une OUVERTURE de 1,6 x 2,3 m (une porte) dans le mur ouest de l'aile : l'ouverture permanente annule la separation ; mettre une porte/sas ou une simple trappe de 0,5 m avec tuyau.

## Corrections demandees
- **C1 (majeur de plan)** : A1/A2 ne sont pas "vides". Soit caniveau grille/couvert ou plaque contre le mur des logettes (franchissable), soit racleur gare au nord (v < 6) hors du chemin ; ouvriers du jet/raclage hors du couloir central (dans l'allee de bout ou a l'extremite) ou clairement mobiles, jamais a poste dans l'axe de reculade.
- **C2** : table de fourrage interrompue aux passages 1 et 2 (sinon le chemin direct etable -> paddock par le passage 2 est coupe) ; ne pas mettre d'ouvrier dans la section ou passe la melangeuse.
- **C3** : passe-lait avec porte ou trappe ; tanks espaces de >= 0,8-1 m (ou 2 tanks plus grands) ; chiffrer honnetement les volumes ("~52 jours de lait" ou ~1 300 vaches).

## Mineurs herites (mon plan v2) toujours vrais
Largeurs ponctuelles < 3,0 m : couloir ouest 2,5 m a v 54 (angle), couloir clos paddock 2,5 m, couloir de soins 1,9 m (acces boxes de soins, pas de flux de traite) ; passage 1 et allee de bout 2,9 m.

## 5 lignes
1. PLAN A CORRIGER (leger) : circulation de base OK (76/76 aller+retour a 0,3, 0,4 et 0,5 m ; reculer faisable, A1/A2 = 3,2 m, rotation 2,5 m).
2. Defaut principal : A1/A2 contiennent caniveau + racleur + 2 ouvriers a poste ; avec un caniveau infranchissable et 2 ouvriers statiques : 6 ruptures, et 44 avec un racleur de 1,2 m a 0,5 m d'erosion. Solution : caniveau grille et ouvriers/racleur hors de l'axe.
3. Fourrage : pas de croisement avec la traite sauf aux passages ; table "continue" a interrompre aux passages (sinon chemin direct etable -> paddock coupe), melangeuse en cul-de-sac.
4. Tanks : 110,3 m3 conforme, mais = ~52 jours de lait de 76 vaches (reel 2-4 jours, 5-10 m3) ; tanks a 0,4 m les uns des autres ; conduite a 4,6 m OK.
5. Veaux : nurserie separee = bon avis hygiene ; remplacer l'ouverture de 1,6 x 2,3 m par une porte/trappe ; table de prepa a deplacer pour garder un couloir de 3 m.
