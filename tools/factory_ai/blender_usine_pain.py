#!/usr/bin/env python3
"""Usine f2 « boulangerie industrielle » : rendu Blender (jeu de la projection du jeu, 1 case = 10 m).
Usage : blender -b -P ... ou `python3 blender_usine_pain.py ext|int [ppc] [samples] [sortie.png] [jour|ombre|emission]` (module bpy installé)."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'usines'))
import usine_commun as C
import usine_pain as P


def main(mode='ext', ppc=396, samples=24, out=None, passe='jour', threads=2):
    S = C.Scene(P.PLAN, mode=mode, ppc=ppc, samples=samples, threads=threads, passe=passe)
    ok, info = S.verifier_projection(); print('projection', ok, info)
    P.construire(S); S.finish()
    t = time.time(); S.rendre(out or '/tmp/pain_%s.png' % mode); print('rendu %.1f s' % (time.time() - t))
    return S


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0] if a else 'ext', int(a[1]) if len(a) > 1 else 396, int(a[2]) if len(a) > 2 else 24, a[3] if len(a) > 3 else None, a[4] if len(a) > 4 else 'jour')
