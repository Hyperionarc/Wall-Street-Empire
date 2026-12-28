#!/usr/bin/env python3
"""Foin, ensilage, paille, balles : relief réel (champs de hauteur bruités) + milliers de brins (rubans) teintés, matières à grain fin.
Aucun aplat : tout est modelé (tas mangés côté cornadis, restes repoussés, litière avec empreintes, balles filetées / ficelées).
Repère : P(u, v, z) = (u, -v, z) comme le reste de la laiterie. Ne se lance pas seul."""
import math, random
import numpy as np
import bpy
from mathutils import Vector, Matrix
from blender_laiterie_lib import mat_bruit
from blender_iso_commun import Builder, mat_simple, _n, _lk, _principled, _rgba, coords_triplanaires


# ---------------------------------------------------------------------------------------------------------------- outils
class BuilderSansRecalc(Builder):
    """Comme Builder mais garde l'orientation des faces telle que construite (surfaces ouvertes : les normales vers le haut sont voulues)."""
    def finish(self, collection=None, recalc=False):
        return super().finish(collection, False)


class Bruit:
    """Bruit de valeur lisse 2D, vectorisé (numpy), reproductible."""
    def __init__(self, seed):
        self.t = np.random.RandomState(int(seed) % (2 ** 32)).rand(97, 97)

    def __call__(self, x, y, f=1.0):
        x = np.asarray(x, float) * f; y = np.asarray(y, float) * f
        xi = np.floor(x).astype(int); yi = np.floor(y).astype(int); fx = x - xi; fy = y - yi
        sx = fx * fx * (3 - 2 * fx); sy = fy * fy * (3 - 2 * fy)
        T = self.t; n = 97
        a = T[xi % n, yi % n]; b = T[(xi + 1) % n, yi % n]; c = T[xi % n, (yi + 1) % n]; d = T[(xi + 1) % n, (yi + 1) % n]
        return (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy

    def fbm(self, x, y, f=1.0, octaves=4, gain=0.5):
        s = 0.0; a = 1.0; tot = 0.0
        for o in range(octaves):
            s = s + a * self(x + 13.7 * o, y - 7.3 * o, f * (2 ** o)); tot += a; a *= gain
        return s / tot


def sstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------------------------------------------- matières
def _noise(nt, co, echelle, detail=4.0, rugosite=0.5):
    n = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, co, n.inputs['Vector']); n.inputs['Scale'].default_value = echelle; n.inputs['Detail'].default_value = detail
    return n


def mat_fourrage(nom, c_a, c_b, c_c, rug=0.88, patch=1.3, grain=70.0, bump=1.1, fin=140.0, brin=0.55, spec=0.28):
    """Fourrage : 3 teintes mélangées (patchs grands + moyens), grain fin multiplicatif, stries de brins (bruit étiré), bosses multi-échelles."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=0.0)
    try: p.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    co = coords_triplanaires(nt)
    n1 = _noise(nt, co, patch, 3.0); n2 = _noise(nt, co, patch * 5.0, 3.0)
    m1 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, n1.outputs['Fac'], m1.inputs[0]); m1.inputs[6].default_value = _rgba(c_a); m1.inputs[7].default_value = _rgba(c_b)
    m2 = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, n2.outputs['Fac'], m2.inputs[0]); _lk(nt, m1.outputs[2], m2.inputs[6]); m2.inputs[7].default_value = _rgba(c_c)
    # grain fin : bruit étiré (mapping anisotrope) = stries de brins
    mp = _n(nt, 'ShaderNodeMapping'); _lk(nt, co, mp.inputs['Vector']); mp.inputs['Scale'].default_value = (grain, grain * 0.18, grain)
    ng = _n(nt, 'ShaderNodeTexNoise'); _lk(nt, mp.outputs[0], ng.inputs['Vector']); ng.inputs['Scale'].default_value = 1.0; ng.inputs['Detail'].default_value = 5.0
    mg = _n(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mg.inputs[0].default_value = brin
    _lk(nt, m2.outputs[2], mg.inputs[6]); _lk(nt, ng.outputs['Color'], mg.inputs[7])
    _lk(nt, mg.outputs[2], p.inputs['Base Color'])
    # bosses : gros + moyen + fin
    b1 = _noise(nt, co, fin, 4.0); b2 = _noise(nt, co, fin * 0.22, 3.0)
    ad = _n(nt, 'ShaderNodeMath', operation='ADD'); _lk(nt, b1.outputs['Fac'], ad.inputs[0]); _lk(nt, b2.outputs['Fac'], ad.inputs[1])
    bp = _n(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.02; _lk(nt, ad.outputs[0], bp.inputs['Height'])
    _lk(nt, bp.outputs[0], p.inputs['Normal'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_brin(nom, c_a, c_b, rug=0.8, spec=0.35):
    """Brin isolé (ruban) : couleur unie légèrement bruitée ; deux faces."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    out = _n(nt, 'ShaderNodeOutputMaterial'); p = _principled(nt, Roughness=rug, Metallic=0.0)
    try: p.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    co = coords_triplanaires(nt)
    n1 = _noise(nt, co, 9.0, 2.0)
    mx = _n(nt, 'ShaderNodeMix', data_type='RGBA'); _lk(nt, n1.outputs['Fac'], mx.inputs[0]); mx.inputs[6].default_value = _rgba(c_a); mx.inputs[7].default_value = _rgba(c_b)
    _lk(nt, mx.outputs[2], p.inputs['Base Color'])
    _lk(nt, p.outputs[0], out.inputs[0]); return m


def mat_trace(nom, rgb, alpha):
    return mat_simple(nom, rgb, 0.95, 0.0, bevel=0.0, alpha=alpha)


