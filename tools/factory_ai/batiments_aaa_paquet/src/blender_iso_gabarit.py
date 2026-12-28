#!/usr/bin/env python3
"""Gabarit de caméra Blender pour re-rendre un sprite de bâtiment à la projection EXACTE du jeu (pente de dalle 0,500, 2:1).

Deux usages :
  1. Sous Blender (Mac) :   blender -b -P tools/factory_ai/blender_iso_gabarit.py -- [--cases 1x1] [--ppc 396] [--haut-m 20] [--out /tmp/gabarit] [--rendre]
        crée la scène (cube de 1 case de 10 × 10 × 10 m par défaut, sol plat sans flanc), la caméra et le soleil, VÉRIFIE par projection (world_to_camera_view) puis, avec --rendre,
        sur l'image rendue : pente des arêtes basses = 0,500 ± 0,005, largeur du losange = ppc × (l+p)/2, hauteur d'un mètre vertical = 8,091 × ppc / 132 px. Code de sortie 1 si une vérification échoue.
  2. Sans Blender (contrôle du calcul, testable partout) :   python3 tools/factory_ai/blender_iso_gabarit.py --sans-blender
        applique la MÊME caméra (matrice de rotation, échelle orthographique) à un cube de 1 case en numpy et vérifie les mêmes nombres ; c'est ce que teste
        wall-street-empire/tools/tests/t146_iso_v2.js.

Géométrie du jeu (contrat_jeu.json) : x_écran = (u − v)·TW/2, y_écran = (u + v)·TH/2 avec TW = 132, TH = 66 ; 1 case = 10 m (9,99) ; étage 3,3 m = 26,7 px => 8,091 px par mètre de hauteur
(à l'échelle du jeu ; × ppc/132 à l'échelle du rendu).

Caméra (nombres testés) :
  type ORTHO ; rotation_euler = (60°, 0°, 45°) (élévation 30° => pente de dalle sin 30° = 0,500) ; position = cible + 100 m × (0,6124 ; −0,6124 ; 0,5) ;
  échelle ortho = max(largeur_px, hauteur_px) / pixels_par_mètre, avec pixels_par_mètre = ppc / (10 m × √2) = 28,00 pour ppc = 396 (3 px par px du jeu) ;
  correspondance des axes : case du jeu (u, v) = (X Blender, −Y Blender) ; l'axe écran-droite est (X + Y)/√2, la ligne de plus grande pente vers le spectateur est (X − Y)/√2.
Soleil : direction de propagation (0,80 ; 0,35 ; −0,70) normalisée => flanc gauche clair, flanc droit sombre, ombre portée vers le bas-droite (convention du jeu).
Sol : plan de la dalle SANS ÉPAISSEUR (aucun flanc de terre) ; fond transparent (film_transparent), couleur Standard, sans bruit de fond.
"""
import math, os, sys

TW, TH = 132, 66
CASE_M = 10.0
PX_PAR_M_V_JEU = 8.091
ELEV_DEG = 30.0
AZIM_DEG = 45.0
DIST_M = 100.0
PENTE_CIBLE = 0.5


def _rot_x(a):
    c, s = math.cos(a), math.sin(a); return [[1, 0, 0], [0, c, -s], [0, s, c]]


def _rot_z(a):
    c, s = math.cos(a), math.sin(a); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def _mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _app(M, v):
    return [sum(M[i][k] * v[k] for k in range(3)) for i in range(3)]


