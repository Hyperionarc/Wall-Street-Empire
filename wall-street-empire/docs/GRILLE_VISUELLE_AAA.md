# Grille visuelle « niveau AAA » : 34 critères tirés des 4 références de Rémy (Anno en tête)

Rémy a donné quatre références dès le départ : **Capitalism Lab**, **SimCity (2013)**, **Civilization** et **Anno**. Précision de Rémy : sa **référence principale de direction artistique est ANNO (1800 / 2205), « avec des rendus magnifiques »**. Les quatre références n'ont jamais été converties en critères vérifiables, d'où des audits qui valident « propre, sans défaut d'anatomie » mais passent à côté de l'écart de fond : le rendu reste celui d'une bonne maquette fonctionnelle, pas d'un jeu AAA. Cette grille comble ce manque. Elle est appliquée au jeu actuel dans `ECART_REFERENCES_AAA.md` et résumée en checklist dans `tools/factory_ai/PROTOCOLE_AUDIT.md` (§ 8, « Niveau AAA »).

Complète `CHARTE_VISUELLE.md` et `STYLE_BATIMENTS.md` (ce qu'on a le droit de dessiner) : la grille dit **à quel niveau de finition on juge le résultat**.

**Poids Anno.** Les 14 critères marqués **★** viennent d'Anno (densité et finesse des détails, ouvriers et vie animée, chaînes de production visibles, eau, lumière dorée, profondeur, harmonie de palette) : ils comptent **double** dans la note globale (voir § 3). Le § 4 « Cap Anno » en tire 8 principes applicables directement à nos sprites Blender.

## 0. Honnêteté sur la méthode (à lire avant les seuils)

- **Aucune image sous droit n'a été téléchargée ni copiée.** La recherche (web, requêtes génériques) a donné des principes de direction artistique, très peu de chiffres. Les seuils « AAA » ci-dessous sont donc des **cibles de travail** déduites de ces principes et de l'observation de jeux du même genre ; ils ne sont pas mesurés sur les captures des jeux de référence. Chaque ligne est étiquetée :
  - **[MESURE]** : chiffre calculé par `tools/factory_ai/metriques_aaa.py` sur une capture, reproductible ;
  - **[ŒIL]** : jugement sur une capture ou un crop, selon une question fermée (oui/non, compter) ;
  - **[CIBLE À CALIBRER]** : le seuil est une hypothèse ; il sera recalé quand Rémy (ou l'auditeur) aura pris ses propres captures des 4 jeux à 1280 x 800 et les aura passées dans le même script. **Tous les seuils de cette grille sont dans ce cas** tant que cette calibration n'est pas faite.
- Mesurer sur une **capture du jeu réel** : Playwright headless 1280 x 800, dpr 1, caméra fixe, zone carte = x 70 à 1110, y 80 à 690 (hors rail, HUD, barre du bas). Un détecteur muet ne prouve rien (règle du `PROTOCOLE_AUDIT.md` § 2).
- Barème : **A** = niveau AAA, **B** = acceptable (livrable mais pas « wow »), **C** = insuffisant (écart visible pour un joueur de la référence).

## 1. Ce que disent les références (synthèse, sans copie d'image)

Sources lues : voir § 7. Les phrases sont des paraphrases d'entretiens ou d'articles publics.

### Anno 1800 (et 2205) : la référence principale
- Ton de la direction artistique : époque reconnaissable **sans être sombre ni crasseuse** ; rendu un peu « peint » qui complète la finesse des modèles.
- **Animations générales et événementielles** (bouilloires, cheminées qui fument, étincelles) avec **aléa intégré** pour que deux bâtiments identiques ne jouent pas la même animation en même temps. Les parcelles d'habitation portent de petits détails narratifs (objets, textures, animations) : ils racontent la vie des habitants.
- **Chaîne de production lisible** : chaque palier d'habitants fournit sa main-d'oeuvre aux bâtiments de production ; le port conditionne la forme des quartiers industriels.
- Les assets sont pensés pour la **vue éloignée** : couleurs et textures vérifiées dézoomées.
- Ce que je n'ai pas trouvé en source publique : des chiffres (densité d'objets, taille des ouvriers). Les ordres de grandeur du § 4 sont donc des cibles à valider sur captures.

### SimCity (2013, moteur GlassBox)
- **Maquette « tilt-shift »** : le directeur artistique cite l'esthétique du tilt-shift comme inspiration majeure. Quand la caméra descend vers le sol, l'effet est **renforcé** : premier plan et arrière-plan flous, bande nette au milieu. Effet cherché : « monde modèle réduit » qui donne envie d'y poser la main, et profondeur d'espace. Un producteur parle aussi de sursaturation et de profondeur de champ comme inspirations. Le même directeur compresse volontairement les tailles de bâtiments et exagère les traits clés, « comme les modélistes ferroviaires », pour que des bâtiments très différents cohabitent.
- **La ville vit parce que la simulation tourne dessous** : fenêtres d'immeubles qui s'allument et s'éteignent selon les journées imaginées des habitants, pompes à pétrole lentes et mélancoliques (le mouvement fait l'ambiance), véhicules qui suivent de vrais itinéraires vers de vraies destinations, citadins individuels, bâtiments animés. But déclaré : un fac-similé vivant d'une vraie ville, pas un décor.
- L'art « doit transmettre de l'information, pas seulement décorer ».

