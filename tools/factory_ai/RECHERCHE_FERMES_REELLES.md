# Recherche : à quoi ressemble un vrai site d'élevage (porcs, en annexe poulets et bovins)

Recherche web faite le 2026-12-14 (lecture seule, requêtes génériques, rien du projet envoyé). Chaque ligne dit d'où elle vient.
Légende : **[lu]** = page ou PDF ouvert et lu ; **[résumé]** = seulement le résumé du moteur de recherche (page bloquée ou non ouverte) : à prendre comme indice, pas comme preuve.
Limite honnête : je n'ai trouvé aucun plan de masse coté et complet ; le schéma le plus utile est celui de l'IFIP (institut technique du porc) reproduit dans la fiche du ministère (source 1).

## 1. Les 3 enseignements qui changent notre dessin

1. **Un site porcin est coupé en 3 zones et aucun véhicule n'entre dans le bâtiment ni dans le parc.** Zone *publique* (route, parking, aire d'équarrissage), zone *professionnelle* (quai d'embarquement, silos, fosses à lisier : seuls les véhicules de service y vont), zone d'*élevage* (bâtiment + parc : personne n'y entre sans passer par le sas, aucun véhicule). Donc : camion de porcs collé au quai (jamais dans le bâtiment), camion d'aliment qui vide dans les silos depuis la voie, tonne à lisier qui pompe la fosse depuis la voie, camion d'équarrissage qui ne vient qu'à l'aire près de la route. [lu, sources 1 et 2]
2. **Les silos sont identiques et alignés, remplis depuis l'extérieur.** Silos du commerce en séries de même diamètre (6, 7, 9, 12 pieds, soit 1,8 à 3,7 m ; 3 à 47 t), 2 par bâtiment en général (2 silos de 10 à 12 t par bâtiment en volaille ; « 2 silos en tandem » par bâtiment cité pour le porc). Ils se placent pour que le camion d'aliment n'ait pas à entrer dans l'élevage et le chauffeur ouvre le silo sans entrer dans la zone d'élevage ; aucun tas d'aliment au pied (rongeurs). Pas de silos « de tailles croissantes ». [lu 1, 5, 6 ; résumé 8, 14]
3. **L'abattage n'est jamais sur l'exploitation.** Le porc sort par le quai d'embarquement dans un camion complet vers l'abattoir (trajet courant d'environ 1 h ou plus). Sur place il y a seulement : le quai, et pour les animaux morts un bac d'équarrissage sur une aire étanche près de l'entrée (enlèvement par le camion d'équarrissage, sans entrer dans l'élevage). Donc **pas d'abattoir dans notre dessin**. [lu 1, 3 ; résumé 12]

## 2. Plan type d'un site porcin réel (naisseur-engraisseur ou engraisseur)

D'après le schéma IFIP « organisation de l'élevage en 3 zones » (source 1), de l'entrée de route vers le fond :
- **Voie publique**, puis à l'entrée, **zone publique** : parking des visiteurs et du personnel (P), **aire d'équarrissage** (la plus loin possible de l'élevage, accessible depuis la route), livraison de matériel. Le personnel marche du parking jusqu'au sas.
- **Zone professionnelle** (clôture ou grillage avec portail, aire stabilisée de désinfection des roues à la limite) : **quai d'embarquement + aire de stockage des porcs**, **silos**, **fosses à lisier** (les tonnes y accèdent par la zone publique).
- **Zone d'élevage** : bâtiments reliés par un couloir de transfert hommes/animaux, **sas sanitaire** = seule entrée du personnel, **quarantaine** séparée. Aucun véhicule.
- Le quai d'embarquement sert **uniquement** à sortir les porcs (ou les cadavres) ; aucune entrée de personne ou de matériel par là ; il est en aval du vent dominant et à l'écart des entrées d'air si possible.
- Les sites français courants ont, en plus des salles : infirmerie, salle d'embarquement avec sas d'expédition, **fosse à lisier en béton**, **silos aériens à céréales**. [lu, sources 1, 9]

## 3. Équipements : nombre et dimensions réalistes (ce qu'on retient pour le jeu)

| Équipement | Réalité lue | Choix pour le jeu (60 x 60 m, 8 px/m) | Source |
|---|---|---|---|
| Silos d'aliment | diamètres 6/7/9/12 pieds (1,8 / 2,1 / 2,7 / 3,7 m), 3 à 47 t, hauteur de remplissage 11 à 33 pieds (3,5 à 10 m) ; remplis par camion à vis/souffleur ; capacité 6 à 30 m3 en France (silos à cône) | **3 silos identiques**, rayon 1,6 m (Ø 3,2 m), hauteur 8,4 m, en rangée contre le pignon (emplacement validé par Rémy), pas de tailles différentes | 6 [lu], 14 [résumé] |
| Camion d'aliment | cuve cylindrique, une cabine ; se gare sur la voie à côté des silos, ne pénètre pas dans l'élevage ; livraison tôt le matin | sprite `camion_citerne` (une cabine, cuve argentée), tuyau souple vers le dernier silo | 1, 4 [lu] |
| Quai d'embarquement | local/plateforme surélevé servant de sas ; ~3 m de large (cotes du schéma : 3 m, 2 m, 1,2 m, 1 m, 0,8 m, affectation exacte non vérifiée) ; garde-corps, barrière anti-retour, point d'eau avec tuyau, pédiluve, accès du chauffeur ; pente de rampe ~5° si rampe | **quai surélevé** 10 x 3,5 m, hauteur 1,3 m, face verticale, escalier, **sans rampe** (choix de Rémy) ; camion collé | 1, 5 [lu] |
| Camion de porcs | camion complet, ne vient que du quai, nettoyé/désinfecté avant | `camion_betail`, UNE cabine, arrière collé au quai | 1, 5 [lu] |
| Fosse à lisier | extérieure en béton, couverte (toile ou béton), reliée aux préfosses du bâtiment ; exemple d'un site : Ø 25 m (500 m2) ; en Missouri, 2 lagunes de secours sur un site de 24 000 têtes | **1 fosse ronde couverte** Ø 8,4 m (réduite pour tenir sur 60 m), regard de pompage | 7 [lu], 15 [résumé] |
| Tonne à lisier + tracteur | tonnes de 12 à 24 m3 (Pichon 12,2/15,6 ; Dangreville 18 à 24) ; accès aux fosses par la zone publique ; un seul essieu, grosses roues | tracteur + tonne verte à un essieu garés sur l'aire de pompage au pied de la fosse | 1 [lu], 15 [résumé] |
| Aire d'équarrissage | **zone publique, loin de l'élevage, près de l'entrée**, signalée dès l'entrée ; **aire étanche, bétonnée, toujours au même endroit**, camion peut manœuvrer ; loin des arbres, fils électriques, entrées de bâtiment, voie publique ; si possible cachée ; bac à roulettes et couvercle **avec palonnier** pour porcelets et petits animaux ; enlèvement sous 2 jours francs ; l'aire se nettoie après chaque enlèvement | dalle de béton au coin d'entrée, **2 bacs** verts à couvercle | 1, 3 [lu] |
| Bureau / vestiaire / sas sanitaire | unique entrée du personnel : zone sale (retirer chaussures et vêtements), douche, zone propre (tenue d'élevage) ; douche obligatoire dans certains cas ; bureau proche du périmètre avec cuisine et machine à laver les tenues ; vestiaires obligatoires si salariés | cabine préfabriquée 7 x 4,5 m collée au long pan, porte côté parking | 2, 4 [lu], 13 [résumé] |
| Parking | zone publique, loin des bâtiments, les véhicules du personnel n'entrent pas dans l'élevage ; on se gare d'abord puis on suit le protocole du sas | 3 voitures sur une aire d'asphalte à lignes blanches, face au bureau | 1, 4 [lu], 13 [résumé] |
| Route et portail | accès unique signalé ; clôture/grillage avec portail fermé autour de la zone professionnelle ; aire stabilisée de désinfection des roues à la limite des zones | route d'asphalte le long du bord, aires d'asphalte uniquement là où un véhicule vient (quai, silos, parking, pompage) | 1, 4 [lu] |
| Parc en plein air (cas « plein air ») | parcs clôturés ; auges ~30 à 35 cm par porc présent ; 1 point d'eau pour 2 parcs ; zones nues autour des cabanes, auges et abreuvoirs ; équipements espacés | parc de terre battue derrière le bâtiment (≥ 38 % de l'emprise), clôture, abri, bauge, dalle avec 3 auges + auges et abreuvoirs en sprites ; longueur d'auge ≥ 0,30 m par porc | 12 [résumé] |
| Distances | bâtiments distincts ~ 50 yards (45 m) entre eux ; bâtiment ≥ 100 yards (90 m) d'une route publique ; chargement hors de l'élevage, à la périphérie | impossible à respecter à l'échelle 60 m : le jeu garde l'ordre des zones, pas les mètres | 4 [lu] |

## 4. Circulations (qui va où)

- **Personnes** : parking (zone publique) -> sentier -> bureau/sas (seule porte du bâtiment pour le personnel) -> couloir -> salles. Visiteurs et chauffeurs ne passent pas par là.
- **Porcs vivants** : salle -> couloir -> aire de stockage -> **quai surélevé** -> camion (le chauffeur reste sur le quai et la caisse, jamais dans le bâtiment, pas de contact avec l'éleveur).
- **Aliment** : camion d'aliment sur la voie -> tuyau souple -> silo -> vis/tuyau jusqu'aux auges. Le camion n'entre pas dans l'élevage.
- **Lisier** : préfosses sous le bâtiment -> fosse extérieure -> tonne (tracteur) qui pompe depuis l'aire de pompage, accès par l'extérieur -> épandage au champ (hors site).
- **Animaux morts** : bac sur l'aire d'équarrissage près de l'entrée -> camion d'équarrissage (ne va qu'à cette aire).
- **Hors site** : abattoir, usine d'aliment, champs d'épandage.

## 5. Annexe poulets (bâtiments de volailles)

- **2 silos d'aliment de 10 à 12 t par bâtiment**, au milieu ou à une extrémité, vis vers les trémies intérieures ; remplis par camion à vis ; idéal : aliment livré dans un silo central hors de la clôture puis amené par des véhicules propres à la ferme. [résumé 10]
- Animaux morts : **composteur** ou congélateur, à l'écart des voisins et de l'habitation ; clôture et **pédiluves/arc de désinfection des roues** à l'entrée. [résumé 10]
- Enlèvement des poulets : le camion de ramassage va au quai ou à la porte de chargement, comme pour les porcs ; abattoir hors site.
- Conséquence pour notre ferme de poulets v4 (non modifiée) : un seul silo ne se voit presque jamais ; il faudrait 2 silos identiques et un composteur près de l'entrée.

## 6. Annexe bovins (laitier)

- **Camion-citerne à lait** : accès à la salle de traite séparé des chemins des vaches ; aire de chargement du camion en dur à côté de la laiterie (au moins 10 x 12 pieds, soit 3 x 3,7 m, plus abri si la citerne remplace le tank) ; tank à lait près de la salle de traite. [résumé 11]
- **Lisier** : fosse ou lagune placée en contrebas pour que la salle de traite, la dalle d'ensilage et l'aire d'hivernage s'y écoulent ; ne pas y envoyer l'eau propre. **Silo couloir / dalle d'ensilage** et table d'alimentation avec place pour que le camion d'aliment tourne. [résumé 11]
- Conséquence pour notre ferme de bovins v2 (non modifiée) : prévoir fosse à lisier + tracteur à tonne et dalle d'ensilage près de la route.

## 7. Sources

1. Fiche « Mesures de biosécurité en élevage porcin » (ministère de l'Agriculture, DRAAF Nouvelle-Aquitaine, schémas IFIP : 3 zones, quai d'embarquement, livraison d'aliment, équarrissage, tonnes à lisier) [lu] : https://draaf.nouvelle-aquitaine.agriculture.gouv.fr/IMG/pdf/ppa-mesure-bio-securite_cle8b83b9.pdf
2. Réussir Porc, « Trois points de passage à protéger » (sas sanitaire, quarantaine, quai d'embarquement) [lu] : https://www.reussir.fr/porc/trois-points-de-passage-proteger-pour-entrer-ou-sortir-des-elevages-de-porcs
3. Secanim, règles de collecte des cadavres (aire d'enlèvement, bac avec palonnier, délais) [lu] : https://www.saone-et-loire.gouv.fr/index.php/contenu/telechargement/22167/189882/file/fiche_secanim_sur_les_regles_de_collecte_en_elevage.pdf
4. Université du Missouri, guide G2340 (distances, clôture, bureau près du périmètre, silos hors de l'unité, chargement à la périphérie, mortalité) [lu] : https://extension.missouri.edu/publications/g2340
5. Université d'Illinois, « Loading & unloading pigs biosecurely » (aire de chargement à 65-165 pieds, pente 5°, sens unique, ligne de séparation) [lu] : https://vetmed.illinois.edu/swine-biosecurity/wp-content/uploads/sites/168/2022/08/loading-unloading-pigs-biosecurely.pdf
6. Hog Slat, fiche des silos d'aliment (diamètres 6 à 12 pieds, 3 à 47 t, hauteurs de remplissage) [lu] : https://hogslat.com/images/products/manuals/hog-slat-bulk-feed-bin-information-flyer.pdf
7. Université du Missouri, G3402 (site de 24 000 porcs, fosse centrale, entrée « danoise », 2 lagunes de secours) [lu] : https://extension.missouri.edu/publications/g3402
8. Fiches techniques de silos d'aliment à cône (diamètres 2,3 à 2,8 m, 5 à 30 m3) [résumé] : https://www.alliance-elevage.com/documents/0401884_FT.pdf
9. Dossier d'élevage de 525 truies (fosse béton, silos aériens) [résumé] : https://manche.gouv.fr/contenu/telechargement/61330/472372/file/Examen%20cas%20par%20cas%20scea%20du%20grand%20melon%2006-2024-1.pdf ; inspection d'un site avec salle d'embarquement et sas d'expédition [résumé] : https://www.georisques.gouv.fr/webappReport/ws/installations/inspection/qcaPI3raHR8AVRWzpqdANWJCpJAc2ba4
10. ThePoultrySite, biosécurité des poulets de chair (2 silos de 10-12 t, composteur, clôture) [résumé] : https://www.thepoultrysite.com/articles/broilers-biosecurity/
11. Teagasc, manuel d'infrastructure laitière ; guides californien et néo-zélandais (camion à lait, lisier) [résumé] : https://teagasc.ie/wp-content/uploads/media/website/publications/2017/Dairy-Farm-Infrastructure-Handbook-Moorepark2017-(V3).pdf ; https://www.dairynz.co.nz/media/x0thbd2x/building_a_new_dairy_booklet.pdf
12. Chambres d'agriculture (Pays de la Loire, Bretagne), élevage de porcs en plein air (aménagement des parcs, auges, abreuvoirs) [résumé] : https://rd-pays-de-la-loire.chambres-agriculture.fr/fileadmin/user_upload/National/FAL_commun/publications/Pays_de_la_Loire/2020/2020_Tuies_bio_plein_air_Fiche_04_Amenagement_de_la_parcelle.pdf ; https://produire-porc-bio.chambre-agriculture.fr/fileadmin/user_upload/Bretagne/186_Eve-secuporcbio/Publications/porc-plein-air-guide-installation-2019.pdf
13. Réussir Porc, vestiaires et locaux du personnel [résumé] : https://www.reussir.fr/porc/comment-amenager-des-vestiaires-fonctionnels-et-confortables-en-elevage-de-porcs ; https://www.reussir.fr/porc/des-locaux-confortables-pour-accueillir-les-salaries
14. Silos d'aliment (Sirus, Babystar : Ø 2,3 à 2,8 m, 5 à 30 m3) [résumé] : https://www.hellopro.fr/silo-de-stockage-2005355-fr-1-feuille.html
15. Tonnes à lisier et fosses : https://www.reussir.fr/pichon-deux-tonnes-lisier-de-12-et-15-m3 ; fosse extérieure Ø 25 m : https://www.hautes-pyrenees.gouv.fr/contenu/telechargement/13417/93124/file/32_pj_21_-_capacite_de_stockage.pdf [résumé]
16. Transport des porcs charcutiers vers l'abattoir (trajets d'environ 1 h, abattoir sur un autre site) [résumé] : https://pig-world.co.uk/?p=3451
17. Pork Checkoff, biosécurité (ligne de séparation, parking éloigné, enlèvement des morts, lavage des camions) [résumé, page bloquée à l'ouverture] : https://porkcheckoff.org/pork-industry-tools/biosecurity/
