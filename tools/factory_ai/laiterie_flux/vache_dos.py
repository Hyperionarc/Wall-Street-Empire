"""La vache de dos VALIDEE par Remy, tournee a l'angle des barrieres (pose du guide 3D, animal de la photo). Ne remplace rien : essais a lui montrer.  python vache_dos.py <graine>..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = open(ICI + '/vache2.py').read(); i, j = T.index("P = {'bro_ar'"), T.index('p1 = Flux2')
N = '''G3 = Image.open(ICI + '/pose/guides/deb_ar.png').convert('RGB')
Z = ' Healthy dairy cow with natural anatomy: back perfectly straight and level from shoulders to rump, rump not raised, full belly, normal cow head. Real photograph, very long telephoto lens from far away, no perspective distortion, soft daylight, whole animal visible, plain flat grey studio background, no shadow, no straw, no fence, no text.'
P = {'dos_c': ('Turn the simple 3D cow of image 1 into a real photograph. Keep exactly the body direction, the outline, the leg positions and the high camera angle of image 1. The animal is the cow of image 2, seen from behind: same brown and white patches, same white face and ears with yellow tags, same white legs, same tail with a white tuft, small pink udder between the hind legs.' + Z, [G3, AR]),
     'dos_d': ('Image 1 gives the pose, the body direction and the camera angle. Image 2 gives the animal. Real photograph of the cow of image 2 in exactly the pose, outline and camera angle of image 1, seen from behind and above.' + Z, [G3, AR, AV])}
'''
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/dos.jpg'), 'vache2.py', 'exec'))
