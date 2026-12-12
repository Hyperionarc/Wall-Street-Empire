#!/usr/bin/env python3
"""Construit manifest_cloud.json : sprites produits par le PRODUCTEUR CLOUD dans assets/factory_hd_cloud/ et assets/phase2_hd_cloud/
(mêmes noms de fichiers que le jeu, canevas et ancre du sprite d'origine via `ref`). Ne pas écraser les sprites du Mac.
Les prompts passent par regles_prompt.prompt (REGLES_PROMPT.md). Lots : p1 (priorité 1 de AUDIT_ASSETS.md), p2a (gisements), ..."""
import json, os
from regles_prompt import prompt

ICI = os.path.dirname(os.path.abspath(__file__))
M = []


def p2(nom, sujet, genre, lot, ref=None, cand=3, **kw):
    """Sprite de phase2 (assets/phase2_hd/<ref>.png donne canevas et ancre)."""
    M.append({'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet, genre), 'genre': genre, 'candidats': cand,
              'ref': f'assets/phase2_hd/{ref or nom}.png', 'sortie': 'phase2_hd_cloud', 'largeur': 408, 'contenu_px': 400, 'echelle_px_par_m': 64.0, **kw})


def f1(nom, sujet, genre, lot, ref=None, cand=3, largeur=256, **kw):
    """Sprite de factory_hd (assets/factory_hd/<ref>.png donne canevas et ancre, sinon largeur libre)."""
    e = {'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet, genre), 'genre': genre, 'candidats': cand,
         'sortie': 'factory_hd_cloud', 'largeur': largeur, 'contenu_px': largeur - 8, 'echelle_px_par_m': 64.0, **kw}
    if ref:
        e['ref'] = f'assets/factory_hd/{ref}.png'
    M.append(e)


# ---------------------------------------------------------------- p1 : puits de pétrole et de gaz, gisements d'hydrocarbures
p2('puits_petrole', 'oil well drilling derrick: a tall red and white steel lattice derrick tower with a drilling platform, a rotary table, a travelling block with cables, stacks of drill pipes lying beside it, mud tanks and a mud pump, a small control cabin, thick pipes with valves, dark oil-stained soil with a few black puddles', 'terrain', 'p1')
p2('puits_petrole_pompe', 'oil pumpjack well: a large blue and orange steel pumpjack with a rocking horse head beam and counterweights on a concrete base, a wellhead with pipes and valves, two white storage tanks with a ladder, a small pump house, dark oil-stained soil with black puddles', 'terrain', 'p1', ref='puits_petrole')
p2('puits_gaz', 'natural gas wellhead site: a heavy steel christmas tree wellhead with blue valves and gauges, a pipeline manifold with silver pipes, two horizontal white pressure vessels on supports, a tall thin flare stack with a small flame, a small control cabin, dry sandy soil', 'terrain', 'p1')
p2('gisement_petrole', 'oil field ground: dark oil-soaked soil with several glossy black oil pools and puddles, a small black oil seep bubbling, two tiny working pumpjacks in the background, patches of dry cracked earth, a short pipeline with valves', 'terrain', 'p1')
p2('gisement_gaz', 'natural gas field ground: dry cracked pale earth and rock, three small steel wellheads with pipes and valves, a short silver pipeline, a small yellow warning marker, a faint shimmering heat haze above one vent and a small flare flame', 'terrain', 'p1')

# ---------------------------------------------------------------- p2a : gisements (affleurements, veines, tas)
G = {
 'argile': 'clay deposit: wet orange-brown clay banks with smooth cut faces and a small shallow excavated pit, a heap of lumpy raw clay',
 'bauxite': 'bauxite deposit: crumbly red-brown and pinkish bauxite rock outcrops and piles of rounded red stones in rust coloured earth',
 'charbon': 'coal deposit: a black coal seam outcrop with shiny layered black coal blocks and a heap of coal lumps in dark brown earth',
 'cuivre': 'copper ore deposit: grey rock outcrop with bright green and turquoise malachite veins and orange-brown copper stains, chunks of copper ore on the ground',
 'fer': 'iron ore deposit: a banded rust-red and dark grey iron ore outcrop with heaps of rusty red ore lumps',
 'graphite': 'graphite deposit: dark grey metallic flaky graphite rock outcrop with silvery shiny layers and loose dark grey chunks',
 'lithium': 'lithium brine flats: shallow evaporation pools with turquoise and milky blue brine separated by low pale earth dikes and a white salt crust',
 'nickel_chrome': 'nickel and chromium deposit: greenish-grey serpentine rock outcrop with dark metallic chromite veins and green nickel-stained stones',
 'or': 'gold deposit: a grey quartz rock outcrop with thick white quartz veins carrying bright glittering yellow gold flecks and a few small gold nuggets',
 'phosphate': 'phosphate deposit: layered beige and brown phosphate rock banks with pale grey pebble beds and loose rounded phosphate nodules',
 'potasse': 'potash deposit: pink and orange crystalline potash salt rock outcrop with translucent crystals and loose pinkish chunks',
 'sel': 'rock salt deposit: white and pale pink salt crystal formations and cut salt blocks with sparkling cubic crystals',
 'silice': 'silica sand deposit: pale cream and white silica sand dunes with a quartz rock outcrop and a heap of fine white sand',
 'zinc': 'zinc ore deposit: dark blue-grey rock outcrop with shiny dark brown sphalerite crystals and pale grey zinc stained stones',
}
for k, v in G.items():
    p2('gisement_' + k, v, 'terrain', 'p2a', cand=2)

# ---------------------------------------------------------------- p2b : mines
MINES = {
 'bauxite': 'bauxite open-pit mine: a stepped terraced pit with deep red-brown walls, a yellow articulated haul truck on a ramp, a short conveyor carrying red ore to a crusher, a heap of red-brown bauxite, a small office cabin',
 'charbon': 'underground coal mine: a tall steel headframe winding tower with a big winding wheel and a brick engine house, a conveyor carrying black coal to a large coal heap, small rail wagons full of coal on a short track, a coal loading hopper',
 'cuivre': 'copper open-pit mine: a stepped terraced pit with grey-green walls streaked with green and orange copper stains, a yellow excavator loading a big haul truck, a conveyor to a crusher, a heap of dark copper ore, a small office cabin',
 'cuivre_niveau3': 'large modern copper mine and concentrator: a huge deep terraced open pit with green-stained walls, several big yellow haul trucks, a large crusher building with long inclined conveyors, flotation tanks and a processing plant with a tall stack, a stockpile of copper concentrate under a roof',
 'fer': 'iron ore open-pit mine: a stepped terraced pit with rust-red banded walls, big yellow haul trucks, a conveyor to a loading silo, ore wagons on a rail track, a large heap of red iron ore',
 'graphite': 'graphite mine: a timber and steel headframe over a shaft, a conveyor carrying dark grey flaky ore to a processing shed, a heap of dark grey graphite ore, ore bins, a small ore cart on rails',
 'lithium': 'lithium brine extraction: a row of large rectangular evaporation basins filled with turquoise and milky blue brine with white salt crust edges, pumps with silver pipes between the basins, a small processing building with white storage tanks',
 'nickel_chrome': 'nickel and chromium mine: stepped open-cut terraces in greenish-grey rock, a yellow excavator and an ore truck, a small processing plant with a tall chimney and green-stained ore heaps, conveyors',
 'or': 'gold mine: a timber-framed tunnel entrance in a rocky hillside with rails and a loaded ore cart, a wooden headframe with a winch, a stamp mill building, a sluice box with water, a small heap of gold-bearing quartz rock',
 'phosphate': 'phosphate strip mine: a wide beige and brown open excavation, a large bucket-wheel excavator and a conveyor carrying beige ore to a washing plant, a heap of pale phosphate rock, a yellow haul truck',
 'potasse': 'potash mine: a concrete and steel shaft headframe tower, a conveyor carrying pink-orange potash to a large pink salt heap, a storage shed, a truck being loaded',
 'sel': 'salt mine: a steel shaft headframe with a winding wheel, a conveyor carrying white salt crystals to a large white salt heap, cut salt blocks stacked on pallets, a small ore cart on rails',
 'zinc': 'zinc mine: a steel headframe tower over a shaft, a conveyor carrying grey-blue ore to ore bins, a heap of grey-blue zinc ore, a processing shed with a tall chimney and a yellow ore truck',
}
for k, v in MINES.items():
    p2('mine_' + k, v, 'terrain', 'p2b')

