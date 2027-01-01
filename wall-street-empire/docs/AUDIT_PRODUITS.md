# Audit des images de produits et de biens

Généré par `tools/audit_produits.js` (inventaire automatique du jeu construit) ; la colonne fidélité est un jugement à l'œil sur les planches de contact (`tools/audit_produits_verdicts.json`).

- Produits finis : 94, dont 85 avec photo HD (assets/guide_hd), 10 avec visuel de lancement 16:9 (assets/products_hd).
- Biens et matières : 95, dont 85 avec photo HD.
- Sans photo HD propre (19, dont `porkmeat` dépanné par une photo voisine) : repli vectoriel explicite : `eggs`, `chicken`, `porkmeat`, `lambmeat`, `sausage`, `tablewine`, `grandcru`, `tableoil`, `biofuel`, `grapes`, `corn`, `rapeseed`, `egg`, `wine`, `cookoil`, `biodiesel`, `basic`, `std`, `lux`. Commande Cowork en fin de tools/factory_ai/RETOURS.md.
- Photo présente mais à refaire (14, mauvaise ou moyenne) : `tv`, `obesity`, `spirits`, `antibio`, `hygiene`, `jacket`, `ebike`, `lube`, `petfood`, `chrome`, `rubber`, `ingot`, `screen`, `silicon`.
- Gamme resserrée (passe 75) : les chips de maïs (`cornchips`) sont retirées du jeu (l'huile de table reste le dérivé du maïs et du colza) ; la seule viande ovine vendue est l'agneau (`lambmeat`, « Agneau »). Propositions de réduction : `docs/GAMME_PRODUITS.md`.
- Corrigé par le code (passe 59) : whisky (photo à pseudo-texte remplacée par la carafe sans texte), pull/bœuf/lait (photos existantes fidèles réaffectées), carcasses et laine (animal HD sur fond studio), 10 nouveaux dessins de repli (œufs, poulet, porc, agneau, saucisson, pull, vin de table, grand cru, chips ; raisin, œufs en vrac, carcasses, laine, vin côté biens), et la photo HD des biens désormais affichée dans les rayons, fournisseurs, emplacements et bulles de la halle (avant : toujours le dessin vectoriel).

Où l'image s'affiche : produits = `productSVG` (catalogue, fiche produit, paliers, rayons de magasin, Guide, vignettes de l'usine, cinéma de lancement en repli du hero) ; biens = `gThumb` (Guide) et `compIcon`/`drawProd` (rayons, fournisseurs, emplacements d'usine, bulles d'intrants) qui prennent la photo HD si elle existe, sinon le dessin vectoriel. Les palettes et caisses de la halle restent des formes (carton/caisse/sac) colorées : pas de photo collée sur un volume 3D.

| produit | famille | image | fidélité | action |
|---|---|---|---|---|
| `utensils` Ustensiles de cuisine | Maison et meubles | `assets/produits_flux/utensils.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `bread` Pain | Alimentation | `assets/guide_hd/bread.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/bread.jpg` 1280×720 | fidèle | — |
| `biscuits` Biscuits | Alimentation | `assets/produits_flux/biscuits.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `candy` Bonbons | Alimentation | `assets/guide_hd/candy.jpg` 512×512 | fidèle | — |
| `tshirt` T-shirts | Mode | `assets/guide_hd/tshirt.jpg` 512×512 | fidèle | — |
| `jeans` Jeans | Mode | `assets/guide_hd/jeans.jpg` 512×512 | fidèle | — |
| `sneakers` Baskets | Mode | `assets/guide_hd/sneakers.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/sneakers.jpg` 1280×720 | fidèle | — |
| `tyres` Pneus automobiles | Auto et outils | `assets/guide_hd/tyres.jpg` 512×512 | fidèle | — |
| `mattress` Matelas | Maison et meubles | `assets/produits_flux/mattress.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `toys` Jouets en plastique | Jouets et sport | `assets/guide_hd/toys.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/toys.jpg` 1280×720 | fidèle | — |
| `woodtoys` Jouets en bois | Jouets et sport | `assets/guide_hd/woodtoys.jpg` 512×512 | fidèle | — |
| `chair` Chaise | Maison et meubles | `assets/guide_hd/chair.jpg` 512×512 | fidèle | — |
| `bed` Lit | Maison et meubles | `assets/guide_hd/bed.jpg` 512×512 | fidèle | — |
| `house_wood` Maison à ossature bois | Immobilier | `assets/produits_flux/house_wood.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `house_concrete` Maison en béton | Immobilier | `assets/produits_flux/house_concrete.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `bike` Vélo | Jouets et sport | `assets/guide_hd/bike.jpg` 512×512 | fidèle | — |
| `washer` Lave-linge | Électroménager | `assets/guide_hd/washer.jpg` 512×512 | fidèle | — |
| `tv` Téléviseur | Électronique | `assets/guide_hd/tv.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/tv.jpg` 1280×720 | moyen : téléviseur réaliste mais écran noir éteint, peu parlant | commande Cowork tv.jpg (écran allumé, image abstraite) |
| `phone` Smartphone | Électronique | `assets/produits_flux/phone.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `headache` Pilules contre le mal de tête | Santé et beauté | `assets/guide_hd/headache.jpg` 512×512 | fidèle | — |
| `cough` Sirop contre la toux | Santé et beauté | `assets/produits_flux/cough.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `obesity` Pilules contre l'obésité | Santé et beauté | `assets/produits_flux/obesity.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `watch` Montre de luxe | Mode | `assets/guide_hd/watch.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/watch.jpg` 1280×720 | fidèle | — |
| `soap` Savons et détergents | Santé et beauté | `assets/guide_hd/soap.jpg` 512×512 | fidèle | — |
| `glassware` Verrerie et bocaux | Maison et meubles | `assets/guide_hd/glassware.jpg` 512×512 | fidèle | — |
| `cream` Crèmes et soins | Santé et beauté | `assets/guide_hd/cream.jpg` 512×512 | fidèle | — |
| `blender` Petit électroménager | Électroménager | `assets/guide_hd/blender.jpg` 512×512 | fidèle | — |
| `fridge` Réfrigérateur | Électroménager | `assets/produits_flux/fridge.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `jewelry` Bijoux en or | Mode | `assets/guide_hd/jewelry.jpg` 512×512 | fidèle | — |
| `perfume` Parfum de luxe | Santé et beauté | `assets/guide_hd/perfume.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/perfume.jpg` 1280×720 | fidèle | — |
| `skincare` Soins de luxe | Santé et beauté | `assets/guide_hd/skincare.jpg` 512×512 | fidèle | — |
| `handbag` Sac de créateur | Mode | `assets/guide_hd/handbag.jpg` 512×512 | fidèle | — |
| `tablet` Tablette tactile | Électronique | `assets/guide_hd/tablet.jpg` 512×512 | fidèle | — |
| `laptop` Ordinateur portable | Électronique | `assets/guide_hd/laptop.jpg` 512×512 · hero `wall-street-empire/assets/products_hd/laptop.jpg` 1280×720 | fidèle | — |
| `console` Console de jeux | Électronique | `assets/produits_flux/console.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `yogurt` Yaourts | Alimentation | `assets/guide_hd/yogurt.jpg` 512×512 | fidèle | — |
| `cheese` Fromages | Alimentation | `assets/guide_hd/cheese.jpg` 512×512 | fidèle | — |
| `pasta` Pâtes alimentaires | Alimentation | `assets/guide_hd/pasta.jpg` 512×512 | fidèle | — |
| `chocolate` Chocolat | Alimentation | `assets/produits_flux/chocolate.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `readymeal` Plats cuisinés | Alimentation | `assets/guide_hd/readymeal.jpg` 512×512 | fidèle | — |
| `soda` Sodas | Boissons | `assets/produits_flux/soda.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `beer` Bière | Boissons | `assets/guide_hd/beer.jpg` 512×512 | fidèle | — |
| `spirits` Spiritueux | Boissons | `assets/produits_flux/spirits.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `whisky` Whisky de luxe | Boissons | `assets/produits_flux/whisky.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `vitamins` Compléments alimentaires | Santé et beauté | `assets/guide_hd/vitamins.jpg` 512×512 | fidèle | — |
| `antibio` Antibiotiques | Santé et beauté | `assets/produits_flux/antibio.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `shampoo` Shampooings | Santé et beauté | `assets/guide_hd/shampoo.jpg` 512×512 | fidèle | — |
| `toothpaste` Dentifrice | Santé et beauté | `assets/produits_flux/toothpaste.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `makeup` Maquillage | Santé et beauté | `assets/guide_hd/makeup.jpg` 512×512 | fidèle | — |
| `hygiene` Couches et hygiène | Santé et beauté | `assets/produits_flux/hygiene.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `jacket` Vestes | Mode | `assets/produits_flux/jacket.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `leathershoes` Chaussures en cuir | Mode | `assets/guide_hd/leathershoes.jpg` 512×512 | fidèle | — |
| `dress` Robes | Mode | `assets/guide_hd/dress.jpg` 512×512 | fidèle | — |
| `socks` Chaussettes et sous-vêtements | Mode | `assets/guide_hd/socks.jpg` 512×512 | fidèle | — |
| `bag` Sacs en cuir | Mode | `assets/guide_hd/bag.jpg` 512×512 | fidèle | — |
| `couture` Haute couture | Mode | `assets/guide_hd/couture.jpg` 512×512 | fidèle | — |
| `camera` Appareils photo | Électronique | `assets/produits_flux/camera.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `smartwatch` Montres connectées | Électronique | `assets/produits_flux/smartwatch.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `headphones` Casques audio | Électronique | `assets/guide_hd/headphones.jpg` 512×512 | fidèle | — |
| `microwave` Fours micro-ondes | Électroménager | `assets/produits_flux/microwave.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `vacuum` Aspirateurs | Électroménager | `assets/guide_hd/vacuum.jpg` 512×512 | fidèle | — |
| `lamp` Luminaires LED | Électronique | `assets/produits_flux/lamp.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `desktop` Ordinateurs de bureau | Électronique | `assets/guide_hd/desktop.jpg` 512×512 | fidèle | — |
| `solarpanel` Panneaux solaires | Électroménager | `assets/guide_hd/solarpanel.jpg` 512×512 | fidèle | — |
| `sofa` Canapés | Maison et meubles | `assets/guide_hd/sofa.jpg` 512×512 | fidèle | — |
| `table` Tables | Maison et meubles | `assets/guide_hd/table.jpg` 512×512 | fidèle | — |
| `wardrobe` Armoires | Maison et meubles | `assets/guide_hd/wardrobe.jpg` 512×512 | fidèle | — |
| `tableware` Vaisselle en céramique | Maison et meubles | `assets/guide_hd/tableware.jpg` 512×512 | fidèle | — |
| `books` Livres et cahiers | Maison et meubles | `assets/guide_hd/books.jpg` 512×512 | fidèle | — |
| `sportswear` Vêtements de sport | Jouets et sport | `assets/guide_hd/sportswear.jpg` 512×512 | fidèle | — |
| `tent` Tentes et camping | Jouets et sport | `assets/guide_hd/tent.jpg` 512×512 | fidèle | — |
| `ebike` Vélos électriques | Jouets et sport | `assets/guide_hd/ebike.jpg` 512×512 | moyen : vélo de ville, aucune batterie visible (se confond avec bike) | commande Cowork ebike.jpg |
| `dolls` Poupées et peluches | Jouets et sport | `assets/guide_hd/dolls.jpg` 512×512 | fidèle | — |
| `etoys` Jouets électroniques | Jouets et sport | `assets/guide_hd/etoys.jpg` 512×512 | fidèle | — |
| `car` Voitures | Auto et outils | `assets/produits_flux/car.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `car_alu` Voitures en aluminium | Auto et outils | `assets/produits_flux/car_alu.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `cookware` Casseroles et couverts inox | Maison et meubles | `assets/guide_hd/cookware.jpg` 512×512 | fidèle | — |
| `scooter` Scooters | Auto et outils | `assets/produits_flux/scooter.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `lube` Lubrifiants et carburants | Auto et outils | `assets/produits_flux/lube.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `handtools` Outillage à main | Auto et outils | `assets/guide_hd/handtools.jpg` 512×512 | fidèle | — |
| `powertools` Outillage électroportatif | Auto et outils | `assets/produits_flux/powertools.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `drinkmilk` Lait de consommation | Alimentation | `assets/guide_hd/milk.jpg` 512×512 (GUIDE_FILL) | approchant : pichet et verre de lait (photo du lait cru), pas la brique ou la bouteille du commerce | code : GUIDE_FILL drinkmilk ← milk.jpg ; commande Cowork drinkmilk.jpg |
| `eggs` Œufs | Alimentation | `assets/produits_flux/eggs.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `beefmeat` Viande de bœuf | Alimentation | `assets/guide_hd/meat.jpg` 512×512 (GUIDE_FILL) | fidèle : pièce de bœuf persillée sur planche (photo des viandes d'abattoir) | code : GUIDE_FILL beefmeat ← meat.jpg ; commande Cowork beefmeat.jpg (barquette de steaks) pour la distinguer |
| `chicken` Poulet | Alimentation | `assets/produits_flux/chicken.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `porkmeat` Viande de porc | Alimentation | `assets/produits_flux/porkmeat.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `lambmeat` Agneau | Alimentation | `assets/produits_flux/lambmeat.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `sausage` Saucisson et charcuterie | Alimentation | `assets/produits_flux/sausage.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `sweater` Pulls en laine | Mode | `assets/produits_flux/sweater.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `tablewine` Vin de table | Boissons | `assets/produits_flux/tablewine.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `grandcru` Vin de grande réserve | Boissons | `assets/produits_flux/grandcru.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `petfood` Aliments pour animaux | Alimentation | `assets/produits_flux/petfood.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `tableoil` Huile de table | Alimentation | `assets/produits_flux/tableoil.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `biofuel` Biocarburant en bidons | Auto et outils | `assets/produits_flux/biofuel.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `oil` Pétrole | raw | `assets/guide_hd/oil.jpg` 512×512 | fidèle | — |
| `iron` Minerai de fer | raw | `assets/guide_hd/iron.jpg` 512×512 | fidèle | — |
| `coal` Charbon | raw | `assets/guide_hd/coal.jpg` 512×512 | fidèle | — |
| `copper` Cuivre | raw | `assets/guide_hd/copper.jpg` 512×512 | fidèle | — |
| `gold` Or brut | raw | `assets/guide_hd/gold.jpg` 512×512 | fidèle | — |
| `wood` Bois | raw | `assets/guide_hd/wood.jpg` 512×512 | fidèle | — |
| `gravel` Gravier | raw | `assets/produits_flux/gravel.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `sand` Sable | raw | `assets/produits_flux/sand.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `limestone` Calcaire | raw | `assets/guide_hd/limestone.jpg` 512×512 | fidèle | — |
| `nickel` Nickel | raw | `assets/guide_hd/nickel.jpg` 512×512 | fidèle | — |
| `chrome` Chrome | raw | `assets/produits_flux/chrome.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `bauxite` Bauxite | raw | `assets/guide_hd/bauxite.jpg` 512×512 | fidèle | — |
| `lithium` Lithium | raw | `assets/guide_hd/lithium.jpg` 512×512 | fidèle | — |
| `silica` Silice pure | raw | `assets/guide_hd/silica.jpg` 512×512 | fidèle | — |
| `salt` Sel gemme | raw | `assets/guide_hd/salt.jpg` 512×512 | fidèle | — |
| `sulfur` Soufre | raw | `assets/guide_hd/sulfur.jpg` 512×512 | fidèle | — |
| `phosphate` Phosphate | raw | `assets/produits_flux/phosphate.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `gas` Gaz naturel | raw | `assets/guide_hd/gas.jpg` 512×512 | fidèle | — |
| `rare` Terres rares | raw | `assets/guide_hd/rare.jpg` 512×512 | fidèle | — |
| `zinc` Zinc | raw | `assets/guide_hd/zinc.jpg` 512×512 | fidèle | — |
| `clay` Argile et kaolin | raw | `assets/guide_hd/clay.jpg` 512×512 | fidèle | — |
| `potash` Potasse | raw | `assets/guide_hd/potash.jpg` 512×512 | fidèle | — |
| `graphite` Graphite | raw | `assets/guide_hd/graphite.jpg` 512×512 | fidèle | — |
| `wheat` Blé | raw | `assets/guide_hd/wheat.jpg` 512×512 | fidèle | — |
| `sugar` Canne à sucre | raw | `assets/produits_flux/sugar.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `cotton` Coton | raw | `assets/guide_hd/cotton.jpg` 512×512 | fidèle | — |
| `rubber` Caoutchouc naturel | raw | `assets/produits_flux/rubber.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `grapes` Raisin | raw | `assets/produits_flux/grapes.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `corn` Maïs | raw | `assets/produits_flux/corn.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `rapeseed` Colza (graines) | raw | `assets/produits_flux/rapeseed.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `milk` Lait cru | raw | `assets/guide_hd/milk.jpg` 512×512 | fidèle | — |
| `egg` Œufs en vrac | raw | `assets/produits_flux/egg.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `beef` Bœuf (carcasses) | raw | `assets/produits_flux/beef.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `pork` Porc (carcasses) | raw | `assets/produits_flux/pork.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `poultry` Volaille (carcasses) | raw | `assets/produits_flux/poultry.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `lamb` Agneau (carcasses) | raw | `assets/produits_flux/lamb.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `wool` Laine brute | raw | `assets/produits_flux/wool.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `leather` Cuir brut | raw | `assets/produits_flux/leather.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `flour` Farine | comp | `assets/guide_hd/flour.jpg` 512×512 | fidèle | — |
| `fabric` Tissu | comp | `assets/guide_hd/fabric.jpg` 512×512 | fidèle | — |
| `tire` Pneus | comp | `assets/guide_hd/tire.jpg` 512×512 | fidèle | — |
| `ingot` Lingots d'or | comp | `assets/produits_flux/ingot.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `steel` Acier | comp | `assets/guide_hd/steel.jpg` 512×512 | fidèle | — |
| `plank` Planches | comp | `assets/guide_hd/plank.jpg` 512×512 | fidèle | — |
| `stud` Montants d'ossature bois | comp | `assets/produits_flux/stud.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `osb` Panneaux OSB | comp | `assets/guide_hd/osb.jpg` 512×512 | fidèle | — |
| `cement` Ciment | comp | `assets/guide_hd/cement.jpg` 512×512 | fidèle | — |
| `concrete` Béton | comp | `assets/produits_flux/concrete.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `chem` Produits chimiques | comp | `assets/guide_hd/chem.jpg` 512×512 | fidèle | — |
| `api` Principes actifs | comp | `assets/guide_hd/api.jpg` 512×512 | fidèle | — |
| `plastic` Plastique | comp | `assets/guide_hd/plastic.jpg` 512×512 | fidèle | — |
| `wire` Câbles de cuivre | comp | `assets/guide_hd/wire.jpg` 512×512 | fidèle | — |
| `pack` Emballages | comp | `assets/guide_hd/pack.jpg` 512×512 | fidèle | — |
| `motor` Moteurs électriques | comp | `assets/produits_flux/motor.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `battery` Batteries | comp | `assets/produits_flux/battery.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `circuit` Cartes électroniques | comp | `assets/guide_hd/circuit.jpg` 512×512 | fidèle | — |
| `gcase` Boîtiers en or | comp | `assets/guide_hd/gcase.jpg` 512×512 | fidèle | — |
| `screen` Écrans | comp | `assets/produits_flux/screen.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `glass` Verre | comp | `assets/guide_hd/glass.jpg` 512×512 | fidèle | — |
| `silicon` Silicium | comp | `assets/guide_hd/silicon.jpg` 512×512 | moyen : disque blanc mat, une plaquette de silicium est gris miroir | commande Cowork silicon.jpg |
| `essence` Essences et arômes | comp | `assets/guide_hd/essence.jpg` 512×512 | fidèle | — |
| `rweld` Robot de soudure | comp | `assets/guide_hd/rweld.jpg` 512×512 | fidèle | — |
| `rpaint` Robot de peinture | comp | `assets/guide_hd/rpaint.jpg` 512×512 | fidèle | — |
| `rasm` Robot d'assemblage | comp | `assets/guide_hd/rasm.jpg` 512×512 | fidèle | — |
| `r6` Robot 6 axes | comp | `assets/guide_hd/r6.jpg` 512×512 | fidèle | — |
| `paper` Papier et carton | comp | `assets/guide_hd/paper.jpg` 512×512 | fidèle | — |
| `meat` Viandes (abattoir) | comp | `assets/guide_hd/meat.jpg` 512×512 | fidèle | — |
| `wine` Vin | comp | `assets/produits_flux/wine.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `ceramic` Céramique | comp | `assets/produits_flux/ceramic.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `hardware` Fermetures et quincaillerie | comp | `assets/produits_flux/hardware.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `case` Boîtiers et coques | comp | `assets/produits_flux/case.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `foam` Mousse et rembourrage | comp | `assets/produits_flux/foam.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `paint` Peintures et vernis | comp | `assets/produits_flux/paint.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `rubberp` Pièces en caoutchouc | comp | `assets/guide_hd/rubberp.jpg` 512×512 | fidèle | — |
| `tfabric` Textiles techniques | comp | `assets/guide_hd/tfabric.jpg` 512×512 | fidèle | — |
| `led` Éclairage LED | comp | `assets/produits_flux/led.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `engine` Moteurs thermiques | comp | `assets/guide_hd/engine.jpg` 512×512 | fidèle | — |
| `chassis` Châssis et carrosserie | comp | `assets/guide_hd/chassis.jpg` 512×512 | fidèle | — |
| `sensor` Capteurs et optiques | comp | `assets/guide_hd/sensor.jpg` 512×512 | fidèle | — |
| `pv` Cellules photovoltaïques | comp | `assets/produits_flux/pv.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `cpu` Processeurs | comp | `assets/produits_flux/cpu.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `dram` Mémoire DRAM | comp | `assets/produits_flux/dram.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `gpu` Cartes graphiques et accélérateurs IA | comp | `assets/produits_flux/gpu.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `stainless` Acier inoxydable | comp | `assets/guide_hd/stainless.jpg` 512×512 | fidèle | — |
| `galva` Acier galvanisé | comp | `assets/guide_hd/galva.jpg` 512×512 | fidèle | — |
| `brass` Laiton | comp | `assets/guide_hd/brass.jpg` 512×512 | fidèle | — |
| `alumina` Alumine | comp | `assets/guide_hd/alumina.jpg` 512×512 | fidèle | — |
| `aluminium` Aluminium | comp | `assets/guide_hd/aluminium.jpg` 512×512 | fidèle | — |
| `magnet` Aimants permanents | comp | `assets/produits_flux/magnet.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `fert` Engrais | comp | `assets/guide_hd/fert.jpg` 512×512 | fidèle | — |
| `brick` Briques | comp | `assets/guide_hd/brick.jpg` 512×512 | fidèle | — |
| `porcelain` Porcelaine | comp | `assets/guide_hd/porcelain.jpg` 512×512 | fidèle | — |
| `chassisal` Châssis en aluminium | comp | `assets/guide_hd/chassisal.jpg` 512×512 | fidèle | — |
| `cookoil` Huile de cuisine | comp | `assets/produits_flux/cookoil.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `biodiesel` Biodiesel | comp | `assets/produits_flux/biodiesel.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `basic` Biens de base | goods | `assets/produits_flux/basic.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `std` Biens manufacturés | goods | `assets/produits_flux/std.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |
| `lux` Produits de luxe | goods | `assets/produits_flux/lux.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |

## Fermes (captures `tools/capture_fermes.js`, 3 zooms)

| ferme | avant (sprite HD seul) | passe 59 (code, par-dessus le sprite) | reste à faire (Cowork n° 11) |
|---|---|---|---|
| `fwheat` blé | tapis doré plat qui évoque du chaume, meules et figurines au milieu, aucun mouvement | blé dense (≈1 200 tiges au zoom rapproché) aux épis dorés, vagues de vent qui traversent le champ avec reflets clairs (effet « Gladiator »), meules retirées du champ | `fwheat_sol.png` (zone cultivée nue, sans figurines) |
| `frapeseed` colza | jaune vif lisible mais figé | tapis de fleurs jaune vif sur tiges vertes, ondulation | `frapeseed_sol.png` |
| `fcorn` maïs | rangs verts courts, ressemble à une jeune culture | rangées de hautes tiges (27-34 px), feuilles en arc, panicules et épis jaunes, sillons, balancement | `fcorn_sol.png` |
| `fsugar` canne | aplat vert | rangées serrées de tiges hautes vert clair, feuilles en lanières, balancement | `fsugar_sol.png` |
| `fcotton` coton | bourres blanches lisibles | inchangé (déjà fidèle) | — |
| `frubber` hévéa | rangs d'arbres ronds, lisible | inchangé | — |
| `fvine` vigne | quelques rangs peints, chai dominant | rangs palissés (piquets, fil, ceps, haie de feuillage), grappes noires de juillet à octobre, feuillage roux en automne, maigre l'hiver (taillé) | `fvine_sol.png` |
| `fcattle` bovins | vaches peintes petites et figées | 6 vaches HD plus grandes qui se promènent dans le pré (allure variable, se retournent), ombre au sol | `fcattle_pre.png`, cycles de marche |
| `fsheep` moutons | troupeau peint figé | 10 moutons animés | `fsheep_pre.png`, cycles de marche |
| `fpig` porcs | porcs roses peints figés | 8 porcs animés | `fpig_pre.png`, cycles de marche |
| `fchicken` poules | poules peintes minuscules | 14 poules animées qui picorent (sautillent) | `fchicken_pre.png`, cycles de marche |
| `algae` Biomasse d'algues | raw | `assets/produits_flux/algae.webp` 512×512 (FLUX.2 klein, lot 14) | fidèle | — |

Sous le zoom 0,4 le sprite seul est affiché (aucun coût). Effectifs proportionnels à la surface (consignes fermes). Tout est visuel et déterministe (rien en sauvegarde). Défaut honnête : les bêtes peintes du sprite restent visibles sous les bêtes animées (deux échelles) tant que les prés vides ne sont pas livrés ; à la vue normale (zlv[1]) les champs restent petits et le vent se voit peu, l'effet est net à partir du zoom rapproché.
