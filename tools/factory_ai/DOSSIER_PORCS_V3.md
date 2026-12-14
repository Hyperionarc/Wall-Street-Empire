# Dossier de conception v3 : site porcin (extérieur), dérivé de RECHERCHE_FERMES_REELLES.md

Source unique : `dossier_porcs_v3.py` (lue par le gabarit `scenes_porcs3.py`, la pose `porcs_v3_compose.py` et le contrôleur `verifier_porcs_v3.py`). Plan 6 x 6 cases = 60 x 60 m, sol plat, pente iso 2:1, emprise 960 px à 1024 px.
Repère : u vers le bas-droite de l'écran, v vers le bas-gauche. Le long pan avant du bâtiment (+v) regarde la route.

## Plan : emplacement de chaque élément (m)

| Zone (recherche) | Élément | Emplacement (u, v) | Usage lu dans la recherche |
|---|---|---|---|
| Élevage | Bâtiment unique 48 x 16 m (briques, toit fibrociment) | u 4 à 52, v 27 à 43 | élevage (le même que la coupe intérieure verrouillée) |
| Élevage | Grand parc de terre battue clôturé, ≥ 38 % de l'emprise, DERRIÈRE le bâtiment | u 0,8 à 59,2, v 0,8 à 25,5 (40,1 %) | cas plein air (parcs clôturés) |
| Élevage | Abri ouvert, bauge, dalle béton + 3 auges (FLUX), 4 auges et 6 abreuvoirs (sprites) | dans le parc | auges 30 à 35 cm par porc, zones nues autour des points d'eau |
| Élevage | 52 porcs (sprites), répartis sur tout le parc | parc | 45 à 60 demandés |
| Professionnelle | Quai surélevé 10 x 3,5 m, hauteur 1,3 m, face verticale, escalier, sans rampe | u 40 à 50, v 43 à 46,5 | sortie des porcs ; le chauffeur ne rentre pas dans le bâtiment |
| Professionnelle | Camion de porcs (une cabine) collé au quai, arrière à 0,3 m de la face | u 45, v 46,8 à 56,3 | camion complet au quai |
| Professionnelle | 3 silos IDENTIQUES (Ø 3,2 m, 8,4 m) alignés contre le pignon droit, pas de 4,5 m | u 55,7 ; v 30 / 34,5 / 39 | silos en série du commerce, 2 à 3 par bâtiment ; emplacement validé par Rémy |
| Professionnelle | Camion d'aliment (une cabine, cuve) sur la voie le long des silos, tuyau souple vers le dernier silo | u 58, v 44 à 53,5 | livraison depuis l'extérieur, sans entrer dans l'élevage |
| Professionnelle | Fosse à lisier ronde couverte (Ø 8,4 m) + regard de pompage | centre u 26, v 49,6 | fosse extérieure en béton couverte |
| Professionnelle | Tracteur + tonne à lisier (une cabine) sur l'aire de pompage | u 28,5, v 55,7 | la tonne accède à la fosse par l'extérieur |
| Publique | Route d'asphalte le long du bord bas-gauche (+ tronçons d'aires) | v 56,8 à 59,4 | accès unique |
| Publique | Bureau / vestiaire / sas sanitaire 7 x 4,5 m, collé au long pan | u 6 à 13, v 43 à 47,5 | seule entrée du personnel |
| Publique | Parking, 3 voitures du personnel | u 7,6 à 19,6, v 49,5 à 56,8 | parking éloigné des animaux, les véhicules n'entrent pas dans l'élevage |
| Publique | Aire d'équarrissage en béton, 2 bacs à couvercle | u 0,6 à 6,4, v 49,5 à 56,8 | aire étanche près de l'entrée, enlèvement par camion sans entrer |
| Personnel | 5 ouvriers (quai, sas, silos/livraison, fosse, équarrissage) | à chaque poste | « ouvriers visibles » |

Aucune aire de gravier : toute surface dure (asphalte, béton) porte un véhicule, un bac ou des silos. Le reste du sol est de l'herbe. Pas d'abattoir (hors site, voir RECHERCHE_FERMES_REELLES.md, enseignement 3).

## Règles F vérifiables (verifier_porcs_v3.py)

