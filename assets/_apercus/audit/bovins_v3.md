# Audit indépendant — bovins ext v3 et int v3

Je n'ai produit aucune de ces images ; rien n'est corrigé ni généré. Je n'ai pas lu le registre du producteur. PNG transparents : jugement sur composite gris (`composite_gris.png`). Outil : `tools/factory_ai/auditer_tuiles.py`, 3 tuiles 512 (x2) par image couvrant toute la largeur utile (ext 32-993, int 71-1210), toutes lues, plus crops x4 à x10 dans `bovins_v3_ext/defauts/` et `bovins_v3_int/defauts/`. Coordonnées : ext 1024x640, int 1280x800 (image brute). Étiquettes : [MESURE] chiffre du script, [OEIL] jugement après lecture.

## Verdicts
- **ext v3 : À CORRIGER** (0 critique, 3 majeurs, 7 mineurs). Très net progrès sur la v2 : vraie laiterie, plus de yourte ni de toit conique, vaches debout.
- **int v3 : À CORRIGER** (0 critique, 4 majeurs, 7 mineurs).

## EXT v3 — exigences de Rémy
| Exigence | Résultat |
|---|---|
| Vraie laiterie, plus de yourte/toit conique | OK : bâtiment blanc à toit gris, fenêtres en bandeau |
| Salle de traite = bâtiment | OK, mais rien n'indique la salle de traite à l'extérieur (pas de signalétique ni cuve visible) |
| Citerne de lait pas posée seule/couchée | OK : citerne sur camion, mais voir E2 (aucune prise de lait) |
| 3 silos couloirs identiques bâchés + tracteur | NON : 4 couloirs, pas identiques (E1). Tracteur avec balles OK |
| Niches à veaux | OK mais floues (E5) |
| Route, cour d'herbe | OK |
| Vaches debout/broutant, pas couchées à plat | OK : ~35 vaches debout, 2 robes (noir/blanc, brun/blanc) |
| Pas de fusion ni jambon | Réserve : vaches qui se chevauchent (E3) |
| Mangeoires complètes et nettes | Réserve : 3 râteliers ronds avec foin mais grillage pâle presque transparent ; 2 grands abreuvoirs bleus (E7) |
| Pas d'artefact | Contour clair pointillé sur la clôture, ligne pointillée dans l'herbe, fragments d'herbe (E6) |
| Logistique cohérente, pas d'accessoire orphelin | Réserve : E2 ; 2 gros blocs bruns ambigus (E8) |
| Pente 2:1 | [MESURE] somme des 2 pentes 0,070 (sous le seuil d'alerte 0,15 du script : scène sans grandes arêtes droites) ; à l'œil, arêtes du sol, des toits et de la route sur 2:1 |
| Échelle | OK : vache ~25 px (2,5 m), ouvrier ~18 px, camion ~65 px |

### Défauts ext
| # | Grav. | Où | Quoi | Reco | Crop |
|---|---|---|---|---|---|
| E1 | **majeur** | (225-535,155-345) | 4 couloirs d'ensilage bâchés au lieu de 3, et non identiques (le 1er, en haut à gauche, plus court et différent) | Garder 3 couloirs identiques (copie du même sprite) | `defauts/e1_couloirs.png` |
| E2 | **majeur** | camion (302-390,392-457), ouvrier (298-311,375-410) | Camion-citerne garé le long du mur devant des fenêtres : aucune prise de lait, aucun tuyau ni raccord vers le bâtiment. L'ouvrier est collé sur l'arrière de la citerne (jambes chevauchant la cuve, pieds cachés) : ordre d'affichage faux | Placer le camion devant une porte avec un tuyau visible ; décaler l'ouvrier | `e5_citerne_laiterie.png` |
| E3 | **majeur** | (664-727,257-282), (585-653,288-312), (580-638,208-224) et ~3 autres | Vaches qui se chevauchent : corps et pattes mêlés par paires, lisibles comme un seul animal à 1x | Écarter de 8-10 px | `e3_vaches_centre.png`, `e4_vaches_bas.png`, `e2_vaches_haut.png` |
| E4 | mineur | (500-560,150-190) | Vaches debout sur le rebord des abreuvoirs bleus, pattes dans le vide | Les poser à côté | `e2_vaches_haut.png` |
| E5 | mineur | (400-465,485-520) | 5 niches à veaux blanches floues, collées entre elles, lisibles comme des tentes | Redessiner nettes, espacées | `e6_niches.png` |
| E6 | mineur | clôture (500-960,125-370), herbe (55-135,262-345) et (360-410,270-335) | Frange blanche pointillée sur le haut de la clôture, ligne pointillée dans l'herbe près de la vache isolée (840-980,320-380), 2 fragments d'herbe à bords coupés droit derrière le hangar et les couloirs | Nettoyer l'alpha, fermer le sol | `e9_vache_fin.png`, `e12_bord_droit.png`, `e8_talus_gauche.png` |
| E7 | mineur | (640-760,255-330) | 3 râteliers ronds au grillage pâle presque transparent, foin plat | Renforcer le contour | `e11_mangeoires_rondes.png`, `e3_vaches_centre.png` |
| E8 | mineur | (595-625,245-270) et (595-625,340-365) | 2 blocs bruns (balle carrée, rondin) d'usage ambigu au milieu de la prairie | Les retirer ou les identifier (balle ronde) | `e3`, `e4` |
| E9 | mineur | bâtiment | Pas de cuve à lait visible à l'extérieur ; pas de panneau ; salle de traite pas identifiable | Option : cuve + tuyau | tuiles |
| E10 | mineur | cour (430-620,500-600) | Fosse à lisier avec reflet sombre d'un mur (reflet net sur l'eau) et passerelle grise posée à côté | Accepter | `e7_cuve_fosse.png` |

