"""Prompts de la laiterie v3 (extérieur, intérieur, ouvriers). Le gabarit donne la géométrie ; le texte donne la matière.
Aucun animal, aucun véhicule, aucune personne dans l'extérieur : ils sont posés ensuite (sprites isolés). Pas de cône, pas de citerne dehors."""
from prompts_fermes import TETE_EXT, TETE_INT, FIN_INT
SOL3 = (" The ground is a perfectly flat surface of zero thickness that stops sharply at the edge of the diamond: no soil cross-section, no earth layer, no thickness below the diamond edge. "
        "The grass is a natural olive-yellow-green turf, slightly dry. Realistic weathered materials, warm afternoon sunlight from the upper left, soft shadows to the lower right. "
        "Plain flat light grey background. No text, no logo, no lettering, no signs. NO animals, NO cows, NO people, NO vehicles, NO tractor, NO trailer anywhere in the image. ")

PROMPT_EXT3 = TETE_EXT + (
    "Subject: a real modern dairy farm seen from above, exactly as laid out in the template. "
    "RIGHT and CENTRE-RIGHT of the plot: ONE very long free-stall cow barn (light cream plastered walls, grey corrugated roof with a row of small ridge vents, a long band of green-grey windbreak netting along its long side, "
    "only two doors on its end wall facing the yard: one big dark central drive-through door and one small pedestrian door). "
    "CENTRE-LEFT: a smaller milking building built at a right angle to the barn, joined to its end so that the two form an L, with the same cream walls and the same grey roof (an ordinary two-sided gabled roof, NOT round, NOT conical), a dark cow exit door and a band of windows; "
    "attached to its left end a small WHITE milk room (low roof, one door, a louvre vent, a stainless steel chimney) with a short stainless steel transfer pipe sticking out of its front wall, and in front of it a clean flat pale concrete collection apron, empty. "
    "UPPER-LEFT: THREE identical open-top concrete silage bunker silos side by side (these are NOT buildings and have NO roof): low grey concrete walls, each filled to the top with silage under dark green plastic sheeting held down by rows of black tyres, the yellow-green cut face of the silage at the lower-left end of each. "
    "LOWER-LEFT beside the black asphalt road: a cream machinery shed with a grey roof and one big dark door, standing on a plain gravel yard that also lies in front of the silos. "
    "Next to the milk building a neat pyramid of round straw bales (5 at the bottom, 4 above, 3 on top). A row of six small white plastic calf hutches in front of the barn end. "
    "FAR LOWER-RIGHT: one fenced dark brown slurry lagoon with grassy banks and a short pipe from the barn end wall (only this one lagoon in the whole picture). "
    "A black asphalt farm road with a dashed centre line runs along the lower-left edge of the plot. "
    "The upper part of the plot behind the buildings is ONE LARGE green grass pasture enclosed by a wooden post-and-rail fence, plain mown grass, containing only three separate small grey concrete water troughs (each one a single rectangular basin with blue water) "
    "and three round galvanized hay-ring feeders each holding a round bale, plus a small concrete holding pen next to the milking building. No ponds in the pasture. "
    "The whole picture is empty of living things and vehicles. No trees, no other building, no conical roof, no round tower, no tank lying on the ground.") + SOL3

