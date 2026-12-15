# Auto-contrôle laiterie v5, intérieur (producteur ; l'auditeur indépendant tranche)

Image : `pilote/ferme_bovins_int_v5.png` (v4 et ext v4 intacts). Tuiles x2 lues (3) dans `laiterie_v5_int/`. Diff pixel v4 vers v5 : 4,9 % de l'image (rangée du fond, carrousel, 3 jauges) ; rangée proche, ouvriers, murs : identiques.

| Réf | Correctif | Résultat [OEIL + MESURE] |
|---|---|---|
| N1 | Rangée du fond : vache 3/4 face, tête BASSE vers la lisse et le foin de l'allée (sprite isolé `vache_3`, sans cisaillement) à la place du profil cisaillé dont la croupe noire se lisait comme une tête. Rangée proche : profil tête vers l'allée (inchangé). | fait ; vérifié à 100 % et x2 : 16 têtes vers l'allée côté fond, 16 vers l'allée côté proche ; visibilité min 87 % |
| N3a | Les ~16 bras bleus flottants du carrousel supprimés : le carrousel est repris d'une ÉDITION FLUX du même recadrage (« supprime tout le bleu »), recollé dans l'enveloppe du carrousel seulement | fait ; 0 tache bleue dans le décor vide ; seules restent 4 griffes dessinées sous les pis des vaches de dos |
| N3b | 2 panneaux gris au sol retirés (remplissage du sol) | fait |
| N3c | indicateur de remplissage des 3 cuves : regard de niveau (tube + lait) collé sur chaque cuve | fait ; niveaux 78 / 62 / 50 % ; celui de la cuve gauche est à demi caché par l'ouvrier |
| non traité | rideaux, interstice du mur, barrière du fond grise à cadre vert (I4 : 7 % de vert mesuré) | inchangé |

Contrôles : int I1-I12 OK sauf I4 (barrière du fond). I5 réécrit pour la v5 (V5=1 : <= 2 barres bleues dans le décor vide, >= 4 griffes dessinées).
Outils : `laiterie5_int.py`, `livre_laiterie5.py` ; `interieur_compose.py` reçoit un paramètre facultatif `rang_fn` (v3/v4 inchangés par défaut).
