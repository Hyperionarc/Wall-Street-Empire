# Plan d'exécution — Wall Street Empire en triple A

Règles : rien dans le jeu par défaut avant la validation de Rémy ; tout derrière des interrupteurs ; aucun push sans « pousse » ; aucune image montrée sans audit sévère indépendant (critère : crédible face à un jeu AAA actuel) ; cohérence de toute la ville (pas de patchwork).

## Étape 0 — Bible visuelle (cloud, en cours)
Une seule direction pour tout : lumière (soleil 0,80/0,35/−0,70), palette par zone, matériaux, échelle (28 px/m), ombres, saison. Chaque producteur la lit avant de produire.

## Étape 1 — Audit de l'existant (cloud, en cours)
Audit sévère de la ville entière (terrain + routes + bâtiments + équipements). Sortie : `assets/_apercus/audit/AUDIT_VILLE_ENTIERE.md`. Les défauts classés deviennent la liste de reprise.

## Étape 2 — Reprise du terrain (cloud)
Herbe sans rayures (variation lente, brins, trèfles, bordures), terre/gravier/béton/pavé crédibles, esplanade du mall, hôpital, vraies ombres portées. Rendu 1× en conteneur pour juger, 2× sur le Mac.

## Étape 3 — Reprise des bâtiments (cloud, selon l'audit)
Palette plus riche par quartier, façades en relief (balcons, corniches, devantures), matériaux, variété. Types manquants : Mall central 10×10, aéroport, phare/réservoirs du port, station de pompage.

## Étape 4 — Port v2 (cloud, en cours)
Vitesses réalistes, conteneurs sourds, portiques acier, coque détaillée. Audit, puis décision de Rémy.

## Étape 5 — Rendu haute définition (Mac, demain)
Terrain : 115 tuiles déjà rendues (792 px). Bâtiments : 119 sprites (1 à 2 h). Retour des images : demande de push des seules images en attente.

## Étape 6 — Intégration et interrupteur unique
`?rendu=aaa` active terrain + bâtiments + ombres + vie + eau + port ensemble. Build, tests (t138, t15, t146 : 37 PASS), captures avant/après, audit final de la ville entière.

## Étape 7 — Décisions de Rémy (jeu, pas graphisme)
Vaches (v7 gardé ou modèle fait main), arbre de recherche v2, recommandations WW3 Supremacy, ville vivante, eau v2, humains v3, prix.

## Critère de sortie
Un auditeur indépendant sévère donne « LIVRABLE » à la ville entière à 100 % et 300 %, puis Rémy valide les goûts. Sinon, retour à l'étape 2 ou 3.
