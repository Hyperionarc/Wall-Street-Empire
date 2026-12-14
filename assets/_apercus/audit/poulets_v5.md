# Audit indépendant : poulets ext v5 et int v2

Auditeur indépendant (n'a rien produit, rien corrigé, aucune génération). Protocole `tools/factory_ai/PROTOCOLE_AUDIT.md`, outil `auditer_tuiles.py`.
Lecture complète : int v2 = **16 tuiles de 1024 px à 100 % lues une par une** (L1-L4 × C1-C4, sans recouvrement < 20 %) ; ext v5 = 3 tuiles 512 px lues à ×2 (image 1024×640, il n'y a pas 16 tuiles à cette taille). Étiquettes : [MESURE] chiffre du script, [OEIL] lu, [HYPOTHESE] non confirmé. Coordonnées = pixels de l'image d'origine (x0,y0,x1,y1).
Sorties : `assets/_apercus/audit/poulets_ext_v5/` et `poulets_int_v2/` (planche_controle.png, detecteurs.json, rapport_modele.md, `defauts/` crops zoomés).

## Verdicts
| Image | Critique | Majeur | Mineur | Verdict |
|---|---|---|---|---|
| ferme_poulets_ext_v5.png | 1 | 3 | 4 | **À CORRIGER** |
| ferme_poulets_int_v2.png | 0 | 4 | 5 | **À CORRIGER** (corrections légères ; pas de défaut d'animal ou d'humain bloquant) |

---
## 1. Extérieur v5 (`ferme_poulets_ext_v5.png`)

Exigence de Rémy : mangeoires nettes, rondes, jaunes ; reste identique à la v4. Vérifié : ~11 mangeoires jaunes en champignon et ~8 abreuvoirs bleus ronds sont nets et lisibles [OEIL, crop `defauts/X1_toit_mange_par_herbe.png`]. Reste du décor identique à la v4 (route, camion, tracteur, silo, bâtiment) [OEIL].

| Gravité | Position | Défaut | Origine | Correction |
|---|---|---|---|---|
| **Critique** | 330,190,720,420 (pente de toit côté parc) | **Régression par rapport à la v4** : le bord de la grande pente de toit est devenu une ligne ondulée organique, l'herbe du parc « mange » le toit ; le bâtiment n'a plus un toit droit. Crop `defauts/X1_toit_mange_par_herbe.png` | composition/masque herbe [OEIL, comparaison v4 : bord droit] | refaire le masque : toit entier par-dessus l'herbe, bord droit à 26,57° |
| Majeur | 440,215,720,330 (+ 1 autre dans le parc) | 2 longues auges jaunes **rectangulaires** subsistent à côté des rondes : ne répond pas à « mangeoires RONDES » | sprite/équipement [OEIL] | les remplacer par des mangeoires rondes ou les retirer |
| Majeur | 560,215,640,260 ; 601,339,656,354 | Poules brunes toujours en grappes soudées (4 à 6 silhouettes fusionnées) comme en v4 | sprite composé [OEIL] | écarter les sprites (distance mini ≈ 1 longueur de poule) |
| Majeur | global | Échelle : poule ≈ 25 px, camion ≈ 130 px (8 m) → poule ≈ 1,5 m ; dans l'intérieur v2 la poule fait ≈ 0,5 m. **Incohérence ext/int d'un facteur ~3** | sprite composé [MESURE approx. + OEIL] | réduire les poules de l'extérieur à ≈ 8-10 px de long |
| Mineur | 511,519,526,534 | Objet noir au pied du quai, usage inconnu (inchangé v4) | FLUX [OEIL] |
| Mineur | 219,226,282,235 | Dents de scie au faîte du toit (inchangé v4) | détourage [OEIL] |
| Mineur | bords droit/bas du losange | Bord pointillé herbe/vide | détourage [OEIL] |
| Mineur | pignon droit | Pignon aveugle ; intérieur v2 a un local d'emballage à ce bout : rien ne l'annonce dehors | FLUX [OEIL] |

---
## 2. Intérieur v2 (`ferme_poulets_int_v2.png`, 2560×1600)

Mesures : silhouette alpha, arête haute = pente 0,500 = **26,57° exact** [MESURE] ; rapport longueur/largeur du bâtiment ≈ 4,0 contre 3,7 attendu (52×14 m), lu sur les arêtes [HYPOTHESE, à ±10 %]. **Échelle poule/humain correcte** : ouvrier ≈ 79 px (1,75 m), poule debout ≈ 25 px de haut [MESURE sur crops] = ratio 0,32 ; le « ≈ 0,45 m vs 1,75 m » demandé est respecté. 8 blocs de volières à 3 étages avec plusieurs centaines de poules, aucune poule fusionnée en « jambon » ni en morceaux sur les 16 tuiles [OEIL] (quelques chevauchements de 2 poules brunes sur les étages, mineurs). 7 ouvriers : 2 mains, 2 jambes, proportions justes, gilets lisibles, aucune main tronquée [OEIL, crops `W1…W7`].

### Ce qui est conforme (à garder)
Volières à 3 étages avec abreuvoirs bleus et mangeoires jaunes ; tapis à œufs beiges avec flèches et œufs blancs/bruns qui mènent à la calibreuse ; calibreuse à 6 bacs de couleur ; table d'emballage avec plateaux d'œufs ; ouvriers qui trient, portent des cartons, palettes cerclées ; trémie jaune au pignon gauche avec ouvrier ; ventilateurs au pignon ; pente 2:1 exacte.

### Défauts
| Gravité | Position | Défaut | Origine / mesure | Correction |
|---|---|---|---|---|
| Majeur | 330,230,2260,1420 (tous les blocs de volières) | **Répétition visible** : le même module de volière est collé 6 à 8 fois en 3 rangées ; la structure est identique au pixel près (12 groupes de copies exactes, 569 à 3667 votes) ; seules les poules sont redistribuées (22 % de pixels strictement identiques sur un échantillon) | sprite composé [MESURE+OEIL] ; crops `defauts/R1b_copie_A.png` / `R1b_copie_B.png` | varier : 2-3 variantes de module (longueur, nombre d'étages, nids ouverts/fermés), décaler les motifs |
| Majeur | cadre d'ensemble | **Incohérence de style avec l'extérieur** : int = illustration plate, aplats, sans texture ; ext = rendu photoréaliste texturé. Couleurs de murs/toit voisines (crème, bleu-gris) mais pas la matière | style [OEIL] | passer un rendu/ombrage commun (grain, éclairage) ou assumer le style et harmoniser l'ext |
| Majeur | nids : ex. 437,250,737,400 | « Poules qui pondent » non lisible : presque toutes les poules sont debout sur les plateaux devant les mangeoires, nids sombres vides, 6-7 poules seulement dans un nid ; les œufs sur les tapis sont des points de 3-4 px | sprite composé [OEIL], crop `defauts/H1_poules_rack.png` | poules accroupies dans les nids (1 sur 3), œufs 2× plus gros sur les tapis |
| Majeur | trémie 127,429,282,579 ; chariot 670,744,707,834 | « Humains qui portent les aliments » : seul 1 ouvrier porte un carton jaune près de la trémie ; aucun sac/chariot d'aliments identifiable ; la trémie jaune ne correspond pas au silo galvanisé gris de l'ext | sprite composé [OEIL] | sacs d'aliments clairs (gros cartons/sacs jaunes), silo identique à l'ext ou trémie recolorée |
| Mineur | visages | Visages sans traits (aplat beige) sur les 7 ouvriers ; même casque jaune/gilet répété | sprite [OEIL], crops `W1`, `W4`, `W5_W6` | 3-4 variantes de teint et de casque |
| Mineur | 230,260,560,420 | Tuyau jaune au sol qui finit dans le vide au pignon, ligne grise verticale sans ancrage | [OEIL], crop `F1_tuyau_jaune_cables.png` | raccorder ou retirer |
| Mineur | lignes fines blanc/gris au-dessus des volières | ~20 fils/tuyaux fins traversent l'image en biais, certains sans extrémité visible | [OEIL] | simplifier |
| Mineur | 2026,983,2431,1293 | Grand local blanc avec ventilateur et porte bleue : usage non lisible (chambre froide ?) | [OEIL] | ajouter un panneau ou le retirer |
| Mineur | blocs mous 18 [MESURE] | Zones lisses (mur, sol béton, local blanc) : style plat, pas des défauts de poules | [MESURE] | néant |

## Recommandation de correction
**Ext v5** : (1) rétablir le toit droit comme en v4 (blocage), (2) retirer ou arrondir les 2 auges rectangulaires, (3) écarter les poules en grappes et réduire leur taille à ~1/3 pour coller à l'intérieur.
**Int v2** : image proche d'être livrable ; corriger la répétition des volières (variantes), faire pondre les poules dans les nids, rendre l'apport d'aliments lisible et rapprocher le style (matière/lumière) de l'extérieur. Ne pas toucher aux poules ni aux ouvriers : propres.
**Livrable à Rémy** : aucune des deux en l'état ; l'intérieur v2 après 4 corrections légères, l'extérieur v5 après correction du toit.
