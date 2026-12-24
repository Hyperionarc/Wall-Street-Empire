# Laiterie bovins : extérieur v6 + intérieur v7 (tour 3 ; producteur, auto-contrôle, l'auditeur indépendant décide)

Fichiers : `assets/phase2_hd_cloud/pilote/ferme_bovins_ext_v6.png`, `ferme_bovins_int_v7.png` (versions précédentes intactes). Contrôles : `_apercus/regles_ferme_bovins_{ext_v6,int_v7}.md` ; tuiles x2 : `assets/_apercus/audit/laiterie_v6_ext/`, `laiterie_v7_int/`.

| Défaut du tour 2 | Correction |
|---|---|
| EXT N1 : pile de balles sur perches (collage « bûches ») | sprite collé supprimé ; pyramide 3-2-1 de 6 balles DESSINÉE (flancs ombrés, bouts à anneaux de paille, ombre au sol) sur le gravier de la cour, loin du mur du silo |
| EXT N2 : ouvriers 1,8x trop grands | échelle des 3 ouvriers divisée par ~2 (≈ 20 px, 1,75 m au même facteur que la cabine du camion et les vaches) |
| EXT N3 : ouvrier chevauchant une vache | berger déplacé sur l'herbe libre |
| INT C1 : vaches du carrousel fusionnées | 16 postes, 14 vaches (2 libres à l'entrée), une par poste ; taille 0,85 et rayon 3,9 m (têtes dans la rambarde) ; robes alternées (noire/blanche, rousse, claire) + ombre de contact et liseré sombre : on distingue chaque corps, pattes et tête ; visibilité min 75 % |
| INT M1 : griffes absentes sur les vaches du bas | une griffe (4 gobelets, corps inox, flexible noir + tuyau blanc) sur CHAQUE vache, y compris de face (griffe sous le ventre, dessinée devant la vache) : 14 griffes |
| INT M2 : allée sale floue / pixellisée | lisier dessiné net : nappes à bords francs avec liseré humide, flaques brillantes, bouses, sillons du racloir ; côté propre : béton clair avec joints de dalle ; le décor (barrière, foin) n'est plus recouvert |
| INT M3 : file d'attente sur le rail / pattes sur la barrière | file de 3 vaches décalée de 1,3 m vers l'extérieur, parallèle au rail (aucun chevauchement) ; rangée proche reculée de 0,6 m : pattes derrière la barrière |

Contrôles : ext R1-R15, F1-F17 OK sauf F4 (3 vaches sur le volume du silo, comme v4/v5). Int : I1-I3, I5-I9, I11, I12 OK ; I4 (barrière du fond grise à cadre vert, connue) ; I10 sans extérieur fourni.
Non traité : bandes sombres le long de la clôture du pré (ombre des lisses), veaux/niches (N5), fosse à lisier (N6), jauges de cuve.
