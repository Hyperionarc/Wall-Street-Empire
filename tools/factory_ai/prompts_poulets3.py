"""Prompt de l'extérieur de la ferme de poulets v3 : quai surélevé (pas de rampe), mangeoires et abreuvoirs ronds dans le parc d'herbe, aucun accessoire inutile. Pas de poule ni de véhicule demandés."""
from prompts_fermes import TETE_EXT, SOL
PROMPT_EXT3 = TETE_EXT + (
    "Subject: a free-range poultry farm seen from above. ONE single long low industrial chicken house (light cream cladding walls, grey corrugated roof with a row of small ridge exhaust fans, "
    "dark double doors and small windows along the long side) in the lower middle of the plot. Along its long front wall: a RAISED concrete loading dock, a flat-topped concrete platform about 1.3 metres high with a plain VERTICAL front face, "
    "a short flight of three concrete steps at its left end and two black rubber bumpers (it is a platform, NOT a ramp, NOT a slope), and the big dark loading door of the house opens onto the top of this platform. "
    "In front of the dock a plain gravel apron where a lorry will park later, and an access road entering from the right edge with a gate. At the left end of the house ONE tall galvanized feed silo on a small concrete pad, linked to the house by a feed conveyor tube. "
    "Nothing else on the yard: no pallets, no crates, no bales, no water tank, no vehicle, no tractor, no trailer. The rest of the lower plot is plain mown grass. "
    "The whole upper part and the right side of the plot, BEHIND the chicken house, is ONE LARGE open-air free-range paddock of fresh green GRASS (no gravel, no bare earth, no concrete) enclosed by a wooden post-and-rail fence. "
    "Scattered over the whole paddock: many round galvanized steel hanging pan feeders, each on a short post with a red hopper in the middle, two long galvanized steel feeding troughs on legs, "
    "round grey-and-blue drinkers, and a few low wooden hen shelters with dark roofs. "
    "The paddock is EMPTY of animals (the hens will be added later). The scene contains NO animals at all, no vehicle, no second building, no trees, no people. ") + SOL
