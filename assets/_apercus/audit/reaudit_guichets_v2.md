# Audit independant : 4 interieurs « guichets » v2 (commit 159d04e)

Aucune correction, aucun push. Images jugees sur gris 226 (`reaudit_guichets_v2/*_gris.jpg`), crops x2 a x8 (`c_*.jpg`, `h_*.jpg`), references exterieures (`ext_refs.jpg`, `ext_sprites.jpg`). Etiquettes : [MESURE] script/chiffre, [OEIL] lecture visuelle, [HYPOTHESE] jugement.

## VERDICTS PAR IMAGE
| Image | Verdict | Motif principal |
|---|---|---|
| port_plaisance_int_v2 | **LIVRABLE (reserves mineures)** | 0 critique, 0 majeur ; 13 humains avec taches, bateaux amarres a flot, pas de levitation |
| chantier_naval_int_v2 | **A CORRIGER** | 1 majeur : la coque en construction est masquee et illisible (ferme + poteaux + pont roulant, aplat orange sans membrures) |
| station_service_int_v2 | **A CORRIGER** | 2 majeurs : boutique sans caisse ni frigo ni client (inventaire faux), artefact noir 365 px ; cadre d'auvent qui coupe pompes et pompiste |
| station_recharge_int_v2 | **LIVRABLE (reserves mineures)** | seulement 4 humains visibles sur 6, abri vide, pas de voie d'acces |

## Constats transversaux
- **Echelle [MESURE]** : humain 1,75 m = 38-41 px a 1280 px de large (formule ppc/385 x 41). Vehicule 4,5 m / humain : correct sur les 4 vues (citadine rouge station-service ≈ 190 px de long pour 40 px de haut d'humain = 4,7 m), camion-citerne UNE cabine (≈ 9-10 m), voilier 8-10 m, yacht 9 m. Dans le panneau du jeu (`planche_avant_apres.png`, image affichee a ≈ 56 % de sa taille) l'humain tombe a ≈ 22 px : silhouette lisible (gilet orange) mais sans detail. Classe **mineur eleve** : l'echelle est juste, agrandir les humains casserait F+10 ; le remede est de cadrer plus serre ou de rendre en plus grande resolution.
- **Artefacts noirs [MESURE]** (pixels opaques < 20 de luminance) : port 67 px (barre verticale x312-315, y533-554, jonction quai/eau), chantier 86 px (x611-614, y667-693, meme jonction), station-service **365 px** (coin ouest, triangle noir x73-99, y422-446), recharge 0. Les trois sont des faces de coupe non texturees.
- Aucune marque ni texte reel [OEIL] : panneau-pylone de la station vierge, pas d'enseigne lisible. Pas de levitation constatee ; ombres au sol presentes.
- EPI [OEIL] : gilets orange/jaunes et casques sur chantier, pompiste, quai ; cones autour du depotage ✓.
- Coherence avec les exterieurs [OEIL sur `ext_sprites.jpg`] : auvent **jaune** + pompes **bleues** (station) ✓, bornes **vertes** + ombriere PV (recharge) ✓, hall + portique A jaune + capitainerie/pontons ✓. Ecarts : l'exterieur station-service est un toit jaune plein + 2 pompes + kiosque, l'interieur montre un cadre jaune SANS toit, 4 pompes, boutique, lave-auto (plus riche, acceptable en coupe, mais le cadre nu cache les cuves/pompes) ; l'exterieur recharge a un toit VERT a pictogramme prise, l'interieur des panneaux PV BLEUS (mineur) ; 3 bornes ext, 6 int.

## Port de plaisance (LIVRABLE, reserves)
- OK : capitainerie 2 niveaux en coupe (comptoir, tour vitree), travelift avec voilier en sangles, hangar, ponton principal + doigts + passerelle, 7 bateaux amarres de part et d'autre, ponton de ravitaillement avec pompe rouge. F+9 : ponton relie au quai par passerelle, personnes sur les pontons, pas d'impasse.
- Mineur eleve : 3 yachts quasi identiques (cabine blanche cubique sur coque creme), silhouette simple ; **conducteur de travelift** colle a la roue arriere, pose accroupi/assis ambigue ([OEIL] h_port_travelift.jpg) ; **barre noire 67 px** ; aucun acces terrestre (parking, route, entree) : le quai est une plaque isolee (F+14).
## Chantier naval (A CORRIGER)
- **Majeur** : la coque rouge en construction est un aplat orange facette, vue a travers les pannes, 3 poteaux et le pont roulant jaune ; ni bordé partiel ni membrures lisibles malgre l'inventaire (« bordé partiel + membrures ») ; la coque est masquee d'environ un tiers.
- Mineurs : bout du pont roulant jaune qui depasse le plan du toit pres du faite (artefact de traversee) ; barre noire 86 px ; 2 bateaux a l'eau tres simples ; chariot elevateur cache derriere le portique et le voilier (conducteur invisible) ; pas de porte/route d'entree du site ; 3 des 9 humains non reperables.
- OK : soudeur avec etincelles, echafaudage, portique A jaune sur rails + voilier sur chariot de lancement + rampe, portacabin, conteneurs.
## Station-service (A CORRIGER)
- **Majeur 1** : boutique : seules des etageres colorees sont lisibles ; ni comptoir/caisse, ni frigo, ni caissier ni clients alors que l'inventaire en liste 4 (caissier, client avec achats, client au frigo, employe qui reapprovisionne) ; au plus 2 silhouettes partiellement visibles. Environ 4 humains sur 10 absents de l'image [OEIL].
- **Majeur 2** : triangle noir de **365 px** au coin ouest.
- Mineur eleve : le cadre d'auvent sans toit coupe les pompes, une voiture blanche et le pompiste (torse masque, h_ss_pompiste.jpg) ; l'homme a la borne d'air est penche en fente avant, jambes ecartees : lit comme un faux pas, pas comme « gonfler un pneu accroupi » (h_ss_air.jpg) ; entree/sortie des vehicules non dessinees (le lot est ferme), citadine jaune « arrive » sans voie.
- OK : camion-citerne UNE cabine au depotage avec flexible jaune vers trappe de cuve + cones, lave-auto a portique avec berline, ilots de 4 pompes bleues, places marquees, arbres.
## Bornes de recharge (LIVRABLE, reserves)
- OK : 6 bornes vertes a 2 prises, cables visibles relies aux voitures, 9 vehicules a la bonne echelle, ombriere PV, local technique en coupe (transfo, armoires), abri + corbeille, ombres propres, aucun artefact noir.
- Mineurs : seulement 4 humains visibles sur 6 (technicien et personne sous l'abri absents) ; abri vide ; lot ferme sans voie d'entree/sortie ; ombriere PV bleue vs toit vert ext.

## A faire
1. Chantier : degager la coque (cadrage ou ferme plus ouverte), membrures lisibles, retirer l'embout du pont roulant au faite.
2. Station-service : caisse, frigo, caissier et clients visibles ; supprimer le coin noir ; toit ou lisere au cadre de l'auvent ; corriger la pose a la borne d'air.
3. Toutes : couvrir les faces de coupe (barres noires), cadrage plus serre ou rendu plus grand pour passer les humains de 40 a ≥ 55 px, voie d'acces visible.
