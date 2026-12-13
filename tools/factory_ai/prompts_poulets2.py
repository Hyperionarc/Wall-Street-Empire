"""Prompt de l'extérieur de la ferme de poulets v2. Le texte décrit les matières ; la géométrie vient du gabarit (méthode alignée). Aucune poule, aucun véhicule demandés :
les poules et le camion sont des sprites posés ensuite."""
from prompts_fermes import TETE_EXT, SOL
PROMPT_EXT = TETE_EXT + (
    "Subject: a free-range poultry farm seen from above. ONE single long low industrial chicken house (light cream cladding walls, grey corrugated roof with a row of small ridge exhaust fans, "
    "dark double doors and small windows along the long side, a big dark loading door above a raised concrete loading dock with a short ramp) in the lower middle of the plot, with ONE tall galvanized feed silo at its left end "
    "linked to it by a feed conveyor tube; on the gravel yard in front: a few pallets stacked with cream-coloured egg crates, a small neat stack of round straw bales and one small round water tank; "
    "an access road entering from the right edge with a gate. "
    "The whole upper part and the right side of the plot, BEHIND the chicken house, is ONE LARGE open-air free-range paddock of fresh green GRASS (no gravel, no bare earth, no concrete) enclosed by a wooden post-and-rail fence, "
    "with a few low wooden hen shelters with dark roofs, round grey hanging feeders and round blue drinkers scattered on the grass. "
    "The paddock is EMPTY of animals (the hens will be added later). The scene contains NO animals at all, no vehicle, no tractor, no trailer, no second building, no trees, no people. ") + SOL
