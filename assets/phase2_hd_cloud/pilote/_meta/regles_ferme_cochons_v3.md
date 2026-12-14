| code | énoncé | seuil | mesure | ok | statut |
|---|---|---|---|---|---|
| R1 | pente des arêtes basses du losange = pente du jeu | 0.5 ± 0.03 | 0.498 | OK |  |
| R2 | largeur du losange = emprise (w+h)/2 x largeur de case déclarée | ± 2 % | 960 px / 960 px attendus | OK |  |
| R3 | rapport largeur / hauteur du losange = 2 (2:1) | 2 ± 0,06 | 1.996 | OK |  |
| R4 | sol sans épaisseur : aucune colonne dépasse l'arête basse | épaisseur max ≤ 1.5 px, 0 colonne en flanc | 1.5 px, 0 colonnes | OK |  |
| R5 | aucun pixel hors des pointes gauche/droite du losange | 0 px | 0 | OK |  |
| R6 | sprite centré et non coupé au bord | décentrage ≤ 0.08, pas de pixel sur le bord | 0.000, coupé=False | OK |  |
| R7 | ancre = pointe basse du losange (ancres.json) | ± 2 px | dx 0.0, dy 0.0 | OK |  |
| R8 | hauteur du plus haut volume = hauteur du gabarit (proportions) | ± 3 % de la largeur du losange | sommet y=126 vs 130 | OK |  |
| R9 | hauteur au-dessus du sol ≤ hauteur du plus haut sprite du jeu (contrat) | ≤ 1.47 case | 0.059 | OK |  |
| R10 | silhouette du sprite = silhouette du gabarit (IoU) | ≥ 0,90 | 0.979 | OK |  |
| R11 | lumière haut-gauche : faces tournées vers la gauche plus claires que celles tournées vers la droite | rapport ≥ 1,03 | 1.609 | OK |  |
| R12 | le losange est entièrement rempli (pas de trou de sol) | ≥ 99,5 % | 100.00 % (trous comblés 6 px) | OK |  |
| R13 | flanc / débord du rendu brut FLUX (mesuré AVANT correction ; > 0,5 % = corrigé par découpe sur le losange, > 3 % = rejet) | ≤ 3 % (corrigé si > 0,5 %) | 0.01 % (conforme brut) | OK |  |
| R14 | poids du PNG (INFO, non bloquant : phase créative sans limite de poids, ordre du patron ; l'optimisation viendra plus tard) | info (limite future 170 Ko) | 1128.5 | OK |  |
| R15 | PNG : palette 256 couleurs (INFO, non bloquant : qualité maximale = PNG pleine couleur autorisé) | info | mode RGBA (pleine couleur) | OK |  |
| F1a | silos : 2 à 3, tous de même type, rayon et hauteur (jamais de tailles croissantes), alignés à pas régulier (dossier posé dans le gabarit) | 2 à 3 ; identiques ; alignés | 3 silos ; identiques = True ; alignés = True | OK | VÉRIFIÉE |
| F1b | silos vus sur l'image de base (peinture FLUX, avant ajout des véhicules et du tuyau) : même hauteur et même largeur (écart ≤ 15 % en hauteur : le sommet du silo se confond avec le fond clair, mesure heuristique ; ≤ 12 % en largeur) | ≤ 15 % / ≤ 12 % | hauteurs [92, 97, 105] px (12 %), largeurs [36, 36, 36] px (0 %) | OK | VÉRIFIÉE (heuristique de segmentation) |
| F2 | aucun texte ni logo lisible sur l'image finale (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OK | VÉRIFIÉE |
| F3 | grand parc en plein air derrière le bâtiment : surface du parc ≥ 38 % de l'emprise ; il est bien de terre battue sur l'image (≥ 70 % des pixels visibles du parc) | ≥ 38 % ; ≥ 70 % | 40.1 % ; 76 % | OK | VÉRIFIÉE |
| F4a | aucune zone vide : part de la parcelle (hors parc, hors bord de 1,5 m) à plus de 3 m de tout élément fonctionnel | ≤ 6.0 % | 0.4 % (surface libre hors parc : 14 %) | OK | VÉRIFIÉE |
| F4b | aucune zone vide : plus grand disque vide (hors parc, hors bord)  | ≤ 6.5 m | 4.5 m | OK | VÉRIFIÉE |
| F4c | aucune aire dure (asphalte, béton) sans usage : chacune porte au moins un véhicule, un bac ou des silos | 0 aire vide | aucune | OK | VÉRIFIÉE |
| F5 | éléments logistiques fonctionnels présents (chacun a un usage lu dans la recherche) | ≥ 8 | 10 : quai surélevé + camion de porcs ; camion d'aliment aux silos ; 3 silos alignés ; fosse à lisier ; tracteur + tonne à lisier ; bureau / sas sanitaire ; parking + voitures ; aire d'équarrissage + bacs ; route d'accès ; ouvriers | OK | VÉRIFIÉE |
| F5b | les éléments dessinés par FLUX sont bien à leur place : écart de couleur médiane (ΔE76) entre l'image et le gabarit, dans le masque de chaque élément | ≤ 35 | quai 12 ; bureau 1 ; fosse 13 ; route 7 | OK | HYPOTHÈSE (couleurs, pas de forme) |
| F6a | ouvriers visibles dans l'image (au moins 3), taille cohérente avec le décor (15 à 30 px de haut pour 1,75 m ; une cabine de camion fait ~24 px) | ≥ 3 ; 15-30 px | 5 ouvriers, hauteurs [28, 28, 28, 28, 28] | OK | VÉRIFIÉE |
| F6b | engins : camion de porcs, camion d'aliment, tracteur + tonne à lisier | 3 | 3 : ['camion_betail', 'camion_citerne', 'tracteur_tonne'] | OK | VÉRIFIÉE |
| F6c | camion de porcs : arrière collé à la face du quai (écart ≤ 1 m), l'axe du camion sur le quai (u dans les bornes du quai), jamais dans le bâtiment | ≤ 1 m ; dans le quai | écart 0.38 m ; u = 45.0 dans [40.0, 50.0] | OK | VÉRIFIÉE |
| F6d | le camion ne « sort » pas du bâtiment : le dessus du quai reste visible entre le camion et la porte (le camion cache ≤ 55 % du quai) | ≤ 55 % | 36 % caché | OK | VÉRIFIÉE |
| F6e | camion d'aliment : sur la voie le long des silos, l'arrière à moins de 7 m du dernier silo (tuyau souple), hors du bâtiment et du parc | ≤ 7 m | 5.8 m | OK | VÉRIFIÉE |
| F6f | zones : aucun véhicule dans la zone d'élevage (bâtiment, parc) | 0 | aucun | OK | VÉRIFIÉE |
| F7 | un seul bâtiment principal (une seule grande surface de toit bleu-gris > 3000 px) ; aucun abattoir ni second bâtiment d'élevage (l'abattage est hors site, voir la recherche) | = 1 | 1 grande(s) surface(s) de toit [19425] | OK | HYPOTHÈSE (segmentation par couleur) |
| P1 | porcs posés (sprites isolés du cloud), au plus 45 % cachés par le bâtiment | 45 à 60 | 49 | OK | VÉRIFIÉE |
| P2 | porcs DÉTECTÉS sur l'image finale (taches de peau rose / brune dans le parc) | ≥ 45 | 49 | OK | VÉRIFIÉE |
| P3 | aucun pixel de porc sur le toit (couleur du toit de l'image de base) ni dans l'enveloppe du bâtiment, des silos, du bureau, de la fosse, du quai (profondeur : les porcs sont DERRIÈRE) | 0 px / 0 px | 0 px / 0 px | OK | VÉRIFIÉE |
| P4 | aucun pixel de porc hors du parc (gabarit) | ≤ 10 px | 7 px | OK | VÉRIFIÉE |
| P5 | porcs répartis dans les 4 quarts du parc : ≥ 5 par quart et densité par surface libre (hors abri, dalle, bâtiment) entre 0,5 et 1,8 fois la moyenne | ≥ 5 ; 0,5..1,8 x moyenne | u<30 v<13 : 5 (0.61/1000 px libres) ; u<30 v>=13 : 14 (0.96/1000 px libres) ; u>=30 v<13 : 13 (0.76/1000 px libres) ; u>=30 v>=13 : 17 (1.13/1000 px libres) ; moyenne 0.89 | OK | VÉRIFIÉE |
| P6 | répartition irrégulière (distance au plus proche voisin : coefficient de variation) et distance minimale ≥ 1,3 m entre pieds (les recouvrements de sprites sont déjà exclus à la pose) | ≥ 0,25 ; ≥ 1,3 m | 0.31 ; 1.4 m | OK | VÉRIFIÉE |
| P7 | auges : longueur totale ≥ 0,30 m par porc (recherche : 30 à 35 cm par porc) ; abreuvoirs ≥ 4 ; tous visibles (posés sur la terre, hors dalle et abri) | ≥ 0,30 m/porc ; ≥ 4 | 37 m pour 49 porcs (0.76 m/porc) ; 6 abreuvoirs | OK | VÉRIFIÉE |
| P8 | échelle des porcs cohérente (0,94 à 1,06) ; au moins 4 poses ; au moins une robe brune | écart ≤ 7 % ; ≥ 4 poses | 0.94-1.06 ; 4 poses ; robes ['clair', 'duroc', 'duroc_clair', 'rose', 'rose_fonce'] | OK | VÉRIFIÉE |
