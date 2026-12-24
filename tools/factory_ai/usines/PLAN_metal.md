# PLAN_metal : Atelier de métallerie / outillage (famille 5, type f2) : plan de circulation avant dessin

> Gate P1 (relecture du plan SANS image). Source unique : `tools/factory_ai/usines/usine_metal.py` (dict `PLAN`). Ce fichier est GÉNÉRÉ : `python3 tools/factory_ai/usines/usine_plan_md.py metal`. Recherche : `RECHERCHE_USINES.md`.

## 1. Synthèse

Un atelier de transformation du métal en U dans un hall de 10,3 x 7,4 m sur quai surélevé : les barres et les tôles arrivent par le quai D1 (camion à plateau), traversent la rangée A (scie -> laser -> plieuse) vers le fond, repassent par la rangée B (soudage robot + manuel -> cabine de peinture poudre -> four -> assemblage) et sortent emballées par le quai D2 sur la même face. Les pièces circulent en bacs sur chariots (pas de convoyeur continu : atelier de série moyenne, S9). Une potence murale de 1 t dessert la découpe et la plieuse (le hall de 7,4 m ne justifie pas un pont roulant). Annexe : vestiaire, lavage, sas, comme les autres usines.

Parcelle f2 = 20 x 10 m (2 x 1 cases, 1 case = 10 m, échelle B). Hall 10.3 x 7.4 m, égout +6.0 m, faîtage +7.0 m au-dessus du plancher ; annexe 3.8 x 1.9 m, hauteur 3.2 m ; plancher et quai à +1,15 m (camion sec : 46 pouces, source S4).

## 2. Schéma de flux (preuve par grille de marche à 25 cm)

![schéma](metal/schema_flux.png)

Résultat de `verifier_flux` : **23/23 arêtes avec moyen et chemin libre, 0 rupture(s)**. Largeur libre minimale mesurée par flux : matiere_metal 1.0 m, personnes_equipe 0.5 m, vehicules_cour 2.5 m.

Méthode : plan -> empreintes -> grille 25 cm ; piéton = case libre à 0,30 m de tout obstacle, chariot = 0,70 m ; une arête `machine` exige des ports à moins de 0,6 m, une arête `convoyeur` un convoyeur dont les extrémités touchent les ports (0,45 m). Limite honnête : la preuve est géométrique sur le plan ; elle ne vérifie pas les hauteurs (passage sous un convoyeur).

## 3. Les trois réseaux

- **Matière** : barres et tôles : camion T1 -> transpalette -> aire de réception -> scie (barres) ou laser (tôles, posées à la potence si lourdes) -> plieuse -> bac sur chariot -> soudage -> peinture poudre (rail aérien) -> four -> table d'assemblage -> cartons -> palette -> cariste -> camion T2. Gaz : azote liquide -> conduite -> laser ; poussières : machines -> gaine -> filtre à manches extérieur.
- **Personnes** : parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes (scie, laser, plieuse, soudage, peinture, assemblage, contrôle) -> issue de secours -> cour ; même cheminement jaune que les autres usines, la voie du cariste est traversée au passage piéton marqué.
- **Véhicules** : route -> quais D1 et D2 -> route ; chariot élévateur confiné au hall et au quai ; la potence n'a pas de chemin au sol (crochet au repos entre deux levages).

Détail des arêtes vérifiées :

| flux | de | vers | moyen | résultat |
|---|---|---|---|---|
| matiere_metal | route | quai_D1 | camion | OK |
| matiere_metal | seuil_D1 | pick_stock | transpalette | OK |
| matiere_metal | pick_stock | poste_sc | pied | OK |
| matiere_metal | SC.out | LS.in | machine | OK |
| matiere_metal | LS.out | PB.in | machine | OK |
| matiere_metal | PB.out | poste_rc | pied | OK |
| matiere_metal | poste_rc | poste_wm | pied | OK |
| matiere_metal | poste_wm | poste_cb | pied | OK |
| matiere_metal | CB.out | CO.in | machine | OK |
| matiere_metal | CO.out | AT.in | machine | OK |
| matiere_metal | pick_pal1 | seuil_D2 | chariot | OK |
| matiere_metal | quai_D2 | route | camion | OK |
| matiere_gaz | azote | LS.in | tuyau | OK |
| personnes_equipe | parking | vestiaire | pied | OK |
| personnes_equipe | vestiaire | sas_hall | pied | OK |
| personnes_equipe | sas_hall | poste_pb | pied | OK |
| personnes_equipe | sas_hall | poste_at | pied | OK |
| personnes_equipe | sas_hall | poste_qual | pied | OK |
| personnes_equipe | sas_hall | poste_mnt | pied | OK |
| personnes_equipe | poste_at | sortie_issue | pied | OK |
| personnes_equipe | sortie_issue | parking | pied | OK |
| vehicules_cour | route | quai_D1 | camion | OK |
| vehicules_cour | route | quai_D2 | camion | OK |

