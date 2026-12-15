# Boucle de pertinence — gameplay (demandée par Rémy, 2026-12-14)

**Objectif de Rémy** : améliorer la qualité de la simulation économique, le gameplay des usines et des interactions ; rendre le jeu **lisible** et **plaisant** ; viser un jeu de niveau AAA. **Pas de sophistication, pas de nouveaux produits ni de produits intermédiaires.** Boucle auto-itérative, **sans toucher aux assets créatifs** (images, sprites, fermes : travail à part, avec contrôle indépendant).

## Règles absolues
1. **Aucun git push.** Commits locaux seulement (deux lignes de fin : Co-Authored-By + Claude-Session). Le hook « poussez » est refusé tant que Rémy n'a pas dit « pousse ».
2. **Aucun asset créatif** (PNG, sprites, intérieurs, fermes) : ni génération, ni remplacement. Le code et l'interface seulement.
3. **Pas de nouveaux produits, pas de produits intermédiaires, pas de nouveaux bâtiments ni de nouvelle mécanique lourde.** On améliore ce qui existe : équilibre, lisibilité, retours visuels/texte, clarté des causes (« pourquoi je perds de l'argent ? »), nombre de clics, valeurs par défaut, tutoriel/indices, rythme.
4. **Une amélioration à la fois**, la plus petite qui prouve l'effet. Jamais plus de 3 changements par cycle.
5. **Compatibilité des sauvegardes** conservée ; ancien comportement derrière un interrupteur si la valeur change fortement.
6. **Mesurer avant/après** ; rien n'est gardé sans preuve (test, bot, banc de mesure ou capture lisible). Marquer « vérifié » ou « hypothèse ».
7. **Relecteur indépendant** : un agent différent de l'implémenteur relit le diff, relance tests/bots, essaie de casser le changement ; il accepte ou rejette. Un rejet = `git revert` du commit local, noté au journal.
8. **Licences et IP** : code fermé, pas de marques, pas de Sculta, composants MIT/Apache/BSD/CC0.
9. **Sobriété de jetons** : supervision courte ; pas de message à Rémy la nuit ; un seul agent d'implémentation à la fois ; rapport du matin = 8 lignes + captures « avant/après ».
10. **Pas de dépense** ni d'envoi de données du projet vers Internet.

## Horaires
La nuit de Rémy = 21h à 7h (heure de Paris). La boucle travaille la nuit, sans le déranger ; elle s'arrête à 07:00 et livre le rapport du matin.

## Cycle (une itération)
1. **Mesurer (référence)** : `tools/tests/` (liste des échecs connus = base, pas de nouveaux échecs), `tools/bot_round.js` / `tools/sim_batch.js` (parties de bots : trésorerie, faillites, temps avant premier profit, argent inactif), `tools/bench_*.js`, `tools/audit_*.js`. Enregistrer les chiffres dans `docs/JOURNAL_NUIT.md`.
2. **Diagnostiquer** (avec des yeux neufs) : un agent « joueur novice » joue en navigateur headless (Playwright/Chromium préinstallé, `city.html`), 20-30 min de jeu simulé, et note : ce qu'il ne comprend pas, où il se perd, ce qui n'a pas de retour visible, ce qui est ennuyeux, ce qui est injuste ; sources complémentaires : `docs/AUDIT_JOUABILITE.md`, `docs/PRIORITES.md`, `docs/RAPPORT_GAMEPLAY_FIDELISATION.md`, `docs/EQUILIBRE_ECONOMIE.md`, `docs/ECONOMIE_LIBERALE.md`.
3. **Choisir une cible** par score = (gêne du joueur) × (fréquence) / (coût du changement), dans l'ordre de priorité : (a) lisibilité des usines et des flux (production, goulots, marges, pourquoi ça perd) ; (b) équilibre/cohérence de la simulation (prix, offre/demande, salaires, coûts, absurdités mesurées par les bots) ; (c) interactions (nombre de clics, retours immédiats, annulation, valeurs par défaut) ; (d) rythme et plaisir (récompenses, jalons, feedback juice sobre) ; (e) dette de tests.
4. **Concevoir** : hypothèse (« si X, alors la mesure M passe de a à b »), changement minimal, critères d'acceptation chiffrés.
5. **Implémenter** (un agent) avec un test qui échouait avant et passe après.
6. **Vérifier** (un AUTRE agent) : tous les tests, bots, mesure M, capture avant/après du jeu réel, lecture du diff ; accepte/rejette.
7. **Consigner** : `docs/JOURNAL_NUIT.md` (cible, hypothèse, mesure avant/après, verdict), commit local ; si rejet, revert.
8. **Rythme** : reprendre au 1 jusqu'à l'heure d'arrêt ; si 3 rejets de suite ou limite d'usage atteinte → pause et note dans `docs/QUESTIONS_POUR_REMY.md` (courtes, avec options).

## Rapport du matin
8 lignes : améliorations gardées (chiffres avant/après), rejetées (pourquoi), questions pour Rémy ; planche de captures avant/après (jeu réel). Pas de blabla.

## Hors périmètre (ne pas faire)
Nouveaux produits, intermédiaires, bâtiments, scénarios ; refonte graphique ; fermes/intérieurs ; multijoueur lourd ; monétisation.
