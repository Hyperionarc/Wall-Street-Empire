#!/usr/bin/env python3
"""Usine f2 « confection » : rendu Blender. Usage : python3 blender_usine_confection.py ext|int [ppc] [samples] [sortie.png] [jour|ombre|emission]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_usine as BU
if __name__ == '__main__':
    a = sys.argv[1:]
    BU.main('confection', a[0] if a else 'ext', int(a[1]) if len(a) > 1 else 396, int(a[2]) if len(a) > 2 else 24, a[3] if len(a) > 3 else None, a[4] if len(a) > 4 else 'jour')
