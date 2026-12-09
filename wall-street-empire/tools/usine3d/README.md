# Usine 3D (maquette tilt-shift, simulation à événements discrets)

Moteur : **Factory Skill** d'airsup (MIT, https://github.com/AirsupHQ/factory-skill), copié dans `engine/` pour que le dépôt soit autonome.

- `presets/` : 6 organisations d'usine (alimentaire, liquides, textile, mecanique, electronique, bois). Chacune est une spec `FactorySkill.define({...})` : stations, cadences, lots, pannes, rendements.
- `mapping.json` : quel produit ou composant de U2 utilise quelle organisation.
- `build.mjs` : fabrique `usine3d.html`, une page unique ; l'organisation se choisit par l'URL `?preset=textile`.
- Vérifier une ligne sans navigateur : `node engine/scripts/check.mjs presets/textile.js`.

Interface en français (textes du moteur traduits dans `engine/runtime/app.js`, qui diverge donc de la version amont). Les presets alimentaire, liquides, electronique, mecanique viennent des exemples du skill (renommés) ; textile et bois sont nouveaux.

## Couche de gestion (`engine/runtime/gestion.js`)

Posée sur le moteur sans le modifier (sauf traduction) :
- **Économie par jour** : chiffre d'affaires (ventes plafonnées par la demande), matières, salaires, amortissement, entretien, en-cours, frais fixes. Paramètres dans `eco: {...}` de chaque preset (seul `textile` en a un pour l'instant).
- **Robotiser** un poste manuel (`bench`) : cadence x0,55, régularité, pannes, investissement ; la scène affiche de vraies cellules robotisées.
- **Politique RH** : salaire face au marché, prime, congés -> productivité, absentéisme, rotation des postes manuels.
- **Carte « et si ? »** dans l'inspecteur : prévision par vraie simulation (`FS.forecast`) de +1 machine, -1 machine, robotiser : écart de débit, de marge, retour sur investissement, nouveau goulot.
- Tous les coefficients sont des **hypothèses de jeu** à calibrer avant un usage pédagogique.

Test sans navigateur : `node tools/usine3d/test_gestion.mjs textile`. Page jouable : `tools/usine3d/dist/usine3d.html?preset=textile`.
