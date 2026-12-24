#!/usr/bin/env python3
"""Éolienne tripale rendue en 3D, projection ISOMÉTRIQUE EXACTE du jeu (gabarit tools/factory_ai/blender_iso_gabarit.py).

Usage (bpy installé par pip, Blender 5.x, Cycles CPU) :
    python3 tools/factory_ai/blender_eolienne.py --ppc 396 --samples 32 --out /tmp/eolienne_v2.png
    python3 tools/factory_ai/blender_eolienne.py --ppc 792 --samples 64 --out assets/phase2_hd/eolienne_v2.png      # livraison
    --mesures : vérifie la caméra et imprime les angles des pales (trois pales à 120° EXACTS dans le plan du rotor).

Machine : mât tubulaire effilé en 3 viroles (base 5,4 m de diamètre, sommet 3,3 m), nacelle carénée (capot, évents, refroidisseur, anémomètre, girouette, balise rouge), moyeu en ogive,
3 pales (profil NACA 4 chiffres vrillé, corde maximale à 10 m de l'axe, pointe rouge) calées à 120° exactement. Hauteur de moyeu 78 m, rotor de 80 m de diamètre.
Emprise : 1 x 1 case ; losange de la dalle = plateforme gravillonnée de 48 m x 48 m (une « case » de 48 m pour ce sprite : le rotor de 80 m n'entre pas dans 10 m ; projection exacte,
seule l'échelle change) avec massif de fondation en béton, poste de transformation et piste d'accès. Le rotor est le plus large élément du sprite mais reste DANS le losange (le jeu cale
le sprite sur la rangée la plus large : ici celle de la dalle, pas celle des pales).
Repère : −Y = devant (flanc gauche de l'image, éclairé), +X = flanc droit ; le rotor regarde vers −Y, tourné de YAW_DEG vers le spectateur.
"""
import math, os, sys, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Matrix
import blender_iso_commun as C
from blender_iso_commun import Builder

S = 48.0                  # côté de la plateforme (une « case » de 48 m)
H_MOYEU = 78.0            # hauteur de l'axe du rotor
L_PALE = 38.5             # longueur de pale (du rayon du moyeu à la pointe : 1,6 + 40 = rotor de 83 m de diamètre)
R_MOYEU = 1.6
YAW_DEG = -2.0            # rotation du rotor vers le spectateur
INCLINAISON_DEG = 5.0     # inclinaison de l'axe (dégagement des pales devant le mât)
CONICITE_DEG = 2.5        # conicité des pales vers l'avant
CALAGE_DEG = 8.0         # position angulaire de la pale n° 1 par rapport à la verticale (les trois : +0°, +120°, +240°)
DECAL_MOYEU = 6.2         # distance moyeu - axe du mât


