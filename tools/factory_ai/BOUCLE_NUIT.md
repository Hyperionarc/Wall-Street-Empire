> **Remplacé par `wall-street-empire/docs/BOUCLE_GAMEPLAY.md` (Rémy : la boucle ne porte pas sur les assets créatifs mais sur le gameplay).**

# Boucle de nuit : règles et file de travail

Demandée par Rémy (« une boucle persistante pour continuer d'améliorer le jeu toute la nuit »). Lue à chaque réveil de la boucle.

## Règles absolues (celles de Rémy, ne jamais les assouplir)
1. **Aucun git push.** Commits locaux seulement, avec les deux lignes de fin habituelles (Co-Authored-By + Claude-Session). Le Stop-hook « poussez » est refusé tant que Rémy n'a pas dit « pousse ».
2. **Rien dans le jeu par défaut** : `game.template.html` / `city.html` ne changent que derrière un interrupteur (ancien rendu par défaut) et seulement pour un asset validé par Rémy.
3. **Jamais écraser ni régénérer un asset validé ou verrouillé** (`ASSETS_VERROUILLES.md`). Les nouvelles versions s'écrivent sous de nouveaux noms (_vN).
4. **Recherche web d'abord** (vrais sites, plans, photos de référence), dossier de conception, règles vérifiables, PUIS génération. Pas d'itérations « dans le vide ». Rien d'irréaliste (silos de tailles croissantes, vide inutile, éléments sans usage).
5. **Contrôle indépendant** : un asset n'entre dans la planche du matin que s'il passe ses contrôles automatiques ET qu'un agent contrôleur différent de celui qui l'a fabriqué l'a regardé à pleine taille avec la liste de défauts de Rémy (artefacts, profondeur, vaches « mortes », accessoires sans usage, vides, etc.).
6. **Un seul agent de génération à la fois** (CPU cloud : 4 cœurs, pas de GPU). Le Mac est déconnecté : ne rien lancer dessus, ne pas tenter de le reconnecter.
7. **Pas de dépense** (API payante, GPU) ; pas de données du projet envoyées sur Internet (recherches génériques seulement) ; ne pas lire les fichiers personnels de Rémy ; ne pas toucher `~/Wall-Street-Empire` (Mac).
8. **Pas de Sculta**, Blender seulement ; licences commerciales (MIT/Apache/BSD/CC0) ; pas de marques ni de logos.
9. **Sobriété de jetons** : supervision courte (un coup d'œil par réveil), pas de messages à Rémy la nuit.
10. **Pas de blabla au matin** : une planche d'images validées + 5 lignes.

## Boucle (à chaque réveil, ~1 h)
1. Heure : `TZ=Europe/Paris date`. Entre 07:30 et 21:00, désactiver la tâche planifiée (update_trigger enabled=false) et préparer le résumé du matin.
2. `ReadNotifications` ; `ListAgents` : si un agent tourne, ne rien lancer, noter l'état, rendormir.
3. Si un livrable est terminé : lancer le contrôleur indépendant (un autre agent) ; si OK, copier vers `assets/_apercus/MATIN/` (images validées) ; sinon renvoyer à l'agent d'origine avec la liste précise des défauts (max 3 allers-retours par asset, puis le ranger dans `A_REVOIR_PAR_REMY`).
4. Si aucun agent ne tourne : lancer le prochain point de la file ci-dessous.
5. Arrêt/pause : limite d'usage atteinte, 3 échecs de suite, ou question qui exige Rémy → écrire le point dans `QUESTIONS_POUR_REMY.md` (courtes, avec options) et passer au point suivant.

## File de travail (cloud seulement, dans l'ordre)
1. **Terminer** : ferme de cochons v3 (extérieur), ferme de bovins v3 (extérieur + intérieur) : agents déjà lancés ; contrôle indépendant.
2. **Poulets** : appliquer à la v4 le contrôle indépendant et la recherche (annexe de `RECHERCHE_FERMES_REELLES.md`), corriger les défauts restants (objet noir sur le quai, clôture haute, tracteur petit).
3. **Intérieur du mall** (premier point de Rémy : « manque de détails et de beauté ») : recherche web de vrais centres commerciaux (plans, coupes, atrium, boutiques, circulations, escalators), dossier de conception, intérieur cohérent avec l'extérieur, fond transparent pour le panneau du jeu.
4. **Terrains sans couche de terre / pente fausse** (liste A de `ASSETS_A_REVOIR.md`) : un lot à la fois, méthode alignée (`METHODE_ALIGNEE.md`), en commençant par les plus visibles (pétrole/gaz, mines, carrières), avec recherche web par type.
5. **Intérieurs prioritaires de `INVENTAIRE_INTERIEURS.md`** (nautique/stations, banque/data center/R&D/entrepôt) : même méthode.
6. **Jeu (code, rien d'esthétique non validé)** : tests qui échouent déjà (liste dans les rapports), plasturgie/score, documentation ; supprimer la règle « 16 Mo » inventée de `docs/RESPONSABILITES.md` et `docs/MULTIJOUEUR.md` (taille à optimiser plus tard, pas pendant la phase créative).

## En attente du Mac (ne pas lancer)
- Porcs 3D (bibliothèque 25 sprites, parc), cultures (maïs, colza, canne, coton, caoutchouc, vigne, algues) et moutons : reprendre `chaine_fermes/suite_flux.py` quand le Mac revient.