### Civilization VI / VII
- Le directeur artistique défend les **silhouettes distinctes** ; le producteur parle d'une lisibilité de carte « massive » nécessaire parce que des dizaines de bâtiments par district s'affichent. On privilégie **forme et volume plutôt que détail**, car le jeu se joue très dézoomé.
- Palette reprise de Civilization Revolution et de Civ IV (couleurs vives, ludiques mais lisibles) ; icônes volontairement **simples** ; chaque bâtiment, quartier, technologie est un choix clair.

### Capitalism Lab (interface, données)
- Pas de rendu 3D à imiter : sa force est **l'information** : menu gauche permanent, fenêtres à onglets ouvertes par le joueur, carte laissée libre, **comparaison Local / Moyenne** au coeur des décisions de prix, camemberts de parts de marché, barres offre/demande par unité, courbes sur 12 à 36 mois, HUD très sobre. Voir `CAPLAB_SITE_CRAWL.md` (captures fournies par Rémy).
- Je n'ai trouvé **aucune critique publique chiffrée** de son interface : tout ce qui concerne l'UI vient des captures de Rémy déjà analysées.

### Deux références d'iso AAA
- **Age of Empires IV** : l'art direction vise « plus de profondeur et de couleur » qu'AoE II, mais les forums rapportent trois reproches utiles à tester chez nous : **carte encombrée**, **bâtiments trop bas ou compressés** qui cassent l'échelle, **lisibilité moindre** qu'AoE II.
- **Cities: Skylines** : la louange publique porte sur la **densité de détail partout dans la ville** ; des modders reproduisent le look des SimCity isométriques en verrouillant la caméra : l'iso reste valable si la finition suit.

## 2. La grille (34 critères ; ★ = poids Anno, compte double)

Légende : **Réf.** = jeu qui illustre le critère. **Test** = comment mesurer sur une capture. Seuils A / B / C.

### A. Silhouette et lisibilité

| ID | Critère | Réf. | Test d'audit | A (AAA) | B (acceptable) | C (insuffisant) |
|---|---|---|---|---|---|---|
| A1 | **Silhouette distincte par fonction** : on reconnaît une usine, une ferme, un port, une école à leur seule forme | Civ VI, Anno | [ŒIL] sprite en aplat noir (alpha) à 128 px de large ; un relecteur aveugle classe 8 familles. [MESURE] nombre de types qui partagent le même fichier sprite (`P2_NAMES` de `build.py`) | ≥ 90 % de reconnaissance ; 0 doublon | 70 à 89 % ; ≤ 2 doublons | < 70 % ou > 2 doublons |
| A2 | **Lisibilité à zoom lointain** | Civ VI, Anno | [ŒIL] capture au zoom d'ensemble (0,42), réduite de moitié : repérer Mall, hôpital, port, usines, fermes sans légende | tous les repères identifiés par forme et couleur | repères trouvés avec les étiquettes | repères perdus dans le tissu |
| A3 | **Contraste figure/fond et repères hiérarchisés** : un bâtiment phare se détache du tissu courant | SimCity, Civ VI | [MESURE] écart-type de la luminance sur la zone carte ; [ŒIL] repères ≥ 1,5 fois plus hauts ou contrastés que le tissu | écart-type ≥ 0,21 | 0,16 à 0,21 | < 0,16 |

