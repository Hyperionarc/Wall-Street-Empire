# Registre producteur - cochons ext v10 (audit int v8 / ext v9, reco tour suivant)

v9 intacte. Fichier `pilote/ferme_cochons_ext_v10.png` (+ `_meta/ferme_cochons_ext_v10_avant_etalonnage.png` = rendu sans etalonnage). Scripts `porcs_v10_compose.py`, `porcs_v10_sol.py`, `porcs_v10_sprites.py`, `porcs_v10_couloir.py`, `grade_anno.py`, `verifier_porcs_v9.py`. Tuiles x2 + crops lus. Verdict a l'auditeur independant.

| Reco | Traitement | Resultat |
|---|---|---|
| 3 porcs du couloir etires, sans pattes | meme bibliotheque HD que le parc ; les lisses de la cloture de devant sont plus fines et semi-transparentes (elles barraient les corps) ; porcs recules vers la cloture ouest du couloir ; 4 porcs (cap +v) | porcs lisibles dans le couloir |
| 3e robe de porcs | robe « pie » (creme + 2-3 taches noires) en plus du rose et du roux | 7 porcs pie sur 56 ; 8 robes au total |
| flaques dans le parc | 14 candidats (aux abreuvoirs, aux auges, au hasard) : 9 flaques gris-bleu a bord de boue sombre avec reflet du ciel | flaques visibles |
| 4 auges identiques | 4 variantes : galva neuf, galva oxydee (rouille), peinte vert-gris, galva sombre eclaboussee de patee | 0 doublon (auditer_tuiles : 0 doublon, 11 en v9) |
| plus de relief au sol du parc | champ de hauteur (3 echelles) eclaire en haut a gauche : ombrage +-11 %, plaques de boue sombre, cailloux/paille clairs | sol moins plat |
| Anno : plage dynamique 0,51 -> >= 0,60 | etalonnage (courbe en S, lumiere chaude / ombre froide, saturation, vignettage) | plage_dynamique 0,624 (metriques_aaa.py) |
| Anno : reflets / emission | halo du panneau lumineux de la trappe et du feu du quai ; reflets et paillettes sur les flaques | present |
Limite importante : l'etalonnage est global (toit, murs, camions) : la couleur des pixels du batiment change legerement par rapport a v9 ; la geometrie et le contenu du batiment sont inchanges (diff avant etalonnage hors porcs/ouvriers/trappe : 1 836 px dans l'emprise du batiment = trappe, flexible, ouvriers).
Verification : `verifier_porcs_v9.py` 39/39 OUI (56 porcs).
Defauts restants : plage 0,62 = categorie B de D3 (A >= 0,80) ; scene un peu plus sombre ; toit gris uni et citerne inox inchanges ; le couloir reste a 1,8 m de large pour 4 porcs de 1,5 m.
