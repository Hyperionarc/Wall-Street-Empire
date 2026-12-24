#!/usr/bin/env python3
"""Intérieur du poulailler de pondeuses v6 = v5 + vie réelle (audit F+ : « pas de personnage qui travaille », litière uniforme, calibreuse gris mat identique au sol).
Changements ciblés (tout le reste est identique à v5, diff pixel dans la livraison) :
  1. HUMAINS EN ACTION (8 ouvriers, 8 rôles) : opérateur de la calibreuse (pupitre), emballeuse (mains sur la table, boîte à œufs), MIREUSE (lampe de mirage, œuf à contre-jour), ramasseur d'œufs au tapis transversal
     (plateau de 30 en mains, chariot de plateaux), RACLEUSE de litière (râteau, litière sale devant, propre derrière, brouette), pousseur du chariot de sacs, porteur de cartons aux palettes, opérateur du poste de commande.
  2. LITIÈRE SALE / PROPRE contrastée (bande devant la rangée C) : sale = brun foncé, crottes, plaques mouillées ; propre = copeaux clairs, sillons du râteau.
  3. CALIBREUSE INOX CRÉDIBLE : tôle brossée (stries), dégradé vertical, bandes de reflet, joints, rivets, panneaux d'accès, plinthe sombre ; plaquette « B » -> « D » (déclassés).
  4. Poules en petits groupes autour des 6 mangeoires jaunes du sol.
    /root/imggen/venv/bin/python scenes_poulets_int6.py"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int3 as S3, scenes_poulets_int4 as S4, scenes_poulets_int5 as S5, humains_acteurs as HA
from scenes_poulets_int3 import P, sh, S, FP, KX, KY, KZ
CALIBRES = ['XL', 'L', 'M', 'S', 'XS', 'D']                       # D = déclassés (la lettre B de v5 prêtait à confusion)
BLEU_FR = S4.BLEU_FR
FEEDERS = (7.0, 13.5, 20.5, 27.5, 33.5, 37.8)
U_RACLE = 24.0                                                    # frontière litière propre (à gauche) / sale (à droite)
PACK = (46.9, 10.8, False); COLL = (39.3, 9.2, True)
ROLES = []                                                        # rôles des ouvriers dessinés (écrits dans les métadonnées)


# ------------------------------------------------------------------ texture inox posée sur un parallélogramme
def tex_inox(w, h, base, seed, g0=1.10, g1=0.80, stries=0.045, bandes=(), ondes=0.035, bord=True):
    """Tôle inox brossée : dégradé vertical g0 -> g1, stries horizontales (sens du brossage), bruit fin, bandes de reflet (position 0-1, largeur, intensité), léger ondulé, chant clair en haut."""
    rng = np.random.default_rng(seed); w = max(4, int(w)); h = max(4, int(h)); y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    f = g0 + (g1 - g0) * y + 0 * x
    ligne = rng.normal(0, 1, (h, 1)); k = np.ones(3) / 3; ligne = np.convolve(ligne[:, 0], k, mode='same')[:, None]; f = f + stries * ligne
    fin = rng.normal(0, 1, (h, w)); fin = (fin + np.roll(fin, 1, 1) + np.roll(fin, 2, 1) + np.roll(fin, 3, 1)) / 4.0; f = f + 0.018 * fin
    f = f + ondes * np.sin(2 * math.pi * (x * 1.6 + rng.uniform(0, 1))) * (0.4 + 0.6 * y)
    for (pos, larg, inten) in bandes: f = f + inten * np.exp(-((y - pos) / larg) ** 2)
    if bord:
        f[:max(1, h // 28), :] += 0.10; f[-max(1, h // 30):, :] -= 0.12
    a = np.clip(np.array(base, np.float32)[None, None, :] * f[..., None], 0, 255)
    blanc = np.clip(np.array([255, 255, 255], np.float32)[None, None, :] * 0 + a, 0, 255)
    out = np.dstack([blanc, np.full((h, w), 255, np.float32)]); return Image.fromarray(out.astype(np.uint8), 'RGBA')


def pose_texture(sc, tex, O, e1, e2):
    """Colle `tex` (w x h) sur le parallélogramme O + a*e1 + b*e2 (a, b dans [0, 1]) de l'image de la scène."""
    xs = [O[0], O[0] + e1[0], O[0] + e2[0], O[0] + e1[0] + e2[0]]; ys = [O[1], O[1] + e1[1], O[1] + e2[1], O[1] + e1[1] + e2[1]]
    bx, by = int(math.floor(min(xs))), int(math.floor(min(ys))); ow, oh = int(math.ceil(max(xs))) - bx + 1, int(math.ceil(max(ys))) - by + 1
    M = np.array([[e1[0], e2[0]], [e1[1], e2[1]]], float); Mi = np.linalg.inv(M); w, h = tex.size
    c0 = w * (Mi[0, 0] * (bx - O[0]) + Mi[0, 1] * (by - O[1])); c1 = w * Mi[0, 0]; c2 = w * Mi[0, 1]; c3 = h * (Mi[1, 0] * (bx - O[0]) + Mi[1, 1] * (by - O[1])); c4 = h * Mi[1, 0]; c5 = h * Mi[1, 1]
    o = tex.transform((ow, oh), Image.AFFINE, (c1, c2, c0, c4, c5, c3), resample=Image.BILINEAR)
    sc.im.alpha_composite(o, (bx, by))


