# PLAN_confection : Atelier de confection (famille 5, type f2) : plan de circulation avant dessin

> Gate P1 (relecture du plan SANS image). Source unique : `tools/factory_ai/usines/usine_confection.py` (dict `PLAN`). Ce fichier est GÉNÉRÉ : `python3 tools/factory_ai/usines/usine_plan_md.py confection`. Recherche : `RECHERCHE_USINES.md`.

## 1. Synthèse

Un atelier de t-shirts en U dans un hall de 10,3 x 7,4 m sur quai surélevé : les rouleaux de tissu entrent par le quai D1, sont étalés et coupés sur une table de 3,6 m (rangée A, vers le fond), puis les paquets coupés suivent le couloir de circulation jusqu'à la ligne de couture (rangée B, 5 postes, opératrices assises dos au couloir) ; les t-shirts finis sont repassés à la vapeur, contrôlés, pliés et mis en cartons à l'est, puis sortent par D2 sur la même face. L'annexe est identique aux autres usines (vestiaire, lavabo, sas).

Parcelle f2 = 20 x 10 m (2 x 1 cases, 1 case = 10 m, échelle B). Hall 10.3 x 7.4 m, égout +6.0 m, faîtage +7.0 m au-dessus du plancher ; annexe 3.8 x 1.9 m, hauteur 3.2 m ; plancher et quai à +1,15 m (camion sec : 46 pouces, source S4).

## 2. Schéma de flux (preuve par grille de marche à 25 cm)

![schéma](confection/schema_flux.png)

Résultat de `verifier_flux` : **22/22 arêtes avec moyen et chemin libre, 0 rupture(s)**. Largeur libre minimale mesurée par flux : matiere_confection 1.0 m, personnes_equipe 0.5 m, vehicules_cour 3.2 m.

Méthode : plan -> empreintes -> grille 25 cm ; piéton = case libre à 0,30 m de tout obstacle, chariot = 0,70 m ; une arête `machine` exige des ports à moins de 0,6 m, une arête `convoyeur` un convoyeur dont les extrémités touchent les ports (0,45 m). Limite honnête : la preuve est géométrique sur le plan ; elle ne vérifie pas les hauteurs (passage sous un convoyeur).

## 3. Les trois réseaux

- **Matière** : rouleaux : camion T1 -> transpalette -> aire de réception -> table de coupe -> paquets sur chariots -> postes de couture 1 à 5 (de la droite vers la gauche dans le couloir, puis retour par la lane sud) -> presse -> table de pliage -> cartons -> palette -> cariste -> camion T2.
- **Personnes** : parking -> escalier -> annexe (vestiaire, lavabo) -> sas -> postes ; les couturières sont assises dos au couloir, face à leur table ; le cheminement jaune longe la ligne ; la voie du cariste est traversée au passage piéton marqué.
- **Véhicules** : route -> quais D1 et D2 -> route ; chariot élévateur confiné au hall et au quai ; transpalette pour les rouleaux (poussé à la main).

Détail des arêtes vérifiées :

| flux | de | vers | moyen | résultat |
|---|---|---|---|---|
| matiere_confection | route | quai_D1 | camion | OK |
| matiere_confection | seuil_D1 | pick_rouleau | transpalette | OK |
| matiere_confection | pick_rouleau | poste_ct | pied | OK |
| matiere_confection | poste_cut_out | c5 | pied | OK |
| matiere_confection | c5 | c4 | pied | OK |
| matiere_confection | c4 | c3 | pied | OK |
| matiere_confection | c3 | c2 | pied | OK |
| matiere_confection | c2 | c1 | pied | OK |
| matiere_confection | c1 | poste_press | pied | OK |
| matiere_confection | poste_press | poste_qt | pied | OK |
| matiere_confection | pick_pal1 | seuil_D2 | chariot | OK |
| matiere_confection | quai_D2 | route | camion | OK |
| personnes_equipe | parking | vestiaire | pied | OK |
| personnes_equipe | vestiaire | sas_hall | pied | OK |
| personnes_equipe | sas_hall | poste_ct | pied | OK |
| personnes_equipe | sas_hall | poste_press | pied | OK |
| personnes_equipe | sas_hall | poste_qt | pied | OK |
| personnes_equipe | sas_hall | poste_mnt | pied | OK |
| personnes_equipe | poste_qt | sortie_issue | pied | OK |
| personnes_equipe | sortie_issue | parking | pied | OK |
| vehicules_cour | route | quai_D1 | camion | OK |
| vehicules_cour | route | quai_D2 | camion | OK |

