# AUDIT FLUX - LOT 1 (vaches + 6 batiments), `final_hd/`

Auditeur independant, critere unique : « credible face a un jeu AAA actuel (Anno 1800, Cities: Skylines II) ».
Aucun fichier du jeu ni du lot modifie, aucun push. Crops de travail dans `/dev/shm` (supprimes).

## 0. Methode et limites (honnetete)

- Source : snapshot du depot dans le conteneur (commit `3df5e96`), dossier `tools/factory_ai/flux_tout/travail/final_hd/`. La machine device-110 (qui fait tourner le lot en cours) n'etait pas joignable : si le lot a produit des fichiers plus recents (ex. `vache_couchee_NE`, statut `a_faire` dans `etat.json`), ils ne sont PAS audites ici. Ce rapport est ecrit dans le conteneur, il n'est pas synchronise vers device-110.
- Chaque image lue a 100 % (composee sur vert de pelouse pour reveler les halos), puis crops x3 / x4 (PIL) sur tetes, pattes, sabots, toits, facades, entrees. Les 2 planches de synthese ont ete lues.
- Ce n'est PAS la lecture tuile par tuile du protocole `auditer_tuiles.py` : audit visuel cible severe, pas validation LIVRABLE au sens du protocole. [OEIL] sauf mention [MESURE].
- Detecteur de halo automatique (pixels gris neutres en bande de bord) : trop de faux positifs (fourrure blanche) ; je n'en tire aucune conclusion, tout est a l'oeil.
- Echelle jeu (GRILLE B1) : humain 1,75 m = 14 px a zoom 1, soit ~8 px/m. Une vache de 2,4 m fait donc ~20-25 px a l'ecran ; elle est livree a ~700 px de large : sur-echantillonnage x30. A l'echelle du jeu la plupart des defauts de detail ci-dessous (brindille, bave, langue) seront invisibles ; ce qui restera lisible : silhouette, rapport noir/blanc, queue, et l'identite grossiere (tete blanche vs noire).
- Batiments : 884-1038 px de large (519 pour la tour etroite) contre 792 px de lot : ~1,1x a zoom 1, ~0,8 px source par px ecran a zoom 1,4 (C3 >= 0,6 : ok). Resolution suffisante, pas de marge.

## 1. Vaches

### 1.1 Coherence d'identite entre poses : ECHEC [OEIL]

Le corps (selle blanche a bords en « dragon », avant-main noire, arriere blanc) est assez stable en E/NE/SE : il vient du meme gabarit 3D. La tete, elle, change d'une pose a l'autre : trois « vaches » differentes.

| famille de tete | poses | traits |
|---|---|---|
| A : tete noire, liste blanche etroite, mufle rose a liseré noir | heros_s11, broute_E, broute_NE (liste en losange), broute_SE, marchef0_E | tete sombre, liste mince, mufle clair-rose |
| B : face quasi entierement blanche, touffe blanche sur le front, taches noires autour des yeux | couchee_SE, debout_NE | autre animal |
| C : tete noire, liste large, mufle blanc | couchee_E, debout_E, marchef0_NE | intermediaire |

Autres incoherences : marque d'oreille jaune a l'oreille (s11, broute_*), a la gorge (debout_E : etiquette qui pend sous la machoire comme un cube jaune), sur oreille noire (debout_NE), beige type liege (couchee_SE, 2e oreille) ; couchee_E a beaucoup plus de noir sur la croupe que les autres. Defaut recurrent : un « lobe » blanc sur le flanc (hanche) qui ressemble a une oreille ou une aile collee, present sur s11, broute_SE, couchee_SE, couchee_E, debout_E, debout_NE, marchef0_NE, plus une bosse de garrot/croupe : artefact du gabarit repris par FLUX, lisible comme une anomalie anatomique.
Aucune ombre au sol dans l'alpha (normal, mais il faudra la fournir).

### 1.2 Points demandes