def face_fv(sc, v, u0, u1, z0, z1, base, seed, **kw):
    O = P(u0, v, z1); e1 = (P(u1, v, z1)[0] - O[0], P(u1, v, z1)[1] - O[1]); e2 = (P(u0, v, z0)[0] - O[0], P(u0, v, z0)[1] - O[1])
    pose_texture(sc, tex_inox(math.hypot(*e1), math.hypot(*e2), base, seed, **kw), O, e1, e2)


def face_fu(sc, u, v0, v1, z0, z1, base, seed, **kw):
    O = P(u, v0, z1); e1 = (P(u, v1, z1)[0] - O[0], P(u, v1, z1)[1] - O[1]); e2 = (P(u, v0, z0)[0] - O[0], P(u, v0, z0)[1] - O[1])
    pose_texture(sc, tex_inox(math.hypot(*e1), math.hypot(*e2), base, seed, **kw), O, e1, e2)


def face_top(sc, z, u0, u1, v0, v1, base, seed, **kw):
    O = P(u0, v0, z); e1 = (P(u1, v0, z)[0] - O[0], P(u1, v0, z)[1] - O[1]); e2 = (P(u0, v1, z)[0] - O[0], P(u0, v1, z)[1] - O[1])
    pose_texture(sc, tex_inox(math.hypot(*e1), math.hypot(*e2), base, seed, **kw), O, e1, e2)


def contour(sc, pts, col, w=1):
    sc.d.line(pts + [pts[0]], fill=col, width=w)


