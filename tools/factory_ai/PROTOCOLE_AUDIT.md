# PROTOCOLE D'AUDIT D'IMAGE (obligatoire)

S'applique à TOUT agent qui produit une image (extérieur, intérieur, sprite, planche). Une image non auditée selon ce protocole n'est pas livrée, ni verrouillée, ni montrée à Rémy.
Règle de fond : **le producteur ne valide pas son propre travail seul.** Un second agent (vérificateur indépendant, sans avoir généré l'image, sans droit de la corriger) applique ce protocole et rend un registre de défauts. Le producteur corrige, le vérificateur re-contrôle.

Origine de la règle (14 déc.) : l'intérieur de la ferme de cochons a été livré « verrouillé » alors qu'il contenait des porcs-jambons, des porcs fusionnés et un ouvrier sans visage. Contrôles de l'époque = vue d'ensemble seulement.

## 1. Procédure (dans l'ordre, sans raccourci)

1. **Lancer l'outil** : `python3 tools/factory_ai/auditer_tuiles.py IMAGE.png --sortie assets/_apercus/audit/<nom>/`
   - défaut : tuiles de 512 px avec recouvrement de 25 %, agrandies ×2 (fichiers `_x2`) pour la lecture ; 5-10 s, CPU léger (pas de GPU, compatible avec une génération en cours).
   - grande image (≥ 2048 px) : `--tuile 1024 --grille 4x4` (5x5 au-delà de 4096 px ; l'outil avertit si le recouvrement < 10 %).
   - `--cible rose` (porcs, défaut), `brun` (vaches/bœufs), `aucune` (poulets, ou tout le reste).
2. **Lire CHAQUE tuile avec Read, une par une** (fichier `tuiles/tuile_Lx_Cy_x2.png`). Lire seulement la vue d'ensemble ou la planche de contrôle ne compte pas : les défauts de Rémy (jambons, fusions, visage) ne se voient pas à 25 %. Une tuile quasi vide (< 3 % opaque, signalée dans le rapport) peut être lue à 100 %, mais lue.
3. **Pour chaque défaut** : noter coordonnées dans l'image d'origine (= origine de la tuile + coordonnée/zoom), faire un crop agrandi ×4 à ×6 enregistré dans `assets/_apercus/audit/<nom>/defauts/`, et le regarder (Read) avant de le classer.
4. **Passer la checklist (§3) ET la section F+ (§7)** : chaque case cochée = vérifiée sur les tuiles, pas supposée. L'audit porte sur l'IMAGE ENTIÈRE, jamais seulement sur la zone modifiée ni sur les défauts de la version précédente (un audit de non-régression ne valide pas une image).
5. **Lire les détecteurs (§2)** et confirmer ou infirmer chaque alerte à l'œil sur son crop. Un détecteur muet ne prouve rien.
6. **Rendre le registre (§4)** et le verdict (§5). Une image avec ≥ 1 défaut critique ou ≥ 3 majeurs est REFUSÉE ; une règle F+ non passée (§7) = au moins un majeur, et LIVRABLE exige 8 règles F+ passées.
7. Après correction par le producteur : refaire les étapes 1 à 6 sur la nouvelle version (pas seulement sur la zone corrigée : une correction casse souvent ailleurs).

## 2. Ce qui est mesuré et ce qui est vu à l'œil (honnêteté)

Chaque ligne d'un rapport porte une étiquette :
- **[MESURE]** : chiffre calculé par le script, reproductible. Fiable pour ce qu'il mesure, rien de plus.
- **[HYPOTHESE]** : alerte automatique ; peut être un faux positif ; à confirmer sur le crop.
- **[OEIL]** : jugement après lecture de la tuile. C'est la source principale des défauts d'animaux, de personnes et de composition.

Détecteurs fournis (`auditer_tuiles.py`) et leurs limites réelles :

| Détecteur | Ce qu'il mesure | Limites connues (testées) |
|---|---|---|
| Doublons exacts | fenêtres 10×10 px identiques au bit près, même décalage (copie) ou en miroir | Retrouve un sprite collé 2 fois sans retouche (testé : copie et copie miroir détectées, plusieurs milliers de votes). Ne voit PAS un doublon redimensionné, recoloré ou avec ombre/alpha différents. Sort aussi des faux positifs légitimes : traits de route répétés, auges identiques. |
| Blobs « animal » (composantes connexes sur masque couleur) | aire, solidité (aire / enveloppe convexe), texture interne, taches sombres ; alerte FUSION (aire > 1,7× médiane), FORME CREUSE (solidité < 0,70), JAMBON (rose lisse) | Les barrières et rails qui cachent une partie d'un animal font baisser la solidité : faux positifs fréquents. Masque « rose » = peau claire seulement ; « brun » capte aussi les murs en bois (faux positifs). Ne détecte pas qu'une tête manque. |
| Zones molles | blocs 48 px à contraste mais variance de Laplacien < 12 % de la médiane | Sur l'intérieur cochons, les 8 blocs « mous » sont du béton et du pan de toit lissés : pas des animaux. Ne remplace pas la lecture. |
| Pente 2:1 | part de l'énergie de contours à ±26,57° (±3°) ; histogramme d'angles | Indicatif (les rails, cloisons et animaux ont d'autres angles). Pour la géométrie du bâtiment, mesurer la silhouette alpha (arêtes de la coupe : régression sur le bord haut/bas, ex. cochons int = 26,57° exact). |
| Bord alpha | part de pixels de bord à alpha partiel | Détecte un bord « escalier » (ratio < 0,25) ; ne juge pas un halo clair. |
| Tuiles | % de pixels opaques | Signale les tuiles vides. |

Ne PAS annoncer « vérifié » pour : tête/yeux/oreilles présents, anatomie correcte, humain lisible, usage des accessoires, surcharge. Ce sont toujours des [OEIL].

## 3. Checklist de défauts

**Animaux** (chaque animal, pas un échantillon)
- tête visible avec yeux, oreilles, museau/bec ; 4 pattes (2 pour une poule) lisibles ou cachées de façon plausible
- formes fusionnées : deux corps dont les contours se confondent ; un corps « pincé » ou deux fois trop long
- « jambon » : masse rose ou brune lisse sans tête ni pattes identifiables
- membres manquants ou en trop, tête en double, queue/oreille au mauvais endroit
- ombre portée présente, même direction que les voisins ; pieds posés au sol (pas de flottement)
- découpe : halo clair, bord en escalier, morceaux de fond, animal coupé par un bord ou une cloison
- doublons : même sprite répété à l'identique côte à côte (mesure + œil), mêmes poses en série
- animal dans un mur, derrière un objet qui le traverse (mât, rail passant dans la tête)

**Personnes**
- proportions (tête ≈ 1/7-1/8 de la taille), deux bras, deux jambes, deux mains, pieds visibles
- visage lisible (ou clairement de dos), vêtements lisibles, posture naturelle, activité plausible
- échelle : adulte ≈ 1,75 m, cohérent avec la porte et les animaux ; pas de membre « détaché » du corps

**Objets**
- chaque accessoire a un usage évident et plausible ; pas d'objet décoratif répété sans fonction (poteaux jaunes, crochets, haubans)
- aucun objet coupé par un bord, flottant, ou se terminant dans le vide
- textures finies, pas de flou local, pas de bouillie, pas de texte/logo illisible

**Composition**
- surcharge : le sujet principal se lit en 1 seconde ? Compter les éléments (animaux, rails, poteaux, accessoires) ; trop d'éléments qui se croisent = défaut
- vide inutile (grande dalle ou rampe lisse hors échelle), échelle incohérente entre bâtiment, animaux, personnes, véhicules
- profondeur : ordre d'affichage (rien devant ce qui devrait être derrière), occultations plausibles
- éléments irréalistes (poutres obliques traversant les enclos, rail se terminant en l'air)

**Géométrie**
- pente 2:1 : arêtes du sol et des murs à ±26,57° (mesurer la silhouette)
- sol plat, murs verticaux, emprise rectangulaire fermée (pas d'encoche, pas de plancher absent)
- lumière : une seule source, ombres dans le même sens, pas de zone plate décorrélée

## 4. Registre de défauts : format et gravité

| # | gravité | position image (x,y,x2,y2) | description | mesure / œil | origine | correction possible | crop |
|---|---|---|---|---|---|---|---|

Gravité :
- **critique** : visible à l'échelle du jeu, rend l'image refusable à lui seul (animal-jambon, fusion, humain illisible, sol absent, objet flottant, géométrie cassée) ; il faut régénérer ou remplacer l'élément
- **majeur** : visible sans zoom et dégrade nettement (surcharge locale, échelle fausse, objet sans usage, halo, coupure)
- **mineur** : visible seulement en zoom (bord pointillé, pose répétée, flou léger)

Origine à indiquer pour chaque défaut : **FLUX (peinture)** = généré dans la scène ; **sprite composé** = sprite isolé collé (défaut de découpe, d'échelle, d'ombre, de placement) ; **gabarit/géométrie** ; **détourage**. C'est elle qui dit comment corriger : un défaut de peinture se corrige en remplaçant l'élément par un sprite propre ou en désencombrant, pas en re-tirant toute la scène.

## 5. Verdict et circulation

- REFUSÉ si ≥ 1 critique ou ≥ 3 majeurs. ACCEPTÉ SOUS RÉSERVE si 1-2 majeurs listés. ACCEPTÉ si seulement des mineurs.
- Le vérificateur écrit le registre dans `assets/_apercus/audit/REGISTRE_DEFAUTS.md` (ou le sous-dossier de l'image) avec les crops ; il ne modifie pas l'image, ne relance pas de génération.
- Le producteur ne peut pas verrouiller (`ASSETS_VERROUILLES.md`) une image sans verdict ACCEPTÉ d'un vérificateur datant de la version courante.
- Les sprites isolés (bibliothèque) passent aussi le protocole AVANT d'être réutilisés : une tête en double dans un sprite (ex. `porcs/poses_u_3.png`) se retrouve dans 40 copies.

## 6. Modèle de rapport

`auditer_tuiles.py` écrit `rapport_modele.md` dans le dossier de sortie : détecteurs pré-remplis, une ligne par tuile (case « lue »), checklist à cocher, tableau de registre, verdict. Le rapport est rendu rempli : toute case « lue » vide = audit incomplet.

## 7. COHÉRENCE FONCTIONNELLE ET VIE (règles F+, ajoutées le 15 déc. sur retours de Rémy)

Origine : des images déclarées livrables passaient le contrôle d'anatomie et de découpe mais restaient « mortes » ou fausses : balles rondes sur le toit, ouvrier en lévitation au-dessus d'une clôture, vaches du manège groupées en haut et en bas sans griffes branchées, intérieur cochons sans nourriture ni humain, citerne à lait inox devant des silos d'aliment, calibreuse arc-en-ciel. Le §3 ne posait que des questions de FORME ; le §7 pose des questions de FONCTION. Règle de méthode : pour chaque élément, poser trois questions : **qu'est-ce qui le soutient ? à quoi sert-il ? que fait-il en ce moment ?**

Procédure : après la lecture des tuiles, faire un **inventaire** (tableau : élément, nb, position, soutien, fonction, action) des humains, véhicules, objets volumineux et animaux, puis passer F+1 à F+10. Chaque règle a une méthode à l'œil (obligatoire) et, quand elle existe, une aide automatique (ne remplace jamais la lecture, un détecteur muet ne prouve rien). Gravité par défaut : un humain/animal/objet en lévitation = **critique** ; toute autre règle F+ non passée = **majeur** ; l'écart de finition = mineur.

| Règle | Énoncé | Méthode à l'œil | Aide automatique (`auditer_tuiles.py`) |
|---|---|---|---|
| F+1 | Aucun objet posé sur un toit sans raison (balles, bois, véhicule, tas) | Suivre chaque toit du faîtage à l'égout avec une tuile à 100 % ; tout volume non technique (cheminée, lanterneau, antenne = ok) sur un toit est refusé. Se demander pour tout gros objet « sur quoi repose-t-il ? » et regarder ses ombres de contact | `d_objets_sur_toit` : gros objets chauds (paille, bois, 1 200 à 9 000 px) entourés de gris. [HYPOTHESE] : a retrouvé les balles sur le toit (bovins ext v4) ; faux positifs : tas sur gravier, gilets orange sur dalle |
| F+2 | Aucun humain ni animal en lévitation ; pieds sur un sol plan avec ombre, jamais dans/au-dessus d'une clôture, rail ou barrière | Pour CHAQUE humain : crop ×8 à ×10 des pieds + de la ligne de sol ; vérifier ombre de contact, aucune lisse ou rail qui passe entre les pieds et le sol, aucun pied plus haut que le sol voisin. Idem pour les pattes des animaux contre une lisse | Aucune fiable (la détection de pieds demande un modèle) : méthode à l'œil seulement |
| F+3 | Animaux répartis de façon plausible sur la surface utile : ni grappes en haut/bas ou sur les bords, ni confetti uniforme sans lien avec auges, abris, ombre | Relever à l'œil le centre de chaque animal d'une zone fonctionnelle ; regarder le plan : où sont les vides ? (manège : un animal par poste sur tout le pourtour, pas seulement N et S) | `--zone x0,y0,x1,y1 --points "x,y;x,y;..."` : secteurs angulaires, grille 3x3, alertes CONCENTRES haut+bas / GRAPPES / VIDES. [MESURE] sur les points relevés ; sans `--points`, masque couleur [HYPOTHESE] (bruyant). Testé : manège bovins int v5, 8 points = alerte CONCENTRES 100 % haut/bas |
| F+4 | Cohérence fonction/pose : salle de traite = gobelets branchés à CHAQUE vache ; humains en action (branchent, nettoient, portent en marchant, lisent un écran), jamais debout les bras ballants ou « posant » avec une caisse | Pour chaque animal/poste : l'équipement fonctionnel est-il relié (tuyau visible jusqu'au pis) ? Pour chaque humain : verbe d'action en 3 mots ; si on ne trouve pas le verbe = pose = défaut | Aucune : à l'œil, avec l'inventaire |
| F+5 | Élevage intérieur : nourriture visible dans les auges, humain qui nourrit ET humain qui nettoie (tuyau, raclette, brouette), contraste enclos propres/sales. Un intérieur uniformément propre, sans nourriture et sans activité est refusé | Ouvrir chaque auge en crop ×4 (contenu ? niveau ?) ; compter humains nourrissant / nettoyant ; comparer les enclos entre eux : doivent différer (litière, lisier, restes) | `d_monotonie` : variabilité du sol d'une cellule 48 px à l'autre [MESURE] ; alerte sol uniforme [HYPOTHESE] (valeurs de référence : cochons int 22, poulets int 29 : aucune des 6 images n'est sous le seuil, donc **détecteur muet sur ce défaut : la lecture à l'œil prime**) |
| F+6 | Véhicules à leur fonction : aliment = camion-silo pneumatique (cuve blanche/grise à trappes, tuyau souple) ; lait = citerne inox ; animaux = bétaillère au quai ; tracteur attelé à un outil | Lister chaque véhicule : fonction réelle de sa carrosserie ; vers quoi pointe son tuyau ; est-il au point de chargement ? | Aucune |
| F+7 | Densité réaliste : ~0,6 à 1 m² par porc charcutier, 6 à 9 poules/m² en intérieur, 1 vache par stalle | Comparer le nombre d'animaux à la surface de l'enclos (largeur d'un porc ≈ 0,6 m) | `d_blobs` donne le nombre de blobs ; le calcul de surface est à faire à l'œil |
| F+8 | Niveau AAA : détails de vie (traces de roues, boue, reflets, salissures, désordre contrôlé, usure), pas de scène stérile, symétrique ou à motifs répétés | Se demander « qu'est-ce qui prouve que quelqu'un vit ici ? » ; compter les détails de vie par tuile ; repérer les poses ou sprites répétés | `d_palette` : fenêtre glissante 256 px, alerte ARC-EN-CIEL si ≥ 5 familles de teinte saturées dans la même fenêtre [HYPOTHESE] (testé : poulets int v4 = 6 familles, alerte ; v5 = 3 ; les 6 images actuelles ne sortent pas) ; doublons exacts (`d_doublons`) pour les sprites clonés |
| F+9 | **Circulation** : chaque animal a un chemin crédible jusqu'aux zones où il doit aller. Laiterie (correction de Rémy, tour 5) : **PAS d'aire d'attente dessinée** (elle n'existe pas dans une vraie ferme) ; les allées arrière des rangées se PROLONGENT en corridor(s) qui débouchent directement sur l'entrée du carrousel (file naturelle de quelques vaches, UN ouvrier au portillon d'entrée, un second à la porte de tri de sortie) ; après la traite : couloir de retour → étable (auge, logettes) OU porte vers le paddock / pâturage ; salle de traite DANS LA CONTINUITÉ de la stabulation, pas à la perpendiculaire ; aucun équipement (auge, abreuvoir, barrière, balle) dans l'axe de marche d'un couloir. Exigence : chaque vache a un chemin crédible étable → carrousel → retour/pâturage. Aucun couloir visible = **majeur**. Aucune vache dos à un mur plein sans pouvoir sortir (elle sort en reculant dans une allée : arrière côté allée, tête côté cornadis/mur) ; aucune impasse ; sens de marche cohérent (têtes dans le sens du flux dans les couloirs). Porcs : couloirs entre enclos, portillons, quai de chargement. Poulets : portes/trappes (pop-holes) d'accès au parcours, rampe devant la trappe | Tracer des **flèches de flux** sur l'image (vert = chemin lisible, rouge = rupture, croix numérotées) et les garder dans les preuves (`flux_F9.jpg`). Pour chaque rangée d'animaux : « où est son arrière ? par où sort-elle ? ». Pour chaque zone fermée (parc, pré, enclos) : « où est la porte, la trappe, le portail ? ». Vérifier l'orientation des têtes des animaux en déplacement (dans le sens du flux). Un mur de façade caché par un toit n'est pas une excuse : si le chemin n'est pas démontrable sur l'image, c'est un défaut | Non automatisable fiablement (le détecteur ne sait pas ce qu'est un couloir) : checklist obligatoire + flèches à l'œil. [MESURE] possible : largeur d'un couloir en mètres via `--echelle` (couloir de circulation de vaches ≥ 3,0 m libres ; goulot d'entrée du carrousel ≥ 1,2 m ; une auge, un abreuvoir ou une barrière qui réduit un couloir sous 3,0 m, ou qui ferme le débouché d'une allée = rupture). **Audit d'un PLAN (avant toute image)** : le vérificateur de flux du producteur n'est pas probant tant qu'on n'a pas refait le test avec logettes FERMÉES (une vache ne traverse pas une rangée de logettes), 4-connexité (pas de passage en diagonale entre deux obstacles) et érosion ≥ 0,3 m ; chaque logette doit rejoindre le carrousel ET revenir sans emprunter une allée d'alimentation. Une aire libre (plus grand disque inscrit > 4 m, ou surface > 20 m² hors couloirs de 3,2 m) qui reçoit les allées est une aire d'attente déguisée (compter ≈ 2 m² par vache) ; deux couloirs de 3,2 m qui se rejoignent en goulot sont un corridor, pas une aire |
| F+10 | **Proportions intérieur/extérieur** : le même bâtiment a la même échelle dedans et dehors. Mesurer en mètres (vache ≈ 2,4 × 1,45 m, humain 1,75 m, cabine camion ≈ 2,5 m, camion ≈ 9,5 m, voiture 4,5 m, porc ≈ 1,5 m, poule ≈ 0,4 m ; bâtiment de grande ferme laitière 30-40 m de large, porcherie/poulailler 12-16 m) : longueur et largeur du bâtiment sur l'image extérieure ET sur l'image intérieure, nombre de rangées/travées/équipements dedans vs dehors. Tout intérieur qui paraît plus petit que l'extérieur (moins de rangées, moins de travées, plus étroit), ou toute proportion animal/humain/véhicule hors de 0,7 à 1,4 × la valeur réelle, est un **majeur** | Relever à l'œil, en pixels, 3 références par image (humain, véhicule, animal) et les dimensions du bâtiment ; calculer l'échelle commune `u` (px par mètre le long d'un axe iso ; dx = 0,894·u·L pour une longueur, hauteur = u·H) et la taille « en mètres » de chaque objet ; largeur de bâtiment = 2 × (écart faîtage-égout − u·hauteur de toit) / (0,894·u), ou écart pied de mur/bord du sol / (0,894·u) à l'intérieur. Comparer ext et int | `--echelle "humain=19,camion_longueur=90,vache_longueur=22,bat_long_dx=271,bat_ecart=95"` : `d_proportions` calcule u, la taille déduite en mètres, les alertes (> 1,4× ou < 0,7×) et le batiment (longueur/largeur) [MESURE approchée ± 25 %, relevés à l'œil] |


Interdits de langage dans un rapport : « conforme à la v3 », « corrigé comme annoncé », « admis par le producteur » comme argument de livrabilité. Un défaut admis par le producteur reste un défaut ; seule la règle décide.

Verdict : LIVRABLE seulement si F+1 à F+10 sont toutes passées ET le §3 est propre ET le registre ne contient ni critique ni majeur. Le rapport doit contenir l'inventaire (humains, véhicules, gros objets, animaux par zone) et, pour chaque défaut : crop, règle, gravité, et « pourquoi les audits précédents l'ont raté » tant qu'il s'agit d'une première détection (le registre sert à améliorer le contrôleur).


## 8. NIVEAU AAA (ajouté le 24 déc. : les références de Rémy, Anno en tête, converties en critères)

Origine : les §3 et §7 jugent la FORME et la FONCTION d'une image ; aucun n'a jamais mesuré l'écart avec les 4 références de Rémy (Anno 1800/2205 d'abord, puis SimCity 2013, Civilization, Capitalism Lab). Résultat : des images « propres » qui ne font pas « jeu AAA ». Grille complète, seuils et sources : `wall-street-empire/docs/GRILLE_VISUELLE_AAA.md` (34 critères, ★ = poids Anno, comptés double). État du jeu mesuré : `wall-street-empire/docs/ECART_REFERENCES_AAA.md` (note 1,71 / 3).

**Quand l'appliquer** : toute livraison de sprite de bâtiment, de scène intérieure ou de décor, EN PLUS des §3 et §7, et toute capture « du jeu » montrée à Rémy. Un sprite isolé se juge d'abord sur les critères de son groupe (ci-dessous), puis dans une capture du jeu au zoom 1 à côté de ses voisins. Le verdict AAA est un second verdict : un sprite peut être LIVRABLE (§5, §7) et rester « acceptable » au sens AAA ; on dit les deux.

**Procédure** : capture réelle 1280 x 800 (pas le PNG isolé seul) → `python3 -I tools/factory_ai/metriques_aaa.py capture.png --carte` (et `--anim a b c d` pour la vie) → noter chaque ligne A / B / C avec la valeur lue. Étiquettes comme au §2 : [MESURE], [OEIL], [CIBLE A CALIBRER] (tous les seuils le sont encore).

**Checklist courte (cocher chaque ligne, avec la valeur ou le crop ; un C sur une ligne ★ compte comme un majeur)**

Silhouette et échelle
- [ ] A1 silhouette seule (aplat noir, 128 px) identifiable ; aucun autre type du jeu ne partage ce sprite
- [ ] B1 ★ humains à 1,75 m = 14 px à zoom 1 (25 px à 1,4), présents sur le site ; B2 étage ≈ 1,9 x un adulte ; B4 bâtiment ≥ 60 % de son lot

Matière, détail et patine
- [ ] C1 ★ ≥ 5 types de détails par façade (fenêtres, portes, gouttières, équipements) ; C3 définition ≥ 0,6 px source par px écran au zoom 1,4
- [ ] C2 ★ ≥ 3 traces d'usage (coulures, huile, rouille, mousse, traces de roues) ; deux exemplaires voisins diffèrent
- [ ] G1 ★ objets de « micro-récit » autour du site (≥ 4 types sur 4 x 4 cases) ; G2 blocs plats ≤ 25 % ; G3 ★ ≥ 2 essences et 2 sols

Lumière et ombres
- [ ] D1 ombre portée présente pour chaque objet, même azimut (soleil haut-gauche) ; D2 ombre de contact au pied des murs
- [ ] D5 ★ lumière chaude sur les faces éclairées, ombre froide (écart de teinte ≥ 10°) ; D4 ★ calque d'émission livré (fenêtres, lanternes) pour la nuit
- [ ] D3 plage dynamique de la capture (p95 - p5) ≥ 0,60, vise 0,80

Profondeur et couleur
- [ ] E1 / E2 ★ la capture complète a un flou de bord ou un voile de distance (sinon c'est un défaut de rendu du jeu, pas du sprite : le noter dans le registre, origine « rendu »)
- [ ] E3 ★ si de l'eau est visible : reflet, mouvement, écume ou sillage
- [ ] J1 pixels gris neutres ≤ 60 % et pixels très saturés (S > 0,6) ≤ 25 % ; J2 ★ ≤ 6 familles de teinte, même palette que l'extérieur / l'intérieur du même bâtiment

Vie et cohérence
- [ ] F2 ★ ≥ 1 ouvrier actif par site (verbe en 3 mots, règle F+4) ; F3 ★ 3 maillons de chaîne visibles (entrée, coeur, sortie) ; F4 ★ ≥ 2 points d'animation avec phases décalées (fumée, grue, vapeur)
- [ ] F5 un état « chantier » existe pour ce bâtiment (phase de construction visible)
- [ ] H1 aucun repli vectoriel ni photo posée à côté d'un rendu ; H2 ★ intérieur et extérieur = même bâtiment (règle F+10)

Interface (pour toute capture d'écran de fenêtre)
- [ ] I1 texte ≥ 11 px, contraste ≥ 4,5:1 ; I3 la fenêtre couvre ≤ 55 % de l'écran (vise 30 %) ; I2 la décision tient sur un écran (prix marché, marge, tendance)

**Verdict AAA** (à rendre en plus du §5) : note pondérée (A=3, B=2, C=1 ; ★ comptés double) ≥ 2,6 et aucun C sur les groupes A à F = **AAA** ; ≥ 2,0 et au plus 5 C = **acceptable** ; sinon **insuffisant**. Un défaut AAA n'empêche pas la livraison d'un sprite correct, mais il s'inscrit au registre avec la mention « écart AAA », sa voie de correction (Blender / code / réglage) et sa capture annotée (`annoter.py`, `tools/factory_ai/ecart_aaa/`).

Limites à rappeler dans le rapport : seuils non calibrés sur les 4 jeux ; mesure d'animation fausse en headless (~4,5 images/s) ; D2, D5, F2 à F4, G1, G3 sont des [OEIL].


## 9. BÂTIMENTS NON AGRICOLES (ajouté le 24 déc. : « la même intelligence de détail » que la laiterie, pour industrie, énergie, extraction, commerce, bureaux, habitat, médias, BTP, logistique, port)

Origine : Rémy a validé la méthode de la laiterie (circulation des vaches, échelle identique dedans/dehors, humains qui ont chacun une tâche, aucune lévitation, portes visibles, densités réalistes, propre/sale, équipements corrects, recherche préalable) et demande la même exigence pour TOUS les bâtiments. Les règles F+1 à F+10 du § 7 sont écrites pour des animaux ; ce § 9 les reformule pour une usine, un magasin, une tour, une centrale, une mine, un port, et ajoute 4 règles (F+11 à F+14) propres au monde industriel et tertiaire. Méthode de production correspondante : `tools/factory_ai/METHODE_BATIMENT_INTELLIGENT.md`. Un brief par famille avec les critères de recette chiffrés : `tools/factory_ai/briefs_familles/`.

**Quand l'appliquer** : toute image de bâtiment non agricole (extérieur, coupe intérieure, état chantier, sprite d'équipement posé dans une scène), EN PLUS des § 3 (forme), § 7 (F+1 à F+10 lues avec le tableau 9.3) et § 8 (AAA). Verdict : **LIVRABLE seulement si F+1 à F+14 sont passées, le § 3 propre, le registre sans critique ni majeur**. L'audit de PLAN (9.9) est une porte distincte, avant toute image.

### 9.1 Inventaire (étendu à l'industrie et au tertiaire)
Après lecture de toutes les tuiles, dresser le tableau suivant, une ligne par type d'objet ou groupe homogène :

| Élément (type) | Nb | Position (px et m) | Soutien (sur quoi il repose) | Fonction (à quoi il sert) | Action en cours (verbe en 3 mots) | D'où il vient -> où il va | Vu dehors / dedans |
|---|---|---|---|---|---|---|---|

Groupes à recenser dans tous les cas : **humains** (métier, tenue, EPI, poste, outil), **véhicules et engins** (type, nb de cabines, point de chargement), **équipements fixes** (machines, convoyeurs, cuves, silos, grues, caisses, gondoles, postes de travail), **stocks et matières** (palettes, tas, bacs, rayons, conteneurs ; niveau de remplissage), **voies et accès** (portes, portails, quais, rampes, couloirs, parkings). Un élément sans réponse aux quatre colonnes soutien/fonction/action/trajet est un défaut F+4 ou F+9.

### 9.2 Checklist généralisée (cocher chaque ligne avec la valeur ou le crop)
Les cinq flux (une ligne par flux ; non applicable = écrire pourquoi) :
- [ ] **Flux de matière** : entrée(s) identifiée(s) sur l'image extérieure ET intérieure ; chaque étape a un moyen visible (convoyeur, chariot, tuyau, camion, grue, à pied) ; sortie(s) identifiée(s) ; aucun produit fini qui ne sort nulle part, aucune matière qui apparaît sans origine ; ordre entrée -> transformation -> stockage -> expédition respecté. Flèches tracées sur l'image (`flux_F9.jpg`).
- [ ] **Entrée / sortie** : chaque porte, portail, quai, rampe, barrière du plan est visible sur une face non cachée (face +u ou +v, jamais le mur arrière ni sous un toit) ; chaque porte a un chemin qui y mène et un gabarit compatible avec ce qui y passe.
- [ ] **Circulation des personnes** : parking ou arrivée -> accueil / sas / vestiaire -> poste -> pause -> sortie ; couloirs ≥ largeur utile (1,2 m piéton, 3 m chariot, [À VÉRIFIER] à E1 de la famille) ; passages piétons marqués là où piétons et engins se croisent ; aucune impasse ; clients : file -> caisse -> sortie.
- [ ] **Circulation des véhicules** : route -> portail -> aire de manœuvre -> point de chargement -> sortie ; aucun véhicule dans un lieu où il ne peut pas aller ; rayon de braquage plausible ; une cabine par camion ; sens de circulation cohérent (têtes de véhicules dans le sens du flux).
- [ ] **Utilités** : énergie (transformateur, armoire, ligne), eau, carburant, air comprimé, évacuation (cheminée, caniveau, déchets) : reliées à ce qu'elles servent ; rien ne branche sur rien.
Et :
- [ ] **Échelle** : 3 références par image (humain 1,75 m, véhicule, élément du bâtiment : porte 2,1 m, étage 3,3 m, palette 1,2 m, conteneur 6,06 / 12,19 m) -> `--echelle` ; chaque objet 0,7 à 1,4 x sa taille réelle ; extérieur et intérieur à la même échelle et aux mêmes dimensions (+/- 25 %).
- [ ] **Tâches** : chaque humain a un verbe, un poste, un outil, une tenue conforme (EPI selon la zone) et se tient sur un sol praticable ; ≥ 1 humain actif par site (AAA F2) ; au moins deux métiers différents sur un site de production.
- [ ] **États** : ≥ 1 contraste propre/sale ET plein/vide par zone ; deux postes ou deux rayons identiques ne sont pas dans le même état ; ≥ 3 traces d'usage ; deux exemplaires voisins du même bâtiment diffèrent.
- [ ] **Accès** : chaque zone fermée a une porte (voir 9.4 F+14).
- [ ] **Densité** : comparer à la recherche de la famille (nb ouvriers par m², caisses par m², places de parking par m², conteneurs empilés...).
- [ ] **Cohérence avec le jeu** : ce qui est montré correspond à la recette (`rec.in` / `rec.out`), à la capacité (`cap`, `slots`, `berths`, `cales`) et à l'emprise du type.

### 9.3 F+1 à F+10 relues pour un bâtiment non agricole
Mêmes méthodes à l'œil et mêmes aides automatiques que le § 7 ; seule la formulation change.

| Règle | Énoncé non agricole | Exemples de défauts (gravité par défaut) |
|---|---|---|
| F+1 | aucun stock, véhicule, bac, conteneur ou tas sur un toit (seuls : cheminée, lanterneau, groupe froid, antenne, panneau photovoltaïque, paratonnerre, escalier d'accès) | palettes sur un entrepôt, conteneur sur un hangar, voiture sur un parking-toit sans rampe (majeur) |
| F+2 | aucun humain, véhicule, engin, produit en lévitation ; pieds ou roues sur un sol plan avec ombre de contact ; jamais sur une barrière, un linteau, un portique, un convoyeur, un câble | ouvrier debout sur une rambarde, camion à cheval sur un trottoir, caisse flottant au-dessus d'une palette, grue sans charge portée par le vide (**critique**) |
| F+3 | répartition plausible des personnes, véhicules et stocks par poste, voie et rayon ; pas de grappes sur les bords | tous les clients à une caisse, 8 camions sans quai, personnel aligné sur une ligne (majeur) |
| F+4 | fonction / pose : machine branchée, poste tenu, caisse servie, convoyeur relié ; humains en action avec un verbe en 3 mots | machine sans matière en entrée, caissier sans client, convoyeur qui ne relie rien, employé bras ballants (majeur) |
| F+5 | états : matière à l'entrée, produit en cours, produit fini, déchets ; nettoyage visible ; contraste propre/sale ; un site uniformément propre, vide et symétrique est refusé | usine sans aucune matière, magasin aux rayons tous pleins au même niveau (majeur) |
| F+6 | véhicules à leur fonction : citerne = fluide, benne = vrac, porte-conteneur = conteneur, toupie = béton, chariot = palette ; **UNE cabine**, pas de logo ; au point de chargement ; équipement pointé vers sa cible | camion à deux cabines, benne à un quai de supermarché, citerne devant un silo à grains (majeur) |
| F+7 | densité conforme à la recherche | 40 ouvriers pour 100 m², parking de 3 places devant un hypermarché (majeur) |
| F+8 | détails de vie (≥ 3 traces d'usage, ≥ 4 types d'objets de micro-récit par 4 x 4 cases) ; pas de clones côte à côte ; pas de motif répété | rangées de caisses identiques, 3 ouvriers au même modèle et même pose (majeur / mineur) |
| F+9 | circulation : flux de matière, de personnes et de véhicules démontrables sur l'image, sans impasse ni rupture ; portes visibles ; flèches vertes/rouges tracées | produit fini qui ne sort nulle part, quai sans voie, parc fermé sans portail (majeur) |
| F+10 | mêmes emprise, mêmes équipements, même échelle dedans et dehors ; chaque objet 0,7 à 1,4 x sa taille réelle ; nombre de halles, quais, silos, cheminées, tours, étages, rayons, travées identique ; mesuré avec `--echelle` | extérieur de 3 halles / intérieur d'une seule, cheminées 2 dehors / 0 dedans, 25 étages dehors / 2 dedans (majeur) |

### 9.4 Règles nouvelles F+11 à F+14
Gravité par défaut : **majeur** ; un défaut F+13 qui met en danger (humain sans EPI dans une zone EPI obligatoire, engin qui roule sur un piéton) reste **majeur**, il n'y a pas de critique propre à ces règles sauf lévitation (F+2).

| Règle | Énoncé | Méthode à l'œil (obligatoire) | Aide automatique |
|---|---|---|---|
| **F+11** | **Chaîne de production lisible en 3 maillons** : une entrée (réception, quai, silo, bac, camion qui livre), un cœur (machines, cuves, rayons, bureaux, salle de contrôle) et une sortie (palettes, camion chargé, caisse, conteneur, ligne HT, produit fini) ; reliés par un tracé au sol ou un moyen de transport visible ; au moins 1 maillon animé (fumée, tapis, grue, chariot) avec phase décalée (AAA F3 F4) | suivre un produit de l'entrée à la sortie avec le doigt sur les tuiles ; compter les maillons ; chercher les « rails dans le vide » | `meta.json` + `plan.json` : `d_chaine` = chaque équipement du plan est relié à un amont et un aval ; ceux qui ne le sont pas = orphelins [MESURE sur le plan] |
| **F+12** | **Cohérence avec l'économie du jeu** : l'image montre ce que le jeu simule : la recette (`rec.in`, `rec.out`), l'extrait (`ext`), les rayons (`slots`, `ret.sells`), les places (`berths`), les cales (`cales`), la capacité (`cap`), un effectif cohérent avec `jobs` (un échantillon visible, jamais la totalité) ; un bâtiment de niveau 3 n'a pas moins d'équipements qu'un niveau 1 | lire la fiche du type (`TYPES[...]` dans `game.template.html`) ; compter sur l'image : machines, rayons, caisses, quais, places, étages | `d_economie` : compare les compteurs de `plan.json` (nb de machines, rayons, quais...) aux champs du type [MESURE sur le plan, écart toléré 25 %] |
| **F+13** | **Sécurité, hygiène, EPI** : tenue conforme à la zone (casque + gilet HV + chaussures dans une usine, un chantier, un port, une mine ; blouse + charlotte dans une zone alimentaire ; sans EPI dans les bureaux) ; zones balisées (marquage au sol jaune, barrières, pédiluve, sas) ; extincteurs, issues de secours, panneaux pictogrammes (sans texte lisible) ; séparation propre/sale, piétons/engins ; aucun humain à l'intérieur d'un périmètre de manœuvre | pour chaque humain : EPI attendu pour sa zone (colonne « tenue » de l'inventaire) vs EPI vu en crop x6 ; pour chaque croisement piéton/engin : passage marqué ? | `d_epi` : à partir de `acteurs.json` la zone et le perso ; refuse un perso « bureau » dans une zone EPI [MESURE sur le plan] |
| **F+14** | **Accès et signalétique** : toute zone fermée (bâtiment, hall, cour, parc, sas, local technique, silo, quai) a ≥ 1 porte, portail, barrière, trappe ou rampe nommée, visible sur une face non cachée, avec un chemin qui y mène et un gabarit compatible (porte de 0,9 m = piéton ; 2,4 à 3 m = quai ; 4 à 6 m = portail de véhicules) ; l'intérieur reprend les mêmes portes et ajoute les passages entre zones ; panneaux fonctionnels (sens, interdit, sécurité) sous forme de pictogrammes, **aucun texte lisible ni marque** (règle F2 OCR) | repérer chaque porte du plan sur l'image extérieure ET intérieure en crop x4 ; vérifier que la porte n'est pas dans l'ombre d'un toit ni sur le mur arrière | `d_portes` : pour chaque `porte` du plan, la face (+u, +v) doit être visible (non masquée par l'orientation iso) et sa position projetée doit être sur la silhouette du bâtiment [MESURE sur le plan] ; OCR (`rapidocr`) = 0 texte |

### 9.5 Détecteurs automatisables (existants, à écrire) et ce qu'ils savent faire
Principe : **la meilleure aide automatique est celle qui lit le plan et le `meta.json` des sprites posés**, pas l'image : elle est exacte. Les détecteurs d'image restent [HYPOTHESE]. Aucun ne remplace la lecture de chaque tuile (un détecteur muet ne prouve rien).

| Détecteur | Règle | Entrée | Sortie / seuil | Statut |
|---|---|---|---|---|
| `d_objets_sur_toit` | F+1 | image | gros objets chauds entourés de gris sur un toit | existant [HYPOTHESE] |
| `d_doublons` | F+8 | image | sprites identiques côte à côte (copie, miroir) | existant [MESURE] |
| `d_palette` | F+8 | image | alerte arc-en-ciel (≥ 5 familles de teinte saturées dans 256 px) | existant [HYPOTHESE] |
| `d_monotonie` | F+5 | image | uniformité du sol (cellules 48 px) | existant, muet sur les défauts connus |
| `--zone / --points` | F+3 | relevé des centres | répartition (CONCENTRES / GRAPPES / VIDES) | existant [MESURE] |
| `d_proportions --echelle` | F+10 | 3 relevés à l'œil | taille en mètres, alerte hors 0,7 à 1,4 x, bâtiment L x l | existant [MESURE approchée +/- 25 %] |
| `verifier_flux` (généralisation de `scenes_laiterie7.verifier_circulation`) | F+9, F+11 | `plan.json` | grille de marche à 25 cm : chaque (entrée, sortie) de chaque flux a un chemin libre ; sortie « n/n chemins, 0 rupture » ; largeur minimale par flux | **à écrire** (lot 0) [MESURE exacte] |
| `tracer_flux` | F+9 | `plan.json` + image | flèches projetées sur l'image (vert = lisible, rouge = rupture, croix numérotées) -> `flux_F9.jpg` | **à écrire** (existe pour la laiterie : `preuve_flux`) |
| `d_echelle_meta` | F+10 | `meta.json` | u (px/m) de chaque sprite posé = hauteur px / taille réelle ; alerte si écart à la médiane > 1,4 x ou < 0,7 x ; compare extérieur et intérieur | **à écrire** [MESURE exacte] |
| `d_levitation_meta` | F+2 | `meta.json` + `plan.json` | pied de chaque sprite posé dans un polygone de sol praticable et hors d'un obstacle (rail, portique, clôture, linteau) ; sinon alerte critique | **à écrire** [MESURE exacte] |
| `d_chevauchement_meta` | F+3, F+7 | `meta.json` | recouvrement des empreintes de sprites posés ; alerte si > 35 % de la plus petite ; nombre de sprites par m² vs densité de la recherche | **à écrire** [MESURE exacte] |
| `d_vehicule_meta` | F+6 | `meta.json` + catalogue | `cabines` = 1, type du véhicule compatible avec la fonction de son point de chargement, distance au point de chargement <= 2 m | **à écrire** |
| `d_poste` | F+4, F+13 | `acteurs.json` | chaque humain a verbe, poste, outil, tenue ; distance au poste <= 1 m ; EPI attendu pour la zone | **à écrire** |
| `d_portes` | F+14 | `plan.json` | chaque zone fermée a une porte ; face visible (+u/+v) ; position sur la silhouette | **à écrire** |
| `d_chaine` | F+11 | `plan.json` | chaque équipement a un amont et un aval ; pas de composante isolée dans le graphe de flux | **à écrire** |
| `d_economie` | F+12 | `plan.json` + `TYPES` du jeu (lu par `contrat.py`) | compteurs plan vs champs du type (machines/`rec`, rayons/`slots`, quais, places/`berths`, `jobs`) ; écart > 25 % = alerte | **à écrire** |
| `d_inventaire_orphelins` | F+4, « rien sans raison » | `meta.json` + `inventaire.md` | tout sprite posé doit avoir une ligne d'inventaire avec `raison` non vide ; ≤ 10 % d'éléments décoratifs | **à écrire** |
| OCR | F+14, F2 | image | 0 texte ni logo (`rapidocr`, confiance >= 0,45) | existant dans les contrôleurs de fermes |

Ces détecteurs « meta » ne trichent pas : ils lisent ce que le producteur a déclaré. **L'auditeur vérifie donc aussi que `meta.json` correspond à l'image** (au moins 5 sprites au hasard : le sprite déclaré est bien à l'endroit déclaré) ; un `meta.json` qui ment est un défaut critique du producteur.

### 9.6 Procédure d'audit d'un bâtiment non agricole (ordre)
1. **Audit de plan (9.9)** déjà passé ? Sinon refuser d'auditer l'image.
2. § 1 : lancer `auditer_tuiles.py` (`--cible aucune`), lire CHAQUE tuile ; crops x4 à x6 des défauts.
3. Inventaire 9.1 sur l'image extérieure ET sur l'intérieure.
4. Tracer les flèches de flux (`flux_F9.jpg`) sur chaque image : vert (chemin lisible), rouge (rupture), croix numérotées.
5. Mesurer l'échelle (`--echelle`) ; comparer ext et int.
6. Passer 9.2, 9.3 (F+1 à F+10), 9.4 (F+11 à F+14), 9.5 (détecteurs + vérification de `meta.json`).
7. § 8 (AAA) en deuxième verdict.
8. Registre § 4 (avec colonnes ajoutées : règle F+, numéro de tour, **étape d'origine E1 à E11 de la méthode**) et verdict § 5 ; « pourquoi les audits précédents l'ont raté » tant qu'il s'agit d'une première détection.

### 9.7 Points de vigilance par famille (liste courte ; la liste complète est dans chaque brief)
- **Usines** : entrée matière visible (ce que dit `rec.in`), chaîne convoyeur -> machine -> convoyeur, contrôle qualité, quai avec camion à une cabine collé à une porte de quai surélevée, EPI, palettes, carburant/énergie, cheminée qui a un four derrière.
- **Commerce / grande distribution** : rayons remplis à des niveaux différents, nombre de caisses, files, circulation des clients (entrée -> rayons -> caisses -> sortie), réserve et quai de livraison arrière, parking à la bonne densité, chariots.
- **Bureaux / banque** : postes de travail devant écran, salles de réunion, accueil, circulation verticale, étages dedans = étages dehors.
- **Énergie** : combustible -> chaudière/réacteur -> turbine -> transformateur -> réseau ; même nombre de tours et de cheminées dehors et dedans ; salle de contrôle.
- **Extraction** : front de taille, chargement, piste de roulage à sens défini, concasseur, convoyeur, tas par catégorie, pont-bascule, camions à une cabine ; fosse avec une vraie profondeur.
- **Port / logistique** : navire à quai, portique qui soulève réellement, piles de conteneurs de 3 à 4 hauts, portail et douane, chariots cavaliers, quais d'entrepôt (une porte tous les 3,5 à 4 m), voie d'accès au quai.
- **Habitat / équipements publics** : habitants visibles, accès, véhicule de service à son garage (ambulance, pompiers).
- **BTP** : grue qui porte une charge, toupie à une cabine, base-vie, stocks, phases 1/3, 2/3, 3/3.
- **Marina / chantier naval** : bateau dans l'eau ou sur cale, portique de levage qui porte, pontons accessibles, carburant.

### 9.8 Limites à rappeler dans le rapport
Seuils de densité et de largeur [À VÉRIFIER] tant que la recherche (E1) de la famille ne les a pas confirmés avec sources ; détecteurs « meta » exacts mais déclaratifs ; mesure d'échelle à l'œil +/- 25 % ; animation non mesurable en headless ; D2, D5, F2 à F4, G1, G3 restent [OEIL].

### 9.9 Audit de PLAN (avant toute image, par un autre agent que le producteur)
Porte P1 de la méthode. Pièces lues : `RECHERCHE.md`, `plan.json`, `flux.md` et `schema_flux.png`, `acteurs.json`, `etats.json`, `inventaire.md`. Questions et verdict :
1. La recherche contient-elle ≥ 6 sources dont ≥ 3 lues en entier, un tableau « ce qui était faux », des dimensions en mètres, des effectifs, de la sécurité ? (sinon : REPRENDRE)
2. `verifier_flux` relancé par le relecteur : n/n chemins, 0 impasse, 0 rupture ? Chaque flux a une entrée et une sortie visibles ?
3. Chaque zone fermée a-t-elle une porte visible (9.4 F+14) ? Chaque porte a-t-elle un chemin et un gabarit ?
4. Chaque humain a-t-il un verbe, un poste, un outil, une tenue, un sol praticable ?
5. La table dehors/dedans est-elle complète, le même nombre de halles/travées/quais/silos/cheminées/tours des deux côtés ?
6. Les tailles de référence (E5) et densités (E8) viennent-elles de la recherche ? L'échelle u est-elle unique ?
7. L'inventaire contient-il un orphelin ? Plus de 10 % de décoratif ?
8. Le plan est-il cohérent avec `TYPES[...]` (F+12) ?
Verdict : **PLAN ACCEPTÉ** (rendre l'image) ou **PLAN À REPRENDRE** (liste de défauts de plan). Écrit dans `conception/<type>/revue_plan.md`.

### 9.10 Boucle de correction
3 tours d'audit d'image au plus par bâtiment. Chaque défaut est corrigé **dans le plan puis dans l'image** (sinon il revient) ; nouveau nom de fichier (`_v2`, `_v3`) ; audit complet à chaque tour (pas seulement la zone corrigée). Après le 3e rejet : pause et question dans `docs/QUESTIONS_POUR_REMY.md` (LECONS 19). Le registre note le numéro de tour de chaque défaut et son étape d'origine, pour mesurer si la méthode marche (objectif : plus de défauts de flux ni d'accès après la porte P1).
