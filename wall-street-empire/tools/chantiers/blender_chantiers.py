#!/usr/bin/env python3
"""Sprites de CHANTIER du jeu (interrupteur ?chantiers=1), rendus sous Blender (Cycles CPU) en projection EXACTE du jeu (pente de dalle 0,500).

Usage (machine partagée : un seul rendu à la fois, 2 threads) :
  nice -n 10 python3 wall-street-empire/tools/chantiers/blender_chantiers.py [--only noms,séparés] [--ppc 264] [--samples 24] [--sortie assets/phase2_hd] [--liste]
  (le module bpy est importé directement : `import bpy` fonctionne dans le conteneur ; sinon : blender -b -P ce_fichier -- --only ...)

Sorties (PNG RGBA, fond transparent, sol plat SANS épaisseur, aucun texte) et meta_chantiers.json (losange exact de la dalle, ancre des objets posés) :
  chantier_n{N}_e{S}   N = 1..4 (emprise N × N cases), S = 1..5 : 1 piquetage et clôture, 2 terrassement, 3 fondations, 4 structure béton, 5 façade et finitions
  chantier_grue_{b,h}_{k}   grue à tour (mât bas / haut) à 12 caps (jib), ancre = pied du mât
  chantier_pelle_{f}        pelleteuse, 4 poses du bras ; chantier_toupie_{f} camion toupie, 2 phases du tambour ; chantier_benne camion-benne
Caméra : tools/factory_ai/blender_iso_gabarit.py (mêmes nombres : rotation 60°/0°/45°, ortho, soleil (0,80 ; 0,35 ; −0,70)). Case (u, v) du jeu = (X, −Y) Blender, 10 m par case.
Palette : charte (docs/CHARTE_VISUELLE.md, STYLE_BATIMENTS.md) : béton gris chaud, bois, galva, vert désaturé du filet ; UNE seule teinte vive (ambre de chantier : grue, pelle, détails).
"""
import math, os, sys, json, time, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'factory_ai'))
import blender_iso_gabarit as GAB   # noqa: E402

CASE = GAB.CASE_M          # 10 m
PPC = 264
SAMPLES = 24
OUT = os.path.join(ROOT, 'assets', 'phase2_hd')
META = os.path.join(HERE, 'meta_chantiers.json')

# ---------------------------------------------------------------------------------------------------- matières (sRGB)
def srgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

COL = dict(
    dirt=('#74684f', '#625741'), dirt_dark=('#463c2e', '#3c3328'), gravel=('#8e887d', '#787268'), sand=('#c9b284', '#b39c70'),
    concrete=('#a8a398', '#948f84'), concrete_new=('#b9b4a9', '#a8a398'), rebar=('#44403b', '#5a4a3c'), wood=('#c7a46c', '#b28f58'),
    wood_old=('#a08760', '#8a7350'), hoard=('#b4a98f', '#a29778'), galva=('#aeb3b8', '#9aa0a6'), net=('#58795a', '#4f6e37'),
    cabin=('#dedcd5', '#cfcdc6'), cabin_trim=('#5f6c78', '#55616c'), amber=('#d79a1c', '#c88a14'), amber_dark=('#9a6a10', '#85590c'),
    rouge=('#b04a42', '#9d4039'), ombre=('#4a4e53', '#43474c'), steel=('#7d838a', '#6d737a'), black=('#2a2c2f', '#232528'), rubber=('#25262a', '#1d1e22'), glass=('#8aa0b2', '#6f8597'),
    plaster=('#e5dcc6', '#dbd1ba'), panel=('#d9d3c4', '#cdc6b6'), brick=('#9d5f47', '#8c5340'), white=('#ecebe6', '#e0dfd9'),
    soil=('#5e4a33', '#503e2a'), rubble=('#8f8678', '#6f675b'), cache=('#a8a398', '#948f84'), clay=('#80603f', '#6d5033'), tape=('#c9442b', '#b53a24'),
)


def build_materials(bpy):
    M = {}
    for name, (c1, c2) in COL.items():
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
        rough = 0.92
        if name in ('galva', 'steel'): rough = 0.5
        if name in ('amber', 'amber_dark'): rough = 0.55
        if name == 'glass': rough = 0.2
        bs.inputs['Roughness'].default_value = rough
        if name in ('galva', 'steel'): bs.inputs['Metallic'].default_value = 0.55
        # variation de teinte : bruit basse fréquence entre deux tons (pas de texture bitmap)
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 1.6 if name in ('dirt', 'dirt_dark', 'gravel', 'sand', 'soil', 'clay') else 3.5
        tex.inputs['Detail'].default_value = 6.0; tex.inputs['Roughness'].default_value = 0.6
        coord = nt.nodes.new('ShaderNodeTexCoord')
        ramp = nt.nodes.new('ShaderNodeMix'); ramp.data_type = 'RGBA'
        a, b = srgb(c1), srgb(c2)
        ramp.inputs[6].default_value = (*a, 1); ramp.inputs[7].default_value = (*b, 1)
        nt.links.new(coord.outputs['Object'], tex.inputs['Vector']); nt.links.new(tex.outputs['Fac'], ramp.inputs[0]); nt.links.new(ramp.outputs[2], bs.inputs['Base Color'])
        if name == 'net':
            bs.inputs['Alpha'].default_value = 0.42
        nt.links.new(bs.outputs['BSDF'], out.inputs['Surface'])
        M[name] = m
    return M


# ---------------------------------------------------------------------------------------------------- constructeur de maillages (une surface par matière)
class MB:
    def __init__(self): self.mats = {}

    def _m(self, mat): return self.mats.setdefault(mat, ([], []))

    def quad(self, mat, p0, p1, p2, p3):
        v, f = self._m(mat); i = len(v); v.extend([p0, p1, p2, p3]); f.append((i, i + 1, i + 2, i + 3))

    def tri(self, mat, p0, p1, p2):
        v, f = self._m(mat); i = len(v); v.extend([p0, p1, p2]); f.append((i, i + 1, i + 2))

    @staticmethod
    def W(u, v, z): return (u, -v, z)   # (u, v) du jeu -> (X, Y) Blender

    def box(self, mat, u0, u1, v0, v1, z0, z1, top=None):
        W = self.W; a, b, c, d = W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0); e, f, g, h = W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1)
        self.quad(mat, a, d, c, b); self.quad(top or mat, e, f, g, h)
        self.quad(mat, a, b, f, e); self.quad(mat, b, c, g, f); self.quad(mat, c, d, h, g); self.quad(mat, d, a, e, h)

    def bar(self, mat, p0, p1, t=0.1):
        """barre carrée de côté t entre deux points (u, v, z) du jeu."""
        a = self.W(*p0); b = self.W(*p1); d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d))
        if L < 1e-6: return
        d = [x / L for x in d]; up = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
        n1 = [d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0]]; l1 = math.sqrt(sum(x * x for x in n1)); n1 = [x / l1 * t / 2 for x in n1]
        n2 = [d[1] * n1[2] - d[2] * n1[1], d[2] * n1[0] - d[0] * n1[2], d[0] * n1[1] - d[1] * n1[0]]; l2 = math.sqrt(sum(x * x for x in n2)); n2 = [x / l2 * t / 2 for x in n2]
        def pt(base, s1, s2): return tuple(base[i] + s1 * n1[i] + s2 * n2[i] for i in range(3))
        A = [pt(a, s1, s2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [pt(b, s1, s2) for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4): self.quad(mat, A[k], A[(k + 1) % 4], B[(k + 1) % 4], B[k])
        self.quad(mat, A[3], A[2], A[1], A[0]); self.quad(mat, B[0], B[1], B[2], B[3])

    def cyl(self, mat, u, v, z0, z1, r, n=10, axis='z'):
        pts0, pts1 = [], []
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a) * r, math.sin(a) * r
            if axis == 'z': pts0.append(self.W(u + c, v + s, z0)); pts1.append(self.W(u + c, v + s, z1))
        for k in range(n): self.quad(mat, pts0[k], pts0[(k + 1) % n], pts1[(k + 1) % n], pts1[k])
        self.quad(mat, *pts1[:4]) if n == 4 else [self.tri(mat, pts1[0], pts1[k], pts1[k + 1]) for k in range(1, n - 1)]

    def tube(self, mat, p0, p1, r0, r1=None, n=16, caps=True):
        """cylindre ou tronc de cône d'axe quelconque entre deux points (u, v, z) du jeu (roues, tambour, vérins)."""
        r1 = r0 if r1 is None else r1
        a = self.W(*p0); b = self.W(*p1); d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in d))
        if L < 1e-6: return
        d = [x / L for x in d]; up = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
        n1 = [d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2], d[0] * up[1] - d[1] * up[0]]; l1 = math.sqrt(sum(x * x for x in n1)); n1 = [x / l1 for x in n1]
        n2 = [d[1] * n1[2] - d[2] * n1[1], d[2] * n1[0] - d[0] * n1[2], d[0] * n1[1] - d[1] * n1[0]]
        A = []; B = []
        for k in range(n):
            ang = 2 * math.pi * k / n; c, s = math.cos(ang), math.sin(ang)
            A.append(tuple(a[i] + r0 * (c * n1[i] + s * n2[i]) for i in range(3))); B.append(tuple(b[i] + r1 * (c * n1[i] + s * n2[i]) for i in range(3)))
        for k in range(n): self.quad(mat, A[k], A[(k + 1) % n], B[(k + 1) % n], B[k])
        if caps:
            for k in range(1, n - 1): self.tri(mat, A[0], A[k + 1], A[k]); self.tri(mat, B[0], B[k], B[k + 1])

    def wheel(self, u, v, z, r, w, mat='rubber', hub='steel'):
        """roue d'axe horizontal (selon v) : pneu et moyeu."""
        self.tube(mat, (u, v - w / 2, z), (u, v + w / 2, z), r, n=14); self.tube(hub, (u, v - w / 2 - 0.02, z), (u, v + w / 2 + 0.02, z), r * 0.55, n=10)

    def cone(self, mat, u, v, z0, r0, h, n=14, r1=0.0, jitter=0.0, seed=1):
        rnd = random.Random(seed); b = [], []
        ring0 = []; ring1 = []
        for k in range(n):
            a = 2 * math.pi * k / n; j = 1 + jitter * (rnd.random() - 0.5)
            ring0.append(self.W(u + math.cos(a) * r0 * j, v + math.sin(a) * r0 * j, z0)); ring1.append(self.W(u + math.cos(a) * r1, v + math.sin(a) * r1, z0 + h * (0.85 + 0.3 * rnd.random()) if r1 == 0 else z0 + h))
        top = self.W(u, v, z0 + h)
        for k in range(n):
            if r1 == 0: self.tri(mat, ring0[k], ring0[(k + 1) % n], top)
            else: self.quad(mat, ring0[k], ring0[(k + 1) % n], ring1[(k + 1) % n], ring1[k])

    def build(self, bpy, M, name):
        objs = []
        for mat, (v, f) in self.mats.items():
            me = bpy.data.meshes.new(name + '_' + mat); me.from_pydata(v, [], f); me.update()
            ob = bpy.data.objects.new(name + '_' + mat, me); ob.data.materials.append(M[mat]); bpy.context.scene.collection.objects.link(ob)
            for p in me.polygons: p.use_smooth = False
            objs.append(ob)
        return objs


# ---------------------------------------------------------------------------------------------------- éléments de chantier (mètres, repère local centré sur l'emprise ; u à droite-bas, v à gauche-bas)
class Site:
    def __init__(self, n):
        self.n = n; self.h = 5.0 * n   # demi-côté (m)
        mb = 1.3 if n == 1 else 2.6; mf = 3.4 if n == 1 else 5.2
        self.bu0 = -self.h + mb; self.bu1 = self.h - mf; self.bv0 = -self.h + mb; self.bv1 = self.h - mf
        self.levels = {1: 3, 2: 5, 3: 7, 4: 9}[n]; self.fh = 3.2
        self.rnd = random.Random(100 + n)


