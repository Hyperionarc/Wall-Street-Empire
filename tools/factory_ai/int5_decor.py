#!/usr/bin/env python3
"""Decor de vie de l'interieur cochons v5 : etats de salete des enclos (propre-mouille / normal / sale), nourriture dans les auges, details muraux (armoire de commande, enrouleur, gaines), traces dans l'allee.
Tout est peint EN PROJECTION DU GABARIT (cam.p) sur le sans_vivants ; aucun FLUX. Fonctions pures : (image RGBA, cam, ...) -> image RGBA."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_porcs3_int as SI

PEN_W = SI.PEN_W; ALLEE = SI.ALLEE; W_ = SI.W


def poly_mask(shape, cam, pts_uvz):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon([cam.p(*p)[:2] for p in pts_uvz], fill=255); return np.asarray(m) > 0


def floor_masks(sc, shape):
    """Masques de sol exacts d'apres les couleurs du gabarit (cloisons, auges, murs exclus) ; erodes de 2 px (le FLUX decale les bords de 3-5 px)."""
    g = np.asarray(sc.rendu(avec_sol=True).convert('RGB')).astype(int); out = {}
    for nom, col in (('repos', (182, 180, 172)), ('fond', (96, 92, 86)), ('allee', (206, 204, 198))):
        m = (np.abs(g - np.array(col)).max(axis=2) <= 2); out[nom] = ndi.binary_erosion(m, iterations=2)
    return out


FM = {}


def zones_case(c):
    """Rectangles (u0,u1,v0,v1) : sol plein ('repos') et caillebotis ('fond') de la case."""
    u0, u1 = c['u0'] + 0.1, c['u1'] - 0.1
    if c['rangee'] == 'arriere': return dict(repos=(u0, u1, 2.5, ALLEE[0]), fond=(u0, u1, 0.3, 2.5))
    return dict(repos=(u0, u1, ALLEE[1], W_ - 2.5), fond=(u0, u1, W_ - 2.5, W_ - 0.3))


def rect_mask(shape, cam, r, z=0.0):
    u0, u1, v0, v1 = r; return poly_mask(shape, cam, [(u0, v0, z), (u1, v0, z), (u1, v1, z), (u0, v1, z)])


def noise(shape, sig, rng, seuil=None):
    n = ndi.gaussian_filter(rng.normal(0, 1, shape), sig); n = (n - n.mean()) / (n.std() + 1e-9); return n