## 4. Inventaire « rien sans raison » (une ligne par élément : ce qu'il fait, ce qui le porte, d'où il vient / où il va)

| id | type | position (u, v) m | cap | rôle / raison |
|---|---|---|---|---|
| T1 | camion | 11.00, 2.70 | 0° | livre les rouleaux de tissu au quai D1 (fourgon à rideau latéral relevé, en cours de déchargement) |
| T2 | camion | 11.00, 6.35 | 0° | emporte les palettes de cartons de vêtements, en cours de chargement au quai D2 |
| transfo | transformateur | 17.00, 9.00 | 0° | transforme le courant haute tension en basse tension pour la coupe, les machines à coudre et les presses |
| compresseur | compresseur | 19.00, 9.10 | 0° | air comprimé pour la table de coupe (aspiration du matelas) et les presses |
| voiture1 | voiture | 13.70, 9.00 | 0° | voiture de la responsable d'atelier, sur sa place |
| benne_ext | benne | 8.70, 9.35 | 0° | benne à déchets textiles : chutes de coupe, cartons et films (tri vers le recyclage) |
| arbre1 | arbre | 1.20, 9.95 | 0° | arbre d'alignement (décor) |
| arbre2 | arbre | 19.00, 0.40 | 0° | arbre au fond de la parcelle (décor) |
| pal_rouleaux | palette | 9.85, 1.35 | 0° | rouleaux de tissu reçus du camion T1, en attente de la table de coupe |
| tp1 | transpalette | 10.30, 2.70 | 180° | décharge une palette de rouleaux du camion T1 (poussée par le réceptionnaire) |
| CT | table_coupe | 7.00, 2.50 | 180° | table d'étalage et de coupe de 3,6 m : le matelas de tissu est étalé puis coupé à la lame verticale |
| CP1 | chariot_paquets | 4.40, 2.50 | 0° | chariot de paquets coupés (pièces d'un lot de t-shirts), en route vers la couture |
| CP2 | chariot_paquets | 3.40, 2.50 | 0° | chariot de paquets coupés, à moitié plein |
| S1 | poste_couture | 1.50, 5.40 | 0° | poste de couture 1 : assemble les pièces d'un t-shirt (surjeteuse / piqueuse plate), opératrice assise |
| S2 | poste_couture | 2.65, 5.40 | 0° | poste de couture 2 : assemble les pièces d'un t-shirt (surjeteuse / piqueuse plate), opératrice assise |
| S3 | poste_couture | 3.80, 5.40 | 0° | poste de couture 3 : assemble les pièces d'un t-shirt (surjeteuse / piqueuse plate), opératrice assise |
| S4 | poste_couture | 4.95, 5.40 | 0° | poste de couture 4 : assemble les pièces d'un t-shirt (surjeteuse / piqueuse plate), opératrice assise |
| S5 | poste_couture | 6.10, 5.40 | 0° | poste de couture 5 : assemble les pièces d'un t-shirt (surjeteuse / piqueuse plate), opératrice assise |
| PRESSE | presse_vapeur | 7.60, 5.40 | 0° | presse à vapeur : repasse les t-shirts terminés (générateur de vapeur intégré) |
| QT | table_pliage | 9.05, 5.40 | 0° | table de contrôle, pliage et mise en cartons |
| PORT | portant | 4.60, 7.10 | 0° | portant roulant : vêtements finis accrochés en attente de mise en carton |
| pal_exp2 | palette | 8.30, 7.20 | 0° | palette en cours de remplissage : la plieuse y pose les cartons de vêtements |
| pal_exp1 | palette | 6.30, 7.20 | 0° | palette de cartons finie, filmée, en attente de chargement par le cariste |
| CH | chariot | 10.25, 6.35 | 0° | charge la palette de cartons sur le camion T2 (le chariot entre sur le plateau par le niveleur) |
| arm1 | armoire_elec | 1.25, 1.50 | 0° | armoire générale : alimente la coupe, la couture et les presses (câbles) |
| lav1 | lavabo | 3.30, 9.28 | 0° | lavabo : lavage des mains en prenant et en quittant le poste |
| casiers | casiers | 1.15, 8.85 | 90° | vestiaire : le personnel y range ses effets personnels |

Éléments de coque : toit à deux pans (lanterneaux, panneaux PV, solin de cheminée), bardage sur socle brique, 2 gouttières avec descentes, escalier extérieur et auvent de l'annexe, groupe de ventilation sur le toit de l'annexe, bornes jaunes, caniveau de quai, marquages.

## 5. Portes

D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m ; Pa : porte de l'annexe (escalier de 7 marches) ; Pint : annexe -> hall ; Pissue : issue de secours verte sur la face +v.

## 6. Acteurs (un verbe, un poste, un outil, une tenue)

| id | métier | verbe | poste | outil | tenue |
|---|---|---|---|---|---|
| a_cariste | ouvrier_usine | charge la palette | CH | chariot élévateur | casque, gilet HV, chaussures de sécurité |
| a_etaleuse | ouvriere_usine | étale le tissu | CT | rouleau de tissu | blouse, chaussures de sécurité |
| a_coupeur | ouvrier_usine | coupe le matelas | CT | lame verticale | gant anti-coupure, lunettes, blouse |
| a_mecano | ouvrier_usine | règle une piqueuse | S2 | tournevis | gilet HV, chaussures de sécurité |
| a_repasseuse | ouvriere_usine | repasse les t-shirts | PRESSE | presse à vapeur | blouse, gants thermiques |
| a_plieuse | technicienne | plie et met en carton | QT | carton de vêtements | blouse, chaussures de sécurité |
| a_reception | ouvrier_usine | pousse le transpalette | tp1 | transpalette | casque, gilet HV, chaussures de sécurité |
| a_chauffeur | conducteur_camion | signe le bon | T1 | presse-papiers | gilet HV, chaussures de sécurité |
| a_arrivee | ouvriere_usine | rejoint son poste | Pa | aucun (arrive du parking) | blouse |
| a_couture1 | ouvriere_usine | coud un t-shirt | S1 | machine à coudre | blouse, chaussures de sécurité |
| a_couture2 | technicienne | coud un t-shirt | S2 | machine à coudre | blouse, chaussures de sécurité |
| a_couture3 | ouvriere_usine | coud un t-shirt | S3 | machine à coudre | blouse, chaussures de sécurité |
| a_couture4 | technicienne | coud un t-shirt | S4 | machine à coudre | blouse, chaussures de sécurité |
| a_couture5 | ouvriere_usine | coud un t-shirt | S5 | machine à coudre | blouse, chaussures de sécurité |

## 7. États, densité, compression

- **États.** Sale / propre : peluches et chutes de tissu sous la table de coupe, benne de chutes à moitié pleine ; les cartons à l'aval sont propres. Plein / vide : chariot de paquets plein et chariot à moitié vide, palette de rouleaux pleine et palette entamée, portant garni. Marche / arrêt : lampes des postes allumées, voyants verts de la table de coupe et de la presse, vapeur discrète sous la tête de presse.
- **Densité.** 14 humains actifs (cariste, étaleuse, coupeur, 5 couturières, mécanicien, repasseuse, plieuse, réceptionnaire, chauffeur) + 1 arrivante pour un effectif jeu de 16 emplois ; tenue : blouse, chaussures de sécurité, gilet haute visibilité pour la manutention, gant anti-coupure et lunettes à la coupe.
- **Compression (échelle B).** 5 postes de couture au lieu de 40 à 60 (une ligne représentative) ; table de coupe de 3,6 m au lieu de 15 à 30 m ; objets (machine à coudre, chaise, table) à taille réelle ; nombre d'éléments comprimé (échelle B).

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
