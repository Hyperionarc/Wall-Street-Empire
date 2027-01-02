"""La vache de dos VALIDEE par Remy, seulement tournee a l'angle des barrieres (30 degres). Ne remplace rien : essais a lui montrer.  python vache_dos.py <graine>..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = open(ICI + '/vache2.py').read(); i, j = T.index("P = {'bro_ar'"), T.index('p1 = Flux2')
N = '''G3 = Image.open(ICI + '/pose/guides/deb_ar.png').convert('RGB')
Z = ' Same coat with the same brown and white patches, same head, same ears with yellow tags, same legs, same tail. Healthy dairy cow, straight back, full belly, natural anatomy. Real photograph, very long telephoto lens from far away, no perspective distortion, soft daylight, whole animal visible, plain flat grey studio background, no shadow, no straw, no fence, no text.'
P = {'dos_a': ('The cow of image 1, exactly the same animal, photographed from the camera angle of image 2: seen from behind and from above, her body goes diagonally from the lower left, rump, to the upper right, head.' + Z, [AR, G3]),
     'dos_b': ('Exactly the same cow as image 1, same three-quarter rear view, but turned so that her long side is more visible: her back line and the line of her feet rise gently to the right, parallel to each other.' + Z, [AR])}
'''
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/dos.jpg'), 'vache2.py', 'exec'))
