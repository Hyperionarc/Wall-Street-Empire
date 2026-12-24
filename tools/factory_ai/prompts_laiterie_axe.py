"""Prompts laiterie « dans l'axe » (ext v8 / int v9). Le gabarit donne la géométrie ; le texte donne la matière. Aucun animal/humain/véhicule dans la peinture."""
from prompts_fermes import TETE_EXT, TETE_INT, FIN_INT
from prompts_laiterie3 import SOL3

PROMPT_EXT_AXE = TETE_EXT + (
    "Subject: a real large modern dairy farm seen from above, exactly as laid out in the template. "
    "CENTRE and RIGHT: ONE single enormous, very long rectangular free-stall cow barn that also contains the milking parlour at its lower (front) end: light cream plastered walls, one continuous big grey corrugated two-sided roof with a row of small ridge vents along the ridge, "
    "a long row of dark window panels along its long side wall facing the yard, a dark double door on the long side wall near the front end where a fenced cow lane leaves, and on the front end wall a dark personnel door and a wide window band. "
    "From that side door a short fenced cow lane with a pale grooved concrete floor and galvanized tubular rails leads to a green steel gate opening into a fenced dirt paddock on the right with two grey concrete water troughs with blue water and two round galvanized hay-ring feeders. "
    "LEFT of the big barn, joined to the front corner of its west end: a lower white milk room with a pale grey gabled roof, a stainless steel chimney, a dark service door and one window band, and in front of it a flat pale concrete apron then the black asphalt farm road with a dashed centre line along the lower-left edge. "
    "UPPER-LEFT: THREE identical open-top concrete silage bunker silos side by side (NOT buildings, NO roof): low grey concrete walls, each filled to the top with silage under dark green plastic sheeting held down by rows of black tyres, the yellow-green cut face at the lower end of each; a gravel yard in front of them. "
    "LEFT: one cream machinery shed with a grey roof and one big dark door on the grass. A row of six small white plastic calf hutches at the lower right near the paddock. "
    "UPPER-RIGHT: one fenced dark brown slurry lagoon with grassy banks (only this one lagoon) next to a gravel yard. "
    "The whole picture is empty of living things and vehicles. No trees, no other building, no conical roof, no round tower, no tank lying on the ground.") + SOL3

PROMPT_INT_AXE = TETE_INT + (
    "Subject: the interior of a very large modern dairy farm, shown as a clean isometric cutaway with the same cream plastered back walls as the exterior reference. Keep EVERY element of the template exactly where it is, nothing added, nothing removed. "
    "ONE huge long rectangular building filling the picture: the upper part is the free-stall barn with FOUR long rows of empty concrete cubicles with galvanized tubular dividers and a thin bed of straw; each cubicle row faces a long GREEN painted steel feed barrier made of vertical bars, "
    "with a pale concrete feed table FILLED with golden hay along the barrier; between the cubicle rows are bare grey concrete alleys. Two wide concrete cross passages cut across the whole barn, each with a stainless water trough along its edge. "
    "At the end of the barn a wide cross alley then, in the SAME building at its lower end, the milking parlour: the alleys converge through a funnel of grey galvanized tubular rails onto the entry of ONE big ROTARY milking platform "
    "(a raised ring of grey steel with a lowered central pit, stainless guard rail all around with an opening at the entry and at the exit, a stainless milk-line ring, a central stainless column) at the lower-left. "
    "A fenced return lane of grooved concrete with a blue sorting gate runs from the platform exit along the left wall back up to the barn. Two small straw-bedded treatment pens with tubular rails to the right of the platform. A door in the right wall leads out. "
    "FAR LEFT, in a separate lower white room attached to the left wall, behind a low glazed partition: TWO big horizontal stainless-steel bulk milk tanks side by side, a technical cabinet and a cooling unit, stainless pipe from the parlour. "
    "Everything is EMPTY: no cows, no calves, no workers, no vehicles, no text, no signs. ") + FIN_INT