### B. Échelle et proportions

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| B1 ★ | **Humain à l'échelle** : 1,75 m, présent et lisible, nombreux autour des sites | Anno, SimCity | [MESURE] hauteur en px d'un passant ; attendu = 1,75 x 8,09 px/m x zoom ; [ŒIL] présence de passants/ouvriers à chaque site | ratio 0,8 à 1,3 et présent partout | ratio 0,7 à 1,5 ou absent d'un type de site | ratio hors 0,7 à 1,5, ou aucun humain sur la carte du type de site |
| B2 | **Étage / porte / personnage cohérents** (étage 3,3 m ≈ 1,9 fois un adulte) | AoE IV (reproche « bâtiments trop bas ») | [MESURE] hauteur d'un étage / hauteur d'un passant sur la même capture | 1,7 à 2,2 | 1,4 à 2,6 | hors 1,4 à 2,6 ou aucun repère humain |
| B3 | **Véhicules et infrastructures à l'échelle** (voiture 4,5 m, camion 9,5 m, route de 2 voies ≈ 7 m) | Cities: Skylines | [MESURE] longueur voiture en px vs largeur de la chaussée | voiture = 0,6 à 0,7 de la chaussée | 0,45 à 0,85 | hors plage |
| B4 | **Remplissage de la parcelle** : le bâtiment occupe ≥ 60 % de son lot ; pas de petit objet sur un grand vide | Anno, SimCity | [ŒIL] emprise bâtie / emprise du lot ; [MESURE] voir G2 | ≥ 60 % | 40 à 59 % | < 40 % |

### C. Matériaux et textures

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| C1 ★ | **Microdétail de façade et de toit** : travées, menuiseries, corniches, équipements lisibles à zoom 1 | Anno | [MESURE] part de pixels à fort gradient (`pct_aretes`) ; [ŒIL] compter 5 types de détails par bâtiment | ≥ 15 % d'arêtes et ≥ 5 types de détails | 9 à 15 % ou 3-4 types | < 9 % ou < 3 types |
| C2 ★ | **Usure, patine et variation de matière** (salissures, joints, rouille, repiquage de couleur d'un bâtiment à l'autre) | Anno | [ŒIL] deux bâtiments voisins identiques diffèrent-ils ? [MESURE] `pct_blocs_plats` du bâtiment seul | écart visible entre 2 voisins ET traces d'usage | variation de teinte seule | clones identiques, surfaces lisses |
| C3 | **Définition** : px source par px écran au zoom proche (1,4 x dpr 2) | tous | [MESURE] colonne « Déf. » de `AUDIT_ESTHETIQUE.md` ; [ŒIL] crop x3 d'un coin de toit et d'un conteneur | Déf. ≥ 1,0 | 0,6 à 1,0 | < 0,6 ou voxels/flou visibles |