def etat_sale(im, cam, c, rng, force=1.0):
    """Case sale : nappes de lisier (brun-vert, humides, reflets) sur le sol plein (surtout pres du caillebotis) et sur le caillebotis ; souillures eparses."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; Z = zones_case(c)
    rep = rect_mask((H, W), cam, Z['repos']) & FM['repos']; fond = rect_mask((H, W), cam, Z['fond']) & FM['fond']; ix = c['rangee'] == 'arriere'
    # distance au caillebotis (m) -> probabilite de souillure
    yy, xx = np.mgrid[:H, :W]; u_ = ((yy - cam.oy) / cam.ky + (xx - cam.ox) / cam.kx) / 2; v_ = ((yy - cam.oy) / cam.ky - (xx - cam.ox) / cam.kx) / 2
    dfond = (v_ - 2.5) if ix else (W_ - 2.5 - v_); dfond = np.clip(dfond, 0, 9)
    n1 = noise((H, W), 7, rng); n2 = noise((H, W), 2.2, rng); n3 = noise((H, W), 14, rng)
    p = 1.05 * force - dfond * 0.28 + 0.55 * n1 + 0.12 * n2 + 0.3 * n3
    nappe = (p > 0.55) & rep; nappe = ndi.binary_closing(nappe, iterations=3) & rep; nappe = ndi.binary_opening(nappe, iterations=2)
    al = ndi.gaussian_filter(nappe.astype(float), 1.1) * rep
    bord = ndi.gaussian_filter((nappe & ~ndi.binary_erosion(nappe, iterations=2)).astype(float), 0.8)
    # couleur lisier : brun-vert sombre, variation lente ; reflets humides
    base = np.array([78, 66, 46], float) + n3[..., None] * np.array([8, 8, 6]) + n2[..., None] * 3
    humide = np.clip((n1 - 0.2) * 1.4, 0, 1) * al
    spec = np.clip(n2 - 1.7, 0, 1) * al * 70
    out = a[..., :3] * (1 - 0.7 * al[..., None]) + base * 0.7 * al[..., None]
    out = out * (1 - 0.18 * bord[..., None]) + np.array([60, 48, 28]) * 0.18 * bord[..., None]
    out += spec[..., None] * np.array([1.0, 0.98, 0.9]); out += humide[..., None] * np.array([12, 10, 6])
    # caillebotis encrasse : brun sur les lattes
    enc = ndi.gaussian_filter(((0.55 + 0.35 * n1 + 0.2 * n2) > 0.3).astype(float) * fond, 1.0) * 0.55 * force
    out = out * (1 - enc[..., None]) + np.array([72, 56, 34]) * enc[..., None]
    # quelques crottes / pailles isolees sur le sol plein
    pts = (n2 > 2.5) & rep & ~nappe; pts = ndi.gaussian_filter(ndi.binary_dilation(pts, iterations=1, structure=np.ones((2, 2))).astype(float), 0.7)
    out = out * (1 - 0.45 * pts[..., None]) + np.array([66, 54, 36]) * 0.45 * pts[..., None]
    res = np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'); return Image.fromarray(res, 'RGBA')


def etat_lave(im, cam, c, rng, force=1.0):
    """Case lavee : beton assombri et humide, reflets doux (fenetres), flaques claires, caillebotis net et luisant."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; Z = zones_case(c)
    rep = rect_mask((H, W), cam, Z['repos']) & FM['repos']; fond = rect_mask((H, W), cam, Z['fond']) & FM['fond']
    n1 = noise((H, W), 9, rng); n2 = noise((H, W), 3, rng); yy, xx = np.mgrid[:H, :W]
    wet = ndi.gaussian_filter(rep.astype(float), 1.0)
    out = a[..., :3].copy()
    out = out * (1 - 0.14 * force * wet[..., None]) + np.array([-4, 0, 6]) * wet[..., None] * force                   # plus sombre, legerement froid
    # flaques : zones ou n1 est haut
    fl = (n1 > 0.75) & rep; fl = ndi.binary_opening(fl, iterations=1); fa = ndi.gaussian_filter(fl.astype(float), 0.9)
    ciel = np.array([176, 192, 206]); out = out * (1 - 0.65 * fa[..., None]) + ciel * 0.65 * fa[..., None]
    rim = ndi.gaussian_filter((fl & ~ndi.binary_erosion(fl, iterations=1)).astype(float), 0.6); out = out * (1 - 0.3 * rim[..., None]) + np.array([90, 94, 98]) * 0.3 * rim[..., None]
    # reflets : bandes claires obliques le long de u (reflet des fenetres) sur le sol mouille
    band = np.clip(np.sin((xx * 0.5 - yy * 1.0) / 11.0 + n1 * 1.6), 0, 1) ** 6 * wet * 0.5 * force
    out += band[..., None] * np.array([34, 36, 38])
    # caillebotis lave : lattes un peu plus claires et brillantes
    out = out + (ndi.gaussian_filter(fond.astype(float), 0.8) * 10 * force)[..., None]
    res = np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'); return Image.fromarray(res, 'RGBA')


def trace_allee(im, cam, rng, zone_u=(2, 34), force=1.0):
    """Allee centrale : traces de bottes/roues brunes, quelques eclaboussures et un peu d'humidite ; sans motif regulier."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; r = (zone_u[0], zone_u[1], ALLEE[0] + 0.15, ALLEE[1] - 0.15); m = rect_mask((H, W), cam, r) & FM['allee']
    n1 = noise((H, W), 6, rng); n2 = noise((H, W), 2.0, rng); n3 = noise((H, W), 18, rng)
    yy, xx = np.mgrid[:H, :W]; u_ = ((yy - cam.oy) / cam.ky + (xx - cam.ox) / cam.kx) / 2; v_ = ((yy - cam.oy) / cam.ky - (xx - cam.ox) / cam.kx) / 2
    # deux ornieres le long de u (roues du chariot) + taches
    orn = (np.exp(-((v_ - 7.55) / 0.1) ** 2) + np.exp(-((v_ - 8.45) / 0.1) ** 2)) * np.clip(0.2 + 0.5 * n1, 0, 1) * 0.35
    tache = np.clip((n1 + 0.3 * n2 - 1.3) * 1.2, 0, 1) * 0.45
    al = ((orn + tache) * m * force).clip(0, 0.7); al = ndi.gaussian_filter(al, 0.7)
    col = np.array([116, 106, 90], float)
    out = a[..., :3] * (1 - al[..., None]) + col * al[..., None]
    # humide au voisinage des cases en lavage : voile sombre dans n3
    hum = np.clip(n3 - 0.5, 0, 1) * m * 0.2 * force; out = out * (1 - hum[..., None]) + np.array([120, 126, 134]) * hum[..., None]
    res = np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'); return Image.fromarray(res, 'RGBA')


def trace_chemin(im, cam, pts_uv, rng, largeur=0.5, col=(96, 80, 54), alpha=0.5):
    """Trace d'un ecoulement brun (lisier/eau sale) le long d'une polyligne (u,v) : ruisselle vers l'allee."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i in range(len(pts_uv) - 1):
        p0 = cam.p(*pts_uv[i], 0)[:2]; p1 = cam.p(*pts_uv[i + 1], 0)[:2]; d.line([p0, p1], fill=255, width=max(2, int(largeur * cam.kx * 0.9)))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(2.4))).astype(float) / 255; n = noise((H, W), 4.0, rng); m = m * np.clip(0.8 + 0.22 * n, 0, 1) * alpha
    out = a[..., :3] * (1 - m[..., None]) + np.array(col, float) * m[..., None]
    spec = np.clip(n - 1.2, 0, 1) * m * 90; out += spec[..., None]
    return Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'), 'RGBA')