# ---------------------------------------------------------------- p2c : carrieres, camps, bacs de matieres
p2('carriere', 'stone quarry: a deep stepped limestone pit with pale grey cut rock walls and benches, a yellow excavator loading a yellow dump truck, a conveyor with a crusher, a heap of crushed grey gravel, a small office cabin', 'terrain', 'p2c')
p2('carriere_argile', 'clay pit: a shallow stepped orange-brown clay pit with smooth cut walls, a yellow excavator and a yellow dump truck, a small muddy pool, heaps of raw clay, a small office cabin', 'terrain', 'p2c')
p2('carriere_silice', 'silica sand quarry: a pale cream-white sand pit with terraced sandy walls, a yellow excavator, a conveyor carrying white sand to a washing plant with tanks, a big heap of fine white sand, a dump truck', 'terrain', 'p2c')
p2('concasseur_recyclage', 'rubble recycling crushing plant: a feed hopper, a jaw crusher on a steel frame, an inclined conveyor to two piles of grey gravel and beige sand, a heap of broken concrete with rebar, a yellow wheel loader, a small control cabin', 'terrain', 'p2c')
p2('camp_bucherons', 'lumberjack camp: two rustic log cabins with shingle roofs, big stacks of fresh round logs, a small open sawing shed with a chainsaw bench, a forest green tent, a wood splitting block with an axe, a campfire pit, a pickup truck loaded with logs', 'terrain', 'p2c')
BACS = {
 'argile': 'wet orange-brown raw clay lumps', 'bauxite': 'red-brown bauxite stones', 'chrome': 'shiny dark grey chromite ore chunks with metallic glints',
 'graphite': 'dark grey shiny flaky graphite chunks', 'lithium': 'pale grey and pinkish lithium ore chunks with crystalline faces', 'nickel': 'green-grey nickel ore lumps with green stains',
 'phosphate': 'beige and brown phosphate pebbles', 'potasse': 'pink and orange potash crystals', 'sel': 'coarse white salt crystals', 'silice': 'fine pale yellow silica sand',
 'soufre': 'bright yellow sulphur lumps', 'terres_rares': 'dark brown and grey rare earth ore chunks with a faint purple sheen', 'zinc': 'grey-blue zinc ore chunks',
}
for k, v in BACS.items():
    p2('bac_' + k, 'square steel box container with four straight vertical riveted steel walls on a black base frame, not a bucket and not a barrel, filled to the brim with ' + v + ', a few pieces spilled at the foot', 'objet', 'p2c', cand=2)

# ---------------------------------------------------------------- p3a : energie, usines, data centers
p2('centrale_solaire', 'solar power plant: several long rows of blue photovoltaic panels on steel frames with walkways between them, a small white inverter building with a transformer, a fence, cables on posts, green grass between the rows', 'terrain', 'p3a')
p2('eolienne', 'single large white three-blade wind turbine on a tall tubular tower with a nacelle, a concrete foundation with a small grey transformer cabin and a service door, green grass tile', 'terrain', 'p3a')
p2('pylone_electrique', 'high voltage electricity pylon: a tall grey steel lattice tower with three cross arms, insulator strings and sagging power lines going away on both sides, a small fenced substation yard at the foot with a transformer, green grass tile', 'terrain', 'p3a')
p2('centrale_charbon', 'coal-fired power station: a huge boiler house with a tall concrete chimney, two big hyperbolic cooling towers with steam, a coal conveyor from a black coal stockyard, a switchyard with transformers and pylons', 'terrain', 'p3a')
p2('centrale_nucleaire', 'nuclear power plant: two white containment domes, a turbine hall, two hyperbolic cooling towers with white steam, a blue-grey administration building, a switchyard with transformers, a fenced perimeter', 'terrain', 'p3a')
p2('usine_petite_f1', 'small factory: a brick workshop with a sawtooth roof, a short chimney, a loading door with a pallet and a small delivery van, a small silo, a few pipes and a stack of crates', 'terrain', 'p3a')
p2('usine_moyenne_f2', 'medium factory: a long grey steel production hall with a pitched roof and skylights, a brick administration annex, a chimney, two storage silos, a loading dock with two trucks, pipe racks', 'terrain', 'p3a')
p2('usine_grande_f3', 'large factory complex: three connected production halls with sawtooth roofs, a tall chimney, a cooling tower, several storage tanks and silos, loading docks with trucks, a pipe bridge, a small office building', 'terrain', 'p3a')
p2('usine_f4_mega', 'giant industrial megafactory: a huge production complex with several long halls, a tall glass and steel headquarters tower, tall chimneys, cooling towers, tank farm, rail siding with wagons, a large logistic yard with many trucks and a helipad', 'terrain', 'p3a')
p2('fonderie', 'steel foundry: a dark industrial hall with a tall furnace building, glowing orange molten metal ladle crane, two tall chimneys with smoke, stacks of steel ingots and scrap piles, a gantry crane', 'terrain', 'p3a')
p2('entrepot', 'warehouse: a large grey and blue logistics warehouse with a flat roof and skylights, a row of loading dock doors with trucks backed against them, wooden pallets with boxes, a small office annex', 'terrain', 'p3a')
p2('data_center', 'data center: a windowless modern light grey building with dark horizontal bands, rooftop cooling units and chillers in rows, backup diesel generators and a transformer yard, a small entrance with a glass lobby', 'terrain', 'p3a')
p2('data_center_campus', 'hyperscale data center campus: three long parallel technical halls with flat light grey roofs covered in aligned cooling units, windowless facades with dark bands, a blue glass administration building, backup generators, a substation, a few trucks', 'terrain', 'p3a')
p2('centre_rd', 'research and development center: a modern glass and white concrete laboratory building with a curved roof, a lab wing with rooftop ventilation, a prototype workshop with a roller door, a round glass atrium, a small test track with a car, green lawns', 'terrain', 'p3a')

