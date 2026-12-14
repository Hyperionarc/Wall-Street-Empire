# Registre producteur - cochons ext v5 (corrections des regressions de v4, audit cochons_v4.md)

Pas de FLUX : meme base (seed 201), meme liste de porcs que v3 (49), echelle x0,8 faite sur le sprite isole. v4 reste intact. Verdict final a l'auditeur independant (rien n'est verrouille).
Tuiles : 3 tuiles x2 dans `tuiles/`, detecteurs dans `detecteurs.json`. Fichier : `pilote/ferme_cochons_ext_v5.png`. Script : `tools/factory_ai/porcs_v5_compose.py`.

| Defaut audit v4 | Traitement | Resultat |
|---|---|---|
| E1 critique : porc brun decapite | cause : l'ecartement de v4 l'avait pousse dans le masque du batiment (sprite efface). v5 : plus aucun porc n'est coupe par le masque (12 porcs deplaces de 4 a 44 px, 0 paire en contact, verifie par calcul), jamais de retouche sur l'image | porc brun entier, tete visible, a cote du point d'eau |
| E2 majeur : encoche toit cabine camion | `sans_halo` reecrit : ne retire que les arcs clairs au bas/droite des pneus (fond transparent le plus proche vers le bas ou la droite, pres d'un pneu) | cabine intacte (zoome) |
| E3 : encoche toit tracteur | idem | cabine et tuyau d'echappement intacts |
| E4 : ombres, flou | ombres reduites (decalages x0,8, ellipse plus serree, pres des pieds) ; leger reaffutage des sprites reduits | ombres collees aux pieds. Les porcs restent un peu mous (sprite reduit) |
| E5 : poussiere sur clotures | haut-gauche : croute de terre au-dessus de la cloture decoupee selon la droite iso du bord (terre/cloture seulement, toit conserve) ; pointes et ilots retires | bord haut-gauche net. Reste quelques pixels isoles le long du bord haut-droit (zoome x7) |
| E6 : patch de toit lisse | haute frequence (cannelures) copiee d'une zone saine decalee de 144 px le long de u, ecretee, objets exclus | texture presente mais plus douce que la tole d'origine |
| E7 : tache face du quai | face reconstruite par translation de 22 px le long de u (meme face) | tache disparue |
| E8 : pixels verts citerne | trous transparents du sprite (rambarde/trou d'homme) combles avec le metal voisin | plus de vert, sauf 1-2 pixels au bord du trou d'homme |

Preuve par diff pixel v3 -> v5 : 36 901 px changes sur 655 360 (5,6 %), 0 hors zones declarees (toit, face du quai, porcs + ombres, vehicules, bord du losange) : `pilote/_meta/diff_pixels_ext_v3_v5.json`.
Controles : 39 regles OK (`pilote/_meta/regles_ferme_cochons_ext_v5.json`).
Defauts restants honnetes : tache blanche (reflecteur) a l'arriere du camion de betail ; halos gris residuels sous quelques roues ; porcs un peu flous ; toit un peu plus lisse que l'original.
