# Audit des sprites — ce qui reste à améliorer (revue complète)

Revue visuelle de assets/factory_hd (268) et assets/phase2_hd (151 hors sols/routes/forêts).
Référence qualité = lot cloud « plastiques » (réaliste, matières, lumière). Style cible unique : réaliste.
Les sprites « jouet / argile / pâte à modeler » (aplats lisses, pas de détails) sont à refaire.

## Priorité 1 — manquants ou très faibles (Rémy les a pointés ou ils sont visibles dans le jeu)
- puits_petrole : tour grise filaire isolée → vrai DERRICK de forage (tour treillis rouge/blanc, plancher de forage, tuyauterie, bac) + variante pompe à balancier (« cheval ») sur dalle de terre, bacs de stockage.
- puits_gaz : vanne bleue jouet → tête de puits gaz avec torchère, réservoirs, tuyauterie.
- gisement_petrole, gisement_gaz : dalles lisses noires → terrain pétrolifère réaliste (sol, flaques, petits derricks).
- scierie : en cours (parc à bois géant en plein air + hall de sciage sous toit). Remplace bat_scierie / scierie_exterieure (abri minuscule).
- chariot_elevateur_bigbag : en cours (cariste au poste, charge sur les fourches).

## Priorité 2 — extraction et matières (style argile/jouet)
- gisement_* : argile, bauxite, charbon, cuivre, fer, graphite, lithium, nickel_chrome, or, phosphate, potasse, sel, silice, zinc (blobs lisses) → vrais affleurements/veines/tas réalistes.
- mine_* : bauxite, charbon, cuivre, cuivre_niveau3, fer, graphite (une locomotive ?!), lithium (bassins), nickel_chrome, or, phosphate, potasse, sel, zinc → sites miniers réalistes (chevalement, convoyeur, terril, camions).
- carriere, carriere_argile, carriere_silice, concasseur_recyclage, camp_bucherons.
- bac_* de phase2 : argile, graphite, phosphate, potasse, zinc, soufre (seaux vides ou couleur flashy), chrome, nickel, lithium, sel, silice, terres_rares, bauxite → bacs/big bags/tas avec la vraie matière (cohérents avec bac_charbon, bac_minerai_fer de factory_hd).
- aimants_terres_rares, lingots_aluminium / laiton, sacs_alumine / engrais, briques_palette, barres_galva / inox (corrects mais lisses, repasser si le temps).

## Priorité 3 — énergie, industrie, infrastructures
- centrale_solaire (juste des panneaux), eolienne (nue, sans socle ni sol), pylone_electrique (minuscule), centrale_charbon, centrale_nucleaire.
- usine_petite_f1, usine_moyenne_f2, usine_grande_f3, usine_f4_mega, fonderie, entrepot, data_center, data_center_campus, centre_rd, terminal_portuaire, grue_portique, chantier_* (8), station_tv, agence_immo, banque, yacht_club, stade_sport.
- port_* (navires, remorqueur, ferry, voilier, bateau de pêche), navire_cargo, port_porte_conteneurs, port_terminal_vrac.
- fermes : fcattle, fchicken, fpig, fsheep, fcorn, fcotton, frapeseed, frubber, fsugar, fvine, fwheat (parcelles peu détaillées), tracteur, hangar_ferme, bat_ferme_* (corrects, à garder).

## Priorité 4 — machines et intérieur d'usine (style jouet, à harmoniser avec le lot plastiques)
presse, machine_injection_plastique (garder presse_injection_robot du cloud), malaxeur_industriel, cuve_inox, reacteur_chimique, four_industriel, four_rotatif_ciment, ligne_conditionnement, manufacturing_unit, machine_assemblage, machine_decoupe_laser, machine_a_coudre_*, table_de_coupe_tissu, bobineuse_filature, robot_6_axes (+4 poses), raffinerie_* (3), torchere_raffinerie, convoyeur_droit/coin (+ variantes vides en simples dalles), quai_chargement, rack_stockage/rack_vide, transpalette, chariot_elevateur (jaune, jouet) et chariot_elevateur_charge, palettes de marchandises (planches_bois, peaux_cuir, plaques_acier, rouleaux_*), ouvriers (4 vues minuscules), mannequin, extincteur, panneau.

## Priorité 5 — ville (style « maquette sur socle vert » volontaire, à décider avec Rémy)
maison_n*, immeuble_n*, boutiques, supermarchés/hypermarchés (parkings jouets), tours, gratte-ciel, hôpital, école, mairie, église, etc. Cohérents entre eux et lisibles ; ne pas refaire sans décision de Rémy.

## Déjà au niveau (ne pas refaire)
Lot cloud « plastiques » (19) + corrections ; aeroport_terminal ; bat_ferme_* (étables/poulaillers) ; animaux ; conteneurs ; camions cloud.
