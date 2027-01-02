"""Vache couchee refaite : tete a la bonne taille. python couchee.py <graine>...  (a cote de vache2.py sur le Mac)"""
import os, sys
T = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vache2.py')).read(); i, j = T.index("P = {'bro_ar'"), T.index('p1 = Flux2')
Z = ' Very long telephoto lens from far away, orthographic view, no perspective distortion: the head is small compared with the big body, the head is only one quarter of the body length, back clearly visible from above.'
N = """P = {'couchee2': ('Exactly the same cow as image 1, same coat, same camera angle, now lying down resting on her belly, legs folded under the body, head raised and looking ahead.' + Z + C, [AV]),
     'couchee3': ('Exactly the same cow as image 1, same coat, same direction as image 1, lying on the ground chewing the cud, front legs folded under the chest, hind leg to the side, body the same size as in image 1.' + Z + C, [AV, ROBE])}
"""
exec(compile((T[:i] + N + T[j:]).replace('/vache2.jpg', '/couchee.jpg'), 'vache2.py', 'exec'))
