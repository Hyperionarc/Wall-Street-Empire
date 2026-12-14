# Audit indépendant — cochons ext v3 et int v2

Je n'ai pas produit ces images ; rien n'est corrigé ni généré. Outil : `tools/factory_ai/auditer_tuiles.py` (ext 2 tuiles x2, int 9 tuiles x2, toutes lues ; la 1re passe int en 2 colonnes laissait un trou x 551-733, refaite en 3 colonnes). Je n'ai pas lu les registres du producteur. Étiquettes : [MESURE] chiffre du script, [OEIL] jugement après lecture. Les images sont natives 1024x640 (ext) et 1280x800 (int), sur fond transparent : j'ai jugé sur le composite gris (`composite_gris.png`), pas sur l'aperçu brut qui montre une zone de terre vide qui est en fait transparente.

## Verdicts
- **ext v3 : À CORRIGER** (0 critique, 1 majeur, 6 mineurs). Retouche locale suffit.
- **int v2 : LIVRABLE avec réserve** (0 critique, 0 majeur, 7 mineurs). Réserve : supprimer ou refaire les 2 cadres de portail avant verrouillage.

## EXT v3 — exigences de Rémy
| Exigence | Résultat |
|---|---|
| 3 silos identiques alignés | OK. Copies pixel-à-pixel [MESURE : doublons 327 et 192 votes], alignés sur la pente 2:1 |
| Camion à UNE cabine collé au quai surélevé | OK (cabine unique, cul du camion contre le quai) |
| Camion d'aliment aux silos | OK (citerne + tuyau jusqu'au pied du silo 1) |
| Fosse à lisier + tonne | OK (cuve ronde couverte + tracteur à tonne verte) |
| Bac d'équarrissage, bureau/vestiaire, voitures, ouvriers | OK (2 bacs verts sur dalle, bureau beige, 3 voitures, 6 ouvriers) |
| Vide inutile / gravier vide derrière le bâtiment | OK : la grande zone de terre vide est transparente (supprimée). Reste une bande de terre peu occupée au nord-ouest, mineur |
| Cochons derrière le bâtiment, pas par-dessus | OK, aucun cochon ne chevauche le toit |
| Porcs fusionnés / jambon | OK : tous ont tête, pattes, museau, une seule tête. Contacts seulement (mineur) |
| Mangeoires, abreuvoirs nets | OK |
| Accessoire orphelin | 1 blob noir au quai (mineur, voir E2) |
| Herbe plane | OK |
| Pente 2:1 | OK [MESURE : énergie contours 0,102 sur pente 2:1 contre 0,023 horizontale, 0,051 verticale] |

### Défauts ext (coordonnées dans l'image 1024x640)
| # | Grav. | Où | Quoi | Origine | Reco | Crop |
|---|---|---|---|---|---|---|
| E1 | **majeur** | (540-650, 372-415) | Clôture filaire à poteaux dessinée par-dessus le versant arrière du toit (les pieds des poteaux sont sur la tôle). Erreur d'ordre d'affichage ou de collage [OEIL] | sprite compose / collage | Effacer ce tronçon (repeindre la tôle) ou le passer derrière le faîtage | `defauts/e14_cloture_toit.png`, `e9_batiment_pigs.png` |
| E2 | mineur | (505-525, 505-520) | Blob noir contre la face du quai, lisible comme 2 pneus ; hypothèse : butoirs de quai mal définis | FLUX / sprite | Le redessiner en butoirs rectangulaires ou le retirer | `e2_quai_camion.png` |
| E3 | mineur | roues des 2 camions et du tracteur | Arcs blancs (halo de détourage) sous les roues | détourage | Nettoyer le halo | `e2`, `e3_camion_aliment.png` |
| E4 | mineur | bords de clôture (330-520, 130-225) et (640-990, 195-380), coin de toit (270, 215) | Poussière brune de pixels isolés le long de la découpe | détourage | Nettoyer l'alpha (érosion 1 px) | `e7_panneau_silos_haut.png`, `e8_clotures_bord.png` |
| E5 | mineur | trio (565-612, 318-330), paire (705-740, 318-332) | Cochons museau contre museau ou en contact, sans fusion | placement | Écarter de 8-10 px | `e5`, `e6_amas_cochons_*.png` |
| E6 | mineur | tout le parc | Cochons ~1,4x trop gros [hypothèse chiffrée : 25-30 px de long, soit ~2,5 m, contre un ouvrier de 23 px de haut et une voiture de 48 px (~10,7 px/m)]. Ratio porc/ouvrier plus grand qu'en intérieur | échelle sprites | Réduire de ~30 % | `e4_amas_cochons_gauche.png` |
| E7 | mineur | parc | Ombres des cochons un peu décollées, léger effet flottant ; 2 styles d'auges (béton brun et métal à trémie jaune) | sprite compose | Rapprocher l'ombre ; unifier si voulu | `e4`, `e7` |