# ---------------------------------------------------------------- p3b : ports, chantiers, services
p2('terminal_portuaire', 'container port terminal: a quay with two big blue ship-to-shore container gantry cranes, stacks of colourful containers, straddle carriers, trucks, a small control tower and an office, asphalt yard', 'terrain', 'p3b')
p2('grue_portique', 'container gantry crane: a huge blue and white steel quay crane with a long boom, a spreader lifting a container, on rails at the water edge of a concrete quay with bollards', 'terrain', 'p3b')
p2('chantier_petit', 'small boat yard: a slipway with a small boat hull on cradles, a work shed, a mobile crane, wooden boat parts and tools, a few workers in hard hats', 'terrain', 'p3b')
p2('chantier_moyen', 'medium shipyard: a covered ship hall with a ship hull under construction, a slipway into the water, a tower crane, steel plate stacks, workers in hard hats, a small office', 'terrain', 'p3b')
p2('chantier_bloc', 'shipyard block assembly area: large painted steel ship hull blocks on supports, a gantry crane, welding stations with sparks, stacks of steel plates, workers in hard hats', 'terrain', 'p3b')
p2('chantier_naval', 'large shipyard: a giant dry dock with a half built ship hull, two huge gantry cranes, steel plate storage, a paint hall, workers and a few trucks', 'terrain', 'p3b')
p2('chantier_ponton', 'shipyard pontoon: a floating concrete and steel pontoon with a boat moored, a mobile crane, bollards and cables, small workers cabins, water around', 'terrain', 'p3b')
p2('chantier_portique', 'shipyard travelling portal crane: a huge yellow steel portal gantry on rails over a ship hull block on the quay, welders and workers, stacks of steel beams', 'terrain', 'p3b')
p2('chantier_stock', 'shipyard material storage yard: stacks of steel plates and beams, pipes, big paint drums on pallets, a yellow forklift and a small crane, a warehouse shed', 'terrain', 'p3b')
p2('chantier_travelift', 'boat travel lift: a big blue mobile boat hoist straddling a white yacht lifted out of the water in slings, a quay with boat stands and a small workshop', 'terrain', 'p3b')
p2('navire_cargo', 'bulk cargo ship: a medium bulk carrier with a white superstructure at the stern, a blue hull with a red waterline, four open cargo hatches with deck cranes, moored at a concrete quay', 'terrain', 'p3b')
p2('port_porte_conteneurs', 'container ship: a large container vessel loaded with stacked colourful containers, a white bridge superstructure, moored at a quay beside a gantry crane', 'terrain', 'p3b')
p2('station_tv', 'television station: a modern white broadcast studio building with a big satellite dish and a tall red and white lattice antenna mast, a van with a mast, a small glass lobby', 'terrain', 'p3b')
p2('agence_immo', 'real estate agency: a modern two-storey white and glass office building with a canopy, large glass shopfront with window listings, small trees in planters, a parked car', 'terrain', 'p3b')
p2('banque', 'bank headquarters: a classical stone building with tall columns, wide stone steps, a dome and a vault tower, a small plaza with a fountain and a parked armoured van', 'terrain', 'p3b')
p2('yacht_club', 'yacht club: a white seaside clubhouse with a terrace and blue awnings, a wooden pier with several moored sailing boats and a motor yacht, flag poles without flags, a small marina', 'terrain', 'p3b')
p2('stade_sport', 'sports stadium: an oval stadium with tiered grandstands and a partial roof, a green football pitch with white lines, floodlight towers, ticket gates and a small parking area', 'terrain', 'p3b')

# ---------------------------------------------------------------- p3c : fermes
p2('fcattle', 'cattle farm plot: a green pasture with about eight black and white dairy cows grazing, a red barn, a water trough, a wooden fence, a hay feeder and a small milking shed', 'terrain', 'p3c')
p2('fchicken', 'chicken farm plot: a long white poultry house with a corrugated roof, a fenced yard with many white and brown hens, two feed silos, wooden egg crates by the door', 'terrain', 'p3c')
p2('fpig', 'pig farm plot: a brick pig house with a metal roof, muddy pens with pink pigs and long feeding troughs, a feed silo, a wooden fence', 'terrain', 'p3c')
p2('fsheep', 'sheep farm plot: a green hillside pasture with about ten woolly white sheep, a small stone sheepfold with a corrugated roof, round hay bales, a wooden fence, a shepherd hut', 'terrain', 'p3c')
p2('tracteur', 'farm tractor: a big green modern tractor with large rear wheels and a cab, hitched to a trailer loaded with hay bales, parked on a dirt and grass tile', 'terrain', 'p3c', cand=2)
p2('hangar_ferme', 'farm hangar: a large red wooden barn with a grey metal gabled roof, big open doors showing hay bales and a tractor, a tall galvanised grain silo beside it', 'terrain', 'p3c', cand=2)

# ---------------------------------------------------------------- p4a : machines d'usine (objets isolés, canevas des sprites du Mac)
def m(nom, sujet, lot='p4a', cand=3, genre='objet', **kw):
    f1(nom, sujet, genre, lot, ref=nom, cand=cand, **kw)

m('presse', 'blue four-column industrial hydraulic press with a heavy upper platen, steel columns with chrome rods, yellow and black hazard stripes on the base, hydraulic cylinder and hoses, a control panel with a screen')
m('malaxeur_industriel', 'industrial mixer: a large horizontal stainless steel mixing drum with a hatch and a feed hopper, a heavy electric motor with a belt guard, a steel frame, discharge chute and a control cabinet')
m('cuve_inox', 'two big stainless steel cylindrical process tanks with conical bottoms, ladders, a walkway, silver pipes with valves, a pump and a control box, polished brushed steel')
m('reacteur_chimique', 'vertical chemical reactor vessels: two tall steel vessels with a ladder and a walkway platform, insulated pipes in silver and blue, valves, a pressure gauge, a stirring motor on top')
m('four_industriel', 'industrial heat treatment furnace: a heavy steel box furnace with a thick door and glowing orange viewing window, a short chimney, a control cabinet, gas pipes with valves, a loading trolley')
m('four_rotatif_ciment', 'cement rotary kiln: a long thick slightly inclined steel kiln drum with riding rings on concrete support piers, a burner hood at the lower end, a preheater tower with cyclones, a dust filter')
m('ligne_conditionnement', 'industrial packaging line: a product feeding belt conveyor, a hopper, a white and grey filling and sealing machine with a glass guard, a conveyor carrying finished cardboard boxes, a signal tower light')
m('machine_assemblage', 'white and grey industrial assembly machine: a rectangular enclosure with a glass window showing robotic parts, a touchscreen control panel, a signal tower light with green amber and red lamps, a conveyor entry and exit')
m('machine_decoupe_laser', 'industrial laser cutting machine: a large white and grey enclosed gantry machine with a sheet metal table, a laser head, a glass viewing window, an extraction duct, a control console with a screen')
m('bobineuse_filature', 'industrial yarn spinning and winding machine: a long machine with a row of bobbins and yarn cones with colourful thread, guide rollers, a motor housing, a control panel')
m('scie_industrielle', 'industrial sawmill line: a log feed table carrying tree trunks into a big band saw with a steel frame, a roller conveyor carrying sawn planks, a sawdust extraction duct, an operator cabin')
m('robot_6_axes', 'six-axis industrial robot arm, orange with turquoise joints, on a round steel base plate, a gripper, cables along the arm, a safety fence post nearby')
m('machine_a_coudre_industrielle', 'industrial sewing machine on a sturdy grey work table with a foot pedal, a spool of thread, fabric under the needle, a lamp arm')
m('machine_a_coudre_cuir', 'heavy industrial leather sewing machine on a sturdy table, brown leather pieces under the needle, spools of thread, a work lamp')
m('table_de_coupe_tissu', 'long cutting table covered with several layers of colourful fabric, a hand fabric cutting machine, rulers and scissors, a roll of fabric at one end')
m('raffinerie_unite_distillation', 'oil refinery distillation unit: one very tall steel distillation column with ladders and platforms, a smaller column, silver pipe racks with orange valves, a heat exchanger and a small control building')
m('reservoir_stockage_petrole', 'oil storage tank farm: three large white cylindrical storage tanks with floating roofs and spiral staircases, a low containment wall, silver pipes with red valves, a pump house')
m('torchere_raffinerie', 'tall flare stack of a refinery: a tall slim steel stack with a lit orange flame and black smoke, guy wires, a ladder, a knock-out drum and pipes at the base', largeur=128)
m('raffinerie_petrole', 'oil refinery complex: a tall steel distillation column with ladders, several smaller columns, a cluster of white spherical and cylindrical storage tanks, silver pipes with orange valves, a flare stack with a small flame, a pipe rack, a small control building, a tanker truck at a loading gantry')

