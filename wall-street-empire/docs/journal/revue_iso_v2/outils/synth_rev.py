#!/usr/bin/env python3
"""Relecture indépendante : IoU de silhouette v2 vs écrasement actuel, sur un jeu de volumes propre au relecteur
(dalle losange + volumes variés : boîte, L, maison à toit à deux pans, tour sur socle, entrepôt bas, cheminée, auvent), rendus en couleur.
Pipeline COMPLET du jeu : image -> iso_geom.parametres_v2 (détection de pente, yc, flanc) -> appliquer_v2 ; comparaison à la vérité rendue à la pente 0,5.
Alignement sur le centre de dalle (comme le jeu : ancre = dalle)."""
import sys, math, json
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/user/U2/tools/factory_ai')
import iso_geom as G

A = 300.0; W = 1000; H = 1100; YC = 800

def render(p, shape, hz, phi, seed=0):
    e = math.asin(p); ce = math.cos(e)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(u, v, z): return (W / 2 + (u - v) / 2 * A * 1.0 + 0, YC + (u + v) / 2 * A * p - z * A * ce)
    # le « 1,0 » : demi-diagonale horizontale de la dalle = A·f ; pour f = 1, a = A ... (u - v)/2·A·... avec u = f, v = -f : f·A
    def box(u0, u1, v0, v1, z0, z1, col):
        top = [(u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)]
        left = [(u0, v1, z0), (u1, v1, z0), (u1, v1, z1), (u0, v1, z1)]
        right = [(u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)]
        d.polygon([P(*q) for q in left], fill=tuple(int(c * 0.75) for c in col) + (255,))
        d.polygon([P(*q) for q in right], fill=tuple(int(c * 0.55) for c in col) + (255,))
        d.polygon([P(*q) for q in top], fill=tuple(min(255, int(c * 1.05)) for c in col) + (255,))
    # dalle
    d.polygon([P(-1, -1, 0), (P(1, -1, 0)), P(1, 1, 0), P(-1, 1, 0)], fill=(110, 130, 100, 255))
    col = (190, 170, 150)
    f = phi
    if shape == 'boite':
        box(-f, f, -f, f, 0, hz, col)
    elif shape == 'L':
        box(-f, f, -f, -f * 0.1, 0, hz, col); box(-f, -f * 0.1, -f * 0.1, f, 0, hz * 0.8, col)
    elif shape == 'maison':
        # corps + toit à deux pans (prisme dont le faîtage est le long de v)
        box(-f, f, -f, f, 0, hz, col)
        zt = hz + 0.5 * f * 2 * 0.6
        # pans : polygones
        L1 = [(-f, -f, hz), (-f, f, hz), (0, f, zt), (0, -f, zt)]
        R1 = [(f, -f, hz), (f, f, hz), (0, f, zt), (0, -f, zt)]
        d.polygon([P(*q) for q in L1], fill=(170, 80, 60, 255)); d.polygon([P(*q) for q in R1], fill=(130, 55, 40, 255))
        # pignon avant (face v = f) : triangle
        d.polygon([P(-f, f, hz), P(f, f, hz), P(0, f, zt)], fill=(150, 130, 110, 255))
    elif shape == 'tour':
        box(-f, f, -f, f, 0, hz * 0.3, col); g = f * 0.35; box(-g, g, -g, g, hz * 0.3, hz, (170, 180, 190))
    elif shape == 'cheminee':
        box(-f, f, -f, f, 0, hz * 0.4, col); g = f * 0.12; box(-g - f * .5, g - f * .5, -g, g, hz * 0.4, hz, (150, 150, 150))
    elif shape == 'auvent':
        box(-f * 0.6, f * 0.6, -f * 0.6, f * 0.6, 0, hz, col)
        # auvent débordant sur toute la dalle, au niveau hz*0.6
        box(-1, 1, -1, 1, hz * 0.6, hz * 0.6 + 0.08, (120, 120, 140))
    return im

