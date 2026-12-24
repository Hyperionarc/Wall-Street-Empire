# Suggestions gameplay pour un niveau AAA (concepteur gameplay, 24/12/2026)

Demande de Rémy : des **suggestions** pour pousser le gameplay vers le niveau AAA, en plus de ce que la boucle de nuit a déjà fait (cycle 1, changements 1 à 5). **Aucun code modifié** par cette passe : seulement des constats, des propositions et un plan. Règles de Rémy respectées : **pas de nouveau produit, pas d'intermédiaire, pas de nouveau bâtiment, pas d'asset créatif** (images, sprites, fermes). Tout ce qui suit est du code, de l'interface, du texte et des réglages.

Lectures : `BOUCLE_GAMEPLAY.md`, `JOURNAL_NUIT.md` (cycle 1), `QUESTIONS_POUR_REMY.md`, `PRIORITES.md`, `RAPPORT_GAMEPLAY_FIDELISATION.md`, `AUDIT_JOUABILITE.md`, `PRINCIPE_JEU_POSITIF.md`, `RYTHME_PROGRESSION.md`, `MONETISATION_GAMIFICATION.md`, `PARITE_SIMCITY_CAPITALISM.md`, `../../docs/LECONS_APPRISES.md`.

## 0. Comment j'ai joué (et ce que je n'ai pas pu mesurer)

- **Joueur novice** : jeu réel `city.html` servi par `python3 -m http.server 8765`, Chromium headless (Playwright), vrais clics souris (1280×720), puis écran tactile 390×844. Parcours : écran « Nouvelle partie » → Round → Baron industriel → première boutique (menu Commerce > Magasins > Petit marché) → fiche du magasin → usine de pain + port (posés par les aides de test) → 200 jours → panneaux Objectifs, Journal, menu. Rechargement de la page pour tester la reprise.
- **Joueur avancé** : un bot industriel (`bot_lib.js`, profil de `bot_round.js`) joue une partie **Libre** (ville de 100 000 habitants, événements actifs) jusqu'au **jour 8 000** (≈ 1 h 40 à vitesse ×1), avec des captures aux jours 3 000 et 8 000 et la lecture du journal. **Limite honnête** : je n'ai pas joué 5 h. Les jours 8 000 à 24 000 sont une extrapolation de la courbe (le rapport `RAPPORT_GAMEPLAY_FIDELISATION.md` mesurait 39 Md$ à 4 h avec 38 Md$ en trésorerie, ce qui est cohérent avec ma pente). Les ressentis d'un humain (ennui, plaisir) sont des **hypothèses** ; seuls les chiffres lus dans le jeu sont **vérifiés**.
- Captures : `docs/journal/captures/suggestions_aaa/` (12 JPEG, nommées dans le texte). Scripts jetables hors dépôt.

