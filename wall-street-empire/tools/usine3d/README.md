# Usine 3D (maquette tilt-shift, simulation à événements discrets)

Moteur : **Factory Skill** d'airsup (MIT, https://github.com/AirsupHQ/factory-skill), copié dans `engine/` pour que le dépôt soit autonome.

- `presets/` : 6 organisations d'usine (alimentaire, liquides, textile, mecanique, electronique, bois). Chacune est une spec `FactorySkill.define({...})` : stations, cadences, lots, pannes, rendements.
- `mapping.json` : quel produit ou composant de U2 utilise quelle organisation.
- `build.mjs` : fabrique `usine3d.html`, une page unique ; l'organisation se choisit par l'URL `?preset=textile`.
- Vérifier une ligne sans navigateur : `node engine/scripts/check.mjs presets/textile.js`.

Interface encore en anglais (HUD du moteur) : à franciser. Les presets alimentaire, liquides, electronique, mecanique viennent des exemples du skill (renommés) ; textile et bois sont nouveaux.
