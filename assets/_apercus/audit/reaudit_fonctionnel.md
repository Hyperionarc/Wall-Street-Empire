# Ré-audit fonctionnel (règles F+1 à F+8) des 6 versions actuelles

Auditeur indépendant, 15 déc. Image entière, tuiles à 100 %, composite gris. Étiquettes : [MESURE] script, [HYPOTHESE] alerte auto, [OEIL] lecture. Règles : `tools/factory_ai/PROTOCOLE_AUDIT.md` §7 (nouveau) ; aides auto : `auditer_tuiles.py` (`d_objets_sur_toit`, `d_repartition` avec `--zone --points`, `d_palette`, `d_monotonie`). Dossiers de crops : `reaudit/<image>/defauts/`.

## Synthèse : aucune des 6 images n'est LIVRABLE
| image | verdict | critique | majeur | mineur | règles F+ en échec |
|---|---|---|---|---|---|
| bovins ext v4 | À CORRIGER | 1 | 2 | 3 | F+1, F+2, F+4, F+3(m) |
| bovins int v5 | À CORRIGER | 0 | 4 | 2 | F+3, F+4, F+2, F+5 |
| cochons ext v5 | À CORRIGER | 0 | 2 | 3 | F+6, F+5 |
| cochons int v4 | À CORRIGER | 1 | 2 | 2 | F+5, F+7, F+4, F+8 |
| poulets ext v6 | À CORRIGER | 0 | 1 | 4 | F+4/F+5 (aucun humain) |
| poulets int v5 | À CORRIGER | 0 | 2 | 3 | F+4, F+5 |

Ce que j'avais déclaré LIVRABLE à tort : bovins ext v4 (avec réserves), bovins int v5 (avec réserves), cochons ext v5, cochons int v4, poulets ext v6, poulets int v5 (avec réserves). Les 6 passaient mon ancien §3 (forme, découpe, anatomie).

## Cause commune de mes ratés (valable pour tous les défauts ci-dessous)
1. **Mon protocole ne posait que des questions de forme** (tête, pattes, halo, doublons) ; aucune de fonction, d'appui, de répartition, de vie.
2. **Audit de non-régression, pas d'image entière** : j'ai vérifié les défauts de la version précédente et le diff annoncé par le producteur. Un défaut déjà présent et non cité était hors champ.
3. **J'ai accepté des « admis par le producteur »** (pas de griffe sur les vaches de face, flexible court, barrière grise) comme mineurs au lieu de les juger contre la règle.
4. **Pas d'inventaire** (qui fait quoi, sur quoi cela repose) ni de crop systématique des pieds des humains.
5. Mes détecteurs ne cherchent que des doublons de pixels, des blobs de peau et des zones molles : aucun ne regarde une répartition, un support, une couleur de machine ou un véhicule. Ce n'est pas un détecteur muet par hasard, il n'existait pas.