# ------------------------------------------------------------------ auges : nourriture
def auge_geom(c):
    uc = (c['u0'] + c['u1']) / 2; v = c['v_auge']; return uc, v


def nourrit_auge(im, cam, c, rng, mode='granules', niveau=0.8):
    """Remplit l'auge inox (3,2 x 0,5 m, h 0,3) : 'granules' (monticule brun de granules, reflets mats), 'soupe' (mash humide brillant), 'vide' (rien). Dessine dans l'ouverture de la face superieure."""
    if mode == 'vide': return im
    uc, v = auge_geom(c); a = im.convert('RGBA'); W, H = a.size; S = 4
    u0, u1, v0, v1 = uc - 1.52, uc + 1.52, v - 0.21, v + 0.21; zrim = 0.3; zf = 0.3 - 0.05 + 0.1 * niveau
    pts = lambda z, uu0, uu1, vv0, vv1: [cam.p(uu0, vv0, z), cam.p(uu1, vv0, z), cam.p(uu1, vv1, z), cam.p(uu0, vv1, z)]
    corners = pts(zf, u0, u1, v0, v1); xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    bx0, by0, bx1, by1 = int(min(xs)) - 3, int(min(ys)) - 6, int(max(xs)) + 4, int(max(ys)) + 4
    w, h = (bx1 - bx0) * S, (by1 - by0) * S; lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tr = lambda P: [((x - bx0) * S, (y - by0) * S) for (x, y) in P]
    if mode == 'granules': col = (120, 94, 60); col2 = (146, 116, 76); col3 = (84, 62, 38)
    else: col = (96, 76, 44); col2 = (140, 118, 76); col3 = (64, 50, 28)
    # fond ombre (profondeur de l'auge) puis monticule
    d.polygon(tr(pts(zrim - 0.08, u0, u1, v0, v1)), fill=col3 + (255,))
    # monticule : capsule allongee suivant u, un peu plus haute au centre
    nseg = 40
    for i in range(nseg):
        t0, t1 = i / nseg, (i + 1) / nseg; uu0 = u0 + (u1 - u0) * t0; uu1 = u0 + (u1 - u0) * t1; hh = zf + 0.06 * (0.6 + 0.4 * math.sin(math.pi * (t0 + t1) / 2)) * niveau + rng.normal(0, 0.008)
        q = [cam.p(uu0, v0 + 0.05, zf), cam.p(uu1, v0 + 0.05, zf), cam.p(uu1, v0 + 0.1, hh), cam.p(uu0, v0 + 0.1, hh), cam.p(uu0, v1 - 0.1, hh), cam.p(uu1, v1 - 0.1, hh), cam.p(uu1, v1 - 0.05, zf), cam.p(uu0, v1 - 0.05, zf)]
        top = [cam.p(uu0, v0 + 0.1, hh), cam.p(uu1, v0 + 0.1, hh), cam.p(uu1, v1 - 0.1, hh), cam.p(uu0, v1 - 0.1, hh)]
        d.polygon(tr(top), fill=(col if (i % 3) else col2) + (255,))
    # grains : petits points clairs/sombres
    ar = np.array(tr(corners)); 
    for _ in range(int(150 if mode == 'granules' else 40)):
        t = rng.random(); s_ = rng.random(); P = cam.p(u0 + (u1 - u0) * t, v0 + 0.08 + (v1 - v0 - 0.16) * s_, zf + 0.05 * niveau)
        x, y = (P[0] - bx0) * S, (P[1] - by0) * S; r = rng.uniform(0.5, 1.1) * S * 0.5; cc = tuple(int(x_) for x_ in (np.array(col2) * rng.uniform(0.8, 1.2)).clip(0, 255)) + (255,); d.ellipse([x - r, y - r, x + r, y + r], fill=cc)
    if mode == 'soupe':
        for _ in range(14): t = rng.random(); P = cam.p(u0 + (u1 - u0) * t, v, zf + 0.04); x, y = (P[0] - bx0) * S, (P[1] - by0) * S; d.ellipse([x - 3 * S * 0.3, y - S * 0.3, x + 3 * S * 0.3, y + S * 0.3], fill=(214, 200, 160, 200))
    # masque : l'ouverture de l'auge uniquement (le rebord avant reste devant)
    mk = Image.new('L', (w, h), 0); ImageDraw.Draw(mk).polygon(tr(pts(zrim, u0, u1, v0, v1)), fill=255)
    la = np.asarray(lay).copy(); la[..., 3] = np.minimum(la[..., 3], np.asarray(mk)); lay = Image.fromarray(la, 'RGBA').resize((bx1 - bx0, by1 - by0), Image.LANCZOS)
    a.alpha_composite(lay, (bx0, by0)); return a


