# AUDIT INDÉPENDANT : vaches v3 (9 poses + 4 robes)

Auditeur : second agent, n'a pas produit les images. Date : 2026-12-29.
Sources lues : `tools/factory_ai/PROTOCOLE_AUDIT.md`, `wall-street-empire/docs/GRILLE_VISUELLE_AAA.md` (le fichier demandé sous `docs/` n'existe qu'à cet emplacement), `tools/factory_ai/flux_tout/travail/planche_vaches_v3.png`, `planche_robes_debout_E.png`, et les 9 sprites de `final_hd/` (1024 x 768 RGBA, boîte alpha utile ~570 à 810 px de large).

## 0. Méthode et limites (honnêteté)

- [OEIL] Chaque sprite a été regardé en entier sur fond vert herbe (86,130,52) ET gris sombre (48,50,54), puis zoomé x3 à x5 sur : pis, tête et oreilles, arrière-train/sabots, dos (poses SE). Les têtes de marchef0_SE, marchef6_SE, broute_SE et debout_SE n'ont pas été zoomées individuellement (têtes quasi identiques à couchee_SE, qui l'a été). Le pis de debout_SE et broute_SE a été lu sur le crop de broute_SE et en vue d'ensemble, pas en crop séparé.
- [MESURE] Taille réelle à l'écran : bandes de contrôle à 25 px et 100 px de haut (x4 pour le 25 px), sur les deux fonds. Comparaison pixel à pixel des 4 poses SE (IoU alpha, différence moyenne). Luminance des pixels de bord (alpha 20-240) comparée à l'anneau intérieur : pas de halo clair mesurable (écart de +1 à +7 sur 8 poses, +13 sur marchef0_E : léger).
- La procédure complète du §1 du protocole (`auditer_tuiles.py`, tuiles de 512 px) n'a pas été lancée : sprites isolés de moins de 1100 px, CPU/disque contraints. Ce rapport est donc un audit visuel renforcé, pas un « ACCEPTÉ » protocolaire. Aucune pose n'est « verrouillable » sur la base de ce seul rapport.
- Aucun fichier du lot FLUX n'a été touché ; aucun calcul lourd ; fichiers temporaires uniquement dans le répertoire scratch.

## 1. Verdict global

**La famille est cohérente et le point dur de Rémy (double pis / 8 trayons) est corrigé : une seule mamelle par vache, 2 à 4 trayons visibles selon l'angle, jamais 8. L'aspect famélique est écarté : tonneau profond, croupe large, pattes solides sur les poses E.**
**Mais l'ensemble n'est pas livrable en l'état : les 4 poses SE (et couchee_SE) portent une excroissance dorsale (nageoire/bosse sur la ligne du dos), la queue des SE est réduite à un moignon beige, debout_SE et broute_SE sont la même image (IoU de silhouette 0,99), couchee_E et couchee_SE ont un panneau gris/beige résiduel sous le pis, et les 3 robes de couleur sont artificielles (recoloration de teinte, reflets métalliques, liseré orange, sabots colorés).**

Décompte : GARDER 1 (debout_E, avec une retouche mineure conseillée) ; RETOUCHER 8 ; REGÉNÉRER 0 pris isolément, mais la famille SE entière est à reprendre (si la retouche de la bosse échoue, régénérer le corps SE une fois et décliner les têtes/pattes).

