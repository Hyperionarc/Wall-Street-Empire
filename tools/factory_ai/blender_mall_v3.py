#!/usr/bin/env python3
"""Mall central v3 : décor du hall (blender_mall_int.py) en 2 × la taille du panneau, découpe par plans et visiteurs animés.
    python3 blender_mall_v3.py <sortie> decor|ferme|plans|marcheurs [échantillons] [fils]
  decor     : boutiques ouvertes, groupes assis ou en conversation ; ferme : rideaux baissés, personne
  plans     : image d'identifiants (une couleur par objet) : le jeu redessine l'objet devant les visiteurs qui passent derrière
  marcheurs : planche 8 personnes × 8 caps × 7 images (6 de marche, 1 debout), même caméra, même lumière
"""
import sys, os, math, random, json, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blender_mall_int as B
import bpy
from mathutils import Vector
out, quoi = sys.argv[1], sys.argv[2]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 32; fils = int(sys.argv[4]) if len(sys.argv) > 4 else 2
RS = 2.0; os.makedirs(out, exist_ok=True)
a = types.SimpleNamespace(spp=spp, threads=fils, rs=RS, expo=0.0, soleil=3.0, ciel=0.55, rapide=False)
B.effacer(); sc = B.regler_rendu(a); co = B.camera(sc, RS); B.verifier_projection(sc, co); B.lumiere_et_monde(sc, a)

# ---- groupes : chaque face retient l'objet auquel elle appartient
GR = {'cur': 0, 'noms': ['fond'], 'd': [0]}
_poly = B.MB.poly
def poly(self, pts, col, mre=(0.6, 0.0, 0.0)):
    _poly(self, pts, col, mre)
    if not hasattr(self, 'g'): self.g = []
    self.g.append(GR['cur'])
B.MB.poly = poly
def groupe(nom, d):
    GR['noms'].append(nom); GR['d'].append(round(d, 2)); GR['cur'] = len(GR['noms']) - 1
def emballe(nom_f, nom, fd):
    f = getattr(B, nom_f)
    def g(env, *k, **kw):
        groupe(nom, fd(*k)); r = f(env, *k, **kw); GR['cur'] = 0; return r
    setattr(B, nom_f, g)
emballe('construire_verriere', 'toit', lambda *k: 99); emballe('construire_escalators', 'esc', lambda *k: 17); emballe('construire_ascenseur', 'ascenseur', lambda *k: 5.2)
emballe('fontaine', 'fontaine', lambda *k: 18); emballe('arbre', 'arbre', lambda x, y, *k: x + y); emballe('banc', 'banc', lambda x, y, *k: x + y)
emballe('kiosque', 'kiosque', lambda x, y, *k: x + y); emballe('chariot', 'chariot', lambda x, y, *k: x + y); emballe('totem', 'totem', lambda x, y, *k: x + y)
emballe('parasol', 'parasol', lambda cx, cy, *k: cx / B.E - cy / B.E); emballe('table_ronde', 'table', lambda cx, cy, *k: cx / B.E - cy / B.E); emballe('chaise_bistro', 'chaise', lambda cx, cy, *k: cx / B.E - cy / B.E)
# tables et chaises des vitrines : font partie du fond (dessinées pendant interieur())
_int = B.interieur
def interieur(env, *k):
    s0, s1 = B.table_ronde, B.chaise_bistro; r = _int(env, *k); return r
_gal = B.construire_galerie
def galerie(env):
    n0 = len(env.S.f); _gal(env); groupe('rail', 1)
    i = GR['cur']; GR['cur'] = 0
    for q in range(n0, len(env.S.f)):
        zs = [env.S.v[j][2] for j in env.S.f[q]]
        if min(zs) >= B.Z1 - 0.005: env.S.g[q] = i
B.construire_galerie = galerie
_hum = B.humain
def humain(env, hx, hy, *k, **kw):
    if quoi != 'marcheurs': groupe('gens', hx + hy + 0.02)
    r = _hum(env, hx, hy, *k, **kw); GR['cur'] = 0; return r
B.humain = humain
B.FOULE = [e for e in B.FOULE if e[3] in ('discute', 'assis') and not (len(e) > 4 and e[4].get('galerie'))]
B.riders = lambda env, rnd: None
# grand écran : dégradé net en larges vagues, sans texture floue
_ecr = B.mat_ecran
def ecran():
    m = _ecr()
    for n in m.node_tree.nodes:
        if n.type == 'TEX_WAVE': n.inputs['Scale'].default_value = 1.1; n.inputs['Distortion'].default_value = 1.4; n.inputs['Detail'].default_value = 0.0; n.wave_profile = 'SIN'
    return m
B.mat_ecran = ecran

if quoi in ('decor', 'ferme'):
    env = B.assembler(a, avec_foule=quoi == 'decor', ferme=quoi == 'ferme'); B.sortir_scene(env, sc)
