# PLAN_pain : Boulangerie industrielle (famille 5, type f2) : plan de circulation avant dessin

> Gate P1 (relecture du plan SANS image). Source unique : `tools/factory_ai/usines/usine_pain.py` (dict `PLAN`). Ce fichier est GÉNÉRÉ : `python3 tools/factory_ai/usines/usine_plan_md.py pain`. Recherche : `RECHERCHE_USINES.md`.

## 1. Synthèse

Une ligne de pain en U dans un hall de 10,3 x 7,4 m (76 m2) sur quai surélevé de 1,15 m : la matière entre par la porte D1, remonte la ligne vers le fond (-u), fait demi-tour par le convoyeur de refroidissement et ressort par la porte D2, sur la MÊME face que la réception (les deux camions de 9 m tiennent côte à côte dans la parcelle de 10 m). Une seule annexe (vestiaire + lavage des mains + sas), reliée au hall par une porte intérieure ; l'issue de secours donne sur la cour.

Parcelle f2 = 20 x 10 m (2 x 1 cases, 1 case = 10 m, échelle B). Hall 10.3 x 7.4 m, égout +6.0 m, faîtage +7.0 m au-dessus du plancher ; annexe 3.8 x 1.9 m, hauteur 3.2 m ; plancher et quai à +1,15 m (camion sec : 46 pouces, source S4).

## 2. Schéma de flux (preuve par grille de marche à 25 cm)

![schéma](pain/schema_flux.png)

Résultat de `verifier_flux` : **28/28 arêtes avec moyen et chemin libre, 0 rupture(s)**. Largeur libre minimale mesurée par flux : matiere_pain 1.0 m, personnes_equipe 0.5 m, vehicules_cour 3.0 m.

Méthode : plan -> empreintes -> grille 25 cm ; piéton = case libre à 0,30 m de tout obstacle, chariot = 0,70 m ; une arête `machine` exige des ports à moins de 0,6 m, une arête `convoyeur` un convoyeur dont les extrémités touchent les ports (0,45 m). Limite honnête : la preuve est géométrique sur le plan ; elle ne vérifie pas les hauteurs (passage sous un convoyeur).

## 3. Les trois réseaux

- **Matière** : farine en vrac : silo -> tuyau -> pétrin ; sacs : camion T1 -> transpalette -> palette de réception -> pétrin ; pâte : pétrin -> diviseuse -> pousse -> four tunnel (transferts directs, machines accolées) ; pain : convoyeur C2 -> C3 (refroidissement, 4 m) -> trancheuse -> ensacheuse -> C4 + détecteur de métaux -> table de conditionnement -> palette -> cariste -> camion T2.
- **Personnes** : parking -> escalier extérieur (7 marches) -> porte de l'annexe -> lavabo + vestiaire -> porte intérieure (sas) -> postes (pétrin, diviseuse, qualité, conditionnement, maintenance) -> issue de secours -> cour. Le cheminement jaune longe les machines ; la traversée de la voie du cariste est un passage piéton marqué.
- **Véhicules** : route -> portail -> aire devant les quais (camion T1 en D1, camion T2 en D2, un seul sens, cabine à droite) -> route. Le cariste n'a de voie que dans le hall et sur le quai ; la cour est réservée aux camions.

Détail des arêtes vérifiées :

| flux | de | vers | moyen | résultat |
|---|---|---|---|---|
| matiere_pain | route | quai_D1 | camion | OK |
| matiere_pain | seuil_D1 | pick_farine | transpalette | OK |
| matiere_pain | pick_farine | poste_mx | pied | OK |
| matiere_pain | MX.out | DV.in | machine | OK |
| matiere_pain | DV.out | PR.in | machine | OK |
| matiere_pain | PR.out | FO.in | machine | OK |
| matiere_pain | FO.out | C2.in | machine | OK |
| matiere_pain | C2.in | C2.out | convoyeur | OK |
| matiere_pain | C2.out | C3.in | machine | OK |
| matiere_pain | C3.in | C3.out | convoyeur | OK |
| matiere_pain | C3.out | SL.in | machine | OK |
| matiere_pain | SL.out | BG.in | machine | OK |
| matiere_pain | BG.out | C4.in | machine | OK |
| matiere_pain | C4.in | C4.out | convoyeur | OK |
| matiere_pain | C4.out | PT.in | machine | OK |
| matiere_pain | pick_pal1 | seuil_D2 | chariot | OK |
| matiere_pain | quai_D2 | route | camion | OK |
| matiere_farine | silo1 | MX.in | tuyau | OK |
| personnes_equipe | parking | vestiaire | pied | OK |
| personnes_equipe | vestiaire | sas_hall | pied | OK |
| personnes_equipe | sas_hall | poste_dv | pied | OK |
| personnes_equipe | sas_hall | poste_pt | pied | OK |
| personnes_equipe | sas_hall | poste_qual | pied | OK |
| personnes_equipe | sas_hall | poste_c3 | pied | OK |
| personnes_equipe | poste_pt | sortie_issue | pied | OK |
| personnes_equipe | sortie_issue | parking | pied | OK |
| vehicules_cour | route | quai_D1 | camion | OK |
| vehicules_cour | route | quai_D2 | camion | OK |