### Constats de jeu, tous lus dans le build du jour
| # | Constat (vérifié) | Capture |
|---|---|---|
| a | L'écran « Nouvelle partie » arrive à 3 s ; une fois la caste choisie, **la partie tourne déjà** : « Jour 4 » à la première image, « Jour 7-9 » au premier clic (≈ 1,3 jour par seconde, soit 1 mois = 22 s, 1 an = 90 s). | 01, 02 |
| b | Un clic sur la carte **avant** d'avoir choisi un bâtiment pose un logement (l'outil « Habitat » est présélectionné) : 93 390 $ dépensés par un faux clic. | 02 |
| c | Poser le Petit marché : la trésorerie **monte** de 63 537 $ à la pose (déjà signalé en T9 de `AUDIT_JOUABILITE.md`) sans aucun retour visible ; le HUD passe au rouge « −1 293 puis −2 586 $/mois » pendant que les rayons sont vides (« Rayons 0 / 4 »), titre de la fiche : « audit 1 alerte(s) grave(s) » sans explication. | 03, 04 |
| d | « Mission accomplie », « Jalon de fortune », « Défi réussi » : `say(…, 'gold')` ne va **qu'au journal** (décision de Rémy : « plus rien sur l'écran d'action »). Seul signe à l'écran : un point orange sur l'icône du journal. | 06, 08 |
| e | Jour 83 (usine + port + 1 boutique, 10,4 M$ en caisse) : consigne « Ta trésorerie dort : 10,4 M$ sans emploi. Investis-la. Ouvre un commerce de plus… **Coût : 115 061 $** » (1 % de la caisse). | 06 |
| f | Le panneau Objectifs affiche en même temps : palier (11,6 / 25 M$), rang 6/6, « Mission 5/9 », « Phase 1/4 », « Prochain jalon (≈ 2 min) », un sous-objectif « 58 j restants (≈ 1 min), **pénalité −69 028 $** », plus 8 boutons d'objectif de partie. Le chrono de 90 min et le rang ne sont pas dans le HUD. | 07 |
| g | Journal : **111 entrées au jour 83** (1,3 par jour), « Goulot de production : petite usine perd 25 % pendant 6 jours » répété à chaque cycle ; dans la partie avancée, 257 entrées ne couvrent que **340 jours (≈ 4 min de jeu)** : 13 fois « Les habitants manquent de biens ». | 08 |
| h | Partie avancée (bot) : valeur / **trésorerie** : jour 3 000 : 210 M$ / 83 M$ ; jour 4 224 : 810 M$ / 684 M$ (84 %) ; jour 5 754 : 1,7 Md$ / 1,6 Md$ (95 %) ; **jour 8 000 : 3,0 Md$ / 2,9 Md$ (98 %)**, 3,7 M d'habitants, rang 1/6. La consigne devient : « Très peu de ventes… « Ustensiles de cuisine » (195 /j pour 7 602 /j demandés) ». | 10, 12 |
| i | Décision ignorée : le jeu applique le **pire choix** (`stepEvR`, `ch[1]`) : « Mouvement social restée sans réponse : Refuser (production −25 % pendant 8 jours) », observé **6 fois en 230 jours** (jours 2 734, 2 765, 2 839, 2 901, 2 932, 2 963, soit tous les 31 à 74 jours) avec un bot qui ne répond pas. Sous-objectif manqué : « pénalité annoncée 5 634 818 $ de frais de crise et −5 % sur le cours ». | — |
| j | Sons : `AudioContext` n'existe que dans l'atelier d'usine (bourdonnement, bips), **désactivé par défaut** (« Son : non »). Sur la carte : silence total. L'icône « haut-parleur » en bas de la barre de gauche ouvre les **annonces des concurrents**, pas le son. Chiffres flottants et étincelles (`planFx`) : seulement dans l'atelier. | — |
| k | Aucun cycle jour/nuit, aucune météo, une seule saison dessinée (`SUMMER_TINT`, « saison unique ») sur la carte de la ville ; la saisonnalité n'existe que dans les calendriers de récolte. | — |
| l | Mobile 390 px : le HUD n'affiche que « 10,0 M$ » (ni résultat mensuel ni rang), la consigne prend ≈ 25 % de la hauteur, le Mall fait ≈ 26 % de la largeur à l'ouverture. 0 cible tactile < 44 px, mais 9 textes < 11 px. | 09 |
| m | Accessibilité (1280×720) : 18 textes sur 34 sont sous 12 px (HUD 10,5 px, étiquettes d'outils 11 px) ; rouge/vert seuls pour gagner/perdre ; pas de raccourci de pause (Espace = déplacement de carte) ; focus clavier présent (les onglets et outils se parcourent à la touche Tab). | — |
| n | Partie avancée : étiquettes de commerces et pastilles « ★ +20 % / +32 % » empilées et masquées par les tours (jour 3 000 et 8 000) ; la barre d'outils ne montre que le coût, jamais le retour. | 10, 12 |
| o | Rechargement de la page : la partie reprend **toute seule et en marche** (jour 17 après 8 s de jeu), sans écran « Reprendre » ni résumé. | 11 |
| p | En Round, le bouton ▶▶ est visible mais inactif (infobulle seulement : « vitesse commune »). | — |

## 1. Les 20 suggestions, classées

**Lecture du classement.** Impact = plaisir (P) + lisibilité (L) + profondeur (D) + rétention (R), chacun noté 0 à 3, total sur 12. Coût en points : S = 1 (≤ 1 jour), S+ = 2, M = 3 (2-4 jours), M+ = 4, L = 6 (> 1 semaine). **Score = impact ÷ coût**. Les suggestions marquées ◆ reprennent une cible non traitée du diagnostic du cycle 1 (numéro entre crochets). Les marquées ✋ ont besoin d'une réponse de Rémy (voir `QUESTIONS_POUR_REMY.md`, Q4 à Q8) ; la valeur par défaut s'applique sinon.

| Rang | Id | Suggestion | Axe principal | P | L | D | R | Impact | Coût | Score |
|---:|---|---|---|---:|---:|---:|---:|---:|---|---:|
| 1 | S01 ✋ | Départ en pause, outil neutre, écran « Reprendre » | début de partie | 1 | 1 | 0 | 3 | 5 | S | 5,0 |
| 2 | S02 ◆[6] | Journal regroupé et « bilan du mois » | feedback | 1 | 3 | 0 | 1 | 5 | S | 5,0 |
| 3 | S03 ◆[5] | Rayons remplis à la pose, magasin jamais vide | début de partie | 1 | 2 | 0 | 2 | 5 | S | 5,0 |
| 4 | S04 ◆[2] | Primes de mission en nature, pas en argent | récompenses | 1 | 0 | 2 | 1 | 4 | S | 4,0 |
| 5 | S05 ✋ | Un « moment doré » en scène pour les 5 grands jalons | feedback | 3 | 2 | 0 | 2 | 7 | S+ | 3,5 |
| 6 | S06 ✋ | Trois horizons d'objectifs (maintenant / ce mois / la partie) + ligne de statut | objectifs | 1 | 3 | 1 | 3 | 8 | M | 2,7 |
| 7 | S07 ◆[4] | Conseil de trésorerie à l'échelle de la caisse | progression | 1 | 2 | 3 | 2 | 8 | M | 2,7 |
| 8 | S08 | Caméra d'arrivée et barre « Mes sites » | lisibilité | 2 | 2 | 0 | 1 | 5 | S+ | 2,5 |
| 9 | S09 | Pastille de santé et chiffre flottant sur chaque bâtiment | lisibilité des flux | 2 | 3 | 1 | 1 | 7 | M | 2,3 |
| 10 | S10 ✋ | Décisions : choix par défaut neutre, « toujours ceci », bonnes surprises | événements | 2 | 1 | 2 | 2 | 7 | M | 2,3 |
| 11 | S11 | Bilan de 10 minutes (rythme d'une session de 30 min) | rythme | 2 | 1 | 1 | 3 | 7 | M | 2,3 |
| 12 | S12 ✋ | Palette sonore synthétisée sur la carte (6 sons) | feedback | 3 | 2 | 0 | 1 | 6 | M | 2,0 |
| 13 | S13 | Étiquettes qui se rangent, niveaux bronze / argent / or | lisibilité | 2 | 3 | 0 | 1 | 6 | M | 2,0 |
| 14 | S14 | Rival nommé, visible, annonce 20 jours avant son coup | concurrence | 2 | 1 | 3 | 2 | 8 | M+ | 2,0 |
| 15 | S15 | Mobile : HUD avec résultat et rang, consigne repliable, zoom d'ouverture | interface mobile | 1 | 3 | 0 | 3 | 7 | M+ | 1,75 |
| 16 | S16 ◆[8] | Écran usine « simple » par défaut, « expert » en un clic | maîtrise | 1 | 3 | 1 | 1 | 6 | M+ | 1,5 |
| 17 | S17 | Accessibilité : taille du texte, signes ▲▼, raccourcis, icône du son | accessibilité | 0 | 3 | 0 | 1 | 4 | M | 1,3 |
| 18 | S18 | La ville réagit : foule et trafic suivent les ventes et les promotions | vie de la ville | 3 | 1 | 0 | 1 | 5 | M+ | 1,25 |
| 19 | S19 | Calque « Flux » : qui livre qui, où ça manque | lisibilité des flux | 1 | 3 | 3 | 0 | 7 | L | 1,2 |
| 20 | S20 | Météo et saisons visibles qui bougent l'économie | jour/nuit/météo | 2 | 0 | 2 | 0 | 4 | L | 0,7 |

Les rangs 1 à 4 sont de petits changements d'affichage ou de réglage (trois sont des cibles du diagnostic déjà retenues) : ils passent d'abord, ils préparent le terrain. Les idées les plus **fortes** (impact 7-8) sont S05, S06, S07, S09, S10, S11, S14. **Les cinq meilleures suggestions retenues pour le plan** (hors cibles du diagnostic, meilleur score impact ÷ coût) : **S01, S05, S06, S09, S10**. S14 (rival nommé) et S11 (bilan de 10 minutes) viennent juste après ; S14 attend la réponse de Rémy sur le rythme du Round (Q2).

---

### S01 ✋ — Départ en pause, outil neutre, écran « Reprendre »
**Problème observé.** Une fois la caste choisie, la partie tourne déjà (« Jour 4 » à la première image, « Jour 7-9 » au premier clic, constat a) et un clic sur la carte avant tout choix pose un logement à 93 390 $ (constat b, capture 02). Au rechargement, la partie reprend en marche, sans résumé (constat o, capture 11). Un nouveau joueur lit pendant que le temps file ; un joueur qui revient après une pause n'a aucun repère.
**Proposition.** Démarrer en pause avec un bouton « Commencer », mettre l'outil « Main » par défaut, et afficher à la reprise un écran de 3 lignes (« Tu as laissé : jour N, valeur X, ce qui a changé ») avant de relancer l'horloge.
- Le Round démarre à `S.day = 0`, vitesse 0 ; un bouton « Commencer » lance le chrono des 90 min ; l'outil sélectionné au départ est « Main ».
- Au chargement d'une sauvegarde : pause, carte « Reprendre » avec valeur, trésorerie, rang et les 3 dernières entrées importantes du journal ; ▶ relance.
- Aucune règle de simulation touchée ; l'écran n'apparaît qu'au premier lancement et à chaque rechargement.
**Risques / équilibre.** Aucun effet sur l'économie. Risque : bots et tests qui supposent un démarrage en marche (`startMode` direct, non concerné ; les tests cliquent `data-caste` puis `setSpeed(0)`). Le multijoueur (salle) ne doit pas être mis en pause : écran exclu des parties à plusieurs.
**Test de validation.** Test de page : après `data-caste`, `S.day === 0` jusqu'au clic « Commencer » ; clic sur la carte sans outil ne pose rien ; recharger à `S.day = 120` affiche la carte avec `S.day` identique 5 s plus tard. Mesure humaine : délai entre « caste choisie » et « première boutique posée » inchangé ou plus court.

### S02 ◆[6] — Journal regroupé et « bilan du mois »
**Problème observé.** 111 entrées au jour 83, 1,3 par jour ; le même « Goulot de production » revient à chaque cycle ; en partie avancée 257 entrées ne couvrent que 340 jours (constat g, capture 08). Les événements qui comptent (mission, jalon, rival) se noient. Le diagnostic du cycle 1 mesurait déjà 175 lignes en 240 jours.
**Proposition.** Regrouper les lignes identiques (« Goulot de production ×4 ») et ajouter un « Bilan du mois » unique tous les 30 jours qui remplace les lignes de détail.
- Même texte dans les 30 derniers jours : une seule ligne avec compteur « ×N » et la date du dernier.
- Trois niveaux : Important (mission, jalon, décision, perte > seuil) ; Info (rivaux, ville) ; Bruit (replié par défaut). Le filtre existant (Tout / Économie / Rivaux / Missions / Ville) reste.
- Tous les 30 jours, une ligne « Mois N : résultat X, valeur Y, rang Z, ce qui a bougé le plus » ; la mémoire passe d'environ 250 à 400 entrées (cap de sauvegarde `S.jr`).
**Risques / équilibre.** Affichage seulement. Risque : perdre une information que le joueur cherchait ; garder l'accès « Tout (détail) ». Compatibilité sauvegarde : champ facultatif.
**Test de validation.** Lignes visibles par 100 jours (hors filtre « détail ») : de ≈ 130 à ≤ 40 sur le parcours du jour 83 ; test : 4 « Goulot » en 15 jours donnent 1 ligne « ×4 » ; aucune entrée de niveau Important perdue (comparaison des `S.jr` avant / après).

### S03 ◆[5] — Rayons remplis à la pose, magasin jamais vide
**Problème observé.** Un Petit marché posé a 0 rayon sur 4 ; le HUD passe au rouge (−1 293 puis −2 586 $/mois) et le nouveau joueur ne sait pas pourquoi (captures 03, 04). La consigne « Remplis les rayons… » est juste (cycle 1, changement 2B) mais ajoute 4 clics pour rien. Le titre de la fiche dit « audit 1 alerte(s) grave(s) ».
**Proposition.** À la pose, remplir automatiquement les rayons avec les meilleurs produits disponibles (bouton existant « Remplir »), et le dire en une ligne modifiable.
- À la pose d'un commerce : appeler le même code que « Remplir » ; bandeau de fiche « Rayons remplis pour toi — Modifier ».
- Si rien n'est disponible (aucun fournisseur) : l'état « vide » reste, avec la cause en clair ; le titre « audit… alerte(s) grave(s) » devient la phrase de l'alerte.
- Réglage « Remplir à la pose » dans Réglages, activé par défaut, ancien comportement en un clic.
**Risques / équilibre.** Un magasin rempli d'office peut importer cher (commande au port) : le remplissage reprend les règles actuelles (marché local, fournisseur automatique). Mesurer le résultat mensuel du premier magasin (aujourd'hui −5 240 $/mois jusqu'au remplissage, cycle 1).
**Test de validation.** Banc : Petit marché posé, 30 jours : rayons > 0 immédiatement, résultat mensuel ≥ 0 au jour 30 (avant : négatif) ; nombre de magasins « noshelf » après 30 jours : 100 % → 0 %. Aucun nouvel échec des tests base.

### S04 ◆[2] — Primes de mission en nature
**Problème observé.** 4 missions = 2,05 M$ en 240 jours (20 % du capital de 10 M$) contre ≈ 0,26 M$ de gains d'exploitation ; « 25 % de part de marché » paie +1,2 M$ au jour 2 sans vente (cycle 1, diagnostic §2). `RYTHME_PROGRESSION.md` promettait pourtant « aucune récompense n'est de l'argent ».
**Proposition.** Payer les missions en Diamants, crédits de labo et jetons (déjà existants), et ne compter la part de marché que sur les ventes réelles.
- `MISSIONS` : `r` (argent) → récompense non monétaire équivalente ; part de marché : seuil sur les ventes de magasin des 30 derniers jours.
- Réponse A de la question n°1 en attente : garder une petite prime (≤ 2 % de la valeur) pour les 2 premières missions seulement, si Rémy veut un départ généreux.
- Les anciennes sauvegardes gardent leurs missions déjà réclamées.
**Risques / équilibre.** Baisse de la trésorerie du novice (−2 M$ sur 240 jours) : le Round « normal » est déjà à 10 M$ ; vérifier avec `bot_round.js` que le rang initial 6/6 ne s'aggrave pas et que le jour de victoire des bots ne bouge pas de plus de 5 %.
**Test de validation.** Trésorerie au jour 42 (14,5 M$ aujourd'hui) ; test : une mission validée ne crédite plus `S.cash` ; `sim_batch` 6 castes, 1 graine : valeur au jour 360 à ± 5 %.

### S05 ✋ — Un « moment doré » en scène pour les 5 grands jalons
**Problème observé.** La première usine qui produit, le premier mois positif, le passage d'un palier, la mission majeure : rien à l'écran, seulement un point orange sur l'icône du journal (constat d, capture 06). Aucun chiffre flottant, aucune étincelle sur la carte (constat j). Le plaisir immédiat d'un jeu AAA (« j'ai posé, ça sonne, ça brille ») est absent de la carte.
**Proposition.** Pour 5 événements seulement, afficher 3 secondes une plaque dorée en haut de l'écran (une ligne, une icône), non bloquante, masquable.
- Événements : première boutique ouverte, première usine qui produit, premier mois net > 0, palier de fortune ×2 / ×5 / ×10, mission de fin de chaîne. Au plus un « moment » par 60 s de jeu ; sinon file d'attente de 1.
- Même plaque réutilisée (aucun asset) : texte + montant ; la ligne complète reste au journal.
- Interrupteur « Moments dorés » dans Réglages ; hors Round compétitif en multi : coupé.
**Risques / équilibre.** Contredit une décision de Rémy (« plus rien sur l'écran d'action »), d'où la question Q4 : la version proposée est **limitée à 5 jalons**, jamais à un message d'info. Risque de bruit : plafond d'un moment par minute.
**Test de validation.** Test : sur un parcours de 240 jours, ≤ 6 plaques ; chacune correspond à une entrée `jr` de classe « gold » ; aucune ne recouvre un bouton (mesure de boîtes). Mesure humaine : 5 testeurs, « qu'as-tu accompli à l'instant ? » répondu juste dans les 3 s (cible ≥ 4/5).

### S06 ✋ — Trois horizons d'objectifs et une ligne de statut
**Problème observé.** Sept sources d'objectifs concurrentes : la consigne, le palier, la mission 5/9, la phase 1/4 avec son prochain jalon, le sous-objectif à pénalité (dans le panneau, **5 blocs visibles**), le défi des 30 jours et le duel du mois (au journal) ; rien dans le HUD sauf la consigne ; le chrono de 90 min et le rang sont cachés ; « 58 j restants (≈ 1 min), pénalité −69 028 $ » mélange jours et minutes (constat f, capture 07). Un joueur ne sait pas ce qui compte maintenant.
**Proposition.** Un seul bloc à trois lignes : **Maintenant** (la consigne actuelle), **Ce mois** (le défi ou sous-objectif, en minutes réelles), **La partie** (palier, rang et chrono), et une ligne de statut optionnelle dans le HUD.
- Panneau Objectifs : en haut, les 3 lignes ; le reste (mission, phase, duel, jalons) sous « Détail » replié. Durées partout en minutes (« ≈ 1 min ») avec les jours entre parenthèses.
- Ligne de statut (HUD, masquable) : « Rang 6/6 · 87:12 restantes · Palier 11,6 / 25 M$ » ; visible seulement en Round.
- Une pénalité annoncée est affichée **dès le début** du sous-objectif (aujourd'hui seulement au bas du panneau).
**Risques / équilibre.** Touche « l'interface sobre » : la ligne est un choix de Rémy (Q8). Pas de changement de règle. Risque : confusion avec « Prochaine étape » (une seule des deux lignes sur mobile).
**Test de validation.** Test : en Round, le panneau Objectifs rend ≤ 3 lignes sans clic ; aucun texte ne mêle « j » et « min » sans la conversion ; mesure DOM du nombre de blocs d'objectifs visibles (aujourd'hui 5, plus la consigne).

### S07 ◆[4] — Conseil de trésorerie à l'échelle de la caisse
**Problème observé.** « Ta trésorerie dort : 10,4 M$. Investis-la. Ouvre un commerce de plus… Coût : 115 061 $ » : le conseil propose 1 % de la caisse (constat e, capture 06) ; en partie avancée la caisse atteint 98 % de la valeur (3 Md$ au jour 8 000, constat h) et le conseil devient « Très peu de ventes pour « Ustensiles de cuisine » ». Le novice stagne (+2 % en 7 mois dans le diagnostic) et le joueur avancé n'a plus aucun but financier.
**Proposition.** Quand la trésorerie dépasse 50 % de la valeur, proposer le **plus gros investissement rentable déjà possible**, chiffré (coût, résultat mensuel, retour), proportionné à la caisse.
- Calculer sur les cartes déjà évaluées (`bestShop`, devis « Fabriquer », chaîne principale, agrandissement) : retenir l'option au meilleur retour dont le coût ≥ 10 % de la caisse ; si aucune, dire laquelle manque.
- Au-delà de 1 Md$ : proposer des rachats de rivaux, des levées de palier ou des filiales (mécaniques existantes), pas un magasin.
- Une seule phrase : « Investis 4,2 M$ dans X : +310 k$/mois, retour 13 mois. »
**Risques / équilibre.** Ne pas pousser un investissement qui détruit la valeur (leçon 17 : un verdict faux est pire que pas de verdict) : afficher « estimation » et recouper avec `facCash`. Équilibrage : un joueur qui suit toujours le conseil ne doit pas battre le bot « bon ».
**Test de validation.** Trésorerie/valeur au jour 240 (0,90 aujourd'hui) ≤ 0,6 pour un joueur qui suit le conseil, valeur au jour 240 > 13 M$ (12,3 M$ aujourd'hui) ; test : coût proposé ≥ 10 % de la caisse quand elle dort ; écart estimation / réel à 60 jours ≤ ± 25 %.

### S08 — Caméra d'arrivée et barre « Mes sites »
**Problème observé.** Après avoir posé la boutique, l'usine et le port (jour 200, capture 06), l'écran montre toujours le centre-ville : l'usine et le port, loin au bord de la carte, ne sont jamais vus. Un novice peut oublier qu'il en possède une.
**Proposition.** Après un chantier terminé ou une première production, recentrer la caméra 1,2 s sur le bâtiment puis revenir, et ajouter une barre de raccourcis « Mes sites » (siège, port, usines, fermes).
- Animation sautable (clic ou touche), réglage « Suivre mes chantiers » activé par défaut, une fois par bâtiment.
- Barre : jusqu'à 6 icônes dans le HUD déplié, clic = `centerOn()` (existe déjà).
- Rien pendant un geste de pose du joueur.
**Risques / équilibre.** Aucun effet économique. Risque : le zoom automatique agace un joueur qui construit en série (désactivé s'il pose un bâtiment dans les 10 s).
**Test de validation.** Test : `cam` change après la fin d'un chantier et revient ; la barre liste les sites possédés ; zéro erreur console ; mesure humaine : « où est ton usine ? » trouvée en < 5 s (aujourd'hui non mesuré, hypothèse : > 20 s).

### S09 — Pastille de santé et chiffre flottant sur chaque bâtiment
**Problème observé.** Pour savoir si une usine ou un magasin gagne de l'argent, il faut ouvrir la fiche ou « Mes établissements » (cycle 1 : « le verdict se lit en 3 clics »). La carte ne dit rien. Les étiquettes ne montrent que le nom et un « ★ +20 % » inexpliqué (capture 10).
**Proposition.** Un point de couleur (vert / ambre / rouge) sur l'étiquette de chaque bâtiment du joueur, et un chiffre flottant « +1 240 $/j » quand le signe change ou à l'ouverture.
- Source : le verdict en cash du cycle 1 (`facCash`) pour les usines ; `c.profit` pour les autres ; seuils fixes ±3 %.
- Chiffre flottant : 2 s, au plus 3 simultanés, au changement de signe ou clic sur la pastille.
- Réglage « Pastilles » (Réglages) ; pastille absente tant que le bâtiment n'a pas produit un jour.
**Risques / équilibre.** Un verdict faux est pire que rien : réutiliser **uniquement** les chiffres validés par les relectures du cycle 1 (écart < 5 % avec `S.fin`). Surcharge visuelle : voir S13. Perf : les étiquettes sont déjà dessinées à chaque image.
**Test de validation.** Test : pour 5 usines réelles (pain, outillage, T-shirts, jouets en bois, console) la couleur = signe du résultat net du jeu ; 0 pastille rouge sur une usine qui gagne ; temps pour repérer l'usine qui perd (capture avant / après) : de 3 clics à 0.

### S10 ✋ — Décisions : choix par défaut neutre, « toujours ceci », bonnes surprises
**Problème observé.** Une décision sans réponse applique le **pire** choix (constat i) ; le mouvement social se représente tous les 31 à 74 jours dans ma partie (6 fois en 230 jours, avec un bot qui ne répond jamais) : une corvée toutes les 25 à 55 secondes pour un humain, qui perd en plus 25 % de production s'il tarde. (Non mesuré : la fréquence quand le joueur répond.) Sur les 10 événements du jeu (`EVENTS`), 3 sont positifs seulement ; aucune « bonne surprise » (le principe positif de Rémy).
**Proposition.** Une décision ignorée applique le choix **neutre** (le moins coûteux), le joueur peut cocher « toujours faire ceci », et 4 petites bonnes surprises (texte + effets existants) équilibrent la liste.
- Marquer dans chaque `EVENTS[i].ch` le choix par défaut (neutre) ; `stepEvR` applique celui-ci, jamais le plus mauvais.
- Case « Toujours ceci pour ce type d'événement » mémorisée (liste de réglages), effaçable.
- 4 surprises réutilisant `addMod` et `S.pb` : « un client fidèle recommande ta marque » (demande +8 % sur une famille, 10 j), « visite d'un investisseur », « article de presse », « un rival bute sur une pénurie » : aucun nouveau produit ni bâtiment.
**Risques / équilibre.** Rend le jeu plus facile pour le joueur distrait ; compenser en gardant les mêmes montants pour le choix explicite. Les surprises doivent rester rares (≤ 1 par 120 jours) pour garder du sens. Vérifier par `sim_batch` que la valeur moyenne ne dérive pas de plus de 3 %.
**Test de validation.** Test : une décision ignorée applique le choix neutre sur les 10 événements ; la case « toujours » ne redemande plus ; part des tirages positifs ≥ 40 % sur 3 600 jours (3 événements sur 10 dans la liste aujourd'hui, avant pondération des raretés) ; aucune dérive de valeur > 3 %.

### S11 — Bilan de 10 minutes (rythme d'une session de 30 minutes)
**Problème observé.** Le rythme d'une session est celui des journaux de 3,5 min (constat g) ; les jalons de fortune sont espacés de 8 à 13 minutes (`MONETISATION_GAMIFICATION.md` §6.3) et le joueur n'a ni point d'arrêt naturel, ni résumé. Pour les joueurs qui jouent 30 minutes, rien ne dit « tu peux t'arrêter, voici ce que tu as fait ».
**Proposition.** Toutes les 10 minutes de jeu, pause automatique d'un écran de bilan : trois chiffres, un acquis, une recommandation, boutons « Continuer » / « Quitter proprement ».
- Chiffres : valeur (variation), résultat mensuel, rang ; acquis : la meilleure décision du bloc (plus gros gain) ; recommandation : la consigne S07.
- Désactivable ; pas en multijoueur ; reprend la logique de l'écran « Reprendre » de S01.
- Sauvegarde déclenchée au bilan.
**Risques / équilibre.** Interrompt un joueur dans le flux : bouton « Continuer » par défaut actif, 10 s max avant de reprendre seul, ou jamais (choix de Rémy). Aucune récompense chiffrée.
**Test de validation.** Test : 3 bilans en 30 min simulées, chacun < 1 s de rendu ; mesure humaine : « sais-tu ce que tu as accompli ? » ≥ 4/5 ; durée de session médiane (télémétrie locale existante) +15 % sur 10 testeurs (hypothèse).

### S12 ✋ — Palette sonore synthétisée sur la carte (6 sons)
**Problème observé.** Le jeu est muet sur la carte (constat j) ; le son n'existe que dans l'atelier, désactivé par défaut. L'icône « haut-parleur » de la barre de gauche mène aux annonces des concurrents, pas au son : un joueur qui cherche le volume se trompe. Un jeu AAA sans retour sonore perd la moitié du plaisir de chaque action.
**Proposition.** Six sons générés en code avec WebAudio (aucun fichier), volume bas, commande unique dans la barre.
- Sons : pose (choc sourd), chantier terminé (carillon court), mois positif (pièce), alerte (deux notes), moment doré (accord), erreur (note grave courte). Ambiance de ville très discrète, optionnelle.
- Réutilise `sfxInit` / `sfxBeep` ; actif après le premier clic (règle des navigateurs), volume 30 %, coupure en un clic ; l'icône du haut-parleur devient « Son », les annonces rejoignent la cloche.
- Pause si l'onglet est masqué ; respect de `prefers-reduced-motion` (pas de sons répétés).
**Risques / équilibre.** Sons agaçants à la 500e pose (limiter à 1 par seconde par type) ; aucun effet économique. Question Q5 : actif par défaut ou non.
**Test de validation.** Test : chaque événement déclenche exactement un son ; aucun son quand le son est coupé ; mémoire audio stable sur 30 min (pas de fuite de nœuds) ; mesure humaine : « les actions sont-elles satisfaisantes ? » (échelle 1-5) +1 point.

### S13 — Étiquettes qui se rangent, niveaux bronze / argent / or
**Problème observé.** Au jour 3 000 et 8 000, les étiquettes (PHARMACIE, BOUTIQUE DE MODE, MAISON DU NUMÉRIQUE) et les pastilles « ★ +32 % » se chevauchent et disparaissent derrière les tours (captures 10, 12). Aucune étiquette ne dit le niveau de maîtrise d'un bâtiment.
**Proposition.** Une seule étiquette par îlot à grande distance, une étiquette détaillée au zoom, et un contour bronze / argent / or selon le niveau, la marge et l'absence de rupture.
- Au dézoom : regrouper (« 4 pharmacies ») ; au zoom : étiquette individuelle avec contour de niveau.
- Contour : bronze (niveau 1-2), argent (3-4), or (5, ou 120 jours sans rupture). Couleurs doublées d'une forme (1-3 traits) pour l'accessibilité.
- Priorité d'affichage : bâtiments du joueur d'abord, puis rivaux, puis ville.
**Risques / équilibre.** Aucun effet économique ; attention à la perf (regroupement spatial par image). Cohérence avec S09 (pastille de santé).
**Test de validation.** nombre de paires d'étiquettes qui se recouvrent au jour 8 000 (mesure DOM ou `audit_overlap.js`) divisé par 5 ; test : le regroupement ne perd aucune étiquette du joueur ; capture avant / après au même zoom.

### S14 — Rival nommé, visible, annonce 20 jours avant son coup
**Problème observé.** Les rivaux n'existent que dans des phrases du journal (« Atlas Promotion rase et reconstruit plus haut », « Novatek Labs dépose de nouveaux brevets ») et une liste de classement ; en Round le joueur est 6/6 au départ puis 1/6 sans avoir vu un rival agir. Le « Duel du mois » existe mais n'apparaît qu'au journal. Aucun contre-jeu : on subit ou on ignore (« le rival gagne en influence »).
**Proposition.** Désigner un rival (le plus proche en valeur) avec une pastille dans le HUD et annoncer ses 2 types de coups 20 jours avant, avec une réponse possible.
- Pastille : « Atlas −2,1 M$ » (écart signé, flèche de tendance) ; clic = fiche du rival.
- Annonce : « Atlas prépare une offensive de prix sur Produits de base dans ≈ 20 j » : réponse (préparer un stock, baisser un prix, ignorer) ; mêmes effets que `EVENTS.rival`.
- Respect de `PRINCIPE_JEU_POSITIF.md` : l'offensive crée de la valeur (meilleur prix), ne détruit pas ; ne jamais annuler un joueur.
**Risques / équilibre.** Ne pas durcir les rivaux sans mesure (question Q2 sur le rythme du Round) ; le bot « bon » doit rester ≥ rang 1/6 en Round normal.
**Test de validation.** Test : l'annonce précède l'effet de 20 ± 2 jours ; `bot_round.js` PROFILE=bon : rang final inchangé (±1) ; mesure humaine : « qui est ton rival ? » juste à 5/5 après 10 min.

### S15 — Mobile : HUD avec résultat et rang, consigne repliable, zoom d'ouverture
**Problème observé.** Sur 390 px le HUD ne montre que « 10,0 M$ » (pas de résultat mensuel, pas de rang), la consigne occupe ≈ 25 % de la hauteur, le Mall ne fait que ≈ 26 % de la largeur à l'ouverture (capture 09). 9 textes font moins de 11 px.
**Proposition.** HUD mobile compact (valeur, résultat mensuel, rang), consigne repliée en une puce après 5 s, zoom initial qui cadre le Mall à ≈ 60 % de la largeur.
- Une ligne : « 10,0 M$ · +61 k$/mois · 6/6 » ; la consigne se réduit à « ▸ Prochaine étape » (toucher pour déplier).
- Zoom d'ouverture adapté à la largeur ; pincer pour zoomer, double-toucher pour recentrer.
- Texte minimum 12 px sur mobile ; zones tactiles ≥ 44 px (déjà vrai, à garder).
**Risques / équilibre.** Aucun effet sur l'économie ; ne pas casser le test mobile existant (t103). Risque d'encombrer : un seul bloc compact.
**Test de validation.** t103 (390 px) vert ; mesure : surface de carte libre ≥ 65 % ; 0 texte < 12 px sur les écrans d'accueil ; capture avant / après sur iPhone 390×844.

### S16 ◆[8] — Écran usine « simple » par défaut, « expert » en un clic
**Problème observé.** L'écran usine affiche ≈ 24 commandes à 1280×720 ; l'action principale « Ouvrir le catalogue » est une ligne minuscule ; les panneaux Achats et Fabrication se chevauchent (diagnostic cycle 1, cible 8).
**Proposition.** Vue « simple » à 8 commandes (produit, verdict, ventes, agrandir, fermer…) par défaut ; le reste derrière « Expert », dévoilé automatiquement après la première usine rentable.
- Simple : le verdict en cash (cycle 1), 1 bouton principal par état (choisir un produit, remplir, agrandir), 3 vues caméra ; Expert = l'écran d'aujourd'hui.
- Choix mémorisé par joueur ; « Expert » proposé au 3e bâtiment.
- Aucune fonction supprimée.
**Risques / équilibre.** Les testeurs actuels (`t12_usine_immersive`, `t100`) supposent des boutons présents : adapter sans affaiblir les assertions. Risque : cacher un réglage utile aux joueurs avancés (mémoire du choix).
**Test de validation.** Mesure DOM : commandes visibles ≤ 12 en vue simple, 0 chevauchement (`ui_audit.js`), temps pour « choisir un produit » ≤ 3 clics ; aucun nouvel échec des tests base.

### S17 — Accessibilité : taille du texte, signes ▲▼, raccourcis, icône du son
**Problème observé.** 18 textes sur 34 sous 12 px (constat m) ; rouge / vert seuls pour gagner / perdre ; pas de raccourci de pause ; l'icône du haut-parleur n'est pas le son (constat j).
**Proposition.** Réglage « Taille du texte » (Normal / Grand), signes ▲ ▼ à côté de chaque chiffre coloré, raccourcis P (pause), 1 / 2 (vitesses), et un libellé clair sur l'icône du haut-parleur.
- Grand : échelle racine ×1,2 ; Normal minimum 12 px.
- ▲ / ▼ ajoutés partout où une couleur seule donne le signe (HUD, panneaux).
- Raccourcis listés dans l'aide « ? » ; ne pas entrer en conflit avec Espace (déplacement).
**Risques / équilibre.** Mises en page à ré-auditer (`ui_audit.js`) ; aucun effet sur l'économie.
**Test de validation.** Test : aucun texte < 12 px en Normal ; chaque chiffre rouge / vert a un signe textuel ; P bascule la pause ; audit de contraste ≥ 4,5:1 sur HUD et fiches.

### S18 — La ville réagit : foule et trafic suivent les ventes et les promotions
**Problème observé.** Les passants et voitures de la ville sont décoratifs ; une promotion, une grève ou une récession ne se voient pas dans les rues (une foule existe aux abords du Mall, `mbFoule`, mais elle ne dépend pas de ce que fait le joueur ailleurs).
**Proposition.** Faire dépendre la densité de passants et de voitures devant chaque commerce de sa fréquentation réelle (déjà calculée), avec les sprites existants.
- Densité = f(fréquentation du jour) devant les magasins du joueur ; rue vide en récession, foule en promotion ou en boom.
- Plafond de sprites par image (perf) et désactivation sur mobile faible.
- Aucun nouveau sprite : on réutilise l'atlas de foule existant.
**Risques / équilibre.** Perf, lisibilité (ne pas masquer les étiquettes). Hypothèse : le plaisir vient de la causalité (je lance une promotion, la foule arrive).
**Test de validation.** Mesure : images par seconde au jour 3 000 ≥ 90 % de l'actuel ; test : promotion active → densité > normale (comptage de sprites) ; test A/B humain : « ta ville te répond-elle ? » +1 point.

### S19 — Calque « Flux » : qui livre qui, où ça manque
**Problème observé.** Les calques de carte (`LYR_MENU`) montrent la population, la richesse, la demande, la concurrence, le foncier, la fréquentation, les emplois et la **logistique** (distance au port ou au marché) ; aucun ne montre **qui livre qui**. Dans le diagnostic du cycle 1, l'écran Chaîne disait « Goulots 1 » quand la fiche disait « Aucun goulot » ; le joueur ne voit ni le trajet d'une matière ni l'endroit où elle manque.
**Proposition.** Un calque « Flux » qui trace les liaisons fournisseur → usine → magasin, épaisseur selon le volume, tronçons rouges quand le flux est coupé.
- Données existantes (`facGraph`, `c.inLoc`, `S.locSold`) : arêtes par produit sélectionné ; choix du produit dans une liste.
- Rendu : lignes sur la carte, cohérentes avec les routes déjà tracées ; légende de 3 couleurs (OK, limité, coupé).
- Un clic sur un tronçon rouge ouvre la fiche du maillon limitant.
**Risques / équilibre.** Coût élevé (L) : le graphe de flux doit être juste (leçon 17 : un chiffre faux est pire que rien ; la chaîne du cycle 1 a été rejetée deux fois avant d'être exacte). Faire un premier jet sur les chaînes courtes (pain, outillage).
**Test de validation.** Test : pour 5 chaînes réelles, les arêtes tracées = les liaisons de `facGraph` ; un maillon coupé apparaît en rouge ; recalcul indépendant des volumes à ± 5 % ; mesure humaine : trouver le goulot d'une chaîne cassée en < 30 s (aujourd'hui non mesuré).

### S20 — Météo et saisons visibles qui bougent l'économie
**Problème observé.** Aucun cycle jour / nuit, aucune météo, une seule saison dessinée (constat k) ; l'année de 120 jours n'a aucun reflet sur la carte, alors que les récoltes sont bien saisonnières (`seasonMult`, `agShift`).
**Proposition.** Une teinte de saison et une météo légère (pluie, canicule, gel) posées sur la carte, avec des effets modestes sur des mécaniques existantes.
- Saisons : 4 teintes sur `SUMMER_TINT` selon `S.day % YEAR_D` ; météo du mois tirée par hash déterministe (pas d'appel à `rnd()`).
- Effets de ± 2 à 4 % sur la demande de familles existantes (boissons en canicule, énergie en gel) et sur la production solaire (existant) ; jamais punitif.
- Cycle jour / nuit seulement cosmétique (lampadaires du Mall existants), non lié à l'économie.
**Risques / équilibre.** Priorité 6 de `PRIORITES.md` (cosmétique) : à ne faire que si tout le reste est sain. Éviter le bruit visuel et la perte de lisibilité des flux.
**Test de validation.** Test : même graine, météo identique avec et sans interface ; économie à ± 1 % ; FPS ≥ 90 % de l'actuel ; t05 (sauvegarde) vert.

---

## 2. Plan des cycles 2 à 6 de la boucle gameplay

Rappel des règles (`BOUCLE_GAMEPLAY.md`) : une amélioration à la fois, jamais plus de 3 changements numérotés par cycle, mesure avant / après, relecteur indépendant qui remesure, aucun push, aucun asset. **Je lis « un changement par cycle » comme « un changement à la fois dans le cycle »** : le cycle 1 comptait cinq changements numérotés ; ici chaque cycle en contient deux ou trois, chacun avec son test, sa relecture et son commit. Total : **12 changements** = les **7 cibles du diagnostic non traitées** (primes, trésorerie dormante, bruit du journal, magasin vide, écran usine, équilibre boutiques / chaînes, rythme du Round) + **les 5 meilleures suggestions** (S01, S05, S06, S09, S10).

| Cycle | Changement | Origine | Dépend de | Mesure principale (avant → cible) |
|---|---|---|---|---|
| **2** — « Le départ ne coûte pas » | 2.1 Primes de mission en nature | diag. [2] = S04 | Q1 (défaut A) | trésorerie jour 42 : 14,5 M$ → ≈ 10,5-11 M$ |
| | 2.2 Rayons remplis à la pose | diag. [5] = S03 | — | résultat du 1er magasin au jour 30 : −5 240 $/mois → ≥ 0 |
| | 2.3 Journal regroupé + bilan du mois | diag. [6] = S02 | — | lignes par 100 jours : ≈ 130 → ≤ 40 |
| **3** — « Savoir où on va » | 3.1 Départ en pause + écran « Reprendre » | S01 | Q7 (défaut A) | `S.day = 0` à la 1re interaction ; reprise identique |
| | 3.2 Trois horizons + ligne de statut | S06 | Q8 (défaut A) | blocs d'objectifs visibles : 5 → 3 |
| | 3.3 Conseil de trésorerie à l'échelle | diag. [4] = S07 | — | trésorerie / valeur j240 : 0,90 → ≤ 0,6 |
| **4** — « Ça répond » | 4.1 Moment doré (5 jalons) | S05 | Q4 (défaut A) | ≤ 6 plaques sur 240 jours ; compréhension 4/5 |
| | 4.2 Pastille de santé + chiffre flottant | S09 | — | clics pour lire une perte : 3 → 0 |
| **5** — « Équilibre et équité » | 5.1 Équilibre boutiques / chaînes | diag. [9] | — | Boutique de mode −119 % → ≥ +10 % ; pain complet −5 % → ≥ +12 % |
| | 5.2 Décisions neutres + « toujours ceci » + surprises | S10 | Q6 (défaut A) | part des tirages positifs 3/10 dans la liste → ≥ 40 % ; 0 « pire choix » par défaut |
| **6** — « Écran et durée » | 6.1 Écran usine simple / expert | diag. [8] = S16 | — | commandes visibles : ≈ 24 → ≤ 12 |
| | 6.2 Rythme du Round | diag. [10] | Q2 (défaut B : pas avant d'avoir aidé le novice) | jour de victoire du bot « bon » : 2 068 / 7 200 → 3 600-4 500 si A |

### Détail des changements (hypothèse, périmètre, acceptation)

**Cycle 2 — « Le départ ne coûte pas ».** Trois changements d'argent et de bruit, petits et testables avec les bancs existants.
- **2.1 Primes en nature.** *Hypothèse :* si les missions ne paient plus d'argent et si la part de marché ne compte que les ventes réelles, la trésorerie au jour 42 tombe de 14,5 M$ à ≈ 10,5-11 M$ sans changer le jour de victoire des bots de plus de 5 %. *Périmètre :* `MISSIONS`, `MISSION_K`, interrupteur d'ancien comportement. *Acceptation :* test « une mission ne crédite plus `S.cash` » ; `bot_round` bon / casual : jour de victoire ± 5 % ; `sim_batch` 6 castes ± 5 % à j360 ; relecteur recalcule la trésorerie sur 3 graines. *Si Rémy répond C :* ne pas faire.
- **2.2 Rayons à la pose.** *Hypothèse :* le remplissage à la pose ramène les magasins « noshelf » de 100 % à 0 % et le résultat du 1er magasin à ≥ 0 au jour 30. *Périmètre :* `place` des commerces, réglage « Remplir à la pose » (défaut oui). *Acceptation :* banc `bench_magasins` : EBITDA identique pour un magasin rempli à la main ; test d'absence de magasin vide non voulu ; capture de la fiche.
- **2.3 Journal.** *Hypothèse :* regrouper les doublons et faire un bilan mensuel divise par ≥ 3 les lignes visibles. *Périmètre :* `jrPush`, rendu du panneau, cap `S.jr` (sauvegarde facultative). *Acceptation :* lignes / 100 jours ≤ 40 (mesure sur le parcours du jour 83 et sur une partie de 3 000 jours) ; aucune entrée « Important » perdue (diff des `S.jr`).

**Cycle 3 — « Savoir où on va ».** Trois changements de lisibilité du début et du milieu de partie.
- **3.1 Pause de départ.** *Hypothèse :* démarrer en pause avec l'outil « Main » supprime les faux clics (0 logement posé par erreur) et donne un repère à la reprise. *Acceptation :* tests de page (jour 0, clic neutre, reprise) ; le multijoueur exclu ; relecteur essaie de casser (rechargement en plein événement, onglet masqué).
- **3.2 Trois horizons.** *Hypothèse :* trois lignes au lieu de cinq blocs visibles (sept sources en tout). *Acceptation :* mesure DOM ; conversions jours → minutes testées ; pénalité affichée dès le début du sous-objectif ; pas de changement de règle.
- **3.3 Trésorerie à l'échelle.** *Hypothèse :* proposer un investissement ≥ 10 % de la caisse réduit la trésorerie dormante de 0,90 à ≤ 0,6 de la valeur au jour 240. *Périmètre :* `nextStep` règle 5 et `coach.ways`, sans nouvelle règle d'économie ; estimation recoupée avec `facCash` (leçon 17). *Acceptation :* écart estimation / réel à 60 jours ≤ ± 25 % ; bot qui suit le conseil ne bat pas le bot « bon ».

**Cycle 4 — « Ça répond ».** Deux changements de retour visuel, derrière un interrupteur.
- **4.1 Moment doré.** *Hypothèse :* 5 plaques par partie suffisent à donner le plaisir de l'accomplissement sans bruit. *Acceptation :* ≤ 6 plaques sur 240 jours ; boîtes de la plaque jamais sur un bouton ; test d'interrupteur ; relecteur humain de 5 captures « avant / après ».
- **4.2 Pastille de santé.** *Hypothèse :* un point coloré sur l'étiquette supprime les 3 clics de lecture. *Acceptation :* couleur = signe de `S.fin` sur 5 usines (pain, outillage, T-shirts, jouets en bois, console) ; 0 faux rouge ; perf (images par seconde) ≥ 90 %.

**Cycle 5 — « Équilibre et équité ».** Un changement d'équilibre mesuré, un changement de décisions.
- **5.1 Équilibre boutiques / chaînes.** *Hypothèse :* ajuster les profils de rentabilité des boutiques déficitaires (Boutique de mode −119 %, Pharmacie −6 %, Maison et déco −7 %) et la ferme de blé (−7 043 $/j) sans toucher aux familles qui marchent (Numérique, Luxe, Brico) ramène la chaîne du pain de −5 % à ≥ +12 %. *Périmètre :* **valeurs de réglage seulement** (`PROFILE`, prix de gros), ancien comportement derrière un interrupteur. *Acceptation :* `bench_magasins`, `chain_audit bread 120`, t65 (équilibre) amélioré, `sim_batch` 6 castes : aucune caste ne bascule de plus de 15 % ; relecteur remesure sur 3 graines.
- **5.2 Décisions.** *Hypothèse :* choix neutre par défaut + « toujours ceci » + 4 surprises rendent le jeu plus juste et plus positif. *Acceptation :* voir S10 ; dérive de valeur ≤ 3 % ; part des tirages positifs ≥ 40 %.

**Cycle 6 — « Écran et durée ».**
- **6.1 Écran usine simple / expert.** *Hypothèse :* ≤ 12 commandes en vue simple sans perdre de fonction. *Acceptation :* mesure DOM, `ui_audit.js`, tests `t12_usine_immersive` et `t100` adaptés sans affaiblir une assertion.
- **6.2 Rythme du Round.** *Hypothèse :* seulement si Rémy répond A à la question n°2 ; sinon le cycle est consacré à une relecture globale (tests complets, bots) et à la mise à jour de `base_tests_cycle1.md`. *Périmètre :* niveau et vitesse de montée des rivaux, paliers ; **pas** de plafond sur le joueur. *Acceptation :* `bot_round` bon / casual / lent : jour de victoire 3 600-4 500 ; novice : valeur à j240 > 13 M$.

### File d'attente (cycles 7 et suivants, dans l'ordre)
1. S11 Bilan de 10 minutes · 2. S08 Caméra d'arrivée et « Mes sites » · 3. S12 Palette sonore (après Q5) · 4. S15 Mobile · 5. S13 Étiquettes rangées + niveaux · 6. S14 Rival nommé · 7. S17 Accessibilité · 8. S19 Calque « Flux » · 9. S18 La ville réagit · 10. S20 Météo et saisons.

### Garde-fous communs aux 12 changements
- Chaque changement : test qui échoue avant et passe après (leçon 18), aucune assertion affaiblie, base d'échecs de `docs/journal/base_tests_cycle1.md` inchangée.
- Un verdict ou un conseil chiffré est recoupé avec `S.fin` ; un chiffre faux est retiré (leçon 17).
- Relecteur différent de l'implémenteur ; trois rejets de suite : pause et question dans `QUESTIONS_POUR_REMY.md` (leçon 19).
- Compatibilité des sauvegardes : champs facultatifs ; ancien comportement derrière un interrupteur dès qu'une valeur change fortement.

## 3. Ce qui reste hors de portée de cette passe
- Rétention réelle (J1 / J7 / J30), plaisir, ennui : il faut des joueurs réels (bêta fermée, télémétrie locale existante).
- 5 heures de jeu continu : mesuré jusqu'au jour 8 000 seulement ; le reste est extrapolé.
- Sons, mobile tactile réel, lecteurs d'écran : non testés sur appareil.
- Les retours de Rémy sur le fond (« jeu positif », « interface sobre ») priment sur ces suggestions : S05, S06 et S12 en dépendent explicitement.