# ---------------------------------------------------------------- p4b : interieur d'usine, marchandises sur palettes, accessoires
m('quai_chargement', 'factory loading dock: a grey sectional door half open, a black dock shelter, a steel dock leveller ramp, yellow bollards, a rubber bumper, a wall light', lot='p4b', cand=2)
m('rack_stockage', 'industrial pallet rack: blue steel uprights and orange beams, three levels loaded with wooden pallets of cardboard boxes wrapped in stretch film', lot='p4b', cand=2)
m('rack_vide', 'empty industrial pallet rack: blue steel uprights and orange beams, three levels, a few empty wooden pallets on the lower level', lot='p4b', cand=2)
m('transpalette', 'red hand pallet truck with a black handle and steel forks, a wooden pallet with two cardboard boxes on the forks', lot='p4b', cand=1)
m('chariot_elevateur', 'yellow forklift truck with a black lifting mast made of two vertical uprights and grey forks, a driver in a yellow hard hat and orange vest seated in the cab, the forks empty and slightly raised, a flashing beacon on the roof', lot='p4b', cand=2)
m('chariot_elevateur_charge', 'yellow forklift truck with a black lifting mast made of two vertical uprights, a driver in a yellow hard hat and orange vest seated in the cab, a wooden pallet loaded with cardboard boxes on the forks in front of the mast, slightly raised, the cab contains only the driver', lot='p4b', cand=2)
m('planches_bois', 'tall neat stack of timber planks strapped on a wooden pallet, pale pine wood with visible grain, steel straps', lot='p4b', cand=1)
m('plaques_acier', 'stack of large steel plates strapped with steel bands on a wooden pallet, dark grey rolled steel with a light rust edge', lot='p4b', cand=1)
m('peaux_cuir', 'stack of tanned brown leather hides folded on a wooden pallet, glossy leather texture, a strap', lot='p4b', cand=1)
m('rouleaux_tissu', 'wooden pallet with four large rolls of colourful fabric wrapped in clear film, red blue yellow and green cloth', lot='p4b', cand=1)
m('rouleaux_caoutchouc', 'wooden pallet with four large rolls of black rubber sheet, matt black rubber with a fine texture, strapped', lot='p4b', cand=1)
m('bobine_acier', 'shiny coil of steel sheet standing on a wooden pallet, polished silver steel strip wound tightly, steel bands', lot='p4b', cand=1)
m('bobine_cuivre', 'large wooden cable drum wound with bright orange copper cable, on a wooden pallet', lot='p4b', cand=1)
m('palette_cartons', 'wooden pallet stacked with kraft cardboard boxes wrapped in clear stretch film, taped boxes, plain brown', lot='p4b', cand=1)
m('palette_vide', 'empty wooden EUR pallet, pale wood with chamfered corners and nails', lot='p4b', cand=1)
m('mannequin_couture', "tailor's dressmaker mannequin in a half-finished dress with pins, on a tripod stand, beige fabric", lot='p4b', cand=1)
m('extincteur', 'red fire extinguisher with a black hose and a pressure gauge standing on a floor stand', lot='p4b', cand=1)
m('panneau_securite', 'yellow triangular safety warning sign with a pictogram of an electric spark on a metal post, no text', lot='p4b', cand=1)

# ---------------------------------------------------------------- p5 : annexes de fermes a echelle commune (assets/factory_hd_cloud, meme nom que factory_hd)
# Cible : losange de 512 px = 1 case de 10 m, ~33 px source par metre (ouvrier 1,75 m = 58 px, toit de 5 m = 165 px). Canevas 512, sans ref (pas de recadrage sur l'original) :
# `contenu_px` = largeur projetee de l'emprise L x l en iso 2:1 = (L + l) x 25,6 px. Aucune bete peinte, pas de tracteur (le jeu les dessine en code).
def ouv(faitage):
    """Phrase d'echelle de l'ouvrier (1,75 m) selon la hauteur du faitage en metres : 5 m -> un tiers, 4,5 m -> deux cinquiemes, 3,5 m -> la moitie."""
    frac = {5: 'one third', 4.5: 'two fifths', 4: 'two fifths', 3.5: 'one half'}[faitage]
    return (f'one farm worker 1.75 m tall in blue overalls and a cap stands next to the door, his whole body only {frac} of the height from the ground to the roof ridge, '
            'the door is just taller than the worker')


def ferme(nom, sujet, contenu, lot='p5', cand=2, **kw):
    f1(nom, sujet, 'ferme', lot, largeur=512, cand=cand, ajuster='largeur', **kw)
    M[-1]['contenu_px'] = contenu
    M[-1]['echelle_px_par_m'] = 33.0          # ~33 px source par metre (1 case de 10 m = losange de 512 px)


# priorite : les 6 premiers (lot p5)
ferme('bat_ferme_poulailler', 'egg-laying poultry house, short and low, about 10 metres long and 4 metres wide, white painted walls, a pale grey corrugated roof with a gentle slope, '
      'ridge only 3.5 metres high, a row of small ventilation flaps under the eaves, a small door with a short wooden ramp, two stacked plastic egg crates beside the door, ' + ouv(3.5), 360, cand=3)
ferme('bat_ferme_poulets', 'small chicken shelter, about 8 metres long and 5 metres wide, same size class as a small garden barn, pale wooden plank walls, a single-pitch corrugated grey roof only 2.5 metres high, '
      'two round feeders hanging under the roof, a low door just taller than a person', 332)
ferme('bat_ferme_hangar', 'farm hangar for crops and straw: a red wooden barn about 12 metres long and 7 metres wide with a grey metal gabled roof, ridge 5 metres high, a wide sliding door half open showing '
      'a few small square straw bales inside, wooden crates and sacks beside the door, ' + ouv(5), 480)
ferme('bat_ferme_etable_traversante', 'through-barn for cattle, about 12 metres long and 6 metres wide, open at both short ends with a central feeding alley, low red wooden side walls, '
      'a grey metal gabled roof with a ridge 5 metres high, empty stalls and green metal rails inside, a hay rack along the wall, ' + ouv(5), 470, cand=3)
ferme('bat_ferme_porcherie', 'pig house, about 12 metres long and 6 metres wide, red brick walls, a dark corrugated metal roof, ridge 4.5 metres high, a row of small barred windows, '
      'two door openings with low concrete pen walls beside them, a long stainless steel feeding trough along the front wall, empty pens, ' + ouv(4.5), 480, cand=3)
ferme('bat_ferme_bergerie', 'sheepfold, about 11 metres long and 7 metres wide, stone and wooden plank walls, a brown tiled roof with a ridge 4.5 metres high, wide open front with a wooden hay rack inside, '
      'empty straw bedding, a wooden gate, ' + ouv(4.5), 460, cand=3)

# extras (lot p5b), si le temps le permet
ferme('bat_ferme_bovins', 'dairy cattle barn, about 10 metres long and 6 metres wide, red wooden walls, a grey metal gabled roof with a ridge 5 metres high, a tall slim galvanised silo attached at one end, '
      'a shiny steel milk tank by the wall, ' + ouv(5), 440, lot='p5b')
ferme('bat_ferme_stabulation_ronde', 'round cattle shelter, a circular open-sided shed about 10 metres across with a conical grey metal roof held on steel posts, a central feeding ring, '
      'green metal barriers, ' + ouv(5), 480, lot='p5b', cand=3)
ferme('bat_ferme_traite', 'milking parlour, small white rendered building about 8 metres long and 6 metres wide, a flat-sloped grey roof with a ridge 4 metres high, a wide glass door, a steel milk tank by the wall, '
      + ouv(4), 360, lot='p5b')
ferme('bat_ferme_moutons', 'small sheep shed, about 7 metres long and 5 metres wide, wooden plank walls, a corrugated grey roof with a ridge 3.5 metres high, an open front with a wooden hay rack, ' + ouv(3.5), 310, lot='p5b')
ferme('bat_ferme_porcs', 'small pig shed, about 8 metres long and 5 metres wide, red brick walls, a dark corrugated roof with a ridge 3.5 metres high, a low door, a steel feeding trough along the front, ' + ouv(3.5), 333, lot='p5b')
ferme('bat_chai_vigne', 'small winery cellar, about 8 metres long and 6 metres wide, pale stone walls, a red clay tiled roof with a ridge 5 metres high, an arched wooden door, '
      'a few oak wine barrels stacked beside the door, ' + ouv(5), 360, lot='p5b')
ferme('bat_chai_vigneron', 'winemaker cellar house, about 12 metres long and 8 metres wide, pale stone walls with a stone arched entrance, a red clay tiled roof with a ridge 6 metres high, '
      'a small stainless steel wine tank by the wall, oak barrels at the door, ' + ouv(5), 500, lot='p5b', cand=3)