def creer_matieres(M):
    """Ajoute à M toutes les matières foin/paille/ensilage v18."""
    # sous-couche des tas (plus sombre que les brins : de la profondeur entre les brins)
    M['f_foin'] = mat_fourrage('f_foin', (0.66, 0.50, 0.18), (0.84, 0.66, 0.26), (0.52, 0.40, 0.15))
    M['f_foin_vert'] = mat_fourrage('f_foin_vert', (0.38, 0.38, 0.13), (0.52, 0.48, 0.18), (0.34, 0.30, 0.12))
    M['f_ensilage'] = mat_fourrage('f_ensilage', (0.30, 0.34, 0.09), (0.46, 0.48, 0.14), (0.22, 0.27, 0.08), rug=0.62, patch=2.0, grain=30.0, bump=0.7, fin=60.0, brin=0.25, spec=0.55)
    M['f_ration'] = mat_fourrage('f_ration', (0.34, 0.27, 0.12), (0.52, 0.42, 0.17), (0.26, 0.26, 0.10), rug=0.82, patch=2.6, grain=55.0, bump=1.4, fin=100.0, brin=0.45)
    M['f_paille'] = mat_fourrage('f_paille', (0.70, 0.53, 0.20), (0.88, 0.70, 0.32), (0.56, 0.42, 0.16), rug=0.9, patch=1.6, grain=80.0, bump=0.9, fin=130.0, brin=0.5, spec=0.2)
    M['f_litiere'] = mat_fourrage('f_litiere', (0.70, 0.57, 0.30), (0.84, 0.72, 0.42), (0.55, 0.44, 0.22), rug=0.92, patch=1.8, grain=90.0, bump=0.8, fin=160.0, brin=0.55, spec=0.15)
    M['f_fumier'] = mat_fourrage('f_fumier', (0.24, 0.17, 0.09), (0.38, 0.27, 0.13), (0.18, 0.13, 0.07), rug=0.55, patch=3.0, grain=45.0, bump=1.3, fin=75.0, brin=0.4, spec=0.5)
    M['f_fumier_frais'] = mat_fourrage('f_fumier_frais', (0.11, 0.08, 0.045), (0.19, 0.135, 0.075), (0.08, 0.06, 0.035), rug=0.22, patch=3.0, grain=45.0, bump=1.0, fin=75.0, brin=0.3, spec=0.8)
    M['f_fumier_sec'] = mat_fourrage('f_fumier_sec', (0.44, 0.35, 0.21), (0.60, 0.49, 0.30), (0.36, 0.29, 0.17), rug=0.9, patch=3.0, grain=45.0, bump=1.4, fin=75.0, brin=0.35, spec=0.15)
    M['f_boue'] = mat_fourrage('f_boue', (0.13, 0.095, 0.055), (0.21, 0.15, 0.085), (0.10, 0.075, 0.045), rug=0.25, patch=2.2, grain=30.0, bump=0.8, fin=50.0, brin=0.2, spec=0.7)
    M['f_terre_claire'] = mat_fourrage('f_terre_claire', (0.46, 0.35, 0.21), (0.58, 0.46, 0.30), (0.40, 0.30, 0.18), rug=0.95, patch=1.7, grain=35.0, bump=0.9, fin=60.0, brin=0.2, spec=0.1)
    M['f_terre_sombre'] = mat_fourrage('f_terre_sombre', (0.24, 0.17, 0.10), (0.33, 0.24, 0.14), (0.19, 0.14, 0.08), rug=0.8, patch=1.7, grain=35.0, bump=0.9, fin=60.0, brin=0.2, spec=0.25)
    M['f_bache'] = mat_bruit('f_bache', (0.020, 0.075, 0.035), (0.060, 0.135, 0.060), 2.5, 0.38, 0.55, 22.0, 0.45, detail=4.0)
    M['f_bache_sale'] = mat_bruit('f_bache_sale', (0.04, 0.09, 0.04), (0.085, 0.14, 0.06), 3.5, 0.55, 0.45, 25.0, 0.4, detail=4.0)
    # brins : teintes
    M['b_or'] = mat_brin('b_or', (0.92, 0.72, 0.26), (1.0, 0.86, 0.40))
    M['b_pale'] = mat_brin('b_pale', (0.97, 0.85, 0.48), (1.0, 0.94, 0.64))
    M['b_vert'] = mat_brin('b_vert', (0.52, 0.55, 0.20), (0.66, 0.66, 0.26))
    M['b_sec'] = mat_brin('b_sec', (0.50, 0.38, 0.18), (0.64, 0.50, 0.24))
    M['b_paille'] = mat_brin('b_paille', (0.78, 0.63, 0.32), (0.90, 0.78, 0.46))
    M['b_paille_s'] = mat_brin('b_paille_s', (0.58, 0.46, 0.24), (0.70, 0.57, 0.31))
    M['b_ensil'] = mat_brin('b_ensil', (0.44, 0.48, 0.14), (0.58, 0.60, 0.20), rug=0.6, spec=0.5)
    M['b_ensil_s'] = mat_brin('b_ensil_s', (0.28, 0.32, 0.09), (0.38, 0.42, 0.13), rug=0.6, spec=0.5)
    M['filet'] = mat_simple('filet_balle', (0.80, 0.78, 0.68), 0.55, 0.0, bevel=0.0)
    M['ficelle'] = mat_simple('ficelle', (0.62, 0.48, 0.24), 0.75, 0.0, bevel=0.0)
    M['ficelle_b'] = mat_simple('ficelle_bleue', (0.14, 0.28, 0.58), 0.6, 0.0, bevel=0.0)
    M['ombre1'] = mat_trace('ombre_contact1', (0.04, 0.03, 0.02), 0.13)
    M['ombre2'] = mat_trace('ombre_contact2', (0.04, 0.03, 0.02), 0.16)
    M['ombre3'] = mat_trace('ombre_contact3', (0.04, 0.03, 0.02), 0.20)
    return M


