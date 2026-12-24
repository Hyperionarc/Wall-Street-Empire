# Re-audit indépendant — guichets v3 (commit 103c6cb)

Étiquettes : [MESURE] script, [OEIL] lecture visuelle. Lu : 4 PNG v3 sur gris 226 (`reaudit_guichets_v3/*_gris.jpg`), json, planche avant/après dans le jeu, crops boutique. Je n'ai rien corrigé.

## Verdict : LIVRABLE pour les 4 (0 critique, 0 majeur ; tous mes défauts v2 corrigés)

| Image | Verdict | Défauts v2 -> v3 |
|---|---|---|
| station_service_int_v3 | LIVRABLE | boutique : frigos (bloc noir vitré à gauche, rayons), 3 rayonnages, caisse avec comptoir, **caissier derrière**, **2 clients** (rayon + comptoir) : corrigé. Triangle noir 365 px : disparu [MESURE : aucune composante sombre à x73-99 y422-446 ; plus gros noir = châssis du camion-citerne et frigo]. Auvent : cadre sans toit, pompes et voitures lisibles : corrigé (choix de coupe). Borne d'air : automobiliste debout, main sur la voiture, devant la borne bleue : corrigé. Voie fléchée entrée/sortie + camion-citerne UNE cabine en livraison (tuyau jaune vers la trappe) : ajout crédible. |
| station_recharge_int_v3 | LIVRABLE | 9 humains visibles (abri avec 2 personnes, 3-4 aux bornes, technicien au local), route d'accès avec marquage, 8 voitures variées, ombrière PV bleu-vert à liseré vert : PV cohérent avec le toit vert extérieur [OEIL]. Mineur : l'abri de gauche reste petit. |
| chantier_naval_int_v3 | LIVRABLE | **coque lisible** : virures rouges, membrures, échafaudage, soudeur et étincelles, dans la halle et hors des poteaux : corrigé. Pont roulant dans la halle (poutre jaune sous le toit) prolongé par le portique de mise à l'eau : corrigé. Chariot élévateur avec cariste, route, barrière rayée, barre noire disparue [MESURE : 0 composante noire >=60 px]. Mineurs : le portique de lancement dépasse le toit côté eau, container vert imposant, 1 ouvrier masqué derrière le portique. |
| port_plaisance_int_v3 | LIVRABLE | 10 bateaux variés (couleurs, voiliers/yachts), opérateur de travelift debout avec télécommande, route + barrière + parking (4 voitures) + cheminement jusqu'aux passerelles : corrigé. Barre noire disparue [MESURE : 2 petites composantes de 71-81 px, fenêtres de bateaux]. Mineurs : bateaux amarrés très serrés au ponton principal ; le travelift enjambe une berge un peu étroite. |

## Humains ~24 px dans le panneau
[MESURE] ppc v3 : port 386, chantier 390, station 459, recharge 468 ; v2 : 301 / 324 / 355 / 376. Hauteur d'un humain en px écran = ppc/385 x 41 (formule du producteur, vérifiée visuellement sur 3 personnages) : port 41, chantier 41,5, station 49, recharge 50 px dans le PNG, contre 32 / 34 / 38 / 40 en v2 (+20 à +30 %). Rendu dans le panneau du jeu (échelle ≈ 0,55 d'après la planche) : ≈ 23 / 23 / 27 / 27 px. Cible 24 px : port et chantier un peu en dessous (-1 px), station et recharge un peu au-dessus (+3 px). Acceptable, aucune corrélation avec un défaut.

## Réserves
Le cadrage serré laisse de la marge dans le panneau (scène ≈ 75 % de la largeur) sans effet gênant. Humains toujours petits en absolu (≈ 23 px) mais lisibles avec tâche visible. Aucune répétition de clones notée.