### D. Lumière et ombres

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| D1 | **Ombres portées cohérentes** : bâtiments, arbres, véhicules, passants, tous dans la même direction (soleil haut-gauche) | SimCity, Anno, AoE IV | [ŒIL] pour 10 objets pris au hasard, ombre au sol visible, longueur ~ hauteur x 0,6, même azimut | ≥ 9 / 10 | 5 à 8 / 10 | ≤ 4 / 10 |
| D2 | **Occlusion de contact** : zone sombre douce au pied des murs, sous les auvents, sous les passants | SimCity, Anno | [MESURE] luminance moyenne des 6 px sous la base d'un mur vs 12 px plus loin ; [ŒIL] absence d'effet « autocollant » | pied plus sombre de ≥ 12 % | 5 à 11 % | < 5 % |
| D3 | **Plage dynamique** : vrais noirs et vraies lumières dans la même vue | SimCity, Civ VI | [MESURE] `plage_dynamique` = luminance p95 - p5 sur la zone carte | ≥ 0,80 | 0,60 à 0,80 | < 0,60 |
| D4 ★ | **Cycle jour/nuit et lumières émissives** : fenêtres, enseignes, phares qui s'allument selon l'heure ; heure dorée | Anno, SimCity (fenêtres qui s'allument) | [ŒIL] 2 captures à 12 h d'écart de jeu : l'ambiance diffère-t-elle ? [MESURE] recherche dans le code (`grep -c -i "nuit\|dayNight"`) | cycle complet + fenêtres animées | teinte globale seule | aucun |
| D5 ★ | **Lumière dorée : température de couleur** : lumière chaude, ombre froide (écart de teinte ≥ 10°) | Anno, SimCity, AoE IV | [ŒIL] comparer un mur au soleil et son flanc à l'ombre, [MESURE] teinte moyenne de chaque zone | écart ≥ 10° net, dominante chaude à l'ensemble | 5 à 10° | flancs simplement assombris |

### E. Profondeur et atmosphère

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| E1 | **Profondeur de champ / tilt-shift** : flou progressif en haut et en bas de l'écran, bande nette au centre, renforcé quand on zoome | SimCity 2013 | [ŒIL] comparer un crop 160 x 160 en haut, au centre et en bas : même netteté ? [MESURE] `nettete_haut_milieu_bas` (à lire avec l'oeil : le contenu fausse le ratio) ; [MESURE code] `grep -c "tilt\|blur("` du rendu carte | flou visible aux bords (rapport de netteté ≥ 1,8 entre centre et bord) | léger voile ou vignettage seul | netteté uniforme |
| E2 ★ | **Perspective atmosphérique** : brume légère, contraste et saturation qui baissent avec la distance ; vignettage doux | Anno, SimCity | [ŒIL] les bâtiments du fond sont-ils plus pâles/bleutés que ceux du premier plan ? [MESURE] saturation du tiers haut vs tiers bas | gradient net (≥ 15 % de saturation en moins au fond) | gradient léger (5 à 15 %) | aucun |
| E3 ★ | **Eau vivante** : reflets, vagues animées, écume, sillage des navires | Anno, Skylines | [ŒIL] capture à 2 instants : l'eau bouge ? reflète le ciel ? sillage ? | 3 sur 3 | 1 ou 2 sur 3 | aplat ou motif fixe |

### F. Vie et animation

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| F1 | **Densité de vie sur la carte** : piétons, véhicules, animaux en mouvement permanent | SimCity, Cities: Skylines | [MESURE] `--anim` : % de pixels qui changent en 0,5 s, caméra immobile (≥ 4 images) ; à fréquence d'image réelle (pas en headless) | ≥ 4 % | 1 à 4 % | < 1 % |
| F2 ★ | **Ouvriers en action sur les sites de production** (verbe en 3 mots) | Anno | [ŒIL] à zoom normal, chaque ferme/usine/port montre ≥ 1 humain actif ; règle F+4 du protocole | ≥ 1 par site, activité lisible | présents mais figés | aucun |
| F3 ★ | **Chaîne de production visible** : camions, tapis, grues, navires reliant les sites | Anno, Capitalism Lab (liens fournisseurs) | [ŒIL] suivre un produit du champ à l'étal : combien de maillons voit-on circuler ? | ≥ 3 maillons animés | 1 à 2 | 0 |
| F4 ★ | **Animations d'ambiance** (fumée, vapeur, étincelles, bouilloires, drapeaux, eau, poussière) avec aléa de phase | Anno, SimCity (pompes) | [ŒIL] 10 bâtiments de production : combien ont une animation propre ? | ≥ 70 % et phases décalées | 30 à 69 % | < 30 % |
| F5 | **Chantiers et extension visibles** : la ville se construit sous les yeux (grues, échafaudages, terrassement) | SimCity, Anno, Skylines (demande explicite de Rémy) | [MESURE] nombre de bâtiments en état « chantier » / 100 bâtiments à l'écran (comptage sur `S.grid`) | ≥ 3 % | 1 à 3 % | < 1 % |

### G. Densité de détails

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| G1 ★ | **Détails de vie et micro-récits** : terrasses, enseignes, mobilier, voitures garées, linge, poubelles, marquages, objets qui racontent qui habite là | Anno, Cities: Skylines | [ŒIL] compter les types d'objets non fonctionnels dans un carré de 4 x 4 cases | ≥ 8 types | 4 à 7 | ≤ 3 |
| G2 | **Pas de zones vides** : lots, parkings, dalles sans activité | AoE IV (reproche inverse « carte encombrée » : viser l'équilibre) | [MESURE] `pct_blocs_plats` (blocs de 16 px d'écart-type < 0,03) sur la zone carte | ≤ 12 % | 13 à 25 % | > 25 % |
| G3 ★ | **Végétation et sol variés** (essences, transitions herbe/terre/sable, chemins) | Anno, Skylines | [ŒIL] compter les essences et textures de sol sur un écran | ≥ 4 essences et 3 sols avec transitions | 2-3 essences, 2 sols | 1 essence ou aplat |

