# Audit visuel indépendant : la ville ENTIÈRE (terrain + routes + bâtiments + équipements)

Auditeur : second agent, n'ayant pas produit les images. Aucun fichier du jeu modifié. Critère unique : « crédible face à Anno 1800 / Cities: Skylines II / SimCity 2013 », pas « mieux qu'avant ».

Images lues : comparaison_ville_large / centre / faubourg (+ apres_ville_pavillons_large non lu en détail), apres_zoom_haussmann et apres_zoom_maison, 5 planches catalogue (habitat, équipements, spéciaux, tours ; commerces_bureaux non relue), comparaison_eq_pl_nuclear, pl_f2, pl_plant, mon_hospital, terrain_aaa/apres_ville_large.webp (2560x1800) et crops x3 (herbe, centre-ville). Vues à 100 % et à 300 % (PIL). Échantillon eq = 4 sur 40 : les 36 autres ne sont pas jugées, ce rapport ne les couvre pas. Les deux moitiés d'une « comparaison » : gauche = avant, droite = après.

## Verdict : À REFAIRE (note globale 4,5 / 10)

Ce n'est pas AAA. Un joueur d'Anno ou de CS2 voit en 2 secondes un jeu indépendant à base de sprites pré-rendus, avec une ville « plateau de Monopoly ». Les nouveaux sprites d'habitat pris isolément (planche habitat, zoom Haussmann) sont propres et lisibles : c'est la seule famille qui approche « avec retouches ». La ville entière, elle, ne tient pas.

## Notes par famille (/10)

