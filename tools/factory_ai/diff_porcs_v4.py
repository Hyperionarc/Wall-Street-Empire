#!/usr/bin/env python3
"""Preuve par diff pixel : v3 -> v4 (ext). Liste les pixels changes et verifie qu'ils tombent tous dans les zones de retouche declarees.
    python diff_porcs_v4.py ext <v3.png> <v4.png> <meta_v3.json> <meta_v4.json>"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi


def zones_ext(m3, m4, shape):
    H, W = shape; z = {}
    def box(x0, y0, x1, y1, pad=0):
        m = np.zeros((H, W), bool); m[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = True; return m
    z['cloture_toit'] = box(576, 356, 672, 424)
    z['blob_quai'] = box(508, 496, 542, 526)
    pig = np.zeros((H, W), bool)
    for p in m3['porcs'] + m4['porcs']:
        x0, y0, w, h = p['bbox']; pig |= box(x0, y0, x0 + w, y0 + h, 10)          # + ombre portee
    z['porcs_et_ombres'] = pig
    veh = np.zeros((H, W), bool)
    for s in m4['sprites']:
        if s['nom'] in ('ouvrier', 'ouvrier_marche', 'ouvrier_orange'): continue
        x0, y0, w, h = s['bbox']; veh |= box(x0, y0, x0 + w, y0 + h, 6)
    z['vehicules_halo'] = veh
    return z


def main(a, b, ma, mb):
    A = np.asarray(Image.open(a).convert('RGBA')).astype(int); B = np.asarray(Image.open(b).convert('RGBA')).astype(int); assert A.shape == B.shape
    ch = (np.abs(A - B).max(axis=2) > 0)
    # pixels transparents : on compare l'alpha seul (le RGB cache n'est pas visible)
    ch &= ~((A[..., 3] == 0) & (B[..., 3] == 0))
    m3 = json.load(open(ma)); m4 = json.load(open(mb)); z = zones_ext(m3, m4, ch.shape)
    alpha_chg = ch & (A[..., 3] != B[..., 3]); poussiere = alpha_chg & (B[..., 3] == 0)
    lab, n = ndi.label(poussiere, structure=np.ones((3, 3)))
    dans = np.zeros(ch.shape, bool); rep = {}
    for k, m in z.items(): rep[k] = int((ch & m).sum()); dans |= m
    # le nettoyage d'alpha (poussiere) est declare : pixels dont l'alpha passe a 0 en bordure du losange
    rep['alpha_poussiere_detouree'] = int((ch & poussiere & ~dans).sum()); dans |= poussiere
    hors = ch & ~dans
    out = dict(pixels_total=int(ch.size), pixels_changes=int(ch.sum()), part_changee=round(float(ch.mean()), 5), par_zone=rep, hors_zones_declarees=int(hors.sum()), identiques=int(ch.size - ch.sum()))
    if hors.sum():
        ys, xs = np.nonzero(hors); out['hors_bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        lab2, n2 = ndi.label(ndi.binary_dilation(hors, iterations=3)); out['hors_composantes'] = [[int(s.start), int(s.stop)] for s in [ndi.find_objects(lab2)[i][1] for i in range(min(n2, 8))]]
    print(json.dumps(out, indent=1)); return out


def zones_int(m4, shape):
    import math
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import porcs_v3_int_compose as PI, porcs_lib as PL, scenes_porcs3_int as SI
    from PIL import ImageDraw
    H, W = shape; z = {}; sc, _ = SI.interieur_porcs3(); cam = sc.cam_int
    meta = json.load(open(os.path.join(PL.LIB, 'bibliotheque.json')))
    def box(x0, y0, x1, y1, pad=0):
        m = np.zeros((H, W), bool); m[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] = True; return m
    pig = np.zeros((H, W), bool)
    for (u, v, pose, col, th, ph, _c) in PI.plan_porcs(3):                          # anciens porcs (v2) : sprite choisi par PL._choix, echelle 1
        fn, mir = PL._choix(pose, th, ph); m = meta[fn]; ech = cam.kx * PI.E_PORC / m['kx_gen']; w, h = round(m['taille'][0] * ech), round(m['taille'][1] * ech)
        x, y = cam.p(u, v, 0); ax, ay = m['ancre_sol'][0] * ech, m['ancre_sol'][1] * ech
        if mir: ax = w - ax
        pig |= box(round(x - ax), round(y - ay), round(x - ax) + w, round(y - ay) + h, 8)
    for p in m4['porcs']:
        x0, y0, w, h = p['bbox']; pig |= box(x0, y0, x0 + w, y0 + h, 8)
    z['porcs_et_ombres'] = pig
    def poly(pts, pad):
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return ndi.binary_dilation(np.asarray(m) > 0, iterations=pad)
    z['cadres_portail'] = poly(__import__('porcs_v4_int_compose').CADRES[0], 12) | poly(__import__('porcs_v4_int_compose').CADRES[1], 12) | box(1160, 566, 1212, 606) | box(1068, 632, 1110, 664)
    cl = np.zeros((H, W), bool)
    for k in (0, 1, 2):
        u0, u1 = k * SI.PEN_W + 0.1, (k + 1) * SI.PEN_W - 0.1
        cl |= poly([cam.p(u, v, 0)[:2] for (u, v) in ((u0, SI.W - 2.5), (u1, SI.W - 2.5), (u1, SI.W - 0.3), (u0, SI.W - 0.3))], 4)
    z['caillebotis_clones'] = cl
    return z


def main_int(a, b, mb):
    A = np.asarray(Image.open(a).convert('RGBA')).astype(int); B = np.asarray(Image.open(b).convert('RGBA')).astype(int); assert A.shape == B.shape
    ch = (np.abs(A - B).max(axis=2) > 0) & ~((A[..., 3] == 0) & (B[..., 3] == 0)); m4 = json.load(open(mb)); z = zones_int(m4, ch.shape)
    dans = np.zeros(ch.shape, bool); rep = {}
    for k, m in z.items(): rep[k] = int((ch & m).sum()); dans |= m
    hors = ch & ~dans
    out = dict(pixels_total=int(ch.size), pixels_changes=int(ch.sum()), part_changee=round(float(ch.mean()), 5), par_zone=rep, hors_zones_declarees=int(hors.sum()), identiques=int(ch.size - ch.sum()))
    if hors.sum():
        ys, xs = np.nonzero(hors); out['hors_bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    print(json.dumps(out, indent=1)); return out


if __name__ == '__main__':
    if sys.argv[1] == 'ext': main(*sys.argv[2:6])
    else: main_int(*sys.argv[2:5])
