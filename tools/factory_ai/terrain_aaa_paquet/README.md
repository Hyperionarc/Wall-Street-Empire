# Paquet de rendu du terrain AAA (Blender, autonome) : routes, sols, herbe v2 (herbe.py), parcelles, esplanade du Mall et abords de l'hôpital (lieux.py), gisements, champs

1. Prérequis : Blender 5.x (testé : module bpy 5.3.1). Rien d'autre : numpy est fourni par Blender ; ni Pillow ni scipy ; aucun réseau ; aucun chemin du conteneur.
2. Tout le lot (reprise automatique, Metal activé) : `./lancer.sh ~/Documents/u2-rendus/terrain/png --ppc 1584 --samples 256` (sans options : valeurs de manifeste.json).
3. Une commande Blender seule : `Blender --background --python rendre.py -- --sortie png --gpu [--ppc 792] [--samples 256] [--filtre ta_herbe|ta_route|ta_gis|ta_champ] [--lot 1/2] [--ids a,b] [--max 12] [--force] [--liste]`.
4. `manifeste.json` : une entrée par tuile (id, famille, variante, nom du PNG) ; `python3 tools/factory_ai/terrain_aaa/maj_paquet.py` le régénère et recopie les sources dans `src/` depuis le dépôt.
5. Reprise : un PNG déjà présent est sauté ; écriture sous nom provisoire (`.encours.png`) puis renommage atomique ; `temps.txt` = durées, `erreurs.txt` = échecs ; code de sortie 0 = fini, 3 = reste à faire, 4 = rien n'aboutit.
6. Sans GPU (`GPU=0`) : processeur, même image au bruit près. Résultat déterministe (graines fixes) : un lot rendu ailleurs se raccorde aux autres tuiles.
7. Sorties : `ta_<famille>_<n>.png` RVBA, largeur = ppc, hauteur = ppc/2, fond transparent. Seuls ces PNG reviennent.
8. Retour (conteneur) : copier les PNG dans un dossier, puis `python3 tools/factory_ai/terrain_aaa/convertir.py <dossier_png> wall-street-empire/assets/terrain_aaa_v2` (WebP + manifest.json ; la v1 `assets/terrain_aaa` reste intacte, le jeu charge la v2 puis retombe sur la v1) et reconstruire. Le jeu plafonne la cuisson du sol à 792 px de large par tuile.
9. Résolutions : 396 = x1, 792 = x2 (suffisant pour le zoom maximal actuel du jeu), 1584 = x4 (archive ou zoom futur ; 5 Mo par PNG). Texture procédurale à 1024 points par 10 m : au-delà de x2 le gain vient surtout des lames 3D et du relief.
10. Ne touche à aucun fichier hors du dossier de sortie.
