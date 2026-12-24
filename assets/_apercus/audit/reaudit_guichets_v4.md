# Re-audit independant des 4 interieurs guichets v4 (commit 95ff9be)

Images sur gris 226. [MESURE] = mon script ; [OEIL] = lecture visuelle. Rien corrige ni genere. Reference : retour de Rémy sur v3 ("bordel", trop de voitures, camions-citernes, tout contraint) -> simple, aere, realiste.

## Verdicts
| Image | Verdict | Critique | Majeur | Mineur |
|---|---|---|---|---|
| station_recharge_int_v4 | **A CORRIGER LEGEREMENT** | 0 | 2 | 3 |
| station_service_int_v4 | **LIVRABLE** | 0 | 0 | 4 |
| port_plaisance_int_v4 | **LIVRABLE** | 0 | 0 | 3 |
| chantier_naval_int_v4 | **LIVRABLE** | 0 | 0 | 3 |

Commun [MESURE] : pente 0,500 / -0,500 sur les 4 (bords alpha) ; humain de la recharge 50 px pour 28,65 px/m x 1,75 = 50 px ; aucun texte, logo ni nom de marque visible dans les 4 images ; aucune levitation vue (vehicules, ouvriers, bateaux poses sur sol, quai, ponton ou cale) ; planche avant/apres : les 4 "apres" tiennent dans le panneau du jeu, lisibles d'un coup d'oeil, bien plus que les "avant" (comptoirs).

## Station de recharge (le plus faible)
- Bon : parking dégagé, grande route d'acces avec fleches entree/sortie, 4 chargeurs fins blanc/rouge (type Tesla, sans marque) sur un ilot central, local technique discret, une manoeuvre possible partout (allee de 2-3 voitures de large).
- MAJEUR 1 : épis non alignés. Les voitures ont leurs feux arriere vers l'ilot (cul a cul : OK) mais les deux cotés ne sont pas symétriques : cote nord (rouge, creme, grise) ~45-50 deg a l'ilot, cote sud (blanche, bleue) ~64 deg ; la grise est ~15 deg hors de sa voisine. [MESURE] par ACP des taches de couleur, +/- 10 deg ; confirme a l'oeil. Resultat : ça ne se lit pas comme un epi regulier a 60 deg, ça se lit "desordonne", comme Rémy l'a dit.
- MAJEUR 2 : contacts. La voiture blanche mord sur l'angle de l'ilot ; la bleue touche le dernier chargeur ; la grise et la creme se chevauchent presque (quelques pixels d'ecart). Aucune place de manoeuvre pour reculer dans ces cases. [OEIL]
- Mineurs : (a) la citadine orange est garee hors case au bord de la route sans raison lisible ; (b) 3 humains seulement (technicien, 1 qui branche, 1 qui marche), un seul cable visible sur la blanche ; (c) modeles de voitures tres "boîtes" retro, peu varies.

## Station-service
- Conforme au retour : 6 pompes (2 ilots de 3), 2 voitures (une au plein, une qui arrive), boutique en coupe avec rayons, caisse et 3 personnes, un compresseur d'air, plus de camion-citerne ni de lave-auto. Lisible en 3 s, large voie de circulation, aucune case de vehicule contrainte.
- Mineurs : (a) l'auvent est un portique de poutres SANS toit (on dirait une porte geante), une vraie station a une dalle plate au-dessus des pompes ; (b) les rayons sont d'un arc-en-ciel de produits tres sature (Rémy a deja reproche l'effet "arc-en-ciel") ; (c) le candélabre et le compresseur bleu sont juste a cote de la voiture orange qui arrive ; (d) totem jaune/bleu vide, sans marque (bien) mais tres generique.

## Port de plaisance
- 5 bateaux largement espaces (2 voiliers, 2 yachts a quai, 1 voilier en sangles sous le pont roulant), ponton principal et doigts, passerelle, capitainerie en coupe (comptoir, banc), parking de 4 places avec 2 voitures et route d'acces. Plus de hangar ni de ravitaillement. 6 humains avec taches. Aere et lisible.
- Mineurs : (a) les coques du yacht central et du yacht est chevauchent legerement le doigt de ponton voisin ; (b) la capitainerie est petite par rapport au travelift ; (c) eau uniforme et sans reflets marques (propre mais pas Anno).

## Chantier naval
- Hall agrandi, coque rouge sur tins avec echafaudage et soudeur, pont roulant jaune, cale + voilier sur chariot, quai + bateau a l'eau, portacabin, barriere levante, 1 chariot elevateur, 6-7 ouvriers avec taches. Plus de conteneurs. Cour dégagee, route d'acces.
- Mineurs : (a) cube blanc generique dans le hall ; (b) la poutre du pont roulant jaune passe devant la coque et complique la lecture de l'avant du bateau ; (c) ouvriers petits dans la cour (a 1x), lisibles seulement en zoom.

## 4 lignes
1. station_recharge v4 : A CORRIGER LEGEREMENT : bien plus aeree (route, ilot de 4 chargeurs blanc/rouge, pas de marque), mais epis non alignes (nord ~45-50 deg, sud ~64 deg, +/-10) et voitures qui mordent l'ilot / se touchent ; 3 humains.
2. station_service v4 : LIVRABLE : 6 pompes, 2 voitures, boutique, pas de camion ; mineurs : auvent sans toit, rayons arc-en-ciel.
3. port_plaisance v4 : LIVRABLE : 5 bateaux espaces, ponton, parking de 4 places ; mineur : 2 coques frolent un doigt de ponton.
4. chantier_naval v4 : LIVRABLE : hall + cour dégagés, coque en construction lisible, 1 chariot ; mineurs : cube generique, poutre devant la coque.

Preuves : `reaudit_guichets_v4/` (4 JPEG gris, z_recharge_epis.jpg, planche_avant_apres.jpg).