PALETTE_BRINS = {
    'foin': (('b_or', 4), ('b_pale', 3), ('b_sec', 1.2), ('b_vert', 1.0)),
    'foin_vert': (('b_vert', 4), ('b_or', 2), ('b_pale', 1), ('b_sec', 0.8)),
    'ration': (('b_sec', 3), ('b_ensil_s', 2), ('b_or', 2), ('b_vert', 1.5), ('b_ensil', 1)),
    'ensilage': (('b_ensil', 4), ('b_ensil_s', 3.5), ('b_vert', 1.0)),
    'paille': (('b_paille', 4), ('b_pale', 2), ('b_paille_s', 2)),
    'litiere': (('b_paille', 4), ('b_pale', 1.5), ('b_paille_s', 2.5)),
    'litiere_s': (('b_paille_s', 4), ('b_sec', 2.5), ('b_paille', 1.0)),
}


# ---------------------------------------------------------------------------------------------------------------- champ de hauteur
def champ(BH, mat, u0, v0, u1, v1, hf, step=0.06, z_base=-0.02, lisse=True, seuil=0.0):
    """Maillage ouvert z = hf(U, V) sur [u0,u1]x[v0,v1] (repère jeu), face dessus. Les cellules dont les 4 coins sont <= seuil sont omises (le bord plonge sous le sol : contact naturel)."""
    nu = max(2, int(round((u1 - u0) / step))); nv = max(2, int(round((v1 - v0) / step)))
    us = np.linspace(u0, u1, nu + 1); vs = np.linspace(v0, v1, nv + 1)
    U, V = np.meshgrid(us, vs, indexing='ij'); H = hf(U, V)
    keep = np.zeros((nu, nv), bool)
    Hm = (H > seuil)
    keep = Hm[:-1, :-1] | Hm[1:, :-1] | Hm[:-1, 1:] | Hm[1:, 1:]
    idx = -np.ones(H.shape, int); verts = []; faces = []
    def vid(i, j):
        if idx[i, j] < 0:
            idx[i, j] = len(verts); verts.append((float(U[i, j]), -float(V[i, j]), float(z_base + max(H[i, j], 0.0))))
        return idx[i, j]
    for i in range(nu):
        for j in range(nv):
            if keep[i, j]: faces.append((vid(i, j), vid(i, j + 1), vid(i + 1, j + 1), vid(i + 1, j)))
    if faces: BH.add(mat, verts, faces, lisse)
    return len(faces)


def ombre_contact(BH, M, u0, v0, u1, v1, hf, step=0.1, seuil=0.02):
    """Trois couches translucides de plus en plus larges autour de l'emprise du tas (pénombre d'occlusion au sol)."""
    for k, (nom, dil) in enumerate((('ombre1', 0.20), ('ombre2', 0.11), ('ombre3', 0.04))):
        def hk(U, V, dil=dil):
            H = hf(U, V)
            # emprise dilatée : on regarde la hauteur aux voisins
            m = np.zeros_like(H)
            for du, dv in ((dil, 0), (-dil, 0), (0, dil), (0, -dil), (0, 0)):
                m = np.maximum(m, hf(U + du, V + dv))
            return np.where(m > seuil, 0.004 + 0.0008 * k, 0.0)
        champ(BH, M[nom], u0 - 0.3, v0 - 0.3, u1 + 0.3, v1 + 0.3, hk, step=step, z_base=0.0, lisse=False, seuil=0.001)


# ---------------------------------------------------------------------------------------------------------------- brins (rubans)
def brins(BH, M, tirer, n, rng, hf, u0, v0, u1, v1, L=(0.12, 0.38), W=(0.012, 0.028), pal='foin', lever=(0.0, 0.05), axe=None, poids_axe=0.4, masque=None, pose=0.012, sol=0.0):
    """Sème n rubans (2 quads, légère courbure) sur la surface hf, orientés au hasard (poids_axe : part alignée sur `axe`, en rad). Un matériau par teinte.
    masque(U,V)->bool filtre les positions ; tirer : gabarit de teintes (liste (nom, poids))."""
    mats = [m for m, w in PALETTE_BRINS[pal]]; ws = np.array([w for m, w in PALETTE_BRINS[pal]], float); ws /= ws.sum()
    r = np.random.RandomState(rng.randrange(1 << 30))
    U = r.uniform(u0, u1, n); V = r.uniform(v0, v1, n)
    if masque is not None:
        ok = masque(U, V); U = U[ok]; V = V[ok]; n = len(U)
    if n == 0: return 0
    Z = np.maximum(hf(U, V), 0.0) + sol
    ang = r.uniform(0, 2 * math.pi, n)
    if axe is not None:
        al = r.rand(n) < poids_axe; ang = np.where(al, axe + r.normal(0, 0.35, n) + np.where(r.rand(n) < 0.5, 0, math.pi), ang)
    Ln = r.uniform(L[0], L[1], n); Wn = r.uniform(W[0], W[1], n); lv = r.uniform(lever[0], lever[1], n)
    roll = r.uniform(-0.5, 0.5, n)
    cu, su = np.cos(ang), np.sin(ang)
    # trois points le long du brin : 0, 1/2 (bombé), 1
    t = np.array([0.0, 0.5, 1.0])
    lx = []; ly = []; lz = []
    for tk in t:
        lx.append(U + cu * Ln * tk); ly.append(V + su * Ln * tk)
        lz.append(Z + pose + lv * (1.0 if tk > 0.4 else 0.0) * (0.55 if tk < 0.9 else 1.0) + 0.012 * np.sin(tk * math.pi))
    # largeur perpendiculaire (dans le plan), inclinée par roll
    px, py = -su * Wn / 2, cu * Wn / 2
    choix = r.choice(len(mats), n, p=ws)
    for mi, nom in enumerate(mats):
        sel = np.where(choix == mi)[0]
        if len(sel) == 0: continue
        verts = []; faces = []
        for q in sel:
            base = len(verts)
            for k in range(3):
                x = lx[k][q]; y = ly[k][q]; z = lz[k][q]
                verts.append((x + px[q], -(y + py[q]), z + roll[q] * Wn[q] * 0.5)); verts.append((x - px[q], -(y - py[q]), z - roll[q] * Wn[q] * 0.5))
            for k in range(2):
                a = base + 2 * k; faces.append((a, a + 1, a + 3, a + 2))
        BH.add(M[nom], verts, faces, True)
    return n