## 4. Inventaire « rien sans raison » (une ligne par élément : ce qu'il fait, ce qui le porte, d'où il vient / où il va)

| id | type | position (u, v) m | cap | rôle / raison |
|---|---|---|---|---|
| T1 | camion | 11.00, 2.70 | 0° | livre les ingrédients au quai de réception D1 (camion fourgon à rideau latéral relevé, en cours de déchargement) |
| T2 | camion | 11.00, 6.35 | 0° | emporte les palettes de caisses de pain, en cours de chargement au quai D2 |
| silo1 | silo | 12.30, 0.72 | 0° | stocke la farine en vrac (reçue par camion-silo pneumatique, prise de remplissage à 1,3 m) |
| silo2 | silo | 14.00, 0.72 | 0° | second silo identique (farine) : un en service pendant que l'autre se remplit |
| transfo | transformateur | 17.00, 9.00 | 0° | transforme le courant haute tension du réseau en basse tension pour le four et les machines |
| compresseur | compresseur | 19.00, 9.10 | 0° | air comprimé pour les vérins de la diviseuse et de l'ensacheuse (tuyau vers le hall) |
| voiture1 | voiture | 13.70, 9.00 | 0° | voiture du chef d'équipe, sur sa place de parking |
| benne_ext | benne | 8.70, 9.35 | 0° | benne à déchets : emballages, palettes cassées, pain invendable |
| arbre1 | arbre | 1.20, 9.95 | 0° | arbre d'alignement (décor) |
| pal_farine | palette | 9.85, 1.45 | 0° | sacs de farine et d'ingrédients reçus du camion T1, à verser au pétrin |
| tp1 | transpalette | 10.30, 2.70 | 180° | décharge une palette du camion T1 vers l'aire de réception (poussée par le réceptionnaire) |
| MX | petrin | 8.35, 2.80 | 180° | pétrit farine, eau, levure : reçoit la farine du silo (tuyau) et les sacs |
| DV | diviseuse | 7.05, 2.80 | 180° | divise la pâte en pâtons et les arrondit |
| PR | pousse | 5.65, 2.80 | 180° | cabine de pousse : les pâtons lèvent 45 min à 28-40 °C |
| FO | four_tunnel | 3.25, 2.80 | 180° | cuit le pain à 230 °C (gaz de ville, conduite jaune par le mur du fond) ; hotte et cheminée vers le toit |
| C2 | convoyeur | 1.25, 2.80 | 90° | reprend le pain à la sortie du four et le tourne vers la zone de refroidissement |
| C3 | convoyeur | 1.25, 5.20 | 0° | refroidit le pain 40 min à l'air ambiant (convoyeur à mailles ; la spirale réelle est comprimée) |
| SL | trancheuse | 5.80, 5.20 | 0° | tranche le pain (lames sous carter transparent) |
| BG | ensacheuse | 6.95, 5.20 | 0° | met le pain tranché en sacs (film), soudure à chaud |
| C4 | convoyeur | 7.65, 5.20 | 0° | amène les sacs sous le détecteur de métaux puis à la table de conditionnement |
| MD | detecteur_metaux | 8.10, 5.20 | 0° | détecte les corps étrangers métalliques avant mise en caisse (contrôle qualité) |
| PT | table | 9.15, 5.20 | 0° | table de conditionnement : on met les sacs en caisses |
| ch_pl1 | chariot_plaques | 2.40, 4.20 | 0° | chariot à plaques plein de pains en attente (tampon quand le convoyeur de refroidissement est saturé) |
| ch_pl2 | chariot_plaques | 3.60, 7.15 | 0° | chariot à plaques vide, en attente de lavage |
| pal_exp2 | palette | 8.30, 7.15 | 0° | palette en cours de remplissage : le conditionneur y pose les caisses de pain |
| pal_exp1 | palette | 6.30, 7.15 | 0° | palette de caisses de pain finie, filmée, en attente de chargement par le cariste |
| CH | chariot | 10.25, 6.35 | 0° | charge la palette de caisses de pain sur le plateau du camion T2 (le chariot entre sur le plateau par le niveleur) |
| arm1 | armoire_elec | 1.25, 1.50 | 0° | armoire de la ligne : alimente le four, le pétrin et les convoyeurs (câbles) |
| lav1 | lavabo | 3.30, 9.28 | 0° | lavage des mains obligatoire avant d'entrer en zone alimentaire |
| casiers | casiers | 1.15, 8.85 | 90° | vestiaire : le personnel y range ses effets et prend sa blouse |
| benne_int | benne | 1.45, 6.70 | 90° | bac à rebuts : pains non conformes retirés au contrôle qualité |
| tp_exp | transpalette | 4.90, 7.20 | 0° | transpalette de réserve près du stock fini (à vide) |