def camera(cases=(1, 1), ppc=396, haut_m=20.0, marge_px=24):
    """Paramètres de la caméra et de l'image pour un sprite dont la dalle fait cases = (largeur, profondeur) cases.
    Renvoie un dict : res (px), ortho_scale, rotation_deg, location (m), px_par_m, shift_y, yc (rangée du centre de dalle dans l'image), axes."""
    l, p = cases
    px_par_m = ppc / (CASE_M * math.sqrt(2))                    # pixels écran par mètre de sol (horizontal, projeté)
    demi_diag = (l + p) / 2.0 * ppc / 2.0                       # demi-largeur du losange de dalle, px
    demi_haut = demi_diag * PENTE_CIBLE                          # demi-hauteur du losange, px
    larg = int(math.ceil(2 * demi_diag + 2 * marge_px))
    haut_px = haut_m * PX_PAR_M_V_JEU * ppc / TW                 # hauteur du volume le plus haut, px
    haut = int(math.ceil(marge_px + haut_px + demi_haut + demi_haut + marge_px))
    yc = haut - marge_px - demi_haut                             # rangée du centre de dalle (sol z = 0)
    rot = (90.0 - ELEV_DEG, 0.0, AZIM_DEG)
    R = _mul(_rot_z(math.radians(rot[2])), _rot_x(math.radians(rot[0])))
    fwd = _app(R, [0, 0, -1])
    loc = [-DIST_M * fwd[i] for i in range(3)]
    ortho = max(larg, haut) / px_par_m
    shift_y = (haut / 2.0 - yc) / max(larg, haut)                # fraction de la plus grande dimension (convention Blender : positif = le contenu monte ; vérifié par projection dans le script)
    return dict(res=(larg, haut), ortho_scale=ortho, rotation_deg=rot, location=loc, px_par_m=px_par_m, shift_y=shift_y, yc=yc, ppc=ppc, cases=cases,
                right=_app(R, [1, 0, 0]), up=_app(R, [0, 1, 0]), fwd=fwd, R=R)


def projeter(cam, pt):
    """Projection orthographique d'un point monde (X, Y, Z en m) vers (colonne, rangée) de l'image, sans passer par Blender (même modèle)."""
    larg, haut = cam['res']; ppm = cam['px_par_m']
    r, u = cam['right'], cam['up']
    sx = sum(pt[i] * r[i] for i in range(3)); sy = sum(pt[i] * u[i] for i in range(3))
    # le centre de l'image correspond à l'origine (cible) décalée de shift_y ; yc = rangée de l'origine
    return larg / 2.0 + sx * ppm, cam['yc'] - sy * ppm


def verifier_sans_blender(cases=(1, 1), ppc=396, tol=0.005):
    """Cube de `cases` cases (côté 10 m, hauteur 10 m) : mesure la pente des arêtes basses, la largeur du losange, le mètre vertical. Renvoie (ok, mesures)."""
    cam = camera(cases, ppc)
    l, p = cases
    # case du jeu (u, v) -> monde (X, Y) = (u, −v) ; la dalle occupe u ∈ [−l/2, l/2], v ∈ [−p/2, p/2] cases, centrée sur l'origine
    def sol(u, v, z=0.0): return (u * CASE_M, -v * CASE_M, z)
    g = projeter(cam, sol(-l / 2, -p / 2)); d = projeter(cam, sol(l / 2, -p / 2)); b = projeter(cam, sol(l / 2, p / 2)); h = projeter(cam, sol(-l / 2, p / 2))
    # sommets : (-,-) = haut ; (+,+) = bas ; (+,-) = droite ; (-,+) = gauche
    haut_, droite, bas, gauche = g, d, b, h
    pente = (bas[1] - gauche[1]) / (bas[0] - gauche[0])
    pente_d = (droite[1] - bas[1]) / (droite[0] - bas[0])
    largeur = droite[0] - gauche[0]
    z0 = projeter(cam, sol(0, 0, 0)); z1 = projeter(cam, sol(0, 0, 1.0))
    px_m_v = z0[1] - z1[1]
    attendu_larg = (l + p) / 2.0 * ppc
    attendu_v = PX_PAR_M_V_JEU * ppc / TW
    mes = dict(pente_gauche_bas=pente, pente_bas_droite=-pente_d, largeur_losange_px=largeur, attendu_largeur_px=attendu_larg, px_par_m_vertical=px_m_v, attendu_px_par_m_vertical=attendu_v,
               centre_x=(gauche[0] + droite[0]) / 2, centre_x_image=cam['res'][0] / 2, centre_y=(haut_[1] + bas[1]) / 2, yc=cam['yc'], res=cam['res'], ortho_scale=cam['ortho_scale'])
    ok = (abs(pente - PENTE_CIBLE) <= tol and abs(-pente_d - PENTE_CIBLE) <= tol and abs(largeur - attendu_larg) <= 0.01 * attendu_larg and abs(px_m_v - attendu_v) <= 0.02 * attendu_v
          and abs(mes['centre_x'] - mes['centre_x_image']) < 1.0 and abs(mes['centre_y'] - mes['yc']) < 1.0)
    return ok, mes


