"""La vache de dos VALIDEE par Remy, seulement tournee a l'angle des barrieres (30 degres). Ne remplace rien : essais a lui montrer.  python vache_dos.py <graine>..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = open(ICI + '/vache2.py').read(); i, j = T.index("P = {'dos_c': ('Turn the simple 3D cow of image 1 into a real photograph. Keep exactly the body direction, the outline, the leg positions and the high camera angle of image 1. The animal is the cow of image 2, seen from behind: same brown and white patches, same white face and ears with yellow tags, same white legs, same tail with a white tuft, small pink udder between the hind legs.' + Z, [G3, AR]),
     'dos_d': ('Image 1 gives the pose, the body direction and the camera angle. Image 2 gives the animal. Real photograph of the cow of image 2 in exactly the pose, outline and camera angle of image 1, seen from behind and above, back line straight.' + Z, [G3, AR, AV])}
'''
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/dos.jpg'), 'vache2.py', 'exec'))