### H. Cohérence de style

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| H1 | **Un seul niveau de rendu** : pas de repli vectoriel, d'atlas basse définition ni de photo posée à côté d'une icône | Civ VI, Anno | [MESURE] `AUDIT_ESTHETIQUE.md` : nombre de « repli vectoriel » ; [ŒIL] 3 éléments voisins sont-ils du même monde ? | 0 repli, 1 seul langage graphique | ≤ 3 replis | > 3 replis ou styles mélangés |
| H2 ★ | **Cohérence extérieur / intérieur** : même bâtiment, même équipement, même échelle (règle F+10) | Anno | [ŒIL] superposer les 2 vues : mêmes volumes, nombre de travées, couleurs | identiques | différences mineures | autre bâtiment |

### I. Interface

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| I1 | **Lisibilité du texte** : taille ≥ 11 px, contraste WCAG ≥ 4,5:1 pour le texte courant | Capitalism Lab, Civ VI | [MESURE] contraste (couleur texte vs fond) sur 5 libellés pris au hasard | ≥ 4,5:1 partout, ≥ 12 px | 3:1 à 4,5:1 | < 3:1 ou < 10 px |
| I2 | **Densité d'information utile à la décision** : comparaison Local / Moyenne, parts de marché, tendances, goulots | Capitalism Lab | [ŒIL] pour une décision de prix : trouve-t-on prix du marché, ta marge, la tendance, en 1 écran ? | 3 sur 3 | 2 sur 3 | 1 ou 0 |
| I3 | **La carte reste visible** : une fenêtre ne couvre pas la scène | Capitalism Lab (« la carte reste libre »), Civ VI | [MESURE] surface de la fenêtre / surface de l'écran | ≤ 30 % | 31 à 55 % | > 55 % |
| I4 | **Iconographie cohérente** : un seul style, ≥ 24 px, couleur par famille | Civ VI | [ŒIL] 10 icônes du rail et de la barre d'outils : même épaisseur de trait, même grille | 10 sur 10 | 7 à 9 | ≤ 6 |

### J. Couleur et palette

| ID | Critère | Réf. | Test d'audit | A | B | C |
|---|---|---|---|---|---|---|
| J1 | **Saturation maîtrisée mais vivante** : ni grisaille, ni primaires | SimCity (sursaturation douce), Civ VI, Anno | [MESURE] sur la zone carte, hors pixels sombres (v < 0,25) : `pct_neutres` (S < 0,08) et `pct_sature_gt06` (S > 0,6) | neutres ≤ 45 % ET S > 0,6 ≤ 15 % | neutres ≤ 60 % ET S > 0,6 ≤ 25 % | au-delà |
| J2 ★ | **Harmonie de palette** : ≤ 6 familles de teinte dominantes, un accent par zone, pas d'arc-en-ciel ; palette partagée carte / intérieur / interface | Anno, Civ VI | [ŒIL] + [MESURE] familles de teinte (30°) à > 5 % des pixels colorés ; règle F+8 `d_palette` | ≤ 5 familles, une palette partagée | 6 familles | ≥ 7 familles ou deux palettes qui se battent |

### K. Plausibilité architecturale : critère BLOQUANT (hors note pondérée)