def bbox_stats(a):
    ys = np.where(a.any(1))[0]; return ys.min(), ys.max()

def aligne(img_a, yca, img_b, ycb, size=(W, H)):
    """Recopie img_a (centre de dalle yca) dans un canevas où le centre de dalle est à ycb."""
    out = np.zeros(size[::-1], bool); dy = int(round(ycb - yca))
    h = img_a.shape[0]
    for y in range(h):
        yo = y + dy
        if 0 <= yo < size[1]: out[yo] = img_a[y]
    return out

def iou(a, b): return (a & b).sum() / max(1, (a | b).sum())

def run(ps, shapes, hzs, phis):
    rows = []
    for p in ps:
        for sh in shapes:
            for phi in phis:
                for hz in hzs:
                    src = render(p, sh, hz, phi); tru = render(0.5, sh, hz, phi)
                    prm = G.parametres_v2(src, 'x')
                    mt = np.array(tru.getchannel('A')) > 40
                    # l'écrasement actuel : sy partout (même centre)
                    sy = 0.5 / p
                    g = G.geometrie(src)
                    if prm is None:
                        rows.append(dict(p=p, shape=sh, phi=phi, hz=hz, none=True)); continue
                    ycs = prm['yc']
                    # actuel
                    cur, Hc, ycc = G.appliquer_v2(src, dict(p=p, sy=sy, su=sy, yc=ycs, cut=False))
                    v2, Hv, ycv = G.appliquer_v2(src, prm)
                    mc = aligne(np.array(cur.getchannel('A')) > 40, ycc, mt, YC); mv = aligne(np.array(v2.getchannel('A')) > 40, ycv, mt, YC)
                    # vérité : la dalle y est aussi à YC
                    rows.append(dict(p=p, shape=sh, phi=phi, hz=hz, su=prm['su'], sy=prm['sy'], yc_det=round(ycs, 1), pente_det=prm['p'], iou_cur=round(iou(mc, mt), 3), iou_v2=round(iou(mv, mt), 3)))
    return rows

if __name__ == '__main__':
    shapes = ['boite', 'L', 'maison', 'tour', 'cheminee', 'auvent']
    rows = run((0.58, 0.64, 0.70, 0.76), shapes, (0.5, 1.0, 1.8), (0.5, 0.8))
    rr = [r for r in rows if not r.get('none')]
    print('cas', len(rows), 'traités', len(rr), 'non traités', len(rows) - len(rr))
    m = lambda k, l=rr: float(np.mean([r[k] for r in l]))
    print('IoU actuel %.3f  v2 %.3f' % (m('iou_cur'), m('iou_v2')))
    print('v2 pire que actuel (>0.005):', [(r['p'], r['shape'], r['phi'], r['hz'], r['iou_cur'], r['iou_v2']) for r in rr if r['iou_v2'] < r['iou_cur'] - 0.005])
    for sh in shapes:
        l = [r for r in rr if r['shape'] == sh]
        if l: print(sh, len(l), 'cur %.3f v2 %.3f' % (m('iou_cur', l), m('iou_v2', l)), 'min v2 %.3f' % min(r['iou_v2'] for r in l))
    for p in (0.58, 0.64, 0.70, 0.76):
        l = [r for r in rr if r['p'] == p]
        if l: print('p', p, len(l), 'cur %.3f v2 %.3f' % (m('iou_cur', l), m('iou_v2', l)))
    json.dump(rows, open('/tmp/claude-0/s/008671911035/scratchpad/revue_iso/synth_rev.json', 'w'))
    nn = [r for r in rows if r.get('none')]
    print('non traités:', [(r['p'], r['shape'], r['phi'], r['hz']) for r in nn][:10])
    bad = sorted(rr, key=lambda r: r['iou_v2'])[:8]
    print('pires v2:', [(r['p'], r['shape'], r['phi'], r['hz'], r['iou_cur'], r['iou_v2'], r['pente_det'], r['su']) for r in bad])