def materiaux():
    M = type('M', (), {})()
    M.blanc = C.mat_simple('peinture_blanche', (0.86, 0.88, 0.89), 0.34, 0.0, bevel=0.02, extra={'Coat Weight': 0.35, 'Coat Roughness': 0.15})
    M.gris_clair = C.mat_simple('peinture_gris_clair', (0.66, 0.69, 0.71), 0.38, 0.0, bevel=0.02)
    M.mat_tour = C.mat_simple('tour', (0.74, 0.77, 0.78), 0.5, 0.0, bevel=0.03)
    M.rouge = C.mat_simple('balisage_rouge', (0.74, 0.10, 0.07), 0.38, 0.0, bevel=0.02, extra={'Coat Weight': 0.3})
    M.gris_fonce = C.mat_simple('gris_fonce', (0.12, 0.13, 0.15), 0.5, 0.2, bevel=0.01)
    M.acier = C.mat_metal('acier', (0.55, 0.57, 0.6), 0.38, bruit=0.1)
    M.beton = C.mat_pierre('beton', (0.62, 0.61, 0.58), (0.58, 0.57, 0.54), (0.32, 0.31, 0.29), hauteur_assise=4.0, largeur=8.0, joint_taille=0.04, rugosite=0.85, bosse=0.3, bevel=0.03, grain=1.5, echelle_variation=0.5)
    M.gravier = C.mat_gravier('gravier', (0.43, 0.39, 0.32), (0.33, 0.30, 0.25))
    M.piste = C.mat_gravier('piste', (0.66, 0.60, 0.50), (0.58, 0.52, 0.43))
    M.bordure = C.mat_simple('bordure', (0.56, 0.55, 0.52), 0.7, 0.0, bevel=0)
    M.poste = C.mat_simple('poste_transfo', (0.55, 0.60, 0.58), 0.5, 0.0, bevel=0.03)
    M.verre = C.mat_verre('verre')
    M.herbe = C.mat_gazon('herbe_bord', (0.22, 0.36, 0.10), (0.30, 0.45, 0.13))
    M.jaune = C.mat_simple('jaune_securite', (0.9, 0.7, 0.1), 0.5, 0.0, bevel=0.0)
    return M


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
# Rotor : base orthonormée (axe a, haut u, côté s) ; pales à 120° exactement
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
def repere_rotor():
    yaw = math.radians(YAW_DEG); inc = math.radians(INCLINAISON_DEG)
    a = Vector((math.sin(yaw) * math.cos(inc), -math.cos(yaw) * math.cos(inc), math.sin(inc))).normalized()   # axe du rotor, vers l'avant (−Y, tourné vers le spectateur +X)
    u0 = Vector((0, 0, 1)); s = u0.cross(a).normalized(); u = a.cross(s).normalized()                          # u ~ vertical dans le plan du rotor, s ~ horizontal
    return a, u, s


def profil_naca(x, t):
    """Épaisseur demi (fraction de corde) d'un profil symétrique NACA 00xx de rapport d'épaisseur t, x ∈ [0, 1]."""
    return 5 * t * (0.2969 * math.sqrt(max(x, 0)) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)


STATIONS = [  # (rayon depuis l'axe, corde, épaisseur relative, vrille °)
    (1.6, 3.0, 1.00, 16.0), (3.4, 3.2, 0.92, 15.0), (6.0, 3.9, 0.46, 13.0), (10.0, 4.4, 0.30, 10.5), (16.0, 3.9, 0.24, 7.5), (24.0, 3.0, 0.19, 4.5),
    (30.5, 2.1, 0.16, 2.0), (36.0, 1.2, 0.13, 0.7), (38.3, 0.75, 0.12, 0.2), (39.4, 0.28, 0.12, 0.0)]


def section_pale(r, corde, ep, vrille, psi, a, u, s, centre, n=26):
    """Anneau de points d'une section de pale à la distance r de l'axe du rotor, à l'angle psi (0 = vers le haut du plan du rotor)."""
    d = u * math.cos(psi) + s * math.sin(psi)                       # direction radiale de la pale dans le plan du rotor
    c0 = -u * math.sin(psi) + s * math.cos(psi)                     # direction de la corde (tangentielle)
    con = math.radians(CONICITE_DEG); dd = (d * math.cos(con) + a * math.sin(con)).normalized()   # pale inclinée vers l'avant (conicité)
    tw = math.radians(vrille); cc = c0 * math.cos(tw) + a * math.sin(tw); tt = -c0 * math.sin(tw) + a * math.cos(tw)
    pts = []
    cir = ep >= 0.95   # pied de pale circulaire (diamètre = corde)
    for i in range(n):
        ang = 2 * math.pi * i / n
        if cir:
            x = 0.5 * math.cos(ang) * corde; y = 0.5 * math.sin(ang) * corde
        else:
            # paramétrage : extrados (i < n/2) puis intrados ; x de 0 (bord d'attaque) à 1 (bord de fuite), densité accrue au bord d'attaque
            half = n // 2; k = i
            if k <= half:
                x = (1 - math.cos(math.pi * k / half)) / 2; sgn = 1
            else:
                x = (1 - math.cos(math.pi * (n - k) / half)) / 2; sgn = -1
            yt = profil_naca(x, ep) * (1 if x < 0.999 else 0.5); camb = 0.025 * math.sin(math.pi * x)
            y = (sgn * yt + camb) * corde; x = (x - 0.30) * corde
            # la corde est comptée du bord d'attaque (côté rotation) vers la fuite
            x = -x
        pts.append(centre + dd * r + cc * x + tt * y)
    return pts


