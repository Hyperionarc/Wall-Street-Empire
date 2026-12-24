# Laiterie bovins : extérieur v5 + intérieur v6 (producteur, auto-contrôle ; l'auditeur indépendant décide)

Fichiers : `assets/phase2_hd_cloud/pilote/ferme_bovins_ext_v5.png`, `ferme_bovins_int_v6.png` (v4 / int v5 intacts). Sans vivants et méta dans `_meta/`, contrôles dans `_apercus/regles_ferme_bovins_{ext_v5,int_v6}.md`, tuiles x2 dans `assets/_apercus/audit/laiterie_v5_ext/` et `laiterie_v6_int/`.

| Défaut de l'audit | Correction |
|---|---|
| EXT : pyramide de ~10 balles rondes sur le toit (F+1) | effacée du toit (repli du plan de toit) ; pile reposée AU SOL dans la cour (sprite isolé + ombre) |
| EXT : ouvrier en lévitation à la barrière (F+2) | ancien ouvrier supprimé ; 3 nouveaux sprites, pieds au sol, aucun contre une clôture |
| EXT : humains qui n'agissent pas (F+4) | un ouvrier tient le flexible à côté de la prise de la citerne, un pousse une brouette de foin vers le hangar, un berger à bâton marche parmi les vaches |
| EXT : abreuvoir illisible | 2 bacs béton redessinés avec eau bleue lisible, reflets, flotteur, tuyau ; anciens bacs FLUX effacés |
| EXT : frange en dents de scie en haut du pré | bac bleu du coin haut effacé ; les bandes sombres le long de la clôture (ombre des lisses) restent : non traité |
| INT : carrousel (F+3, F+4) | 14 vaches sur 16 postes, réparties sur tout le tour (profil, 3/4, face, dos selon le cap), 2 postes libres à l'entrée ; chaque vache a une griffe (gobelets inox/noir + flexible noir + tuyau à lait blanc) reliée à un anneau à lait en inox ; conduite de lait jusqu'aux cuves (jauges de niveau gardées) ; écran de traite sur le moyeu ; 3 ouvriers dans la fosse (gobelet, trempage, écran) ; file de 3 vaches qui arrivent vers l'entrée |
| INT : stabulation (F+5) | un ouvrier pousse une brouette de foin (brins tombés derrière), un racle le lisier : allée propre (béton clair strié) côté racleur, sale (lisier sombre, bouses, reflets) devant la lame |
| INT : pattes avant de la rangée du fond sur la barrière | rangée du fond reculée de 0,6 m : les pattes restent derrière la barrière |

Contrôles : I3, I5, I7, I9, I11 OK. Limites connues : I4 (barrière du fond grise à cadre vert, comme v5), I6/I8 mesurent la visibilité (>= 70 % / 85 %) : quelques vaches de profil du carrousel et les vaches de la rangée proche ont 65–80 % visibles (recouvrement normal), I12 (peintures noires) à vérifier.
Sprites ouvriers : FLUX (klein 4B, CPU), gabarits `scenes_objets_laiterie5.py`, détourage `laiterie5_objets.py`, dossier `pilote/laiterie_v5/`.
