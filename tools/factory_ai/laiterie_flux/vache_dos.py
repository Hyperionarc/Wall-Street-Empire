"""La vache de dos VALIDEE par Remy, tournee a l'angle des barrieres (pose du guide 3D, animal de la photo). Ne remplace rien : essais a lui montrer.  python vache_dos.py <graine>..."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); T = open(ICI + '/vache2.py').read(); i, j = T.index("P = {'bro_ar'"), T.index('p1 = Flux2')
N = '''G3 = Image.open(ICI + '/pose/guides/deb_ar.png').convert('RGB')
Z = ' Healthy dairy cow with natural anatomy: back perfectly straight and level from shoulders to rump, rump not raised, full belly, normal cow head. Real photograph, very long telephoto lens from far away, no perspective distortion, soft daylight, whole animal visible, plain flat grey studio background, no shadow, no straw, no fence, no text.'
P = {'dos_e': ('The same cow as in the image, now standing in side profile, its whole body pointing to the right, turned slightly away from the camera so that we see its full right flank and a little of its rump, head turned away to the right. All four hooves almost on one horizontal line, level horizontal back. Camera high above, looking down. Same brown and white patches, same white face, yellow ear tags, white legs, white tail tuft, pink udder.' + Z, [AR]),
     'dos_f': ('Side view of this exact cow, facing right, photographed from a slightly raised viewpoint behind its right hip: long horizontal body, flank fully visible, hindquarters a little closer to the camera than the head. Same coat pattern, white legs, yellow ear tags, pink udder.' + Z, [AR, AV])}
'''
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/dos.jpg'), 'vache2.py', 'exec'))
