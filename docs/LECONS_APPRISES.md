# Leçons apprises (à lire AVANT tout travail sur le jeu ou les assets)

Tirées des journaux des sessions précédentes et des corrections de Rémy. Tout agent (moi compris) les applique sans qu'on les redise. Mettre à jour à chaque session : une erreur répétée = une règle ici.

## Façon de travailler avec Rémy
1. Réponses courtes, en français simple, sans jargon. Montrer des images avant de parler.
2. Ne jamais pousser (git push) sans son « pousse ». Commits locaux seulement.
3. Rien dans le jeu tant qu'il n'a pas validé. Ne jamais choisir à sa place entre deux versions : montrer avant/après.
4. Nuit = 21h–7h Paris : travail autonome, pas de message, rapport à 7h. Seules exceptions : images déjà auditées qu'il a demandées.
5. Il veut qu'on lui demande sa vision (maïeutique) sur les vrais choix créatifs, mais pas qu'on le harcèle de questions techniques.
6. Pas de boucle d'auto-amélioration sur les assets créatifs (il juge le niveau insuffisant) ; boucle autorisée sur le gameplay.

## Qualité : le producteur ne se juge jamais lui-même
7. Toute image passe par l'auditeur indépendant (`tools/factory_ai/PROTOCOLE_AUDIT.md`, toutes les tuiles à 100 %). Le producteur n'a lu que 3 tuiles sur 16 : refusé.
8. Tout changement de code passe par un relecteur indépendant qui REMESURE de son côté (jamais le test de l'auteur). Cette nuit : 2 verdicts faux évités (pain « perd 14 685 $/j », chaînes fausses de 62 %).
9. Une retouche corrige souvent un défaut en en créant un autre (porc sans tête, encoche dans le toit). Après chaque retouche : diff pixel contre la version précédente + relecture des zones touchées.
10. Jamais de recadrage destructif d'un animal sur l'image finale : réduire/déplacer sur le sprite ISOLÉ, puis recomposer.
11. Ne pas caler un calcul sur le résultat qu'on veut retrouver (S.fin) : chaque terme doit avoir un sens économique propre.

## Assets de fermes (retours de Rémy)
12. Chercher des fermes réelles sur Internet AVANT de dessiner. Logistique réaliste, pas d'accessoire orphelin, pas de gravier vide.
13. Silos identiques et alignés ; camion à UNE cabine collé à un quai surélevé ; animaux derrière les bâtiments ; mangeoires nettes, rondes, complètes.
14. Intérieur = même bâtiment, même équipement, mêmes couleurs, même échelle que l'extérieur ; vaches en 2 rangées face à face avec foin ; salle de traite avec griffes ; humains affairés ; cuves qui se remplissent.
15. Échelle : poule ≈ 0,45 m face à l'humain 1,75 m (tolérance de lisibilité ×1,5 max).
16. Jamais regénérer un asset verrouillé (`ASSETS_VERROUILLES.md`) : nouveau nom (_v2, _v3).

## Gameplay
17. Affichage d'abord : un verdict faux est pire que pas de verdict. Vérifier signe ET ordre de grandeur contre le net du jeu.
18. Un changement à la fois, un test qui échoue avant et passe après, aucune assertion affaiblie, aucun nouvel échec vs `wall-street-empire/docs/journal/base_tests_cycle1.md`.
19. Trois rejets de suite = pause + question dans `docs/QUESTIONS_POUR_REMY.md`.

## Technique
20. Un seul job FLUX à la fois (CPU cloud, 100-224 s par image). Sur le Mac : un seul job lourd à la fois (le Mac a planté en parallèle).
21. Mac : ne pas toucher `~/Wall-Street-Empire` ni aux autres dossiers perso ; le dossier attaché « Claude code Projets » ne contient PAS le jeu (seulement Liftbot…).
22. Pas de secrets dans le chat ; pas de dépense payante ; licences MIT/Apache/BSD/CC0 uniquement ; Blender, pas Sculta ; aucune marque dans le jeu.
23. Isométrie : `asset_qa.py` calcule l'épaisseur du flanc en supposant la pente 0,5 : sur un sprite à pente 0,65 elle surestime l'épaisseur de ~45 px (l'inventaire parlait de ~70 flancs de terre, il y en a 13 couples, dont 5 mines). Mesurer avec `tools/factory_ai/iso_audit.py` (vraie pente). Un sprite à dalle trop relevée ne se corrige pas par un écrasement uniforme (les murs raccourcissent de 20 à 38 %) : re-rendre à la caméra de `blender_iso_gabarit.py`, ou `?iso=v2` en attendant.