# ---------------------------------------------------------------------------------------------------------------- tas de fourrage (table d'alimentation)
def tas_table(BH, M, rng, c, sg, w, va, vb, type_='foin', hauteur=0.5, seed=1):
    """Un tas continu de fourrage devant un cornadis : c = u du cornadis, sg = côté de la table (+1/-1), w = largeur, [va, vb] en v.
    Profil : bas et déchiqueté côté cornadis (mangé), crête à ~55 % de la largeur (repoussé), bord extérieur qui s'étale ; manques le long du tas (zones broutées)."""
    nz = Bruit(seed * 7 + 3)
    sil = type_ in ('ensilage', 'ration')
    rr = random.Random(seed * 31 + 7); L_ = vb - va
    coupures = [(rr.uniform(va + 0.6, vb - 0.6), rr.uniform(0.18, 0.4)) for _ in range(int(L_ / 2.2))]                 # trous (tas mangé jusqu'au sol)
    bosses = [(rr.uniform(va + 0.3, vb - 0.3), rr.uniform(0.35, 0.7), rr.uniform(0.38, 0.62), rr.uniform(0.18, 0.4) * hauteur) for _ in range(int(L_ / 0.9) + 1)]   # paquets repoussés
    dirg = 1.0 if rr.random() < 0.5 else -1.0; amp_g = rr.uniform(0.45, 0.8)
    def rampe(V):                                                                                           # tas frais à une extrémité, presque mangé à l'autre
        x_ = np.clip((V - va) / max(vb - va, 0.5), 0.0, 1.0); x_ = x_ if dirg > 0 else 1 - x_
        return 1.0 - amp_g * sstep(0.05, 0.95, x_)
    def gaps(V):
        g = 1.0
        for (vg, wg) in coupures: g = g * (1 - 0.92 * np.exp(-((V - vg) / wg) ** 2))
        return g
    def pousse(U, V):
        t_ = (U - c) * sg / w; z_ = 0.0
        for (vb_, rb_, sb_, hb_) in bosses: z_ = z_ + hb_ * np.exp(-(((V - vb_) / rb_) ** 2 + ((t_ - sb_) / (rb_ / w * 0.9 + 0.12)) ** 2))
        return z_ * (0.5 if sil else 1.0)
    def hf(U, V):
        t = (U - c) * sg; s = np.clip(t / w, -0.2, 1.4)
        eaten = 0.16 + 0.84 * sstep(0.28, 0.66, nz.fbm(V, 0.5, 0.55, 3))                       # zones plus ou moins mangées le long du tas
        crete = 0.52 + 0.12 * (nz(V, 2.0, 0.8) - 0.5)
        prof = sstep(0.0, crete, s) ** (1.4 if not sil else 1.1) * (1 - sstep(crete + 0.14, 1.0 + 0.05 * nz(V, 3.0, 1.3), s))
        # front mangé : bord irrégulier côté cornadis (dents)
        bande = 0.03 + 0.20 * sstep(0.1, 0.9, 1.0 - rampe(V) / (1.0 - 0.0)) + 0.30 * sstep(0.40, 0.60, nz.fbm(V, 2.2, 0.45, 2))                          # bande nue devant le cornadis : le tas est mangé jusqu'à 35 % de la largeur par endroits
        dent = bande + 0.08 * nz.fbm(V, 7.0, 6.0, 2)
        mang = sstep(dent, dent + 0.16, s)
        ends = sstep(va, va + 0.45 + 0.2 * nz(V, 1.0, 2.0), V) * (1 - sstep(vb - 0.45 - 0.2 * nz(V, 5.0, 2.0), vb, V))
        grosses = nz.fbm(U, V, 2.6 if not sil else 4.5, 3)
        petites = nz.fbm(U, V, 9.0 if not sil else 16.0, 3)
        lumps = 0.65 + 0.7 * grosses
        if type_ == 'ration': lumps = 0.55 + 0.9 * np.abs(2 * grosses - 1) ** 0.8                  # ration : amas grumeleux
        if type_ == 'ensilage': lumps = 0.88 + 0.22 * grosses                                      # ensilage : masse tassée, surface presque lisse
        h = hauteur * prof * eaten * mang * ends * lumps * gaps(V) * rampe(V) + pousse(U, V) * prof * mang * ends + ((0.012 if not sil else 0.02) if type_ != 'ensilage' else 0.007) * (petites - 0.5) * (prof > 0.05)
        return np.where((prof * mang * ends * eaten) > 0.02, np.maximum(h, 0.0), 0.0)
    umin = c - sg * 0.05; umax = c + sg * w * 1.12
    u0, u1 = min(umin, umax), max(umin, umax)
    matname = {'foin': 'f_foin', 'foin_vert': 'f_foin_vert', 'ensilage': 'f_ensilage', 'ration': 'f_ration'}[type_]
    champ(BH, M[matname], u0, va - 0.1, u1, vb + 0.1, hf, step=0.055)
    ombre_contact(BH, M, u0, va - 0.1, u1, vb + 0.1, hf)
    area = (u1 - u0) * (vb - va)
    pal = 'foin' if type_ == 'foin' else type_
    if sil:
        brins(BH, M, None, int(area * (420 if type_ == 'ration' else 300)), rng, hf, u0, va, u1, vb, L=(0.04, 0.12), W=(0.025, 0.05), pal=pal, lever=(0.0, 0.03), masque=lambda U, V: hf(U, V) > 0.04, pose=0.006)
        brins(BH, M, None, int(area * (260 if type_ == 'ration' else 60)), rng, hf, u0, va, u1, vb, L=(0.12, 0.30), W=(0.012, 0.025), pal=pal, lever=(0.0, 0.05), masque=lambda U, V: hf(U, V) > 0.04)
    else:
        brins(BH, M, None, int(area * 900), rng, hf, u0, va, u1, vb, L=(0.14, 0.42), W=(0.012, 0.028), pal=pal, lever=(0.0, 0.07), axe=math.pi / 2, poids_axe=0.15, masque=lambda U, V: hf(U, V) > 0.035)
    # restes repoussés / tombés : brins couchés au pied du tas et sur le bord de la table, côté cornadis (dessous du râtelier) et allée
    ext = lambda U, V: hf(U, V) < 0.03
    brins(BH, M, None, int((vb - va) * 55), rng, hf, c - sg * 0.45, va, c + sg * 0.12, vb, L=(0.10, 0.34), W=(0.012, 0.025), pal=pal if not sil else 'foin', lever=(0.0, 0.025), masque=ext, pose=0.006)       # tombés côté vaches
    brins(BH, M, None, int((vb - va) * 40), rng, hf, c + sg * w * 0.95, va, c + sg * (w + 0.55), vb, L=(0.10, 0.30), W=(0.012, 0.025), pal=pal if not sil else 'foin', lever=(0.0, 0.025), masque=ext, pose=0.006)  # débordent dans l'allée
    return hf


