#!/usr/bin/env python3
"""Rendu d'essai d'une usine f2 (jeu de la projection du jeu, 1 case = 10 m) : `python3 blender_usine.py pain|metal|confection ext|int [ppc] [samples] [sortie.png] [jour|ombre|emission]`.
Les trois scripts blender_usine_<type>.py sont des entrées fines vers ce module (même scène, même caméra)."""
import os, sys, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'usines'))
import usine_commun as C


def main(typ, mode='ext', ppc=396, samples=24, out=None, passe='jour', threads=2):
    mod = importlib.import_module('usine_' + typ)
    S = C.Scene(mod.PLAN, mode=mode, ppc=ppc, samples=samples, threads=threads, passe=passe)
    ok, info = S.verifier_projection(); print('projection', ok, info)
    mod.construire(S); S.finish()
    t = time.time(); S.rendre(out or '/tmp/%s_%s.png' % (typ, mode)); print('rendu %.1f s' % (time.time() - t))
    return S


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1] if len(a) > 1 else 'ext', int(a[2]) if len(a) > 2 else 396, int(a[3]) if len(a) > 3 else 24, a[4] if len(a) > 4 else None, a[5] if len(a) > 5 else 'jour')
