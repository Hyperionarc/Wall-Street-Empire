# Audit indépendant : poulets ext v6 et int v3

Auditeur indépendant (n'a rien produit, rien corrigé, aucune génération). Protocole `tools/factory_ai/PROTOCOLE_AUDIT.md`, outil `auditer_tuiles.py`.
Lecture à 100 % de **toutes** les tuiles : int v3 (2560×1600) = 16 tuiles de 1024 px (L1-L4 × C1-C4) ; ext v6 (2048×1280, emprise utile 1924×978) = 8 tuiles de 768 px. Étiquettes : [MESURE] chiffre du script, [OEIL] lu sur tuile/crop, [HYPOTHESE] non confirmé. Coordonnées = pixels de l'image d'origine (x0,y0,x1,y1). Crops dans `poulets_ext_v6/defauts/` et `poulets_int_v3/defauts/`.

## Verdicts
| Image | Critique | Majeur | Mineur | Verdict |
|---|---|---|---|---|
| ferme_poulets_ext_v6.png | 0 | 0 | 7 | **LIVRABLE** (mineurs listés) |
| ferme_poulets_int_v3.png | 0 | 0 | 6 | **LIVRABLE** (mineurs listés) |

## 1. Les défauts de l'audit précédent sont-ils corrigés ?
| Défaut v5 / v2 | Résultat | Preuve |
|---|---|---|
| Toit mangé par l'herbe (ext) | **Corrigé** : arêtes de toit droites, pente nette du faîte au bord | [OEIL] tuiles L1_C2, L2_C2, L2_C3 ; crop `P5_faite_toit.png` |
| Auges rectangulaires (ext) | **Corrigé** : aucune dans le parc, seulement ~11 mangeoires jaunes rondes + ~9 abreuvoirs bleus ronds | [OEIL] 8 tuiles ; crops `P1_poules_densite.png` |
| Poules en grappes (ext) | **Corrigé** : ~350 poules, séparées, aucune silhouette soudée | [OEIL] ; crop `P1` |
| Poules 3× trop grosses (ext) | **Corrigé** : poule ≈ 11 px pour un camion de ≈ 190 px (8 m, ≈ 24 px/m) = ≈ 0,45 m | [MESURE approx.] sur crops ; int : poule ≈ 28 px pour un ouvrier ≈ 90 px, cohérent |
| Modules de volière identiques (int) | **Corrigé pour l'essentiel** : 0 copie exacte de pixels (v2 : 12 groupes) ; portes de nids vertes/rouges/brunes, longueurs différentes, étiquettes de rangées (1, C2, C3) | [MESURE] `detecteurs.json` doublons = 0 ; [OEIL]. Reste : même gabarit et même pas entre blocs (mineur M-I1) |
| Style plat (int) | **Corrigé en partie** : grain, murs tachés/veinés, sol en copeaux, ombres douces ; moins plat qu'en v2 | [OEIL] ; l'écart avec l'extérieur reste un peu visible (mineur M-I2) |
| Œufs / nids (int) | **Corrigé** : poules dans les nids (portes ouvertes avec poule visible), œufs blancs/bruns bien visibles sur les tapis | [OEIL] crops `H1_nids_poules.png`, `E1_oeufs_tapis.png` |
| Apport d'aliments (int) | **Corrigé** : silo galvanisé gris avec vis, 3 ouvriers qui portent des cartons jaunes d'aliments, palette jaune, chariot chargé | [OEIL] crops `W1_ouvrier_silo.png`, `W2_chariot.png`, `W5_porteur_C2.png` |

## 2. Nouveaux défauts (aucune régression critique ou majeure trouvée)
Pas de poule fusionnée, hachée ou en « jambon » sur les 24 tuiles ; ouvriers : 2 mains, 2 jambes, proportions justes, gilets lisibles, rien de tronqué ; rien ne flotte ; pente 2:1 de la silhouette intacte.

### Extérieur v6 (tous mineurs)
| ID | Position | Défaut | Origine | Correction |
|---|---|---|---|---|
| M-E1 | feeders : ex. 950,420,1150,560 | Mangeoires jaunes ≈ 45 px = ≈ 2 m à l'échelle des poules (≈ 4× trop grosses) ; abreuvoirs ≈ 35 px ; lisibles mais hors échelle par rapport à l'intérieur (mangeoire ≈ 1,2× la poule) | sprite composé [HYPOTHESE, choix de lisibilité ?] | réduire de ~40 % ou assumer |
| M-E2 | global | Image apparemment agrandie ×2 : camion, tracteur, silo, texte de bâtiment mous à 100 % ; l'intérieur v3 est net | rendu [OEIL] | régénérer/affiner à 2048 |
| M-E3 | 1880,700,1990,780 | Coin droit de la clôture : barrière/portail confus, bord en escalier | détourage [OEIL] ; crop `P3_coin_cloture.png` | nettoyer |
| M-E4 | 600,260,1060,480 | Clôture du fond gauche = panneaux verts translucides, bord crénelé en dents de scie sur toute l'arête | détourage [OEIL] ; crop `P6_cloture_fond_gauche.png` | clôture opaque |
| M-E5 | 380,430,700,520 | Dents de scie au faîte du toit (admis par le producteur) | détourage ; crop `P5` |
| M-E6 | 960,1000,1200,1100 | Objet noir au pied du quai (admis) | FLUX ; crop `P4_quai_objet_noir.png` |
| M-E7 | pignon droit | Pignon sans porte (admis) ; poules sans ombre portée visible (aspect « confettis » à 100 %) | FLUX / sprite [OEIL] |

### Intérieur v3 (tous mineurs)
| ID | Position | Défaut | Origine | Correction |
|---|---|---|---|---|
| M-I1 | blocs de volières, 330-2300,230-1450 | Blocs encore bâtis sur le même gabarit et le même pas (3 groupes de rangs parallèles) : répétition perceptible, pas de copie exacte | sprite composé [MESURE 0 copie + OEIL] | 1-2 gabarits de plus (longueur, étages) |
| M-I2 | cadre d'ensemble | Style illustré (aplats nets, contours) encore plus « dessin » que l'extérieur photoréaliste | style [OEIL] | harmoniser grain/lumière |
| M-I3 | tapis à œufs, crop `E1_oeufs_tapis.png` | Œufs ≈ 8-9 px (≈ 18 cm à l'échelle) : ≈ 3× trop gros, mais lisibles | sprite [HYPOTHESE, lisibilité] | accepter ou réduire |
| M-I4 | 850,600,880,690 (ouvrier bleu) et autres | Visages sans traits (aplat sombre/beige), admis par le producteur ; crop `W3_ouvrier_echelle_bleu.png` | sprite [OEIL] | variantes de visages |
| M-I5 | 800,660,830,690 | Boîte rouge au sol près d'une échelle blanche : usage inconnu | [OEIL] crop `F1_echelle_objet_rouge.png` | retirer ou étiqueter |
| M-I6 | étiquettes de rangées | Rangée « 1 » puis « C2 », « C3 » : numérotation incohérente | [OEIL] | « C1 » |
| (note) | 6-7 mangeoires jaunes rondes au sol (≈ 35 px) | Conformes : cohérentes avec l'extérieur en couleur et forme ; les auges jaunes longues restent dans les volières (normal, chaîne d'alimentation) ; pas de mangeoire ronde sur les étages | [OEIL] | néant (pas un défaut) |

## Cohérence ext/int
Même bâtiment : crème + toit/trim bleu-gris, silo galvanisé gris à conique + vis au pignon gauche, mangeoires jaunes rondes, abreuvoirs bleus (ext : ronds ; int : lignes bleues + ronds), local froid à l'extrémité droite côté quai (« FROID 4 °C », étiqueté) [OEIL]. Échelle poule/humain : ext et int cohérentes (≈ 0,45 m). Reste : définition (ext molle, int nette) et mangeoires ext trop grosses.

## Recommandation
Livrer les deux à Rémy. Si une passe supplémentaire est voulue : netteté de l'ext (M-E2), taille des mangeoires ext (M-E1), clôtures (M-E3/E4), un second gabarit de volière (M-I1).