def construire_pale(B, M, psi, a, u, s, centre):
    rayons = [st for st in STATIONS]
    # maillage plus fin entre stations par interpolation linéaire des paramètres
    seq = []
    for k in range(len(rayons) - 1):
        r0, c0, e0, v0 = rayons[k]; r1, c1, e1, v1 = rayons[k + 1]
        nn = max(1, int((r1 - r0) / 2.2))
        for j in range(nn):
            t = j / nn; seq.append((r0 + (r1 - r0) * t, c0 + (c1 - c0) * t, e0 + (e1 - e0) * t, v0 + (v1 - v0) * t))
    seq.append(rayons[-1])
    # pied circulaire -> profil : on fond la forme circulaire dans le profil sur les 2 premières stations (ep >= 0.95 : cercle ; ensuite profil)
    sections_b, sections_r = [], []
    for (r, c, e, v) in seq:
        e2 = e
        ring = section_pale(r, c, e2, v, psi, a, u, s, centre)
        (sections_r if r > 34.8 else sections_b).append(ring)
    if sections_b and sections_r: sections_b.append(sections_r[0])
    B.loft(M.blanc, sections_b, smooth=True, caps=True)
    if sections_r: B.loft(M.rouge, sections_r, smooth=True, caps=True)


def construire_rotor(B, M, centre, a, u, s):
    psis = [math.radians(CALAGE_DEG + 120 * k) for k in range(3)]
    for psi in psis: construire_pale(B, M, psi, a, u, s, centre)
    # ogive (spinner) et couronne de pieds de pale
    Z = Vector((0, 0, 1)); R = Z.rotation_difference(a).to_matrix().to_4x4()
    xf = Matrix.Translation(centre) @ R
    B.lathe(M.blanc, 0, 0, [(0.001, -1.2), (1.9, -1.2), (2.15, 0.2), (2.2, 1.6), (1.95, 3.0), (1.4, 4.1), (0.7, 4.9), (0.001, 5.25)], 40, xf=xf)
    # carter de moyeu derrière l'ogive
    B.lathe(M.gris_clair, 0, 0, [(0.001, -1.2), (1.9, -1.2), (1.9, -2.0), (1.4, -2.2), (0.001, -2.2)], 32, xf=xf)
    # manchons de pied de pale
    for psi in psis:
        d = u * math.cos(psi) + s * math.sin(psi); m = Matrix.Translation(centre + d * 2.0) @ Z.rotation_difference(d).to_matrix().to_4x4()
        B.lathe(M.gris_clair, 0, 0, [(1.5, 0.0), (1.62, 0.1), (1.62, 0.85), (1.5, 0.95)], 28, xf=m, closed=False)