Éléments de coque : toit à deux pans (lanterneaux, panneaux PV, solin de cheminée), bardage sur socle brique, 2 gouttières avec descentes, escalier extérieur et auvent de l'annexe, groupe de ventilation sur le toit de l'annexe, bornes jaunes, caniveau de quai, marquages.

## 5. Portes

D1 et D2 : portes sectionnelles de quai 2,6 x 2,8 m (relevées), butoirs, niveleur, feu de quai ; Pa : porte piéton de l'annexe (0,95 x 2,15 m, ouverte, escalier de 7 marches) ; Pint : porte intérieure annexe -> hall ; Pissue : issue de secours verte sur la face +v.

## 6. Acteurs (un verbe, un poste, un outil, une tenue)

| id | métier | verbe | poste | outil | tenue |
|---|---|---|---|---|---|
| a_cariste | ouvrier_usine | charge la palette | CH | chariot élévateur | charlotte, gilet HV, chaussures de sécurité |
| a_petrin | cuisinier | alimente le pétrin | MX | sac de farine | charlotte, blouse blanche, tablier |
| a_diviseuse | ouvriere_usine | surveille la diviseuse | DV | panneau de commande | charlotte, blouse blanche |
| a_qualite | technicienne | contrôle la qualité | MD | tablette | charlotte, blouse, lunettes |
| a_conditionnement | cuisinier | met en caisses | PT | caisse de pain | charlotte, tablier |
| a_mainteneur | ouvrier_usine | répare le convoyeur | C3 | clé plate | casque, gilet HV, gants |
| a_reception | ouvrier_usine | pousse le transpalette | tp1 | transpalette | casque, gilet HV, chaussures de sécurité |
| a_chauffeur | conducteur_camion | signe le bon | T1 | presse-papiers | gilet HV, chaussures de sécurité |
| a_arrivee | technicienne | rejoint son poste | Pa | aucun (arrive du parking) | blouse, charlotte |

## 7. États, densité, compression

- **États.** Sale / propre : farine au sol et poudrage sous le pétrin, quai taché devant D1 ; la sortie (tranchée, ensachée) est propre. Plein / vide : palette de farine pleine, palette d'ingrédients entamée, palette de caisses à 45 %, chariot à plaques plein et chariot vide, benne de rebuts remplie à moitié. Marche / arrêt : four allumé (bouche orange, panache), voyants verts sur les machines en marche.
- **Densité.** 9 humains actifs (cariste, boulanger au pétrin, opératrice diviseuse, contrôle qualité, conditionneur, mainteneur, réceptionnaire, chauffeur, salariée qui arrive) pour un effectif jeu de 16 emplois : l'écran montre un échantillon (F+12), la capacité réelle est plus grande que l'effectif visible (équipes de 2 x 8 h). 100 % en EPI : charlotte, gilet haute visibilité, chaussures de sécurité, casque pour le quai et la maintenance, blouse en zone alimentaire.
- **Compression (échelle B).** Four tunnel : 3,1 m au lieu de 12 à 36 m ; cabine de pousse : 1,5 m au lieu de 15 à 30 m ; refroidissement : 4 m au lieu de 40 min de spirale. Silo : 2 sur 4 à 8 ; objets à leur taille réelle ; seul le NOMBRE d'éléments est comprimé (échelle B).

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
