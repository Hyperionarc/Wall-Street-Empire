# Questions pour Rémy (boucle gameplay)

Seulement ce que je ne peux pas trancher seul. Réponse en un mot suffit ; sans réponse, je prends l'option marquée « par défaut ».

## 1. Primes de mission en argent (cycle 1, 14/12)
Mesuré : 4 missions rapportent **2,05 M$ en 240 jours** (20 % des 10 M$ de départ), contre ≈ 0,26 M$ de gains d'exploitation d'une première usine + magasin. « 25 % de part de marché » paie +1,2 M$ au jour 2 sans aucune vente.
- A (par défaut) : garder les primes, mais la part de marché ne compte que les ventes réelles en magasin (la prime arrive plus tard).
- B : primes en Diamants/points seulement, plus d'argent.
- C : ne rien changer (départ généreux voulu).

## 2. Durée d'un Round
Mesuré : un bot même « casual » (1 jour sur 12, 50 % de jours perdus) gagne 1 Md$ au jour ≈ 2 200 sur 7 200 (≈ 28 min sur 90) ; les rivaux sont alors à 57-101 M$. Un novice humain, lui, stagne (+2 % en 7 mois). Veux-tu que le bon joueur gagne plutôt vers 60-75 min ?
- A : oui, durcir les rivaux / paliers (cycle dédié, mesuré par bots).
- B (par défaut) : non pour l'instant ; d'abord aider le novice (cibles 1 à 4).
- C : non, la facilité est voulue.

## 3. Consigne visible au départ *(appliquée par défaut, option A, au cycle 1, changement 2B ; dis-moi si tu préfères B)*
Le bandeau « objectif + rang + étape suivante » est caché par défaut (choix « interface sobre ») ; en Round le novice ne voit aucune consigne, et l'icône « ? » lui donne quatre conseils contradictoires. Puis-je afficher **une seule ligne** « Prochaine étape : … » en haut à gauche, sous l'argent, pendant les 10 premières minutes ?
- A (par défaut) : oui, une ligne, qu'on peut masquer.
- B : non, garder l'écran vide ; je corrige seulement le contenu du « ? ».

---

# Nouvelles questions (conception gameplay, 24/12/2026, voir `SUGGESTIONS_AAA.md`)

Elles ne bloquent rien : sans réponse, l'option « par défaut » s'applique quand son cycle arrive (plan dans `SUGGESTIONS_AAA.md`, partie 2). Les questions 1 et 2 ci-dessus restent ouvertes (cycle 2.1 et cycle 6.2).

## 4. Un petit « moment doré » à l'écran pour les grands jalons (suggestion S05, cycle 4.1)
Aujourd'hui « Mission accomplie », « Jalon de fortune », « Défi réussi » vont seulement au journal (ta décision : plus rien sur l'écran d'action). Résultat : on pose, on réussit, rien ne se passe à l'écran, juste un point orange sur une icône. Veux-tu 5 grands moments seulement (première boutique, première usine qui produit, premier mois positif, palier de fortune, fin d'une chaîne de missions), avec une plaque dorée de 3 secondes, au plus une par minute ?
- A (par défaut) : oui, ces 5 moments seulement, masquable dans Réglages.
- B : non, journal seulement, mais l'icône du journal clignote une fois.
- C : non, rien de plus.

## 5. Du son sur la carte (suggestion S12, file d'attente)
Le son n'existe que dans l'atelier d'usine, coupé par défaut ; la carte est muette. Six petits sons fabriqués dans le code (pose, chantier fini, mois positif, alerte, moment doré, erreur), sans fichier audio.
- A (par défaut) : oui, activés après le premier clic, volume bas (30 %), coupure en un clic.
- B : coupés par défaut, proposés au premier jalon.
- C : pas de son sur la carte.

## 6. Une décision ignorée (suggestion S10, cycle 5.2)
Quand le joueur ne répond pas à une décision (une grève, par exemple), le jeu applique le **pire** choix (production −25 % pendant 8 jours). Dans ma partie de 230 jours, ça s'est produit 6 fois.
- A (par défaut) : le choix neutre (le moins coûteux) s'applique, avec une case « toujours faire ceci » ; quelques bonnes surprises rares équilibrent les mauvaises.
- B : garder le pire choix (la lenteur se paie).
- C : mettre le jeu en pause à chaque décision (pas de choix par défaut du tout).

## 7. Partie en pause au départ (suggestion S01, cycle 3.1)
La partie tourne dès que la caste est choisie (jour 4 à la première image, 1 mois = 22 secondes) et reprend en marche au rechargement. Le joueur lit pendant que le temps file ; un clic sur la carte avant d'avoir choisi un bâtiment pose un logement à 93 390 $.
- A (par défaut) : le Round démarre en pause avec un bouton « Commencer » (le chrono de 90 min part au clic) ; au rechargement, un écran « Reprendre » avec un résumé de 3 lignes ; outil « Main » par défaut.
- B : seulement l'outil « Main » par défaut, la partie tourne comme avant.
- C : rien ne change.

## 8. Une ligne de statut permanente en Round (suggestion S06, cycle 3.2)
Le rang (6/6), le temps restant (87 min) et le palier (11,6 / 25 M$) sont aujourd'hui seulement dans le panneau Objectifs, où sept sources d'objectifs se concurrencent. Je propose trois lignes (Maintenant / Ce mois / La partie) dans le panneau et, en option, une mini-ligne dans le HUD : « Rang 6/6 · 87:12 restantes · Palier 11,6 / 25 M$ ».
- A (par défaut) : oui, la mini-ligne en Round seulement, masquable (comme « Prochaine étape »).
- B : les trois lignes dans le panneau seulement, rien de plus dans le HUD (interface sobre).
- C : ne rien changer.