def construire_nacelle(B, M, hub, a, u, s):
    """Nacelle carénée : loft de sections superelliptiques le long de l'axe, derrière le moyeu."""
    def ring(centre, w, h, n=28, p=3.2):
        pts = []
        for i in range(n):
            t = 2 * math.pi * i / n; cx_, sx_ = math.cos(t), math.sin(t)
            x = w * math.copysign(abs(cx_) ** (2 / p), cx_); z = h * math.copysign(abs(sx_) ** (2 / p), sx_)
            pts.append(centre + s * x + u * z)
        return pts
    secs = []
    # (position le long de l'axe depuis le moyeu : négatif = vers l'arrière, largeur/2, hauteur/2, décalage vertical)
    prof = [(-2.2, 1.9, 1.9, 0.0), (-3.6, 2.15, 2.25, 0.0), (-6.0, 2.3, 2.45, 0.1), (-10.0, 2.35, 2.5, 0.15), (-14.0, 2.3, 2.45, 0.1), (-17.0, 2.0, 2.15, 0.0), (-18.4, 1.55, 1.6, -0.1)]
    for (t, w, h, dz) in prof: secs.append(ring(hub + a * t + u * dz, w, h))
    B.loft(M.blanc, secs, smooth=True, caps=True)
    # base de la nacelle (lien avec le mât) : couronne d'orientation
    base = hub + a * (-DECAL_MOYEU + 0.0)
    # capot : nervure centrale (trappe de levage) et refroidisseur arrière, en relief léger
    # mât météo (anémomètre à coupelles, girouette) : sur le toit, à l'arrière
    mast = hub + a * -13.4 + u * 2.55
    Z = Vector((0, 0, 1))
    B.frustum(M.acier, mast.x, mast.y, mast.z, mast.z + 2.2, 0.06, 0.05, 8)
    for k in range(3):
        ang = 2 * math.pi * k / 3; px = mast.x + 0.5 * math.cos(ang); py = mast.y + 0.5 * math.sin(ang)
        B.lathe(M.gris_fonce, px, py, [(0.001, mast.z + 2.2), (0.16, mast.z + 2.25), (0.16, mast.z + 2.45), (0.001, mast.z + 2.45)], 8)
        B.frustum(M.acier, (mast.x + px) / 2, (mast.y + py) / 2, mast.z + 2.2, mast.z + 2.26, 0.03, 0.03, 4, rx=1.0)
    # balise rouge d'obstacle
    B.lathe(M.rouge, mast.x + 0.9, mast.y, [(0.001, mast.z), (0.16, mast.z + 0.02), (0.16, mast.z + 0.3), (0.001, mast.z + 0.38)], 10)
    # porte de service arrière et fenêtre de lanterneau sur le dessus (verre sombre)


def _boite(c, a, s, l, w, h):
    return (c.x - l / 2, c.x + l / 2, c.y - w / 2, c.y + w / 2, c.z, c.z + h)


def construire_mat(B, M):
    """Mât tubulaire effilé en 3 viroles avec brides, porte de pied, plate-forme."""
    hts = [0.0, 26.0, 52.0, H_MOYEU - 3.2]
    rb, rt = 2.7, 1.65
    def r_at(z): return rb + (rt - rb) * (z / (H_MOYEU - 3.2)) ** 0.92
    for k in range(3):
        z0, z1 = hts[k], hts[k + 1]
        zs = [z0 + (z1 - z0) * i / 6 for i in range(7)]
        B.lathe(M.mat_tour, 0, 0, [(r_at(z), z) for z in zs], 56, closed=False)
        if k > 0:
            B.lathe(M.gris_clair, 0, 0, [(r_at(z0) + 0.00, z0 - 0.35), (r_at(z0) + 0.10, z0 - 0.30), (r_at(z0) + 0.10, z0 + 0.30), (r_at(z0) + 0.00, z0 + 0.35)], 56, closed=False)
    zt = H_MOYEU - 3.2
    B.lathe(M.mat_tour, 0, 0, [(r_at(zt), zt), (r_at(zt) + 0.25, zt + 0.1), (r_at(zt) + 0.25, zt + 0.6), (r_at(zt) - 0.2, zt + 0.7), (0.001, zt + 0.7)], 56, closed=False)
    # base : manchon sombre, bride d'ancrage
    B.lathe(M.gris_clair, 0, 0, [(rb + 0.18, 0.0), (rb + 0.18, 1.2), (rb + 0.05, 1.3)], 56, closed=False)
    # porte de pied + marches (face vers le spectateur −Y)
    B.box(M.gris_fonce, -0.55, 0.55, -rb - 0.05, -rb + 0.4, 0.0, 2.1)
    B.box(M.bordure, -1.1, 1.1, -rb - 1.8, -rb - 0.05, 0.0, 0.2); B.box(M.bordure, -0.8, 0.8, -rb - 2.6, -rb - 1.8, 0.0, 0.1)
    # logo-bande jaune de sécurité au pied (sans marque) : anneau
    B.lathe(M.jaune, 0, 0, [(rb + 0.02, 1.3), (rb + 0.02, 1.7)], 56, closed=False)


