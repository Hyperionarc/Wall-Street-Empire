### Ferme de poulets, extérieur v8 (v7 + grappes de poules + rampe nette) : contrôles automatiques

Fichier : `assets/phase2_hd_cloud/pilote/ferme_poulets_ext_v8.png` (2048 x 1280). G1-G10 + diff contre v7.

| # | Règle | Seuil | Mesure | Verdict | Statut |
|---|---|---|---|---|---|
| G1 | taille et alpha identiques à v7 | 2048 x 1280 RGBA | 2048 x 1280 | OUI | VÉRIFIÉE |
| G2 | RIEN d'autre n'a changé : pixels différents (> 6/255) hors du parc (poules) et du cadre de la rampe | = 0 | 0 hors zones ; 54888 au total (2.09 %) | OUI | VÉRIFIÉE |
| G3 | mêmes ouvriers, camion, palettes que v7 | identiques | 4 ouvriers ; camion v = [53.9] ; palettes [[41.0, 46.9], [49.7, 46.7]] | OUI | VÉRIFIÉE |
| G4 | RAMPE du quai nette : contraste de l'arête flanc / dessus de la rampe, netteté (variance du laplacien) du cadre, témoin v7 flou | contraste v8 >= 20 niveaux et >= 2 x v7 ; netteté v8 >= 2 x v7 | contraste v7 10.1 -> v8 29.6 ; netteté v7 377.6 -> v8 5091.3 | OUI | VÉRIFIÉE |
| G5 | poules en GRAPPES (indice de Clark-Evans : 1 = semis au hasard, < 1 = grappes ; v7 = confetti) | v8 <= 0,80 ; v7 (témoin) >= 0,95 | v7 : 1.11 ; v8 : 0.72 | OUI | VÉRIFIÉE |
| G6 | grappes de 4 poules et plus (poules à moins de 1,2 m l'une de l'autre en chaîne) : nombre et tailles variées | >= 10 grappes, tailles de 4 à >= 9 poules ; au moins 4 tailles différentes | v7 : 1 grappes [4] ; v8 : 10 grappes [10, 6, 5, 5, 5, 5, 4, 4, 4, 4] (4 tailles différentes) | OUI | VÉRIFIÉE |
| G7 | ZONES VIDES entre les groupes : part des carrés de 4 m x 4 m du parc sans aucune poule | v8 >= 30 % et >= 2 x v7 (témoin) | v7 : 21 % ; v8 : 46 % (46 / 99 carrés) | OUI | VÉRIFIÉE |
| G8 | poules rassemblées autour des mangeoires, abreuvoirs, abris et zones d'ombre ; quelques solitaires qui picorent | >= 80 % à moins de 3,2 m d'un point d'intérêt ; 8 à 20 solitaires | 89 % près des points ; 14 solitaires ; 32 poules à l'ombre | OUI | VÉRIFIÉE |
| G9 | tailles et orientations variées ; échelle poule / ouvrier réaliste (réel ~ 0,25) | 3 tailles ; 3 espèces ; 35-65 % retournées ; rapport hauteur poule debout / ouvrier entre 0,15 et 0,32 | tailles [0.9, 1.0, 1.1] ; espèces ['blanche', 'brune', 'coq'] ; 58 % retournées ; rapport 0.28 | OUI | VÉRIFIÉE |
| G10 | nombre de poules du parc | 100 à 200 | 134 poules (v7 : 251) | OUI | VÉRIFIÉE |