## INT v2 — exigences de Rémy
| Exigence | Résultat |
|---|---|
| Coquille propre | OK (murs briques, pare-feux métal, allée béton, pas de bouillie). Réserves I1 et I5 |
| ~24 porcs isolés lisibles | OK : 25 porcs comptés, une tête chacun, aucun fusionné ni « jambon » ; 2 couleurs (rose, brun) |
| Pas de doublon exact trop visible | Réserve : 3 à 5 paires = même sprite (I2) |
| Ouvriers propres | OK mais style jouet, sans visage (I3) |
| Caillebotis cohérents | OK : bandes sombres le long des murs, abreuvoirs à côté, mangeoires côté allée ; clonés (I6) |
| Pas de surcharge | OK, plutôt aéré |
| Même bâtiment/équipement/couleurs que ext v3 | OK pour brique, rose/brun, gilet bleu, casque jaune. Écarts mineurs (I7) |
| Pente 2:1 | OK [MESURE : 0,149 sur pente 2:1 contre 0,011 horizontale, 0,029 verticale] |

### Défauts int (coordonnées dans l'image 1280x800)
| # | Grav. | Où | Quoi | Origine | Reco | Crop |
|---|---|---|---|---|---|---|
| I1 | mineur (réserve) | (1050-1195, 520-690) | 2 cadres de portail/échelle : semi-transparents, on voit la brique et des traits à travers les barreaux, rôle ambigu, l'un posé sur le bord du sol | FLUX peinture (admis) | Supprimer ou refaire en sprite plein | `defauts/i1_portails.png` |
| I2 | mineur | paires à (290,195)/(290,228), (578,338)/(570,372), (455,305)/(510,300), (730,447)/(805,445), (855,508)/(870,474) | Les deux porcs d'une paire sont le même sprite (même pose, teinte ou miroir). [MESURE : patchs 25x22 px identiques pixel à pixel, 54 à 75 votes, décalages (195,97), (272,143), (284,137)] | sprite compose | Utiliser des poses différentes par paire | `i4_paire_rose.png`, `i5_paire_brune.png` |
| I3 | mineur | (440,340) et (950,600) | Ouvriers lisses type figurine, visage vide (debout) ou brun peu défini (marche), face à des porcs réalistes. Propres, proportions OK | sprite 3D | Version plus réaliste ou accepter | `i2_ouvrier_marche.png`, `i3_ouvrier_debout.png` |
| I4 | mineur | (1000-1090, 545-575) | Porc couché en boudin, pattes invisibles, lit un peu comme un « jambon » à 1x, mais tête et oreille OK | sprite | Pose couchée plus lisible | `i6_porcs_couches.png` |
| I5 | mineur | (905-960, 735-760) et bord avant | Bord avant incohérent : mur bas brique à gauche, plateau nu, puis un plot de brique isolé au coin | FLUX | Continuer le mur bas ou retirer le plot | `i7_stub_angle.png` |
| I6 | mineur | 12 enclos | Modules enclos/caillebotis clonés. [MESURE : 4137 votes, décalage (281,141)]. Cohérent pour des enclos identiques mais répétitif ; mangeoires identiques aussi | cloné (admis) | Varier légèrement (usure, 1 bol de plus) | `i8_caillebotis.png` |
| I7 | mineur | global | Écarts avec ext v3 : mangeoires métal à l'intérieur contre béton/métal dehors ; pas de porte de quai sur le pignon sud-est ; ratio porc/ouvrier plus petit qu'en ext (porc ~0,7 ouvrier ici contre ~1,2 dehors) | cohérence | Aligner l'échelle des porcs ext sur int (cf. E6) | composite |

## Reco finale
1. Ext v3 : effacer la clôture sur le toit (E1), nettoyer halos et poussière (E3, E4), réduire les porcs de 30 % (E6). Pas de régénération complète.
2. Int v2 : retirer les 2 cadres de portail (I1), varier 2 ou 3 paires (I2). Sinon livrable.
3. Verrouiller après un nouvel audit indépendant des seules zones retouchées.

Fichiers : `assets/_apercus/audit/cochons_v3_ext/` et `cochons_v3_int/` (composite_gris.png, planche_controle.png, detecteurs.json, rapport_modele.md, defauts/).
