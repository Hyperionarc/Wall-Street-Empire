# Audit indépendant — cochons ext v5 et int v4

Je n'ai produit aucune de ces images ; rien n'est corrigé ni généré. Fonds transparents : jugement sur composite gris. Ext : 2 tuiles lues à 100 % (x2) + crops v4/v5 côte à côte. Int : tuiles du coin sud-est lues à 100 % ; le reste de l'image est identique pixel pour pixel à v3 (mesure ci-dessous), déjà lu à 100 % dans l'audit v4. Crops dans `cochons_v5_ext/defauts/` et `cochons_v5_int/defauts/`. Coordonnées : ext 1024x640, int 1280x800.

## Verdicts
- **ext v5 : LIVRABLE** (0 critique, 0 majeur, 5 mineurs).
- **int v4 : LIVRABLE** (0 critique, 0 majeur, 4 mineurs).

## 1. Mes critiques et majeurs de v4 : tous corrigés
| Défaut v4 | Statut v5 |
|---|---|
| E1 ext (critique) : porc brun sans tête (563-577,325-336) | CORRIGÉ : le bloc est supprimé, les porcs bruns voisins sont entiers (crop `z1_brun_trio_v4_haut_v5_bas.png`) |
| E2 ext (majeur) : encoche dans le toit de cabine du camion (423-434,493-500) | CORRIGÉ : toit de cabine entier, forme d'origine (`z2_cab_*`) |
| Mineurs v4 : encoche toit tracteur, tache sombre sur le quai, pixels verts sur la citerne, poussière de détourage des clôtures | CORRIGÉS (`z4`, `z5`, `z10`, `z6`, `z7`) |
| N1 int (majeur) : coin sud-est mal reconstitué | CORRIGÉ : dalle continue, bord avant droit, base de mur en brique cohérente, pas de dent de scie (`w1_coin_se_v2_v3_v4.png`, `w2_bord_avant_*`) |

## 2. Diffs [MESURE]
- **Int v4 vs v3 : 15 072 px différents (1,47 %), tous dans la boîte (1048,517)-(1218,703)** ; alpha identique (0 px). Donc 0 pixel changé hors zone : porcs, caillebotis, murs, ouvriers, cloisons strictement identiques à v3. Vs v2 : 4,50 % (inchangé : v3 plus ce coin).
- **Ext v5 vs v4 : 32 689 px (4,99 %)**, alpha 2 975 px ; **vs v3 : 36 901 px (5,63 %)**, alpha 3 649 px. Bbox (34,128)-(989,615). Zones : porcs du parc, bande de toit (480-700,340-440), quai et camion à une cabine, 2 camions, tracteur, bords de clôture et bord de sol. Rien de changé dans les bâtiments, les 3 silos (copies pixel identiques conservées : doublons 513 et 448 votes), la fosse, le bureau, les voitures. Les porcs ont été replacés (ils ne chevauchent ni bâtiment ni clôture, aucun contact).
- **Patch de toit recopié : non détecté** [MESURE : recherche de fenêtres 8x8 identiques ailleurs dans l'image sur la bande de toit (540-640,345-405) : décalages dispersés, 17 à 21 occurrences, identiques à v3 et v4].
- **Mur cloné int : non visible**. Hypothèse faible [MESURE] : après retouche, la zone de mur (1100-1215,500-600) contient des fenêtres identiques à décalage (6,3) et ses multiples (~2 % des fenêtres, aucune en v2). Je ne le vois pas à l'œil à 100 %.
- Détecteurs : pente 2:1 ext 0,088 / int 0,154 ; int 0 copie exacte de porc hors modules d'enclos.

## 3. Défauts ext v5 (tous mineurs)
| # | Où | Quoi | Reco | Crop |
|---|---|---|---|---|
| E1 | bord du sol, côté route (30-330,360-470) et bord bas jusqu'à la citerne | Contour pointillé clair le long du bord de la route (nouveau en v5). Léger à 1x | Éroder l'alpha de 1 px ou refaire le bord | `z9_bord_bas_*`, `z10_citerne_*` |
| E2 | (560-640,357-400) | Patch de toit lissé, sans cannelures, à l'endroit de la clôture effacée (toujours visible, atténué) | Reprendre la texture de tôle | `z3_toit_*` |
| E3 | roues arrière du camion de citerne | Léger halo clair revenu autour de la roue arrière (770,1110 dans le crop x8) | Nettoyer | `z10_citerne_*` |
| E4 | parc | Porcs légèrement flous (réduits x0,8), ombres un peu décollées, porcs un peu grands par rapport aux voitures (~1,2x) | Accepter | `z8_parc_milieu_*` |
| E5 | silos, auges | Copies exactes voulues (3 silos identiques, auges identiques) : conforme à la demande, à noter pour le suivi | — | — |

Exigences de Rémy vérifiées en v5 : 3 silos identiques alignés, camion à une cabine collé au quai, camion d'aliment aux silos avec tuyau, fosse + tonne, bacs d'équarrissage, bureau, voitures, ouvriers, pas de vide inutile ni de gravier vide, porcs derrière le bâtiment et jamais par-dessus, aucun porc fusionné, auges et abreuvoirs nets, herbe plane, pente 2:1.

## 4. Défauts int v4 (tous mineurs)
| # | Où | Quoi | Reco | Crop |
|---|---|---|---|---|
| N1 | (1120-1200,570-600) | Léger rectangle de mur un peu plus clair (haut de la zone retouchée) et transition nette entre base grise et base brique du bord avant vers (1180,650) | Fondre la couture | `w3_mur_base_v2_v3_v4.png` |
| N2 | (440,340) et (950,600) | Ouvriers lisses type figurine, sans visage (inchangé) | Accepter ou refaire | tuiles |
| N3 | (1000-1090,545-575) | Porc couché en boudin (inchangé) | Pose plus lisible | `y5` (audit v4) |
| N4 | 12 enclos | Modules enclos/caillebotis clonés, cohérents (inchangé) | Varier légèrement | tuiles |

## 5. Reco
Les deux images peuvent être verrouillées. Avant verrouillage, si possible : nettoyer le contour pointillé du bord de route ext (E1) et le patch de toit (E2). Aucun de ces points n'est bloquant.