- **Brindille broute_E** : CONFIRMEE. Echarde de bois plate (~45 px source) plantee dans le sabot de la patte arriere avant-droite, vers (600-640, 585-610). Retouche simple (inpainting local) ; invisible a l'echelle jeu.
- **couchee_SE** : bouche grande ouverte, langue rose sortie, filet de dents/croc visible, tete enorme par rapport au corps, expression de halètement/cri qui ne correspond pas a une vache couchee au repos. Defaut majeur, a regenerer. Autres defauts : jarret arriere en « blob » brun a bord dechiquete (~300,880), morceau de fond clair en forme de planche entre la patte et le pis (visible a x3).
- **couchee_E** : filets de bave translucides blanc-gris sous le mufle (~915,490), lisibles a 100 %. Defaut plus grave (CRITIQUE) : un morceau de fond gris clair OPAQUE reste dans l'alpha dans la boucle de la queue / derriere la croupe (~140-215 x 480-570, ~50x90 px) : vu sur n'importe quel fond, c'est un panneau gris fige derriere la vache. Bande de peau rose en anneau autour de la croupe noire, incoherente.
- **Pattes / onglons** : onglons fendus corrects et bien rendus partout (point fort). Quatre pattes lisibles sur toutes les poses debout/broute. Reserves : debout_E patte avant lointaine qui montre un petit 2e sabot isole (lecture d'un membre fantome) ; marchef0_NE la touffe de queue se fond dans la patte arriere (on compte 3 jambes arriere a 100 %) ; broute_SE arriere-train tres long/ecrase.
- **Halos / detourage** [OEIL] : residus gris clair du fond d'origine collés aux sabots de s11 (plusieurs sabots), lisere gris le long de la patte arriere, de la queue et sous le pis de debout_E, bords « escalier » verticaux sur les pattes avant de s11 (perceptibles a x3, dents de ~4 px), oreille gauche de s11 avec marche d'escalier et triangle beige parasite sous l'oreille. broute_E, marchef0_E, broute_NE sont les plus propres. Sur fond vert le lisere clair reste visible a 100 % sur s11 et debout_E : defaut majeur, correctible par erosion de 1-2 px + defringe.
- **Texte parasite** : aucun lisible ; les marques d'oreille portent des pseudo-inscriptions illisibles (debout_NE, couchee_E), inoffensif.
- **Ressemblance « photo »** : pelage, poils, pis, yeux, sabots tres bons de pres. Aspect « satine / gloss mouille » sur le dos (3D-look), encolure striee trop reguliere (rainures paralleles type displacement), identique sur toutes les poses.

### 1.3 Notes par image

| image | note /10 | defauts principaux | verdict |
|---|---|---|---|
| vache_heros_s11 | 6,5 | queue absente/tronquee (petit moignon blanc a gauche), escalier alpha sur pattes avant, halo gris sabots, triangle beige sous l'oreille, lobe de flanc | RETOUCHER |
| vache_broute_E | 6,5 | brindille au sabot, tete a peine baissee (ne « broute » pas vraiment), tache sombre au jarret, lobe de flanc | RETOUCHER (retouche locale) |
| vache_broute_NE | 6,5 | bonne pose (tete baissee, herbe), pis et patte avant un peu gonfles ; liste en losange = variante de tete | RETOUCHER (leger) / presque GARDER |
| vache_broute_SE | 6 | arriere-train trop long, lobe de flanc, bosse a la croupe, herbe a la bouche OK | RETOUCHER |
| vache_couchee_E | 4,5 | fond gris opaque dans la queue (critique), bave, anneau de peau rose | REGENERER |
| vache_couchee_SE | 3,5 | bouche ouverte/langue/croc, tete type B enorme, jarret en blob, residu de fond | REGENERER |
| vache_debout_E | 5,5 | halos gris (patte, queue, pis), marque d'oreille a la gorge, 2e sabot fantome, pis tres volumineux | RETOUCHER (lourd) |
| vache_debout_NE | 4,5 | tete blanche = autre vache, bosse a la croupe, queue collee a la cuisse, halo clair sur l'encolure | REGENERER |
| vache_marchef0_E | 7 | la meilleure pose : demarche plausible, tete famille A/C, silhouette propre ; sabot avant leger flottement | GARDER (apres defringe) |
| vache_marchef0_NE | 5,5 | touffe de queue fondue dans la patte arriere, tete famille C, pose arriere confuse | RETOUCHER (lourd) |

**Verdict famille vache** : sur-qualite de detail, sous-qualite de coherence. Mises bout a bout dans un troupeau, ces poses donneraient 3 individus differents et des artefacts repetes (lobe de flanc). Aucune ne passe en l'etat le critere AAA de coherence d'asset ; 2 sont a jeter.

**Poses a regenerer** : `vache_couchee_SE`, `vache_couchee_E`, `vache_debout_NE`. A traiter ensuite si la retouche echoue : `vache_marchef0_NE`, `vache_debout_E`. Pour toute regeneration : fixer la tete (famille A : liste blanche etroite, mufle rose) en reference, interdire bouche ouverte et bave, supprimer le lobe de flanc dans le gabarit.

## 2. Batiments

### 2.1 Notes

| image | note /10 | verdict | defauts principaux |
|---|---|---|---|
| aaa_mai_h_a | 8 | GARDER | tuiles, cheminees, volets, arbre, trottoir tres credibles. Mineurs : antenne de toit floue (tache orange a x3), un seul exemplaire de climatiseur/poubelle (peu de micro-recit), pas de personnage |
| aaa_bur4_a | 7,5 | GARDER | facade a debords horizontaux, patine, pergola d'entree, panneaux solaires (bleu sature ~ hors charte J1 mais petit), reflets de vitrage plats. Arbres au pied bien integres |
| aaa_tw25_a | 7 | GARDER (reserve) | gros progres vs audit pilote : la facade n'est plus du bruit, grille de fenetres propre, socle en pierre, couronnement a gradins. Reste « trop propre/regulier » (aspect CGI, aucun etage allume, aucun detail d'usage hors socle), antenne segmentee, face sombre d'un beige-brun terne, palette beige/teal plus pale que ses voisines |
| aaa_hab_an_a | 6,5 | RETOUCHER | typologie ancienne (tourelle ardoise, cheminees, balcons arrondis) bonne et lisible. Defauts : les baies courbes sont des vides NOIRS sans vitrage ni reflet (lisent comme des trous), ouvertures de la tourelle noires, coulures de rouille repetees « en tampon » sur toute la facade, fente sombre a la jonction des toits (~590,560), porte du rez = panneau beige sans lecture, aucun vivant (pas de fenetre eclairee cote gauche) |
| aaa_eq_police_a | 6 | RETOUCHER | execution tres propre (pierre, fenetres allumees, auvent, haie, patine), les fenetres du gabarit ne sont plus effacees (progres sur l'audit pilote). Mais FONCTION NON LISIBLE : aucun panneau, pas de gyrophare/vehicule/ecusson, pas de porte lisible (l'entree est une vitrine sous un auvent noir), drapeau bleu + liseré bleu seulement : on lit « immeuble de bureaux/hotel ». Cote droit : encoche de trottoir avec liseré metal vide et arbre plante dans l'angle du mur, hors logique |
| aaa_spc_port_a | 4,5 | REGENERER | voir ci-dessous |

