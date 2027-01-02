"""Vache unique au BON ANGLE : la pose et l'angle viennent d'un guide 3D pris avec la camera de la ferme, la robe et le realisme de la vache validee.
python vache3.py <graine>...   (sur le Mac, a cote de vache2.py ; lit pose/guides/)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = open(ICI + '/vache2.py').read(); i, j = T.index("P = {'bro_ar'"), T.index('p1 = Flux2')
N = '''g = lambda n: Image.open(ICI + '/pose/guides/%s.png' % n).convert('RGB')
K = ('Turn the simple 3D model of image 1 into a real photograph of a living cow. Keep exactly the pose, the body direction, the outline, the leg positions and the high camera angle of image 1. %s The coat is that of the cow of image 2: chestnut brown with large white patches, white legs, white face, brown ears with yellow tags. '
     'Healthy adult dairy cow with natural anatomy: straight back without hump, full rounded belly, broad rounded hips, strong thighs, short glossy hair, normal cow head of natural size, dark hooves. Telephoto lens without perspective distortion, soft daylight, whole animal visible, plain flat grey studio background, no shadow, no straw, no grass, no fence, no text.')
P = {'n_deb_ar': (K % 'She stands still, seen from behind, rump toward the camera on the left, head far away on the right. Long tail hanging straight down with a white tuft, pink udder small between the hind legs.', [g('deb_ar'), AV]),
     'n_bro_ar': (K % 'She is eating, seen from behind, rump toward the camera on the left, neck lowered far away on the right. Long tail hanging straight down with a white tuft, pink udder small between the hind legs.', [g('bro_ar'), AV]),
     'n_cou_ar': (K % 'She is lying down and resting on her belly with folded legs, seen from behind, rump toward the camera on the left, head raised far away on the right.', [g('cou_ar'), AV]),
     'n_cou_av': (K % 'She is lying down and resting on her belly with folded legs, seen from the front side, head raised on the right.', [g('cou_av'), AV])}
'''
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/vache3.jpg'), 'vache2.py', 'exec'))