# ---------------------------------------------------------------- i1 : INTERIEUR d'usine, meme style que les exterieurs cloud valides (lot du 2026-12-12)
# Ecarts constates (voir tools/factory_ai/INTEGRATION_CLOUD.md) : ouvriers raides (planches de 4 poses), convoyeurs lisses, murs = dalles grises unies, bureau en verre jouet,
# arbres/herbe/sol vectoriels. Sorties dans assets/factory_hd_cloud sous les memes noms que le Mac (contrat identique) ; ref = canevas et ancre du sprite du Mac.
def i1(nom, sujet, genre='objet', lot='i1b', ref=None, cand=2, **kw):
    f1(nom, sujet, genre, lot, ref=ref or nom, cand=cand, **kw)


def planche(nom, sujet, lot='i1a', cand=3, **kw):
    """Planche de 4 poses d'un meme ouvrier (marche, porte un carton, a la machine, debout) -> 4 vignettes 128x200 comme les planches du Mac."""
    f1(nom, sujet, 'planche', lot, largeur=512, cand=cand, planche=4, gen_w=1024, gen_h=448, hauteur=200, contenu_px=500, multi=True, **kw)


POSES4 = ('the first figure walks forward with a brisk stride, arms swinging; the second figure stands holding a kraft cardboard box with both hands at chest height; '
          'the third figure stands beside a small grey control pedestal with a screen and presses a button with one hand; the fourth figure stands relaxed upright with both arms by the sides. ')
planche('ouvrier_gilet_orange', 'four poses of the same factory worker, a man in a yellow hard hat, a bright orange high-visibility vest with silver bands over a dark navy work jacket, navy work trousers, black safety boots, grey work gloves, realistic human proportions, 1.75 m tall. ' + POSES4)
planche('ouvrier_gilet_bleu', 'four poses of the same factory worker, a man in a yellow hard hat, a blue high-visibility vest with silver bands over a dark grey work jacket, dark grey work trousers, black safety boots, work gloves, realistic human proportions, 1.75 m tall. ' + POSES4)
planche('ouvrier_f1', 'four poses of the same woman factory worker with a ponytail, a white hard hat, a lime yellow high-visibility vest over a grey long-sleeved work shirt, dark blue work trousers, black safety boots, realistic human proportions, 1.65 m tall. ' + POSES4, lot='i1a2')
planche('ouvrier_h1', 'four poses of the same technician, a man in a white hard hat and safety glasses, navy blue coveralls with grey reflective stripes, brown leather work boots, realistic human proportions, 1.80 m tall. ' + POSES4, lot='i1a2')

def perso(nom, sujet, lot='i1a', cand=2, **kw):
    f1(nom, sujet, 'personnage', lot, largeur=128, cand=cand, ajuster='hauteur', hauteur=200, contenu_px=139, **kw)
    M[-1]['echelle_px_par_m'] = 64.0
    M[-1]['gen_w'], M[-1]['gen_h'] = 576, 768

perso('ingenieur_tablette', 'a male engineer standing upright, a white laboratory coat over a shirt and dark trousers, holding a tablet in one hand, short dark hair, black shoes, realistic human proportions, 1.78 m tall')
perso('employe_bureau_1_1', 'an office worker seated on a black ergonomic office chair at a white desk, typing on a keyboard, two flat monitors on the desk, wearing a blue shirt, seen three quarters from behind-left, the desk is part of the figure, nothing else', cand=2)
perso('employe_bureau_2_1', 'a woman office worker seated on a black ergonomic office chair at a white desk, looking at a laptop, wearing a grey blazer, long brown hair, a coffee mug on the desk, the desk is part of the figure, nothing else', cand=2)
perso('employe_bureau_3_1', 'a man office worker seated on a black ergonomic office chair at a white desk, holding a phone to his ear, wearing a white shirt and dark tie, a monitor and papers on the desk, the desk is part of the figure, nothing else', cand=2)

# --- sols (textures couchees en losange 256x128 par batch.spr_texture) ; un seul rendu 512 suffit (~25 s)
def sol(nom, sujet, lot='i1d'):
    e = {'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet, 'sol'), 'genre': 'sol', 'candidats': 1, 'sortie': 'factory_hd_cloud',
         'largeur': 256, 'contenu_px': 256, 'echelle_px_par_m': 64.0, 'texture_sol': True, 'gen_w': 512, 'gen_h': 512}
    M.append(e)

sol('sol_beton_tuile', 'polished light grey industrial concrete floor with fine speckled aggregate, faint trowel swirls, tiny hairline cracks and light tyre scuffs, slightly warm grey')
sol('herbe_tuile', 'short mown natural lawn grass seen from above, individual fine blades, natural variation between fresh green and slightly yellow-green patches, a few tiny clover leaves')
sol('sol_epoxy_gris', 'smooth grey epoxy resin workshop floor with a subtle satin sheen, faint scuff marks and very fine speckles')
sol('sol_moquette_bureau', 'office carpet tiles, blue-grey low pile commercial carpet with a fine woven texture')
sol('sol_parquet_bureau', 'light oak wood plank floor with visible grain, long planks laid side by side with fine seams')
sol('sol_asphalte_tuile', 'dark grey road asphalt with fine aggregate, small cracks and slightly lighter worn patches')

# --- convoyeurs (le jeu pose les cartons lui-meme : variantes vides ; droit/coin = versions chargees)
TAIL_CONV = 'galvanised light grey steel side frames with a yellow safety edge stripe, a matt dark grey rubber belt with fine texture, rollers visible at the ends, sturdy steel legs with foot plates'
i1('convoyeur_droit', 'straight industrial belt conveyor section, long axis running from the upper left to the lower right of the image, ' + TAIL_CONV + ', two kraft cardboard boxes riding on the belt', cand=3)
i1('convoyeur_vide_droit_nord_est', 'straight industrial belt conveyor section with an empty belt, long axis running from the lower left to the upper right of the image, ' + TAIL_CONV, cand=2)
i1('convoyeur_vide_droit_sud_est', 'straight industrial belt conveyor section with an empty belt, long axis running from the upper left to the lower right of the image, ' + TAIL_CONV, cand=2)
i1('convoyeur_coin', 'industrial belt conveyor 90 degree curved bend, the belt curves through a quarter circle with curved steel guard rails, ' + TAIL_CONV + ', one kraft cardboard box on the belt, the two ends point to the lower left and to the lower right', cand=3)
i1('convoyeur_vide_coin_ne', 'empty industrial belt conveyor with a sharp 90 degree corner, shaped like a sideways V, the corner at the left of the image and two straight arms of equal length going to the upper right and to the lower right, ' + TAIL_CONV, cand=3)
i1('convoyeur_vide_coin_nw', 'empty industrial belt conveyor with a sharp 90 degree corner, shaped like a V, the corner at the bottom of the image and two straight arms of equal length going to the upper left and to the upper right, ' + TAIL_CONV, cand=3)
i1('convoyeur_vide_coin_se', 'empty industrial belt conveyor with a sharp 90 degree corner, shaped like a sideways V, the corner at the right of the image and two straight arms of equal length going to the upper left and to the lower left, ' + TAIL_CONV, cand=3)
i1('convoyeur_vide_coin_sw', 'empty industrial belt conveyor with a sharp 90 degree corner, shaped like an upside-down V, the corner at the top of the image and two straight arms of equal length going to the lower left and to the lower right, ' + TAIL_CONV, cand=3)
f1('convoyeur_montee', 'inclined industrial cleated belt conveyor rising from the lower left to the upper right, a dark rubber belt with raised cleats between steel truss side rails with a yellow edge stripe, two support legs of different heights, a motor drive at the top end, three kraft cardboard boxes riding up the belt',
   'objet', 'i1b', largeur=256, cand=3)
M[-1]['contenu_px'] = 250

