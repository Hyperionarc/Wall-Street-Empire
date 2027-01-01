# Photos de produits du jeu (FLUX.2 klein 4B, Apache 2.0) : même moteur que flux_interieurs.py, un seul objet par image, sans marque ni texte.
#   /root/imggen/venv/bin/python flux_produits.py <dossier> [<produit>:<graine>[:<côté>] …]   (sans argument : toute la liste)
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import flux_interieurs as F
# Style des photos déjà en jeu (assets/guide_hd) : fond studio gris clair uni, lumière douce, un seul sujet centré.
STYLE = ('Professional studio product photograph, centred, the whole subject visible with a margin around it, on a plain seamless light cool grey studio background, soft even light from the upper left, '
         'soft contact shadow, realistic materials and fine texture, sharp focus, plain unbranded, absolutely no text, no letters, no label, no logo, no people.')
DECOR = ('Professional architecture photograph, three-quarter view, the whole house visible and centred, sunny morning light, realistic materials, sharp focus, absolutely no text, no letters, no logo, no people, no vehicles.')   # maisons : vrai décor, pas le fond de studio
OBJ = {   # produits et matières sans photo
 'eggs': 'An open plain grey cardboard egg box holding six brown eggs',
 'chicken': 'A whole raw plucked chicken ready to cook lying on a wooden board with a sprig of thyme',
 'lambmeat': 'A raw rack of lamb with clean rib bones lying on a wooden board with a sprig of rosemary',
 'porkmeat': 'Three raw pink pork chops with a rim of white fat lying on a wooden board',
 'sausage': 'A dry cured French saucisson with white bloom, half sliced, on a wooden board with five slices',
 'tablewine': 'A dark green glass bottle of red wine without any label and a stemmed glass half filled with red wine',
 'grandcru': 'An old dusty dark wine bottle without any label sealed with red wax, lying in an open wooden box filled with straw',
 'tableoil': 'A clear glass bottle of golden sunflower cooking oil without any label with a cork, and a small bowl of oil',
 'biofuel': 'A green plastic fuel jerrycan with a black spout, completely blank',
 'grapes': 'A large bunch of dark purple grapes with two green vine leaves',
 'corn': 'Two fresh yellow corn cobs with green husks pulled back',
 'rapeseed': 'A small glass bowl full of very tiny round dark brown seeds like poppy seeds, next to a small branch of bright yellow rapeseed flowers',
 'egg': 'A large grey cardboard egg tray holding thirty brown eggs in neat rows',
 'wine': 'A large oak wine barrel with dark iron hoops lying on its side on a wooden cradle, next to it a glass carafe full of red wine',
 'cpu': 'A single computer processor chip, square green substrate with a plain blank brushed metal lid, seen from above at an angle',
 'dram': 'One computer memory module lying horizontally: a long thin horizontal green circuit board, eight identical black square chips in one horizontal row, and a continuous row of small gold contacts along the whole long bottom edge with one small notch, nothing printed on it',
 'gpu': 'A single computer graphics card lying flat, seen from above at an angle: a long flat rectangular dark grey card with two round black fans side by side on its face, a thin green circuit board edge with gold contacts and a metal bracket at one end',
 'cookoil': 'A large square tin canister for cooking oil, plain blank golden metal with a handle on top and a red cap, next to a glass jug full of golden vegetable oil',
 'biodiesel': 'A laboratory glass flask full of clear yellow green biodiesel next to a small pile of yellow rapeseed flowers',
 'basic': 'An open wooden crate filled with simple groceries: a loaf of bread, apples, potatoes and a glass bottle of milk',
 'std': 'A neat stack of four plain brown cardboard boxes of different sizes, completely blank',
 'lux': 'An elegant closed black gift box with a gold satin ribbon bow',
 # photos à refaire : silhouette ou étiquette rappelant une marque, pseudo-texte, sujet faux
 'car_alu': 'A modern silver aluminium five-door family saloon car of an imaginary make, tall practical shape, narrow horizontal headlights, plain smooth closed front panel without grille and without emblem, side view',
 'smartwatch': 'A round smartwatch with a black rubber strap and a dark screen showing only a simple green circle',
 'soda': 'A clear straight glass bottle of orange soda with a plain silver cap next to a blank silver can',
 'lube': 'A plain grey plastic motor oil can with a black cap next to a small steel dish of golden oil, completely blank',
 'hygiene': 'A neat stack of white disposable baby diapers with elastic leg cuffs and blue fastening tabs, one diaper unfolded in front, next to a blank white soft pack of baby wipes',
 'petfood': 'A steel pet bowl filled with brown dry kibble, a few pieces spilled in front',
 'obesity': 'A white blank medicine bottle lying open with small round yellow tablets spilled in front',
 'whisky': 'A square cut crystal decanter of amber whisky with a glass stopper next to a crystal tumbler',
 'spirits': 'A tall clear glass bottle completely full of water-clear transparent vodka with a silver cap, without any label, next to two small shot glasses full of the same clear liquid, with two ice cubes',
 'sugar': 'A bundle of cut sugar cane stalks, thick yellow green segmented canes tied with a rope, with cut ends visible',
 'wool': 'A big soft heap of raw cream coloured sheep wool fleece in a wicker basket',
 'sweater': 'A folded thick knitted wool sweater in burgundy red with visible cable pattern',
 'jacket': 'A dark blue long-sleeved bomber jacket with a full zip and ribbed cuffs, front view, both long sleeves hanging down, plain fabric, laid flat',
 'house_concrete': 'Close view filling the frame of a modern two-storey family house with large plain walls of smooth light grey exposed concrete with a flat roof, large windows, a terrace and a green lawn, trees behind it, blue sky with a few clouds',
 'house_wood': 'A timber frame family house under construction, finished skeleton of pale blond wooden studs and a pitched roof made of wooden trusses, standing on a clean concrete slab, green lawn and trees around, blue sky with a few clouds',
 'battery': 'An open battery module: a transparent tray holding neat rows of identical cylindrical battery cells with green sleeves, copper connecting bars on top, one red and one black terminal',
 'algae': 'A glass bowl full of fine dark green algae powder next to a glass flask of bright green liquid',
 'beef': 'A large raw hind quarter of beef, deep red meat with white fat, lying on a stainless steel tray',
 'pork': 'A long raw pork loin with a row of rib bones and a layer of pale pink skin and fat, lying on a stainless steel tray',
 'poultry': 'Four whole raw plucked chickens in a row on a stainless steel tray',
 'lamb': 'A whole raw leg of lamb and a raw lamb shoulder lying on a stainless steel tray',
 'leather': 'A stack of three raw untanned pale cream cow hides with irregular edges and some short brown and white hair left on the surface',
 # deuxième série : anciennes photos au sujet faux, au faux texte ou rappelant une marque
 'hardware': 'Steel construction hardware laid out neatly: four L-shaped angle brackets with round holes, and a tidy pile of hexagonal bolts, nuts and washers in front',
 'rubber': 'A stack of thick wrinkled translucent honey amber sheets of raw natural rubber latex, soft and flexible with a waffle texture, edges drooping, next to a small metal cup full of white liquid latex',
 'concrete': 'A stack of three smooth light grey precast concrete slabs with steel reinforcement bars sticking out of the ends',
 'screen': 'A bare liquid crystal display panel module lying flat, seen from above at an angle: a thin dark glass sheet with a narrow metal edge, a green driver circuit strip along one long side and two orange flat ribbon cables, switched off',
 'case': 'An empty aluminium enclosure for an electronic device, opened in two halves, clean machined edges and screw holes',
 'gravel': 'A heap of grey crushed stone gravel, clearly visible angular stones of two to three centimetres',
 'sand': 'A heap of fine pale beige sand',
 'stud': 'A neat rectangular stack of long straight sawn pale pine timber beams, all parallel and aligned, square cut ends facing the viewer',
 'ingot': 'Four gold bars stacked in a small pyramid, smooth plain surfaces',
 'antibio': 'Two blister packs of red and white capsules next to a blank white cardboard box',
 'cough': 'A brown glass bottle of medicine syrup with a white cap, completely blank, next to a small transparent measuring cup half full of red syrup',
 'foam': 'Three thick blocks of soft yellow upholstery foam stacked, porous open cell texture visible',
 'led': 'Three LED light bulbs with white frosted domes and metal screw bases, one of them lit',
 'console': 'An original video game console shaped like a low rounded cylinder in matte sand beige, and in front of it one sand beige game controller shaped like a wide flat oval disc with one round thumb pad on the left and two round orange buttons on the right',
 'phone': 'One modern smartphone with softly squared corners seen from the front at a slight angle, full screen from edge to edge with a simple abstract teal and violet gradient, a single tiny round camera hole centred at the top of the screen',
 'toothpaste': 'A blank white toothpaste tube with a blue cap next to a toothbrush with a stripe of white toothpaste on it',
 'paint': 'An open metal paint can full of glossy blue paint with a wide paintbrush resting on top, completely blank can',
 'microwave': 'A modern stainless steel microwave oven with a dark glass door and two round knobs, completely blank',
 'fridge': 'A tall modern stainless steel refrigerator, one large door above and one freezer drawer below, both closed, two long vertical and horizontal bar handles, plain smooth blank surface',
 'camera': 'A black digital camera with a large lens and a smooth plain body, no markings',
 'powertools': 'One green and black cordless drill standing upright on its battery, next to an open small case of drill bits, smooth plain plastic without any sticker or writing',
 'utensils': 'A grey ceramic pot holding four separate kitchen utensils standing upright: a wooden spoon, a steel ladle, a steel whisk and a black slotted turner',
 'magnet': 'A classic red horseshoe magnet with two bare steel tips, standing upright, a cluster of steel paper clips hanging from the two tips',
 'chocolate': 'A bar of dark chocolate partly broken into squares, next to one open cocoa pod showing white cocoa beans inside',
 'biscuits': 'A stack of golden butter biscuits with scalloped edges and two chocolate chip cookies leaning on it',
 'motor': 'An industrial electric motor seen from three quarters: long horizontal cylindrical blue cast iron body with long straight cooling fins along its length, a square terminal box on top, two mounting feet below and a steel shaft sticking out of the front',
 'lamp': 'A modern desk lamp with a black metal arm and a round lit shade',
 'mattress': 'A single thick white quilted mattress lying flat, three-quarter view, complete and intact, neat piping along the edges and side handles',
 'phosphate': 'A few large compact pale beige grey sedimentary rock chunks with fine layers, dusty surface',
 'chrome': 'A rough chunk of silvery black metallic chromite ore with shiny facets',
 'pv': 'Three separate thin square dark blue photovoltaic solar cells with fine silver lines and cut corners, unframed, overlapping each other like cards, lying flat',
 'ceramic': 'A stack of white and terracotta ceramic tiles with one glazed blue tile in front',
 'car': 'A small bright blue five-door city car of an imaginary make, rounded friendly shape, plain smooth closed front without grille and without emblem, three-quarter front view',
 'scooter': 'A modern angular electric city scooter of an imaginary make, matte grey and white body with sharp flat panels, black seat, thin horizontal headlight, side view',
 'hero_phone': 'Cinematic dark studio product shot: one modern smartphone floating at an angle above a glossy black surface, edge to edge screen with a teal and violet abstract glow, a single tiny round camera hole centred at the top of the screen, soft rim light, plain blank',
}
if __name__ == '__main__':
    out, args = sys.argv[1], ['flux_produits.py', sys.argv[1]]
    for a in sys.argv[2:] or [k + ':42' for k in OBJ]:
        q = a.split(':'); k, g, c = q[0], q[1], q[2] if len(q) > 2 else '512'
        n = 'prod_' + k; F.SC[n] = (None, OBJ[k] + '. ' + ('Realistic materials, sharp focus, absolutely no text, no letters, no logo, no people.' if k.startswith('hero_') else DECOR if k.startswith('house_') else STYLE)); F.BRUT += (n,)
        args.append(f'{n}:{g}:{c}' if 'x' in c else f'{n}:{g}:{c}x{c}')   # côté (512) ou format (1280x720, grand visuel de révélation)
    F.principal(args)
