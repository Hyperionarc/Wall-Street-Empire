# Audit indépendant — cochons ext v4 et int v3 (corrections)

Je n'ai produit aucune de ces images ; rien n'est corrigé ni généré. Fonds transparents : jugement sur composite gris. Toutes les tuiles lues (ext 2, int 9, x2) et crops côte à côte v3/v2 (haut) contre v4/v3 (bas) dans `cochons_v4_ext/defauts/` et `cochons_v4_int/defauts/`. Coordonnées : ext 1024x640, int 1280x800.

## Verdicts
- **ext v4 : À CORRIGER** (1 critique, 1 majeur, 6 mineurs). Ancien majeur (clôture sur le toit) corrigé, mais la retouche a créé 2 régressions.
- **int v3 : À CORRIGER** (0 critique, 1 majeur, 5 mineurs). Portails supprimés, mais l'extrémité sud-est est mal reconstituée.

## 1. Vérification des défauts de l'audit précédent
| Défaut | Statut |
|---|---|
| E1 ext : clôture sur le toit | CORRIGÉ (tronçon effacé). Reste un patch de tôle lissé, sans cannelures, visible (E6) |
| E2 ext : blob noir au quai | CORRIGÉ, laisse une tache sombre sur la face du quai (E7) |
| E3 ext : halos blancs sous roues | CORRIGÉ sur les 2 camions et le tracteur |
| E4 ext : poussière de détourage clôtures | AMÉLIORÉ, reste quelques pixels isolés (haut-gauche) |
| E5 ext : porcs en contact | CORRIGÉ, mais en effaçant la tête d'un porc brun (E1 ci-dessous) |
| E6 ext : porcs 1,4x trop gros | CORRIGÉ (x0,8) ; porcs un peu flous mais lisibles |
| I1 int : 2 cadres de portail | SUPPRIMÉS, mais la zone est mal reconstituée (N1) |
| I2 int : paires = même sprite | CORRIGÉ : poses différentes dans les paires |

## 2. Diffs [MESURE]
- Ext v3 -> v4 : 32 263 px différents = **4,92 %** (annoncé 4,9 % : confirmé), 674 px d'alpha changés (bords de clôture). Zones touchées : porcs du parc, bande de toit (480-700,340-440), quai et camion à une cabine, 2 camions et tracteur (halos), bords de clôture. Rien de visible hors de ces zones, mais la bbox des changements couvre presque tout le parc.
- Int v2 -> v3 : 45 884 px différents = **4,48 %** (annoncé 4,5 % : confirmé), alpha identique (0 px), silhouette intacte. Zones : porcs (poses) et extrémité sud-est (1020-1245,500-770). Caillebotis, murs, cloisons : inchangés.
- Détecteurs v4 : pente 2:1 ext 0,102 / int 0,152 (identique à avant) ; int 0 copie exacte de porcs hors modules d'enclos.

## 3. Défauts ext v4
| # | Grav. | Où | Quoi | Reco | Crop |
|---|---|---|---|---|---|
| E1 | **critique** | (563-577, 325-336) | Le porc brun du trio est réduit à un bloc brun sans tête ni pattes avant (la tête a été effacée en séparant le trio) : lit comme un « jambon » | Remettre un porc brun entier à cet endroit | `x8_brun_petit_v3_haut_v4_bas.png`, `x3_trio_*` |
| E2 | **majeur** | (423-434, 493-500) | Camion à cabine unique : l'angle arrière-gauche du toit de cabine est mordu (encoche sombre) par le nettoyage du halo | Restaurer le toit de cabine depuis v3 | `x10_cab_v3_haut_v4_bas.png` |
| E3 | mineur | (277-285, 439-445) | Petite encoche similaire sur le toit de la cabine du tracteur | Idem | `x11_tracteur_*` |
| E4 | mineur | parc | Porcs réduits un peu flous ; ombres encore à l'ancienne taille, porcs un peu décollés | Réduire aussi les ombres | `x9_ombres_*` |
| E5 | mineur | haut-gauche (250-540,120-240), droite (780-1000,300-400) | Poussière de détourage réduite mais encore présente sur la clôture | Éroder l'alpha de 1 px | `x4_*`, `x5_*` |
| E6 | mineur | (560-640, 357-400) | Patch de toit lissé sans cannelures à l'endroit de la clôture effacée | Reprendre la texture de tôle | `x1_toit_*` |
| E7 | mineur | (517-538, 512-522) | Tache sombre résiduelle sur la face du quai (ex-blob noir) | Nettoyer | `x2_quai_*` |
| E8 | mineur | citerne (feed truck) | 2 ou 3 pixels verts sur le dessus de la citerne | Nettoyer | `x12_camion_aliment_*` |

## 4. Défauts int v3
| # | Grav. | Où | Quoi | Reco | Crop |
|---|---|---|---|---|---|
| N1 | **majeur** | zone (1050-1215, 570-700) | Reconstitution ratée après la suppression des portails : bord avant du sol coupé et décalé (marche et trou à (1058,680-695) et (1204,619)), tronçon de cloison terminé en dents de scie (1090-1116,639-669), patch de béton lissé et flou sur le pied du mur (1170-1200,575-590), base de brique remplacée par un aplat gris. Visible à 100 % | Refaire proprement ce coin : prolonger la dalle et le bord, ou restaurer v2 et retirer seulement les barreaux | `y1_extremite_se_v2_haut_v3_bas.png`, `y2_bord_avant_v2_haut_v3_bas.png` |
| N2 | mineur | (440,340) et (950,600) | Ouvriers toujours lisses sans visage (inchangé) | Accepter ou refaire | tuiles |
| N3 | mineur | (1000-1090,545-575) | Porc couché en boudin (inchangé) | Pose plus lisible | `y5_*` |
| N4 | mineur | 12 enclos | Modules enclos/caillebotis clonés (inchangé, cohérent) | Varier légèrement | tuiles |
| N5 | mineur | global | Écarts de cohérence avec ext (auges, pas de porte de quai) | Voir audit précédent | — |
| N6 | mineur | pairs | Poses des paires variées, mais mêmes modèles de sprite réutilisés ~6 fois | Accepter | `y3_paire_rose_*` |

Points OK int : 25 porcs lisibles, une tête chacun, pas de fusion ; caillebotis intacts ; pas de porc trop petit ni pixellisé (les porcs int n'ont pas été réduits).

## 5. Outil corrigé
`auditer_tuiles.py` : le détecteur de blobs renvoyait un dict sans `aire_mediane` quand aucun blob n'était trouvé, d'où le KeyError dans le rapport. Corrigé (le cas « aucun blob » renvoie aire 0, listes vides). Testé sur ext v4 avec `--cible rose` (0 blob car les porcs réduits passent sous le seuil de 250 px d'aire) : le rapport est produit sans erreur. Limite à retenir : le détecteur ne voit plus les petits porcs, la lecture des tuiles reste obligatoire.

## 6. Reco
1. Ext : restaurer le porc brun entier (E1) et le toit de cabine (E2). Le reste est cosmétique.
2. Int : refaire le coin sud-est (N1). Rien d'autre de bloquant.
3. Contrôle indépendant sur ces seules zones, puis verrouillage.