# ---------------------------------------------------------------------------------------------------------------- litière de logette
def litiere(BH, M, rng, a, b, v0, v1, sens, seed=1, souillure=None):
    """Litière d'une logette [a,b]x[v0,v1] : épaisse à l'arrière (seuil), mince côté allée, creux de couchage, empreintes, bords remontés ; brins de paille en surface.
    sens = +1 si l'arrière est vers +u. souillure : part de surface couverte de fumier mêlé."""
    nz = Bruit(seed * 11 + 5)
    if souillure is None: souillure = 1 if rng.random() < 0.4 else 0                                   # ~40 % des logettes souillées, le reste propre
    def hf(U, V):
        s = np.clip(((U - a) / (b - a)) if sens > 0 else ((b - U) / (b - a)), 0.0, 1.0)             # 0 = côté allée, 1 = arrière
        e = (0.05 if souillure else 0.07) + (0.07 if souillure else 0.08) * sstep(0.0, 1.0, s)          # propre : 7 à 15 cm ; souillée : 5 à 12 cm
        creux = 0.065 * np.exp(-(((s - 0.45) / 0.26) ** 2 + ((V - (v0 + v1) / 2) / 0.34) ** 2))
        reli = 0.04 * (nz.fbm(U, V, 4.0, 3) - 0.5) + 0.012 * (nz(U, V, 18.0) - 0.5)
        bord = 0.03 * (np.exp(-((V - v0) / 0.12) ** 2) + np.exp(-((V - v1) / 0.12) ** 2))
        pas = 0.0
        for (fs, fv) in ((0.25, 0.28), (0.34, 0.65), (0.15, 0.55)):
            pas = pas + 0.025 * np.exp(-(((s - fs) / 0.05) ** 2 + ((V - (v0 + (v1 - v0) * fv)) / 0.07) ** 2))
        h = e - creux + reli + bord - pas
        marge = sstep(v0, v0 + 0.05, V) * (1 - sstep(v1 - 0.05, v1, V))
        return np.where(marge > 0.02, np.maximum(h * marge, 0.012), 0.0)
    champ(BH, M['f_litiere'], a + 0.03, v0 + 0.04, b - 0.03, v1 - 0.04, hf, step=0.07)
    n = int((b - a) * (v1 - v0) * 240)
    brins(BH, M, None, n, rng, hf, a + 0.05, v0 + 0.06, b - 0.05, v1 - 0.06, L=(0.10, 0.32), W=(0.010, 0.022), pal='litiere_s' if souillure else 'litiere', lever=(0.0, 0.04), pose=0.008)
    if souillure:                                                                                     # souillure : 1 à 2 petites bouses mêlées à la paille, côté arrière, jamais plus de 0,5 m
        for k in range(rng.choice((1, 2))):
            ss = rng.uniform(0.55, 0.9); cu_ = (a + (b - a) * ss) if sens > 0 else (b - (b - a) * ss); cv_ = rng.uniform(v0 + 0.3, v1 - 0.3)
            galette_fumier(BH, M, rng, cu_, cv_, rng.uniform(0.18, 0.28), rng.uniform(0.16, 0.26), h=0.03, seed=seed * 3 + k, zb=float(hf(np.array(cu_), np.array(cv_))) - 0.01)
            brins(BH, M, None, 8, rng, hf, cu_ - 0.3, cv_ - 0.3, cu_ + 0.3, cv_ + 0.3, L=(0.10, 0.25), W=(0.010, 0.02), pal='litiere_s', lever=(0.0, 0.03), pose=0.012, sol=0.03)
    return hf


