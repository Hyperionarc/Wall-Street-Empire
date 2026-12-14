### Ferme de poulets v6 (extérieur) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v6.png` (2048 x 1280 ; correctif de l'audit v5 : toit intact, plus d'auge rectangulaire, poules à l'échelle et isolées ; pas de FLUX). Statut : VÉRIFIÉE = mesuré ; DÉCLARÉE = par construction.

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| I1 | taille de l'image au moins 2 fois celle du gabarit de base (densité de pixels du reste du jeu) | 2048 x 1280 | 2048 x 1280 | OUI | VÉRIFIÉE |
| I2 | emprise (losange du sol, pente 2:1) identique à celle de la v4 verrouillée (agrandie) | < 0,3 % de pixels différents | 0.000 % | OUI | VÉRIFIÉE |
| T1 | TOIT INTACT : dans la zone du bâtiment + débord de toit (24 px), l'image sans poules est identique à la v4 agrandie (rien n'est effacé ni mangé par l'herbe) ; témoin : la v5 doit échouer | <= 0,5 % de pixels de la zone | 0.364 % ; TÉMOIN v5 : 3.64 % | OUI | VÉRIFIÉE |
| T2 | arête du toit côté parc DROITE et nette : pente 0,5 (2:1) et écart-type à la droite ajustée petit (comme la v4 ; la v5 était ondulée) | pente 0,47-0,53 ; écart-type <= max(1,0 px ; v4 + 0,3) | pente 0.480 ; écart-type 1.20 px (v4 : 1.21) sur 225 colonnes ; TÉMOIN v5 : 2.25 px (à 1x) | OUI | VÉRIFIÉE |
| E1 | plus aucune auge rectangulaire : les 2 augets de la v5 sont des mangeoires rondes jaunes ; 10 mangeoires, 7 abreuvoirs | 0 auge ; 10 mangeoires ; 7 abreuvoirs | auges 0 ; mangeoires 10 ; abreuvoirs 7 ; augets remplacés 2 | OUI | VÉRIFIÉE |
| E2 | chaque mangeoire / abreuvoir est un disque RONDE vue en iso : tache ajustée par une ellipse de rapport 2 (+/- 0,5), bien remplie (cône central compris : remplissage >= 0,55 pour les mangeoires, 0,70 pour les abreuvoirs) | >= 10/10 mangeoires, >= 6/7 abreuvoirs | mangeoires 10/10 (rapport moyen 1.91, rempl. 0.62) ; abreuvoirs 7/7 (rapport 1.45) | OUI | VÉRIFIÉE |
| E3 | aucun reste jaune de l'ancienne peinture (auges ou mangeoires) hors des mangeoires dessinées (cabanes exclues) | <= 20 px | 0 px | OUI | VÉRIFIÉE |
| P1 | plusieurs centaines de poules visibles | >= 300 | 305 | OUI | VÉRIFIÉE |
| P2 | échelle : une poule (0,45 m réel) agrandie d'au plus 1,6 fois (v5 : 4,2 fois) ; largeur d'écran mesurée | E <= 1,6 ; largeur médiane <= 0,95 m | E = 1.5 ; largeur médiane 0.75 m (corps + queue ; v5 environ 1,9 m) ; la poule fait 12 px pour un bâtiment de 833 px | OUI | VÉRIFIÉE |
| P3 | poules ISOLÉES une par une : chaque poule est une silhouette séparée (aucune fusion) et la distance au sol entre deux poules est >= 0,9 m (~1,3 longueur de poule agrandie) | silhouettes = nombre de poules ; distance >= 0,9 m | 305 silhouettes pour 305 poules ; distance minimale 0.95 m | OUI | VÉRIFIÉE |
| P4 | aucune poule sur le bâtiment, une cabane, le silo ou le quai, ni hors du parc | 0 | 0 px sur un volume ; 0 hors parc | OUI | VÉRIFIÉE |
| V1 | camion bétaillère et tracteur posés (sprites existants, échelle du gabarit), entièrement dans l'image | 2 véhicules | ['camion_betail', 'tracteur'] | OUI | VÉRIFIÉE |
| N1 | aucun appel à FLUX dans cette étape (effacement + dessin + sprites) | oui | oui (code : ferme_poulets6.py) | OUI | DÉCLARÉE |
