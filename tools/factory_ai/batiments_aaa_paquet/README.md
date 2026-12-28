# Paquet de rendu des bâtiments AAA (Blender, autonome)

1. Prérequis : Blender 5.x (testé : module bpy 5.3 ; 4.2+ probable mais non testé) (Mac : /Applications/Blender.app). Rien d'autre (numpy est fourni par Blender ; aucun accès réseau, aucun chemin du conteneur).
2. Tout le lot (reprise automatique, Metal activé) : `./lancer.sh ~/Documents/u2-rendus/batiments --ppc 792 --samples 256` (le manifeste vaut déjà 792 px / 256 échantillons ; ajouter `--ppc 396 --samples 64` pour un essai rapide).
3. Une commande Blender seule : `Blender --background --python rendre.py -- --manifeste manifeste.json --sortie png --gpu [--lot habitat|commerces|bureaux|tours|equipements|speciaux] [--ids a,b] [--max 10] [--force]`.
4. `manifeste.json` : un rendu par entrée (id, lot, étages visibles, ppc, échantillons, nom du PNG) ; `python3 maj_paquet.py` le régénère (et recopie les sources dans `src/`) depuis le catalogue du dépôt.
5. Reprise : un PNG déjà présent est sauté ; écriture sous nom provisoire puis renommage (une coupure ne laisse aucun fichier à moitié rendu) ; `temps.txt` = durées, `erreurs.txt` = échecs.
6. Sans GPU (ou GPU=0) : processeur, même image au bruit près. Soleil, ciel, caméra et étalonnage sont fixés dans `src/` : le même résultat que dans le conteneur.
7. Retour : seuls les PNG (`aaa_<id>.png`) reviennent ; les copier dans `wall-street-empire/assets/batiments_aaa/` puis `python3 wall-street-empire/tools/batiments_aaa_donnees.py` (WebP + ancres) et reconstruire.
8. Résolution : ppc 396 = losange de dalle de 396 px (1x) ; 792 = 2x ; le jeu cale le losange sur la case et relit les ancres dans l'image : aucun code à changer.
9. Contenu : voir `manifeste.json` (lots habitat, commerces, bureaux, tours, equipements, speciaux) ; tours = gratte-ciel et tours de bureaux ou de logements (1 case, très hautes) ; equipements = police, pompiers, écoles, mairie, hôpital, supermarchés, banque, siège, R&D, entrepôt, data center (2 formes chacun) ; speciaux = hôtel, gare, église, stade, parking, stations, usines, port, centrales, puits, station média. Durées : temps.txt (conteneur : 13 à 115 s par sprite à 1x ; Mac Metal : à lire dans temps.txt).
10. Audit « ville entière » (v4) : +22 volumes d'habitat (hab_*), usines/centrales refaites (spc_*_b/_c, panaches translucides), gymnase voûté (spc_gymnase_a), ombre de contact au pied des blocs ; les anciens spc_usine*_a, spc_fonderie_a, spc_plant_a, spc_nuclear_a ne sont plus rendus.
11. Ne touche à aucun fichier hors du dossier de sortie.
