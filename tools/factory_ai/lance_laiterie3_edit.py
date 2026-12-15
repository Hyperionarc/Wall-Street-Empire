"""Édition FLUX de l'extérieur retenu (601 sans vivants) : corrige silos/hangar/abreuvoirs. PRIO=335 python3 lance_laiterie3_edit.py seed ..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from file_job import depose
T4 = os.path.join(ICI, 'travail', 'v4')
P = ("Edit this isometric 3D farm render: keep the camera, the plot outline, the grey background, the long cream cow barn with grey roof at the right, the milking building and white milk room, "
     "the concrete apron, the six white calf hutches, the lagoon (keep it dark brown slurry, not blue), the road and the fence exactly as they are. Change only these things. "
     "1) The two gabled-roof buildings at the upper left become exactly THREE (not four, not two) identical parallel open-top concrete silage clamps of the same length (long low grey concrete walls, NO roof, they are not buildings), "
     "each filled with silage under a dark green plastic sheet weighed down by rows of black tyres, with the yellow-green cut face towards the yard, side by side with equal spacing. "
     "2) The grey concrete box with two arches at the far left becomes ONE small cream machinery shed with a grey gabled roof and one big dark door. "
     "3) In the grass pasture put exactly three small separate grey concrete water troughs (one rectangular basin each with blue water) and three round galvanized hay-ring feeders each holding a round straw bale; remove the three-basin trough and any pond other than the lagoon. "
     "4) Remove the cow and any tractor or animal. Keep it photorealistic, clean, no text, no logo.")
if __name__ == '__main__':
    prio = int(os.environ.get('PRIO', '335')); ref = os.path.join(T4, 'ext_ref_601.png')
    for sd in sys.argv[1:]:
        depose(prio, f'laiterie_v3_ext_{sd}', P, int(sd), 1024, 640, os.path.join('/home/user/U2/tools/factory_ai/travail/v2/out', f'laiterie_v3_ext_{sd}.png'), [ref]); prio += 1
