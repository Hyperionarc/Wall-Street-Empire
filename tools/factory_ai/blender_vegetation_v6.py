#!/usr/bin/env python3
"""Végétation v6 : massifs forestiers d'une case (16 m) et arbres isolés, sans socle, ombre au sol réelle (capteur d'ombre) ; même caméra et même soleil que les bâtiments v5.
  python3 tools/factory_ai/blender_vegetation_v6.py --id chene,foret_a --samples 32 --out DOSSIER   -> veg_<id>.png + veg_<id>.json (ancre = centre de la case au sol, k = px d'image par px du monde)"""
import math, os, sys, argparse, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import blender_usines_v5 as U
import blender_bat_lib as L
import blender_iso_commun as C
from mathutils import Vector as V
CASE = U.CASE


def teintes():
    f = L.mat_feuilles; k = lambda q, t: tuple(tuple(min(1, v * t) for v in c) for c in q); g = lambda n, a, b, c: (f(n + '1', *k(a, 1.35)), f(n + '2', *k(b, 1.35)), f(n + '3', *k(c, 1.28)))
    T = {'chene': g('che', ((.055, .125, .025), (.10, .20, .035)), ((.095, .20, .035), (.17, .30, .05)), ((.19, .32, .06), (.29, .41, .08))),
         'hetre': g('het', ((.07, .16, .025), (.13, .25, .04)), ((.13, .26, .04), (.23, .38, .06)), ((.25, .39, .07), (.36, .49, .10))),
         'tilleul': g('til', ((.045, .13, .035), (.085, .20, .045)), ((.08, .20, .05), (.14, .29, .06)), ((.15, .31, .07), (.23, .40, .10))),
         'fruitier': g('fru', ((.075, .15, .035), (.13, .22, .05)), ((.14, .25, .05), (.22, .35, .08)), ((.25, .37, .09), (.34, .45, .12))),
         'sapin': g('sap', ((.022, .062, .018), (.040, .095, .026)), ((.045, .115, .030), (.080, .165, .042)), ((.095, .190, .048), (.145, .250, .065))),
         'pin': g('pin', ((.030, .075, .028), (.055, .115, .038)), ((.06, .13, .045), (.10, .19, .06)), ((.12, .21, .07), (.175, .275, .09)))}
    for l in T.values():   # feuillage mat : sans cela le ciel se reflète et bleuit les verts
        for m in l:
            b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            for k, v in (('Specular IOR Level', .08), ('Roughness', .95)):
                for q in list(b.inputs[k].links): m.node_tree.links.remove(q)
                b.inputs[k].default_value = v
    T['bouleau'] = T['hetre']; return T


def feuillage(B, m, c, r, n, t, rng, creux=0.55, haut=0.5):
    """Bouquet de feuilles : hexagones semés dans la peau d'un ellipsoïde, tournés vers l'extérieur et le ciel ; trois teintes selon la hauteur dans la couronne."""
    for _ in range(n):
        while True:
            q = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if creux < q.length <= 1: break
        p = V((c[0] + q.x * r[0], c[1] + q.y * r[1], c[2] + q.z * r[2])); nn = (V((q.x, q.y, q.z * .8 + haut)) + V([rng.uniform(-.45, .45) for _ in range(3)])).normalized()
        a = nn.orthogonal().normalized(); b = nn.cross(a); s = t * rng.uniform(.7, 1.3); f = rng.uniform(0, 6.28); k = q.z * .5 + .5 + rng.uniform(-.28, .28)
        B.qo(m[0 if k < .36 else 1 if k < .74 else 2], [p + a * s * 1.15 * math.cos(f + i * 1.0472) + b * s * .85 * math.sin(f + i * 1.0472) + nn * (.12 * s if i % 3 else -.1 * s) for i in range(6)], nn)


def tronc(B, M, x, y, h, r, rng, branches=5, L_=2.0, mat=None):
    m = mat or U.S('tronc6', (.15, .105, .070), .95, bevel=0); B.lathe(m, x, y, [(r * 1.75, 0.0), (r * 1.15, r * 1.3), (r * .95, h * .5), (r * .55, h)], 12, closed=False)
    for k in range(5): a = 6.28 * k / 5 + rng.uniform(-.3, .3); B.barre(m, (x + r * .7 * math.cos(a), y + r * .7 * math.sin(a), r * .8), (x + r * 2.5 * math.cos(a), y + r * 2.5 * math.sin(a), -.05), r * .55)
    for k in range(branches): a = 6.28 * k / branches + rng.uniform(-.4, .4); z = h * rng.uniform(.62, .95); l = L_ * rng.uniform(.6, .95); B.barre(m, (x, y, z), (x + l * math.cos(a), y + l * math.sin(a), z + l * rng.uniform(.5, .95)), r * .6)