def ground(mb, S, pit=None):
    """dalle de terre plate, SANS épaisseur, calée sur le losange de l'emprise (avec trou éventuel pour le terrassement : pit = (u0, u1, v0, v1, profondeur))."""
    h = S.h
    if not pit:
        mb.quad('dirt', MB.W(-h, -h, 0), MB.W(h, -h, 0), MB.W(h, h, 0), MB.W(-h, h, 0)); return
    u0, u1, v0, v1, d = pit
    # anneau autour du trou (4 bandes)
    mb.quad('dirt', MB.W(-h, -h, 0), MB.W(h, -h, 0), MB.W(h, v0, 0), MB.W(-h, v0, 0))
    mb.quad('dirt', MB.W(-h, v1, 0), MB.W(h, v1, 0), MB.W(h, h, 0), MB.W(-h, h, 0))
    mb.quad('dirt', MB.W(-h, v0, 0), MB.W(u0, v0, 0), MB.W(u0, v1, 0), MB.W(-h, v1, 0))
    mb.quad('dirt', MB.W(u1, v0, 0), MB.W(h, v0, 0), MB.W(h, v1, 0), MB.W(u1, v1, 0))
    s = d * 0.9   # talus
    fu0, fu1, fv0, fv1 = u0 + s, u1 - s, v0 + s, v1 - s
    mb.quad('clay', MB.W(fu0, fv0, -d), MB.W(fu1, fv0, -d), MB.W(fu1, fv1, -d), MB.W(fu0, fv1, -d))
    mb.quad('clay', MB.W(u0, v0, 0), MB.W(u1, v0, 0), MB.W(fu1, fv0, -d), MB.W(fu0, fv0, -d))   # talus nord (le plus visible : face à la caméra)
    mb.quad('soil', MB.W(u0, v1, 0), MB.W(fu0, fv1, -d), MB.W(fu1, fv1, -d), MB.W(u1, v1, 0))
    mb.quad('clay', MB.W(u0, v0, 0), MB.W(fu0, fv0, -d), MB.W(fu0, fv1, -d), MB.W(u0, v1, 0))
    mb.quad('soil', MB.W(u1, v0, 0), MB.W(u1, v1, 0), MB.W(fu1, fv1, -d), MB.W(fu1, fv0, -d))


def tracks(mb, S, z=0.012):
    """traces de pneus sur la terre : deux bandes sombres de la porte vers l'intérieur."""
    h = S.h; w = 0.55
    for off in (-1.1, 1.1):
        mb.quad('dirt_dark', MB.W(h - 0.2, h - 3.2 + off - w / 2, z), MB.W(h - 0.2, h - 3.2 + off + w / 2, z), MB.W(-h * 0.25, h - 3.2 + off + w / 2, z), MB.W(-h * 0.25, h - 3.2 + off - w / 2, z))


AVANT = False   # étape 7 : clôture avant et bungalow seuls, redessinés par-dessus le chantier
DEMI2 = ''   # 'g' / 'd' : moitié d'un chantier 2 x 1, sans clôture entre les deux cases


def fence(mb, S, front_open=True):
    h = S.h - 0.4; H = 2.2
    E = lambda x: x * S.h / h if (DEMI2 == 'g' and x > 0) or (DEMI2 == 'd' and x < 0) else x   # prolongée jusqu'à la case voisine
    # fond (u- et v-) : palissade pleine en panneaux de contreplaqué, vue de l'intérieur ; montants tous les 2,5 m
    n = max(2, int(round(2 * h / 2.5)))
    for k in range(n if not AVANT else 0):
        a = -h + 2 * h * k / n; b = -h + 2 * h * (k + 1) / n
        tone = 'hoard' if k % 2 == 0 else 'wood_old'
        mb.box(tone, E(a) + 0.04, E(b) - 0.04, -h, -h + 0.1, 0, H)         # côté v-
        if DEMI2 != 'd': mb.box(tone, -h, -h + 0.1, a + 0.04, b - 0.04, 0, H); mb.box('wood', -h - 0.02, -h + 0.12, a, b, H, H + 0.08)   # côté u-
        mb.box('wood', E(a), E(b), -h - 0.02, -h + 0.12, H, H + 0.08)
    for k in range(n + 1 if not AVANT else 0):
        a = -h + 2 * h * k / n
        mb.box('wood', E(a) - 0.07, E(a) + 0.07, -h - 0.04, -h + 0.14, 0, H + 0.12)
        if DEMI2 != 'd': mb.box('wood', -h - 0.04, -h + 0.14, a - 0.07, a + 0.07, 0, H + 0.12)
    # avant (u+ et v+) : barrière légère (poteaux, deux lisses, filet vert translucide de 1,1 m), porte coulissante côté v+ ; ouverture vers le terrain
    gate0, gate1 = h * 0.15, h * 0.15 + 4.4   # porte sur le côté v+ (vers la gauche de l'écran), plage en u
    if DEMI2 == 'g': gate0, gate1 = 1e3, 1e3 + 1
    for side in (('v',) if DEMI2 == 'g' else ('v', 'u')):
        for k in range(n + 1):
            a = -h + 2 * h * k / n
            if side == 'v' and gate0 - 0.2 < a < gate1 + 0.2 or side == 'u' and k == n: continue
            (mb.box('galva', a - 0.05, a + 0.05, h - 0.05, h + 0.05, 0, 1.25) if side == 'v' else mb.box('galva', h - 0.05, h + 0.05, a - 0.05, a + 0.05, 0, 1.25))
        for k in range(n):
            a = -h + 2 * h * k / n; b = -h + 2 * h * (k + 1) / n
            if side == 'v' and (b > gate0 and a < gate1): continue
            if side == 'v':
                a, b = E(a), E(b); mb.box('net', a, b, h - 0.015, h + 0.015, 0.15, 1.15); mb.box('galva', a, b, h - 0.03, h + 0.03, 1.15, 1.2); mb.box('galva', a, b, h - 0.03, h + 0.03, 0.12, 0.17)
            else:
                mb.box('net', h - 0.015, h + 0.015, a, b, 0.15, 1.15); mb.box('galva', h - 0.03, h + 0.03, a, b, 1.15, 1.2); mb.box('galva', h - 0.03, h + 0.03, a, b, 0.12, 0.17)
    if DEMI2 == 'g': return
    # portail : deux piliers et un vantail coulissant ouvert (posé contre la palissade) + panneau de chantier (blanc, bande ambre, aucun texte)
    mb.box('galva', gate0 - 0.12, gate0 + 0.12, h - 0.12, h + 0.12, 0, 2.4); mb.box('galva', gate1 - 0.12, gate1 + 0.12, h - 0.12, h + 0.12, 0, 2.4)
    mb.box('galva', gate0 - 4.2, gate0 - 0.12, h - 0.06, h + 0.06, 0.2, 1.9); mb.box('amber', gate0 - 4.2, gate0 - 0.12, h - 0.07, h + 0.07, 1.9, 2.0)
    sign(mb, S, gate1 + 1.4, h - 0.3, 0)


def sign(mb, S, u, v, z, k=1.0):
    """panneau de chantier sur deux poteaux, face vers u+ et v+ : plateau blanc, bande ambre, pictogramme sans lettre."""
    mb.box('wood', u - 0.9 * k, u - 0.8 * k, v - 0.05, v + 0.05, 0, 1.9 * k); mb.box('wood', u + 0.8 * k, u + 0.9 * k, v - 0.05, v + 0.05, 0, 1.9 * k)
    mb.box('white', u - 1.0 * k, u + 1.0 * k, v - 0.04, v + 0.08, 0.9 * k, 2.3 * k)
    mb.box('amber', u - 1.0 * k, u + 1.0 * k, v - 0.05, v + 0.09, 2.0 * k, 2.3 * k)
    for i in range(3): mb.box('steel', u - 0.8 * k, u + 0.55 * k - i * 0.0, v + 0.085, v + 0.095, 1.0 * k + i * 0.28 * k, 1.12 * k + i * 0.28 * k)


def stakes(mb, S, n_s=14):
    h = S.h - 1.5
    for i in range(n_s):
        a = S.rnd.uniform(-h, h * 0.8); b = S.rnd.uniform(-h, h * 0.8)
        mb.box('wood', a - 0.04, a + 0.04, b - 0.04, b + 0.04, 0, 0.9); mb.box('tape', a - 0.06, a + 0.06, b - 0.06, b + 0.06, 0.7, 0.85)
    # cordeau de piquetage : rectangle des fondations
    for (p, q) in (((S.bu0, S.bv0), (S.bu1, S.bv0)), ((S.bu1, S.bv0), (S.bu1, S.bv1)), ((S.bu1, S.bv1), (S.bu0, S.bv1)), ((S.bu0, S.bv1), (S.bu0, S.bv0))):
        mb.bar('tape', (p[0], p[1], 0.35), (q[0], q[1], 0.35), 0.04)
    for (u, v) in ((S.bu0, S.bv0), (S.bu1, S.bv0), (S.bu1, S.bv1), (S.bu0, S.bv1)):
        mb.box('wood', u - 0.07, u + 0.07, v - 0.07, v + 0.07, 0, 0.7); mb.box('wood', u - 0.5, u + 0.5, v - 0.05, v + 0.05, 0.45, 0.5)


def cabin(mb, S, u, v, z=0.0, w=6.0, d=2.5, hgt=2.7):
    if DEMI2 == 'd': return
    mb.box('galva', u - w / 2 + 0.2, u - w / 2 + 0.3, v - d / 2 + 0.2, v - d / 2 + 0.3, 0, 0.3); mb.box('galva', u + w / 2 - 0.3, u + w / 2 - 0.2, v + d / 2 - 0.3, v + d / 2 - 0.2, 0, 0.3)
    mb.box('cabin', u - w / 2, u + w / 2, v - d / 2, v + d / 2, 0.3, 0.3 + hgt); mb.box('cabin_trim', u - w / 2 - 0.05, u + w / 2 + 0.05, v - d / 2 - 0.05, v + d / 2 + 0.05, 0.3 + hgt, 0.45 + hgt)
    for k in range(2): mb.box('glass', u - w / 2 + 0.7 + k * 1.7, u - w / 2 + 1.9 + k * 1.7, v + d / 2 - 0.01, v + d / 2 + 0.04, 1.2, 2.2)
    mb.box('cabin_trim', u + w / 2 - 1.1, u + w / 2 - 0.1, v + d / 2 - 0.01, v + d / 2 + 0.05, 0.3, 2.3)
    mb.box('wood', u + w / 2 - 1.3, u + w / 2 + 0.2, v + d / 2, v + d / 2 + 0.9, 0.0, 0.3)   # marche


def pile(mb, mat, u, v, r, hgt, seed=1): mb.cone(mat, u, v, 0, r, hgt, n=13, jitter=0.35, seed=seed)


def pallet_blocks(mb, u, v, nb=3, rows=3):
    """palette de parpaings (gris clair) filmée."""
    mb.box('wood_old', u - 0.6, u + 0.6, v - 0.5, v + 0.5, 0, 0.14)
    for r in range(rows): mb.box('concrete_new' if r % 2 == 0 else 'concrete', u - 0.55, u + 0.55, v - 0.45, v + 0.45, 0.14 + r * 0.22, 0.14 + (r + 1) * 0.22 - 0.01)
    mb.box('white', u - 0.57, u + 0.57, v - 0.47, v + 0.47, 0.14 + rows * 0.22, 0.14 + rows * 0.22 + 0.02)


def lumber_stack(mb, u, v, L=3.6, rows=4):
    for r in range(rows):
        for c in range(3): mb.box('wood', u - L / 2, u + L / 2, v - 0.55 + c * 0.38, v - 0.2 + c * 0.38, 0.12 + r * 0.14, 0.12 + (r + 1) * 0.14 - 0.01)
    mb.box('wood_old', u - L / 2 + 0.3, u - L / 2 + 0.5, v - 0.6, v + 0.7, 0, 0.12); mb.box('wood_old', u + L / 2 - 0.5, u + L / 2 - 0.3, v - 0.6, v + 0.7, 0, 0.12)


