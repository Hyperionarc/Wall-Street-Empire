"""Prompts des fermes (extérieur / intérieur). Chaque phrase d'équipement vient du dossier de conception (dossiers_fermes.py) : même liste dans les deux vues."""
TETE_EXT = ("Transform this simple 3D layout template into a highly detailed photorealistic 3D game render, from exactly the same camera, the same isometric angle, "
            "the same diamond-shaped ground footprint, the same building positions, sizes and proportions. Keep every object of the template at its place. ")
SOL = (" The ground is a perfectly flat surface of zero thickness that stops sharply at the edge of the diamond: no soil cross-section, no earth layer, no thickness below the diamond edge. "
       "The grass is a natural olive-yellow-green turf, slightly dry, not too saturated. Leave the gravel yard and the loading dock area EMPTY: no vehicles, no tractor, no trailer. "
       "Realistic weathered materials, warm afternoon sunlight from the upper left, soft shadows to the lower right. Plain flat light grey background. No text, no logo, no lettering, no signs.")
TETE_INT = ("Transform this simple 3D cutaway template into a highly detailed photorealistic 3D game render of the INTERIOR of a farm building, isometric cutaway view: "
            "roof and front walls removed, back walls and floor visible, from exactly the same camera, the same layout, the same equipment positions and proportions. "
            "The second reference image shows the exterior of the same building: use exactly the same wall material, wall colour and roof material. ")
FIN_INT = " Realistic lighting, soft daylight through the opened roof from the upper left, crisp details, clean cutaway edges, the cutaway floats on a plain flat light grey background with NO cast shadow on the background. No text, no logo, no lettering."
PROMPTS = {
 'cochons_ext': TETE_EXT + ("Subject: a modern pig farm with ONE single long low pig house with a real two-sided roof of grey corrugated fibre-cement sheets with ridge ventilation, patinated brick walls with lighter panels, "
    "dark double doors and small windows along the long side, two or three small irregular concrete and packed-earth courtyards near the doors with several large clearly visible pigs of mixed coats (pink, reddish-brown, white with black patches) lying and standing in loose groups and a few alone, and low fences, "
    "three tall galvanized silos (two for grain, one for feed) linked to the building by visible inclined screw conveyors and feed pipes, a raised concrete loading dock with a loading ramp, "
    "a gravel and concrete yard with an access road entering from the right edge of the plot with a gate, a round concrete slurry tank with a pipe running to the barn (no pond, no lagoon), an open steel canopy shelter on the gravel storing round straw bales on the ground, a small clump of trees in the top corner. ") + SOL,
 'cochons_int': TETE_INT + ("Subject: interior of the single long pig house: two rows of pens with slatted concrete floors and low partitions, a central concrete feeding alley, a visible line of stainless steel feed troughs "
    "with yellow automatic feeders, an overhead feed pipe line coming from the silos, water drinker lines along the back wall, roof trusses and ventilation ducts, a worker in blue overalls standing in the alley, "
    "large clearly visible pigs of mixed coats (pink, reddish-brown, white with black patches) in moderate numbers in irregular groups, some lying, some eating, sharp detail. At the front cut edge, near the right end, an open door between two dark door posts and the same raised concrete loading dock with its ramp as in the exterior reference. ") + FIN_INT,
 'poulets_ext': TETE_EXT + ("Subject: a poultry farm with TWO long industrial chicken houses side by side, light cream cladding walls, grey corrugated roofs with ridge exhaust fans, dark doors and small vents, "
    "two tall feed silos at the end of the houses linked by feed conveyor tubes, a raised loading dock with ramp, a large gravel yard with an access road and gate on the right edge, a small water tank, a fence. ") + SOL,
 'poulets_int': TETE_INT + ("Subject: interior of one long industrial chicken house on a straw litter floor: long lines of round pan feeders on chains, lines of blue water drinker pipes, a central block of wooden laying nests "
    "and nest boxes along the wall, perches, ventilation fans in the roof, a feed conveyor from the silos, a worker in overalls, many white and brown hens in loose groups. ") + FIN_INT,
 'bovins_ext': TETE_EXT + ("Subject: a dairy cattle farm: one large cattle barn (free-stall house) with brown timber and metal cladding and a big grey roof with ridge opening, a lower milking parlour wing at one end "
    "with a stainless steel milk tank outside and a raised loading dock, a fenced concrete exercise yard with black and white cows, a stack of round straw bales and a forage silo, a long bunker silo covered with black plastic sheet, "
    "a gravel yard with an access road and gate on the right edge. ") + SOL,
 'bovins_int': TETE_INT + ("Subject: interior of the dairy cattle barn with its milking parlour wing: rows of cow cubicles with steel loops, scraped concrete alleys with an automatic scraper, a feeding table with steel round bale "
    "feeders holding round straw bales, the herringbone milking parlour with raised milking platforms and stalls and a big stainless steel milk tank, workers in overalls, black and white cows in moderate numbers, some lying in cubicles. ") + FIN_INT,
}
