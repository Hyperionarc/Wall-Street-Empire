# fabrique une commande : mkjob.py <nom>  (definitions dans COUPES / DEHORS)
import json,sys
A='src/wall-street-empire/assets/batiments_aaa/aaa_'
COUPE=('Isometric cutaway view of exactly the building of image 1: same high isometric camera angle, same footprint and position in the frame, same outer walls, colours, yard, vehicles, trees and pavement around it. '
 'The roof and the upper floors are completely removed and the two walls facing the camera are cut low, like an architectural section model, so that the whole inside is clearly visible from above: {} '
 'Real photograph of the real place, not a 3D render and not a toy: true materials with fine grain, real machines with fine detail, correct human scale, soft natural daylight, soft contact shadows. Plain flat grey background outside the plot. No text, no letters, no logo.')
DEHORS=('Turn this 3D render into a real aerial photograph of the same place: {} Keep exactly the same high isometric camera angle, the same framing, every building, roof, window, vehicle and tree at the same place, same size and same colour as in image 1. '
 'Real photograph, not a 3D render and not a toy: true weathered materials with fine grain, crisp detail, real leafy trees, real asphalt and ground, soft natural daylight, soft contact shadows. Plain flat grey background outside the plot. No text, no letters, no logo.')
def job(nom,L,g=(42,),taille=(1344,1008)):
    json.dump({'taille':list(taille),'images':[{'id':k+'_'+i,'refs':[A+i+'.webp'],'prompt':(COUPE if k=='int' else DEHORS).format(t),'graines':list(g)} for k,i,t in L]},open('/home/user/U2/tools/factory_ai/atelier_mac/jobs/'+nom+'.json','w'),ensure_ascii=False,indent=0)