# ------------------------------------------------------------------ calibreuse inox
def calibreuse6(sc):
    def f():
        d = sc.d; INX = (206, 212, 218); OL = (86, 92, 100); u0, u1, v0, v1, z1 = 41.0, 47.5, 10.0, 11.7, 1.2
        face_top(sc, z1, u0, u1, v0, v1, INX, 11, g0=1.12, g1=0.96, bandes=((0.35, 0.06, 0.10),), ondes=0.02)
        contour(sc, [P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)], OL)
        face_fv(sc, v1, u0, u1, 0.12, z1, INX, 12, g0=1.08, g1=0.76, bandes=((0.18, 0.05, 0.16), (0.52, 0.035, 0.22), (0.74, 0.08, -0.10)), stries=0.05)
        face_fv(sc, v1, u0, u1, 0.0, 0.12, (96, 102, 110), 13, g0=1.0, g1=0.7, stries=0.02, ondes=0.0)                       # plinthe sombre (pieds, joint de sol)
        face_fu(sc, u1, v0, v1, 0.0, z1, INX, 14, g0=0.82, g1=0.58, bandes=((0.30, 0.07, 0.07),), stries=0.04)
        contour(sc, [P(u0, v1, 0.0), P(u1, v1, 0.0), P(u1, v1, z1), P(u0, v1, z1)], OL, 1); contour(sc, [P(u1, v0, 0.0), P(u1, v1, 0.0), P(u1, v1, z1), P(u1, v0, z1)], OL, 1)
        for uu in np.arange(41.9, 47.4, 0.9):                                                                                   # joints verticaux : ombre + chant clair (panneaux d'accès vissés)
            d.line([P(uu, v1, 0.13), P(uu, v1, z1 - 0.02)], fill=(92, 98, 106), width=S); d.line([P(uu + 0.03, v1, 0.13), P(uu + 0.03, v1, z1 - 0.02)], fill=(244, 247, 250), width=1)
            for zz in (0.2, 0.55, 0.9, 1.12): x, y = P(uu + 0.015, v1, zz); d.ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(238, 241, 245), outline=(110, 116, 124))   # rivets
        for uu in (41.45, 47.0):                                                                                                # poignées de panneaux (barres chromées)
            d.line([P(uu, v1, 0.45), P(uu, v1, 0.75)], fill=(60, 66, 74), width=2 * S); d.line([P(uu + 0.025, v1, 0.45), P(uu + 0.025, v1, 0.75)], fill=(250, 252, 255), width=1)
        for k in range(6):                                                                                                      # 6 voies : couvercles bombés inox (reflet diagonal), chant clair
            a = 41.9 + k * 0.95; seed = 20 + k; zz0, zz1 = 1.2, 1.42
            face_fu(sc, a + 0.8, 10.2, 11.5, zz0, zz1, INX, seed, g0=0.78, g1=0.60, stries=0.03)
            face_fv(sc, 11.5, a, a + 0.8, zz0, zz1, INX, seed + 40, g0=1.05, g1=0.78, bandes=((0.3, 0.12, 0.14),), stries=0.03)
            face_top(sc, zz1, a, a + 0.8, 10.2, 11.5, INX, seed + 80, g0=1.15, g1=0.92, bandes=((0.5, 0.05, 0.20 if k % 2 == 0 else 0.12),), ondes=0.03)
            contour(sc, [P(a, 10.2, zz1), P(a + 0.8, 10.2, zz1), P(a + 0.8, 11.5, zz1), P(a, 11.5, zz1)], OL)
            d.line([P(a, 11.5, zz0), P(a, 11.5, zz1)], fill=OL, width=1); d.line([P(a + 0.8, 11.5, zz0), P(a + 0.8, 11.5, zz1)], fill=OL, width=1)
            d.line([P(a + 0.15, 11.38, zz1 + 0.005), P(a + 0.65, 11.38, zz1 + 0.005)], fill=(70, 76, 84), width=S); d.line([P(a + 0.15, 11.35, zz1 + 0.01), P(a + 0.65, 11.35, zz1 + 0.01)], fill=(252, 253, 255), width=1)   # poignée du capot
        face_top(sc, 1.6, 41.0, 41.9, 10.3, 11.3, (190, 196, 204), 31, g0=1.12, g1=0.98, bandes=((0.4, 0.07, 0.14),))                # trémie d'entrée
        face_fv(sc, 11.3, 41.0, 41.9, 1.2, 1.6, (190, 196, 204), 32, g0=1.0, g1=0.74, bandes=((0.4, 0.1, 0.12),))
        face_fu(sc, 41.9, 10.3, 11.3, 1.2, 1.6, (190, 196, 204), 33, g0=0.8, g1=0.6)
        contour(sc, [P(41.0, 10.3, 1.6), P(41.9, 10.3, 1.6), P(41.9, 11.3, 1.6), P(41.0, 11.3, 1.6)], OL)
        sc.fv(11.7, 44.0, 45.4, 0.35, 0.9, (30, 40, 52), (214, 220, 226)); sc.fv(11.7, 44.1, 45.3, 0.45, 0.8, (96, 150, 182))                      # écran
        x, y = P(44.2, 11.7, 0.7); d.line([(x, y), (x + 40 * S / 2, y - 20 * S / 2)], fill=(210, 236, 250), width=1)
        for k in range(6):                                                                                                      # plaquettes de calibre
            a = 41.9 + k * 0.95; sc.fv(11.7, a + 0.25, a + 0.55, 0.99, 1.15, BLEU_FR, (230, 236, 242)); sc.texte_fv(CALIBRES[k], a + 0.27, a + 0.53, 1.0, 1.14, 11.7, (246, 248, 250), taille=0.78)
    return f