## 4. Inventaire « rien sans raison » (une ligne par élément : ce qu'il fait, ce qui le porte, d'où il vient / où il va)

| id | type | position (u, v) m | cap | rôle / raison |
|---|---|---|---|---|
| T1 | camion | 11.00, 2.70 | 0° | livre les barres et tôles au quai de réception D1 (camion à plateau, chargement sanglé) |
| T2 | camion | 11.00, 6.35 | 0° | emporte les palettes d'outils emballés, en cours de chargement au quai D2 |
| azote | cuve | 14.90, 1.00 | 0° | réservoir d'azote / oxygène liquide : gaz d'assistance de la découpe laser (conduite vers le hall) |
| filtre | filtre | 11.90, 0.95 | 0° | filtre à manches : aspire les poussières et fumées de découpe et de soudage (gaine vers le hall) |
| transfo | transformateur | 17.00, 9.00 | 0° | transforme le courant haute tension en basse tension pour le laser, le robot et les fours |
| compresseur | compresseur | 19.00, 9.10 | 0° | air comprimé pour la plieuse, la cabine de peinture et les outils pneumatiques |
| voiture1 | voiture | 13.70, 9.00 | 0° | camionnette du chef d'atelier, sur sa place |
| benne_ext | benne | 8.70, 9.35 | 0° | benne à ferraille : chutes de découpe et pièces au rebut (collectées pour recyclage) |
| arbre1 | arbre | 1.20, 9.95 | 0° | arbre d'alignement (décor) |
| pal_tole | palette | 9.85, 1.45 | 0° | paquet de tôles reçu du camion T1, en attente de la découpe |
| tp1 | transpalette | 10.30, 2.70 | 180° | décharge un fagot de barres du camion T1 vers la scie (poussé par le réceptionnaire) |
| SC | scie | 8.30, 2.70 | 180° | scie à ruban : débite les barres à longueur |
| LS | laser | 5.90, 2.70 | 180° | table de découpe laser : découpe les flans dans les tôles (gaz d'azote, aspiration) |
| PB | plieuse | 3.50, 2.70 | 180° | presse plieuse : plie les flans (commande à pédale) |
| bac1 | bacs | 2.00, 2.70 | 0° | bac sur chariot : flans pliés, en route vers la soudure |
| RC | cellule_robot | 2.10, 5.20 | 0° | cellule de soudage robotisée : le robot soude les cadres posés sur le positionneur (barrière immatérielle côté opérateur) |
| WM | poste_soudure | 4.10, 5.20 | 0° | poste de soudage manuel : pièces unitaires et reprises (bras d'aspiration des fumées) |
| CB | cabine_poudre | 5.90, 5.20 | 0° | cabine de peinture poudre : le peintre poudre les pièces suspendues au rail |
| CO | four_poudre | 7.50, 5.20 | 0° | four de cuisson de la poudre (200 °C, brûleur gaz) : le rail traverse la cabine puis le four |
| AT | table_assemblage | 9.05, 5.20 | 0° | table d'assemblage, contrôle final et emballage des outils |
| bac2 | bacs | 3.20, 4.00 | 0° | bac sur chariot : pièces soudées, à moitié plein, en attente de la peinture |
| pal_exp2 | palette | 8.30, 7.20 | 0° | palette en cours de remplissage : l'assembleur y pose les cartons d'outils |
| pal_exp1 | palette | 6.30, 7.20 | 0° | palette de cartons finie, filmée, en attente de chargement par le cariste |
| CH | chariot | 10.25, 6.35 | 0° | charge la palette de cartons sur le camion T2 (le chariot entre sur le plateau par le niveleur) |
| arm1 | armoire_elec | 1.25, 1.50 | 0° | armoire générale : alimente le laser, le robot, la plieuse et les fours (câbles) |
| lav1 | lavabo | 3.30, 9.28 | 0° | lavabo / douche oculaire : lavage des mains avant de quitter l'atelier |
| casiers | casiers | 1.15, 8.85 | 90° | vestiaire : le personnel y range ses effets et prend ses EPI (casque, gants, lunettes) |
| pont | pont_roulant | 4.50, 0.00 | 0° | potence murale pivotante de 1 t : sert la plieuse et le laser pour poser les flans lourds (crochet au repos) |

Éléments de coque : toit à deux pans (lanterneaux, panneaux PV, solin de cheminée), bardage sur socle brique, 2 gouttières avec descentes, escalier extérieur et auvent de l'annexe, groupe de ventilation sur le toit de l'annexe, bornes jaunes, caniveau de quai, marquages.

## 5. Portes

D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m ; Pa : porte de l'annexe (escalier de 7 marches) ; Pint : annexe -> hall ; Pissue : issue de secours verte sur la face +v.

## 6. Acteurs (un verbe, un poste, un outil, une tenue)

| id | métier | verbe | poste | outil | tenue |
|---|---|---|---|---|---|
| a_cariste | ouvrier_usine | charge la palette | CH | chariot élévateur | casque, gilet HV, chaussures de sécurité |
| a_scieur | ouvrier_usine | scie les barres | SC | scie à ruban | casque, lunettes, gilet HV, gants |
| a_laser | technicienne | programme le laser | LS | tablette de pilotage | casque, lunettes, gilet HV |
| a_plieur | ouvrier_usine | plie les flans | PB | pédale et butée | casque, lunettes, gilet HV, gants |
| a_soudeur | ouvrier_usine | soude une pièce | WM | torche de soudage | casque de soudeur, gants, veste en cuir |
| a_peintre | ouvriere_usine | poudre les pièces | CB | pistolet à poudre | combinaison, masque, gants |
| a_assembleur | ouvrier_usine | emballe les outils | AT | carton d'outils | lunettes, gilet HV, gants |
| a_qualite | technicienne | contrôle les cotes | AT | tablette + jauge | blouse, lunettes |
| a_mainteneur | ouvrier_usine | règle le robot | RC | clé à cliquet | casque, lunettes, gilet HV, gants |
| a_reception | ouvrier_usine | pousse le transpalette | tp1 | transpalette | casque, gilet HV, chaussures de sécurité |
| a_chauffeur | conducteur_camion | signe le bon | T1 | presse-papiers | gilet HV, chaussures de sécurité |
| a_arrivee | technicienne | rejoint son poste | Pa | aucun (arrive du parking) | blouse, lunettes |

## 7. États, densité, compression

- **États.** Sale / propre : poussières et copeaux sous la scie et le laser, ferraille dans la benne, pièces peintes propres à l'aval. Plein / vide : bac plein devant la plieuse et bac à moitié devant la peinture, palette de cartons pleine et palette entamée, benne à ferraille remplie. Marche / arrêt : arc du robot et du soudeur allumés, tête laser lumineuse, four en chauffe (bouche orange), voyants verts, crochet de la potence au repos.
- **Densité.** 11 humains actifs (cariste, scieur, opératrice laser, plieur, soudeur, peintre, assembleur, contrôleuse qualité, mainteneur, réceptionnaire, chauffeur) + 1 arrivante pour un effectif jeu de 16 emplois ; 100 % en EPI : casque, lunettes, gants, gilet haute visibilité, chaussures de sécurité, masque et combinaison en peinture, casque de soudeur.
- **Compression (échelle B).** Découpe laser : table de 2,6 m (3 x 1,5 m réels) ; four de poudre : 1,6 m au lieu de 6 à 12 m ; 1 cellule robot au lieu d'une ligne ; objets à taille réelle, nombre d'éléments comprimé (échelle B).

## 8. Extérieur / intérieur (même parcelle, même empreinte, mêmes équipements)

| vue | contenu | différence |
|---|---|---|
| extérieur | bâtiment fermé, toit, 2 camions, silos, cheminée, utilités, parking | murs et toit complets |
| intérieur | coupe isométrique : toit et murs +u / +v ôtés au-dessus de 0,5 m, encadrements de portes conservés, toit du fourgon T1 ôté | seule la coque change : positions, cotes et équipements sont identiques (même `PLAN`) |

## 9. Ce que le relecteur P1 doit vérifier (sans image)

1. Chaque flux de matière a une entrée et une sortie ; aucune impasse (tout ce qui entre, ressort : produit, rebut ou emballage).
2. Chaque zone fermée a une porte (+u ou +v) et chaque porte a un cheminement libre des deux côtés.
3. Les trois réseaux (matière, personnes, véhicules) ne se croisent qu'à des endroits protégés (passage piéton marqué, feu de quai).
4. Chaque machine a un amont, un aval, une alimentation (électricité / gaz / air) et un opérateur, ou la raison de son absence.
5. Les chiffres de la compression sont annoncés ci-dessus et ne contredisent pas la recherche.

## 10. Statut

Plan rédigé et prouvé par le producteur ; **relecture P1 indépendante : non effectuée** (aucun relecteur indépendant n'est joignable depuis ce run). Le rendu a été lancé à titre PROVISOIRE ; tout écart relevé en P1 reprend le dessin.
