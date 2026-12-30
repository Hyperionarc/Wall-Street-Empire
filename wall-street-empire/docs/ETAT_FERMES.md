# État des 12 types de ferme (extérieur en ville + vue « Intérieur »), 30/12/2026

Captures réalisées avec Playwright (Chromium, build `city.html` par défaut, `tools/capture_fermes_etat.js`, ferme de 3×3 ou 6×6 posée, zoom rapproché, jour 3 de la partie).
Planches de contrôle (extérieur à gauche, intérieur à droite de chaque ferme) :
`assets/_apercus/fermes_etat/planche_fermes_avant.jpg` (avant les changements du jour) et `planche_fermes_apres.jpg` (après), `vignoble_interieur_avant_apres.jpg` (saisons de la vigne + l'ancien intérieur), `rival_logo_avant_apres.jpg` (fanion remplacé par un logo).
Le jugement « AAA » est celui de l'auteur du producteur : il doit être confirmé par l'auditeur indépendant (grille `GRILLE_VISUELLE_AAA.md`), aucune auto-certification ici.

## Tableau (état APRÈS les changements du jour ; la colonne « avant » dit ce qui a bougé)

| Ferme | Extérieur (carte) | Intérieur | Défauts visibles restants | Bêtes en modèle 3D ? |
|---|---|---|---|---|
| `fwheat` blé | sprite HD 3D (768×402) + champ dessiné par le code (ondulations, saisons) | scène « agriculture visible » : sol texturé, rangs, tracteur / moissonneuse 3D de l'atlas, camion 3D, grange HD découpée du sprite (avant déjà ainsi) ; clôture de bois ajoutée au bord avant | grange rouge + silo de type nord-américain (pas d'Europe de l'Ouest) ; dalle « diorama » à flanc de terre ; petits traits blancs près de la grange (reste de clôture du sprite dans la découpe) | sans objet |
| `fcorn` maïs | idem | idem ; au jour 3 la parcelle est en « prairie d'interculture » : pelouse plate vide, ce qui fait pauvre | idem + pelouse vide hors saison | sans objet |
| `frapeseed` colza | idem | idem (rangs verts) | idem | sans objet |
| `fsugar` betterave/canne | idem (labour visible) | idem (labour, tracteur en action) | idem | sans objet |
| `fcotton` coton | idem | idem ; pelouse plate vide au jour 3 | idem | sans objet |
| `frubber` hévéa | sprite HD (grange rouge + silo + petits arbres ronds) | AVANT : jouet (boules sur bâtons, grange cube). APRÈS : scène « pérenne » : 4 rangs d'hévéas saignés (rigole oblique, godet), bandes travaillées, herbe, clôture, grange HD, camion 3D | feuillage de l'hévéa en « blobs » (un peu rond) ; grange américaine ; au jour 3 le calendrier met l'hévéa en phase d'automne (olive/jaune) | sans objet |
| `fvine` vigne | chai en pierre à toit de tuiles et cuves inox (sprite HD, plausible Europe de l'Ouest) sur parcelle dessinée par le code | AVANT : jouet (rangs de points violets, hangar rouge cubique, silo blanc, véhicules cubes violets). APRÈS : vigne palissée (piquets, fils, haie de feuillage, grappes qui mûrissent), allées en herbe, bandes travaillées sous les rangs, chai du sprite de la carte (donc cohérent avec l'extérieur), tracteur et pulvérisateur 3D, vendangeurs, camion 3D, clôture ; suit les saisons du jeu (repos, pousse, maturation, vendange, automne) | haie de feuilles en touffes arrondies (pas de feuilles individuelles) ; remorque de vendange absente (le tracteur seul) ; l'extérieur reste un champ « terre brune floue » en hiver | sans objet |
| `fcattle` bovins | sprite 3D 6×6 (stabulation + salle de traite, parc, camion-citerne) | coupe 3D pré-rendue (image fixe, pas d'animation) | image fixe ; flanc de terre diorama | vaches : OUI (modèles 3D cuits dans les images carte et coupe) |
| `fchicken` volailles | sprite 3D 6×6 (poulailler, quai, camion, parc) | coupe 3D pré-rendue (image fixe) | image fixe | poules : OUI (3D, très petites) |
| `fpig` porcs | sprite 3D verrouillé (`ferme_cochons_ext`, voir `ASSETS_VERROUILLES.md`) | coupe 3D verrouillée (`ferme_cochons_int`) | artefacts connus sur les porcs du parc (retour de Rémy, remplacement par le cochon 3D prévu, asset verrouillé non touché) | porcs : OUI dans la coupe ; parc : sprites à artefacts |
| `fsheep` ovins | ANCIEN sprite (804×587, enclos + bergerie de bois, petits moutons blancs minuscules) | scène en code (bergerie de bois, enclos, 12 moutons dessinés en 2D, berger, chien, balles) : correct mais loin de la coupe 3D des trois autres | extérieur très petit et vieux (pas dans la méthode alignée, voir `ASSETS_A_REVOIR.md`) ; intérieur sans coupe 3D | moutons : NON (dessin vectoriel, pas de modèle 3D) |
| `falgae` algues | sprite 3D (bâtiment, bassins, photobioréacteurs) | scène en code (bassins raceway, photobioréacteurs, cuves, cabane bleue, camion-jouet vert) | intérieur de style « plaque de code » plus pauvre que l'extérieur ; cabane et camion peu crédibles ; non retouché aujourd'hui | sans objet |

Note : `falgae` n'est pas construite par `tools/tests/t60_interieurs.js` dans sa ville de test (« aucun emplacement valide ») : échec déjà présent avant mes changements.

## Ce qui a été fait aujourd'hui (voir le journal du commit)

1. **Fanion rival supprimé, remplacé par un logo de société** (`rvLogo`, ex-`rvFlag`) : écusson dessiné par le code (aucune image, aucun texte, aucune marque réelle), forme (cercle, carré arrondi, hexagone, octogone, blason, losange), couleur du rival et pictogramme abstrait propres à chaque société (tirés de son identifiant), posé sur un petit mât avec socle et ombre au sol à l'angle avant de l'emprise (jamais en lévitation), 25 px de haut en coordonnées du monde donc discret à zoom lointain et lisible à zoom moyen. Coût : un `drawImage` par bâtiment rival (écusson en cache par société). S'applique à tous les bâtiments rivaux visibles (fermes, usines, magasins) et aux producteurs locaux (écusson gris).
2. **Intérieur des cultures pérennes (vigne, hévéa)** : même moteur que les cultures annuelles (sol texturé, engins 3D, camion 3D, bâtiment HD découpé), rangs spécifiques dessinés par le code, calendrier de `agStage`.
3. Clôture de bois au bord avant du champ pour toutes les cultures (cohérence avec l'extérieur).

## Autres éléments inutiles ou bruyants repérés sur la capture du vignoble rival (colonne « corrigé ? »)

| Élément | Constat | Corrigé ? |
|---|---|---|
| Fanion orange sur mât de 74 px | énorme, jamais lié au vignoble, couvre le champ | oui (logo discret) |
| Liseré vert vif autour de la parcelle | cuit dans le sprite (bord d'herbe saturé) | non : demande un nouveau sprite (nouveau nom, jamais d'écrasement) |
| Flanc de terre brun épais sous la dalle (effet maquette qui flotte) | défaut connu `ASSETS_A_REVOIR.md` § A, cuit dans les sprites | non |
| Hiver : champ de « boules » brunes floues, ouvriers fantômes | texture du sprite en phase de repos | non |
| Étiquette de survol « Ferme de Mega Mart · Rival IA » | n'apparaît qu'au survol, utile | gardée |
| Alerte rouge « ! » sur la ferme (carte) | alerte de gameplay | gardée |
| Petits traits blancs près de la grange (intérieur cultures annuelles) | reste de clôture du sprite dans la découpe | non (risque de trouer le silo) |

## Reste à faire (hors périmètre du jour)

- Cultures annuelles : grange rouge nord-américaine à remplacer par un corps de ferme d'Europe de l'Ouest (nouveau sprite, FLUX/Blender, hors périmètre : lot FLUX en cours) ; pelouse vide en interculture à enrichir (andains, tracteur garé).
- `fsheep` : extérieur et intérieur à refaire en 3D comme bovins/volailles/porcs (modèle de mouton absent).
- `falgae` : intérieur en coupe 3D comme les élevages.
- Vigne : remorque et caisses de vendange, vraies feuilles de vigne, enjambeur ; extérieur de la vigne en hiver.