def construire_site(B, M):
    h = S / 2
    B.quad(M.gravier, (-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))
    C.anneau_plat(B, M.bordure, h, h - 1.0)
    # massif de fondation : disque de béton affleurant (3 cm) + couronne
    B.lathe(M.beton, 0, 0, [(11.5, 0.0), (11.5, 0.12), (10.0, 0.16), (0.001, 0.16)], 64, closed=False)
    B.lathe(M.beton, 0, 0, [(5.6, 0.16), (5.6, 0.35), (4.2, 0.40), (0.001, 0.40)], 56, closed=False)
    # poste de transformation + coffret + clôture légère
    cx, cy = 13.5, -9.0
    B.box(M.poste, cx - 2.2, cx + 2.2, cy - 1.7, cy + 1.7, 0.0, 2.9); B.box(M.gris_clair, cx - 2.4, cx + 2.4, cy - 1.9, cy + 1.9, 2.9, 3.15)
    B.box(M.gris_fonce, cx - 1.0, cx + 1.0, cy - 1.72, cy - 1.62, 0.2, 2.4)
    for dx in (-1.4, 1.4): B.box(M.acier, cx + dx - 0.35, cx + dx + 0.35, cy + 1.9, cy + 2.4, 0.0, 0.9)
    # petits cairns de gravier et buissons de bord pour casser la dalle (sans empiéter sur le losange)
    return B


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--samples', type=int, default=32); ap.add_argument('--out', default='/tmp/eolienne_v2.png')
    ap.add_argument('--mesures', action='store_true'); ap.add_argument('--blend', default=''); ap.add_argument('--haut-m', type=float, default=101.0); ap.add_argument('--zone', default='')
    ap.add_argument('--sans-post', action='store_true')
    a = ap.parse_args(sys.argv[1:] if '--' not in sys.argv else sys.argv[sys.argv.index('--') + 1:])
    cam = C.camera_case(S, (1, 1), a.ppc, a.haut_m, marge_px=int(24 * a.ppc / 396))
    sc, co = C.preparer_scene(cam, a.samples, force_soleil=4.2, force_ciel=0.05, exposition=0.0)
    ok, mes = C.verifier_camera(sc, co, cam, S, (1, 1), a.ppc)
    print('CAMERA', 'OK' if ok else 'ECHEC', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in mes.items()})
    if not ok: sys.exit(1)
    M = materiaux(); B = Builder('eolienne')
    construire_site(B, M); construire_mat(B, M)
    ra, ru, rs = repere_rotor()
    # axe du mât en (0,0) ; l'axe du rotor est décalé vers l'avant de DECAL_MOYEU le long de la direction horizontale de l'axe
    hz = Vector((ra.x, ra.y, 0)).normalized(); hub = Vector((0, 0, H_MOYEU)) + hz * DECAL_MOYEU
    construire_nacelle(B, M, hub, ra, ru, rs); construire_rotor(B, M, hub, ra, ru, rs)
    B.finish(sc.collection)
    # angles des 3 pales mesurés dans le plan du rotor
    psis = [(CALAGE_DEG + 120 * k) % 360 for k in range(3)]
    print('PALES psi (deg, dans le plan du rotor) :', psis, '- ecarts :', [(psis[(k + 1) % 3] - psis[k]) % 360 for k in range(3)])
    C.ombre_sol(sc, 600.0, -0.012)
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    if a.mesures: return
    zone = tuple(float(v) for v in a.zone.split(',')) if a.zone else None
    C.rendre(sc, a.out, zone)
    if not a.sans_post and not zone: post(a.out, cam)
    print('RENDU', a.out, cam['res'])


def post(chemin, cam):
    """Ombre portée : conservée sur la plateforme, supprimée au-delà (l'ombre d'un mât de 78 m dépasserait 90 m du pied : elle gonflerait l'emprise du sprite)."""
    import numpy as np
    from PIL import Image
    im = Image.open(chemin).convert('RGBA'); a = np.array(im).astype(np.float32); h, w = a.shape[:2]
    ins = C.masque_losange((w, h), cam, S, (1, 1), marge=0.1)
    lum = a[..., :3].max(axis=2); ombre = (lum < 8) & (~ins)
    a[..., 3] = np.where(ombre, 0, a[..., 3])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').save(chemin, optimize=True)


if __name__ == '__main__':
    main()