def galette_fumier(BH, M, rng, cu, cv, rx, ry, h=0.05, seed=1, zb=0.0, mat=None):
    """Galette de fumier irrégulière (champ de hauteur elliptique bruité) avec bord qui plonge sous le sol."""
    nz = Bruit(seed * 5 + 1)
    def hf(U, V):
        d = np.sqrt(((U - cu) / rx) ** 2 + ((V - cv) / ry) ** 2) + 0.34 * (nz.fbm(U, V, 4.0, 4) - 0.5)
        return np.where(d < 1.0, h * np.maximum(1 - d ** 2, 0.0) ** 0.8 * (0.7 + 0.6 * nz.fbm(U, V, 12.0, 2)), 0.0)
    if mat is None: mat = rng.choice(('f_fumier_frais', 'f_fumier_frais', 'f_fumier', 'f_fumier', 'f_fumier_sec', 'f_fumier_sec', 'f_fumier_sec'))   # fraîches sombres et humides ... anciennes brun clair séchées
    champ(BH, M[mat], cu - rx * 1.2, cv - ry * 1.2, cu + rx * 1.2, cv + ry * 1.2, hf, step=0.045, z_base=zb)


# ---------------------------------------------------------------------------------------------------------------- balles
def balle_ronde(BH, M, rng, uc, vc, zc=0.0, R=0.62, L=1.2, axe='u', seed=1, filet=True):   # axe 'z' : balle debout (râtelier)
    """Balle ronde : rayon R, longueur L (1,2 x 1,25 m). Flancs ondulés, faces spirales de brins serrés, filet / ficelle en spirale, brins qui dépassent. axe : 'u' ou 'v'."""
    nz = Bruit(seed * 3 + 9)
    nth = 56; nx = 22
    th = np.linspace(0, 2 * math.pi, nth, endpoint=False)
    xs = np.linspace(-L / 2, L / 2, nx + 1)
    verts = []; faces = []
    def rad(T, X):
        bomb = 1.0 + 0.035 * (1 - (2 * X / L) ** 2)
        return R * bomb * (1 + 0.012 * (nz(T * 3, X * 3, 1.0) - 0.5) + 0.006 * (nz(T * 17, X * 11, 1.0) - 0.5)) + 0.004 * np.sin(T * 36 + X * 5)
    def pt(x, r, t):
        y = r * math.cos(t); z = r * math.sin(t)
        return (x, y, z)
    # flanc
    grid = []
    for X in xs:
        row = [pt(X, float(rad(t, X)), t) for t in th]; grid.append(row)
    nxr = len(xs)
    for i in range(nxr):
        for j in range(nth): verts.append(grid[i][j])
    for i in range(nxr - 1):
        for j in range(nth):
            k = (j + 1) % nth
            faces.append((i * nth + j, (i + 1) * nth + j, (i + 1) * nth + k, i * nth + k))
    # faces d'extrémité : couronnes concentriques en spirale (relief de spires)
    nr = 12
    for sgn in (-1, 1):
        base = len(verts)
        for ir in range(nr + 1):
            rr = R * ir / nr
            for j in range(nth):
                t = th[j]; rim = float(rad(t, sgn * L / 2)) / R
                x = sgn * L / 2 + sgn * (0.012 * math.sin(rr * 55 / 1.0 + t * 2.0) + 0.01 * (nz(rr * 8, t * 3, 1.0) - 0.5)) * (1 if ir > 0 else 0.4)
                verts.append(pt(x, rr * rim, t))
        for ir in range(nr):
            for j in range(nth):
                k = (j + 1) % nth; a = base + ir * nth + j; b = base + ir * nth + k; c = base + (ir + 1) * nth + k; d = base + (ir + 1) * nth + j
                faces.append((a, b, c, d) if sgn > 0 else (d, c, b, a))
    # orientation : on construit dans (x=axe, y, z) puis on place
    CZ = zc + (L / 2 if axe == 'z' else R)
    def place(p):
        x, y, z = p
        if axe == 'u': return (uc + x, -(vc + y), zc + R + z)
        if axe == 'z': return (uc + y, -(vc + z), CZ + x)
        return (uc + y, -(vc + x), zc + R + z)
    vv = [place(p) for p in verts]
    # sens des faces : flanc = normale vers l'extérieur ; on teste via produit scalaire sur le premier quad
    def fixe(fs):
        out = []
        for f in fs:
            p0 = Vector(vv[f[0]]); p1 = Vector(vv[f[1]]); p2 = Vector(vv[f[2]]); n = (p1 - p0).cross(p2 - p1)
            cen = sum((Vector(vv[i]) for i in f), Vector((0, 0, 0))) / len(f) - Vector((uc, -vc, CZ))
            out.append(f if n.dot(cen) >= 0 else tuple(reversed(f)))
        return out
    BH.add(M['f_paille'], vv, fixe(faces), True)
    # filet : bandes en spirale + anneaux minces
    nb = 14
    for k in range(nb):
        x0 = -L / 2 + (k + 0.5) * L / nb; vts = []; fs = []
        for j in range(nth + 1):
            t = 2 * math.pi * j / nth; r = float(rad(t, x0)) + 0.004
            for dx in (-0.007, 0.007): vts.append(place(pt(x0 + dx + 0.07 * math.sin(t) * 0, r, t)))
        for j in range(nth):
            a = 2 * j; fs.append((a, a + 1, a + 3, a + 2))
        BH.add(M['filet'] if filet else M['ficelle'], vts, fixe_f(vts, fs, uc, vc, CZ), False)
    # spirale diagonale croisée (maille)
    for sgn in (1, -1):
        for off in range(3):
            vts = []; fs = []; nseg = 70
            for j in range(nseg + 1):
                s = j / nseg; x0 = -L / 2 + L * s; t = sgn * 2 * math.pi * 2.5 * s + off * 2.1
                r = float(rad(t, x0)) + 0.006
                for dx in (-0.006, 0.006): vts.append(place(pt(x0 + dx, r, t)))
            for j in range(nseg):
                a = 2 * j; fs.append((a, a + 1, a + 3, a + 2))
            BH.add(M['filet'], vts, fixe_f(vts, fs, uc, vc, CZ), False)
    # brins qui dépassent (flanc et faces)
    r_ = np.random.RandomState(rng.randrange(1 << 30)); n = 520
    mats = [m for m, w in PALETTE_BRINS['paille']]; ws = np.array([w for m, w in PALETTE_BRINS['paille']]); ws = ws / ws.sum()
    ch = r_.choice(len(mats), n, p=ws); bucket = {m: ([], []) for m in mats}
    for q in range(n):
        if r_.rand() < 0.6:                                         # sur le flanc
            t = r_.uniform(0, 2 * math.pi); x0 = r_.uniform(-L / 2 * 0.95, L / 2 * 0.95); r0 = float(rad(t, x0))
            dirx = r_.normal(0, 0.5); diry = r_.uniform(-1, 1)
        else:                                                       # sur une face
            sgn = 1 if r_.rand() < 0.5 else -1; t = r_.uniform(0, 2 * math.pi); r0 = R * math.sqrt(r_.uniform(0, 0.95)); x0 = sgn * L / 2
        Ln = r_.uniform(0.07, 0.2); wd = r_.uniform(0.008, 0.02); a0 = r_.uniform(0, 2 * math.pi)
        p0 = pt(x0 + (0.008 if x0 > 0 else -0.008) * (abs(x0) > L / 2 - 1e-6), r0 + 0.004, t)
        out_n = Vector((0, math.cos(t), math.sin(t)))
        side = np.sign(x0) if abs(x0) > L / 2 - 1e-6 else 0
        nrm = Vector((side, 0, 0)) if side != 0 else out_n
        tang = Vector((math.cos(a0), math.sin(a0), 0)); tang = (tang - nrm * tang.dot(nrm)); tang = tang.normalized() if tang.length > 1e-6 else Vector((0, 1, 0))
        wv = nrm.cross(tang).normalized() * wd / 2
        P0 = Vector(p0); P1 = P0 + tang * Ln * 0.5 + nrm * 0.015; P2 = P0 + tang * Ln + nrm * 0.012
        vts = []
        for Pk in (P0, P1, P2): vts.append(place(tuple(Pk + wv))); vts.append(place(tuple(Pk - wv)))
        VL, FL = bucket[mats[ch[q]]]; o = len(VL); VL.extend(vts); FL.extend([(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)])
    for m, (VL, FL) in bucket.items():
        if FL: BH.add(M[m], VL, FL, True)
    # ombre au sol
    for k, (nom, dil) in enumerate((('ombre1', 0.22), ('ombre2', 0.12), ('ombre3', 0.05))):
        hx = (L / 2 + dil, R * 0.55 + dil) if axe == 'u' else ((R + dil, R + dil) if axe == 'z' else (R * 0.55 + dil, L / 2 + dil))
        _ellipse_plat(BH, M[nom], uc, vc, hx[0], hx[1], 0.004 + 0.0008 * k + (zc if axe != 'z' else 0.0))