| Famille | Note | Preuves |
|---|---|---|
| Cohérence de style globale | 3,5 | Trois langages visuels dans la même image : (1) herbe/arbres/rochers au grain photographique (comparaison_eq_pl_plant, moitié droite, zone gauche : arbres « peints », herbe texturée), (2) nouveaux bâtiments pastel lisses, toits ardoise bleutés (zoom_maison), (3) Mall et équipements d'un autre niveau de détail (verre, reflets, gloss). Dans terrain_aaa/apres_ville_large, les anciens pavillons (toits gris foncé texturés) cohabitent avec des îlots de toits pastel : effet patchwork anciens/nouveaux net. Dans les « avant », les façades ont plus de matière que dans les « après » : le nouveau est plus propre mais plus plastique. |
| Habitat (nouveaux sprites) | 6 | Planche habitat : ~45 sprites, volumes crédibles, cheminées, lucarnes, balcons, jardins. À 100 % dans zoom_haussmann : agréable. MAIS comparaison_ville_large : quartiers entiers de la même silhouette R+3 / toit en croupe bleu + cheminée, alignés en grille, seules les teintes de façade changent. On compte ~6 volumes de base répétés des dizaines de fois. Aucune hétérogénéité de hauteur dans l'habitat courant. Anno 1800 ou CS2 ne répètent jamais un même volume en rangées de 6 sans variation de gabarit. |
| Commerces et bureaux | 5,5 | Devantures et stores présents mais minuscules (zoom_maison, boutique à l'angle) : lisibles seulement à x2. Pas de vraie enseigne, pas de terrasse, pas de vie en rez-de-chaussée. |
| Tours / gratte-ciel | 6 | Planche tours : silhouettes variées (gradins, flèche, cylindre vitré). Fenêtres en motif répété, murs-rideaux plats, pas de reflets ni de relief de façade ; la tour cylindrique de comparaison_ville_large (x~2050,y~240) a l'air d'un silo bleu. En ville, 3 à 4 tours seulement, noyées dans un tissu de R+3. |
| Équipements (hôpital, école, gymnase, commerce, hôtel de ville) | 4,5 | Planche équipements : 20 sprites sur 4 gabarits (boîte plate + parking + auvent). Hôpital, collège, supermarché, gymnase se ressemblent. comparaison_eq_mon_hospital : l'hôpital après est une tour de 3 blocs gris-beige dont le seul signe distinctif est une petite croix rouge ; le bandeau « HÔPITAL » est une étiquette UI, pas le bâtiment. |
| Industrie / énergie / port | 4 | Planche spéciaux : usines monochromes en dents de scie, quasi clones. Centrale nucléaire (comparaison_eq_pl_nuclear, droite) : 2 tours de refroidissement et un dôme en volumes lisses sans matière ni détail, posés sur une dalle beige sans voirie ni clôture ni fumée. Port = cubes de conteneurs multicolores, look jouet. Cheminées sans vapeur, aucune activité. Visuellement en dessous du reste des sprites. |
| Mall central / Hôtel de ville | 7,5 | Le meilleur élément (apres_ville_centre) : forme unique, enseigne lumineuse, vitrage, parvis avec marchés et ~30 passants. Mais rendu plus fin que tout le reste (rupture d'échelle de finition) ; le parvis est une grande dalle claire vide hors du marché. |
| Terrain / herbe | 5 | Au crop x3 (terrain_aaa, coin haut-droit) : texture d'herbe photo-réaliste, grain correct, sans rayures franches visibles ; mon test de basse fréquence (flou + autocontraste) ne montre ni bandes ni damier évident, seulement un mottling doux et répétitif. Je ne confirme donc pas la « rayure » sur cette capture (non vérifié sur d'autres zooms ni en mouvement). Problèmes réels : (a) bords des tuiles de terrain en dents de scie nettes (liseré sable irrégulier le long des routes), (b) parcelles hex/carrées de roche et de glace aux bords durs collées sur l'herbe (comparaison_eq_pl_plant bas-gauche : blocs glacés en damier), (c) plaques brunes circulaires à bord flou posées sur l'herbe (terrain_aaa bas-droite), (d) arbres éparpillés au hasard, isolés, sans ombre portée visible, donc « flottants ». |
| Routes / sol de parcelle | 4 | Bitume gris uniforme, 2 files, pointillés réguliers, passages piétons ; aucune usure, pas de réparations, pas de mobilier (lampadaires, panneaux, bornes, arbres d'alignement). Carrefours tous identiques. Les parcelles vides ou en périphérie de bâtiments sont des grandes dalles gris foncé avec joints : elles se lisent comme des parkings, pas comme des lots constructibles ni de la pelouse. Peu de véhicules, minuscules, quasi fixes. |
| Ombres et occlusion | 4,5 | Nouveaux sprites : halo lilas diffus au sol (comparaison_ville_faubourg), correct mais la direction d'ombre ne colle pas avec les arbres (aucune ombre) ni avec les anciens sprites. Pas d'ombre portée des tours sur les voisins, donc pas de profondeur de canyon urbain. Centrale et tours de refroidissement ne projettent presque rien. |
| Échelle | 5,5 | Passants sur le parvis ≈ 12 px, voitures minuscules vs chaussée large ; hauteur d'étage correcte. Mais le Mall est démesuré par rapport au parvis et à la voirie qui l'entoure (3 voies de chaque côté pour un monument de 6 lots). |
| Lisibilité / UI sur la carte | 5 | Une vingtaine de losanges de « slots » colorés (rose, cyan, violet, orange) sur les maisons dans comparaison_ville_large/faubourg : bruit visuel fort, sans rapport avec le style des sprites. Étiquettes « BOULANGERIE / RESTAURANT / CAFÉ » flottant au-dessus de bâtiments non identifiables (zoom_haussmann) : preuve que la forme ne se suffit pas. |

## Les 10 défauts les plus visibles (par gravité)

1. Patchwork de styles : herbe/arbres photographiques + sprites pastel lisses + Mall glossy + anciens pavillons texturés dans le même cadre (terrain_aaa/apres_ville_large, quasi toute l'image ; comparaison_eq_pl_plant). Premier tueur de crédibilité AAA.
2. Clonage de l'habitat : mêmes 6 volumes (croupe bleue + cheminée + R+3) en rangées de 6 à 12 (comparaison_ville_large, quadrants nord-est et sud-ouest). Ville « répétitive » à tout zoom.
3. Équipements interchangeables (hôpital, collège, supermarché, gymnase = boîte + parking) : la fonction ne se lit pas par la forme (planche équipements, rangées 3-4).
4. Industrie et énergie sous-finies : centrale nucléaire en blobs lisses, usines monochromes sans fumée ni activité, port jouet (planche spéciaux ; comparaison_eq_pl_nuclear).
5. Sols de parcelle en grandes dalles gris sombre : aspect de parking géant, ville « vide entre les immeubles » (comparaison_ville_centre, tout le tiers gauche ; zoom_haussmann, centre droit).
6. Arbres et rochers sans ombre portée, éparpillés au hasard : effet autocollant sur l'herbe (terrain_aaa crop x3 ; comparaison_eq_pl_plant gauche).
7. Raccords de terrain bruts : parcelles de glace en damier à bords durs, taches brunes circulaires, bordure d'herbe dentelée le long des routes (comparaison_eq_pl_plant bas ; terrain_aaa bas-droite et haut-droit).
8. Façades plates et plastiques à 100 % : les nouveaux sprites ont perdu la matière des anciens (comparer gauche/droite dans toutes les comparaisons) ; peu de patine, pas de variation entre deux immeubles identiques.
9. Voirie pauvre : carrefours copiés-collés, aucun mobilier urbain, circulation quasi absente, véhicules trop petits (partout).
10. Surcharge de marqueurs UI (losanges de slots, étiquettes flottantes) qui masquent les bâtiments et trahissent l'absence de lisibilité propre.

## Réponses aux points demandés

- « Aucun effet patchwork anciens/nouveaux » : NON respecté. Les pavillons anciens subsistent dans apres_ville_large du terrain (toits gris foncé texturés) et jurent avec les toits bleu pastel nouveaux ; Mall et terrain n'ont pas la même facture que l'habitat.
- Herbe « rayée » : non démontré dans ces images (voir ci-dessus). Si elle l'est en jeu, ce lot de captures ne le prouve pas ; le vrai défaut d'herbe est la répétition douce et les raccords de tuiles.
- Trous noirs / liserés : aucun trou noir franc repéré dans l'échantillon lu ; liserés sable dentelés sur les bords d'herbe oui.
- Variété des formes : insuffisante (voir 2 et 3).
- Palette : cohérente à l'intérieur de l'habitat (pastel, ardoise bleue), incohérente avec le terrain saturé et l'industrie primaire (bleu/brique/jaune/orange du port).

## Ce qu'il faudrait pour viser AAA (sans faire de promesse)

Unifier le langage visuel (soit tout pré-rendu pastel, soit tout texturé), varier les gabarits d'habitat (hauteurs, toits plats, mitoyens, cours), donner à chaque équipement une silhouette propre, refaire sols de parcelle / routes (usure, mobilier, circulation visible), poser ombres et occlusion sur arbres et véhicules, raccorder proprement les tuiles de terrain, et retirer les overlays de slots hors mode construction.