## 1. ferme_bovins_ext_v4 : À CORRIGER
Inventaire [OEIL] : 3 humains (gravier à gauche (245,330) marche ; cour (277,400) tablette ; (527,345) bras levé, près de la clôture) ; 2 véhicules (citerne à lait inox : cohérente avec une laiterie ; tracteur + remorque de balles rondes) ; ~32 vaches en pâture ; 3 couloirs bâchés ; 5 niches à veaux vides ; fosse à lisier.
| # | règle / gravité | position (x,y,x2,y2) | défaut | pourquoi mes audits l'ont raté |
|---|---|---|---|---|
| 1 | F+1 majeur | (418,307,495,364) [détecteur : candidat, aussi un 2e sur gravier (273,309,339,399) = remorque, légitime] | pyramide de ~10 balles rondes posée SUR le toit de l'extension de la laiterie. Crop `F1_balles_sur_toit.jpg` | la pyramide était dans mes tuiles et n'apparaît dans aucun de mes rapports v3/v4/reaudit précédent (je n'y ai noté que « tas ambigu sous la remorque », autre objet, et « tracteur avec balles OK »). Je lisais les balles comme un accessoire du tracteur ; aucune question « sur quoi repose-t-il ? » dans le protocole |
| 2 | F+2 **critique** | (518,325,534,362) | ouvrier au bras levé les pieds à hauteur de la lisse de la clôture, sans sol sous lui (rail qui passe entre les chaussures). Crops `F2_ouvrier_sur_cloture.jpg`, `ouvrier_cloture_x10.jpg` | je l'ai cité par ses coordonnées dans l'audit v4 comme « ouvrier à (527,345) » sans regarder ses pieds. Mes crops n'étaient faits que sur des défauts déjà soupçonnés ; la tuile x2 ne montre pas la lévitation |
| 3 | F+4 majeur | 3 humains | aucun ne travaille : un marche sans but, un pose avec tablette, un lève le bras vers rien (les vaches ne sont pas près de lui) ; la citerne n'est reliée à aucune prise (flexible court vers une fenêtre) | je comparais au « E2 partiel » de la v3 ; règle F+4 inexistante |
| 4 | F+3 mineur | pâture (440,120)-(960,380) | vaches concentrées dans le tiers haut et autour des abreuvoirs ; zone basse près du bâtiment vide ; 1 vache seule dans le petit enclos (895,340,915,360). Crop `F3_repartition_vaches.jpg` | la répartition n'était pas une rubrique |
| 5 | F+5/F+8 mineur | niches (380,480)-(470,520), cour | 5 niches blanches identiques, flou, vides ; aucune trace de roue, de boue aux abreuvoirs, aucun humain ne nourrit ni ne nettoie ; scène propre et sage | « niches floues » était déjà notée ; « vie » jamais |
| 6 | mineur (hérité) | clôtures | franges pointillées, herbe fragmentée (55,262)-(135,345) | déjà notés |
Pas de défaut F+6 (citerne lait = laiterie) ni F+7.

## 2. ferme_bovins_int_v5 : À CORRIGER
Inventaire : ~46 vaches (17 rang du fond, ~20 rang proche, 8 manège) ; 4 humains (2 sur le manège, 1 dans l'allée, 1 près des cuves) ; 3 cuves à lait.
| # | règle / gravité | position | défaut | pourquoi raté |
|---|---|---|---|---|
| 1 | F+3 majeur | manège (280,300)-(510,460) | les 8 vaches sont en deux rangs droits tout en haut et tout en bas de la plate-forme ; les côtés E et O sont vides, occupés par 2 ouvriers. [MESURE] `--points` 8 vaches : alerte « CONCENTRES haut et bas 100 %, bande centrale vide » ; un manège de traite remplit tout le pourtour. Crop `F3F4_carrousel.jpg` | je jugeais « radial plausible » sans regarder le plan : je ne voyais que le défaut v4 (barres bleues). Jamais compté les postes |
| 2 | F+4 majeur | 4 vaches de face (340-425,395-440) | aucune griffe : elles regardent la caméra sans rien d'autre ; les 4 de dos ont un tuyau bleu et un oval flottant sous le pis, non branché aux trayons de façon lisible ; l'ouvrier de gauche tient une tablette, celui de droite se penche vers une tête (il ne branche rien). Je l'avais noté « admis ». Même crop | j'ai accepté « pas de griffe sur les vaches de face » comme réserve (règle F+4 absente) |
| 3 | F+2 majeur (limite) | rang du fond, ~17 vaches, ex. (590-625,440-480) crop `F2_pieds_sur_lisse.jpg` | les pattes avant passent devant la lisse et les sabots pendent à la hauteur de la barre : les vaches semblent suspendues à la lisse ; la pose « tête baissée » est répétée (même sprite) | audit v5 limité à « tête vers l'allée lisible ? » ; je n'ai pas fait de crop pattes/lisse |
| 4 | F+5 majeur | tout l'intérieur | du foin devant les deux rangs, mais personne ne nourrit ni ne nettoie : 1 ouvrier lit une tablette dans l'allée, aucun raclage de l'allée brune, rangs et litière identiques d'un bout à l'autre, cuves sans niveau de remplissage visible (les 3 jauges sont plates). Crop `F5_allee_cuves.jpg` | non demandé par mon protocole |
| 5 | F+8 mineur | murs/sol | symétrie parfaite des deux rangs, aucun détail de vie (traces, éclaboussures, désordre) | idem |
| 6 | mineur | (400,330)-(520,420) | plate-forme du manège striée seulement à droite, rails fantômes à gauche, pieds de l'ouvrier gauche flous | déjà noté en v5, laissé « mineur » |

## 3. ferme_cochons_ext_v5 : À CORRIGER
Inventaire : ~60 porcs dans le parc ; ~7 humains autour du bâtiment, aucun dans le parc ; véhicules : bétaillère au quai, **citerne inox type lait raccordée par flexible au pied du silo n°1**, tracteur + tonne à lisier, 3 voitures ; 3 silos identiques ; auges, abreuvoirs, abri.
| # | règle / gravité | position | défaut | pourquoi raté |
|---|---|---|---|---|
| 1 | F+6 majeur | (538,512,632,582) | le camion qui alimente les silos d'aliment est une citerne inox ronde de lait (cabine crème, cuve ronde brillante, flexible dans la base du silo). Il faut un camion-silo pneumatique (cuve blanche/grise à trappes et tuyau). Crop `F6_citerne_inox_aux_silos.jpg` | j'ai noté « 3 silos identiques » et « camion présent » en v5 ; aucune règle « véhicule = fonction ». Un camion était un camion |
| 2 | F+5 majeur (ext) | parc (330,140,990,480) | 60 porcs sur boue uniforme, aucun humain dans le parc : personne ne nourrit ni ne nettoie, aucune zone propre/sale ; auges sans contenu lisible. Crop `F5_parc_sans_humain.jpg` | mes audits comptaient anatomie des porcs, pas l'activité |
| 3 | F+3/F+8 mineur | parc | porcs répartis en confetti uniforme, tous debout et en marche, mêmes sprites (11 groupes de doublons exacts [MESURE]) ; aucun couché à l'ombre de l'abri, aucun au repos près des auges | doublons vus mais traités comme « pose répétée, mineur » |
| 4 | F+8 mineur | route/parking | bonne richesse (voitures, bennes, tracteur) mais pas de traces de roues, de boue à la sortie, d'humain avec la bétaillère | |
| 5 | mineur | (115,330)… | 7 humains tous debout, immobiles au bord de la route ou de l'herbe (F+4) | |

## 4. ferme_cochons_int_v4 : À CORRIGER
Inventaire : ~24 porcs dans 14 enclos (1 à 3 par enclos, 11 porcs bruns, 13 roses) ; 2 humains ; 14 auges ; 14 abreuvoirs ; couloir central.
| # | règle / gravité | position | défaut | pourquoi raté |
|---|---|---|---|---|
| 1 | F+5 **critique** | auges (400,270)-(720,420) et tous les enclos | auges vides (aucun aliment), aucun humain ne nourrit, aucun ne nettoie, tous les enclos sont également propres : caillebotis neuf, dalle grise. C'est exactement le motif de refus F+5. Crop `F5_auges_vides.jpg` | mes audits v2 à v5 ont traité les porcs et la brique (jambons, fusions, ouvrier sans visage) : je n'ai jamais regardé « dans l'auge » |
| 2 | F+7 majeur | tous les enclos | 1 à 3 porcs par enclos d'environ 10 m² ; l'effectif est ~5 fois trop faible ; des enclos entiers sont vides (dernier enclos (880,500)-(1090,640) : 3 porcs sur 30 m²). Crop `F5_F7_dernier_enclos_et_vide.jpg` | j'avais retenu « effectif ≥ 24 porcs » comme suffisant, sans calculer la densité |
| 3 | F+4 majeur | (435,345) et (950,600) | l'ouvrier du couloir marche sans tâche, l'autre debout au centre du couloir, les bras ballants ; ils ne nourrissent ni ne nettoient, aucun outil. Crop `F4_ouvriers.jpg` | « ouvriers lisibles avec visage » suffisait pour passer |
| 4 | F+8 mineur | enclos entiers | même gabarit répété 14 fois (auge, cloison, abreuvoir, caillebotis), aucune variation de litière, pas de lisier ni d'éclaboussure ; pas de lumière ni de reflet | |
| 5 | F14 mineur (vide) | (700,580)-(1080,740) | grand couloir/dalle vide devant, hors échelle | déjà noté en v4 |

## 5. ferme_poulets_ext_v6 : À CORRIGER
Inventaire : ~400 poules (blanches/rousses) sur le parcours ; 3 abris en bois ; 8 mangeoires jaunes, 6 abreuvoirs bleus ; silo avec vis vers le bâtiment ; tracteur garé ; bétaillère ; **0 humain**.
| # | règle / gravité | position | défaut | pourquoi raté |
|---|---|---|---|---|
| 1 | F+4/F+5 majeur | image entière | aucun humain nulle part : personne ne ramasse les œufs, ne nourrit, ne conduit le tracteur ou le camion. Un élevage sans personne | je validais « 0 pixel changé hors zone » et la cohérence des sprites ; compter les humains n'était pas une règle |
| 2 | F+6 mineur | (500,600)-(615,695) vue 1280 | la bétaillère est garée côté route, à ~100 px du quai, cabine vers la route, pas devant la rampe. Objet noir rond sans usage lisible sur la rampe (≈(1020,1030)-(1060,1065) en pleine résolution). Crop `F6_quai_camion_objet_noir.jpg` | |
| 3 | F+3 mineur | parcours | poules en confetti uniforme sur toute la prairie : aucune près des mangeoires, des abris, de l'ombre ; ~6 px chacune, illisibles à l'échelle du jeu. Crop `F3_poules_confetti.jpg` | |
| 4 | F+8 mineur | herbe | herbe uniforme, aucune zone piétinée devant le bâtiment, devant les mangeoires ni autour des abreuvoirs ; aucune trappe d'envol visible sur la façade | |
| 5 | mineur | tracteur | tracteur garé sur l'herbe sans fonction (pas d'outil), à côté du silo | |

## 6. ferme_poulets_int_v5 : À CORRIGER
Inventaire : ~120 poules vues sur 15 rangées de pondoirs et sol ; ~8 humains (silo 1, chariot 1, rangée de nids 1, couloir 1, calibreuse 1 opérateur + 1 comptoir + 2 palettes) ; calibreuse grise 6 plaquettes ; chambre froide.
| # | règle / gravité | position | défaut | pourquoi raté |
|---|---|---|---|---|
| 1 | F+4 majeur | calibreuse (1640,1180)-(2300,1500) : humains aux palettes et au comptoir, + silo, nids, couloir | 5 humains sur ~8 sont à l'arrêt, debout, un carton ou un plateau à la main, sans verbe d'action (les deux près des palettes se tiennent face à face sans geste). Seuls l'opérateur de la calibreuse et celui du chariot travaillent clairement. Crops `F4_ouvriers_calibreuse.jpg`, `F4_ouvrier_nids.jpg` | je jugeais l'anatomie (visage, mains, échelle) |
| 2 | F+5 majeur | tout l'intérieur | nourriture oui (chaînes jaunes), mais personne ne nettoie ni ne contrôle l'élevage : litière identique partout, aucune zone sale ou propre, pas de fientes ni de poussière ; seule l'activité œufs est montrée. Crop `F5_litiere_propre.jpg` | |
| 3 | F+8 mineur | rangées | 15 rangées identiques, même séquence de poules, symétrie ; calibreuse devenue grise mais sans reflet d'inox (déjà v5 mineur) | |
| 4 | F+3 mineur | sol | peu de poules au sol, aucune autour des mangeoires jaunes du sol ; les poules sont presque toutes sur les rangées | |
| 5 | mineur | plaquette B | lettre ambiguë, illisible à 100 % | |
Pas de défaut F+1, F+2, F+6, F+7 constaté.

## Limites de ce ré-audit
- F+2 (lévitation) et F+4 (action) restent 100 % [OEIL] : j'ai fait un crop ×8 à ×10 des pieds de tous les humains d'ext bovins, int bovins, int cochons ; pour les ~50 humains restants (poulets, cochons ext) j'ai vérifié à 100 % sans crop de pieds systématique. Un défaut de lévitation de petite taille peut subsister dans ces 3 images.
- `d_objets_sur_toit` : a retrouvé les balles (bovins ext v4), mais sur poulets int il sort 2 faux positifs (gilets orange sur dalle). `d_palette` ne sort rien sur les 6 images (cohérent : il détecte v4 poulets int mais pas v5). `d_monotonie` : muet sur les 6 images (le chiffre mélange murs et sol : outil à retravailler). `d_repartition` : fiable seulement avec `--points` relevés à l'œil.
- Lecture : bovins ext (3 tuiles), bovins int (3, lues dans l'audit v5 du même jour), cochons ext (3), cochons int (3 sur 9 à 100 % x2 : L1_C1, L2_C2, L3_C3 + composite ; les 6 autres recouvrent les mêmes enclos), poulets ext (6/6), poulets int (7/8, L2_C1 vide-gris lue en plus).
