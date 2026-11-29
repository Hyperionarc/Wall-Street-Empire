# Journal du responsable Chantier naval HD (qualité esthétique du chantier de la baie)

## Mission (Rémy)
« Il faut améliorer la qualité esthétique » du chantier naval de la baie. Constat sur sa capture : un cadre jaune, une dalle de béton grise très plate avec un portique
jaune en dessin vectoriel, un conteneur isolé, quelques cases de quai gris uni, de l'eau, un petit navire : pauvre, plat, incohérent avec la 3D du quai, de la plage et du port.
Responsabilité : le chantier de la ville et le chantier du joueur (`shipyd`, 3 × 3) ont la qualité 3D procédurale des bâtiments HD, et la bande du chantier se lit comme
un vrai chantier naval, avec l'avancement des commandes visible. Indicateur : `tools/tests/t137_chantier_naval_hd.js`. Les noms de fonctions font foi (préfixe `cn`).

## Avant
`captures/chantier_hd_avant.jpg` (zone, jour 40, chantier du joueur posé) : hangar en prisme gris lisse, cales en aplat, portique Goliath en deux traits jaunes,
navires vectoriels (`navBoat`), aucun décor de chantier.

## 1. Sprites 3D procéduraux (`tools/sprites_procedural/chantier.js`, 22 images, Three.js 0.160.0, même lumière que les bâtiments : azimut 45°, soleil haut-gauche, GTAO)
- **`chantier_naval`** (3 × 3, mer à l'est = face +X) : terre-plein en dalles de béton (joints, taches de rouille et d'huile, bandes jaunes le long des voies du
  portique, cheminement piéton, zone de levage hachurée), **cale de construction inclinée** (radier qui plonge de 1 m vers la mer, mur bajoyer, coulisses de lancement
  en bois et plat d'acier, tins de quille en piles de bois sur semelle d'acier, tins de bouchain, eau qui remonte dans le bas de la cale avec liseré d'écume),
  **atelier de préfabrication** à charpente métallique (bardage nervuré, poteaux apparents, bandeau de polycarbonate, porte coulissante entrouverte, lanterneau,
  extracteurs de fumées de soudage), pignon côté mer ouvert sur la halle (pont roulant, bloc de coque), **chemin de roulement extérieur avec pont roulant** au-dessus
  du **parc à blocs** (blocs de coque à l'apprêt sur madriers, piles de tôles), **bureaux préfabriqués** R+1 (coursive, escalier, climatiseur), conteneurs d'atelier,
  fourgon de service, profilés, mâts d'éclairage, panneaux d'avertissement sans texte, **clôture** en treillis soudé avec portail et barrière, quai côté mer
  (couronnement, liseré jaune, bittes, pied mouillé), voies du portique, **jambe arrière du portique**, six ouvriers (casque blanc, gilet orange ou jaune).
- **`chantier_portique`** : jambe avant, deux poutres caissons, passerelles, chariot, moufle et palonnier au-dessus de la cale, cabine du grutier ; dessiné APRÈS la
  coque (la poutre passe au-dessus, la jambe avant devant la coque, la jambe arrière derrière).
- **Coques** (`coque_<type>_<étape>`, cadre L + 2 m × largeur + 4 m, quille à Y = 0) : carène lissée par sections (étrave élancée, bouchain, tableau, tonture),
  antifouling, ligne de flottaison, liston ; 4 types (cargo 27 m, pétrolier 28 m, yacht 20 m, voilier 12,5 m à quille à bulbe et safran) × 4 étapes :
  1 **quille posée** (quille, étrave, couples de l'arrière), 2 **assemblage des blocs** (bloc arrière bordé à l'apprêt, couples nus à l'avant, échafaudage),
  3 **coque bordée** (apprêt gris, antifouling rouge, superstructure en cours : niveaux du château et poteaux, flybridge en poteaux, pont sans mât),
  4 **navire achevé** (château à passerelle et ailerons, cheminée à bande unie, canots, conteneurs ; pétrolier à pont rouge, tuyauteries, passerelle, collecteur ;
  yacht à salon vitré, pont supérieur, flybridge, hard-top, plateforme de bain ; voilier à rouf, cockpit, mât, bôme sous taud, génois enroulé, haubans).
- **`chantier_ponton`** : ponton d'armement sur pieux (défenses, bittes, liseré jaune), **grue d'armement à flèche en treillis**, passerelle, mât d'éclairage, ouvriers.
- Décor de zone (1 × 1, dalle inscrite dans la case pour garder le liseré jaune visible) : **`chantier_stock`** (tôles, profilés, conteneur, bobine),
  **`chantier_bloc`** (bloc de double fond et de bouchain, varangues, échafaudage, soudeurs), **`chantier_travelift`** (élévateur à bateaux bleu, yacht dans ses sangles).
- `lib3d.js` : option `yCut` (profondeur gardée sous la dalle) pour la cale qui plonge et l'échafaudage qui descend jusqu'au radier ; `render.js` écrit les
  métadonnées à côté des images quand on rend dans un autre dossier (aperçus).
- Aucun texte, aucune marque ; jaune des engins en ocre industriel (teinte 40°).

## 2. Jeu (`game.template.html`)
- `cnDrawYard` (bâti, case avant) : chantier, coque(s) sur la cale, portique. `cnWater` (avant le bâti) : ponton d'armement, navires à couple (le plus avancé contre
  le ponton), remorqueur (`port_remorqueur_ne`) en poussée. `cnHullAfloat` : coque descendue de son tirant d'eau et coupée à la flottaison (losange de la flottaison),
  liseré d'écume.
- Étapes (`cnStage`) liées à la file de commandes `S.nav.ord` (chantier du joueur) ou au cycle `mpYardState` (chantier de la ville) : < 14 % quille, < 36 % blocs,
  < 60 % coque bordée sur cale, mise à l'eau à 60 % (`NAV_LAUNCH`, inchangé), < 80 % armement à quai (coque à l'apprêt), puis armement final et essais (navire achevé),
  navire livré 6 jours au ponton. Deux petites coques en tandem sur la cale si elles tiennent (deux voiliers).
- Survol du chantier de la ville et carnet de la fiche : l'étape en clair (`cnStageTxt` : quille posée, assemblage des blocs, coque bordée prête au lancement,
  à flot armement à quai, armement final et essais).
- Mer au sud : même dessin retourné (miroir de l'écran autour du centre de l'emprise) ; mer à l'ouest ou au nord (rive sud de la baie) : dessin vectoriel d'origine.
- Zone du chantier (`CN_DECO`) : aires de stockage sur les cases où un chantier 3 × 3 ne tient pas ((87, 30), (85, 31), (86, 31), (84, 35), (85, 35)) ; elles
  s'effacent sous un bâtiment ; l'aplat, le liseré et le pointillé jaunes restent dessinés (la dalle des aires est inscrite dans la case).
- Décor pur : rien de nouveau dans la sauvegarde `wse-city-v8` ; aucun `rnd()` ; l'économie du chantier (`NAV_*`, appels d'offres, acomptes) n'est pas touchée.