# ------------------------------------------------------------------ litière sale / propre
def litiere_contraste(sc):
    """Deux couches douces sur la bande de litière devant la rangée C (v 10,9 - 12,5) : propre à gauche de la raclette (u < U_RACLE), sale à droite."""
    def region(u0, u1, v0=10.9, v1=12.48):
        pts = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; bx, by = int(min(xs)) - 30, int(min(ys)) - 30; ow, oh = int(max(xs)) - bx + 30, int(max(ys)) - by + 30
        m = Image.new('L', (ow, oh), 0); ImageDraw.Draw(m).polygon([(x - bx, y - by) for x, y in pts], fill=255); return pts, m, bx, by, ow, oh
    def f():
        rng = np.random.default_rng(606); base_a = np.asarray(sc.im.getchannel('A'))
        for sale, (u0, u1) in ((False, (0.9, U_RACLE - 0.2)), (True, (U_RACLE + 0.35, 39.6))):
            pts, m, bx, by, ow, oh = region(u0, u1); m = m.filter(ImageFilter.GaussianBlur(5 * S)); ma = np.asarray(m).astype(np.float32) / 255.0
            ma = ma * (base_a[by:by + oh, bx:bx + ow] > 250)
            bl = rng.normal(0, 1, (oh // 24 + 2, ow // 24 + 2)); bl = np.asarray(Image.fromarray(((bl - bl.min()) / (np.ptp(bl) + 1e-6) * 255).astype(np.uint8)).resize((ow, oh), Image.BICUBIC)).astype(np.float32) / 255.0
            if sale: col = np.array((70, 52, 34), np.float32); al = ma * (0.50 + 0.38 * bl)
            else: col = np.array((234, 212, 156), np.float32); al = ma * (0.34 + 0.26 * bl)
            lay = np.dstack([np.broadcast_to(col, (oh, ow, 3)), (al * 255)]).astype(np.uint8); sc.im.alpha_composite(Image.fromarray(lay, 'RGBA'), (bx, by))
        d = ImageDraw.Draw(sc.im); r2 = random.Random(607)
        def sur(u0, u1, v0=11.05, v1=12.4): return P(r2.uniform(u0, u1), r2.uniform(v0, v1))
        for _ in range(520):                                                                                                    # SALE : crottes, croûtes, brins collés
            x, y = sur(U_RACLE + 0.5, 39.5); r = r2.uniform(1.3, 3.0) * S / 2; c = r2.choice(((44, 34, 24), (58, 44, 30), (36, 30, 24), (86, 70, 46))); d.ellipse([x - r * 1.3, y - r * 0.7, x + r * 1.3, y + r * 0.7], fill=c)
        for _ in range(7):                                                                                                      # plaques mouillées (brillance sombre)
            x, y = sur(U_RACLE + 0.8, 39.0, 11.3, 12.2); a = r2.uniform(9, 20) * S; ov = Image.new('RGBA', (int(a * 3) + 6, int(a * 1.5) + 6), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.ellipse([3, 3, ov.width - 4, ov.height - 4], fill=(34, 28, 20, 120)); od.ellipse([a * 0.9, a * 0.25, a * 1.8, a * 0.55], fill=(150, 140, 120, 60)); ov = ov.filter(ImageFilter.GaussianBlur(1.5 * S))
            sc.im.alpha_composite(ov, (int(x - ov.width / 2), int(y - ov.height / 2)))
        d = ImageDraw.Draw(sc.im)
        for _ in range(240):                                                                                                    # SALE : paille tassée sombre
            x, y = sur(U_RACLE + 0.5, 39.5); ln = r2.uniform(0.15, 0.4) * KX * S; a = r2.uniform(-0.4, 0.4); d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a) * 0.5)], fill=(88 + r2.randint(-14, 8), 68 + r2.randint(-12, 6), 42), width=S // 2 + 1)
        for _ in range(900):                                                                                                    # PROPRE : copeaux frais clairs
            x, y = sur(1.0, U_RACLE - 0.4); ln = r2.uniform(0.12, 0.36) * KX * S; a = r2.uniform(-0.5, 0.5); d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a) * 0.5)], fill=r2.choice(((246, 232, 184), (238, 218, 160), (250, 240, 200), (224, 200, 142))), width=S // 2 + 1)
        for vv in np.arange(11.18, 12.42, 0.085):                                                                               # sillons du râteau (parallèles, sens u)
            ph = r2.uniform(0, 6); pts = [P(u, vv + 0.012 * math.sin(u * 2.4 + ph)) for u in np.arange(1.2, U_RACLE - 0.5, 0.4)]
            d.line(pts, fill=(182, 156, 100), width=1); d.line([(x, y - 1) for x, y in pts], fill=(250, 238, 196), width=1)
        for _ in range(16):                                                                                                     # andain de litière sale poussé devant le râteau
            x, y = P(U_RACLE + 0.55 + r2.uniform(0, 0.8), 11.55 + r2.uniform(0, 0.9)); rr = r2.uniform(3, 6.5) * S / 2; d.ellipse([x - rr * 1.5, y - rr * 0.7, x + rr * 1.5, y + rr * 0.7], fill=r2.choice(((60, 46, 30), (74, 58, 38), (48, 38, 26))))
    return f


