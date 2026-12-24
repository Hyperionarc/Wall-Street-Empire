# Re-audit independant poulets ext v13 + int v9 (commit 223bce8)

Image grise 226 pour la transparence. Etiquettes : [MESURE] chiffre de mon script, [OEIL] lecture visuelle. Je n'ai rien corrige ni genere.

## Verdict : A CORRIGER LEGEREMENT (0 critique, 1 majeur, 3 mineurs). La demande principale (terre battue) est satisfaite.

## Exterieur v13 (2048 x 1280)
- Terre battue : OUI. [MESURE] pixels bruns dans le parcours 9,0 % (v12) -> 65,8 % (v13) ; pixels verts 16,4 % -> 6,5 %. [OEIL] sol brun avec craquelures fines, petits grattages (hachures), cailloux, taches sombres d'humidite ; touffes concentrees en bordure de cloture et autour des 3 poulaillers.
- Non-regression : OK. [MESURE] diff v12/v13 (seuil 12/255) : tout ce qui change est dans le parcours (et la bande de sol au bout est du batiment). Batiment, toit, silo, tracteur, route, camion, quai, ouvriers du quai, 3 poulaillers, mangeoires, abreuvoirs, ouvrier du parcours : diff nul (trous noirs de la carte de diff). Coin de cloture et quai identiques.
- Poules : lisibles a partir de x2 (environ 18-22 px de long a 1x), varietes presentes : blanches, rousses, noires, au moins un coq (crete rouge) [OEIL] ; plus nombreuses et plus contrastees qu'en v12 (mon comptage couleur : taches blanches 3 -> 13+, rousses 39 -> 158 ; heuristique, sous-compte les blanches).
- MAJEUR M1 : pas de comportements de groupe. Les poules sont reparties presque uniformement en poses debout identiques ; presque aucun groupe a moins de 1 m des mangeoires jaunes / abreuvoirs bleus (une quinzaine visibles), peu de poules qui grattent ou se reposent. Rien ne dit "elles mangent/boivent". Seul le poulailler nord-ouest a une grappe. [OEIL]
- Mineur m1 : les 3 "bains de poussiere" se lisent comme des dalles de pierre / pave gris clair (motif de pierres jointes), pas comme une cuvette de poussiere claire. [OEIL]
- Mineur m2 : quelques touffes d'herbe isolees au milieu du parcours (pas seulement en bordure) et une bande verte dense le long de la cloture nord-ouest. Acceptable mais plus que "bords seulement". [OEIL]

## Interieur v9 (2560 x 1600)
- Non-regression : OK. [MESURE] diff v8/v9 (>12/255) : 1221 px, tous dans les 3 trappes (0 pixel ailleurs) ; poules, ouvriers, oeufs, volieres, salle de tri identiques.
- Herbe : plus de vert dans les 3 trappes [MESURE/OEIL] (vert total image 0,174 % -> 0,146 %, reste = vert des cadres/volets).
- Mineur m3 : par les trappes on voit surtout du bois (rampe a lattes + fond brun) ; la terre battue n'est pas franchement lisible comme terre, et on ne voit pas le parcours derriere. Pas d'herbe, donc la consigne est tenue, mais l'effet "terre" est faible. [OEIL]

## En 3 lignes
1. ext v13 : terre battue credible (brun 66 %, craquelures, grattages), poules blanches/rousses/noires/coq lisibles, rien n'a bouge ailleurs (diff nul hors parcours) : bon.
2. A corriger : poules sans comportement (groupes aux mangeoires/abreuvoirs, grattage, repos) ; bains de poussiere qui ressemblent a des dalles ; quelques touffes au milieu.
3. int v9 : identique a v8 sauf les 3 trappes, sans herbe ; mais on y lit du bois plus que de la terre.

Preuves : `reaudit_poulets_v13/` (z_ext_poules.jpg, z_ext_nord.jpg, z_int_trappe1.jpg, z_int_trappe3.jpg, diff_ext_v12_v13.png, vignettes grises).