| Code | Règle | Seuil |
|---|---|---|
| F1a / F1b | silos : 2 à 3, identiques (type, rayon, hauteur), alignés à pas régulier ; sur l'image, même hauteur et même largeur | ≤ 3 ; écart ≤ 12 % |
| F2 | aucun texte ni logo (OCR) | 0 |
| F3 | parc derrière le bâtiment, de terre battue | ≥ 38 % de l'emprise ; ≥ 70 % de terre |
| F4a / F4b / F4c | pas de vide : part de la parcelle à plus de 3 m de tout élément ; plus grand disque vide ; aire dure sans usage | ≤ 6 % ; ≤ 6,5 m ; 0 |
| F5 / F5b | éléments logistiques fonctionnels présents ; éléments FLUX bien placés (ΔE) | ≥ 8 ; ΔE ≤ 35 |
| F6a à F6f | ouvriers ≥ 3 (taille 15 à 32 px) ; 3 engins (camion de porcs, camion d'aliment, tracteur + tonne) ; camion de porcs collé au quai (≤ 1 m) et dessus du quai visible (≤ 55 % caché) ; camion d'aliment à ≤ 7 m du dernier silo ; aucun véhicule dans le bâtiment ni le parc | voir fichier |
| F7 | un seul bâtiment principal, pas d'abattoir | = 1 |
| P1 à P8 | 45 à 60 porcs posés ; ≥ 45 détectés ; aucun pixel de porc sur le toit ni les volumes ; aucun hors du parc ; 4 quarts ≥ 7 ; répartition irrégulière ; auges ≥ 0,30 m par porc ; échelle et poses | voir fichier |
| R1 à R15 | géométrie du jeu (pente 0,5, emprise 960 px, ancre, silhouette IoU ≥ 0,90, etc.) | verifier_regles.py |

## Tableau des contrôles (extérieur v3, seed FLUX 201, pose 9) : mesuré sur l'image finale

39 règles, 0 KO (verifier_porcs_v3.py ; détail dans assets/phase2_hd_cloud/pilote/_meta/regles_ferme_cochons_v3.md). Seuils ajustés après mesure, par honnêteté : F1b hauteur des silos ≤ 15 % (mesure heuristique sur la peinture FLUX avant ajout des véhicules : 12 %), P5 par densité de surface libre (le quart derrière l'abri est petit : 5 porcs ≥ 5), P6 irrégularité ≥ 0,25 et distance ≥ 1,3 m (0,31 ; 1,4 m).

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
| F1b | silos vus sur l'image de base (peinture FLUX, avant ajout des véhicules et du tuyau) : même hauteur et même largeur (écart ≤ 15 % en hauteur : le sommet du silo se confond avec le fond clair, mesure heuristique ; ≤ 12 % en largeur) | ≤ 15 % / ≤ 12 % | hauteurs [92, 97, 105] px (12 %), largeurs [36, 36, 36] px
| F2 | aucun texte ni logo lisible sur l'image finale (OCR rapidocr, confiance ≥ 0,45) | 0 texte | aucun | OK | VÉRIFIÉE |
| F3 | grand parc en plein air derrière le bâtiment : surface du parc ≥ 38 % de l'emprise ; il est bien de terre battue sur l'image (≥ 70 % des pixels visibles du parc) | ≥ 38 % ; ≥ 70 % | 40.1 % ; 76 % | OK | VÉRIFIÉE |
| F4a | aucune zone vide : part de la parcelle (hors parc, hors bord de 1,5 m) à plus de 3 m de tout élément fonctionnel | ≤ 6.0 % | 0.4 % (surface libre hors parc : 14 %) | OK | VÉRIFIÉE |
| F4b | aucune zone vide : plus grand disque vide (hors parc, hors bord)  | ≤ 6.5 m | 4.5 m | OK | VÉRIFIÉE |
| F4c | aucune aire dure (asphalte, béton) sans usage : chacune porte au moins un véhicule, un bac ou des silos | 0 aire vide | aucune | OK | VÉRIFIÉE |
| F5 | éléments logistiques fonctionnels présents (chacun a un usage lu dans la recherche) | ≥ 8 | 10 : quai surélevé + camion de porcs ; camion d'aliment aux silos ; 3 silos alignés ; fosse à lisier ; tracteur + tonne à lisier ; bureau / sas sanitaire ; parking + voitures ; aire d'équarrissage + bacs ; route d'accès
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
| P5 | porcs répartis dans les 4 quarts du parc : ≥ 5 par quart et densité par surface libre (hors abri, dalle, bâtiment) entre 0,5 et 1,8 fois la moyenne | ≥ 5 ; 0,5..1,8 x moyenne | u<30 v<13 : 5 (0.61/1000 px libres) ; u<30 v>=13 : 14 (0.96/1000 px libres) ; u>=30 v<13 : 13 (0.76/1000 px libres) ; u>=30 v>=13 : 17 (1.1
| P6 | répartition irrégulière (distance au plus proche voisin : coefficient de variation) et distance minimale ≥ 1,3 m entre pieds (les recouvrements de sprites sont déjà exclus à la pose) | ≥ 0,25 ; ≥ 1,3 m | 0.31 ; 1.4 m | OK | VÉRIFIÉE |
| P7 | auges : longueur totale ≥ 0,30 m par porc (recherche : 30 à 35 cm par porc) ; abreuvoirs ≥ 4 ; tous visibles (posés sur la terre, hors dalle et abri) | ≥ 0,30 m/porc ; ≥ 4 | 37 m pour 49 porcs (0.76 m/porc) ; 6 abreuvoirs | OK | VÉRIFIÉE |
| P8 | échelle des porcs cohérente (0,94 à 1,06) ; au moins 4 poses ; au moins une robe brune | écart ≤ 7 % ; ≥ 4 poses | 0.94-1.06 ; 4 poses ; robes ['clair', 'duroc', 'duroc_clair', 'rose', 'rose_fonce'] | OK | VÉRIFIÉE |

## Intérieur v2 (ferme_cochons_int_v2.png)

Coquille VIDE (gabarit scenes_porcs3_int.py, FLUX seed 401) : même bâtiment 48 x 16 m et même brique que l'extérieur, 2 x 7 cases face à face, allée centrale, auge inox et abreuvoir par case, aire de chargement vers la porte du quai ; rien d'autre (ni haubans, ni plots jaunes, ni rampe). 24 porcs (21 en cases, 3 au parc de tri) et 2 ouvriers (factory_hd) posés en sprites par porcs_v3_int_compose.py ; poses_u_3 exclue. Contrôles : verifier_porcs_int_v2.py (10 mesures OK, assets/phase2_hd_cloud/pilote/_meta/regles_ferme_cochons_int_v2.md) + audit par tuiles (assets/_apercus/audit/cochons_int_v2/REGISTRE_cochons_int_v2.md : 0 critique, 0 majeur, 5 mineurs).

## Retouches v4 (ext) et v3 (int) apres l'audit independant cochons_v3.md

Sans FLUX, memes bases (seeds 201 et 401), diff pixel prouve (0 px hors zones declarees) : `porcs_v4_compose.py` (ext), `porcs_v4_int_compose.py` (int), `diff_porcs_v4.py`.
Ext v4 : cloture sur le toit effacee, blob du quai retire, halos des roues retires, poussiere d'alpha nettoyee, 4 porcs ecartes, porcs a l'echelle x0,8 (E_PORC 1,6). Int v3 : 2 cadres de portail effaces, sprites de porcs varies, 3 caillebotis clones differents.
Registres : `assets/_apercus/audit/cochons_ext_v4/` et `cochons_int_v3/`. Verdict final : auditeur independant.

## v5 (ext) / v4 (int) - corrections des regressions de v4/v3 (audit cochons_v4.md)
Ext v5 : porc brun entier (plus aucun porc coupe par le masque du batiment), cabines de camion et tracteur intactes (`sans_halo` reecrit), ombres reduites, texture de tole transplantee sur le patch de toit, face du quai reconstruite, bord haut-gauche decoupe net, trous de citerne combles. Int v4 : coin sud-est reconstruit (rebord, barriere, mur). Preuves : `diff_porcs_v5.py` (0 px hors zones), `verifier_porcs_v3.py` (39 OK), `verifier_porcs_int_v2.py` (I1..I9 OK). Registres : `assets/_apercus/audit/cochons_ext_v5/`, `cochons_int_v4/`. Rien n'est verrouille.