elif quoi == 'plans':
    env = B.assembler(a, avec_foule=True, ferme=False)
    E1 = B.E
    noms, ds = GR['noms'], GR['d']; esc = noms.index('esc'); noms += ['esc1', 'esc2']; ds += [17.1, 17.2]; e1, e2 = len(noms) - 2, len(noms) - 1
    m = bpy.data.materials.new('id'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    nt.links.new(at.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs['Emission'], o.inputs['Surface'])
    for mb in env.mbs():
        if mb in (env.G, env.Gv, env.Gt, env.W) or not mb.f: continue
        for q, f in enumerate(mb.f):
            g = mb.g[q]
            if g == esc:
                ys = [-mb.v[j][1] / E1 for j in f]; y = sum(ys) / len(ys)
                if y > 11.07: g = e2
                elif 10.0 < y < 10.40 and max(ys) - min(ys) < 0.12: g = e1
            mb.c[q] = ((g * 4 + 2) / 255.0,) * 3
        mb.build(m)
    for ob in [x for x in bpy.data.objects if x.type == 'MESH' and x.name.startswith(('sol', 'galerie_sol'))]: ob.data.materials.clear(); ob.data.materials.append(m); [ob.data.color_attributes.remove(c) for c in list(ob.data.color_attributes)]
    sc.cycles.samples = 1; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False; sc.render.filter_size = 0.01; sc.cycles.pixel_filter_type = 'BOX'; sc.view_settings.view_transform = 'Raw'; sc.cycles.max_bounces = 0
    json.dump({'noms': noms, 'd': ds}, open(os.path.join(out, 'plans.json'), 'w'))
else:
    CW, CH = 46, 80; NC, NR = 28, 16    # 28 colonnes = 4 caps × 7 images ; 16 rangées = 8 personnes × 2
    sc.render.resolution_x, sc.render.resolution_y = int(CW * NC * RS), int(CH * NR * RS); W, H = sc.render.resolution_x, sc.render.resolution_y
    cd = co.data; cd.ortho_scale = max(W, H) / (B.PPM * RS); cd.shift_x = (W / 2 - B.OX * RS) / max(W, H); cd.shift_y = -(H / 2 - B.OY * RS) / max(W, H); cd.clip_end = 900
    vue = co.matrix_world.to_quaternion() @ Vector((0, 0, -1)); env = B.Env(a); env.ecran = None; L = B.lin
    GENS = [dict(peau=0, cheveux=1, coiffure='court', haut='#2f4a6b', bas='#232a3a', h=1.80), dict(peau=1, cheveux=0, coiffure='long', haut='#a8453a', bas='#3a3f4a', h=1.68, sac='main'),
            dict(peau=3, cheveux=0, coiffure='court', haut='#d8d0be', bas='#5a4a3a', h=1.84, sac='dos'), dict(peau=0, cheveux=4, coiffure='queue', haut='#4b7a68', bas='#6a7a96', h=1.66, sac='cabas', sac_cote='l'),
            dict(peau=5, cheveux=5, coiffure='court', haut='#7a6a52', bas='#1b1d22', h=1.74), dict(peau=2, cheveux=0, coiffure='chignon', haut='#c99a3a', bas='#2b2f3a', h=1.70, robe=True),
            dict(peau=4, cheveux=0, coiffure='court', haut='#3f6f9e', bas='#8a7a62', h=1.78, sac='cabas', sac_cote='r'), dict(peau=1, cheveux=2, coiffure='queue', haut='#d9705a', bas='#3d4f78', h=1.24, enfant=True)]
    for i, p in enumerate(GENS):
        p = dict(p); p['peau'] = B.PEAUX[p['peau']]; p['cheveux'] = B.CHEVEUX[p['cheveux']]; p['haut'] = L(p['haut']); p['bas'] = L(p['bas']); p['chaussures'] = B.CHAUSS[i % 2]; p['manches_courtes'] = i in (3, 7); h = p.pop('h')
        for cap in range(8):
            for k in range(7):
                c = (cap % 4) * 7 + k; r = i * 2 + cap // 4; px = (c + 0.5) * CW; py = (r + 1) * CH - 9
                s_ = (px - B.OX) / 36.0; t_ = (py - B.OY) / 18.0; x, y = (t_ + s_) / 2, (t_ - s_) / 2
                dec = vue * (((c * 7 + r * 5) % 17) - 8) * 8.0
                T = B.Matrix.Translation(dec)
                for mb in env.mbs(): mb.push(T)
                _hum(env, x, y, cap * 45.0, 'marche' if k < 6 else 'debout', h=h, rnd=random.Random(i * 31 + 5), phase=(k + 0.5) * math.pi / 3, **p)
                for mb in env.mbs(): mb.pop()
    B.sortir_scene(env, sc)
sc.render.filepath = os.path.join(out, quoi + '.png'); bpy.ops.render.render(write_still=True); print('ecrit', quoi, flush=True)