def feuillu(B, M, T, x, y, h, rc, rng, ess='chene', dens=1.0):
    """h : hauteur totale, rc : rayon de couronne ; couronne = 12 à 18 bouquets répartis sur une enveloppe irrégulière."""
    m = T[ess]; fut = h * (.24 if ess != 'tilleul' else .2); tronc(B, M, x, y, h * .52, .030 * h, rng, 6, rc * .75); hc = (h - fut) / 2; zc = fut + hc; N = int(13 * (.8 + rc / 7))
    feuillage(B, m, (x, y, zc), (rc * .72, rc * .72, hc * .78), int(150 * rc * dens), .30, rng, .2)
    for k in range(N):
        t = (k + .5) / N; z = 1 - 2 * t * .92; a = 2.39996 * k + rng.uniform(-.35, .35); s = math.sqrt(max(0, 1 - z * z)); w = rng.uniform(.40, .54)
        if ess == 'tilleul': s *= .92 if z < 0 else .80
        feuillage(B, m, (x + rc * .66 * s * math.cos(a), y + rc * .66 * s * math.sin(a), zc + hc * .66 * z), (rc * w, rc * w, hc * w * .86), int(92 * rc * dens), .26 + .012 * h, rng, .62, .55)


def conifere(B, M, T, x, y, h, rc, rng, ess='sapin'):
    """Étages de rameaux retombants : chaque branche porte des paquets d'aiguilles qui rétrécissent vers la pointe."""
    m = T[ess]; B.lathe(M.ecorce, x, y, [(.034 * h, 0), (.02 * h, h * .5), (.004 * h, h * .97)], 9, closed=False); n = int(h * 1.25)
    for k in range(n):
        t = k / (n - 1); z = h * (.10 + .87 * t); r = rc * (1 - t) ** .86 * rng.uniform(.88, 1.08) + .10; nb = max(5, int(6 + 9 * (1 - t))); a0 = rng.uniform(0, 6.28)
        for i in range(nb):
            a = a0 + 6.2832 * i / nb + rng.uniform(-.15, .15); l = r * rng.uniform(.82, 1.12); d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)); q = max(2, int(l / .42))
            for j in range(q):
                u = (j + .5) / q; p = V((x, y, z)) + d * l * u + V((0, 0, -.30 * l * u * u + .10 * l * u)); la = .20 + .34 * (1 - u) * min(1.2, l) + .06; nn = (V((0, 0, 1)) + d * .55 + w * rng.uniform(-.35, .35)).normalized(); e = l / q * .92
                B.qo(m[2 if u > .72 and rng.random() < .75 else 1 if u > .34 or t > .8 else 0], [p - d * e * .5 + w * la * .7, p + d * e * .1 + w * la, p + d * e * .78 + V((0, 0, -.10)), p + d * e * .1 - w * la, p - d * e * .5 - w * la * .7], nn)
    B.frustum(m[1], x, y, h * .95, h * 1.03, .09, .01, 6)


def sousbois(B, M, T, rng, n=26, R=7.6):
    for _ in range(n):
        x, y = rng.uniform(-R, R), rng.uniform(-R, R); r = rng.uniform(.35, .85); feuillage(B, T[rng.choice(('hetre', 'chene', 'fruitier'))], (x, y, r * .45), (r, r, r * .7), int(70 * r) + 12, .16, rng, .5)


def foret(ess, graine):
    def f(B, M, T, _):
        r = random.Random(graine); P = []; k = 0
        while len(P) < (8 if ess != 'sapin' else 12) and k < 4000:
            k += 1; x, y = r.uniform(-7.0, 7.0), r.uniform(-7.0, 7.0)
            if all((x - a) ** 2 + (y - b) ** 2 > (4.3 if ess != 'sapin' else 3.2) ** 2 for a, b in P): P.append((x, y))
        sousbois(B, M, T, r)
        for i, (x, y) in enumerate(P):
            if ess == 'sapin': conifere(B, M, T, x, y, r.uniform(9.5, 14.0), r.uniform(1.9, 2.5), r, 'sapin' if r.random() < .8 else 'pin')
            elif ess == 'mixte' and i % 3 == 0: conifere(B, M, T, x, y, r.uniform(10.0, 13.0), r.uniform(1.9, 2.3), r, 'pin')
            else: feuillu(B, M, T, x, y, r.uniform(8.0, 11.5), r.uniform(2.5, 3.3), r, r.choice(('chene', 'chene', 'hetre', 'tilleul')), .8)
    return f