def _cases(s):
    a, b = s.lower().split('x'); return int(a), int(b)


def sous_blender(argv):
    import bpy, mathutils
    from bpy_extras.object_utils import world_to_camera_view
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--cases', default='1x1'); ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--haut-m', type=float, default=10.0)
    ap.add_argument('--out', default='/tmp/gabarit_iso'); ap.add_argument('--rendre', action='store_true'); ap.add_argument('--cube-m', type=float, default=10.0, help='hauteur du cube de test')
    a = ap.parse_args(argv)
    cases = _cases(a.cases); cam = camera(cases, a.ppc, max(a.haut_m, a.cube_m))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = cam['res']; sc.render.resolution_percentage = 100
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    try: sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception: sc.render.engine = 'BLENDER_EEVEE'
    # sol plat SANS ÉPAISSEUR + cube de test (case de 10 m, hauteur --cube-m) ; sur la dalle, centrée sur l'origine
    l, p = cases
    def mat(nom, rgb):
        m = bpy.data.materials.new(nom); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (rgb[0], rgb[1], rgb[2], 1); return m
    bpy.ops.mesh.primitive_plane_add(size=1); sol = bpy.context.active_object; sol.name = 'dalle'; sol.scale = (l * CASE_M, p * CASE_M, 1); sol.data.materials.append(mat('dalle', (0.55, 0.55, 0.55)))
    bpy.ops.mesh.primitive_cube_add(size=1); cube = bpy.context.active_object; cube.name = 'cube_test'
    cube.scale = (CASE_M * 0.98, CASE_M * 0.98, a.cube_m); cube.location = (0, 0, a.cube_m / 2); cube.data.materials.append(mat('cube', (0.8, 0.8, 0.8)))
    cd = bpy.data.cameras.new('cam_iso'); cd.type = 'ORTHO'; cd.ortho_scale = cam['ortho_scale']; cd.clip_start = 0.1; cd.clip_end = 1000
    co = bpy.data.objects.new('cam_iso', cd); sc.collection.objects.link(co); sc.camera = co
    co.rotation_euler = tuple(math.radians(x) for x in cam['rotation_deg']); co.location = tuple(cam['location']); cd.shift_x = 0.0; cd.shift_y = cam['shift_y']
    sd = bpy.data.lights.new('soleil', 'SUN'); sd.energy = 3.0; so = bpy.data.objects.new('soleil', sd); sc.collection.objects.link(so)
    dirv = mathutils.Vector((0.80, 0.35, -0.70)).normalized(); so.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    def pix(pt):
        v = world_to_camera_view(sc, co, mathutils.Vector(pt)); return v.x * cam['res'][0], (1 - v.y) * cam['res'][1]
    # si le décalage vertical a un signe contraire à celui supposé, on le corrige par projection de l'origine (rangée attendue : yc)
    y0 = pix((0, 0, 0))[1]
    if abs(y0 - cam['yc']) > 1.0:
        cd.shift_y = -cd.shift_y; bpy.context.view_layer.update(); y0 = pix((0, 0, 0))[1]
    assert abs(y0 - cam['yc']) <= 1.0, 'rangée du centre de dalle : %.1f attendu %.1f' % (y0, cam['yc'])
    # monde (X, Y) = (u, −v) : sommet gauche (u −, v +) = (−, −Y) ; bas (u +, v +) = (+, −Y)
    gauche = pix((-l * CASE_M / 2, -p * CASE_M / 2, 0)); bas = pix((l * CASE_M / 2, -p * CASE_M / 2, 0)); droite = pix((l * CASE_M / 2, p * CASE_M / 2, 0))
    pente = (bas[1] - gauche[1]) / (bas[0] - gauche[0]); largeur = droite[0] - gauche[0]
    z0, z1 = pix((0, 0, 0)), pix((0, 0, 1.0)); pxv = z0[1] - z1[1]
    res = dict(pente_projetee=pente, largeur_px=largeur, attendu_largeur=(l + p) / 2.0 * a.ppc, px_par_m_vertical=pxv, attendu_px_par_m_vertical=PX_PAR_M_V_JEU * a.ppc / TW, res=cam['res'], ortho_scale=cam['ortho_scale'])
    ok = abs(pente - PENTE_CIBLE) <= 0.005 and abs(largeur - res['attendu_largeur']) <= 0.01 * res['attendu_largeur'] and abs(pxv - res['attendu_px_par_m_vertical']) <= 0.02 * res['attendu_px_par_m_vertical']
    if a.rendre:
        os.makedirs(a.out, exist_ok=True); sc.render.filepath = os.path.join(a.out, 'gabarit_%s_ppc%d.png' % (a.cases, a.ppc)); bpy.ops.render.render(write_still=True)
        import numpy as np
        img = bpy.data.images.load(sc.render.filepath); w_, h_ = img.size; px = np.array(img.pixels[:]).reshape(h_, w_, 4)[::-1]
        m = px[..., 3] > 0.5
        # pente mesurée sur le bord bas-gauche de la silhouette du SOL seul n'est pas isolable avec le cube : on mesure le bord bas du losange (rangées sous le centre)
        ys = np.where(m.any(1))[0]; y_bas = ys.max(); xs_bas = np.where(m[y_bas])[0]; cx = xs_bas.mean()
        pts = [(np.where(m[y])[0].min(), y) for y in range(int(cam['yc'] + 0.1 * (y_bas - cam['yc'])), int(y_bas - 0.1 * (y_bas - cam['yc'])))]
        pm = np.polyfit([q[0] for q in pts], [q[1] for q in pts], 1)[0]
        res['pente_rendue'] = abs(pm); ok = ok and abs(abs(pm) - PENTE_CIBLE) <= 0.01
    print('GABARIT', res); print('OK' if ok else 'ECHEC'); sys.exit(0 if ok else 1)


if __name__ == '__main__':
    if '--sans-blender' in sys.argv:
        tout = True
        for c in ((1, 1), (2, 1), (2, 2), (3, 3), (5, 4)):
            ok, m = verifier_sans_blender(c)
            print(c, 'OK' if ok else 'ECHEC', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}); tout = tout and ok
        cam = camera((1, 1), 396, 10.0)
        print('camera 1x1 ppc 396 :', {k: (tuple(round(x, 4) for x in v) if isinstance(v, (list, tuple)) and k in ('rotation_deg', 'location') else (round(v, 4) if isinstance(v, float) else v)) for k, v in cam.items() if k in ('res', 'ortho_scale', 'rotation_deg', 'location', 'px_par_m', 'shift_y', 'yc')})
        sys.exit(0 if tout else 1)
    try:
        import bpy  # noqa: F401
    except ImportError:
        print('Blender absent : lancer avec --sans-blender pour le contrôle du calcul, ou : blender -b -P ' + sys.argv[0] + ' -- ...'); sys.exit(2)
    sous_blender(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
