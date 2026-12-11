# Licences et propriété intellectuelle (usine 3D)

Le code du jeu et de l'usine 3D reste **fermé** (propriété de l'éditeur). Composants tiers embarqués, tous compatibles avec un jeu commercial fermé :

| Composant | Licence | Où |
|---|---|---|
| three.js | MIT | `engine/vendor/LICENSE-three.txt` |
| Factory Skill (airsup) | MIT | `LICENSE-factory-skill.txt` |
| Sprites ville Kenney | CC0 | `wall-street-empire/assets/src/*/License.txt` |
| Polices Big Shoulders, IBM Plex | SIL OFL | chargées depuis Google Fonts |
| Serveur `ws` | MIT | `server/` |

## Atelier Sculta (hors du jeu)

Les modèles `assets/glb/*.glb` sont fabriqués avec **Sculta** (GPL-3.0), utilisé comme **outil d'atelier uniquement**.
- Le binaire, le code source et le wasm de Sculta ne doivent **jamais** entrer dans ce dépôt ni dans `dist/`.
- Seuls nos scripts `assets/src/*.sc` et les `.glb` produits sont versionnés ; les fichiers produits par un outil n'héritent pas de sa licence.
- Vérification avant chaque publication : `grep -ril sculta dist assets/glb engine` ne doit rien renvoyer.