Origine : retour de Rémy sur `eq_banque_a` et `eq_rd_a` (« cite-moi un pays qui aurait cette architecture, ça n'existe pas »). Un sprite qui viole l'une des règles ci-dessous est **refusé quelle que soit sa note** : il ne compte ni dans la note globale ni comme « acceptable » ; il repart en `a_faire` (gabarit corrigé si la cause est dans le gabarit Blender, prompt renforcé sinon). Même règle côté prompts : `tools/factory_ai/flux_tout/style_ville.py` (`PLAUSIBILITE_ARCHI` + `EXTRA_BAT`).

**Ancrage unique : ville d'Europe de l'Ouest (France / Belgique / Allemagne).** Ancien = pierre, brique ou enduit ; moderne = boîtes sobres de verre et de béton. Aucune architecture qu'on ne peut rattacher à un pays réel.

| ID | Critère bloquant | Test d'audit | Refus si |
|---|---|---|---|
| K1 | **Pas de portique antique collé en façade** : ni colonnes, ni fronton triangulaire, ni péristyle. Une banque = façade de pierre sobre ; l'entrée = encadrement simple ou porche en retrait, **2 pilastres carrés au plus**. | [ŒIL] regarder l'entrée et le sommet de la façade ; [GABARIT] `grep portique( ` dans `batiments_aaa_paquet/src` doit renvoyer 0 appel sur un bâtiment d'Europe occidentale | colonne, fronton ou auvent sur colonnes |
| K2 | **Aucune couleur de toit fantaisie** : pas de capot, dôme ou cube menthe, turquoise, vert-de-gris, rose. Toits = membrane grise, ardoise, zinc, tuile. | [MESURE] `toit_hors_palette` (QC, `controle_geometrie.py`) ; [ŒIL] | toit ou édicule d'une teinte hors palette de toits |
| K3 | **Aucun équipement de toit isolé ou « perché »** : pas de panneau solaire incliné seul au milieu, pas de cuves empilées en bord de toit, pas de cube posé sans fonction. Équipement de toit = machinerie basse **cachée derrière l'acrotère**, climatisations discrètes, antennes fines ; **ou** panneaux solaires en **champ régulier** couvrant une part réelle du toit, posés à plat ou sur supports bas (modèle : `bur4_a`). | [ŒIL] (un objet isolé DANS la silhouette n'est pas mesurable de façon fiable ; seuls `hors_pct` et `hauteur_pct` du QC attrapent ce qui dépasse du gabarit) | objet seul, empilé ou haut sur un toit |
| K3b | **Aucun objet de toit en lévitation** : climatiseur, édicule, panneau solaire, antenne, gaine, mât, tout objet de toit a sa face basse **exactement sur la membrane** (ou sur un plot / une longrine visible qui touche la membrane) et reste **à l'intérieur de l'acrotère avec ≥ 0,4 m de marge**. Climatiseurs sur plots bas reliés par une gaine courte à l'édicule ; panneaux sur longrines visibles, en rangées régulières alignées sur les murs, écart constant ; édicule avec porte et grille. **Ombre décollée de l'objet (décalée sur la membrane, caisson sans ombre sous lui) = flottement.** | [GABARIT, automatique] `controle_toit()` dans `blender_bat_lib.py` : |z_bas − z_toit| ≤ 0,02 m et emprise dans la zone utile, pour chaque objet déclaré par `poser`, `clim_toit`, `pv_champ`, `edicule_toit`, `gaine_toit`, `mat_toit` ; le rendu du gabarit ÉCHOUE sinon (rapport JSON par id). [ŒIL] zoom sur chaque toit : ombre collée à l'objet, pas de vide sous les panneaux hors supports visibles. | objet de toit qui flotte, dépasse l'acrotère, ou dont l'ombre est décalée |
| K4 | **Aucun élément sans fonction lisible** : tout volume ajouté doit se comprendre (entrée, ascenseur, ventilation, panneau solaire, enseigne vierge). | [ŒIL] pour chaque élément ajouté par FLUX et absent du gabarit : à quoi sert-il ? | élément inexplicable |

À vérifier en audit visuel à chaque lot (le QC automatique ne voit pas tout) : colonnes et frontons (K1), objets perchés (K3), lévitation et ombre décollée (K3b, mesurée seulement sur le gabarit, pas sur la sortie FLUX), fonction des éléments (K4). Cause d'origine de K3b : les recettes posaient les objets à la hauteur du sommet de l'acrotère ou de l'édicule (`m['_top']`) au lieu de la membrane (`m['_zc']`).

## 3. Comment passer la grille

1. Capturer (voir `tools/factory_ai/ecart_aaa/capture_12.js`) ; une capture par contexte (ville, usine, ferme, port, intérieur, interface), à deux zooms.
2. `python3 -I tools/factory_ai/metriques_aaa.py capture.png --carte` pour les critères [MESURE] ; `--anim a.png b.png c.png d.png` pour F1.
3. Noter chaque critère A / B / C (3 / 2 / 1), en gardant **la valeur mesurée** ; un critère [ŒIL] se justifie par une phrase et un crop.
4. **Critères K (plausibilité architecturale) : bloquants.** Un seul K violé = sprite refusé, quelle que soit la note. **Note globale pondérée** : moyenne des notes, les 14 critères ★ (Anno) comptant double. Rapportée sur 3. **« Niveau AAA »** : note pondérée ≥ 2,6, aucun C sur A à F ; **« acceptable »** : ≥ 2,0 et au plus 5 C ; en dessous : insuffisant.