# --- murs et coque du batiment (pieces du bas ; les murs du Mac sont des dalles grises unies)
TAIL_MUR = 'a section of factory perimeter wall about 4 metres long and 2.4 metres high, a grey concrete block plinth topped with vertical ribbed light grey steel cladding panels and a thin galvanised coping, a long strip of blue tinted glazing high on the wall, '
i1('mur_bas_ne', TAIL_MUR + 'the wall runs from the upper left to the lower right of the image', cand=2)
i1('mur_bas_nw', TAIL_MUR + 'the wall runs from the lower left to the upper right of the image', cand=2)
i1('mur_bas_droite', 'a section of factory perimeter wall with a wide blue steel roller shutter door closed in the middle, concrete pilasters on both sides, ribbed light grey steel cladding, yellow safety bollards at the foot, a small wall lamp above the door, the wall runs from the upper left to the lower right of the image', cand=3)
i1('mur_bas_gauche', 'a section of factory perimeter wall with a wide blue steel roller shutter door closed in the middle, concrete pilasters on both sides, ribbed light grey steel cladding, yellow safety bollards at the foot, a small wall lamp above the door, the wall runs from the lower left to the upper right of the image', cand=3)
i1('mur_bas_ouverture_ne', 'a section of factory perimeter wall with a wide open rectangular gateway in the middle showing the dark interior, a steel lintel above, concrete block plinth and ribbed light grey steel cladding, the wall runs from the upper left to the lower right of the image', cand=2)
i1('coin_mur_n', 'the outside corner of a factory building wall, two wall faces meeting at a right angle with a concrete corner column, grey concrete block plinth and ribbed light grey steel cladding, a thin galvanised coping, about 2.4 metres high, the corner edge points toward the viewer', cand=2)
i1('coin_mur_s', 'the inside corner of a factory building wall seen from above, two wall faces meeting at a right angle at the back, grey concrete block plinth and ribbed light grey steel cladding, a thin galvanised coping, about 2.4 metres high, the corner is at the far back and the wall faces are visible from the inside', cand=2)

# --- bureau, mobilier, armoires, decor exterieur de la vue usine
i1('bureau_vitre', 'a glass-walled office cabin built on a light grey floor slab, transparent glass walls with thin dark steel frames, inside three white desks with monitors and black office chairs, a whiteboard with colourful charts on a wall, two employees seated at the desks and one standing at the whiteboard, a green plant in a corner', lot='i1c', cand=3)
def meuble(nom, sujet, larg, lot='i1c', cand=2):
    f1(nom, sujet, 'objet', lot, largeur=larg + 16, cand=cand)
    M[-1]['contenu_px'] = larg
meuble('bureau_double', 'two white office desks pushed together facing each other with two flat monitors, keyboards, a desk lamp, paper trays, a phone and two black ergonomic chairs, no people', 170)
meuble('table_reunion', 'oval meeting table in light oak with six black chairs around it, open laptops, a carafe of water and a few papers, no people', 210)
meuble('planche_dessin_bureau_etudes', 'engineering drafting table with a tilted board holding a large blueprint, an articulated lamp, rulers and a coffee mug, a tall stool beside it, no people', 140)
meuble('armoire_classeurs', 'two tall grey metal filing cabinets side by side with drawers and handles, a stack of binders and a small potted plant on top', 100)
meuble('imprimante_plotter', 'large format plotter printer on a stand with a roll of paper and a printed blueprint coming out, light grey casing with a small touchscreen', 100)
meuble('casiers_vestiaire', 'a row of five grey metal staff lockers with vents and number-free doors, a wooden bench in front', 120)
meuble('plante_bureau', 'large green potted indoor plant in a grey cylindrical planter, glossy leaves', 70, cand=1)
i1('armoire_commande_machine', 'tall grey industrial machine control cabinet with a hinged door, a small window with a screen, green and red indicator lamps, a yellow warning sticker, cable trunking on top', lot='i1c', cand=2)
i1('armoire_electrique', 'grey steel electrical distribution cabinet with louvres, a red warning triangle sticker, thick cables entering from the top, closed hinged doors', lot='i1c', cand=2)
i1('caisses_composants', 'wooden pallet with open cardboard boxes filled with colourful small electronic and plastic components, red blue yellow white parts', lot='i1c', cand=2)
i1('arbre', 'a single broadleaf deciduous tree with a thick brown trunk and a full rounded dense dark and medium green leafy crown with visible leaf clusters, small root flare at the base', lot='i1c', cand=3)
i1('buisson', 'a single round dense green shrub bush with layered leafy foliage, small and compact', lot='i1c', cand=2)


# ---------------------------------------------------------------- r1 : reprises (2026-12-12), variantes de prompt par tour -> prompts_cloud.json
# REPRISES[nom] = [(sujet tour 1, genre), (sujet tour 2, genre)] ; REGLAGES[nom] = champs du manifeste (taille, facteur_largeur, canevas de generation).
# Lancer : batch.py --moteur diffusers --manifeste cloud --seul N1 --seul N2 ... --tour 1 --choix-auto 3 --forcer  (puis --tour 2 pour les ratés).
def tuile(couleur):
    return ('standing on a single solid square diorama ground tile seen as a diamond, the tile is dark brown earth with a thick grey stone edge, crisp straight edges and a thick visible side cross-section, '
            f'the whole flat top surface is covered with {couleur}, everything on it is small and compact and placed fully inside the diamond near its centre')