def brouette(sc, u, v):
    """Brouette de litière sale (bac gris, tas brun foncé, roue, bras)."""
    def f():
        d = sc.d; BAC = (96, 104, 112)
        d.line([P(u - 0.55, v - 0.16, 0.32), P(u - 1.15, v - 0.2, 0.42)], fill=(140, 100, 60), width=3 * S); d.line([P(u - 0.55, v + 0.16, 0.32), P(u - 1.15, v + 0.2, 0.42)], fill=(140, 100, 60), width=3 * S)
        sc.box(u - 0.5, u + 0.45, v - 0.3, v + 0.3, 0.30, 0.62, BAC, toit=sh(BAC, 0.7))
        x, y = P(u - 0.02, v, 0.62); a = 0.45 * KX * S * 1.3; b = a * 0.52
        for _ in range(60):
            rr = random.Random(int(u * 100)); px = x + rr.uniform(-0.8, 0.8) * a; py = y + rr.uniform(-0.55, 0.15) * a * 0.55; r = 2.4 * S; d.ellipse([px - r * 1.4, py - r, px + r * 1.4, py + r], fill=sh((64, 50, 34), rr.uniform(0.8, 1.3)))
        d.ellipse([x - a * 0.85, y - b * 0.95 - 4 * S, x + a * 0.85, y + b * 0.25 - 4 * S], fill=(62, 48, 32))
        wx, wy = P(u + 0.62, v, 0.14); r = 0.14 * KZ * S; d.ellipse([wx - r, wy - r, wx + r, wy + r], fill=(30, 32, 36), outline=(10, 10, 12)); d.ellipse([wx - r * 0.4, wy - r * 0.4, wx + r * 0.4, wy + r * 0.4], fill=(150, 156, 162))
        d.line([P(u + 0.45, v - 0.15, 0.3), P(u + 0.62, v - 0.1, 0.14)], fill=(70, 74, 80), width=2 * S)
        for du, dv in ((-0.45, -0.25), (-0.45, 0.25)): d.line([P(u + du, v + dv, 0.3), P(u + du, v + dv, 0.0)], fill=(70, 74, 80), width=2 * S)
    return f


# ------------------------------------------------------------------ accessoires dessinés dans les mains
def _dir(sc, mir, m):
    kx = KX * S
    return ((-kx * m, kx * m / 2) if mir else (kx * m, kx * m / 2))          # non retourné : outil vers +u (bas droite) ; retourné : vers +v (bas gauche)