## 4. Cap Anno : 8 principes applicables à nos sprites Blender

Ce sont des **cibles de production** (ce qu'on demande au rendu Blender), pas des faits mesurés sur Anno. Chaque principe renvoie aux critères ★ qu'il fait passer de C à A. Valeurs en échelle du jeu : 1 case = 10 m, 8,09 px par mètre de hauteur à zoom 1, dalle de 396 px par case dans la source.

1. **Échelle des détails : une unité de détail tous les 0,5 à 1 m.** Chaque façade de bâtiment industriel ou agricole montre au moins 5 types d'éléments à échelle réelle (fenêtres de 1,2 m, portes de 2,2 m, gouttières, tuyaux, escaliers, échelles de service, coffrets, lanternes) et au moins 12 éléments distincts par case de 10 m. À zoom 1, le plus petit détail utile reste lisible à 3 px minimum (≈ 0,4 m) ; en dessous, il est supprimé. *(C1, G1)*
2. **Humains : 1,75 m = 14 px de hauteur à zoom 1 (25 px à zoom 1,4), 1 à 3 par case de site de production, jamais d'activité figée.** Chaque ferme, usine et quai porte ≥ 3 ouvriers à poses différentes (porter, pousser, regarder un écran, conduire, charger), avec une ombre de contact. Le ratio ouvrier / étage reste 1 / 1,9. Acteurs rendus en 8 directions, comme `humains_acteurs.py`. *(B1, F2)*
3. **Matériaux : 3 matières par bâtiment au minimum, chacune avec sa texture propre** (brique + tôle + bois ; béton + verre + zinc), joints et motifs visibles à zoom 1, pas de rendu « plastique ». Une carte de rugosité variable : tuiles patinées et neuves côte à côte. *(C1, C2, A1)*
4. **Éclairage : soleil doré bas, haut-gauche, élévation 35 à 40° et ciel froid.** Source chaude (≈ 4 500 K) sur les faces éclairées, ciel diffus bleuté (≈ 7 500 K) sur les faces à l'ombre, écart de teinte lit / ombre ≥ 10°. Rendre aussi un **calque d'émission** (fenêtres, lanternes, hauts fourneaux) séparé, pour le cycle jour/nuit du jeu. *(D4, D5, J2)*
5. **Ombres : calque séparé, long, doux, de même azimut pour tous les objets.** Longueur d'ombre ≈ 0,6 x la hauteur, bord adouci selon la distance, plus occlusion ambiante de 12 % au pied des murs. Les ombres sont livrées dans un PNG à part (le dossier `assets/factory_hd/ombres/` existe déjà), pour qu'on puisse les allonger ou les raccourcir selon l'heure du jeu. *(D1, D2, D4)*
6. **Patine : chaque bâtiment est « habité ».** Au moins trois traces d'usage par bâtiment : coulures sous les gouttières, taches d'huile au sol, mousse, rouille aux joints, caisses empilées, traces de roues dans la terre, poussière sur l'aire de chargement. Deux exemplaires du même bâtiment diffèrent par ≥ 1 trace et une teinte (cf. aléa d'animation d'Anno). *(C2, G1, F4)*
7. **Chaîne de production en 3 maillons visibles par site** : une aire d'entrée (camion, tapis, quai de réception), le cœur (machines, silos, cuves), une aire de sortie (palettes, conteneurs, véhicules chargés), reliés par un tracé au sol lisible (chemin, voie, tapis). Chaque site offre 2 points d'animation (fumée, vapeur, grue, chariot) avec phases décalées. *(F3, F4, H2)*
8. **Eau, profondeur et palette harmonisées : « magnifique » vient de l'ensemble.** Eau avec reflet du ciel et des bâtiments, écume au quai, sillage des navires, mouvement lent ; brume et saturation qui baissent avec la distance ; une palette partagée par famille de sites (dominante + un accent, ≤ 5 familles de teinte par vue) : ne pas faire d'une ferme un vert saturé à 24 % de pixels vifs et d'une ville une grisaille à 57 % de pixels neutres. *(E2, E3, J2)*

Ordre de mise en oeuvre conseillé pour ces 8 principes : voir « voies de correction » dans `ECART_REFERENCES_AAA.md` (certains se règlent par du code ou du post-traitement, pas par Blender).

## 5. Pourquoi ces critères (et pas d'autres)

Poids : **Anno** pèse le plus (14 critères ★ comptés double) parce que c'est la référence principale de Rémy. **SimCity** est représenté par E1, E2, D1 à D4, F1, F4, F5 ; **Civilization** par A1 à A3, I4, J1, J2 ; **Capitalism Lab** par I1 à I3 et F3 (liens fournisseurs lisibles). Age of Empires IV et Cities: Skylines complètent l'échelle (B2, B3), la densité (G1, G2) et le rapport carte/fenêtre.

## 6. Limites connues de la grille

- Les seuils ne sont **pas calés sur des captures des 4 jeux** : ils sont plausibles et utiles pour classer (A/B/C) mais pas une vérité. Premier travail de calibration : 12 captures des références par Rémy ou son poste, passées dans `metriques_aaa.py`.
- La mesure d'animation (F1) exige une vraie fréquence d'image : le headless de ce poste tourne à ~4,5 images par seconde (mesuré), il sous-estime. À refaire sur le Mac (hors headless).
- D2 et D5 restent de l'[ŒIL] pour l'instant ; un outil de mesure du pied de mur est à écrire (crop automatique depuis l'ancre du sprite).
- Une capture du début de partie (jour 7) ne montre ni la croissance (F5 mesuré sur 2 vues seulement) ni la météo.

## 7. Sources (lues le 24/12/2026, principes seulement, aucune image copiée)

- Anno 1800 : [Ubisoft News, « Create the unknown »](https://news.ubisoft.com/en-us/article/355243/Create-The-Unknown-How-Anno-1800-Put-A-Creative-Spin-on-the-Industrial-Revolution) ; [Anno Union, devblogs](https://www.anno-union.com/category/devblog-en/page/12/).
- SimCity 2013, tilt-shift : [PC Gamer, E3 trailer et captures](https://www.pcgamer.com/simcity-e3-trailer-and-screens-show-off-the-glassbox-engines-tilt-shifted-world-a-purple-monster) ; [Beyond Sims, « The New SimCity Through A Tilt Shift Lens »](https://beyondsims.com/2012/06/the-new-simcity-through-a-tilt-shift-lens/) ; [GamesBeat, Kip Katsarelis](https://gamesbeat.com/kip-katsarelis-simcity-designer/) ; [PCGamesN, ambiance vue par le directeur artistique](https://www.pcgamesn.com/article/ambience-simcity-captured-its-art-director) ; [Destructoid, « Getting around the new SimCity »](https://www.destructoid.com/e3-getting-around-the-new-simcity/).
- Civilization VI : [Game Developer, « Making Civilization VI both playable and beautiful »](https://gamedeveloper.com/art/making-i-civilization-vi-i-both-playable-and-beautiful) (silhouettes, forme avant détail, lisibilité à distance) ; [Twinfinite, devs sur le style](https://twinfinite.net/2016/07/civilization-vi-devs-explain-the-games-art-style/) ; [CivFanatics, fil sur le style](https://forums.civfanatics.com/threads/civ-6s-art-style-do-you-like-it.665096/page-3).
- Capitalism Lab : [capitalismlab.com](https://www.capitalismlab.com/) et `CAPLAB_SITE_CRAWL.md` (captures de Rémy).
- Age of Empires IV (reproches de lisibilité, échelle) : [forums officiels](https://forums.ageofempires.com/t/the-curious-case-of-aoe-4-graphics-lots-of-screenshots/211488?page=3) et [fil sur les proportions](https://forums.ageofempires.com/t/proportions-how-to-solve-the-problem-again-images/243908?page=3) ; Cities: Skylines : [Epic Games Store, « skyscraper high bar »](https://store.epicgames.com/news/cities-skylines-set-a-skyscraper-high-bar-for-city-building-sims). Ces deux jeux : surtout des avis de joueurs, pas de documentation d'artistes.
