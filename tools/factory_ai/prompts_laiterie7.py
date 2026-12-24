"""Prompts laiterie v7/v8 (plan large et circulable). Le gabarit donne la géométrie ; le texte donne la matière. Aucun animal/humain/véhicule dans la peinture."""
from prompts_fermes import TETE_EXT, TETE_INT, FIN_INT
from prompts_laiterie3 import SOL3

PROMPT_EXT7 = TETE_EXT + (
    "Subject: a real large modern dairy farm seen from above, exactly as laid out in the template. "
    "RIGHT and CENTRE: ONE huge free-stall cow barn, very long and very wide (light cream plastered walls, big grey corrugated two-sided roof with a row of small ridge vents along the ridge, "
    "long bands of green-grey windbreak netting along its long side wall, and on its end wall facing the yard THREE dark doors: a big central drive-through door and two smaller doors). "
    "Directly in front of the central door a short fenced cow lane with a pale grooved concrete floor and galvanized tubular rails, leading to a green steel double gate that opens into a fenced dirt paddock with two grey concrete water troughs with blue water and two round galvanized hay-ring feeders. "
    "LEFT of the big barn and joined to its end wall: a lower milking building with the same cream walls and grey gabled roof (NOT round, NOT conical), a long band of windows and a dark service door; "
    "attached to its left end a small WHITE milk room (low roof, one door, a stainless steel chimney) with a short stainless transfer pipe sticking out of its front wall, in front of it a clean flat pale concrete collection apron, empty. "
    "UPPER-LEFT: THREE identical open-top concrete silage bunker silos side by side (NOT buildings, NO roof): low grey concrete walls, each filled to the top with silage under dark green plastic sheeting held down by rows of black tyres, the yellow-green cut face at the lower end of each; a gravel yard in front of them. "
    "LEFT: one cream machinery shed with a grey roof and one big dark door on the gravel yard. A row of six small white plastic calf hutches near the road. "
    "UPPER-RIGHT behind the barn is not visible; UPPER-CENTRE: one fenced dark brown slurry lagoon with grassy banks (only this one lagoon). "
    "A black asphalt farm road with a dashed centre line runs along the lower-left edge of the plot. Plain mown grass elsewhere. "
    "The whole picture is empty of living things and vehicles. No trees, no other building, no conical roof, no round tower, no tank lying on the ground.") + SOL3

PROMPT_INT8 = TETE_INT + (
    "Subject: the interior of a very large modern dairy farm, shown as a clean isometric cutaway with the same cream plastered back walls as the exterior reference. Keep EVERY element of the template exactly where it is, nothing added, nothing removed. "
    "RIGHT, filling most of the picture: ONE huge free-stall barn with FOUR long rows of empty concrete cubicles with galvanized tubular dividers and a thin bed of straw; each cubicle row faces a long GREEN painted steel feed barrier made of vertical bars, "
    "with a pale concrete feed table FILLED with golden hay along the barrier; between the cubicle rows are bare grey concrete alleys. Two wide concrete cross passages cut across the whole barn, with a stainless water trough in the middle of each. "
    "At the barn's lower end a wide concrete cross alley runs along the barn end. "
    "LEFT: a lower milking building: a big ROTARY milking platform (a raised ring of grey steel with a lowered central pit, stainless guard rail all around with an opening at the entry and at the exit, a stainless milk-line ring, a central stainless column), "
    "a large fenced holding area with grey galvanized tubular rails and a pale concrete floor on its right, a narrow fenced entry lane to the platform, and a long fenced return lane of grooved concrete with a blue sorting gate leading back to the barn. "
    "FAR LEFT: the dairy room with TWO big horizontal stainless-steel bulk milk tanks side by side, glass level gauge on each front, stainless pipes from the parlour. "
    "Everything is EMPTY: no cows, no calves, no workers, no vehicles, no text, no signs. ") + FIN_INT