| Pose | Note /10 | Verdict | Défaut principal |
|---|---|---|---|
| vache_debout_E | 8 | GARDER (retouche mineure facultative) | ovale brun sur le jarret arrière |
| vache_broute_E | 6,5 | RETOUCHER | pose « tête basse » sans toucher l'herbe, ovale brun au jarret, 2 étiquettes |
| vache_couchee_E | 6,5 | RETOUCHER | bande grise résiduelle sous le pis, queue à double touffe, 3e « oreille » ambiguë |
| vache_couchee_SE | 5 | RETOUCHER (lourd) | nageoire dorsale, panneau beige derrière le pis, sabot collé sous le menton, sangle blanche sous la mâchoire |
| vache_debout_SE | 4,5 | RETOUCHER (lourd) / REGÉNÉRER si échec | bosse dorsale, moignon de queue, doublon de broute_SE |
| vache_broute_SE | 4,5 | RETOUCHER (lourd) / REGÉNÉRER si échec | idem, quasi identique à debout_SE |
| vache_marchef0_E | 6,5 | RETOUCHER | gorge/dessous de mâchoire coupés net, dewclaw fantôme, bouche entrouverte |
| vache_marchef0_SE | 5 | RETOUCHER (lourd) | bosse dorsale, moignon de queue, marche non lisible (jambes avant identiques à l'arrêt) |
| vache_marchef6_SE | 5,5 | RETOUCHER (lourd) | idem ; l'arrière-train change vraiment, mais pattes avant copiées de marchef0_SE |

## 2. Critères obligatoires, pose par pose

### 2.1 debout_E : 8/10, GARDER
- Pis [OEIL, zoom x4] : UN pis, 2 trayons visibles (avant et arrière du côté proche), 2 cachés côté lointain : plausible. Taille du pis un peu modeste pour une laitière, mais crédible.
- Anatomie : une tête, 2 oreilles (proche avec étiquette jaune, lointaine droite) + une touffe blanche au sommet du crâne (bouton de corne, acceptable), une queue (noire avec toupillon blanc), 4 sabots lisibles et cohérents. Visage correct, bouche fermée, pas de bave.
- Corpulence : bonne (poitrail profond, ventre rond, croupe large).
- Défauts mineurs : petit ovale brun/noir collé au bord du jarret arrière proche (vestige de dewclaw ou de tache, visible en zoom, invisible à 25 px) ; peau du cou très plissée en « accordéon » (artefact IA qui se retrouve sur toutes les poses).
- Détourage : propre sur vert et gris, pas de halo.
- Lisibilité : excellente à 25 et 100 px, vraie référence de la famille.

### 2.2 broute_E : 6,5/10, RETOUCHER
- Pis : UN pis, 2 trayons visibles. OK.
- Anatomie : 1 tête, 2 oreilles, 1 queue, 4 pattes et 4 sabots. Mais la tête n'est pas au sol : le museau pend à mi-hauteur du corps, la vache regarde vers le bas en 3/4 face au lieu de brouter. Elle ne se lit pas comme « broute » ; c'est « tête baissée ».
- Défauts : ovale brun collé au jarret arrière (même défaut que debout_E, plus visible) ; une étiquette jaune sur chaque oreille (2 en tout, un peu voyant) ; cou très plissé ; tête un peu gonflée au niveau du front. Pas d'herbe collée, pas de bave.
- Corpulence : robuste (cou et épaule massifs). Aucun aspect famélique.
- Détourage : propre.

### 2.3 couchee_E : 6,5/10, RETOUCHER
- Pis : UN pis arrondi, 0 trayon visible (masqué par la patte arrière repliée) : plausible, à signaler : le pis est une boule rose sans trayon lisible.
- Anatomie : 1 tête, 1 queue. Oreilles : une dressée au sommet du crâne, une proche avec étiquette, ET un lobe sombre à droite de la raie blanche (probable oreille lointaine ou tache) : lecture ambiguë, risque de « 3 oreilles » à 100 %. Pattes : patte avant repliée sabot vers l'arrière, patte arrière étendue vers l'avant avec sabot : cohérent.
- Défauts [OEIL, zoom x3] : **bande grise rectangulaire résiduelle** sous le pis, entre la cuisse et la patte (panneau gris de fond non détouré, très visible sur le vert) ; touffe de queue bizarre (queue qui descend puis toupillon replié à l'horizontale, bord net et polygonal) ; la patte arrière est teintée rose, fusion visuelle avec le pis ; petit éclat blanc sur la ligne du dos (hanche).
- Corpulence : bonne, très robuste, la meilleure impression de volume de la planche.
- Lisibilité : bonne à 25 px (la bande grise est vue en dessous du pis).

### 2.4 couchee_SE : 5/10, RETOUCHER (lourd)
- Pis : UN pis, 2 trayons visibles, très rapprochés ; mamelle à demi cachée par la patte. Pas de double pis.
- Défauts majeurs :
  - **excroissance dorsale** [OEIL, zoom x3] : un lobe à bord net, blanc au sommet, saille au-dessus de la ligne du dos (forme de nageoire / ailette), avec une zone sombre en creux à côté ; le croupion a aussi une boucle noire creuse en haut à gauche ;
  - **panneau beige/gris résiduel** entre la patte arrière et le pis ;
  - sabot avant juste sous le menton, collé à la mâchoire : à 100 % on lit un « deuxième museau » ; une sangle blanche traverse la mâchoire (pli de peau ou licol non voulu).
- Tête : 2 oreilles (étiquette sur chacune), museau large, bouche fermée : bonne.
- Corpulence : massive, très crédible.
- Lisibilité : en vue de dessus raccourcie, la tête + sabot + patte forment une masse confuse à 25 px.

### 2.5 debout_SE : 4,5/10, RETOUCHER lourd ou REGÉNÉRER
- Pis : UN pis, 3 trayons visibles, plausible (le 4e masqué). Mamelle petite et à demi cachée par la patte arrière proche.
- Défauts majeurs (partagés avec broute_SE, marchef0_SE, marchef6_SE, couchee_SE) :
  - **excroissance sur le dos** : lobe blanc/noir à bord net qui dépasse de la ligne du dos au-dessus de la croupe (rapportée en haut du dos, lue comme une 2e tête ou une bosse à 100 px) ; confirmé sur les 5 poses SE ;
  - **queue absente** : seul un moignon beige/brun de ~15 px dépasse à gauche de la croupe, la queue noire n'est pas visible ; la coupe du toupillon est nette ;
  - croupe tronquée en haut à gauche (bord arrondi découpé, trou noir) ;
  - corps très penché vers l'avant (croupe haute, tête basse), lecture « vache sur une pente » ; pattes avant fines par rapport au tonneau.
- **Doublon** : debout_SE et broute_SE ont une silhouette identique à 99 % (IoU alpha 0,989) et seule la tête varie de quelques pixels. Les deux poses ne se distinguent pas à l'écran : l'une des deux est inutile.
- Détourage : propre. Tête : 2 oreilles, étiquette, museau OK.

### 2.6 broute_SE : 4,5/10, RETOUCHER lourd ou REGÉNÉRER
Mêmes défauts que debout_SE (bosse dorsale, moignon de queue, croupe tronquée, doublon). La tête est un peu plus basse que debout_SE : c'est la seule différence visible, insuffisante pour justifier 2 poses. Pis : 1, 3 trayons visibles.

### 2.7 marchef0_E : 6,5/10, RETOUCHER
- Pis : UN pis, 2 trayons visibles. OK.
- Anatomie : 1 tête, 1 queue, 4 pattes et 4 sabots, mais :
  - dessous de la mâchoire et gorge **coupés net** (arc lisse concave, fanon absent), le détourage mord dans le cou/la gorge ;
  - petit éclat brun flottant au bord du boulet de la patte arrière lointaine (dewclaw détaché, « sabot fantôme » mineur) ;
  - bouche à peine entrouverte, dents suggérées sous la lèvre (mineur, pas de bave) ;
  - une seule oreille bien lisible à côté de l'étiquette ; l'autre est un lobe sombre peu net.
- Marche : crédible (jambes écartées, appui sur la patte avant proche) mais les jambes sont fines pour la masse du tonneau.
- Corpulence : bonne (poitrail, croupe).
- Détourage : très légèrement plus clair en bord que l'intérieur (+13 en luminance, léger liseré).

### 2.8 marchef0_SE : 5/10, RETOUCHER lourd
- Pis : UN pis, 3 trayons visibles (4e masqué). OK.
- Mêmes défauts SE (bosse dorsale, moignon de queue, croupe tronquée). Les pattes avant sont copiées de debout_SE et broute_SE ; seul l'arrière-train change : l'animation de marche n'est pas lisible.

### 2.9 marchef6_SE : 5,5/10, RETOUCHER lourd
- Pis : UN pis, **4 trayons visibles** sur une seule mamelle [OEIL, zoom x5] : cohérent (les deux rangées sont visibles dans cet angle), pas de double pis. Le trayon le plus à gauche est très long, sa base est floue contre la cuisse.
- Mêmes défauts SE (bosse dorsale, moignon de queue). L'arrière-train montre un vrai mouvement (patte arrière proche tendue vers l'arrière, sabot en l'air) : c'est la pose SE la plus vivante, mais pattes avant identiques aux autres poses.

## 3. Défauts transversaux

| # | gravité | zone | description | origine |
|---|---|---|---|---|
| T1 | **majeur** | 5 poses SE, dos | excroissance (lobe à bord net, sommet blanc) sur la ligne du dos, au-dessus de la croupe | FLUX (peinture), commune au corps SE |
| T2 | majeur | 4 poses SE, queue | queue noire absente, moignon beige/brun de la touffe | FLUX + détourage |
| T3 | majeur | debout_SE / broute_SE | silhouettes identiques à 99 % (doublon) ; 4 poses SE partagent les mêmes pattes avant et la même tête ; marche et arrêt indiscernables | génération |
| T4 | majeur | couchee_E, couchee_SE | panneau gris/beige résiduel sous le pis | détourage |
| T5 | mineur | toutes poses | peau du cou en plis profonds réguliers (aspect « accordéon » / reptile) | FLUX |
| T6 | mineur | debout_E, broute_E | ovale brun collé au jarret arrière | FLUX |
| T7 | mineur | toutes poses | étiquettes jaunes d'oreille : une par oreille sur les têtes de face (SE, broute_E, couchee_SE) ; acceptable en laitier réaliste mais très voyant à 25 px (point jaune) | FLUX |
| T8 | mineur | poses SE | corps très penché vers l'avant, croupe haute, tête basse (lecture « descente ») ; pattes avant fines | FLUX |

Pas de halo clair mesurable, pas d'herbe ni de brindille collée, pas de bave, pas de bouche ouverte franche, pas de membre ou tête en trop sur aucune pose, pas de double pis, pas de 8 trayons.

## 4. Cohérence de famille et corpulence

- Famille : même tête (raie blanche, museau rose, étiquette jaune), même robe Holstein (taches identiques), même lumière dorée venant de l'arrière gauche. Très bonne cohérence : à 100 px, les 9 poses se lisent comme la même vache.
- Corpulence : **pas famélique** ; tonneau profond, croupe large, cou épais. Réserve : pattes un peu fines sur marchef0_E et sur les pattes avant des poses SE.
- Échelle (bande à 25 px de haut) : les 9 poses se lisent « vache Holstein » sans ambiguïté. À 25 px, la bosse dorsale SE se lit comme une deuxième tête ou un sac sur le dos.
- Contraste fond : bon sur le vert herbe et le gris sombre ; les zones noires du pelage sont très sombres sur le gris sombre (silhouette qui se perd légèrement), à surveiller sur sol sombre.

## 5. Les 4 robes (planche_robes_debout_E.png)

| Robe | Crédibilité | Remarque |
|---|---|---|
| Holstein noir/blanc | crédible (référence) | |
| Brun (pie brun) | **crédible avec réserve** | brun chocolat uniforme, assez proche d'une Brune/Pie rouge sombre ; reflets un peu plastiques, sabots restent bruns (juste) ; des taches kaki/olive (restes de la robe d'origine) restent visibles sur la croupe |
| Rouge-pie | **artificielle** | rouge brique saturé, reflets métalliques cuivrés, liseré orange-rose sur tous les bords de taches (artefact de recoloration), sabots recolorés en rouge (faux), taches kaki résiduelles |
| Orange | **artificielle, non utilisable** | orange cuivre brillant « métal », halo orange sur tous les contours, sabots orange vif (faux), pis et jarrets teintés, taches kaki résiduelles ; aucune vache réelle n'a cette couleur |

Constat commun : les 3 robes de couleur sont un décalage de teinte du Holstein avec les ombres conservées : le modelé brillant reste celui du noir (reflets spéculaires nets sur un pelage mat), les motifs blancs sont identiques à l'octet près (les 4 vaches sont des clones, ce qui se verra en troupeau), les ongles sont recolorés. À corriger : remplacer le sabot par un brun fixe, adoucir la spécularité, supprimer le liseré aux bords des taches, varier le dessin des taches (miroir, taches déplacées) ; sinon n'exploiter que Holstein + brun.

## 6. Recommandations (priorités)

1. Retirer la bosse dorsale SE (une seule retouche sur la zone commune, à reporter sur les 5 poses SE ; si le fond de peau n'est pas reconstructible, régénérer le corps SE).
2. Reconstituer la queue des SE (queue noire + toupillon blanc), ou les dessiner à partir du patron de debout_E.
3. Supprimer la bande/le panneau gris dans couchee_E et couchee_SE ; retoucher le sabot sous le menton de couchee_SE et la sangle blanche.
4. Choisir UNE pose entre debout_SE et broute_SE (ou régénérer broute avec la tête réellement au sol) ; différencier les pattes avant de marchef0_SE et marchef6_SE.
5. marchef0_E : réparer le dessous de la mâchoire/gorge ; effacer l'éclat brun de la patte arrière.
6. Robes : ne garder que Holstein et brun tant que rouge-pie et orange n'ont pas été refaits proprement.
7. Après correction : ce rapport ne vaut pas validation ; un nouvel audit du protocole (§1, tuile par tuile) reste obligatoire avant tout verrouillage.