PROMPT_EXT3B = TETE_EXT + (
    "Subject: a real modern dairy farm seen from above, built as an L-shape around a grass paddock. "
    "ONE very long free-stall cow barn on the right (light cream walls, grey corrugated roof with a row of small ridge vents, a long band of green-grey windbreak netting along its long side, "
    "only two doors on its end wall facing the yard: one big dark central drive-through door and one small pedestrian door). "
    "At the left end of the barn, perpendicular to it, a smaller milking building with the same cream walls and the same grey roof (a normal gabled roof, NOT round, NOT conical) with a dark cow exit door and a band of windows; "
    "attached to its left end a small white milk room (low roof, one door, a louvre vent, a stainless steel chimney) with a small stainless steel transfer pipe sticking out of its front wall. "
    "In front of the milk room a clean flat concrete collection apron, empty. "
    "At the far left, THREE identical parallel concrete silage clamps: long OPEN-TOP bunkers with low grey concrete walls (they are NOT buildings and have NO roof), "
    "filled with silage under dark green plastic sheets held down by rows of black tyres, the yellow-green cut face towards the yard; in front of them a gravel yard; "
    "at the lower left corner next to the road ONE small cream machinery shed with a grey roof and one big dark door. "
    "Next to the milk building a neat pyramid of round straw bales (5 at the bottom, 4 above, 3 on top). A row of six small white plastic calf hutches in the yard between the milk apron and the barn. "
    "At the lower right a fenced dark brown slurry lagoon with grassy banks, fed by a short pipe from the barn end wall: the ONLY pond in the whole picture. "
    "A black asphalt farm road with a dashed centre line runs along the lower-left edge of the plot. "
    "The whole upper part of the plot, behind the buildings, is ONE LARGE plain green grass pasture enclosed by a wooden post-and-rail fence, "
    "with only three separate small grey concrete water troughs (one single rectangular basin each, blue water) and three round galvanized hay-ring feeders each holding a round bale; a small concrete holding pen next to the milking building. "
    "Nothing else on the pasture: no ponds, no animals. No trees, no other building, no conical roof, no round tower, no tank lying on the ground.") + SOL3

# ---------- sprites isolés (cf. scenes_objets_laiterie3.py) : même pose que le gabarit, fond gris uni
TETE_OBJ = "Transform this simple 3D template into a highly detailed photorealistic 3D game render, from exactly the same camera, isometric angle, proportions and pose. "
FOND_OBJ = "Plain flat light grey background, soft contact shadow only directly under the subject. Exactly ONE subject, nothing else in the image. No text, no logo, no lettering, no brand, no markings, no stickers."
VACHE = ("Subject: ONE healthy adult Holstein dairy cow standing calmly on all four legs with its head up, black-and-white coat with clean irregular patches, pink udder, a plain ear tag-free head, "
         "four clearly separated legs with dark hooves, natural anatomy, {vue} ")
PROMPTS_OBJ = {
    'vache_face': TETE_OBJ + VACHE.format(vue="seen from the front, head and face clearly visible, both eyes, ears and muzzle, two front legs visible. ") + FOND_OBJ,
    'vache_dos': TETE_OBJ + VACHE.format(vue="seen from directly behind, rump, tail hanging, pink udder and the two hind legs visible, the head is turned away from the camera. ") + FOND_OBJ,
    'vache_dos34': TETE_OBJ + VACHE.format(vue="seen from the rear three-quarter, rump and tail and udder visible, the head faces away towards the upper left. ") + FOND_OBJ,
    'ouvrier_traire': TETE_OBJ + "Subject: ONE dairy farm worker in a blue work coverall, white rubber boots and a white cap, bent forward, wearing a round white cap (rounded, not flat), both hands holding a blue milking cluster at hip height, realistic human proportions, five fingers, same pose as the template. " + FOND_OBJ,
    'ouvrier_tablette': TETE_OBJ + "Subject: ONE dairy farm worker standing in a clean blue work coverall with white rubber boots and white cap, looking down at a black tablet held against the chest with both hands, two complete legs, realistic human proportions, same pose as the template. " + FOND_OBJ,
    'ouvrier_jauge': TETE_OBJ + "Subject: ONE dairy farm worker in a blue work coverall, white boots and a white cap, standing, the left arm raised pointing at something above, the right arm down, both boots standing directly on the ground (no block, no platform under the feet), realistic human proportions, same pose as the template. " + FOND_OBJ,
    'ouvrier_marche': TETE_OBJ + "Subject: ONE farm worker walking, blue work coverall, white rubber boots, grey cap, arms swinging, two complete legs with both boots visible, realistic human proportions, same pose as the template. " + FOND_OBJ,
}


