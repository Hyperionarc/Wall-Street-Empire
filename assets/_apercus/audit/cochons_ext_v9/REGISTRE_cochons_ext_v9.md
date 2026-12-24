# Registre producteur - cochons ext v9 (recos de reaudit_cochons_ext_v8.md)

v8 intacte. Fichier `pilote/ferme_cochons_ext_v9.png`. Scripts `porcs_v9_compose.py`, `porcs_v9_couloir.py`, `porcs_v9_sprites.py`, `verifier_porcs_v9.py` (= v8 + detection de taches de peau adaptee, voir plus bas). Tuiles x2 + crops x5 lus. Verdict a l'auditeur independant. Batiment (toit, murs), camion, silos et humains actifs conserves.

| Reco de l'audit v8 | Traitement | Resultat |
|---|---|---|
| porcs a 14-16 px, regeneres plus nets (tete, pattes, groin) | nouveaux sprites : bibliotheque HD de l'interieur (24 poses, 4 caps) reduite en 2 temps, accentuation douce, peau plus saturee ; 4 poses (debout, marche, tete basse, couche) | 15 x 12 px, tete / oreilles / pattes visibles ; 57 porcs |
| ouvriers -20 % (~20 px) | facteur 1,35 -> 1,08 | ~25 px de haut (hauteur de sprite) |
| trappe plus grande et lisible a zoom 1 | trappe 1,5 x 2,4 m (9 -> 12 x 24 px), cadre blanc, liseré jaune, 9 lanieres, panneau bleu a fleche au-dessus ; couloir elargi a 1,8 m au coude | lisible a 100 % |
| porcs du couloir orientes (sprites -u) | nouveaux caps -u/-v : 4 porcs cap +v dans le bras nord-sud, 2 cap -u vers la trappe | sens de marche lisible |
| flexible qui croise la lisse | flexible en arche vers le haut (passe au-dessus de la cloture) | ne longe plus la lisse |
| ouvrier du quai actif | sprite « releve sur planchette » (gilet bleu, planchette jaune) au lieu de bras ballants | tache lisible |
| ouvrier derriere la benne, pieds caches | place devant les bacs, pieds visibles | pieds visibles |
| quelques porcs couches hors de l'abri | 14 couches hors abri + 6 sous l'abri (poses couchees de la bibliotheque HD) | lisibles |
Verification : `verifier_porcs_v9.py` 39/39 OUI. Changement par rapport a v8 : detection P2 des taches de peau (seuils L>50, a>10) adaptee aux sprites HD (comptage 54 pour 57 porcs ; la terre claire peut en compter 1-2) ; distance mini entre pieds 1,1 m. Diff v8 -> v9 : 19 356 px ; dans l'emprise du batiment : 2 561 px = trappe, ouvriers et flexible (jamais le toit ni les murs).
Defauts restants : porcs de 15 px encore petits a 100 % (pas de gros plan possible a cette echelle) ; hauteur des ouvriers estimee a l'oeil par l'audit (1,75 m non mesure en absolu) ; citerne tres inox, toit gris uni (inchanges).