## INT v3 — exigences de Rémy
| Exigence | Résultat |
|---|---|
| 2 rangées face à face, chacune avec mangeoire à foin devant | NON : la rangée du fond a la tête vers le mur et l'arrière vers l'allée (N1). Seule la rangée proche a du foin devant |
| Salle de traite carrousel, tuyaux/griffes sur les pis | Partiel : carrousel présent avec 12 places, griffes bleues reliées par un fil aux pis, mais poses fausses (N3) |
| Humains affairés | Partiel : 4 ouvriers (cuves, 2 au carrousel, 1 en allée) ; celui de l'allée est déformé (N4) |
| Cuves à lait qui se remplissent | OK : 3 cuves inox avec tuyauterie murale, 1 ouvrier |
| Vaches vues de face présentes | OK : 2 vaches de face au carrousel, nettes |
| Pas de fusion avec la paille | Pas de fusion avec la paille ; mais fusion entre vaches (N2) |
| Vraie coupe iso cohérente | OK : plan en L, murs sur 2 côtés, ombres cohérentes ; interstice entre 2 murs au fond (N7) |
| Même bâtiment/équipement/échelle/couleurs que l'ext | Partiel : murs crème, bleu de travail, mêmes vaches. Pas de rideaux verts ni de fenêtres sur les murs (N8) |
| Pente 2:1 | [MESURE] 0,085 (bas, mais arêtes visiblement sur 2:1 à l'œil) |

### Défauts int
| # | Grav. | Où | Quoi | Reco | Crop |
|---|---|---|---|---|---|
| N1 | **majeur** | rangée du fond (620-1010,230-460) | Les vaches du fond tournent le dos à l'allée, tête contre le mur, sans foin devant : les deux rangées ne sont pas face à face. Seule la rangée proche (800-1120,300-600) fait face à l'allée avec le foin | Retourner la rangée du fond (sprites vus de face, tête vers l'allée) et mettre une auge à foin devant | `i5_rangee_fond.png`, `i6_sortie_carrousel.png` |
| N2 | **majeur** | rangée proche (560-1010,400-600) | Vaches par paires se chevauchant : une vache à moitié cachée derrière sa voisine, pattes mêlées (6 paires). Admis par le producteur | Une vache par case, espacées | `i3_rangee_proche_g.png`, `i4_rangee_proche_d.png` |
| N3 | **majeur** | carrousel (280-510,300-470) et sorties (420-470,380-440), (520-545,390-430) | Vaches du carrousel inclinées à ~45°, plusieurs dépassent du garde-corps ou ont les pattes arrière dans le vide ; griffes bleues qui flottent au bout d'un fil ; 2 vaches d'entrée/sortie posées sur des panneaux gris plats qui les traversent | Orienter les vaches vers le centre, pieds sur la plateforme ; supprimer les panneaux | `i1_carrousel.png`, `i6_sortie_carrousel.png` |
| N4 | **majeur** | allée (780-810,385-450) | Ouvrier de l'allée déformé : jambes qui s'effilent et deviennent un trait blanc, pieds en blob | Remplacer le sprite | `i9_allee_ouvrier.png` |
| N5 | mineur | allée | Le foin d'allée lit comme de la litière, pas comme une mangeoire ; aucun abreuvoir visible | Auge plus nette | `i3`, `i4` |
| N6 | mineur | barrière (rangée fond vs proche) | Barrière en mailles grises au fond, rail vert à l'avant : styles différents (admis) | Unifier | `i7_fond_droit.png` |
| N7 | mineur | (330-380,200-300) | Interstice entre le mur de la salle des cuves et le mur central : le fond gris passe entre les 2 | Joindre ou arrêter proprement | `i8_trou_mur.png` |
| N8 | mineur | murs | Murs lisses sans rideaux verts ni fenêtres alors que l'extérieur a un bardage vert | Ajouter des ouvertures | tuiles |
| N9 | mineur | (440-450,377-405) | Formes bleues en forme de bottes près de l'ouvrier du carrousel, sens ambigu | Retirer ou préciser | `i1_carrousel.png` |
| N10 | mineur | tout | Vaches ~25 % petites par rapport aux ouvriers (hypothèse à l'œil) | Ajuster | tuiles |
| N11 | mineur | 3 cuves | Tuyauterie entre cuves et carrousel non visible (une rigole seulement) | Ajouter un tuyau | `i2_cuves.png` |

Points OK int : vache de face lisible, couleurs cohérentes, pas de bouillie, cuves nettes.

## Reco
1. Ext : réduire à 3 couloirs identiques (E1), raccorder le camion à une porte avec un tuyau (E2), écarter les vaches (E3). Le reste est cosmétique.
2. Int : retourner la rangée du fond (N1), séparer les vaches de la rangée proche (N2), refaire les poses du carrousel (N3), remplacer l'ouvrier d'allée (N4).
3. Nouvel audit indépendant avant verrouillage.
