"""Prompts du site porcin v3 (extérieur) et des sprites d'objets (voiture, tonne à lisier, ouvrier, bac d'équarrissage). Le gabarit donne la géométrie, le texte la matière.
Pas d'animal, de véhicule ni de personne demandés dans la scène (sprites posés ensuite) ; interdits : texte, logo, marque."""
from prompts_fermes import TETE_EXT
SOL3 = (" The ground is a perfectly flat surface of zero thickness that stops sharply at the edge of the diamond: no soil cross-section, no earth layer, no thickness below the diamond edge. "
        "The grass is a natural olive-yellow-green turf, slightly dry, not too saturated. Realistic weathered materials, warm afternoon sunlight from the upper left, soft shadows to the lower right. "
        "Plain flat light grey background. No text, no logo, no lettering, no signs, no markings except plain white paint lines.")
PROMPT_EXT3 = TETE_EXT + (
    "Subject: an industrial pig farm seen from above. ONE single long low pig house in the middle of the plot: patinated red-brown brick walls, a real two-sided roof of grey corrugated fibre-cement sheets with a row of small ridge ventilation caps, "
    "dark double doors and small windows along the front long wall, and a big dark loading door above a RAISED concrete loading dock at the right part of the front wall (a flat-topped platform about 1.3 metres high with a plain VERTICAL front face, three steps at its left end and two black rubber bumpers: a platform, NOT a ramp). "
    "At the left end of the front wall, a small flat-roofed beige prefabricated staff office and changing-room cabin with one door and two windows, attached to the house. "
    "At the right end of the house stand exactly THREE IDENTICAL tall galvanized feed silos, all the same size, in one straight row side by side on a concrete pad, each linked to the house by a short inclined feed pipe. "
    "In front of the house: a dark asphalt access road with a dashed white centre line runs along the whole lower-left edge of the plot; "
    "asphalt aprons branch from it: a large one in front of the loading dock, a parking area with white lines on the left, a narrow lane along the right edge beside the silos, "
    "a pale concrete pad at the far left corner (empty, for waste bins), and a pale concrete pumping apron next to ONE round covered concrete slurry tank with a pump pipe. "
    "All other ground in front of the house is plain mown GRASS, nothing else. "
    "The whole upper part of the plot BEHIND the house is ONE LARGE open-air pig paddock of bare packed brown earth enclosed by a wooden post-and-rail fence, "
    "with a long open-sided roofed shelter, a dark mud wallow, and a long pale concrete pad carrying three steel feeding troughs with yellow feeders. "
    "The paddock and the whole plot are EMPTY of animals, vehicles, cars and people (they will be added later). No trees, no second building, no pond, no lagoon.") + SOL3
FOND = "Plain flat light grey background, soft contact shadow only directly under the object. No text, no logo, no lettering, no brand, no markings, no stickers."
TETE = "Transform this simple 3D template into a highly detailed photorealistic 3D game render, from exactly the same camera, isometric angle, proportions and layout. "
PROMPTS_OBJ = {
    'voiture_a': TETE + "Subject: a modern compact family hatchback car in metallic dark blue paint, one windscreen, tinted side windows, black tyres with alloy wheels, no logo, no badge, blank number plates. " + FOND,
    'voiture_b': TETE + "Subject: a modern compact family hatchback car in plain white paint, one windscreen, tinted side windows, black tyres with alloy wheels, no logo, no badge, blank number plates. " + FOND,
    'voiture_c': TETE + "Subject: a modern small estate car in plain silver-grey metallic paint, one windscreen, tinted side windows, black tyres with alloy wheels, no logo, no badge, blank number plates. " + FOND,
    'tonne_lisier': TETE + "Subject: an agricultural slurry tanker trailer with ONE axle and two big black tractor tyres, a horizontal cylindrical steel tank painted dark green, a round top hatch, a rear discharge pipe and a steel drawbar towards the front, weathered paint, no logo. " + FOND,
    'ouvrier': TETE + "Subject: one farm worker standing, wearing a blue work coverall, white rubber boots, a light cap and work gloves, realistic human proportions, same pose as the template. " + FOND,
    'ouvrier_marche': TETE + "Subject: one farm worker walking, wearing a white disposable hygiene coverall with a hood down, white rubber boots, realistic human proportions, same pose as the template. " + FOND,
    'ouvrier_orange': TETE + "Subject: one delivery driver standing, wearing an orange high-visibility vest over a grey work shirt, dark trousers and safety boots, realistic human proportions, same pose as the template. " + FOND,
    'bac_equarrissage': TETE + "Subject: a large dark green plastic wheeled waste container with a closed domed lid and a steel lifting ring on top, two small black wheels, weathered, plain, no markings. " + FOND,
}

# --- INTERIEUR v2 : coquille vide désencombrée (porcs, ouvriers = sprites posés ensuite)
from prompts_fermes import TETE_INT, FIN_INT
PROMPT_INT3 = TETE_INT.replace("The second reference image shows the exterior of the same building: use exactly the same wall material, wall colour and roof material. ", "") + (
    "Subject: the EMPTY interior of one long industrial pig house, cutaway view from above. The back walls are patinated red-brown brick, the same brick as the outside of the building; the front walls are cut down to a low brick kerb. "
    "Two rows of seven identical pig pens face each other across ONE wide central concrete feeding alley. Each pen is separated by low plain galvanized-steel solid partitions; the rear third of every pen has a dark concrete slatted floor, "
    "the rest of the pen is a pale smooth concrete floor; at the alley edge of every pen there is one long stainless-steel feed trough, and in the rear corner of every pen one small round stainless drinking bowl with blue water. "
    "At the right end there is an empty plain concrete loading area with two low galvanized sorting barriers, in front of the loading door opening in the low front kerb. "
    "Keep every object of the template at its place. There is NOTHING else: no animals, no people, no roof beams, no trusses, no overhead pipes, no cables, no posts, no yellow objects, no ramps, no extra equipment, no straw, no dirt, a clean realistic farm floor.") + FIN_INT
