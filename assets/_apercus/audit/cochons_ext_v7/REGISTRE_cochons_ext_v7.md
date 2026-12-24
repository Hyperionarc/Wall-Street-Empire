# Registre producteur - cochons ext v7 (reaudit tour 2 : 1 majeur + mineurs)

Meme base et memes retouches que v6 ; v6 intact. Fichier `pilote/ferme_cochons_ext_v7.png`, script `tools/factory_ai/porcs_v7_compose.py`. `verifier_porcs_v3.py` : 39/39 OUI (`pilote/_meta/ferme_cochons_ext_v7_regles.txt`). Tuiles x2 lues + crops x6 (raccord, quai). Verdict a l'auditeur independant.

| Defaut (tour 2) | Traitement | Resultat |
|---|---|---|
| MAJEUR flexible du camion non raccorde au silo | ancien flexible (qui finissait dans le vide) supprime ; nouveau trace continu de la vanne arriere du camion au pied de la colonne de remplissage du silo 3, avec bague de raccord aux deux bouts ; l'ouvrier est recale pour avoir les mains sur le raccord | flexible continu camion -> colonne du silo |
| 3 humains masques/illisibles | ouvrier du quai pose sur le dessus de la dalle du quai (etait derriere la caisse du camion) ; ouvrier de la vanne sorti de derriere la cuve, sur l'asphalte, visible en entier ; ouvrier du raccord au silo degage | 8 ouvriers visibles (crops) |
| echelle des ouvriers | tous les ouvriers au meme facteur 1,2 (20 px) ; le facteur 1,0 (17 px) rend les gestes illisibles ; ceux des bovins ext sont 1,8x trop grands selon l'audit : a harmoniser cote bovins | echelle identique pour les 8 |
| porcs rouges / roses separes par zone | robes Duroc (14 porcs sur 48, 8 duroc + 6 duroc clair) tirees dans tous les groupes ; bauge a robes mixtes (boue, rose, rose fonce, clair, duroc clair) | melange dans chaque groupe |
| aucun porc couche | couches sous l abri, dans la bauge, sur la dalle et au 2e rang des auges | 48 porcs dont 15 en pose couchee (mesure meta) |
Defauts restants : le sprite couche est petit (lecture a x2 seulement) ; camion petit ; 4 poses de porc seulement ; ouvriers non convertis (sas, equarrissage) debout.
