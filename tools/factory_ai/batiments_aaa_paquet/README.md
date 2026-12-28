# Paquet de rendu des bâtiments AAA (Blender, autonome)

1. Prérequis : Blender 5.x (testé : module bpy 5.3 ; 4.2+ probable mais non testé) (Mac : /Applications/Blender.app). Rien d'autre (numpy est fourni par Blender ; aucun accès réseau, aucun chemin du conteneur).
2. Tout le lot (reprise automatique, Metal activé) : `./lancer.sh ~/Documents/u2-rendus/batiments --ppc 792 --samples 256` (deux fois la résolution ; sans options : 396 px / 64 échantillons du manifeste).
3. Une commande Blender seule : `Blender --background --python rendre.py -- --manifeste manifeste.json --sortie png --gpu [--lot habitat|commerces|bureaux|equipements] [--ids a,b] [--max 10] [--force]`.
4. `manifeste.json` : un rendu par entrée (id, lot, étages visibles, ppc, échantillons, nom du PNG) ; `python3 maj_paquet.py` le régénère (et recopie les sources dans `src/`) depuis le catalogue du dépôt.
5. Reprise : un PNG déjà présent est sauté ; écriture sous nom provisoire puis renommage (une coupure ne laisse aucun fichier à moitié rendu) ; `temps.txt` = durées, `erreurs.txt` = échecs.
6. Sans GPU (ou GPU=0) : processeur, même image au bruit près. Soleil, ciel, caméra et étalonnage sont fixés dans `src/` : le même résultat que dans le conteneur.
7. Retour : seuls les PNG (`aaa_<id>.png`) reviennent ; les copier dans `wall-street-empire/assets/batiments_aaa/` puis `python3 wall-street-empire/tools/batiments_aaa_donnees.py` (WebP + ancres) et reconstruire.
8. Résolution : ppc 396 = losange de dalle de 396 px (1x) ; 792 = 2x ; le jeu cale le losange sur la case et relit les ancres dans l'image : aucun code à changer.
9. Contenu : 84 rendus (habitat 44, commerces 14, bureaux 7, équipements 19) ; 31 sont des équipements sur 1 à 20 cases (police, pompiers, écoles, mairie, hôpital, supermarchés, banque, siège, R&D, entrepôt, data center). Durées mesurées (conteneur, 2 cœurs, 64 échantillons, 1x) : 13 à 60 s par sprite (maison 15-30 s, immeuble 45-60 s) ; sur le Mac (10 cœurs, Metal, 2x, 256 échantillons) : non mesuré, à lire dans temps.txt.
10. Ne touche à aucun fichier hors du dossier de sortie.
