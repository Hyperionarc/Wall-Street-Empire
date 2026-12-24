# Re-audit independant des 4 interieurs guichets v5 (commit 32b5aea)

Images sur gris 226. [MESURE] = mon script ; [OEIL] = lecture ; [HYPOTHESE] = donnee du producteur reprise telle quelle.

## Verdicts
| Image | Verdict | Critique | Majeur | Mineur |
|---|---|---|---|---|
| station_recharge_int_v5 | **LIVRABLE** | 0 | 0 | 4 |
| station_service_int_v5 | **LIVRABLE** | 0 | 0 | 2 |
| port_plaisance_int_v5 | **LIVRABLE** | 0 | 0 | 2 |
| chantier_naval_int_v5 | **LIVRABLE** | 0 | 0 | 2 |

Commun : pente 0,500 (json producteur, plan redresse coherent), aucune marque/texte, pas de levitation vue.

## Station de recharge : ce que tu m'as demande de verifier
Methode : j'ai calibre la camera de l'image sur les 6 humains (positions sol du json -> pixels, residu <= 1,3 px) puis redresse l'image au sol (z = 0, 40 px/m) : `plan_redresse_recharge_v5.jpg`. L'angle se mesure alors sur les lignes de places peintes (au sol, donc sans parallaxe).
- **Angle des epis** [MESURE] : 4 lignes cote nord = 118,8 / 118,6 / 119,7 / 118,8 deg -> 61,0 deg de l'axe de l'ilot ; 3 lignes cote sud = 57,5 / 57,2 / 57,5 deg -> 57,4 deg. Les deux cotes sont en miroir (V, cul a cul) a 60 deg +/- 3 ; ecart nord/sud 3,6 deg ; dispersion interne <= 1 deg. Les voitures sont paralleles a leurs lignes [OEIL] ; les 6 voitures rangees sont a +/-60 deg dans le json [HYPOTHESE]. Correction de mon audit v4 : mon ACP sur silhouettes (45-50 vs 64 deg) etait biaisee par la parallaxe de hauteur (une toiture de 1,4 m est decalee de ~1,6 m sur le plan) ; la mesure sur lignes au sol est la bonne. Les voitures de v4 et v5 ont les memes caps json (+/-60) : le "desordre" de v4 venait surtout des chevauchements, plus des angles.
- **Degagements entre carrosseries** : entraxe des places 3,76 m (sud) et 3,44 m (nord), soit un pas perpendiculaire de 3,26 et 2,98 m ; voitures de ~1,75-1,85 m : jeu 1,2-1,5 m >= 0,5 m [MESURE sur les positions du json + largeur supposee]. Plus de voitures qui se touchent ; une place vide laissee entre blanche et SUV.
- **0,6 m aux bornes** : non mesurable independamment (parallaxe) ; a l'oeil les arrieres s'arretent au bord de l'ilot sans toucher les chargeurs, les cables joignent les chargeurs aux voitures. Je ne confirme pas le chiffre.
- **Allee de 6 m** : mesuree au sol (hors haie) : 4,4-4,7 m cote nord (entre haie et nez des voitures), ~3,7 m cote sud (nez -> bordure). Ce n'est pas 6 m, mais une voiture (orange, visible dans l'allee) passe et les epis a 60 deg se quittent en marche arriere : mineur.
- **Cable par voiture branchee** : 4 voitures en charge (blanche, break, citadine rouge, SUV) ; je vois un cable net aux 3 premieres ; celui du SUV bleu est peu lisible [OEIL] ; un long cable en boucle au sol derriere le break : mineur. La grise et la verte sont "garees", sans cable : coherent.
- **Humains** : 6 (technicien + 5), taches lisibles (branche, debranche, telephone, marche vers le SUV, marche en allee) : OK, plus que les 3 de v4.
- Mineurs : r1 allee < 6 m ; r2 cable du SUV peu lisible, cable au sol en boucle ; r3 orange en allee sans place visible (c'est voulu : "cherche une place") ; r4 voitures-boites retro, peu variees.

## Mineurs v4 corriges (verifies a l'oeil)
- Station-service : toit plat d'auvent present (dalle blanche au-dessus des ilots, 6 pompes encore toutes visibles) ; rayons sobres (tons bleu-gris / rouge sombre par famille, plus d'arc-en-ciel) ; compresseur et lampadaire ecartes de la voiture orange (ils sont maintenant cote boutique, hors voie) ; totem a 3 afficheurs sans chiffres. Mineurs restants : s1 le toit cache en partie la voiture rouge a la pompe ; s2 totem et auvent restent tres generiques.
- Port de plaisance : coques mieux centrees entre doigts, il reste des defenses grises au contact ; capitainerie agrandie (comptoir, banc, carrelage) ; 5 bateaux, 2 voitures. Mineurs : p1 le yacht central touche encore une defense/ponton a tribord ; p2 eau uniforme.
- Chantier naval : poste a souder identifiable (chariot jaune, bouteilles rouge/bleue, cable) a la place du cube blanc ; pont roulant deplace cote pignon, hors de la coque (la poutre n'est plus devant la proue). Mineurs : c1 ouvriers petits a 1x ; c2 le gabarit du pont roulant au pignon est un peu masque par le portique.

## 4 lignes
1. station_recharge v5 : LIVRABLE : epis a 61 deg (nord) et 57 deg (sud) mesures sur les lignes au sol, en miroir cul a cul, jeux 1,2-1,5 m, 6 humains ; reserves : allee 4,4 m et non 6 m, cable du SUV peu lisible.
2. station_service v5 : LIVRABLE : toit d'auvent, rayons sobres, compresseur/lampadaire hors voie, totem a 3 afficheurs.
3. port_plaisance v5 : LIVRABLE : coques centrees, capitainerie agrandie ; une defense encore au contact.
4. chantier_naval v5 : LIVRABLE : poste a souder lisible, pont roulant hors coque.

Preuves : `reaudit_guichets_v5/` (4 JPEG gris, plan_redresse_recharge_v5.jpg).