def acc_rateau(sc):
    def f(d, x, y, ech, mir):
        sg = -1 if mir else 1; gx, gy = x + sg * 18 * ech, y - 79 * ech; dx, dy = _dir(sc, mir, 1.15); hx, hy = x + dx, y + dy + 4; px, py = _dir(sc, not mir, 0.27)
        pile = _dir(sc, mir, 1.55)
        for k in range(7):
            ox, oy = x + pile[0] + (k - 3) * 6, y + pile[1] + 2 + (k % 3)
            d.ellipse([ox - 8, oy - 4, ox + 8, oy + 3], fill=(60, 46, 30, 255))
        d.line([(gx, gy), (hx, hy)], fill=(150, 108, 64, 255), width=3 * S // 2 + 1); d.line([(gx + 2, gy), (hx + 2, hy)], fill=(206, 164, 112, 255), width=1)
        a, b = (hx - px, hy - py), (hx + px, hy + py); d.line([a, b], fill=(84, 90, 98, 255), width=3 * S // 2); d.line([(a[0], a[1] - 2), (b[0], b[1] - 2)], fill=(200, 206, 212, 255), width=1)
        for k in range(9):
            t = k / 8.0; tx, ty = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; d.line([(tx, ty), (tx + dx * 0.05, ty + 5)], fill=(60, 66, 72, 255), width=1)
    return f


def plateau(d, cx, cy, sc, mir, lg=0.30, eggs=True, col=(214, 200, 170), brun=0.45, seed=3):
    """Plateau d'alvéoles posé à plat (parallélogramme isométrique) avec ses œufs."""
    kx = KX * S; ux, uy = kx * lg, kx * lg / 2; vx, vy = -kx * lg * 0.7, kx * lg * 0.7 / 2
    poly = [(cx - ux / 2 - vx / 2, cy - uy / 2 - vy / 2), (cx + ux / 2 - vx / 2, cy + uy / 2 - vy / 2), (cx + ux / 2 + vx / 2, cy + uy / 2 + vy / 2), (cx - ux / 2 + vx / 2, cy - uy / 2 + vy / 2)]
    d.polygon(poly, fill=col + (255,), outline=sh(col, 0.6) + (255,))
    if eggs:
        rr = random.Random(seed)
        for i in range(6):
            for j in range(5):
                a = (i + 0.5) / 6 - 0.5; b = (j + 0.5) / 5 - 0.5; x = cx + a * ux + b * vx; y = cy + a * uy + b * vy - 1; r = 1.9 * S / 2 + 0.6; c = (206, 150, 100) if rr.random() < brun else (250, 247, 238)
                d.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=c + (255,), outline=sh(c, 0.7) + (255,))


def acc_plateau_mains(sc, lg=0.30, brun=0.45):
    def f(d, x, y, ech, mir):
        sg = -1 if mir else 1; plateau(d, x + sg * 16 * ech, y - 74 * ech + 3, sc, mir, lg, True, brun=brun)
    return f


def acc_cle(sc):
    def f(d, x, y, ech, mir):
        sg = -1 if mir else 1; gx, gy = x + sg * 26 * ech, y - 80 * ech; dx, dy = _dir(sc, mir, 0.22)
        d.line([(gx, gy), (gx + dx * 0.5, gy + dy * 0.5 + 6)], fill=(200, 40, 34, 255), width=S + 1); d.line([(gx + dx * 0.5, gy + dy * 0.5 + 6), (gx + dx * 0.8, gy + dy * 0.8 + 8)], fill=(176, 182, 190, 255), width=S + 1)
        d.ellipse([gx + dx * 0.8 - 3, gy + dy * 0.8 + 5, gx + dx * 0.8 + 3, gy + dy * 0.8 + 11], outline=(120, 126, 134, 255), width=2)
    return f


def acc_oeuf_mire(sc):
    def f(d, x, y, ech, mir):
        sg = -1 if mir else 1; ex, ey = x + sg * 28 * ech, y - 90 * ech; r = 3.6 * S / 2 + 1
        ov = Image.new('RGBA', (int(r * 9), int(r * 9)), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.ellipse([r, r, r * 8, r * 8], fill=(255, 216, 140, 110)); ov = ov.filter(ImageFilter.GaussianBlur(r * 1.1))
        sc.im.alpha_composite(ov, (int(ex - ov.width / 2), int(ey - ov.height / 2 + r)))
        d.ellipse([ex - r * 0.82, ey - r * 1.08, ex + r * 0.82, ey + r * 1.08], fill=(255, 226, 168, 255), outline=(190, 120, 60, 255)); d.ellipse([ex - r * 0.3, ey - r * 0.2, ex + r * 0.3, ey + r * 0.5], fill=(232, 150, 60, 255))
    return f


# ------------------------------------------------------------------ mobilier : table de mirage, chariot de plateaux
def table_mirage(sc, u, v):
    """Poste de MIRAGE : table inox, lampe de mirage (dessus lumineux, œufs vus par transparence), plateau d'œufs contrôlés, bac rouge des œufs écartés."""
    def f():
        d = sc.d; INX = (196, 202, 208)
        for du, dv in ((0.05, 0.05), (1.75, 0.05), (0.05, 0.7), (1.75, 0.7)): sc.box(u + du, u + du + 0.07, v + dv, v + dv + 0.07, 0.0, 0.84, (150, 156, 164), toit=(176, 182, 190))
        sc.box(u, u + 1.85, v, v + 0.82, 0.84, 0.9, INX, toit=(222, 228, 234))
        lu, lv = u + 1.15, v + 0.2; sc.box(lu, lu + 0.62, lv, lv + 0.42, 0.9, 1.02, (60, 64, 70), toit=(255, 246, 206))                 # caisson de lampe : dessus très clair
        x, y = P(lu + 0.31, lv + 0.21, 1.03); a = 0.31 * KX * S; ov = Image.new('RGBA', (int(a * 5), int(a * 3)), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); od.ellipse([a * 0.4, a * 0.3, a * 4.6, a * 2.7], fill=(255, 226, 150, 120)); ov = ov.filter(ImageFilter.GaussianBlur(a * 0.55)); sc.im.alpha_composite(ov, (int(x - ov.width / 2), int(y - ov.height / 2)))
        d = sc.d
        for i in range(4):
            for j in range(3):
                ex, ey = P(lu + 0.11 + i * 0.13, lv + 0.09 + j * 0.12, 1.025); r = 2.2 * S / 2 + 0.7; d.ellipse([ex - r, ey - r * 0.85, ex + r, ey + r * 0.85], fill=(255, 196, 108), outline=(212, 130, 54)); d.ellipse([ex - r * 0.35, ey - r * 0.3, ex + r * 0.35, ey + r * 0.35], fill=(236, 120, 40))   # œufs à contre-jour : jaune orangé translucide, jaune d'œuf sombre
        x, y = P(u + 0.55, v + 0.3, 0.9); plateau(d, x + 2 * S, y, sc, False, 0.42, True, (222, 208, 178), 0.5, seed=9)
        x, y = P(u + 0.75, v + 0.6, 0.9); plateau(d, x + 2 * S, y, sc, False, 0.34, True, (222, 208, 178), 0.5, seed=10)
        sc.box(u + 0.1, u + 0.4, v + 0.45, v + 0.75, 0.9, 1.12, (176, 44, 38), toit=(206, 70, 60))                                      # bac rouge : œufs écartés (fêlés)
        ex, ey = P(u + 0.25, v + 0.6, 1.13); d.ellipse([ex - 4, ey - 3, ex + 4, ey + 3], fill=(40, 24, 20))
    return f


def chariot_plateaux(sc, u, v):
    """Chariot à 3 étages chargé de plateaux d'œufs (cadre inox, roulettes)."""
    def f():
        d = sc.d
        for du, dv in ((0.0, 0.0), (0.62, 0.0), (0.0, 0.52), (0.62, 0.52)): sc.box(u + du, u + du + 0.05, v + dv, v + dv + 0.05, 0.08, 1.22, (170, 176, 184), toit=(214, 220, 226)); x, y = P(u + du + 0.025, v + dv + 0.025, 0.04); d.ellipse([x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S], fill=(30, 32, 36))
        rr = random.Random(int(u * 10 + v))
        for k, zz in enumerate((0.2, 0.64, 1.08)):
            sc.box(u, u + 0.67, v, v + 0.57, zz, zz + 0.03, (176, 182, 190), toit=(212, 218, 224))
            for i in range(2):
                for j in range(2):
                    x, y = P(u + 0.18 + i * 0.3, v + 0.15 + j * 0.27, zz + 0.045); plateau(d, x, y, sc, False, 0.26, True, (222, 208, 178), 0.4, seed=rr.randint(0, 99))
    return f


# ------------------------------------------------------------------ acteurs
def acteur(sc, u, v, nom, pose, role, action, mir=False, retouche=None, sans_conso=False, acc=None, nom_item=None):
    def fn():
        info = HA.pose_humain(sc.im, sc.cam, u, v, nom, pose, 1.75, 0.0, mir, retouche, sans_conso, acc, 0.9); x0, y0, w, h = info['bbox']
        ech = 1.75 * sc.cam.kz / HA.HAUT_PX; sp, (ax, ay) = HA.sprite(nom, pose, ech, mir, retouche, sans_conso); al = np.asarray(sp.getchannel('A')); ys, xs = np.nonzero(al >= 128)
        rgb = np.asarray(sp.convert('RGB')); apres = np.asarray(sc.im.crop((x0, y0, x0 + sp.width, y0 + sp.height)).convert('RGB')).astype(int)
        sc.suivi.append(dict(type='humain', idx=len(sc.humains), x0=x0, y0=y0, rgb=rgb, al=(al >= 250) & (np.abs(apres - rgb.astype(int)).max(axis=2) <= 2)))      # pixels du sprite que l'outil dessiné dans la main ne recouvre pas
        sc.humains.append(dict(u=round(u, 2), v=round(v, 2), nom=nom, pose=pose, haut_px=round((ay - ys.min()) / S, 1), bbox=[x0 // S, y0 // S, w // S, h // S], sac=False, role=role, action=action, retouche=bool(retouche), outil=bool(acc)))
        ROLES.append(dict(role=role, action=action, sprite=nom, u=u, v=v))
    sc.ajoute((u - 0.25, u + 0.25, v - 0.25, v + 0.25, 0, 1.8), fn, nom_item or f'ouvrier {role}')


def poules_mangeoires(sc, rnd_seed=606):
    """Petits groupes de poules (becquetage) autour des 6 mangeoires jaunes du sol ; positions distinctes de celles de v5."""
    rr = random.Random(rnd_seed); deja = []
    for it in sc.items:
        if it['nom'] == 'poule au sol': deja.append((0.5 * (it['b'][0] + it['b'][1]), 0.5 * (it['b'][2] + it['b'][3])))
    libres = lambda u, v: all(abs(P(u, v)[0] - P(a, b)[0]) > 0.55 * KX * S or abs(P(u, v)[1] - P(a, b)[1]) > 0.33 * KX * S for a, b in deja)
    hors = lambda u, v: (U_RACLE - 0.9 < u < U_RACLE + 1.0 and v > 11.7) or (U_RACLE + 1.6 < u < U_RACLE + 2.9 and v > 12.7) or (u < 7 and v > 12.4) or (14.6 < u < 19.3 and v > 12.4)
    n = 0
    for uf in FEEDERS:
        k = 0; essais = 0; cible = rr.choice((3, 4, 4, 5))
        while k < cible and essais < 200:
            essais += 1; a = rr.uniform(0, 2 * math.pi); r = rr.uniform(0.45, 0.95); u = uf + r * math.cos(a) * 1.2; v = 12.0 + r * math.sin(a) * 0.55
            if not (11.55 < v < 12.45) or not (1.0 < u < 39.4) or hors(u, v) or not libres(u, v): continue
            deja.append((u, v)); esp = 'blanche' if rr.random() < 0.5 else 'brune'; pose = rr.choice((2, 2, 2, 3, 1)); mir = (u > uf) if rr.random() < 0.7 else (rr.random() < 0.5)
            sc.ajoute((u - 0.2, u + 0.2, v - 0.15, v + 0.15, 0, 0.4), (lambda u=u, v=v, esp=esp, pose=pose, mir=mir: sc.poule(u, v, 0.0, esp, pose, mir)), 'poule au sol'); k += 1; n += 1
    sc.n_poules_mangeoires = n


def construire(graine=21, ignore=None):
    ROLES.clear(); sc = S5.construire(graine, ignore)
    gardes = []
    for it in sc.items:
        b = it['b']; cu, cv = 0.5 * (b[0] + b[1]), 0.5 * (b[2] + b[3])
        if it['nom'].startswith('ouvrier') and ((abs(cu - 49.7) < 0.1 and abs(cv - 12.8) < 0.1) or (abs(cu - 24.0) < 0.1 and abs(cv - 13.1) < 0.1) or (abs(cu - 14.4) < 0.1 and abs(cv - 6.7) < 0.1) or (abs(cu - 49.7) < 0.1 and abs(cv - 8.7) < 0.1)): continue
        if it['nom'] == 'calibreuse': it['fn'] = calibreuse6(sc)
        gardes.append(it)
    sc.items = gardes
    sc.ajoute((0.9, 39.6, 10.9, 12.48, -0.03, -0.001), litiere_contraste(sc), 'litière sale / propre')
    sc.ajoute((U_RACLE + 2.0, U_RACLE + 3.0, 12.95, 13.65, 0, 0.7), brouette(sc, U_RACLE + 2.5, 13.3), 'brouette de litière sale')
    acteur(sc, U_RACLE, 11.95, 'h1', 'machine', 'raclage de la litière', 'racle la litière sale avec un râteau (propre derrière lui)', False, None, True, acc_rateau(sc))
    acteur(sc, PACK[0], PACK[1], 'f1', 'machine', 'emballage', "dispose les boîtes d'œufs sur la table d'emballage", PACK[2], None, True, acc_plateau_mains(sc, 0.26, 0.55))
    sc.ajoute((41.9, 43.8, 7.0, 7.9, 0, 1.15), table_mirage(sc, 41.9, 7.05), 'table de mirage')
    acteur(sc, 44.05, 7.45, 'f2', 'machine', 'mirage des œufs', "présente un œuf à contre-jour devant la lampe de mirage", True, None, True, acc_oeuf_mire(sc))
    sc.ajoute((37.08, 37.78, 8.1, 8.7, 0, 1.25), chariot_plateaux(sc, 37.08, 8.1), 'chariot de plateaux')
    acteur(sc, COLL[0], COLL[1], 'gilet_bleu', 'machine', 'ramassage des œufs', "prend les œufs sur le tapis transversal : un plateau de 30 dans les mains, chariot de plateaux à côté", COLL[2], None, True, acc_plateau_mains(sc, 0.3, 0.45))
    acteur(sc, 9.8, 13.15, 'gilet_orange', 'machine', 'poste de commande', 'règle la ventilation / la distribution au pupitre de commande', True, None, False, None)
    acteur(sc, 14.45, 6.75, 'h2', 'machine', 'maintenance du module B1', "serre un raccord avec une clé (échelle et caisse à outils à côté)", False, None, True, acc_cle(sc))
    sc.ajoute((31.0 - 0.3, 31.0 + 0.3, 13.15 - 0.3, 13.15 + 0.3, 0, 1.8), (lambda: sc.humain(31.0, 13.15, 'f3', 'porte_carton', True, True)), 'ouvrier porte_carton')                  # porteuse de sac jaune vers les mangeoires (déplacée de u = 24 à u = 31)
    poules_mangeoires(sc)
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items(); return sc


def finaliser(sc, sortie, nom='ferme_poulets_int_v6'):
    return S3.finaliser(sc, sortie, nom)


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int6'); sc = rendre(); S3.visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = rendre(ignore=cachees); fin, meta = finaliser(sc, out); print('poules retirées :', len(cachees), 'œufs', meta['oeufs'], 'ouvriers', len(meta['humains']))