def rebar_bundle(mb, u, v, L=5.0, rows=3):
    for r in range(rows):
        for c in range(4): mb.box('rebar', u - L / 2, u + L / 2, v - 0.25 + c * 0.14, v - 0.15 + c * 0.14, 0.2 + r * 0.1, 0.3 + r * 0.1)
    mb.box('wood_old', u - L / 2 + 0.4, u - L / 2 + 0.6, v - 0.3, v + 0.35, 0, 0.2); mb.box('wood_old', u + L / 2 - 0.6, u + L / 2 - 0.4, v - 0.3, v + 0.35, 0, 0.2)


def pipes(mb, u, v, n=5, L=3.0):
    for i in range(n): mb.box('amber_dark' if i % 2 else 'steel', u - L / 2, u + L / 2, v - 0.3 + i * 0.12, v - 0.2 + i * 0.12, 0.1, 0.22)


def cones(mb, pts):
    for (u, v) in pts:
        mb.box('amber', u - 0.14, u + 0.14, v - 0.14, v + 0.14, 0, 0.12); mb.box('amber', u - 0.07, u + 0.07, v - 0.07, v + 0.07, 0.12, 0.62); mb.box('white', u - 0.08, u + 0.08, v - 0.08, v + 0.08, 0.36, 0.44)


def barrels(mb, pts):
    for (u, v) in pts: mb.cyl('steel', u, v, 0, 0.9, 0.3, n=9)


def ladder(mb, u, v, z0, z1, face='u'):
    for d in (-0.2, 0.2):
        (mb.bar('wood', (u, v + d, z0), (u - 0.3, v + d, z1), 0.07) if face == 'u' else mb.bar('wood', (u + d, v, z0), (u + d, v - 0.3, z1), 0.07))
    z = z0 + 0.3
    while z < z1 - 0.2:
        t = (z - z0) / (z1 - z0); (mb.bar('wood', (u - 0.3 * t, v - 0.2, z), (u - 0.3 * t, v + 0.2, z), 0.05) if face == 'u' else mb.bar('wood', (u - 0.2, v - 0.3 * t, z), (u + 0.2, v - 0.3 * t, z), 0.05)); z += 0.3


def hoist(mb, S, hgt, u=None, v=None):
    """monte-matériaux : mât en treillis et plateau de charge contre la face u+."""
    u = S.bu1 + 1.6 if u is None else u; v = S.bv1 - 1.4 if v is None else v
    for a, b in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)): mb.bar('galva', (u + a, v + b, 0), (u + a, v + b, hgt), 0.08)
    z = 0.0
    while z < hgt - 0.6:
        mb.bar('galva', (u - 0.3, v - 0.3, z), (u + 0.3, v + 0.3, z + 0.6), 0.05); z += 0.6
    mb.box('amber', u - 0.9, u + 0.9, v - 0.6, v + 0.6, 1.4, 1.5)
    mb.box('concrete_new', u - 0.6, u + 0.6, v - 0.4, v + 0.4, 1.5, 2.0)