def granules_sol(im, cam, c, rng, n=40):
    """Quelques granules tombes pres de l'auge, cote sol."""
    a = im.convert('RGBA'); d = ImageDraw.Draw(a); uc, v = auge_geom(c); sg = -1 if c['rangee'] == 'arriere' else 1
    for _ in range(n):
        P = cam.p(uc + rng.uniform(-1.7, 1.7), v + sg * (-0.38 - abs(rng.normal(0, 0.25))) , 0)
        r = rng.choice((0.6, 0.8)); d.ellipse([P[0] - r, P[1] - r * 0.6, P[0] + r, P[1] + r * 0.6], fill=(138, 100, 56, 255))
    return a


# ------------------------------------------------------------------ mur arriere : equipements
def detail_mur(im, cam, rng):
    """Armoire de commande (ecran vert + 3 voyants), enrouleur de tuyau haute pression, chemin de cables, boitier de ventilation, extincteur : tout sur le mur arriere (plan v = 0.3)."""
    a = im.convert('RGBA'); S = 4; W, H = a.size
    def plan(u, z): return cam.p(u, 0.3, z)
    def quad(d, tr, u0, u1, z0, z1, col, cb=None):
        P = [plan(u0, z0), plan(u1, z0), plan(u1, z1), plan(u0, z1)]; d.polygon(tr(P), fill=col)
    lay_items = []
    def region(u0, u1, z0, z1, pad=6):
        P = [plan(u0, z0), plan(u1, z0), plan(u1, z1), plan(u0, z1)]; xs = [p[0] for p in P]; ys = [p[1] for p in P]; return int(min(xs)) - pad, int(min(ys)) - pad, int(max(xs)) + pad, int(max(ys)) + pad
    # --- armoire de commande
    u0, u1, z0, z1 = 14.0, 15.2, 0.9, 2.0; bx0, by0, bx1, by1 = region(u0, u1, z0, z1)
    lay = Image.new('RGBA', ((bx1 - bx0) * S, (by1 - by0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tr = lambda P: [((x - bx0) * S, (y - by0) * S) for (x, y) in P]
    pr = 0.18
    def face_u(u, v0_, v1_, zz0, zz1): return [cam.p(u, v0_, zz0), cam.p(u, v1_, zz0), cam.p(u, v1_, zz1), cam.p(u, v0_, zz1)]
    d.polygon(tr(face_u(u1, 0.3, 0.3 + pr, z0, z1)), fill=(118, 124, 130, 255))                                    # cote droit (+u)
    d.polygon(tr([cam.p(u0, 0.3 + pr, z0), cam.p(u1, 0.3 + pr, z0), cam.p(u1, 0.3 + pr, z1), cam.p(u0, 0.3 + pr, z1)]), fill=(164, 170, 176, 255))   # face avant
    d.polygon(tr([cam.p(u0, 0.3, z1), cam.p(u1, 0.3, z1), cam.p(u1, 0.3 + pr, z1), cam.p(u0, 0.3 + pr, z1)]), fill=(190, 196, 202, 255))                   # dessus
    fv = lambda uu, zz: cam.p(uu, 0.3 + pr + 0.005, zz)
    d.polygon(tr([fv(u0 + 0.12, z1 - 0.28), fv(u0 + 0.62, z1 - 0.28), fv(u0 + 0.62, z1 - 0.62), fv(u0 + 0.12, z1 - 0.62)]), fill=(22, 34, 30, 255))              # ecran
    d.line(tr([fv(u0 + 0.16, z1 - 0.52), fv(u0 + 0.28, z1 - 0.4), fv(u0 + 0.38, z1 - 0.5), fv(u0 + 0.46, z1 - 0.34), fv(u0 + 0.58, z1 - 0.44)]), fill=(80, 240, 130, 255), width=int(0.9 * S))
    for i, cc in enumerate(((220, 50, 40), (240, 190, 40), (70, 200, 90))):
        P = fv(u0 + 0.74 + 0.1 * i, z1 - 0.4); x, y = (P[0] - bx0) * S, (P[1] - by0) * S; r = 1.1 * S; d.ellipse([x - r, y - r, x + r, y + r], fill=cc + (255,))
    for i in range(3): d.line(tr([fv(u0 + 0.14, z0 + 0.12 + 0.12 * i), fv(u1 - 0.12, z0 + 0.12 + 0.12 * i)]), fill=(120, 126, 132, 255), width=S // 2)                 # grille de ventilation
    lay = lay.resize((bx1 - bx0, by1 - by0), Image.LANCZOS); a.alpha_composite(lay, (bx0, by0))
    # --- enrouleur de tuyau haute pression (disque + flexible bleu)
    uc, zc, R = 8.0, 1.05, 0.42; bx0, by0, bx1, by1 = region(uc - R - 0.1, uc + R + 0.1, zc - R - 0.1, zc + R + 0.35)
    lay = Image.new('RGBA', ((bx1 - bx0) * S, (by1 - by0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tr = lambda P: [((x - bx0) * S, (y - by0) * S) for (x, y) in P]
    ring = lambda r, z_: [cam.p(uc + r * math.cos(t), 0.3 + 0.12, zc + z_ + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)]
    d.polygon(tr(ring(R, 0)), fill=(70, 76, 84, 255)); d.polygon(tr(ring(R * 0.82, 0)), fill=(36, 92, 160, 255)); d.polygon(tr(ring(R * 0.52, 0)), fill=(30, 74, 132, 255)); d.polygon(tr(ring(R * 0.2, 0)), fill=(150, 156, 162, 255))
    for k in range(4): d.polygon(tr([ (cam.p(uc + r * math.cos(t), 0.42, zc + r * math.sin(t))) for r in (R * 0.7 - k * 0.07,) for t in np.linspace(0, 2 * math.pi, 40)]), outline=(18, 54, 104, 255))
    lay = lay.resize((bx1 - bx0, by1 - by0), Image.LANCZOS); a.alpha_composite(lay, (bx0, by0))
    # flexible pendant du dévidoir jusqu'au sol (boucle)
    d2 = ImageDraw.Draw(a); pts = []
    for t in np.linspace(0, 1, 30): pts.append(cam.p(uc + 0.5 + 0.9 * math.sin(t * 2.2) * 0.4 + t * 0.9, 0.55 + 0.9 * t, max(0.03, zc - 0.35 * t * 3.0 + 0.4 * math.sin(math.pi * t))))
    d2.line(pts, fill=(34, 84, 150, 255), width=2); d2.line([(x, y - 0.8) for (x, y) in pts], fill=(90, 140, 200, 255), width=1)
    # --- chemin de cables sombre le long du mur au-dessus des fenetres et descentes
    d2.line([plan(1.0, 3.05), plan(46.5, 3.05)], fill=(44, 46, 50, 255), width=2); d2.line([plan(1.0, 3.12), plan(46.5, 3.12)], fill=(120, 124, 130, 255), width=1)
    for u in (14.6, 25.5, 36.5): d2.line([plan(u, 3.05), plan(u, 2.05)], fill=(40, 42, 46, 255), width=1)
    # --- extincteur rouge pres de l'armoire
    P0 = plan(16.0, 0.7); P1 = plan(16.0, 1.3); d2.line([P0, P1], fill=(196, 34, 28, 255), width=4); d2.ellipse([P1[0] - 2, P1[1] - 2, P1[0] + 2, P1[1] + 1], fill=(40, 40, 40, 255))
    return a
