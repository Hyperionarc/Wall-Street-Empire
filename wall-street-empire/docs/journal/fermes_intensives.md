# Fermes intensives (proposition de conception, à valider par Rémy)

Idée : après l'élevage en plein air, deux niveaux supérieurs qui concentrent la production sur peu de surface, contre plus de capital, d'énergie et de risque.

## 1. Immeuble d'élevage de porcs (inspiré des « hôtels à cochons » chinois)
- Emprise 3×3 à 4×4 cases, 6 à 12 étages visibles, rampes de camions en façade, grandes cheminées de ventilation, silos d'aliment au pied.
- Production : environ 10 à 20 fois plus de porcs par case que le plein air.
- Contraintes : capex très élevé, électricité et eau, traitement des effluents (sinon amendes et plaintes du voisinage), biosécurité.
- Risque : une épidémie (peste porcine) se propage vite dans le bâtiment : perte de tout le cheptel si la biosécurité est faible.
- Accès : déblocage par recherche ou palier d'exploitation (à choisir).

## 2. Ferme verticale (inspirée des fermes en étages sous LED)
- Emprise 2×2 à 3×3, tour de 6 à 10 niveaux, bardage sombre, lueur rose/violette des LED visible la nuit.
- Production : salades, herbes, fraises, tomates ; environ 100 fois la surface en rendement, eau réduite de 95 %, aucun pesticide, aucune sécheresse.
- Contraintes : très forte consommation d'électricité (lien avec les centrales), capex énorme, coût au kilo élevé : rentable seulement si l'énergie est bon marché.
- Risque : une hausse du prix de l'énergie peut la rendre déficitaire ; panne = récolte perdue.

## À ne pas faire
- Aucune marque ni nom réel dans le jeu (pas de nom d'entreprise ou d'investisseur).

## Visuels
Même méthode que le pilote aligné (gabarit à la projection du jeu, proportions mesurées, aucune couche de terre sous le bâtiment). Une planche de propositions avant intégration.

## Contraintes propres aux tours (à traiter APRÈS l'essai à plat)
Raison donnée par Rémy : l'élévation cache ce qui est derrière (terrain, bâtiments) et crée des contraintes de vue isométrique.
- Ordre de profondeur : la tour passe devant tout ce qui est au nord/ouest de son emprise ; vérifier le tri de profondeur du jeu pour un objet de plusieurs cases de haut.
- Zone masquée : calculer la zone cachée derrière une tour de N étages (hauteur × pente) ; options : interdire la construction dans cette zone, ou rendre la tour semi-transparente au survol/sélection, ou bouton « vue dégagée ».
- Hauteur maximale autorisée dans le contrat de jeu (contrat_jeu.json) et test d'imbrication avec des voisins derrière.
- Rotation de la vue : à examiner si le jeu a une caméra tournante.