def fixe_f(vts, fs, uc, vc, zc_c):
    out = []
    for f in fs:
        p0 = Vector(vts[f[0]]); p1 = Vector(vts[f[1]]); p2 = Vector(vts[f[2]]); n = (p1 - p0).cross(p2 - p1)
        cen = sum((Vector(vts[i]) for i in f), Vector((0, 0, 0))) / len(f) - Vector((uc, -vc, zc_c))
        out.append(f if n.dot(cen) >= 0 else tuple(reversed(f)))
    return out


def _ellipse_plat(BH, mat, uc, vc, rx, ry, z, n=28):
    vts = [(uc + rx * math.cos(2 * math.pi * k / n), -(vc + ry * math.sin(2 * math.pi * k / n)), z) for k in range(n)]
    BH.add(mat, vts, [tuple(range(n))], False)


def balle_carree(BH, M, rng, u0, v0, z0, la, lb, h, long_axe='v', seed=1, ficelle='ficelle'):
    """Petite balle carrée : la x lb en plan (grand axe = long_axe), hauteur h. ~8 tranches (flakes) chanfreinées, légèrement décalées ; 2 ficelles."""
    r = np.random.RandomState(rng.randrange(1 << 30))
    Lg = lb if long_axe == 'v' else la; Wd = la if long_axe == 'v' else lb
    nfl = 8; ep = Lg / nfl; ch = 0.04
    def mp(a, b):                                                    # (position le long de la largeur, position le long de la longueur) -> (u, v)
        return (u0 + a, v0 + b) if long_axe == 'v' else (u0 + b, v0 + a)
    for k in range(nfl):
        a0 = k * ep + 0.004; a1 = (k + 1) * ep - 0.004
        dj = r.uniform(-0.012, 0.012); dk = r.uniform(-0.008, 0.008)
        w0 = dj; w1 = Wd + dj; zb = z0 + dk; zt = z0 + h + dk
        sec = [(w0 + ch, zb), (w1 - ch, zb), (w1, zb + ch), (w1, zt - ch), (w1 - ch, zt), (w0 + ch, zt), (w0, zt - ch), (w0, zb + ch)]
        vts = []
        for L_ in (a0, a1):
            for (w_, z_) in sec:
                uu, vv = mp(w_, L_); vts.append((uu, -vv, z_))
        n = len(sec); fs = [tuple(range(n)), tuple(range(n, 2 * n))]
        for q in range(n):
            q2 = (q + 1) % n; fs.append((q, q2, n + q2, n + q))
        BH.add(M['f_paille'], vts, fix_closed(vts, fs), False)
    # deux ficelles (boucles) : bandes fines autour de la section, à 1/4 et 3/4 de la longueur
    for fr in (0.27, 0.73):
        L_ = Lg * fr; sec = [(-0.004, z0 - 0.002), (Wd + 0.004, z0 - 0.002), (Wd + 0.004, z0 + h + 0.002), (-0.004, z0 + h + 0.002)]
        for (p, q) in zip(sec, sec[1:] + sec[:1]):
            a = mp(*(p[0], L_ - 0.006)); b = mp(*(p[0], L_ + 0.006)); c = mp(*(q[0], L_ + 0.006)); d = mp(*(q[0], L_ - 0.006))
            vts = [(a[0], -a[1], p[1]), (b[0], -b[1], p[1]), (c[0], -c[1], q[1]), (d[0], -d[1], q[1])]
            cen = Vector((u0 + (la / 2), -(v0 + lb / 2), z0 + h / 2)); mid = sum((Vector(x) for x in vts), Vector((0, 0, 0))) / 4
            nrm = (Vector(vts[1]) - Vector(vts[0])).cross(Vector(vts[2]) - Vector(vts[1]))
            BH.add(M[ficelle], vts, [(0, 1, 2, 3) if nrm.dot(mid - cen) >= 0 else (3, 2, 1, 0)], False)


