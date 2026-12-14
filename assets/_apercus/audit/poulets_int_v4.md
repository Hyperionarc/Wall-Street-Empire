# Audit indépendant — ferme_poulets_int_v4.png

Image : `assets/phase2_hd_cloud/pilote/ferme_poulets_int_v4.png` (2560x1600), comparée à `ferme_poulets_int_v3.png`.
Je n'ai pas produit l'image, je ne corrige rien. Outil : `tools/factory_ai/auditer_tuiles.py` (16 tuiles 1024 à 100 %).

## Verdict : LIVRABLE (0 critique, 0 majeur, 5 mineurs)

## 1. Vérification « 0 pixel changé hors zone » — CONFIRMÉE [MESURE]
- Diff RGBA v4 vs v3 : 42 186 pixels différents, tous dans la boîte (1671,1184)-(2261,1455) (590x271 px).
- Alpha : différence = 0. Histogramme sur grille de 160 px : aucun changement hors de x 1600-2400 / y 1120-1500.
- Détecteurs v4 identiques à v3 hors zone : 0 copie exacte, mêmes 25 blocs « mous » (béton/toit lisse), pente 2:1 = 0,082.
- Donc aucune régression possible sur le reste de la scène (poules, racks, tapis, chambre froide, bâtiment) : les pixels sont identiques.

## 2. Lecture de la zone (tuiles L3_C3, L3_C4, L4_C3, L4_C4 + crops x5 dans `poulets_int_v4/defauts/`) [OEIL]
- Boîtes à œufs reconnaissables : OUI. Alvéoles lisibles (cases blanches et brunes), couvercle transparent / rabats ouverts, œufs visibles. Boîtes empilées sur la table (liseré bleu), plateaux à plat avec alvéoles, ouvrier qui porte une boîte avec les œufs imprimés sur le dessus.
- Flux calibreuse -> boîtes -> table -> palettes -> chambre froide : lisible. Petits bacs à rabat de couleur en sortie de calibreuse (bleu, jaune, orange, rouge, violet, comme les 6 sorties), barquettes remplies, table d'emballage avec piles, palettes de cartons avec logo œuf et sangles bleues, tiroirs ouverts montrant des œufs, porte « FROID 4 °C » inchangée.
- Ouvriers (4 dans la zone) : propres, gilets, casques, mains sur les boîtes, proportions correctes. Aucun objet flottant, aucune boîte coupée, aucune couture visible au bord de la zone retouchée.

## 3. Défauts mineurs (hypothèses à l'œil, non mesurées)
1. Visages des ouvriers encore peu définis (déjà signalé en v3).
2. Barquettes en sortie de calibreuse : œufs blancs et bruns mélangés dans la même barquette alors que la calibreuse trie par calibre (cohérence de lecture seulement).
3. Les « boîtes » sont surtout des plateaux alvéolés empilés (grille ~2x6, 30 sur les feuilles plates) : on lit 12 et plateaux de 30, pas nettement des boîtes de 6 distinctes.
4. Les 6 bacs colorés de la calibreuse restent très gros par rapport aux barquettes et à l'ouvrier (inchangé depuis v3).
5. Les trois palettes ont le même gabarit de carton (répétition de modèle, comme les racks).

Fichiers : `assets/_apercus/audit/poulets_int_v4/` (planche_controle.png, detecteurs.json, rapport_modele.md, defauts/zone_v4.png, zone_v3.png, B1-B5).