OUV = 'workers in blue work clothes'
if __name__ == '__main__':
    I = lambda i, t: ('int', i, t)
    job('01_usines', [
     I('u5_f1_b', f'a small modern light factory: one compact assembly line with steel conveyor, machine tools, workbenches, racks of parts, pallets of cardboard boxes, a forklift, eight {OUV}, and a small office with two desks.'),
     I('u5_f2_a', f'a medium factory in two halls: a machining hall with lathes, presses and an overhead crane, and an assembly hall with a long conveyor line, pallet racks, two forklifts, about twelve {OUV}, and a control room.'),
     I('u5_f2_b', 'a medium clean modern factory: two stainless steel processing lines, mixers, filling and packing machines, racks of pallets next to the loading dock, two forklifts, about twelve workers in white coats and caps, and an open office.'),
     I('u5_f3_b', 'a large modern plant: several rows of automated machines with robot arms, long conveyor lines, a tall machine room in the tower, storage racks near the docks, forklifts, about fifteen workers, and offices with desks in the front building.'),
     I('u5_f4_a', 'a very large factory: one hall with four parallel robotised production lines, one hall with vats, pipes and tanks, a high bay warehouse with racks of pallets, forklifts, about twenty five workers, and an office building with desks and meeting rooms.'),
     I('u5_fonderie', 'a metal foundry: a glowing induction furnace pouring orange liquid metal into a ladle carried by an overhead crane, sand moulds in rows, stacks of metal ingots, workers in silver heat protection clothes.'),
     I('u5_affinerie7', 'a high security gold refinery: small crucible furnaces, stainless steel worktables, electrolysis tanks, a massive round vault door with stacks of gold bars behind it, guards and technicians in white coats.'),
     I('u5_centrale', 'a small thermal power plant: a big boiler with pipes, a long blue steam turbine and generator on a concrete base, a fuel feed conveyor, steel walkways and a glazed control room with operators.'),
     I('u5_boulangerie7', 'a traditional bakery: in front the shop with a glass counter full of pastries, shelves of golden bread, customers queueing, and behind it the bakehouse with a large oven, kneading machines, flour sacks and two bakers in white.'),
     I('u5_entrepot', f'a warehouse: high blue and orange pallet racks full of cardboard boxes in parallel aisles, two forklifts, a packing table, loading docks with open doors, six {OUV} and yellow vests.')])
    job('02_boutiques', [
     I('u5_s1_a', 'a neighbourhood grocery shop: wooden crates of fruit and vegetables, full shelves, a cheese and meat counter, a checkout with a shopkeeper, eight customers with baskets.'),
     I('u5_s1_b', 'a covered food market hall: rows of wooden stalls with fruit, vegetables, fish on ice, cheese and bread, sellers in aprons and many shoppers in the aisles.'),
     I('u5_s2_n1', 'a supermarket: about ten parallel aisles of full shelves, a fresh fruit and vegetable area, refrigerated cabinets along the walls, five checkouts near the entrance, a back storeroom with pallets, about twenty shoppers with trolleys.'),
     I('u5_s3_n1', 'a large hypermarket: many long parallel aisles of full shelves, a big fresh food area with counters, a television and appliance area, a clothes area, a long row of fifteen checkouts near the entrance, a back storeroom, about forty shoppers with trolleys.'),
     I('u5_brico', 'a home improvement store: high racks with paint buckets, timber, tools, tiles and bags of cement, a garden area with plants, a timber cutting table, checkouts, staff in orange aprons and customers with flat trolleys.'),
     I('u5_tech', 'a consumer electronics store: long light wood tables with phones, tablets and laptops on display, a wall of televisions, headphones on shelves, a help desk, about fifteen customers and staff in dark blue shirts.'),
     I('u5_sport', 'a sports store: walls of sports shoes, racks of sportswear, rows of bicycles, skis, balls, a small climbing wall, a checkout, about ten customers.'),
     I('u5_luxe', 'a luxury boutique on the ground floor: marble floor, dark wood display cabinets with lit glass shelves, handbags, watches and jewellery, velvet armchairs, elegant sales assistants and four customers.'),
     I('u5_mode7', 'a fashion store on the ground floor: oak floor, racks of coats and dresses, tables of folded jumpers, dressed mannequins, fitting rooms with curtains, a checkout, eight customers.'),
     I('u5_pharmacie7', 'a pharmacy on the ground floor: white shelves full of medicine boxes, a long counter with pharmacists in white coats, a robot storage room behind, a small consulting room, five customers.')])
    job('03_commerces', [
     I('u5_restaurant7', 'a restaurant on the ground floor: tables with white tablecloths and seated diners, a bar, waiters in black aprons, and a stainless steel kitchen with three cooks in white.'),
     I('u5_cafe7', 'a European cafe on the ground floor: a zinc bar with a coffee machine, small round tables with seated customers, red banquettes, a pastry display, two waiters.'),
     I('u5_maison', 'a furniture and home decoration store: furnished room settings with sofas, beds, dining tables and lamps, shelves of crockery and textiles, rugs, a checkout, ten customers.'),
     I('u5_auto', 'a car dealership: a bright showroom with six new cars on a shiny floor, sales desks with advisers, and behind it a repair workshop with cars on lifts, tool cabinets and mechanics in overalls.'),
     I('u5_mega', 'a shopping centre: a wide central gallery with skylight, plants and benches, many shops with full shelves on both sides, escalators, a food court with tables, about fifty visitors.'),
     I('u5_essence', 'a petrol station shop: shelves of snacks and drinks, refrigerated cabinets, a coffee corner, a cashier counter, customers, while cars refuel at the pumps under the open canopy.'),
     I('u5_agence', 'a real estate agency on the ground floor: four desks with advisers talking to clients, framed photographs of houses on the walls, a waiting area with armchairs and a meeting table.'),
     I('u5_banque', 'a bank branch on the ground floor: a marble floored hall with a wooden counter and three tellers, waiting armchairs, adviser offices with glass walls, and a strong room with a large round steel vault door.'),
     I('u5_marina', 'a marina: a clubhouse with a reception desk and lounge, a boat repair workshop with a hull on a cradle and mechanics, and racks of small boats.'),
     I('u5_voilerie7', 'a sailing boat workshop: a wooden hull under construction on a cradle, large white sails spread on a cutting floor, sewing machines, ropes, masts on racks, five craftsmen.')])
    job('04_bureaux', [
     I('u5_siege_n1', 'the top office floor of a company headquarters: open plan desks with computers and about thirty employees, glass meeting rooms, a big board room with a long table, a lounge with plants and a coffee bar.'),
     I('u5_labo', 'a research laboratory: white benches with microscopes, glassware and analysis machines, a clean room with glass walls, a fume hood row, a cold room, scientists in white coats, and an office area.'),
     I('u5_media', 'a television station: a news studio with a curved desk, cameras and lighting grid, a dark control room with a wall of screens, an editing room, make-up room and newsroom desks.'),
     I('u5_datacenter', 'a data centre: long parallel rows of black server racks with small blue lights, cold aisles, cable trays, cooling units, battery room, a control room with two operators, two technicians in the aisles.'),
     I('u5_logistique', 'a large logistics hub: a parcel sorting conveyor loop, high racks with pallets, packing stations, many forklifts, loading docks with lorries, about twenty workers in yellow vests, and an office corner.'),
     I('u5_btp', 'a construction company depot: a workshop with machines and tools, stacks of steel bars, cement bags and timber, an office with plans on a big table and engineers wearing white helmets.'),
     I('u5_siege_n2', 'the top office floor of a tall company headquarters: open plan desks with computers and employees, glass meeting rooms, an executive office and a board room with a long table.'),
     I('u5_tourtech7', 'the top office floor of a technology company tower: open plan desks with large screens and developers, glass meeting rooms, a game and lounge corner with plants.'),
     I('u5_stade', 'the full football stadium during a match: players on the pitch, seats full of spectators.'),
     I('u5_capitainerie7', 'a harbour master office: radio and radar screens, large map table, officers in navy blue, and a cafe room with tables on the ground floor.')])
    job('05_fermes', [
     I('u5_bergerie', 'a sheep barn: deep golden straw bedding, about forty white woolly sheep and lambs in wooden pens, hay racks full of hay, water troughs, a shepherd with a dog, and a shearing corner.'),
     I('u5_algues', 'a high-tech algae farm: inside the hall, green glass tube photobioreactors in rows, stainless steel harvest tanks, centrifuges and a drying line with technicians in white coats; outside, the same green raceway basins.'),
     I('u5_corps', 'a European grain farm barn: a green tractor, a seed drill, big bags of seed, sacks of grain, a workshop corner with tools, a grain pit with an auger going to the silos, two farmers.'),
     I('u5_chai', 'a winery: rows of oak barrels lying on racks, stainless steel tanks, a wine press, a bottling line, a tasting table with glasses, three wine makers.'),
     I('u5_hangar', 'an open farm hangar: round hay bales stacked high, a green tractor, a trailer, a plough, two farmers.'),
     I('u5_sechoir', 'a harvest drying barn: harvest hanging and lying on wooden drying racks in long rows, fans, crates, scales, three farm workers.'),
     I('u5_scierie', 'a sawmill: a log on a band saw carriage, conveyor with planks, stacks of fresh sawn timber, piles of sawdust, four workers with helmets and ear protection.'),
     I('u5_charbonnage', 'a coal power plant: inside the tall boiler building a huge boiler with pipes, a long blue steam turbine and generator in the turbine hall, coal conveyors from the black coal pile, control room with operators.'),
     I('u5_nucleaire7', 'a nuclear power plant: inside the domed reactor building the circular blue water reactor pool with a yellow crane above, inside the long hall a big steam turbine and generator, and a control room with operators.'),
     I('u5_port7', 'a container port: the same coloured containers, red cranes, and an open control office and a customs hall with workers.')])