def skip_chute(mb, S, hgt):
    """benne à gravats au pied de la façade et goulotte en plastique le long de l'échafaudage (face v+)."""
    u = S.bu0 + 4.0 if S.n > 1 else S.bu0 + 2.0; v = S.bv1 + 2.6
    mb.box('steel', u - 1.4, u + 1.4, v - 1.0, v + 1.0, 0.3, 1.3); mb.box('rubble', u - 1.2, u + 1.2, v - 0.8, v + 0.8, 1.3, 1.5)
    for i in range(int(hgt // 1.2)):
        z = hgt - i * 1.2; t = i / max(1.0, hgt // 1.2)
        mb.bar('amber_dark', (u + 0.2 * (1 - t) * 0.0, S.bv1 + 1.3 + (v - S.bv1 - 1.3) * t * 0.0, z), (u, S.bv1 + 1.3 + 0.5 * t, z - 1.2), 0.5)


def shoring(mb, S, d):
    """blindage en planches des talus visibles et butons en bois en travers de la fouille."""
    u0, u1, v0, v1 = S.bu0 - 0.6, S.bu1 + 0.6, S.bv0 - 0.6, S.bv1 + 0.6; s = d * 0.9
    for k in range(int((u1 - u0 - 2 * s) / 1.0)):
        u = u0 + s + k * 1.0; mb.bar('wood_old', (u, v0 + s * 0.2, -0.2), (u + 0.1, v0 + s * 0.95, -d + 0.15), 0.12)
    for z in (-1.1, -2.2):
        for k in range(1, int((v1 - v0 - 2 * s) / 3.0) + 1):
            v = v0 + s + k * 3.0
            if v < v1 - s - 0.5 and (S.h < 6 or v > v0 + s + 6.5): mb.bar('wood', (u0 + s * (1 + z / -d) * 0.0 + s * (-z) / d, v, z), (u1 - s * (-z) / d, v, z), 0.2)


def toilet(mb, u, v):
    mb.box('cabin_trim', u - 0.7, u + 0.7, v - 0.7, v + 0.7, 0.0, 2.3); mb.box('white', u - 0.72, u + 0.72, v - 0.72, v + 0.72, 2.3, 2.4); mb.box('white', u + 0.3, u + 0.4, v + 0.7, v + 0.72, 0.0, 2.0)


def tarp_pile(mb, mat, u, v, r, hgt, seed=1): mb.cone(mat, u, v, 0, r, hgt, n=9, jitter=0.15, seed=seed)


def stone_stack(mb, u, v, n=3):
    """pierres de taille empilées (Anno : le chantier se lit au tas de pierre) : blocs de calcaire clair."""
    for i in range(n):
        for j in range(2): mb.box('plaster' if (i + j) % 2 else 'panel', u - 1.0 + j * 1.05, u - 0.05 + j * 1.05, v - 0.5, v + 0.5, i * 0.45, (i + 1) * 0.45 - 0.02)


def banches(mb, u, v):
    """panneaux de coffrage métalliques posés debout contre un chevalet, étais ambre."""
    for i in range(3):
        mb.box('steel', u - 1.3, u + 1.3, v + i * 0.18, v + i * 0.18 + 0.08, 0.1 + i * 0.05, 2.5); mb.bar('amber', (u - 1.0, v + i * 0.18, 0.2), (u - 1.0, v + 1.2, 2.4), 0.07)


def scaffold(mb, S, face, z1, bays=None, net_to=0.0, boards=True, lift=2.0):
    """échafaudage sur une façade : face 'u' (u = bu1, vue à droite) ou 'v' (v = bv1, vue à gauche). z1 : hauteur ; net_to : hauteur de filet vert."""
    off = 0.9   # distance à la façade
    if face == 'u': L0, L1 = S.bv0 - 0.3, S.bv1 + 0.3; fixed = S.bu1 + off
    else: L0, L1 = S.bu0 - 0.3, S.bu1 + 0.3; fixed = S.bv1 + off
    nb = max(1, int(math.ceil((L1 - L0) / 2.5))); step = (L1 - L0) / nb
    def P(l, d, z): return (fixed + d, l, z) if face == 'u' else (l, fixed + d, z)
    levels = int(z1 // lift)
    for i in range(nb + 1):
        l = L0 + i * step
        for d in (0.0, -off + 0.08):
            a = P(l, d, 0); b = P(l, d, levels * lift + 1.0); mb.bar('galva', a, b, 0.09)
    for k in range(1, levels + 1):
        z = k * lift
        for d in (0.0, -off + 0.08): mb.bar('galva', P(L0, d, z), P(L1, d, z), 0.08)
        for i in range(nb + 1): mb.bar('galva', P(L0 + i * step, 0, z), P(L0 + i * step, -off + 0.08, z), 0.07)
        if boards: mb.box('wood', *( (P(L0, -off + 0.05, 0)[0], P(L1, 0, 0)[0], 0, 0, 0, 0) if False else (0, 0, 0, 0, 0, 0)))  if False else None
        # plancher en planches
        if face == 'u': mb.box('wood', fixed - off + 0.05, fixed + 0.05, L0, L1, z - 0.07, z)
        else: mb.box('wood', L0, L1, fixed - off + 0.05, fixed + 0.05, z - 0.07, z)
        # garde-corps
        mb.bar('galva', P(L0, 0, z + 1.0), P(L1, 0, z + 1.0), 0.06); mb.bar('galva', P(L0, 0, z + 0.5), P(L1, 0, z + 0.5), 0.05)
    for i in range(nb):   # croix de Saint-André sur chaque deuxième travée
        if i % 2 == 0:
            for k in range(0, levels, 2): mb.bar('galva', P(L0 + i * step, 0, k * lift), P(L0 + (i + 1) * step, 0, (k + 1) * lift), 0.05)
    if net_to > 0:
        if face == 'u': mb.box('net', fixed + 0.02, fixed + 0.04, L0, L1, 0.0, net_to)
        else: mb.box('net', L0, L1, fixed + 0.02, fixed + 0.04, 0.0, net_to)


def frame(mb, S, nlev, last_open=True, slab_top=True, core=True, roof=False):
    """ossature béton : poteaux 0,4 m tous les 4 m, dalles 0,25 m, noyau d'escalier ; le dernier niveau est en attente (poteaux seuls) si last_open."""
    fh = S.fh; W = S.bu1 - S.bu0; D = S.bv1 - S.bv0
    nx = max(1, int(round(W / 4.0))); ny = max(1, int(round(D / 4.0)))
    xs = [S.bu0 + W * i / nx for i in range(nx + 1)]; ys = [S.bv0 + D * j / ny for j in range(ny + 1)]
    for lv in range(nlev):
        z0 = lv * fh
        top = lv == nlev - 1
        for x in xs:
            for y in ys:
                mb.box('concrete', x - 0.2, x + 0.2, y - 0.2, y + 0.2, z0, z0 + fh)
        if not (top and last_open):
            mb.box('concrete', S.bu0 - 0.4, S.bu1 + 0.4, S.bv0 - 0.4, S.bv1 + 0.4, z0 + fh - 0.25, z0 + fh)
        else:
            # armatures en attente et banches
            for x in xs:
                for y in ys:
                    for dx, dy in ((-0.12, -0.12), (0.12, -0.12), (0.12, 0.12), (-0.12, 0.12)): mb.bar('rebar', (x + dx, y + dy, z0 + fh), (x + dx, y + dy, z0 + fh + 1.1), 0.04)
    if core and nlev > 0:
        cu = S.bu0 + 1.6 if S.n > 1 else S.bu0 + 1.1; cv = S.bv0 + 1.6 if S.n > 1 else S.bv0 + 1.1; cs = 1.6 if S.n > 1 else 1.1
        mb.box('concrete', cu - cs, cu + cs, cv - cs, cv + cs, 0, (nlev + (1 if last_open else 0)) * fh + 0.4)
    # garde-corps de rive sur la dalle haute achevée
    if not last_open and nlev > 0 and not roof:
        z = nlev * S.fh
        for (a, b) in (((S.bu0 - 0.4, S.bv1 + 0.4), (S.bu1 + 0.4, S.bv1 + 0.4)), ((S.bu1 + 0.4, S.bv0 - 0.4), (S.bu1 + 0.4, S.bv1 + 0.4))):
            mb.bar('amber_dark', (a[0], a[1], z + 1.1), (b[0], b[1], z + 1.1), 0.06); mb.bar('amber_dark', (a[0], a[1], z + 0.55), (b[0], b[1], z + 0.55), 0.05)
            for i in range(6):
                t = (i + 0.5) / 6; mb.bar('amber_dark', (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z), (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z + 1.1), 0.06)
    return xs, ys


def facade(mb, S, nlev, frac_by_level):
    """remplissage de façade sur les deux faces visibles (u+ et v+) : allège + trumeaux + linteau en panneaux crème, fenêtres vitrées ; frac_by_level[lv] = part des travées déjà posées."""
    fh = S.fh; W = S.bu1 - S.bu0; D = S.bv1 - S.bv0
    nx = max(1, int(round(W / 4.0))); ny = max(1, int(round(D / 4.0)))
    for lv in range(nlev):
        z0 = lv * fh; frac = frac_by_level[lv] if lv < len(frac_by_level) else 0
        for face in ('u', 'v'):
            cnt = ny if face == 'u' else nx
            for k in range(cnt):
                if k >= frac * cnt - 1e-6: continue
                if face == 'u':
                    a = S.bv0 + D * k / cnt; b = S.bv0 + D * (k + 1) / cnt; x = S.bu1
                    mb.box('plaster', x - 0.18, x + 0.12, a + 0.2, b - 0.2, z0, z0 + 0.95); mb.box('plaster', x - 0.18, x + 0.12, a + 0.2, b - 0.2, z0 + 2.45, z0 + fh - 0.25)
                    mb.box('plaster', x - 0.18, x + 0.12, a + 0.2, a + 0.75, z0 + 0.95, z0 + 2.45); mb.box('plaster', x - 0.18, x + 0.12, b - 0.75, b - 0.2, z0 + 0.95, z0 + 2.45)
                    mb.box('glass', x - 0.12, x + 0.06, a + 0.75, b - 0.75, z0 + 0.95, z0 + 2.45)
                else:
                    a = S.bu0 + W * k / cnt; b = S.bu0 + W * (k + 1) / cnt; y = S.bv1
                    mb.box('plaster', a + 0.2, b - 0.2, y - 0.18, y + 0.12, z0, z0 + 0.95); mb.box('plaster', a + 0.2, b - 0.2, y - 0.18, y + 0.12, z0 + 2.45, z0 + fh - 0.25)
                    mb.box('plaster', a + 0.2, a + 0.75, y - 0.18, y + 0.12, z0 + 0.95, z0 + 2.45); mb.box('plaster', b - 0.75, b - 0.2, y - 0.18, y + 0.12, z0 + 0.95, z0 + 2.45)
                    mb.box('glass', a + 0.75, b - 0.75, y - 0.12, y + 0.06, z0 + 0.95, z0 + 2.45)


def formwork(mb, S, z=0.0):
    for (a, b) in (((S.bu0 - 0.5, S.bv0 - 0.5), (S.bu1 + 0.5, S.bv0 - 0.5)), ((S.bu1 + 0.5, S.bv0 - 0.5), (S.bu1 + 0.5, S.bv1 + 0.5)), ((S.bu1 + 0.5, S.bv1 + 0.5), (S.bu0 - 0.5, S.bv1 + 0.5)), ((S.bu0 - 0.5, S.bv1 + 0.5), (S.bu0 - 0.5, S.bv0 - 0.5))):
        if (DEMI2 == 'g' and a[0] == b[0] == S.bu1 + 0.5) or (DEMI2 == 'd' and a[0] == b[0] == S.bu0 - 0.5): continue
        mb.bar('wood', (a[0], a[1], z + 0.2), (b[0], b[1], z + 0.2), 0.28)


def rebar_mat(mb, S, z):
    for i in range(int((S.bu1 - S.bu0) / 0.6) + 1):
        u = S.bu0 + i * 0.6; mb.box('rebar', u - 0.015, u + 0.015, S.bv0, S.bv1, z, z + 0.03)
    for j in range(int((S.bv1 - S.bv0) / 0.6) + 1):
        v = S.bv0 + j * 0.6; mb.box('rebar', S.bu0, S.bu1, v - 0.015, v + 0.015, z + 0.03, z + 0.06)


# ---------------------------------------------------------------------------------------------------- scènes des cinq étapes
def scene_site(n, stage, bas=False):   # bas : bâtiment bas (commerce, atelier, usine) : deux niveaux, sans noyau d'ascenseur ni édicule
    S = Site(n); mb = MB(); h = S.h
    door = h * 0.15
    if stage == 3 and DEMI2 == 'g': S.bu1 = h - 0.5   # parcelle 2 x 1 : un seul radier, continu d'une case à l'autre
    if stage == 3 and DEMI2 == 'd': S.bu0 = -h + 0.5
    if stage == 1:
        ground(mb, S); tracks(mb, S); stakes(mb, S, 8 + 4 * n)
        if n > 1 or DEMI2: cabin(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5)
        lumber_stack(mb, -h * 0.55, -h + 3.2 if n > 1 else -h + 2.0, L=(3.6 if n > 1 else 2.4)); pallet_blocks(mb, h * 0.45, -h + 2.2); pile(mb, 'sand', -h + 2.6, -h * 0.2, 1.7 if n > 1 else 1.2, 1.1, 3)
        cones(mb, [(h - 1.2, h - 3.6), (h - 1.2, h - 5.2), (h * 0.1, h - 1.2)])
        if n >= 2: barrels(mb, [(-h + 1.2, -h + 4.8), (-h + 1.9, -h + 4.8)]); pile(mb, 'gravel', h * 0.5, -h * 0.35, 1.9, 1.2, 4)
    elif stage == 7:
        global AVANT; AVANT = True; (cabin if n > 1 or DEMI2 else (lambda *a, **k: None))(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5); fence(mb, S); AVANT = False
        return mb, S, 6.0
    elif stage == 6:   # repli : clôture, cabane et engins partis, terre nivelée, derniers matériaux
        ground(mb, S); cones(mb, [(h - 1.2, h - 1.4), (-h + 1.2, h - 1.2), (h * 0.1, h - 1.2)]); pile(mb, 'gravel', -h + 1.9, -h + 1.9, 1.3 if n > 1 else 0.9, 0.7, 12)
        return mb, S, 3.0
    elif stage == 2:
        d = 3.6 if n > 1 else 2.4
        ground(mb, S, pit=(S.bu0 - 0.6, S.bu1 + 0.6, S.bv0 - 0.6, S.bv1 + 0.6, d)); tracks(mb, S)
        # rampe d'accès côté v+ et déblais
        mb.quad('dirt_dark', MB.W(S.bu0 + 1.0, S.bv1 + 0.6, 0.0), MB.W(S.bu0 + 3.6, S.bv1 + 0.6, 0.0), MB.W(S.bu0 + 3.2, S.bv1 - d * 0.9 + 0.6, -d), MB.W(S.bu0 + 1.4, S.bv1 - d * 0.9 + 0.6, -d))
        e2 = (h - 0.4 - S.bu1 - 0.6) / 2.0
        if e2 > 0.7: pile(mb, 'soil', S.bu1 + 0.6 + e2, S.bv0 + (1.4 if n > 1 else 0.6), min(e2, 1.9), 1.7 if n > 1 else 1.2, 5)
        e = (S.bu0 - 0.6 + h - 0.5) / 2.0   # place entre la clôture et la fouille : le tas ne déborde jamais sur le trou
        if e > 0.8: pile(mb, 'clay', -h + 0.4 + e, S.bv0 + 2.0, min(e, 2.4), 1.5, 6)
        if n > 1 or DEMI2: cabin(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5)
        cones(mb, [(S.bu1 + 1.4, S.bv1 + 1.2), (S.bu0 + 4.6, S.bv1 + 1.3), (S.bu0 + 0.4, S.bv1 + 1.3)]); lumber_stack(mb, h * 0.5, -h + 2.6 if n > 1 else -h + 1.6, L=2.4); shoring(mb, S, d)
        if n >= 2: toilet(mb, -h + 1.4, h - 6.0)
        if n >= 2: rebar_bundle(mb, -h * 0.2, -h + 1.4, L=5.0)
    elif stage == 3:
        d = 0.5
        ground(mb, S); tracks(mb, S)
        # radier coulé, armatures, poteaux en attente, banches
        mb.box('concrete_new', S.bu0 - 0.5, S.bu1 + 0.5, S.bv0 - 0.5, S.bv1 + 0.5, 0.0, 0.4)
        rebar_mat(mb, S, 0.4)
        W = S.bu1 - S.bu0; D = S.bv1 - S.bv0; nx = max(1, int(round(W / 4.0))); ny = max(1, int(round(D / 4.0)))
        for i in range(nx + 1):
            for j in range(ny + 1):
                x = S.bu0 + W * i / nx; y = S.bv0 + D * j / ny
                mb.box('concrete', x - 0.2, x + 0.2, y - 0.2, y + 0.2, 0.4, 1.3)
                for dx, dy in ((-0.12, -0.12), (0.12, -0.12), (0.12, 0.12), (-0.12, 0.12)): mb.bar('rebar', (x + dx, y + dy, 1.3), (x + dx, y + dy, 2.6), 0.04)
        formwork(mb, S)
        if n > 1 or DEMI2: cabin(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5)
        if DEMI2 != 'g': pile(mb, 'soil', S.bu1 + 2.6 if n > 1 else S.bu1 + 1.6, S.bv0 + (1.4 if n > 1 else 0.6), 1.7 if n > 1 else 1.0, 1.4 if n > 1 else 1.0, 8)
        if DEMI2 != 'd': pile(mb, 'gravel', -h + 2.4, S.bv0 + 2.0, 2.0 if n > 1 else 1.2, 1.2, 9)
        rebar_bundle(mb, h * 0.45, -h + 1.8, L=4.5 if n > 1 else 3.0); pallet_blocks(mb, h * 0.6, S.bv0 + 2.0); cones(mb, [(S.bu0 + 0.4, S.bv1 + 1.3)] + ([] if DEMI2 == 'g' else [(S.bu1 + 1.2, S.bv1 + 1.2)]))
        if n >= 2: pipes(mb, -h * 0.1, -h + 1.5); banches(mb, -h * 0.5, S.bv0 + 1.2); toilet(mb, -h + 1.4, h - 6.0)
        else: stone_stack(mb, h * 0.5, S.bv0 + 1.4, 2)
    elif stage == 4:
        ground(mb, S); tracks(mb, S, 0.012)
        nl = 2 if bas else {1: 2, 2: 4, 3: 6, 4: 8}[n]
        mb.box('concrete_new', S.bu0 - 0.5, S.bu1 + 0.5, S.bv0 - 0.5, S.bv1 + 0.5, 0.0, 0.4)
        frame(mb, S, nl, last_open=True, core=not bas)
        scaffold(mb, S, 'u', (nl - 1) * S.fh + 0.2, lift=2.0); scaffold(mb, S, 'v', (nl - 1) * S.fh + 0.2, lift=2.0)
        if n > 1 or DEMI2: cabin(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5)
        pile(mb, 'gravel', -h + 2.4, S.bv0 + 2.0, 1.8 if n > 1 else 1.1, 1.1, 10); pallet_blocks(mb, h * 0.62, S.bv0 + 2.2); pallet_blocks(mb, h * 0.62 + 1.6, S.bv0 + 2.2, rows=2)
        lumber_stack(mb, h * 0.55, -h + 2.1, L=3.0); cones(mb, [(S.bu1 + 1.2, S.bv1 + 1.4), (S.bu0 + 0.4, S.bv1 + 1.4)])
        (None if bas else hoist(mb, S, nl * S.fh - 1.0)); ladder(mb, S.bu1 + 0.9, S.bv0 + 1.0, 0, 6.0)
        if n >= 2: toilet(mb, -h + 1.4, h - 6.0); stone_stack(mb, h * 0.2, -h + 1.6, 3)
    else:
        ground(mb, S); tracks(mb, S)
        nl = 2 if bas else {1: 3, 2: 5, 3: 7, 4: 9}[n]
        mb.box('concrete_new', S.bu0 - 0.5, S.bu1 + 0.5, S.bv0 - 0.5, S.bv1 + 0.5, 0.0, 0.4)
        frame(mb, S, nl, last_open=False, roof=True, core=not bas)
        fr = [1.0, 0.55] if bas else [1.0, 1.0, 0.8, 0.5, 0.25, 0.0, 0.0, 0.0, 0.0][:nl]
        facade(mb, S, nl, [min(1.0, f) for f in fr])
        # toiture-terrasse : acrotère et édicule
        zt = nl * S.fh
        mb.box('concrete', S.bu0 - 0.4, S.bu1 + 0.4, S.bv0 - 0.4, S.bv1 + 0.4, zt, zt + 0.2, top='steel')
        if not bas: mb.box('concrete', S.bu0 + 1.0, S.bu0 + 4.0 if n > 1 else S.bu0 + 2.2, S.bv0 + 1.0, S.bv0 + 3.4 if n > 1 else S.bv0 + 2.2, zt + 0.2, zt + 2.4)
        scaffold(mb, S, 'u', zt - 0.4, net_to=zt * 0.42, lift=2.0); scaffold(mb, S, 'v', zt - 0.4, net_to=0.0, lift=2.0)
        if n > 1 or DEMI2: cabin(mb, S, -h + (3.6 if n > 1 else 2.4), h - 2.4, w=(6.0 if n > 1 else 3.2), d=2.4, hgt=2.5)
        pile(mb, 'sand', -h + 2.6, S.bv0 + 2.4, 1.5 if n > 1 else 1.0, 1.0, 11); pallet_blocks(mb, h * 0.62, S.bv0 + 2.2); lumber_stack(mb, h * 0.55, -h + 2.1, L=3.0)
        cones(mb, [(S.bu1 + 1.2, S.bv1 + 1.4), (S.bu0 + 0.4, S.bv1 + 1.4)])
        (None if bas else hoist(mb, S, nl * S.fh)); skip_chute(mb, S, nl * S.fh * 0.7); stone_stack(mb, h * 0.2, -h + 1.6, 3)
        if n >= 2: toilet(mb, -h + 1.4, h - 6.0)
    fence(mb, S)
    return mb, S, {1: 6, 2: 11, 3: 18, 4: 28}[n] + (nl_h(stage, n))


def nl_h(stage, n):
    nl = {1: 3, 2: 5, 3: 7, 4: 9}[n]
    return {1: 0, 2: 0, 3: 3, 4: nl * 3.2 * 0.3, 5: nl * 3.2 + 3}[stage]


# ---------------------------------------------------------------------------------------------------- grue à tour : repère local = pied du mât en (0, 0), jib dans le plan (u, v) selon le cap
def scene_crane(variant, k, nk):
    mb = MB(); H = 30.0 if variant == 'h' else 17.0; ang = 2 * math.pi * k / nk
    w = 1.6
    # lest de base et mât en treillis (4 montants + diagonales tous les 3 m)
    mb.box('concrete', -2.2, 2.2, -2.2, 2.2, 0, 0.8)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        mb.bar('amber', (a * w / 2, b * w / 2, 0.8), (a * w / 2, b * w / 2, H), 0.18)
    nseg = int(H / 3.0)
    for i in range(nseg + 1):
        z = 0.8 + i * (H - 0.8) / nseg
        for (a, b), (c, d) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): mb.bar('amber', (a * w / 2, b * w / 2, z), (c * w / 2, d * w / 2, z), 0.1)
        if i < nseg:
            z2 = 0.8 + (i + 1) * (H - 0.8) / nseg
            for (a, b), (c, d) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): mb.bar('amber', (a * w / 2, b * w / 2, z), (c * w / 2, d * w / 2, z2), 0.09)
    # tête : cabine, contre-flèche et lest, flèche (jib 30 m) en treillis triangulaire
    ca, sa = math.cos(ang), math.sin(ang)
    def R(l, m, z): return (l * ca - m * sa, l * sa + m * ca, z)
    zt = H
    mb.box('steel', -1.1, 1.1, -1.1, 1.1, zt, zt + 0.5)
    # cabine (côté gauche du jib)
    cu = [R(1.0, 0.9, zt + 0.5), R(2.4, 0.9, zt + 0.5), R(2.4, 2.1, zt + 0.5), R(1.0, 2.1, zt + 0.5)]; cu2 = [(p[0], p[1], p[2] + 2.0) for p in cu]
    for i in range(4): mb.quad('glass', (cu[i][0], -cu[i][1], cu[i][2]), (cu[(i + 1) % 4][0], -cu[(i + 1) % 4][1], cu[(i + 1) % 4][2]), (cu2[(i + 1) % 4][0], -cu2[(i + 1) % 4][1], cu2[(i + 1) % 4][2]), (cu2[i][0], -cu2[i][1], cu2[i][2]))
    mb.quad('white', *[(p[0], -p[1], p[2]) for p in cu2])
    # mât de flèche (A-frame)
    mb.bar('amber', R(0, 0.0, zt + 0.5), R(0, 0.0, zt + 6.2), 0.2)
    # flèche
    Lj, Lc = 30.0, 11.0
    for sgn, mat in ((1, 'amber'),):
        for (m, z) in ((0.0, zt + 1.7), (-0.5, zt + 0.5), (0.5, zt + 0.5)):
            mb.bar(mat, R(0.0 if m == 0.0 else -Lc * 0, m, z), R(Lj, m * 0.35, zt + 0.5 + (z - zt - 0.5) * 0.2), 0.12)
    nj = 10
    for i in range(nj):
        l0 = Lj * i / nj; l1 = Lj * (i + 1) / nj; f0 = 1 - 0.8 * l0 / Lj; f1 = 1 - 0.8 * l1 / Lj
        for m in (-0.5, 0.5): mb.bar('amber', R(l0, m * f0, zt + 0.5), R(l1, m * f1, zt + 0.5 + 0.0), 0.0001) if False else None
        mb.bar('amber', R(l0, 0, zt + 0.5 + 1.2 * f0), R(l1, 0, zt + 0.5 + 1.2 * f1), 0.1)
        mb.bar('amber', R(l0, -0.5 * f0, zt + 0.5), R(l1, -0.5 * f1, zt + 0.5), 0.1); mb.bar('amber', R(l0, 0.5 * f0, zt + 0.5), R(l1, 0.5 * f1, zt + 0.5), 0.1)
        mb.bar('amber', R(l0, -0.5 * f0, zt + 0.5), R(l1, 0, zt + 0.5 + 1.2 * f1), 0.07); mb.bar('amber', R(l0, 0.5 * f0, zt + 0.5), R(l1, 0, zt + 0.5 + 1.2 * f1), 0.07)
        mb.bar('amber', R(l0, 0, zt + 0.5 + 1.2 * f0), R(l1, -0.5 * f1, zt + 0.5), 0.07); mb.bar('amber', R(l0, 0, zt + 0.5 + 1.2 * f0), R(l1, 0.5 * f1, zt + 0.5), 0.07)
    # contre-flèche et lest
    mb.bar('amber', R(0, -0.5, zt + 0.5), R(-Lc, -0.4, zt + 0.5), 0.1); mb.bar('amber', R(0, 0.5, zt + 0.5), R(-Lc, 0.4, zt + 0.5), 0.1); mb.bar('amber', R(0, 0, zt + 1.7), R(-Lc, 0, zt + 0.7), 0.1)
    for i in range(3):
        q0 = R(-Lc + 0.4 + i * 0.9, -0.8, zt + 0.5); q1 = R(-Lc + 1.1 + i * 0.9, 0.8, zt + 2.4)
        mb.bar('concrete', R(-Lc + 0.75 + i * 0.9, 0, zt + 0.55), R(-Lc + 0.75 + i * 0.9, 0, zt + 2.1), 0.0001) if False else None
    for i in range(3):
        mb.tube('concrete', R(-Lc + 0.8 + i * 0.95, 0, zt + 0.55), R(-Lc + 0.8 + i * 0.95, 0, zt + 2.2), 0.72, n=8)
    # haubans de flèche et chariot, câble et crochet
    mb.bar('steel', R(0, 0, zt + 6.2), R(Lj * 0.85, 0, zt + 0.5), 0.05); mb.bar('steel', R(0, 0, zt + 6.2), R(-Lc, 0, zt + 0.7), 0.05)
    tl = Lj * 0.62
    mb.box('steel', *(0, 0, 0, 0, 0, 0)) if False else None
    mb.bar('steel', R(tl, 0, zt + 0.4), R(tl, 0, zt + 0.4 - (H * 0.45)), 0.04)
    hk = R(tl, 0, zt + 0.4 - H * 0.45)
    mb.bar('amber_dark', (hk[0] - 0.0, hk[1], hk[2]), (hk[0], hk[1], hk[2] - 0.7), 0.3)
    # charge suspendue : palette de parpaings
    px, py, pz = hk[0], hk[1], hk[2] - 0.7
    return mb, H + 12.0


def scene_excavator(f):
    mb = MB()
    # train de chenilles : patins sombres, galets, barbotin et lèvre de guidage
    for sd in (-1, 1):
        v0 = sd * 1.1
        mb.box('rubber', -1.75, 1.75, v0 - 0.38, v0 + 0.38, 0.12, 0.62)
        for u in (-1.45, 0.0, 1.45): mb.wheel(u, v0, 0.36, 0.34, 0.62, 'steel', 'black')
        mb.wheel(-1.75, v0, 0.4, 0.42, 0.74, 'rubber', 'steel'); mb.wheel(1.75, v0, 0.4, 0.42, 0.74, 'rubber', 'steel')
        for u in [x * 0.35 - 1.6 for x in range(10)]: mb.box('black', u, u + 0.12, v0 - 0.42, v0 + 0.42, 0.04, 0.14)
    mb.box('steel', -1.5, 1.5, -0.9, 0.9, 0.55, 0.95)
    mb.tube('steel', (0, 0, 0.9), (0, 0, 1.0), 0.95, n=18)   # couronne d'orientation
    # tourelle : capot arrondi par plans, contrepoids, cabine vitrée, échappement
    mb.box('amber', -1.5, 0.5, -1.0, 1.0, 1.0, 1.95, top='amber'); mb.box('amber', -1.7, -1.4, -0.9, 0.9, 1.0, 1.85)
    mb.box('amber_dark', -2.0, -1.6, -0.88, 0.88, 1.0, 1.75); mb.box('amber', -1.95, -1.65, -0.8, 0.8, 1.75, 1.95)   # contrepoids
    mb.box('black', -1.0, -0.2, -0.7, 0.7, 1.95, 2.02)   # grilles du capot
    mb.box('amber', 0.05, 1.25, -1.0, -0.05, 1.0, 2.0); mb.box('glass', 0.15, 1.3, -0.95, -0.12, 1.45, 2.9)
    mb.box('white', 0.1, 1.35, -1.0, -0.08, 2.9, 3.0); mb.bar('black', (0.2, -0.95, 1.5), (0.2, -0.95, 2.9), 0.07); mb.bar('black', (1.25, -0.95, 1.5), (1.25, -0.95, 2.9), 0.07)
    mb.tube('black', (-1.2, 0.7, 1.95), (-1.2, 0.7, 2.7), 0.1, n=8)
    # équipement : flèche coudée, balancier, godet à dents, vérins hydrauliques : 4 poses
    poses = [((0.9, 1.7), (3.2, 3.2), (5.0, 1.2), -60), ((0.9, 1.7), (3.0, 3.9), (4.9, 3.1), -20), ((0.9, 1.7), (2.6, 4.2), (3.7, 4.4), 15), ((0.9, 1.7), (2.9, 3.5), (4.5, 1.9), -45)]
    (a, b, c, ang) = poses[f]; mid = (a[0] + (b[0] - a[0]) * 0.45, a[1] + (b[1] - a[1]) * 0.45 + 0.55)
    mb.bar('amber', (a[0], 0.0, a[1]), (mid[0], 0.0, mid[1]), 0.42); mb.bar('amber', (mid[0], 0.0, mid[1]), (b[0], 0.0, b[1]), 0.38)
    mb.bar('amber_dark', (b[0], 0.0, b[1]), (c[0], 0.0, c[1]), 0.3)
    mb.tube('steel', (0.7, 0.0, 1.3), (mid[0] - 0.2, 0.0, mid[1] - 0.3), 0.09, n=8); mb.tube('steel', (b[0] - 0.5, 0.0, b[1] + 0.6), (b[0] + 0.1, 0.0, b[1] - 0.05), 0.08, n=8)
    # godet : coque inclinée, dents
    cu, cz = c; ca = math.radians(ang); du, dz = math.cos(ca), math.sin(ca)
    p = lambda s, h: (cu + du * s - dz * h, cz + dz * s + du * h)
    for vv in (-0.55, 0.55): mb.bar('steel', (p(-0.3, 0.0)[0], vv, p(-0.3, 0.0)[1]), (p(0.7, 0.0)[0], vv, p(0.7, 0.0)[1]), 0.1); mb.bar('steel', (p(0.7, 0.0)[0], vv, p(0.7, 0.0)[1]), (p(0.55, -0.7)[0], vv, p(0.55, -0.7)[1]), 0.1)
    mb.quad('steel', *[(lambda q: mb.W(q[0], vv, q[1]))(q) for vv, q in ((-0.55, p(-0.3, 0.0)), (0.55, p(-0.3, 0.0)), (0.55, p(0.55, -0.7)), (-0.55, p(0.55, -0.7)))])
    for vv in (-0.45, -0.15, 0.15, 0.45): mb.bar('black', (p(0.55, -0.7)[0], vv, p(0.55, -0.7)[1]), (p(0.78, -0.92)[0], vv, p(0.78, -0.92)[1]), 0.1)
    return mb, 6.0


def scene_mixer(f):
    mb = MB()
    mb.box('black', -4.0, 3.8, -0.8, 0.8, 0.62, 1.0)   # châssis
    for u in (-3.3, -2.1): mb.wheel(u, -1.1, 0.62, 0.62, 0.5); mb.wheel(u, 1.1, 0.62, 0.62, 0.5)
    mb.wheel(2.6, -1.1, 0.62, 0.62, 0.5); mb.wheel(2.6, 1.1, 0.62, 0.62, 0.5)
    for u in (-3.3, -2.1, 2.6): mb.box('black', u - 0.75, u + 0.75, -1.0, 1.0, 0.95, 1.15)   # garde-boue
    # cabine avancée : calandre, pare-brise incliné, pare-chocs, rétroviseur
    mb.box('white', 2.1, 4.1, -1.1, 1.1, 1.0, 2.0); mb.box('white', 2.2, 3.6, -1.08, 1.08, 2.0, 3.2); mb.quad('glass', mb.W(3.6, -1.0, 3.15), mb.W(3.6, 1.0, 3.15), mb.W(4.05, 1.0, 2.05), mb.W(4.05, -1.0, 2.05))
    mb.box('glass', 3.0, 3.1, -1.05, -1.0, 2.1, 3.0); mb.box('glass', 3.0, 3.1, 1.0, 1.05, 2.1, 3.0); mb.box('black', 4.0, 4.2, -1.1, 1.1, 1.0, 1.35); mb.box('black', 4.05, 4.12, -0.8, 0.8, 1.45, 1.9)
    mb.box('amber', 2.1, 4.12, -1.12, 1.12, 1.55, 1.7)
    # tambour : tronc de cône incliné, rayé en spirale (anneaux alternés décalés selon la phase), tête, trémie et goulotte
    segs = 14; z0, z1, u0, u1 = 3.45, 2.1, -3.7, 1.9; r0, r1 = 0.55, 1.35
    for i in range(segs):
        s0 = i / segs; s1 = (i + 1) / segs
        pa = (u0 + (u1 - u0) * s0, 0.0, z0 + (z1 - z0) * s0); pb = (u0 + (u1 - u0) * s1, 0.0, z0 + (z1 - z0) * s1)
        ra = r0 + (r1 - r0) * min(1.0, s0 * 1.6) ** 0.8; rb = r0 + (r1 - r0) * min(1.0, s1 * 1.6) ** 0.8
        mb.tube('amber' if (i + f) % 2 == 0 else 'white', pa, pb, ra, rb, n=14, caps=False)
    mb.tube('steel', (u0, 0, z0), (u0 - 0.5, 0, z0 + 0.18), 0.55, 0.3, n=12)   # trémie
    mb.tube('steel', (u1, 0, z1), (u1 + 0.1, 0, z1 - 0.06), r1, r1 * 0.9, n=14)
    mb.bar('steel', (u0 - 0.2, 0, z0 - 0.25), (u0 - 2.0, 0, z0 - 1.5), 0.45)   # goulotte relevée
    mb.box('steel', -3.4, -2.6, -0.5, 0.5, 1.0, 2.5); mb.bar('steel', (-3.4, 0.0, 2.5), (-1.7, 0.0, 2.9), 0.25)
    mb.bar('steel', (-3.9, 1.2, 1.2), (-3.9, 1.2, 3.0), 0.07); mb.bar('steel', (-3.9, 1.0, 1.2), (-3.9, 1.0, 3.0), 0.07)   # échelle
    return mb, 5.0


def scene_dump(f):
    mb = MB()
    mb.box('black', -3.8, 3.6, -0.85, 0.85, 0.62, 1.0)
    for u in (-3.0, -1.8): mb.wheel(u, -1.15, 0.65, 0.65, 0.55); mb.wheel(u, 1.15, 0.65, 0.65, 0.55)
    mb.wheel(2.5, -1.15, 0.65, 0.65, 0.55); mb.wheel(2.5, 1.15, 0.65, 0.65, 0.55)
    for u in (-3.0, -1.8, 2.5): mb.box('black', u - 0.8, u + 0.8, -1.05, 1.05, 1.0, 1.2)
    # cabine avancée, auvent protégeant le dessus, pare-brise incliné
    mb.box('white', 2.0, 4.0, -1.1, 1.1, 1.0, 2.0); mb.box('white', 2.1, 3.5, -1.08, 1.08, 2.0, 3.1); mb.quad('glass', mb.W(3.5, -1.0, 3.05), mb.W(3.5, 1.0, 3.05), mb.W(3.95, 1.0, 2.05), mb.W(3.95, -1.0, 2.05))
    mb.box('glass', 2.9, 3.0, -1.05, -1.0, 2.1, 2.95); mb.box('glass', 2.9, 3.0, 1.0, 1.05, 2.1, 2.95); mb.box('black', 3.95, 4.15, -1.1, 1.1, 1.0, 1.35)
    mb.box('white', 1.2, 3.6, -1.2, 1.2, 3.1, 3.3)   # auvent
    # benne : fond, parois à nervures, ridelle haute, chargement de déblais bombé
    mb.box('amber', -3.9, 1.7, -1.18, 1.18, 1.0, 1.2)
    mb.box('amber', -3.9, 1.7, -1.2, -1.1, 1.2, 2.5); mb.box('amber', -3.9, 1.7, 1.1, 1.2, 1.2, 2.5); mb.box('amber', -4.0, -3.85, -1.2, 1.2, 1.2, 2.5); mb.box('amber', 1.55, 1.75, -1.2, 1.2, 1.2, 3.1)
    for u in [-3.4 + 0.9 * k for k in range(6)]: mb.box('amber_dark', u, u + 0.12, -1.25, -1.2, 1.2, 2.5); mb.box('amber_dark', u, u + 0.12, 1.2, 1.25, 1.2, 2.5)
    mb.box('soil', -3.8, 1.5, -1.05, 1.05, 2.0, 2.45); mb.box('soil', -3.2, 0.9, -0.8, 0.8, 2.45, 2.8); mb.box('rubble', -2.4, 0.2, -0.5, 0.5, 2.8, 3.0)
    mb.tube('steel', (-3.6, 0.0, 1.0), (-1.6, 0.0, 1.3), 0.18, n=8)   # vérin de bascule
    return mb, 5.0


# ---------------------------------------------------------------------------------------------------- modules empilables : le jeu monte le VRAI bâtiment étage par étage (docs/journal/chantiers.md, « le bâtiment monte »)
MOD_B = {1: 3.8, 2: 8.0, 3: 12.6}   # demi-côté (m) de la structure du module ; le jeu met le module à la largeur du bâtiment
def scene_cylindre(kind):
    """volumes ronds empilables (rayon 5 m) : cy / cg / cr anneau de 4 m en acier, béton, rouge ; co toit conique ; cd dôme ; cp pieds de silo."""
    mb = MB(); N = 56; mat = {'cy': 'steel', 'cg': 'concrete', 'cr': 'rouge'}.get(kind)
    def anneau(m, r0, r1, z0, z1):
        for k in range(N):
            a, b = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
            mb.quad(m, *[MB.W(math.cos(t) * r, math.sin(t) * r, z) for t, r, z in ((a, r0, z0), (b, r0, z0), (b, r1, z1), (a, r1, z1))])
    if mat:
        anneau(mat, 5.0, 5.0, 0, 4.0); anneau(mat, 5.0, 4.7, 4.0, 4.0); anneau('ombre', 4.7, 4.7, 4.0, 0.3); anneau('ombre', 4.7, 0.01, 0.3, 0.3)
        for z in (0.0, 3.72): anneau(mat, 5.0, 5.13, z, z); anneau(mat, 5.13, 5.13, z, z + 0.28); anneau(mat, 5.13, 5.0, z + 0.28, z + 0.28)
        for k in range(12): a = 2 * math.pi * (k + 0.5) / 12; c, d = math.cos(a) * 5.02, math.sin(a) * 5.02; mb.box(mat, c - 0.05, c + 0.05, d - 0.05, d + 0.05, 0, 4.0)
        return mb, 4.6
    if kind == 'co':
        anneau('steel', 5.25, 5.25, 0, 0.35); anneau('steel', 5.25, 0.9, 0.35, 2.0); anneau('steel', 0.9, 0.9, 2.0, 2.7); anneau('steel', 0.9, 0.01, 2.7, 2.8)
        for k in range(16): a = 2 * math.pi * k / 16; mb.bar('galva', (math.cos(a) * 5.2, math.sin(a) * 5.2, 0.4), (math.cos(a) * 0.9, math.sin(a) * 0.9, 2.05), 0.09)
        return mb, 3.4
    if kind == 'cd':
        for i in range(12): a, b = math.pi / 2 * i / 12, math.pi / 2 * (i + 1) / 12; anneau('concrete', 5.0 * math.cos(a), max(0.01, 5.0 * math.cos(b)), 3.2 * math.sin(a), 3.2 * math.sin(b))
        return mb, 4.0
    for k in range(8):
        a, b = 2 * math.pi * (k + 0.5) / 8, 2 * math.pi * (k + 1.5) / 8; A, B = (math.cos(a) * 4.6, math.sin(a) * 4.6), (math.cos(b) * 4.6, math.sin(b) * 4.6)
        mb.box('steel', A[0] - 0.3, A[0] + 0.3, A[1] - 0.3, A[1] + 0.3, 0, 5.5); mb.bar('steel', (A[0], A[1], 0.6), (B[0], B[1], 4.9), 0.14); mb.bar('steel', (A[0], A[1], 5.1), (B[0], B[1], 5.1), 0.4)
        mb.box('concrete', A[0] - 0.6, A[0] + 0.6, A[1] - 0.6, A[1] + 0.6, 0, 0.25)
    anneau('ombre', 4.6, 1.2, 5.4, 3.2)
    return mb, 6.0


def scene_module(kind, n):
    """et : un étage de gros œuvre (dalle, poteaux, étais, noyau) ; ht : dernier niveau (dalle fraîche, ferraillage en attente, banches, garde-corps, matériaux) ; ec : un étage d'échafaudage et filet sur les deux faces visibles."""
    B = MOD_B[n]; fh = 3.2; mb = MB(); rnd = random.Random(40 + n); nb = {1: 2, 2: 4, 3: 6}[n]; xs = [-B + 0.25 + (2 * B - 0.5) * i / nb for i in range(nb + 1)]
    cs = 1.3 if n == 1 else 2.0
    if kind == 'et':
        mb.box('concrete', -B - 0.12, B + 0.12, -B - 0.12, B + 0.12, 0, 0.26, top='concrete_new')
        for i, x in enumerate(xs):
            for j, y in enumerate(xs):
                mb.box('concrete', x - 0.21, x + 0.21, y - 0.21, y + 0.21, 0.26, fh)
        mb.box('concrete', -cs - 0.4, cs - 0.4, -cs - 0.4, cs - 0.4, 0.26, fh)                                  # noyau d'escalier
        for a in range(nb * 2):                                                                                  # étais métalliques et bastaings sous la dalle du dessus
            for b_ in range(nb * 2):
                x = -B + 1.0 + (2 * B - 2.0) * a / (nb * 2 - 1); y = -B + 1.0 + (2 * B - 2.0) * b_ / (nb * 2 - 1)
                if (a + b_) % 2 == 0: mb.box('amber_dark', x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0.26, fh - 0.12)
        for a in range(nb): y = -B + 1.0 + (2 * B - 2.0) * a / max(1, nb - 1); mb.box('wood', -B + 0.5, B - 0.5, y - 0.06, y + 0.06, fh - 0.14, fh)
        for f in ('u', 'v'):                                                                                     # garde-corps de rive et matériaux près du bord
            for z in (0.75, 1.25): (mb.bar('amber', (B + 0.02, -B, z), (B + 0.02, B - 0.05, z), 0.05) if f == 'u' else mb.bar('amber', (-B, B + 0.02, z), (B - 0.05, B + 0.02, z), 0.05))
        for q in range(nb + 1): u = -B + 0.9 + (2 * B - 2.6) * (q + 0.4) / (nb + 1) + 0.05 * q; mb.box(rnd.choice(['concrete_new', 'brick', 'white', 'wood']), u - 0.5, u + 0.5, B - 1.3, B - 0.5, 0.26, 0.26 + rnd.uniform(0.5, 1.1)) if q % 2 == 0 else mb.box(rnd.choice(['concrete_new', 'brick', 'wood']), B - 1.3, B - 0.5, u - 0.5, u + 0.5, 0.26, 0.26 + rnd.uniform(0.5, 1.1))
        mb.box('cache', -B - 0.12, B + 0.12, -B - 0.12, B + 0.12, fh + 0.01, fh + 0.3)   # dalle du dessus : fait de l'ombre, invisible à la caméra
        return mb, fh + 1
    if kind in ('ht', 'hu'):   # deux variantes, alternées d'un étage à l'autre : le chantier ne « monte » pas comme un ascenseur
        alt = kind == 'hu'; q0 = 2 if alt else 0
        mb.box('concrete_new', -B - 0.12, B + 0.12, -B - 0.12, B + 0.12, 0, 0.26)
        for i, x in enumerate(xs):
            for j, y in enumerate(xs):
                if (i + j * 3 + n + q0) % 4 == 0 and i < nb: mb.box('wood', x - 0.34, x + 0.34, y - 0.34, y + 0.34, 0.26, 2.7); mb.box('amber', x - 0.4, x + 0.4, y - 0.4, y + 0.4, 1.3, 1.42)   # poteau en cours de coffrage
                for dx, dy in ((-0.13, -0.13), (0.13, -0.13), (0.13, 0.13), (-0.13, 0.13)): mb.bar('rebar', (x + dx, y + dy, 0.26), (x + dx, y + dy, 1.75 if (i + j * 3 + n + q0) % 4 else 3.3), 0.05)
        mb.box('concrete', -cs - 0.4, cs - 0.4, -cs - 0.4, cs - 0.4, 0.26, 1.3 if alt else 2.6); mb.box('steel', -cs - 0.5, cs - 0.3, cs - 0.42, cs - 0.3, 0.3, 2.9)                                         # noyau en avance, banche
        for t in range(int(2 * B / 0.5)):                                                                       # treillis soudé posé sur la moitié de la dalle
            u = -B + 0.4 + t * 0.5
            if alt:   # treillis sur l'autre moitié (côté u+)
                if u < B - 0.4: mb.box('rebar', 0.2, B - 0.4, u - 0.02, u + 0.02, 0.28, 0.31)
                if 0.2 + t * 0.5 < B - 0.4: mb.box('rebar', 0.2 + t * 0.5 - 0.02, 0.2 + t * 0.5 + 0.02, -B + 0.4, B - 0.4, 0.31, 0.34)
                continue
            if u < B - 0.4: mb.box('rebar', u - 0.02, u + 0.02, 0.2, B - 0.4, 0.28, 0.31)
            if 0.2 + t * 0.5 < B - 0.4: mb.box('rebar', -B + 0.4, B - 0.4, 0.2 + t * 0.5 - 0.02, 0.2 + t * 0.5 + 0.02, 0.31, 0.34)
        for z in (0.8, 1.3):
            for a, b_ in (((B, -B + 0.04), (B, B - 0.04)), ((-B + 0.04, B), (B - 0.04, B)), ((-B + 0.04, -B), (B - 0.04, -B)), ((-B, -B + 0.04), (-B, B - 0.04))): mb.bar('amber', (a[0], a[1], z), (b_[0], b_[1], z), 0.06)
        for t in range(nb * 2 + 1):
            q = -B + 2 * B * t / (nb * 2)
            for p in (((B, q), (q, B), (-B, q), (q, -B)) if 0 < t < nb * 2 else ((B, q), (-B, q))): mb.box('amber', p[0] - 0.04, p[0] + 0.04, p[1] - 0.04, p[1] + 0.04, 0.26, 1.35)
        def lift(f):   # objets posés sur la dalle
            m2 = MB(); f(m2)
            for mat, (v, fc) in m2.mats.items(): i0 = len(mb._m(mat)[0]); mb._m(mat)[0].extend([(p[0], p[1], p[2] + 0.26) for p in v]); mb._m(mat)[1].extend([tuple(i + i0 for i in ff) for ff in fc])
        if alt: lift(lambda m: pallet_blocks(m, -B + 1.5, B - 1.5)); lift(lambda m: lumber_stack(m, B * 0.35, -B + 1.4, L=2.4 if n == 1 else 3.4))
        else: lift(lambda m: pallet_blocks(m, B - 1.5, -B + 1.4)); lift(lambda m: lumber_stack(m, -B * 0.35, B - 1.3 if n > 1 else B - 1.1, L=2.4 if n == 1 else 3.4))
        if n > 1 and alt: lift(lambda m: rebar_bundle(m, -B * 0.5, -B * 0.3, L=4.5)); lift(lambda m: pallet_blocks(m, -B + 3.2, -B * 0.55))
        elif n > 1: lift(lambda m: rebar_bundle(m, B * 0.4, -B * 0.55, L=4.5)); lift(lambda m: pallet_blocks(m, B - 3.2, -B + 1.4, rows=2)); lift(lambda m: pallet_blocks(m, B - 1.6, B * 0.35))
        return mb, 6.0
    # murs qui montent par assises : ma / mb (rez, 1,1 m puis 2,1 m), na / nb (étages) ; p* : mêmes volumes en ossature d'acier seule (magasins vitrés, entrepôts, installations)
    acier = kind in ('pu', 'pw', 'pv', 'pt'); part = {'ma': 1.15, 'na': 1.15, 'mb': 2.15, 'nb': 2.15}.get(kind)
    if acier: kind = 'm' + kind[1]
    elif part: kind = 'mw' if kind[0] == 'm' else 'mv'
    if kind in ('mu', 'mw', 'mv', 'mt'):   # mu : hall d'un niveau ; hall plus haut = mw (pied, dallage) + mv (milieu) + mt (tête, charpente)
        pied, tete = kind in ('mu', 'mw'), kind in ('mu', 'mt')
    if kind in ('mu', 'mw', 'mv', 'mt'):   # bâtiment bas : dallage, murs en maçonnerie avec baies, portiques et pannes d'acier, sans couverture (on voit l'intérieur)
        if pied and not acier: mb.box('concrete_new', -B - 0.12, B + 0.12, -B - 0.12, B + 0.12, 0, 0.2)   # ossature d'acier : la dalle est dessinée par le jeu, à l'intérieur de la clôture
        tk = 0.3; nw = {1: 3, 2: 6, 3: 9}[n]; H = 3.0 if tete else fh + 0.2; Z0 = 0.2
        if part: fh = part + 0.45   # poteaux un peu plus hauts que l'assise en cours
        for side in range(0 if acier else 4):
            for i in range(nw):
                a0 = -B + 2 * B * i / nw; a1 = -B + 2 * B * (i + 1) / nw; m = (a1 - a0) * 0.24; ouv = (i + side) % 3 != 2; haut = part - 0.35 * ((i * 5 + side * 3 + n) % 3) if part else H if (i * 5 + side * 3 + n) % 7 or not tete else 2.0
                def pan(b0, b1, z0, z1, mat='brick'):
                    e = 0.025 if mat != 'brick' else 0.0; c0, c1 = (B - tk - e, B + e) if side < 2 else (-B - e, -B + tk + e)
                    if side % 2: b0 = max(b0, -B + tk + 0.004); b1 = min(b1, B - tk - 0.004)   # pas de faces confondues aux angles
                    mb.box(mat, c0, c1, b0, b1, z0, z1) if side % 2 == 0 else mb.box(mat, b0, b1, c0, c1, z0, z1)
                if ouv: pan(a0, a0 + m, 0.2, haut); pan(a1 - m, a1, 0.2, haut); pan(a0 + m, a1 - m, 0.2, min(1.0, haut)); (pan(a0 + m, a1 - m, 2.35, haut), pan(a0 + m * 0.7, a1 - m * 0.7, 2.18, 2.42, 'concrete_new')) if haut > 2.4 else None
                else: pan(a0, a1, 0.2, haut)
        for i in range(nb + 1):   # portiques : poteaux et poutres d'acier ; pannes
            x = xs[i]; q = max(0.35, tk + 0.1)
            z0 = lambda dos: (-1.9 if n == 3 and dos else 0.0) if acier and pied else 0.2 if pied else 0.0   # grand hall : la rangée du fond descend jusqu'au pied de la clôture
            for y in (-B + q, B - q): mb.box('steel', x - 0.11, x + 0.11, y - 0.11, y + 0.11, z0(y < 0 or i == 0), 3.29 if tete else fh)
            if acier and 0 < i < nb:
                for y in (-B + q, B - q): mb.box('steel', y - 0.11, y + 0.11, x - 0.11, x + 0.11, z0(y < 0), 3.29 if tete else fh)   # potelets de pignon
            if tete: mb.box('steel', x - 0.12, x + 0.12, -B + 0.1, B - 0.1, 3.3, 3.62)
        for j in range(nb * 2 + 1 if tete else 0): y = -B + 0.3 + (2 * B - 0.6) * j / (nb * 2); mb.box('galva', -B + 0.1, B - 0.1, y - 0.06, y + 0.06, 3.62, 3.76)
        if acier:   # lisses et croix de contreventement
            for f in range(4):
                Q = (lambda a, z: (B - 0.2, a, z), lambda a, z: (a, B - 0.2, z), lambda a, z: (-B + 0.2, a, z), lambda a, z: (a, -B + 0.2, z))[f]
                mb.bar('steel', Q(-B + 0.2, fh - 0.1), Q(B - 0.2, fh - 0.1), 0.2); w_ = 2 * B / nb
                mb.bar('galva', Q(-B + 0.3, 0.3), Q(-B + w_, fh - 0.2), 0.08); mb.bar('galva', Q(-B + w_, 0.3), Q(-B + 0.3, fh - 0.2), 0.08)
        def lift(f):
            m2 = MB(); f(m2)
            for mat, (v, fc) in m2.mats.items(): i0 = len(mb._m(mat)[0]); mb._m(mat)[0].extend([(p[0], p[1], p[2] + 0.2) for p in v]); mb._m(mat)[1].extend([tuple(i + i0 for i in ff) for ff in fc])
        if pied: lift(lambda m: pallet_blocks(m, B * 0.45, B * 0.35)); lift(lambda m: lumber_stack(m, -B * 0.4, B * 0.45, L=2.2 if n == 1 else 3.2))
        return mb, fh + 1.6
    # échafaudage : façade u+ et façade v+ ; deux planchers par étage, garde-corps, croix, filet clair très transparent
    off, g = 1.0, 0.18; o0, o1 = B + g, B + g + off; nbay = {1: 4, 2: 7, 3: 11}[n]
    for face in ('u', 'v'):
        P = (lambda a, d, z: (d, a, z)) if face == 'u' else (lambda a, d, z: (a, d, z)); L0, L1 = -B - 0.1, (o1 if face == 'u' else o0 - 0.3)
        for i in range(nbay + 1):
            a = L0 + (L1 - L0) * i / nbay
            for d in (o0, o1): mb.bar('galva', P(a, d, 0), P(a, d, fh - 0.01), 0.09)
            mb.bar('galva', P(a, o0, 0.02), P(a, o1, 0.02), 0.07)
            if i < nbay and i % 3 == 0: b_ = L0 + (L1 - L0) * (i + 1) / nbay; mb.bar('galva', P(a, o1, 0), P(b_, o1, fh), 0.06)
        for z in (0.0,):
            (mb.box('wood', o0, o1 - 0.04, L0, L1, z, z + 0.08) if face == 'u' else mb.box('wood', L0, L1, o0, o1 - 0.04, z, z + 0.08))
            for dz in (0.5, 1.0): mb.bar('galva', P(L0, o1, z + dz), P(L1, o1, z + dz), 0.055)
            mb.bar('wood_old', P(L0, o1 + 0.03, z + 0.12), P(L1, o1 + 0.03, z + 0.12), 0.1)
    return mb, fh + 1


# ---------------------------------------------------------------------------------------------------- Blender : scène, caméra, rendu
def setup_scene(bpy, mathutils, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = samples; cy.use_denoising = True
    try: cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    cy.max_bounces = 4; cy.diffuse_bounces = 3; cy.glossy_bounces = 2; cy.transparent_max_bounces = 6
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
    sc.render.resolution_percentage = 100
    # ciel diffus froid + soleil du jeu (gabarit)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.66, 0.70, 0.78, 1); bg.inputs['Strength'].default_value = 0.34; sc.world = w
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 5.4; sd.angle = math.radians(3.0); sd.color = (1.0, 0.9, 0.74)
    so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so)
    so.rotation_euler = mathutils.Vector((0.80, 0.35, -0.70)).normalized().to_track_quat('-Z', 'Y').to_euler()
    return sc


def set_camera(bpy, mathutils, sc, res, anchor_px, ppc):
    """caméra orthographique du gabarit ; le point (0, 0, 0) monde est projeté sur le pixel anchor_px de l'image res = (w, h)."""
    from bpy_extras.object_utils import world_to_camera_view
    px_m = ppc / (CASE * math.sqrt(2)); L = max(res); rot = (90 - GAB.ELEV_DEG, 0.0, GAB.AZIM_DEG)
    cd = bpy.data.cameras.new('cam'); cd.type = 'ORTHO'; cd.ortho_scale = L / px_m; cd.clip_start = 0.1; cd.clip_end = 1000
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = tuple(math.radians(x) for x in rot)
    R = mathutils.Euler(co.rotation_euler).to_matrix(); fwd = R @ mathutils.Vector((0, 0, -1)); co.location = tuple(-100.0 * fwd[i] for i in range(3))
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    def pix(pt):
        v = world_to_camera_view(sc, co, mathutils.Vector(pt)); return v.x * res[0], (1 - v.y) * res[1]
    def at(sx, sy):
        cd.shift_x = sx; cd.shift_y = sy; bpy.context.view_layer.update(); return pix((0, 0, 0))
    x0, y0 = at(0.0, 0.0); xa, _ = at(0.1, 0.0); _, yb = at(0.0, 0.1)
    kx = (xa - x0) / 0.1; ky = (yb - y0) / 0.1          # pixels par unité de décalage (signe compris)
    sx = (anchor_px[0] - x0) / kx; sy = (anchor_px[1] - y0) / ky
    x1, y1 = at(sx, sy)
    assert abs(x1 - anchor_px[0]) < 0.8 and abs(y1 - anchor_px[1]) < 0.8, 'ancre : (%.1f, %.1f) attendu %s' % (x1, y1, anchor_px)
    return co, pix


def render_one(name, builder, cam_kind, args, M, bpy, mathutils):
    t0 = time.time()
    sc = setup_scene(bpy, mathutils, args.samples)
    M2 = build_materials(bpy)
    mb, hgt = builder[0], builder[1]
    for ob in mb.build(bpy, M2, name):
        if ob.name.endswith('_cache'): ob.visible_camera = False
    res, anchor, meta = cam_kind(hgt)
    co, pix = set_camera(bpy, mathutils, sc, res, anchor, args.ppc)
    sc.render.filepath = os.path.join(args.sortie, name + '.png')
    bpy.ops.render.render(write_still=True)
    # vérification : le losange de la dalle (sprites de site) tombe aux pixels annoncés
    chk = ''
    if 'dia' in meta:
        h = meta['half']; P = lambda u, v: pix((u, -v, 0))
        dia = [P(-h, -h), P(h, -h), P(h, h), P(-h, h)]   # haut, droite, bas, gauche (u, v) -> (X, -Y)
        pen = [abs((dia[2][1] - dia[3][1]) / (dia[2][0] - dia[3][0]))]
        chk = ' pente %.4f' % pen[0]; assert abs(pen[0] - 0.5) < 0.005, 'pente de dalle %.4f' % pen[0]
        meta['dia'] = [[round(p[0], 1), round(p[1], 1)] for p in dia]
    if 'dia' not in meta:   # accessoire : recadré sur la silhouette ; ancre (pied) recalculée
        from PIL import Image
        fp = os.path.join(args.sortie, name + '.png'); im = Image.open(fp).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        if bb:
            bb = (max(0, bb[0] - 2), max(0, bb[1] - 2), min(im.width, bb[2] + 2), min(im.height, bb[3] + 2)); im.crop(bb).save(fp)
            anchor = (anchor[0] - bb[0], anchor[1] - bb[1]); res = (bb[2] - bb[0], bb[3] - bb[1])
        meta['anc'] = [round(anchor[0], 1), round(anchor[1], 1)]; meta['w'], meta['h'] = res
    print('%s %s px %.0fs%s' % (name, res, time.time() - t0, chk), flush=True)
    return meta


def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--ppc', type=int, default=PPC); ap.add_argument('--samples', type=int, default=SAMPLES)
    ap.add_argument('--sortie', default=OUT); ap.add_argument('--liste', action='store_true')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    args = ap.parse_args(argv)
    import bpy, mathutils
    os.makedirs(args.sortie, exist_ok=True)
    meta = json.load(open(META)) if os.path.exists(META) else {}
    jobs = []
    for n in (1, 2, 3, 4):
        for s in (1, 2, 3, 4, 5, 6): jobs.append(('chantier_n%d_e%d' % (n, s), ('site', n, s)))
        jobs.append(('chantier_n%d_av' % n, ('site', n, 7)))
        for s in (4, 5): jobs.append(('chantier_n%d_b%d' % (n, s), ('site', n, s, True)))
    for c in 'gd':
        for e in (1, 2, 3): jobs.append(('chantier_%s1_e%d' % (c, e), ('site', 1, e, False, c)))
        jobs.append(('chantier_%s1_av' % c, ('site', 1, 7, False, c)))
    for var in ('b', 'h'):
        for k in range(12): jobs.append(('chantier_grue_%s_%d' % (var, k), ('grue', var, k)))
    for f in range(4): jobs.append(('chantier_pelle_%d' % f, ('pelle', f)))
    for f in range(2): jobs.append(('chantier_toupie_%d' % f, ('toupie', f)))
    jobs.append(('chantier_benne', ('benne', 0)))
    for n in (1, 2, 3):
        for k in ('et', 'ht', 'hu', 'ec', 'mu', 'mw', 'mv', 'mt', 'ma', 'mb', 'na', 'nb', 'pu', 'pw', 'pv', 'pt'): jobs.append(('chantier_%s_%d' % (k, n), ('module', k, n)))
    for k in ('cy', 'cg', 'cr', 'co', 'cd', 'cp'): jobs.append(('chantier_%s' % k, ('cylindre', k)))
    if args.liste:
        print('\n'.join(j[0] for j in jobs)); return
    only = [x for x in args.only.split(',') if x]
    for name, spec in jobs:
        if only and not any(name == o or name.startswith(o) for o in only): continue
        ppc = args.ppc
        if spec[0] == 'site':
            n, s = spec[1], spec[2]
            global DEMI2; DEMI2 = spec[4] if len(spec) > 4 else ''
            mb, S, hgt = scene_site(n, s, len(spec) > 3 and spec[3])
            cam = GAB.camera((n, n), ppc, hgt, marge_px=16)
            def cam_kind(hh, cam=cam, n=n):
                return cam['res'], (cam['res'][0] / 2.0, cam['yc']), dict(dia=[[0, 0]] * 4, half=5.0 * n, cases=[n, n], w=cam['res'][0], h=cam['res'][1])
            m = render_one(name, (mb, hgt), cam_kind, args, None, bpy, mathutils)
            m.update(dict(kind='site', n=n, stage=s, ppc=ppc)); meta[name] = m
        else:
            if spec[0] == 'grue': mb, hgt = scene_crane(spec[1], spec[2], 12)
            elif spec[0] == 'pelle': mb, hgt = scene_excavator(spec[1])
            elif spec[0] == 'toupie': mb, hgt = scene_mixer(spec[1])
            elif spec[0] == 'module': mb, hgt = scene_module(spec[1], spec[2])
            elif spec[0] == 'cylindre': mb, hgt = scene_cylindre(spec[1])
            else: mb, hgt = scene_dump(spec[1])
            ext = {'grue': 36.0, 'pelle': 7.0, 'toupie': 6.0, 'benne': 6.0, 'cylindre': 6.5, 'module': 1.5 * MOD_B.get(spec[-1], 4) + 3 if spec[0] == 'module' else 0}[spec[0]]   # demi-étendue au sol (m)
            def cam_kind(hh, ext=ext, kind=spec[0]):
                pxm = ppc / (CASE * math.sqrt(2)); wpx = int(math.ceil(2 * ext * pxm * 0.82)) + 8; hpx = int(math.ceil((hh * 8.091 * ppc / 132 + ext * pxm * 0.9))) + 8
                if kind != 'grue': wpx = int(math.ceil(2 * ext * pxm * 0.82)) + 8; hpx = int(math.ceil(hh * 8.091 * ppc / 132 + ext * pxm * 0.7)) + 12
                if kind == 'cylindre': wpx = int(3.0 * ext * pxm); hpx = int(hh * 8.091 * ppc / 132 + 1.5 * ext * pxm); return (wpx, hpx), (wpx / 2.0, hpx - 0.75 * ext * pxm), dict(kind=kind, demi=5.0)
                if kind == 'module': wpx = int(2.9 * ext * pxm); hpx = int(hh * 8.091 * ppc / 132 + 1.5 * ext * pxm); return (wpx, hpx), (wpx / 2.0, hpx - 0.75 * ext * pxm), dict(kind=kind, demi=MOD_B[spec[2]])
                return (wpx, hpx), (wpx / 2.0, hpx - (ext * pxm * 0.42 if kind == 'grue' else ext * pxm * 0.3) - 4), dict(kind=kind)
            m = render_one(name, (mb, hgt), cam_kind, args, None, bpy, mathutils)
            m.update(dict(kind=spec[0], ppc=ppc)); meta[name] = m
        json.dump(meta, open(META, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