# ---------- INTÉRIEUR : coupe isométrique assumée (toit et murs avant retirés, murs arrière pleine hauteur). Vivants posés ensuite (sprites) : le prompt n'en demande AUCUN.
PROMPT_INT3 = TETE_INT + (
    "Subject: the interior of a modern dairy farm, shown as a clean isometric cutaway with the same cream plastered back walls as the exterior reference. Keep every element of the template exactly where it is. "
    "The long cow barn (right): a bare concrete floor, in the middle a wide earthen feed alley between two long GREEN painted steel feed barriers made of vertical bars, "
    "and along each barrier a pale concrete feed trough FILLED with golden hay in visible heaps; behind each barrier a concrete lane and a row of empty cow cubicles with a thin bed of straw. "
    "The milking building (middle): a big ROTARY milking platform, a raised ring of grey steel around a lowered central pit, stainless-steel guard rail all around, "
    "a stainless milk-line ring above the pit with BLUE milking arms hanging from it, a central stainless column, pale tiled floor. "
    "The dairy room (left): TWO big horizontal stainless-steel bulk milk tanks side by side, each with a glass level gauge on its front, stainless milk pipes coming from the parlour into the tanks. "
    "Everything is EMPTY: no cows, no calves, no workers, no vehicles, no text, no signs. ") + FIN_INT

PROMPT_INT3B = TETE_INT + (
    "Subject: the interior of a modern dairy farm, shown as a clean isometric cutaway with cream plastered back walls. Reproduce the template exactly: same walls, same layout, same positions, nothing added, nothing removed. "
    "Right, filling most of the picture: ONE very long cow barn with a tall back wall along its whole length. Along the whole length, on both outer sides, a row of dozens of empty concrete cubicle stalls with grey steel dividers and a thin bed of straw. "
    "In the middle of the barn a wide brown earthen feed alley between two long GREEN painted steel feed barriers made of vertical bars; along each barrier a pale concrete feed trough FILLED with golden hay in visible heaps. "
    "Left of the barn: the milking hall with exactly ONE rotary milking platform (a raised ring of grey steel with a lowered central pit, stainless guard rail, a stainless milk-line ring with BLUE milking arms, a central column) and an empty pale tiled floor around it; there is no second platform anywhere. "
    "Far left: the dairy room with TWO horizontal stainless-steel bulk milk tanks side by side, glass level gauge on each front, stainless pipes from the parlour. "
    "Everything is EMPTY: no cows, no calves, no workers, no vehicles, no text, no signs. ") + FIN_INT


# ---------- v5/v6 : ouvriers en action avec outil (cf. scenes_objets_laiterie5.py)
_OUV = "Subject: ONE dairy farm worker in a clean blue work coverall, white rubber boots and a white cap, realistic human proportions, five fingers, both boots standing directly on the ground, same pose as the template. "
PROMPTS_OBJ.update({
    'ouvrier_brouette': TETE_OBJ + _OUV + "He pushes a galvanized steel wheelbarrow heaped with golden hay, gripping both handles, one black rubber wheel at the front. " + FOND_OBJ,
    'ouvrier_racloir': TETE_OBJ + _OUV + "He pushes a long wooden-handled floor scraper with a wide black rubber blade along the ground to scrape slurry, both hands on the handle. " + FOND_OBJ,
    'ouvrier_berger': TETE_OBJ + _OUV + "He walks calmly while holding a thin wooden stick in the right hand pointing low to the ground, to guide cattle. " + FOND_OBJ,
    'ouvrier_tuyau': TETE_OBJ + _OUV + "He holds the stainless steel coupling end of a thick black flexible milk hose with both hands, the hose hanging to the ground. " + FOND_OBJ,
    'ouvrier_spray': TETE_OBJ + _OUV + "He is bending forward seen from behind, the right hand holding a small white teat-dip spray bottle forward. " + FOND_OBJ,
})
