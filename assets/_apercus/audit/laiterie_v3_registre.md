# Pré-audit PROTOCOLE_AUDIT, laiterie v3 (producteur, pas un vérificateur indépendant)

Images : `pilote/ferme_bovins_ext_v3.png` (1024x640), `pilote/ferme_bovins_int_v3.png` (1280x800). Tuiles lues une à une à x2 (3 + 3), plus des zooms x3 sur le pré, le carrousel et la cour. Outil : `auditer_tuiles.py` (tuiles et détecteurs dans ce dossier).
Détecteurs [MESURE] : ext 0 blob suspect, 0 doublon, 1 bloc mou ; int 0 blob suspect, 0 doublon, 22 blocs mous (sol dallé et murs lisses : attendu).

| # | Image | Défaut | Gravité | Origine | Statut |
|---|---|---|---|---|---|
| 1 | ext | 4 silos couloirs peints (le dossier en veut 3), identiques entre eux | mineur | FLUX | ouvert, [OEIL] |
| 2 | ext | 2 abreuvoirs + 3 râteliers lisibles, positions différentes du gabarit (le dossier en veut 3 + 3) | majeur | FLUX | ouvert, [OEIL] |
| 3 | ext | lagune recolorée en brun par code (liseré orangé sur 2 poteaux de clôture) | mineur | détourage/recoloration | ouvert |
| 4 | ext | pyramide de balles vue en partie derrière le toit de la laiterie (lit comme posée dessus) | mineur | FLUX | ouvert |
| 5 | ext | quelques vaches se touchent (3 paires) ou touchent un râtelier ; aucune fusion, visibilité min 81 % | mineur | sprite composé | ouvert |
| 6 | ext | ouvrier du pré debout contre la clôture / la rampe du parc ; ouvriers petits (±45 px) | mineur | sprite composé | ouvert |
| 7 | ext | bords du losange légèrement dentelés (herbe) en haut à gauche | mineur | détourage | ouvert |
| 8 | int | rangée du fond : barrière grise à mailles avec cadre vert (7 % de vert mesuré), l'autre est verte | majeur | FLUX | ouvert, [MESURE] I4 |
| 9 | int | carrousel : 11 vaches (5 postes laissés vides pour éviter l'empilement), vaches de côté en profil, une vache sort en bas du plateau | mineur | sprite composé | ouvert |
| 10 | int | 3 cuves au lieu de 2 dans la laiterie ; jauge blanche petite (111 px) | mineur | FLUX | ouvert |
| 11 | int | ombres blanches sous les bottes de 2 ouvriers (plots du gabarit) | mineur | sprite composé | ouvert |
| 12 | int | pas de vache couchée, pas de fusion ; rangées de profil uniquement (face/dos dans le carrousel) | mineur | choix | ouvert |

Critiques : 0. Majeurs : 2 (nº 2 et 8) : moins de 3, donc non refusé selon la règle, mais à faire confirmer par un vérificateur indépendant.
Labels : [MESURE] par `verifier_laiterie3.py`, [OEIL] lecture des tuiles par le producteur.