SANS_BETE = 'no animals of any kind, no people, '
REPRISES = {
 # 1. parcelles d'elevage : aucun animal (le jeu les dessine par code)
 'fcattle': [
  ('cattle farm plot with an empty pasture: fresh green grass, a red wooden barn with a grey roof, an open-sided cow shelter with straw, a long wooden water trough, a hay rack full of hay, two round hay bales, a wooden fence along the tile edges, a gravel path, ' + SANS_BETE + 'only grass, buildings and fences', 'terrain'),
  ('dairy farm plot, a quiet empty green meadow: a red barn, a small milking shed, a stone water trough, round hay bales stacked in a pyramid, a wooden post fence around the field, a dirt track, ' + SANS_BETE + 'nothing alive on the grass', 'terrain')],
 'fchicken': [
  ('poultry farm plot with an empty yard: a long white poultry house with a corrugated grey roof, a bare dirt yard enclosed by a wooden fence and wire mesh, two galvanised feed silos, round empty feeders on the ground, stacked wooden egg crates by the door, a small water trough, straw on the ground, ' + SANS_BETE + 'only buildings, fences and equipment', 'terrain'),
  ('free-range poultry farm plot, empty: a white and grey poultry house with ramps and small doors, a fenced dirt run with wooden perches and nesting boxes, two feed silos, a water trough, straw bales, grass border, ' + SANS_BETE + 'nothing alive in the yard', 'terrain')],
 'fpig': [
  ('pig farm plot with empty pens: a brick pig house with a metal roof, muddy empty pens separated by wooden fences, long empty wooden feeding troughs, a galvanised feed silo, straw bales, a muddy brown yard, ' + SANS_BETE + 'only buildings, fences and troughs', 'terrain'),
  ('pig farm plot, empty and quiet: a red brick barn with a dark roof, concrete pens with straw bedding and low walls, a steel feeding trough, a feed silo, a wooden fence, bare muddy earth, ' + SANS_BETE + 'nothing alive in the pens', 'terrain')],
 'fsheep': [
  ('sheep farm plot with an empty meadow: a green hillside pasture, a small stone sheepfold with a corrugated roof, round hay bales, a wooden hay rack, a water trough, a wooden fence along the tile edges, a small shepherd hut, ' + SANS_BETE + 'only grass, stone, wood and hay', 'terrain'),
  ('upland pasture plot, empty: a green grass meadow with a low dry-stone wall, a small stone shelter with a slate roof, round hay bales, a wooden gate and fence, a feeding rack, ' + SANS_BETE + 'nothing alive on the meadow', 'terrain')],
 # 2. echecs repetes : sujet compact, un seul objet
 'concasseur_recyclage': [
  ('rubble recycling plant: one single compact grey jaw crusher machine on a steel frame with a feed hopper and one short inclined conveyor ending in one pile of grey gravel, one small yellow wheel loader beside it, ' + tuile('beige crushed rubble and gravel') + ', one single object, nothing scattered, no loose pieces outside the tile', 'terrain'),
  ('one single mobile rubble crusher machine: a grey steel jaw crusher with a feed hopper, a short conveyor and one heap of crushed concrete, compact, one object only, a thick slab of dark brown earth with a thick grey edge beneath it', 'terrain')],
 'pylone_electrique': [
  ('one single tall high-voltage electricity pylon made of grey galvanised steel lattice, a tapered body with two cross arms and insulator strings, only this one tower, the entire pylon fully visible with empty space all around it, the four legs stand directly on the plain background, no ground, no wires, no cables, no substation', 'objet'),
  ('a lone steel lattice transmission tower, slim tapered grey galvanised framework with two horizontal cross arms holding glass insulators, seen entirely inside the image with a wide empty margin, the four feet stand directly on the plain background, nothing else, no wires', 'objet')],
 # 3. dalle perdue : dalle brune a bord gris epais, sol colore sature
 'puits_gaz': [
  ('natural gas wellhead: a heavy steel christmas tree wellhead with blue valves, a short silver pipe manifold, two white horizontal pressure vessels, a tall thin flare stack with a small flame, a small control cabin, ' + tuile('vivid ochre-yellow sand and gravel'), 'terrain'),
  ('gas production well pad: one steel wellhead with blue wheel valves and silver pipes, one white spherical tank, a slim flare stack with a small flame, a small blue cabin, ' + tuile('bright orange-red sandy soil'), 'terrain')],
 'gisement_nickel_chrome': [
  ('nickel and chromium deposit: three low greenish-grey serpentine rock outcrops with dark metallic chromite veins and a few green nickel-stained stones, ' + tuile('vivid emerald-green stained soil'), 'terrain'),
  ('nickel ore field: low dark green rock outcrops with black chromite veins and piles of pale green ore, ' + tuile('bright teal-green gravel and soil'), 'terrain')],
 'mine_charbon': [
  ('coal mine: one compact steel headframe winding tower with a winding wheel, a small brick engine house, one short conveyor to one black coal heap, two small coal wagons on a short rail track, ' + tuile('jet-black coal dust with scattered shiny coal lumps'), 'terrain'),
  ('coal mine: a compact steel headframe, a small engine house, a conveyor to a heap of black coal, a rail wagon, ' + tuile('dark slate-grey gravel mixed with black coal'), 'terrain')],
 'mine_potasse': [
  ('potash mine: one compact steel headframe tower, a short inclined conveyor carrying pink-orange potash to one pink heap, one small white shed, one small truck, ' + tuile('vivid pink and orange potash salt crystals'), 'terrain'),
  ('potash mine: a small concrete headframe, a conveyor to a heap of pink crystals, a small white shed, ' + tuile('saturated salmon-pink gravel'), 'terrain')],
 'mine_sel': [
  ('salt mine: one compact steel shaft headframe with a winding wheel, a short conveyor carrying white salt to one white salt heap, a few stacked salt blocks, ' + tuile('glittering white salt crust with pale pink patches'), 'terrain'),
  ('salt mine: a small timber and steel headframe, a conveyor to a white salt pile, a few salt blocks, ' + tuile('pale turquoise and white salt flats'), 'terrain')],
 'mine_zinc': [
  ('zinc mine: one compact steel headframe tower, a small processing building with one short chimney, a short conveyor, one small yellow dump truck, ' + tuile('vivid blue-grey stained rock gravel with yellow ochre patches'), 'terrain'),
  ('zinc mine: a small steel headframe, a processing shed with a short chimney, a short conveyor, a yellow truck, ' + tuile('saturated olive-green and slate-blue gravel'), 'terrain')],
 # 4. plus grands / plus propres
 'eolienne': [
  ('one very large white modern three-blade wind turbine with a very tall slender tubular tower, long blades with a big rotor, a nacelle, a small concrete foundation ring and a small grey transformer cabin at the foot, the base tile is compact and topped with short green grass', 'haut'),
  ('a giant three-bladed white wind turbine, extremely tall thin tower, three long slim blades, a compact little grass and concrete base with a tiny service door', 'haut')],
 'centrale_nucleaire': [
  ('nuclear power plant with a regular symmetrical layout: two identical large white hyperboloid concrete cooling towers with white steam plumes, one cylindrical concrete reactor containment building with a rounded dome, a low rectangular turbine hall between them, a small switchyard with transformers, light grey paved plant ground', 'terrain'),
  ('nuclear power station: two identical hyperboloid cooling towers side by side with steam, a big cylindrical reactor building with a dome in front, a flat turbine hall, tidy rectangular layout, grey concrete ground with a little grass edge', 'terrain')],
 'centrale_charbon': [
  ('large coal-fired power station: a very tall slender concrete chimney stack, a huge boiler house with pipes and a steel frame, a long inclined coal conveyor on a steel gantry from a big black coal heap, one hyperbolic cooling tower with white steam, a turbine hall, transformers, big and imposing', 'terrain'),
  ('big coal power plant: a tall red and white striped chimney, a massive grey boiler building, a coal conveyor bridge leading to a large black coal stockpile, a cooling tower with steam, a switchyard, big industrial scale', 'terrain')],
 'banque': [
  ('one single neoclassical bank building in pale limestone: a central portico with six tall columns and a triangular pediment, a wide stone staircase in front, symmetrical wings with tall windows, a flat roof with a small green copper dome, a clean pale stone plaza, no vehicles, no dark objects, no other buildings, nothing else on the tile', 'terrain'),
  ('a grand classical stone bank: eight tall Corinthian columns, a pediment, wide marble steps, symmetrical facade, a low dome, plain pale paving around, the only object on the tile, no cars, no fountain', 'terrain')],
 'grue_portique': [
  ('container port quay: a huge tall blue and white ship-to-shore gantry crane with a long boom reaching over the quay edge, standing on rails on a concrete quay tile, stacks of colourful shipping containers beside it, yellow bollards, one straddle carrier, a strip of blue water at the quay edge, big industrial scale', 'terrain'),
  ('container terminal corner: a giant blue gantry crane lifting a container, a concrete quay with rails, neat stacks of red blue and green shipping containers, a small truck, water along one edge', 'terrain')],
 'chantier_portique': [
  ('large shipyard portal crane area: a huge yellow travelling portal gantry crane on rails straddling a big painted ship hull block, stacks of steel plates and beams, welding sparks, workers in hard hats, concrete yard, big industrial scale', 'terrain'),
  ('shipyard yard with a giant yellow gantry crane spanning a large red ship hull section on blocks, steel plate stacks, a small cabin, workers in orange vests, grey concrete ground', 'terrain')],
 # 5. petits correctifs
 'table_de_coupe_tissu': [
  ('a simple fabric cutting table: a plain long light wooden workbench with straight legs, one single large roll of colourful floral fabric lying on it, one pair of metal scissors and a yellow tape measure, nothing else, clean and uncluttered', 'objet'),
  ('plain wooden cutting table with one rolled bolt of blue striped cloth and a big pair of tailor scissors on top, simple, uncluttered, only these items', 'objet')],
 'bat_chai_vigneron': [
  ('winemaker cellar house, about 12 metres long and 8 metres wide, pale stone walls with a stone arched entrance, a red clay tiled roof with a ridge 6 metres high, a small stainless steel wine tank by the wall, oak barrels at the door, '
   'exactly one single farm worker 1.75 m tall in blue overalls stands next to the door, nobody else in the whole image, the door is just taller than the worker', 'ferme'),
  ('winemaker cellar house, about 12 metres long and 8 metres wide, pale stone walls, a stone arched entrance, a red clay tiled roof, a few oak barrels beside the door, one lone worker in blue overalls near the door and no other person anywhere', 'ferme')],
}
for k, v in BACS.items():
    if k in ('argile', 'chrome', 'phosphate'):
        REPRISES['bac_' + k] = [
         ('square steel box container with four straight vertical riveted steel walls on a black base frame, not a bucket and not a barrel, filled to the brim with ' + v + ', all the material stays inside the box, no loose pieces outside the box, the ground around the box is perfectly clean and empty', 'objet'),
         ('a closed-corner square steel bin with straight riveted walls on a black pallet frame, heaped with ' + v + ' only inside the bin, nothing spilled, nothing outside the box, clean empty surroundings', 'objet')]

