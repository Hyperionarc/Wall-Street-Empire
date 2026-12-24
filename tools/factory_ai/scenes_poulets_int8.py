#!/usr/bin/env python3
"""Intérieur poulets v8 = v7 + recommandations des auditeurs (niveau AAA) :
 - plus AUCUNE poule sur le râteau ni contre l'ouvrier qui racle (poules de la zone du râteau retirées) ;
 - ŒUFS plus petits (largeur 9,6 -> 5,6 px : un œuf lisible mais plus proportionné à la poule) ;
 - OUVRIERS : plus deux fois la même tenue (gilet / casque / pantalon différents pour les doublons de sprite) ;
 - tout le reste (trappes d'accès au parcours, flux, rangées) identique à v7.
    /root/imggen/venv/bin/python scenes_poulets_int8.py -> travail/v2/cand/poulets_int8/"""
import json, math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets_int3 as S3, scenes_poulets_int6 as S6, scenes_poulets_int7 as S7, humains_acteurs as HA
OEUF_PX8 = 5.6
ZONE_RATEAU = (24.2, 26.8, 11.2, 12.9)                         # (u0, u1, v0, v1) : manche + tête du râteau + tas de litière
VARIANTES = {(16.15, 13.25): 'b', (46.5, 7.4): 'c', (44.0, 12.6): 'a', (3.5, 13.5): 'd'}     # (u, v) d'un ouvrier dessiné par sc.humain -> tenue alternative (les ouvriers « acteurs » gardent leur tenue d'origine)


def patch_humains(sc):
    orig_h = sc.humain; orig_s = sc.spr_humain
    def humain(u, v, nom, pose, mir=False, sac=False):
        k = next((t for (a, b), t in VARIANTES.items() if abs(a - u) < 0.06 and abs(b - v) < 0.06), None)
        return orig_h(u, v, nom + '@' + k if (k and '@' not in nom) else nom, pose, mir, sac)
    def spr_humain(nom, pose):
        if '@' in nom:
            base, var = nom.split('@'); k = (nom, pose)
            if k not in sc.hum_lib: cell, anc = orig_s(base, pose); sc.hum_lib[k] = (HA.recolore(cell, var), anc)
            return sc.hum_lib[k]
        return orig_s(nom, pose)
    sc.humain = humain; sc.spr_humain = spr_humain


def construire(graine=21, ignore=None):
    S3.OEUF_PX = OEUF_PX8
    sc = S7.construire(graine, ignore); patch_humains(sc)
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items(); return sc


def hens_zone(sc, zone=ZONE_RATEAU):
    u0, u1, v0, v1 = zone; return [(h['u'], h['v'], h['z']) for h in sc.hens if u0 <= h['u'] <= u1 and v0 <= h['v'] <= v1 and h['z'] < 0.1 and not h.get('nid')]


def finaliser(sc, sortie, nom='ferme_poulets_int_v8'):
    return S3.finaliser(sc, sortie, nom)


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int8'); sc = rendre(); S3.visibilites(sc)
    ign = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')] + hens_zone(sc)
    sc = rendre(ignore=ign); fin, meta = finaliser(sc, out); print('poules retirées :', len(ign), 'œufs', meta['oeufs'], 'ouvriers', len(meta['humains']))