def fix_closed(vts, fs):
    """Oriente les faces d'un solide convexe vers l'extérieur (centroïde)."""
    cen = sum((Vector(v) for v in vts), Vector((0, 0, 0))) / len(vts); out = []
    for f in fs:
        p0 = Vector(vts[f[0]]); p1 = Vector(vts[f[1]]); p2 = Vector(vts[f[2]]); n = (p1 - p0).cross(p2 - p1)
        mid = sum((Vector(vts[i]) for i in f), Vector((0, 0, 0))) / len(f)
        out.append(f if n.dot(mid - cen) >= 0 else tuple(reversed(f)))
    return out


def brins_surface_balle(BH, M, rng, u0, v0, z0, la, lb, h, long_axe='v', n=420):
    """Brins qui dépassent sur le dessus et les côtés d'une balle carrée."""
    r = np.random.RandomState(rng.randrange(1 << 30))
    mats = [m for m, w in PALETTE_BRINS['paille']]; ws = np.array([w for m, w in PALETTE_BRINS['paille']]); ws = ws / ws.sum()
    ch = r.choice(len(mats), n, p=ws)
    for mi, nom in enumerate(mats):
        vts = []; fs = []
        for q in np.where(ch == mi)[0]:
            face = r.rand()
            if face < 0.55: x = r.uniform(u0, u0 + la); y = r.uniform(v0, v0 + lb); z = z0 + h + 0.006
            elif face < 0.8: x = u0 + (0 if r.rand() < 0.5 else la); y = r.uniform(v0, v0 + lb); z = z0 + r.uniform(0.02, h - 0.02)
            else: x = r.uniform(u0, u0 + la); y = v0 + (0 if r.rand() < 0.5 else lb); z = z0 + r.uniform(0.02, h - 0.02)
            ang = (0.0 if long_axe == 'v' else math.pi / 2) + r.normal(0, 0.25) + (math.pi if r.rand() < 0.5 else 0); Ln = r.uniform(0.08, 0.22); wd = r.uniform(0.008, 0.02)
            cu_, su_ = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
            dx, dy = su_ * 0 + math.sin(ang), math.cos(ang)
            o = len(vts); lift = r.uniform(0.0, 0.05)
            for tk in (0.0, 0.5, 1.0):
                xk = x + dx * Ln * tk; yk = y + dy * Ln * tk; zk = z + lift * tk + 0.01 * math.sin(tk * math.pi)
                vts.append((xk + cu_ * wd / 2, -(yk + su_ * wd / 2), zk)); vts.append((xk - cu_ * wd / 2, -(yk - su_ * wd / 2), zk))
            fs.extend([(o, o + 1, o + 3, o + 2), (o + 2, o + 3, o + 5, o + 4)])
        if fs: BH.add(M[nom], vts, fs, True)


def foin_etale(BH, M, rng, c, sg, v, sol=0.075):
    """Foin tiré / étalé devant une vache au cornadis : amas de brins côté vaches (sur la litière), quelques brins qui pendent du râtelier."""
    r = random.Random(rng.randrange(1 << 30)); cu = c - sg * r.uniform(0.2, 0.6)
    brins(BH, M, None, int(r.uniform(35, 70)), r, lambda U, V: 0 * U, cu - 0.30, v - 0.38, cu + 0.30, v + 0.38, L=(0.14, 0.40), W=(0.012, 0.026), pal=r.choice(('foin', 'foin', 'foin_vert')), lever=(0.0, 0.06), axe=math.pi / 2, poids_axe=0.2, pose=0.012, sol=sol)