# ---------------------------------------------------------------- f2 : fermes d'elevage a grande echelle SANS animaux (les animaux = sprites isoles du lot f2b, poses en masse par le jeu : HERD)
# Demande du patron : ~1000 poules, impossible a peindre dans la parcelle. Parcelle 1024 px qui remplit le cadre : batiments longs et nombreux, cour vide, abreuvoirs, silos, camion.
ELEV1 = ('single solid square diorama ground tile seen as a diamond, dark brown earth with a thick grey stone edge, thick visible side cross-section, the whole flat top surface covered with the farm, '
         'the farm fills the entire diamond tile from corner to corner, dense and richly detailed, everything fully inside the diamond, no animals of any kind, nobody in the picture')
REPRISES['fchicken'] = [
 ('large-scale industrial poultry farm: three very long parallel white poultry houses side by side with pale grey corrugated metal roofs, roof ridge ventilators, skylights, rows of ventilation flaps and many small doors along the walls, '
  'two tall galvanised feed silos with ladders at the end of the houses, one white delivery truck parked on a dirt track, a big empty wire-fenced dirt and grass yard in front of the houses with long rows of feeders and drinking troughs, '
  'stacked plastic egg crates beside the doors, a gravel path, ' + ELEV1, 'terrain'),
 ('huge chicken farm seen from above: three long parallel industrial chicken sheds with ribbed grey metal roofs and long ridge vents, two big grey feed silos, a white delivery truck on a dirt road, a large empty fenced outdoor run in front with rows of water troughs and feeders, '
  'piles of egg crates, small pop holes along the sheds, ' + ELEV1, 'terrain')]
REPRISES['fcattle'] = [
 ('large-scale dairy cattle farm: two long red cattle barns with grey corrugated roofs and open sides side by side, a modern milking parlour, three tall galvanised feed silos, round hay bales and a silage clamp covered with black plastic and tyres, a big green pasture divided into paddocks by wooden fences with water troughs and hay feeders, '
  'a dirt lane, a white milk tanker truck parked by the parlour, ' + ELEV1, 'terrain'),
 ('huge cattle ranch seen from above: long red barns with grey metal roofs, a milking shed, grain silos, stacks of round hay bales, wide fenced paddocks of green grass with water troughs and hay racks, a dirt track and a milk tanker truck, ' + ELEV1, 'terrain')]
REPRISES['fpig'] = [
 ('large-scale pig farm: three long parallel brick pig houses with dark corrugated metal roofs, ridge vents and rows of barred windows, many concrete-walled pens with long stainless feeding troughs and muddy straw floors between the houses, three tall galvanised feed silos, '
  'a livestock lorry parked on a concrete apron, a gravel path, ' + ELEV1, 'terrain'),
 ('huge industrial piggery seen from above: long red brick barns with dark metal roofs, dozens of open-air concrete pens with troughs and mud, big feed silos, a livestock truck, a gravel track, ' + ELEV1, 'terrain')]
REPRISES['fsheep'] = [
 ('large-scale sheep farm: a long stone sheepfold with a brown tiled roof and a second long timber lambing shed with a corrugated roof, a wide green hillside pasture divided by dry stone walls and wooden fences with water troughs, hay racks, many round hay bales, '
  'a shepherd hut on wheels, a stone farmhouse, a dirt track, ' + ELEV1, 'terrain'),
 ('huge sheep farm seen from above: long stone barns with tiled roofs, a timber shearing shed, broad green fenced pastures with stone walls, troughs, hay racks and round hay bales, a shepherd hut, a dirt lane, ' + ELEV1, 'terrain')]

# animaux isoles (4 poses sur une planche -> <nom>_1..4.png) : fond detoure, sans sol, ombre ; le jeu les place en masse
def animal(nom, sujet, poses, larg_px, longueur_m, cand=3, lot='f2b', gen=(1024, 384)):
    e = {'nom': nom, 'lot': lot, 'gabarit': None, 'sujet': prompt(sujet + ' ' + poses, 'planche_animal'), 'genre': 'planche_animal', 'candidats': cand,
         'sortie': 'phase2_hd_cloud', 'largeur': 512, 'contenu_px': 500, 'echelle_px_par_m': round(larg_px / longueur_m, 1), 'planche': 4, 'separees': True, 'multi': True,
         'gen_w': gen[0], 'gen_h': gen[1], 'larg_px': larg_px, 'longueur_m': longueur_m}
    M.append(e)

P4 = 'first: standing upright and alert, side view facing the lower right; second: pecking at the ground with the head down; third: walking forward with one foot lifted; fourth: seen from behind, standing.'
animal('poule_blanche', 'four views of the same white laying hen, pure white feathers, a red comb and wattle, orange beak and legs, realistic plump body, 45 cm long.', P4, 128, 0.45)
animal('poule_brune', 'four views of the same brown laying hen, rich chestnut brown feathers with darker tail feathers, a red comb and wattle, yellow legs, realistic plump body, 45 cm long.', P4, 128, 0.45)
animal('coq', 'four views of the same rooster, white and copper-red feathers, a large red comb, long curved dark green tail feathers, 60 cm tall.', P4, 140, 0.5, cand=2)
P4Q = 'first: standing, side view facing the lower right; second: grazing with the head down to the ground; third: walking forward; fourth: lying down resting with the legs folded.'
animal('vache', 'four views of the same black and white Holstein dairy cow, large udder, short horns stubs, glossy coat with sharp patches, realistic anatomy, 2.4 m long.', P4Q, 240, 2.4, gen=(1280, 384))
animal('porc', 'four views of the same pink farm pig, a plump body, floppy ears, curly tail, short legs, pale pink skin with fine bristles, 1.6 m long.', P4Q, 190, 1.6)
animal('mouton', 'four views of the same woolly white sheep, thick curly cream-white fleece, a dark grey face and dark legs, small ears, 1.2 m long.', P4Q, 170, 1.2)

REPRISES['convoyeur_vide_coin_sw'] = [
 ('empty industrial belt conveyor bent at a right angle like a roof ridge, an upside-down letter V: the bend is at the far back (top) of the image, one arm comes forward toward the lower left and the other arm comes forward toward the lower right, a flat dark rubber belt with yellow edge stripes and no panel between the arms, ' + TAIL_CONV, 'objet'),
 ('two straight belt conveyors joined at a right angle at their far ends, drawn like a capital letter A without the crossbar, apex at the top of the image, the arms spreading to the lower left and lower right, dark rubber belt, yellow edge stripes, steel legs', 'objet')]

REGLAGES = {'fchicken': {'gen_w': 1024, 'gen_h': 1024, 'facteur_largeur': 1.0}, 'fcattle': {'gen_w': 1024, 'gen_h': 1024}, 'fpig': {'gen_w': 1024, 'gen_h': 1024}, 'fsheep': {'gen_w': 1024, 'gen_h': 1024},
            'pylone_electrique': {'gen_w': 576, 'gen_h': 768}, 'eolienne': {'gen_w': 576, 'gen_h': 768},
            'centrale_charbon': {'facteur_largeur': 1.3}, 'grue_portique': {'facteur_largeur': 1.7}, 'chantier_portique': {'facteur_largeur': 1.6}}
for e in M:
    e.update(REGLAGES.get(e['nom'], {}))
    e['reprise'] = e['nom'] in REPRISES


def ecrit_prompts():
    f = os.path.join(ICI, 'prompts_cloud.json')
    P = json.load(open(f)) if os.path.exists(f) else {}
    for nom, v in REPRISES.items():
        P[nom] = [prompt(s, g) for s, g in v]
    json.dump(P, open(f, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    json.dump({'sprites': M}, open(os.path.join(ICI, 'manifest_cloud.json'), 'w'), indent=1, ensure_ascii=False)
    ecrit_prompts()
    print(len(M), 'sprites cloud,', len(REPRISES), 'reprises')
