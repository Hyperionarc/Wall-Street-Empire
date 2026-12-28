# Vaches v8 : recherche (modèles libres, références anatomiques) et méthode

## A. Modèles 3D de vache sous licence libre (CC0 / MIT / BSD / Apache)

Aucun n'a été téléchargé ni utilisé : les modèles CC0 trouvés sont soit stylisés (low poly), soit sans fichier vérifiable.

| Modèle | Licence affichée | URL | Verdict |
|---|---|---|---|
| « Cow » (goldenranger915), GLB, Holstein, 6 clips | CC0 1.0 (page de l'atelier) | https://www.summerengine.com/asset-store/library-cow | bouton Download sans URL de fichier (compte requis probable), polycount et rig non indiqués, qualité non vérifiable : non téléchargé |
| « low poly cow » (xTerryx), cow.blend ~1,1 Mo | CC0 (page OpenGameArt ; la page elle-même renvoie 403 au fetch, licence lue dans le résultat de recherche) | https://opengameart.org/content/low-poly-cow | volontairement low poly : pas le réalisme visé |
| Animaux de ferme Quaternius (itch / OpenGameArt) | CC0 (résultat de recherche) | https://quaternius.itch.io/lowpoly-animated-animals | stylisé low poly |
| Cow Holstein (CGTrader, TurboSquid, Fab, Cults3D) | « Royalty Free », payant ou licence propriétaire | divers | exclus (ni CC0 ni MIT/BSD/Apache) |

Exclus d'office comme demandé : CC-BY, non-commercial, génération Hunyuan3D / Stable Fast 3D.
Raison supplémentaire de ne pas adapter un modèle extérieur : la chaîne exige le squelette à 3 os par patte, 12 robes calculées sur les coordonnées de repos, les poses (marche, mange, boit, traite, couchée) et l'ancrage des pieds ; une retopologie d'un modèle tiers aurait demandé de refaire le skinning et le patron des robes sans gain de licence.

## B. Références anatomiques (mesures)

- Penn State Extension, Growth charts for dairy heifers (https://extension.psu.edu/growth-charts-for-dairy-heifers) : Holstein adulte (24 mois) 590 à 701 kg, hauteur au garrot 139,7 à 144,8 cm ; largeur de hanches ~50,8 à 52,7 cm (22 mois) ; veau de 2 à 3 mois : 86 à 129 kg, garrot 86 à 97 cm, largeur de hanches 18 à 20 cm.
- Wikipedia, Holstein Friesian cattle : 680 à 770 kg, 145 à 165 cm.
- PDCA Unified Scorecard / échelle linéaire Holstein (https://4h.extension.wisc.edu/files/2025/05/PDCA-Unified-Scorecard_2025.pdf, https://cortland.cce.cornell.edu/resources/pdca-unified-scorecard) : stature idéale ~56 pouces (142 cm) ; pointes de hanche au-dessus des ischions d'environ 1,5 pouce (4 cm) ; angle du pied choisi raide, talon profond, paturon court et peu incliné ; pis : attache arrière haute, plancher du pis au niveau du jarret ou juste au-dessus.
- Les angles du jarret et du paturon ne sont pas donnés en degrés par ces sources ; valeurs retenues (jarret ~145 à 150 degrés, paturon ~50 degrés) = connaissance générale, à confirmer par l'auditeur.

Traduction dans le modèle (repère adulte au repos, mètres) : garrot 1,47 m, dos presque droit, hanches 1,455 m, ischions 1,26 m, plancher du thorax 0,64 m, largeur de hanches 2 x 0,256 m, tonneau 2 x 0,33 m, jarret à 0,60 m, canon 0,07 x 0,085 m, tête 0,53 m du crâne au mufle, inclinée de 37 degrés, plancher du pis 0,53 m.

## C. Méthode

Les versions v1 à v7 construisaient des tubes elliptiques fusionnés par remaillage voxel puis lissés (26 à 95 passes) : toute anatomie était effacée, d'où le corps en tube et les pattes en piquets. La v8 sculpte chaque masse (côtes, omoplate, quadriceps, fesse, gastrocnémien, jarret, canon, boulet, paturon, onglons à fente, arcade, joues, masséter, mufle, lèvre, pis à quatre quartiers, trayons) comme un volume distinct dans un champ de distance, fusionnés par min doux à rayon propre à chaque jonction, avec creux soustraits (pli du flanc, sillons des côtes, orbite, narines, sillon médian du pis). Le maillage sort par marching cubes (`sdf_vache_v8.py`, scikit-image du venv `/root/imggen/venv`), avec cache disque. Mâchoire, oreilles (feuille concave inclinée), yeux, narines sont des pièces articulées. Pelage : peau + mèches cuites (cartes) partagées entre instances, sans ombre propre.