def fruits(B, x, y, zc, rc, hc, rng):
    m = U.S('pomme6', (.55, .05, .03), .35, bevel=0)
    for _ in range(46): a, z = rng.uniform(0, 6.28), rng.uniform(-.8, .7); s = math.sqrt(1 - z * z); B.sphere(m, x + rc * 1.03 * s * math.cos(a), y + rc * 1.03 * s * math.sin(a), zc + hc * z, .15, 7)


def pommier(B, M, T, r): feuillu(B, M, T, 0, 0, 6.6, 2.6, r, 'fruitier'); fruits(B, 0, 0, 6.6 * .62, 2.6, 2.5, r)
def bouquet(B, M, T, r): [feuillu(B, M, T, x, y, h, c, r, e) for x, y, h, c, e in ((-1.6, .9, 9.0, 2.3, 'hetre'), (1.5, .4, 7.6, 2.0, 'hetre'), (.1, -1.7, 6.4, 1.8, 'chene'))]; sousbois(B, M, T, r, 7, 2.6)


CAT = {'chene': lambda B, M, T, r: feuillu(B, M, T, 0, 0, 10.5, 3.9, r, 'chene'), 'tilleul': lambda B, M, T, r: feuillu(B, M, T, 0, 0, 11.0, 3.0, r, 'tilleul'), 'pommier': pommier, 'sapin': lambda B, M, T, r: conifere(B, M, T, 0, 0, 12.5, 2.5, r), 'bouquet': bouquet, 'ville': lambda B, M, T, r: feuillu(B, M, T, 0, 0, 7.8, 2.35, r, 'tilleul'),
       'foret_a': foret('feuillus', 11), 'foret_b': foret('feuillus', 23), 'foret_c': foret('mixte', 37), 'foret_sa': foret('sapin', 5), 'foret_sb': foret('sapin', 19)}


def finir(im, ax, ay, ppc, litiere):
    """Ombre portée : opacité ramenée à celle du jeu, voile du capteur retiré, fondue avec la distance ; massifs : litière douce sous les arbres (aucun bord net)."""
    import numpy as np; from PIL import Image, ImageFilter, ImageDraw
    a = np.asarray(im).astype(np.float32); al = a[..., 3]; noir = a[..., :3].max(axis=2) <= 12; H, W = al.shape; X = np.arange(W)[None, :]; d = np.clip((X - ax) / (.95 * ppc), 0, 1); s = np.clip((al - 60) / 170, 0, 1) * 118 * (1 - d ** 2 * .75); al = np.where(noir, s, al); a[..., 3] = al; o = Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA')
    if litiere:
        m = Image.new('L', (W, H), 0); w, h = ppc * .47, ppc * .235; ImageDraw.Draw(m).polygon([(ax, ay - h), (ax + w, ay), (ax, ay + h), (ax - w, ay)], fill=128); m = m.filter(ImageFilter.GaussianBlur(ppc * .045)); f = Image.new('RGBA', (W, H), (46, 56, 22, 255)); f.putalpha(m); f.alpha_composite(o); o = f
    return o


def rendre(i, ppc, sm, out):
    hm = 16.0; cam = C.camera_case(CASE, (1, 1), ppc, hm, marge_px=int(.5 * ppc)); sc, co = L.preparer(cam, sm, 5.0, 0.05); ok, mes = C.verifier_camera(sc, co, cam, CASE, (1, 1), ppc)
    if not ok: raise RuntimeError(str(mes))
    B = U.Bt(i); B.fum = []; M = U.matieres(); CAT[i](B, M, teintes(), random.Random(sum(map(ord, i)))); B.finish(sc.collection, recalc=False)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); p = bpy.context.object; p.is_shadow_catcher = True; f = os.path.join(out, 'veg_%s.png' % i); C.rendre(sc, f)
    from bpy_extras.object_utils import world_to_camera_view as wv; from PIL import Image; W, H = cam['res']; q = wv(sc, co, V((0, 0, 0))); im = Image.open(f).convert('RGBA')
    im = finir(im, q.x * W, (1 - q.y) * H, ppc, i.startswith('foret')); bb = im.getchannel('A').getbbox(); im.crop(bb).save(f)
    json.dump({'id': i, 'w': bb[2] - bb[0], 'h': bb[3] - bb[1], 'ax': round(q.x * W - bb[0], 1), 'ay': round((1 - q.y) * H - bb[1], 1), 'k': round(132 / ppc, 5)}, open(f[:-4] + '.json', 'w')); print('OK', i, bb, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--id', default=''); ap.add_argument('--ppc', type=int, default=400); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/veg'); a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    for i in (a.id.split(',') if a.id else CAT):
        try: rendre(i, a.ppc, a.samples, a.out)
        except Exception as e:
            import traceback; print('ERREUR', i, repr(e)); traceback.print_exc()