### 2.2 Port (fidelite fonctionnelle) : mediocre

- Le panneau gris opaque entre les pieds de la grue (bloquant a l'audit pilote) a disparu : detourage nettement meilleur.
- Mais ce ne sont pas des grues de port : deux « tables » a quatre pieds en poutres lisses, avec une plate-forme et un mince bras tournant dans le vide, sans portique, cable, chariot ni spreader. Matiere lisse, plastique bleu-gris, a plat, qui jure avec les conteneurs tres detailles (ondulations, rouille).
- Conteneur pose sur la plate-forme de chaque « grue », lampadaire/projecteur dont le pied repose sur le toit d'un conteneur : objets en equilibre sans logique.
- Pile de conteneurs en tas compact (pas de rangees ni d'allees), hangar a toit en dents de scie avec aretes a escalier a x3 (alpha).
- Aucun element « port » hors conteneurs : ni quai, ni eau, ni bollard, ni navire, ni engin de manutention. Lisible comme « terminal a conteneurs » seulement par les caisses colorees ; palette saturee (rouge/orange/vert/bleu) hors famille des autres batiments.
- Jugement : plus proche de l'AAA que le pilote sur le detourage, mais fonctionnellement faux. A regenerer avec un gabarit portique reel (ou a remplacer par un rendu 3D propre).

### 2.3 Coherence de style entre les 6 batiments [OEIL]

- Lumiere : soleil bas chaud venant de la gauche, ombres vers la droite, meme direction partout : coherent (point fort).
- Patine : meme famille de coulures/taches sur police, hab_an, bur4, port, tour : coherent, au prix d'une ressemblance genante (meme « tampon » de salissure repete d'un batiment a l'autre).
- Palette : maison terracotta/vert, police et hab_an stuc bleu-gris pale, bur4 beton bleu-gris, tour beige-teal, port primaires saturees. Les quatre batiments urbains forment un ensemble acceptable ; la maison est plus chaude (normal) ; le port sort du lot.
- Socle de trottoir : meme granit gris sur tous : coherent.
- Niveau de detail : maison > bur4 > police > hab_an > tour (regularite) > port (objets lisses). Ecarts acceptables sauf le port.
- Texte parasite : aucun sur les 6 batiments, ni sur les vaches.

### 2.4 Face a l'AAA

La maison approche un bon city-builder recent (Anno 1800 a zoom moyen). Les autres sont propres, mais « catalogue » : peu de vie (une ou deux fenetres allumees, zero habitant, zero vehicule, zero fumee), pas de calque d'emission (D4), pas d'ombre portee au sol dans l'alpha, patine uniforme. Aucun ne rivalise avec les facades hand-crafted d'Anno 1800 en densite de details narratifs ; le niveau est celui d'un bon rendu 3D automatique.

## 3. Synthese

| image | note | verdict |
|---|---|---|
| aaa_mai_h_a | 8 | GARDER |
| aaa_bur4_a | 7,5 | GARDER |
| aaa_tw25_a | 7 | GARDER (reserve) |
| aaa_hab_an_a | 6,5 | RETOUCHER |
| aaa_eq_police_a | 6 | RETOUCHER (ajouter la fonction) |
| aaa_spc_port_a | 4,5 | REGENERER |
| vache_marchef0_E | 7 | GARDER (apres defringe) |
| vache_heros_s11 | 6,5 | RETOUCHER |
| vache_broute_E | 6,5 | RETOUCHER |
| vache_broute_NE | 6,5 | RETOUCHER (leger) |
| vache_broute_SE | 6 | RETOUCHER |
| vache_debout_E | 5,5 | RETOUCHER (lourd) |
| vache_marchef0_NE | 5,5 | RETOUCHER (lourd) |
| vache_couchee_E | 4,5 | REGENERER |
| vache_debout_NE | 4,5 | REGENERER |
| vache_couchee_SE | 3,5 | REGENERER |

Aucune image ABANDONNEE. Poses de vache a regenerer : couchee_SE, couchee_E, debout_NE (puis marchef0_NE / debout_E si la retouche echoue).

Priorites pipeline : (1) defringe/erosion 1-2 px de l'alpha + suppression des composantes opaques isolees grises (couchee_E, debout_E) avant copie dans `final_hd/` ; (2) fixer la tete de reference de la vache entre poses (une seule famille de tete) ; (3) QC « bouche ouverte / bave / objet etranger au sabot » (detection simple impossible, passe a l'oeil) ; (4) gabarit port a refaire.
