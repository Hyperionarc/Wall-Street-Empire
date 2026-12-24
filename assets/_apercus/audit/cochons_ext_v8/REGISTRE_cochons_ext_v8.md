# Registre producteur - cochons ext v8 (audit F+9 circulation / F+10 proportions)

v7 intacte. Fichier `pilote/ferme_cochons_ext_v8.png`. Scripts `porcs_v8_compose.py`, `porcs_v8_couloir.py`, `verifier_porcs_v8.py` (copie de v3 avec seuils adaptes, voir plus bas). Tuiles x2 lues + crop du couloir. Verdict a l'auditeur independant. Batiment, camion, flexible raccorde et humains actifs conserves.

| Defaut (F+9 / F+10) | Traitement | Resultat |
|---|---|---|
| F+10 porcs x1,7 trop gros (2,5 m) | echelle des sprites de porc divisee par 1,7 (E_PORC 1,6 -> 0,94) -> ~1,5 m ; distance minimale entre pieds 0,9 m | 60 porcs, plus petits qu'une vache, a l'echelle du batiment 41x15 m |
| F+10 ouvriers 1,45 m | facteur ouvrier 1,2 -> 1,35 (hauteur 34 px -> 31 px de sprite) | ouvriers +12 %, hauteur de sprite a 31 px ; 1,75 m exact donnerait 34 px, au-dessus de la regle F6a de 32 px |
| F+9 aucun portail / trappe parc <-> batiment visible | le mur cote parc est cache par le toit (seul le pignon +u est visible, partiellement derriere les silos) : couloir cloture de 1,5 m depuis un portail metal a l'angle sud-est du parc (battant ouvert), le long des silos, coude devant le pignon visible, rampe beton a tasseaux et trappe a rideau de lanieres (cadre blanc, liseré jaune) dans le pignon ; 4 porcs y circulent vers la trappe | chemin continu parc -> portail -> couloir -> rampe -> trappe |
Verification : `verifier_porcs_v8.py` 39/39 OUI. Seuils changes par rapport a v3 (documentes dans le script) : aire d'un porc detecte /2,9 (P2), hauteur des ouvriers 15-36 px (F6a), distance mini 0,9 m (P6), le couloir compte comme zone autorisee (P4). Diff v7 -> v8 : 25 896 px, aucun sur le toit/les murs du batiment ; les ~1 000 px a x<400 sont les 2 ouvriers du parking agrandis.
Defauts restants : le flexible du camion traverse la cloture sud du couloir (il passe devant) ; ouvriers 1,62 m (pas 1,75 m) pour rester dans la regle 32 px ; sprites de porc petits donc moins lisibles en couche ; porte du pignon petite (1,2 m, trappe) ; pas de sprite orienté vers -u pour les porcs du couloir.
