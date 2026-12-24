# Revue indépendante du correctif `?iso=v2` (commit 79136ff)

**Verdict : REJETÉ** (confirme le jugement de Rémy sur la planche : « avant » est meilleur isométriquement pour l'usine, la centrale, l'entrepôt, la banque et la mine). Le mécanisme est sain (interrupteur éteint = rendu strictement inchangé), mais la transformation elle-même produit une perspective incohérente. Crops : `revue_iso_v2/crops/`, outils et mesures : `revue_iso_v2/outils/`. Build de test hors `city.html` (`WSE_OUT`), serveur `http.server`, Playwright 1280 × 800.

## Ce qui est sain (vérifié)
- IoU annoncés reproduits sur le jeu de l'auteur (0,764 → 0,946 ; hors calibrage 0,748 → 0,935). Sur MON jeu de 144 volumes (dalle + boîte, L, maison à toit, tour, cheminée, auvent ; pentes 0,58-0,76 ; pipeline complet `parametres_v2` + `appliquer_v2`) : 0,808 → 0,933, mais v2 est pire que l'actuel dans 12 cas sur 144 (tours et cheminées fines et basses, jusqu'à −0,17).
- Défaut inchangé : `P2DIM` et sources de sprites identiques au build du commit parent (empreintes égales, 4 scènes statiques à 0 px de différence, cadre de dessin du sprite identique 12/12). `?iso=off`, `?iso=V2`, `?iso=1` : interrupteur éteint.
- t146 : 19 PASS / 0 FAIL. Échantillon de la baseline (t01, t04, t100, t131, t136, t137, t138) sans nouvel échec ; t139 échoue comme dans `base_tests_cycle1.md` (poulailler) ; t15 et les suivants non terminés (machine saturée, charge 13-17 sur 4 cœurs), arrêtés à la demande du coordinateur.
- Pas de couture visible à la rangée `yc` (creux d'alpha ≤ 0,6 %), pas de bord dentelé, pieds des bâtiments inchangés (bas du sprite ± 3 px), ordre de profondeur correct dans un îlot dense de 10 bâtiments (`crops/cluster_c.png`).

## Pourquoi v2 est visuellement moins bon (mesuré)
1. **La dalle n'est plus un losange 2:1.** v2 étire la moitié arrière du sprite de `su` (au lieu de `sy`) : toute arête au-dessus du centre de dalle prend la pente `p·su` = 0,61 à 0,95 selon le sprite (centrale charbon 0,95 ; sièges HQ 0,78-0,85 ; nucléaire 0,83 ; banque, usines, fonderie 0,68-0,71) au lieu de 0,50. Les toits sont donc « trop relevés » et incohérents avec la dalle restée à 0,5 : la moitié avant et la moitié arrière du même bâtiment ne partagent plus la même caméra. Le coin arrière d'une dalle nue monte de +33 à +64 px sur 300 (maquette synthétique, p = 0,65-0,75) ; sur la centrale solaire (champ plat de panneaux) la nappe se plie visiblement en deux plans (`crops/solaire.png`) : défaut majeur.
2. **Hauteurs gonflées sans loi d'échelle.** Mesure en jeu (sommet de la silhouette au-dessus du centre de l'emprise, m) : usine 6,5 → 8,8 (×1,35) ; centrale 8,9 → 16,3 (×1,84) ; entrepôt 5,6 → 7,0 (×1,23) ; banque 10,8 → 14,7 (×1,37) ; mine de fer 5,8 → 6,4 ; éolienne inchangée. Les chiffres de la planche (6,3 → 14,0 m, etc.) sont des valeurs de modèle (formule de l'audit moins une constante), pas des mesures du jeu : l'écart de définition atteint 2,6 m. L'éolienne est affichée 25,1 m (mesuré) et non 29,7 m comme annoncé (`sprFit` réduit le sprite).
3. **`φ = 0,55` est une hypothèse, pas une mesure.** Le facteur `su` suppose un volume occupant 55 % de l'emprise ; les silhouettes fines (cheminées, mâts) ou les champs plats sont mal traités (point 1 et IoU pire sur 12/144 cas). L'IoU de silhouette ne juge pas la cohérence de perspective, que l'œil de Rémy juge, à raison.
4. **Mine** : le flanc effacé laisse une ombre brune détachée (mine de fer) et un liseré de biseau (mine d'or) ; le tas de minerai étiré en haut paraît plus pentu (`crops/zoom_mine_*`). L'avant était plus conforme.

## Divers
- `petit_marche_n1` figure dans l'audit et dans la table ISO2 (40) mais n'est pas remappé (enseigne de façade) : 39 sprites réellement touchés.
- `city.html` versionné n'a pas été reconstruit par le commit : `?iso=v2` n'y fait rien.
- Piste restante (hors code, non évaluée ici) : re-rendu Blender avec la caméra du gabarit (60° / 45°) ; un remappage par rangées ne peut pas séparer toit et murs.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
