#!/usr/bin/env python3
"""Intérieur du poulailler de pondeuses v2 (coupe iso, fond transparent) : rendu 100 % procédural (polygones + sprites isolés de poules et d'ouvriers), SANS FLUX.
Même bâtiment que l'extérieur v4 (52 m x 14 m, égout 4,0 m, faîte 6,4 m), même géométrie iso (pente 1/2, rapport vertical 1,225), à l'ÉCHELLE RÉELLE : poule 0,45 m (queue comprise), ouvrier 1,75 m.
Image 2560 x 1600 (37,6 px par mètre ; l'extérieur est à 8 px par mètre : une poule y ferait 3,6 px, illisible -> l'intérieur est plus grand, pas plus 'zoomé').
Axes : u vers le bas-droite (long du bâtiment), v vers le bas-gauche (largeur), z vers le haut. Murs gardés : fond (v = 0) et pignon gauche (u = 0) ; mur avant (v = 14) et pignon droit (u = 52) retirés (coupe), pas de toit.
Ordre de dessin : tri topologique des objets par axes séparateurs (u, v ou z) = ordre exact de l'iso pour des boîtes alignées.
    /root/imggen/venv/bin/python scenes_poulets_int2.py   ->  travail/v2/cand/poulets_int2/ferme_poulets_int_v2.png (+ meta json)"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import poules_lib as PL, fermes_post as FP
RACINE = PL.RACINE; HD = os.path.join(RACINE, 'assets', 'factory_hd')
S = 2; W, H = 2560, 1600; KX = 37.6; KY = KX / 2; KZ = KX * 1.225; OX = 40 + 14 * KX; OY = 290
L, WB, EG, FA = 52.0, 14.0, 4.0, 6.4
JAUNE = (238, 192, 36); JAUNE_CLAIR = (250, 218, 74); BLEU_AB = (60, 120, 200)
Z1, Z2, Z3 = 0.45, 1.05, 1.65                                   # dessus des 3 étages
BELT = (226, 205, 150)


def P(u, v, z=0.0):
    return ((OX + (u - v) * KX) * S, (OY + (u + v) * KY - z * KZ) * S)


def sh(c, f):
    return tuple(int(max(0, min(255, round(x * f)))) for x in c[:3]) + ((c[3],) if len(c) > 3 else ())


class Scene:
    def __init__(self, graine=21):
        self.im = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.rnd = random.Random(graine); self.nrng = np.random.default_rng(graine)
        self.items = []; self.hens = []; self.humains = []; self.lib = {}; self.hum_lib = {}; self.eggs = 0; self.feeders = []; self.drinkers = []; self.belts = []; self.suivi = []; self.ignore = set()

    # ---------- primitives ----------
    def poly(self, pts, col, ol=None, w=1):
        self.d.polygon(pts, fill=col)
        if ol: self.d.line(pts + [pts[0]], fill=ol, width=w)

    def fv(self, v, u0, u1, z0, z1, col, ol=None):                 # face tournée vers +v (gauche-bas)
        self.poly([P(u0, v, z0), P(u1, v, z0), P(u1, v, z1), P(u0, v, z1)], col, ol)

    def fu(self, u, v0, v1, z0, z1, col, ol=None):                 # face tournée vers +u (droite-bas)
        self.poly([P(u, v0, z0), P(u, v1, z0), P(u, v1, z1), P(u, v0, z1)], col, ol)

    def top(self, z, u0, u1, v0, v1, col, ol=None):
        self.poly([P(u0, v0, z), P(u1, v0, z), P(u1, v1, z), P(u0, v1, z)], col, ol)

    def box(self, u0, u1, v0, v1, z0, z1, col, toit=None, ol=True, tex=None):
        """Boîte pleine : dessus clair, face +v 0,86, face +u 0,66. tex = fonction(faces) pour les détails."""
        o = sh(col, 0.5) if ol else None
        self.fv(v1, u0, u1, z0, z1, sh(col, 0.86), o); self.fu(u1, v0, v1, z0, z1, sh(col, 0.66), o); self.top(z1, u0, u1, v0, v1, toit or sh(col, 1.08), o)

    def cyl(self, u, v, z0, z1, r, col, toit=None):
        """Cylindre vertical (dégradé latéral, dessus en ellipse)."""
        cx0, cy0 = P(u, v, z0); cx1, cy1 = P(u, v, z1); a = r * KX * math.sqrt(2) * S; b = a / 2
        for X in range(int(cx0 - a), int(cx0 + a) + 1):
            nx = (X - cx0) / a; f = 0.66 + 0.34 * (1 - (nx + 1) / 2) ** 0.9; hh = b * math.sqrt(max(0.0, 1 - nx * nx)); self.d.line([(X, cy1), (X, cy0 + hh)], fill=sh(col, f), width=1)
        self.d.ellipse([cx1 - a, cy1 - b, cx1 + a, cy1 + b], fill=toit or sh(col, 1.08), outline=sh(col, 0.5))

    def thick(self, p0, p1, w, col):
        """Ligne épaisse (tube, câble) entre deux points écran déjà projetés."""
        self.d.line([p0, p1], fill=col, width=max(1, int(w * KX * S)))

    def ombre_sol(self, u0, u1, v0, v1, z, alpha=70):
        """Ombre portée d'un volume de hauteur z vers +u (lumière venant de la gauche-derrière)."""
        du, dv = 0.95 * z, 0.28 * z; pts = [(u0, v0), (u1, v0), (u1 + du, v0 + dv), (u1 + du, v1 + dv), (u0 + du * 0.5, v1 + dv), (u0, v1)]
        self.sombre.append(([P(a, b, 0.0) for a, b in pts], alpha))

    # ---------- sprites ----------
    def spr_poule(self, esp, pose):
        k = (esp, pose)
        if k not in self.lib: self.lib[k] = PL.charge(esp, pose, KX * S)
        return self.lib[k]

    def poule(self, u, v, z, esp, pose, mir, suivre=True, ombre=True, nid=False):
        if (round(u, 2), round(v, 2), round(z, 2)) in self.ignore: return
        spr, (ax, ay) = self.spr_poule(esp, pose)
        if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = P(u, v, z); x0, y0 = round(x - ax), round(y - ay)
        if ombre:
            w = spr.width * 0.5; ov = Image.new('RGBA', (int(w * 2.2) + 4, int(w * 0.8) + 4), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse([2, 2, ov.width - 3, ov.height - 3], fill=(0, 0, 0, 80))
            self.im.alpha_composite(ov, (int(x - ov.width * 0.45), int(y - ov.height * 0.42)))
        self.im.alpha_composite(spr, (x0, y0))
        if suivre:
            al = np.asarray(spr.getchannel('A')) >= 250; self.suivi.append(dict(type='poule', idx=len(self.hens), x0=x0, y0=y0, rgb=np.asarray(spr.convert('RGB')), al=al))
        self.hens.append(dict(u=round(u, 2), v=round(v, 2), z=round(z, 2), espece=esp, pose=pose, mir=mir, nid=nid, larg_px=round(float(np.ptp((np.asarray(spr.getchannel('A')) > 40).any(axis=0).nonzero()[0]) + 1) / S, 1), bbox=[x0 // S, y0 // S, spr.width // S, spr.height // S]))

    def spr_humain(self, nom, pose):
        k = (nom, pose)
        if k not in self.hum_lib:
            sheet = Image.open(os.path.join(HD, f'ouvrier_{nom}.png')).convert('RGBA'); i = ['marche', 'porte_carton', 'machine', 'debout'].index(pose)
            cell = sheet.crop((i * 128, 0, i * 128 + 128, 200)); ech = 1.75 * KZ * S / 158.0                              # 158 px de haut pour 1,75 m (casque aux pieds)
            cell = cell.resize((round(128 * ech), round(200 * ech)), Image.LANCZOS)
            ax, ay = {'marche': (45, 173), 'porte_carton': (58, 163), 'machine': (56, 162), 'debout': (48, 165)}[pose]
            self.hum_lib[k] = (cell, (ax * ech, ay * ech))
        return self.hum_lib[k]

    def humain(self, u, v, nom, pose, mir=False, sac=False):
        spr, (ax, ay) = self.spr_humain(nom, pose)
        if sac:                                                           # le carton porté devient un sac d'aliment crème à bande jaune
            a = np.asarray(spr).copy(); r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
            m = (a[..., 3] > 200) & (r > 170) & (g > 140) & (b > 90) & (r - b > 40) & (r - b < 110)
            a[m, 0], a[m, 1], a[m, 2] = 236, 226, 198; ys, xs = np.nonzero(m)
            if len(ys): cy = int(ys.mean()); band = m & (np.abs(np.arange(a.shape[0])[:, None] - cy) < max(2, (ys.max() - ys.min()) // 7)); a[band, 0], a[band, 1], a[band, 2] = 238, 190, 50
            spr = Image.fromarray(a, 'RGBA')
        if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = P(u, v, 0); x0, y0 = round(x - ax), round(y - ay)
        ov = Image.new('RGBA', (int(0.62 * KX * S * 2) + 6, int(0.62 * KX * S) + 6), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse([2, 2, ov.width - 3, ov.height - 3], fill=(0, 0, 0, 62)); ov = ov.filter(ImageFilter.GaussianBlur(2 * S))
        self.im.alpha_composite(ov, (int(x - ov.width / 2 + 0.25 * KX * S), int(y - ov.height / 2)))
        self.im.alpha_composite(spr, (x0, y0))
        al = np.asarray(spr.getchannel('A')); ys, xs = np.nonzero(al >= 128)
        self.suivi.append(dict(type='humain', idx=len(self.humains), x0=x0, y0=y0, rgb=np.asarray(spr.convert('RGB')), al=al >= 250))
        self.humains.append(dict(u=round(u, 2), v=round(v, 2), nom=nom, pose=pose, haut_px=round((ay - ys.min()) / S, 1), bbox=[x0 // S, y0 // S, spr.width // S, spr.height // S]))

    # ---------- textures ----------
    def bruit(self, h, w, echelles=((4, 0.5), (16, 0.3), (64, 0.2))):
        out = np.zeros((h, w), np.float32)
        for e, a in echelles:
            g = self.nrng.normal(0, 1, (h // e + 2, w // e + 2)).astype(np.float32); out += a * ndi.zoom(g, e, order=1)[:h, :w]
        return out

    def remplir(self, pts, col, amp=14, echelle_grain=1.0, bruit_couleur=None):
        """Remplit un polygone d'une couleur bruitée (litière, béton)."""
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, x1, y0, y1 = int(min(xs)), int(max(xs)) + 1, int(min(ys)), int(max(ys)) + 1
        m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in pts], fill=255)
        n = self.bruit(y1 - y0, x1 - x0) * amp; arr = np.clip(np.array(col, np.float32)[None, None, :] + n[..., None] * np.array([1.0, 0.95, 0.8])[None, None, :], 0, 255).astype(np.uint8)
        t = Image.fromarray(np.dstack([arr, np.full((y1 - y0, x1 - x0), 255, np.uint8)]), 'RGBA'); self.im.paste(t, (x0, y0), m)

    # ---------- ordonnancement ----------
    def ajoute(self, bbox, fn, nom=''):
        self.items.append(dict(b=bbox, fn=fn, nom=nom))

    def dessine_items(self):
        its = self.items; n = len(its); eps = 1e-6
        def avant(a, b):                                              # a est derrière b ?
            A, B = a['b'], b['b']; return A[1] <= B[0] + eps or A[3] <= B[2] + eps or A[5] <= B[4] + eps
        succ = [[] for _ in range(n)]; indeg = [0] * n
        for i in range(n):
            for j in range(n):
                if i != j and avant(its[i], its[j]) and not avant(its[j], its[i]): succ[i].append(j); indeg[j] += 1
        fait = [False] * n; ordre = []
        while len(ordre) < n:
            cand = [i for i in range(n) if not fait[i] and indeg[i] == 0]
            if not cand: cand = [min((i for i in range(n) if not fait[i]), key=lambda i: its[i]['b'][0] + its[i]['b'][2])]      # cycle (diagonales sans recouvrement) : le plus au fond d'abord
            i = min(cand, key=lambda i: (its[i]['b'][0] + its[i]['b'][1] + its[i]['b'][2] + its[i]['b'][3]) / 4)
            fait[i] = True; ordre.append(i)
            for j in succ[i]: indeg[j] -= 1
        for i in ordre: its[i]['fn']()
        return [its[i]['nom'] for i in ordre]


# ---------------------------------------------------------------- scène
def construire(graine=21, ignore=None):
    sc = Scene(graine); sc.ignore = set(ignore or []); d = sc.d; rnd = sc.rnd; sc.sombre = []
    CREME = (234, 228, 210); BETON = (168, 166, 158); EPOXY = (186, 190, 192); LITIERE = (196, 168, 108); ACIER = (150, 156, 162); BOIS = (200, 152, 96)
    # ---- dalle et sol
    sol_p = lambda u0, u1, v0, v1: [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
    sc.remplir(sol_p(0, 40, 0, 11.3), LITIERE, amp=13)
    sc.remplir(sol_p(0, 40, 11.3, 14), BETON, amp=6)
    sc.remplir(sol_p(40, 52, 0, 14), EPOXY, amp=4)
    for uu in range(8, 40, 8): d.line([P(uu, 11.3), P(uu, 14)], fill=sh(BETON, 0.82), width=S)                    # joints de dilatation du couloir béton
    d.line([P(0, 11.3), P(40, 11.3)], fill=sh(BETON, 0.75), width=2 * S)
    for vv in (5.0, 9.0):                                                                                        # marquages jaunes de la salle de calibrage
        d.line([P(40.6, vv), P(51.6, vv)], fill=(224, 190, 50), width=S) if False else None
    d.line([P(40.3, 13.3), P(51.7, 13.3)], fill=(224, 190, 50), width=2 * S)                                      # ligne jaune de circulation le long du bord avant
    d.line([P(51.5, 5), P(51.5, 13.3)], fill=(224, 190, 50), width=2 * S)
    # tranche de dalle (coupe) : bord avant et bord droit
    sc.fv(14.0, 0, 52, -0.4, 0, sh((176, 172, 164), 0.82), sh((176, 172, 164), 0.5)); sc.fu(52.0, 0, 14, -0.4, 0, sh((176, 172, 164), 0.6), sh((176, 172, 164), 0.45))
    # ---- mur du fond (v = 0) : panneaux crème nervurés, soubassement béton, volets d'entrée d'air, trappes d'accès au parcours
    sc.fv(0.0, 0, L, 0, EG, CREME)
    for uu in np.arange(0.5, L, 0.5): d.line([P(uu, 0, 0), P(uu, 0, EG)], fill=sh(CREME, 0.95 if int(uu * 2) % 2 else 0.9), width=1)
    sc.fv(0.0, 0, L, 0, 0.45, sh(BETON, 1.05))
    for uc in np.arange(3.0, L - 2, 4.5):                                                                         # volets d'entrée d'air (fentes sombres + lamelles claires)
        sc.fv(0.0, uc - 0.9, uc + 0.9, 2.75, 3.45, (52, 56, 62), sh(CREME, 0.7))
        for k in range(1, 5): d.line([P(uc - 0.9, 0, 2.75 + k * 0.14), P(uc + 0.9, 0, 2.75 + k * 0.14)], fill=(104, 110, 118), width=S)
    for uc in (5.0, 11.5, 18.0, 24.5, 31.0, 37.5):                                                                # trappes d'accès au parcours (lumière du jour au fond)
        sc.fv(0.0, uc - 0.3, uc + 0.3, 0.0, 0.62, (152, 190, 118), (250, 250, 246)); d.line([P(uc - 0.3, 0, 0.62), P(uc + 0.3, 0, 0.62)], fill=(250, 250, 246), width=2 * S)
    sc.top(EG, 0, L, -0.3, 0, sh(CREME, 1.0), sh(CREME, 0.6)); sc.fv(0.0, 0, L, EG, EG + 0.0, CREME)
    # ---- pignon gauche (u = 0) : triangle jusqu'au faîte, 2 extracteurs ronds, tableau électrique
    pg = [P(0, 0, 0), P(0, WB, 0), P(0, WB, EG), P(0, WB / 2, FA), P(0, 0, EG)]
    sc.poly(pg, sh(CREME, 0.72), sh(CREME, 0.5))
    for vv in np.arange(0.5, WB, 0.5): d.line([P(0, vv, 0), P(0, vv, EG + (FA - EG) * (1 - abs(vv - WB / 2) / (WB / 2)) - 0.05)], fill=sh(CREME, 0.66 if int(vv * 2) % 2 else 0.7), width=1)
    sc.fu(0.0, 0, WB, 0, 0.45, sh(BETON, 0.72))
    for vc in (3.8, 10.2):                                                                                         # extracteurs de ventilation tunnel
        pts = [P(0, vc + 1.0 * math.cos(t / 20 * math.pi), 2.7 + 1.0 * math.sin(t / 20 * math.pi)) for t in range(40)]; sc.poly(pts, (70, 74, 80), (40, 42, 46), 2)
        pts = [P(0, vc + 0.82 * math.cos(t / 20 * math.pi), 2.7 + 0.82 * math.sin(t / 20 * math.pi)) for t in range(40)]; sc.poly(pts, (122, 128, 136))
        for k in range(5):
            a0 = k * math.pi * 2 / 5 + 0.3; pts = [P(0, vc, 2.7), P(0, vc + 0.78 * math.cos(a0), 2.7 + 0.78 * math.sin(a0)), P(0, vc + 0.78 * math.cos(a0 + 0.62), 2.7 + 0.78 * math.sin(a0 + 0.62))]; sc.poly(pts, (206, 210, 214), (90, 94, 100))
        pts = [P(0, vc + 0.16 * math.cos(t / 10 * math.pi), 2.7 + 0.16 * math.sin(t / 10 * math.pi)) for t in range(20)]; sc.poly(pts, (50, 52, 56))
    sc.fu(0.0, 12.0, 13.2, 0.9, 2.2, (150, 156, 160), (70, 74, 78)); sc.fu(0.0, 12.15, 13.05, 1.7, 2.05, (28, 36, 40), None); sc.fu(0.0, 12.2, 12.5, 1.0, 1.35, (60, 200, 90)); sc.fu(0.0, 12.65, 12.95, 1.0, 1.35, (230, 70, 60))
    # arête de toit découpée (pignon) : bande acier bleu comme le toit de l'extérieur
    ROOF = (112, 128, 156)
    for (a, b) in (((0, 0, EG), (0, WB / 2, FA)), ((0, WB / 2, FA), (0, WB, EG))):
        sc.poly([P(a[0], a[1], a[2]), P(b[0], b[1], b[2]), P(b[0], b[1], b[2] + 0.3), P(a[0], a[1], a[2] + 0.3)], ROOF, sh(ROOF, 0.5))
    sc.poly([P(0, 0, EG), P(L, 0, EG), P(L, 0, EG + 0.3), P(0, 0, EG + 0.3)], ROOF, sh(ROOF, 0.5))                 # sablière du mur du fond
    # ---- ombres au sol (floutées) : volumes -> couche d'ombre
    # (collectées pendant la construction des objets ; appliquées avant le dessin des objets, voir plus bas)

    # ---- volières : 2 rangées x 3 modules, 3 étages en gradins
    D = 2.8; rangs = [('A', 1.0), ('B', 5.2)]; mods = [(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)]
    zt = [Z1, Z2, Z3]; recul = [0.0, 0.85, 1.7]
    DECK = (84, 94, 90); DECK_L = (112, 124, 118); MESH = (62, 66, 72)
    ids_hens_strip = {}

    def deck(u0, u1, v0, v1, z):
        sc.top(z, u0, u1, v0, v1, DECK, sh(DECK, 0.6))
        for uu in np.arange(u0 + 0.15, u1, 0.15): d.line([P(uu, v0, z), P(uu, v1, z)], fill=DECK_L if int(uu / 0.15) % 3 == 0 else sh(DECK, 1.12), width=1)

    def mesh_v(v, u0, u1, z0, z1):                                                          # face avant grillagée : fond sombre + barreaux clairs
        sc.fv(v, u0, u1, z0, z1, MESH, (200, 206, 212))
        for uu in np.arange(u0 + 0.1, u1, 0.12): d.line([P(uu, v, z0 + 0.02), P(uu, v, z1 - 0.02)], fill=(118, 124, 132), width=1)

    def mesh_u(u, v0, v1, z0, z1):
        sc.fu(u, v0, v1, z0, z1, sh(MESH, 0.9), (170, 176, 184))
        for vv in np.arange(v0 + 0.1, v1, 0.12): d.line([P(u, vv, z0 + 0.02), P(u, vv, z1 - 0.02)], fill=(100, 106, 114), width=1)

    def poules_zone(ens, u0, u1, v0, v1, z, n, mix, poses, rects, dmin=0.34, face_aux=None):
        """Pose n poules dans la zone (u0..u1, v0..v1) à la hauteur z sans recouvrement (distance écran minimale)."""
        pos = []; essais = 0
        while len(pos) < n and essais < n * 40:
            essais += 1; u, v = rnd.uniform(u0, u1), rnd.uniform(v0, v1); x, y = P(u, v, z)
            if any(abs(x - a) < 0.42 * KX * S and abs(y - b) < 0.27 * KX * S for a, b in rects): continue                   # pas de recouvrement : emprises d'écran d'une poule (0,45 x 0,36 m) disjointes
            rects.append((x, y)); pos.append((u, v))
        for (u, v) in sorted(pos, key=lambda p: p[0] + p[1]):
            esp = 'blanche' if rnd.random() < mix else 'brune'; pose = rnd.choice(poses); sc.poule(u, v, z, esp, pose, rnd.random() < 0.5)
        return len(pos)

    def egg_dots(u0, u1, v, z, n, long_m=0.0):
        for _ in range(n):
            u = rnd.uniform(u0 + 0.1, u1 - 0.1); x, y = P(u, v + rnd.uniform(-0.05, 0.05), z); ew = 0.075 * KX * S * 1.6; eh = ew * 0.82
            c = (251, 249, 240) if rnd.random() < 0.55 else (206, 152, 100); d.ellipse([x - ew / 2, y - eh / 2, x + ew / 2, y + eh / 2], fill=c, outline=sh(c, 0.62)); d.ellipse([x - ew * 0.25, y - eh * 0.32, x, y - eh * 0.05], fill=sh(c, 1.08) if c[0] < 250 else (255, 255, 255)); sc.eggs += 1

    def belt_seg(u0, u1, v0, v1, z, direction='u', n_oeufs=None, fleches=True):
        """Tapis à œufs beige (rebords gris, œufs, flèches de sens)."""
        sc.top(z, u0, u1, v0, v1, BELT, sh(BELT, 0.55)); sc.fv(v1, u0, u1, z - 0.04, z, sh(ACIER, 0.9)); sc.fu(u1, v0, v1, z - 0.04, z, sh(ACIER, 0.7))
        if direction == 'u':
            vm = (v0 + v1) / 2; lg = u1 - u0
            for uu in np.arange(u0 + 0.4, u1 - 0.2, 0.5): d.line([P(uu, v0 + 0.04, z), P(uu, v1 - 0.04, z)], fill=sh(BELT, 0.93), width=1)
            if fleches:
                for uu in np.arange(u0 + 1.0, u1 - 0.5, 3.0): d.polygon([P(uu - 0.22, vm - 0.12, z), P(uu + 0.12, vm, z), P(uu - 0.22, vm + 0.12, z), P(uu - 0.1, vm, z)], fill=(150, 126, 70))
            egg_dots(u0, u1, vm, z, n_oeufs if n_oeufs is not None else int(lg * 1.6))
        else:
            um = (u0 + u1) / 2; lg = v1 - v0
            for vv in np.arange(v0 + 0.4, v1 - 0.2, 0.5): d.line([P(u0 + 0.04, vv, z), P(u1 - 0.04, vv, z)], fill=sh(BELT, 0.93), width=1)
            if fleches:
                for vv in np.arange(v0 + 1.0, v1 - 0.5, 3.0): d.polygon([P(um - 0.12, vv - 0.22, z), P(um, vv + 0.12, z), P(um + 0.12, vv - 0.22, z), P(um, vv - 0.1, z)], fill=(150, 126, 70))
            for _ in range(n_oeufs if n_oeufs is not None else int(lg * 2.4)):
                v = rnd.uniform(v0 + 0.1, v1 - 0.1); x, y = P(um + rnd.uniform(-0.05, 0.05), v, z); ew = 0.075 * KX * S * 1.6; eh = ew * 0.82; c = (251, 249, 240) if rnd.random() < 0.55 else (206, 152, 100)
                d.ellipse([x - ew / 2, y - eh / 2, x + ew / 2, y + eh / 2], fill=c, outline=sh(c, 0.62)); sc.eggs += 1
        sc.belts.append(dict(u0=u0, u1=u1, v0=v0, v1=v1, z=z, dir=direction))

    def nid_face(vf, u0, u1, z0, z1, n_poules_nid, rects):
        """Face avant des nids : panneau bois, ouvertures sombres, poules qui pondent DANS les nids (le seuil de bois les cache à mi-corps), rideaux rouille."""
        sc.fv(vf, u0, u1, z0, z1, sh(BOIS, 0.9), sh(BOIS, 0.5)); pas = 0.6; k = 0
        for uc in np.arange(u0 + 0.35, u1 - 0.3, pas):
            sc.fv(vf, uc - 0.2, uc + 0.2, z0 + 0.07, z1 - 0.07, (58, 36, 22), sh(BOIS, 0.6)); k += 1
            if rnd.random() < n_poules_nid:
                esp = 'blanche' if rnd.random() < 0.5 else 'brune'; sc.poule(uc, vf - 0.14, z0 + 0.13, esp, 1, rnd.random() < 0.5, ombre=False, nid=True); rects.append(P(uc, vf - 0.14, z0 + 0.13))
                sc.fv(vf, uc - 0.2, uc + 0.2, z0 + 0.07, z0 + 0.2, sh(BOIS, 0.82), sh(BOIS, 0.5))                  # seuil du nid
            if k % 3 == 1: sc.poly([P(uc - 0.2, vf, z1 - 0.07), P(uc - 0.05, vf, z1 - 0.07), P(uc - 0.05, vf, z0 + 0.32), P(uc - 0.2, vf, z0 + 0.32)], (176, 84, 52))
        sc.fv(vf, u0, u1, z1 - 0.04, z1, (208, 214, 220))

    def trough(u0, u1, vf, z, larg=0.26):
        """Auge à chaîne JAUNE (la même teinte que les mangeoires de l'extérieur) : boîte basse à creux sombre, par tronçons."""
        for (a, b) in [(x, min(x + 1.5, u1)) for x in np.arange(u0, u1 - 0.2, 1.55)]:
            sc.fv(vf, a, b, z, z + 0.15, JAUNE, sh(JAUNE, 0.5)); sc.top(z + 0.15, a, b, vf - larg, vf, JAUNE_CLAIR, sh(JAUNE, 0.5)); sc.top(z + 0.15, a + 0.03, b - 0.03, vf - larg + 0.05, vf - 0.05, sh(JAUNE, 0.55))
            sc.fu(b, vf - larg, vf, z, z + 0.15, sh(JAUNE, 0.68), sh(JAUNE, 0.5))
        sc.feeders.append(dict(type='auge_chaine', u0=u0, u1=u1, v=vf, z=z))

    def pipe_abreuvoir(u0, u1, v, z):
        """Ligne d'abreuvoirs à tétines : tube bleu + tétines blanches espacées."""
        sc.top(z, u0, u1, v - 0.045, v + 0.045, BLEU_AB, sh(BLEU_AB, 0.5)); sc.fv(v + 0.045, u0, u1, z - 0.09, z, sh(BLEU_AB, 0.8))
        for uu in np.arange(u0 + 0.3, u1 - 0.1, 0.3): d.line([P(uu, v, z - 0.01), P(uu, v + 0.02, z - 0.16)], fill=(236, 240, 246), width=S); d.ellipse([P(uu, v + 0.02, z - 0.16)[0] - 1.5 * S, P(uu, v + 0.02, z - 0.16)[1] - 1.5 * S, P(uu, v + 0.02, z - 0.16)[0] + 1.5 * S, P(uu, v + 0.02, z - 0.16)[1] + 1.5 * S], fill=(200, 224, 250))
        sc.drinkers.append(dict(type='ligne_tetines', u0=u0, u1=u1, v=v, z=z))

    stats = dict(par_rang={})
    for nom_r, vb in rangs:
        for mi, (u0, u1) in enumerate(mods):
            def dessine_module(nom_r=nom_r, vb=vb, mi=mi, u0=u0, u1=u1):
                vfs = [vb + D - r for r in recul]                                      # arrière de chaque étage : vb ; avant : vfs[k]
                mix = 0.62 if nom_r == 'A' else 0.34; rects = []
                # -- corps des 3 étages (bas -> haut)
                for k in range(3):
                    zb = 0.0 if k == 0 else zt[k - 1]; vf = vfs[k]; z = zt[k]
                    if k == 0 or True:
                        mesh_u(u1, vb, vf, zb, z); (mesh_v(vf, u0, u1, zb, z) if k != 2 else None)
                    deck(u0, u1, vb, vf, z)
                    d.line([P(u0, vf, z), P(u1, vf, z)], fill=(218, 222, 226), width=2 * S)            # rebord galvanisé
                nid_face(vfs[2], u0, u1, zt[1], zt[2], 0.45, rects)                                              # nids au 3e étage (face avant) : poules qui pondent
                # montants d'angle
                for uu in (u0, u1):
                    for vv in (vb, vfs[0]): d.line([P(uu, vv, 0), P(uu, vv, zt[0] + 0.02)], fill=(206, 212, 218), width=2 * S)
                # -- étage 1 : bande avant (litière-grattoir = pont ; auge jaune + poules)
                v_a, v_b = vfs[1], vfs[0]; trough(u0 + 0.25, u1 - 0.25, v_b - 0.04, zt[0])
                n1 = poules_zone(None, u0 + 0.3, u1 - 0.3, v_a + 0.08, v_b - 0.42, zt[0], int((u1 - u0) * 2.0), mix, [1, 2, 2, 3, 2, 1], rects)
                # -- étage 2 : tapis à œufs au pied des nids + ligne d'abreuvoirs en bord + poules
                v_a2, v_b2 = vfs[2], vfs[1]; belt_seg(u0, u1, v_a2 + 0.02, v_a2 + 0.46, zt[1] + 0.03, 'u', n_oeufs=int((u1 - u0) * 1.4))
                pipe_abreuvoir(u0 + 0.3, u1 - 0.3, v_b2 - 0.1, zt[1] + 0.3)
                n2 = poules_zone(None, u0 + 0.3, u1 - 0.3, v_a2 + 0.5, v_b2 - 0.2, zt[1], int((u1 - u0) * 1.5), mix, [1, 2, 3, 2, 1], rects)
                # -- étage 3 : dessus = auge jaune au bord + poules + ligne d'abreuvoirs au milieu
                v_a3, v_b3 = vb, vfs[2]; trough(u0 + 0.25, u1 - 0.25, v_b3 - 0.04, zt[2]); pipe_abreuvoir(u0 + 0.3, u1 - 0.3, v_a3 + 0.38, zt[2] + 0.3)
                n3 = poules_zone(None, u0 + 0.3, u1 - 0.3, v_a3 + 0.5, v_b3 - 0.38, zt[2], int((u1 - u0) * 2.6), mix, [1, 2, 2, 3, 1, 4], rects)
                stats['par_rang'].setdefault(nom_r, 0); stats['par_rang'][nom_r] += n1 + n2 + n3
            sc.ajoute((u0, u1 + 0.02, vb, vb + D, 0, Z3 + 0.45), dessine_module, f'volière {nom_r}{mi + 1}')
    sc.stats = stats

    # ---- tapis d'œufs : ponts dans les passages + prolongements + tapis transversal + montée vers la calibreuse
    vA = 1.0 + D - recul[2] + 0.02 + 0.23; vB = 5.2 + D - recul[2] + 0.02 + 0.23                       # axe des tapis de chaque rangée
    for nom_r, vb, vc in (('A', 1.0, vA), ('B', 5.2, vB)):
        for (a, b) in ((12.0, 14.0), (26.0, 28.0)):
            sc.ajoute((a, b, vc - 0.25, vc + 0.25, 0.95, 1.1), (lambda a=a, b=b, vc=vc: (belt_seg(a, b, vc - 0.23, vc + 0.23, zt[1] + 0.03, 'u', n_oeufs=2, fleches=False), [d.line([P(a + 0.3 + k * 0.7, vc + 0.2, 0), P(a + 0.3 + k * 0.7, vc + 0.2, zt[1])], fill=(170, 176, 184), width=2 * S) for k in range(2)])), f'pont tapis {nom_r}')
        sc.ajoute((37.0, 38.5, vc - 0.25, vc + 0.25, 0.95, 1.1), (lambda vc=vc: belt_seg(37.0, 38.5, vc - 0.23, vc + 0.23, zt[1] + 0.03, 'u', n_oeufs=3)), f'prolongement tapis {nom_r}')
    CX = 38.5
    def tapis_transversal():
        belt_seg(CX - 0.3, CX + 0.3, vA - 0.23, 11.05, zt[1] + 0.03, 'v', n_oeufs=30)
        for vv in np.arange(3.0, 10.9, 2.0): d.line([P(CX + 0.18, vv, 0), P(CX + 0.18, vv, zt[1])], fill=(170, 176, 184), width=2 * S)
    sc.ajoute((CX - 0.32, CX + 0.32, vA - 0.25, 11.07, 0.95, 1.1), tapis_transversal, 'tapis transversal')
    def montee():
        belt_seg(CX - 0.3, 41.0, 10.72, 11.05, zt[1] + 0.03, 'u', n_oeufs=7)
        for uu in (39.3, 40.5): d.line([P(uu, 10.9, 0), P(uu, 10.9, zt[1])], fill=(170, 176, 184), width=2 * S)
    sc.ajoute((CX + 0.3, 41.0, 10.7, 11.07, 0.95, 1.1), montee, 'tapis vers calibreuse')

    # ---- cloison vitrée basse (u = 40) avec large ouverture (v 9,2 - 12,4) : salle de calibrage
    def cloison(v0, v1):
        def f():
            GL = (186, 214, 232)
            sc.fv(v1, 40.0, 40.15, 0, 1.1, sh(GL, 0.9), (230, 236, 240)); sc.fu(40.15, v0, v1, 0, 1.1, sh(GL, 0.7), (230, 236, 240)); sc.top(1.1, 40.0, 40.15, v0, v1, (240, 244, 246), (150, 156, 160))
            sc.fu(40.15, v0, v1, 0, 0.35, sh((220, 224, 226), 0.7))
            for vv in np.arange(v0 + 0.9, v1 - 0.2, 1.8): d.line([P(40.15, vv, 0.35), P(40.15, vv, 1.1)], fill=(236, 240, 244), width=2 * S)
        return f
    sc.ajoute((40.0, 40.15, 0.0, 9.2, 0, 1.1), cloison(0.0, 9.2), 'cloison A'); sc.ajoute((40.0, 40.15, 12.4, 14.0, 0, 1.1), cloison(12.4, 14.0), 'cloison B')

    # ---- calibreuse (u 41-47,5 ; v 10-11,7) : meuble bleu-gris, voies de calibre colorées, pupitre ; entrée = tapis d'œufs
    def calibreuse():
        BL = (96, 120, 148)
        sc.box(41.0, 47.5, 10.0, 11.7, 0.0, 1.2, BL, toit=sh(BL, 1.15))
        for uu in np.arange(41.6, 47.4, 0.9): d.line([P(uu, 11.7, 0.1), P(uu, 11.7, 1.1)], fill=sh(BL, 0.7), width=S)
        cols = [(70, 150, 220), (90, 190, 110), (240, 200, 60), (240, 140, 50), (220, 80, 70), (160, 110, 200)]
        for k in range(6):                                                                                    # 6 voies de calibre (couvercles colorés)
            a = 41.9 + k * 0.95; sc.box(a, a + 0.8, 10.2, 11.5, 1.2, 1.42, cols[k], toit=sh(cols[k], 1.12))
        sc.box(41.0, 41.9, 10.3, 11.3, 1.2, 1.6, (170, 176, 182))                                            # entrée (trémie) du tapis d'œufs
        sc.fv(11.7, 44.0, 45.4, 0.35, 0.9, (30, 50, 70), (200, 206, 212)); sc.fv(11.7, 44.1, 45.3, 0.45, 0.8, (70, 190, 150))                      # écran de la calibreuse
        sc.fu(47.5, 10.0, 11.7, 0.0, 1.2, sh(BL, 0.6))
    sc.ajoute((41.0, 47.5, 10.0, 11.7, 0, 1.6), calibreuse, 'calibreuse')

    # ---- table d'emballage (u 47,8-51,6 ; v 9,4-12) : alvéoles de 30 œufs
    def table():
        sc.box(47.8, 51.6, 9.4, 12.0, 0.0, 0.9, (176, 180, 184), toit=(214, 218, 222))
        sc.fv(12.0, 47.8, 51.6, 0.0, 0.84, (96, 102, 110)); sc.fu(51.6, 9.4, 12.0, 0.0, 0.84, (80, 86, 94))
        for (u, v) in ((48.4, 9.9), (49.6, 9.9), (50.8, 9.9), (48.4, 11.0), (49.6, 11.0), (50.8, 11.0)):          # plateaux alvéolés
            sc.top(0.92, u, u + 0.95, v, v + 0.9, (216, 204, 176), (150, 136, 108))
            for i in range(6):
                for j in range(5):
                    x, y = P(u + 0.1 + i * 0.15, v + 0.1 + j * 0.16, 0.93); c = (252, 250, 242) if (i + j) % 3 else (208, 154, 102); r = 2.6 * S; d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c, outline=sh(c, 0.7)); sc.eggs += 1
        sc.box(51.0, 51.55, 11.4, 11.95, 0.9, 1.15, (60, 130, 200))                                              # cartons prêts (couvercle bleu)
    sc.ajoute((47.8, 51.6, 9.4, 12.0, 0, 1.2), table, 'table d\'emballage')

    # ---- palettes de cartons (u 48-51 ; v 4,6-7,8) et transpalette
    def palette(u, v):
        def f():
            sc.box(u, u + 1.2, v, v + 0.8, 0.0, 0.14, (176, 140, 90))
            for k in range(2):
                for m in range(2): sc.box(u + 0.05 + k * 0.57, u + 0.57 + k * 0.57, v + 0.04 + m * 0.4, v + 0.4 + m * 0.4, 0.14, 1.0, (226, 206, 160), toit=(240, 224, 184))
            sc.fv(v + 0.8, u, u + 1.2, 0.5, 0.62, (60, 130, 200)); sc.fu(u + 1.2, v, v + 0.8, 0.5, 0.62, (46, 100, 160))
        return f
    for (u, v) in ((48.2, 4.6), (48.2, 6.5), (45.6, 4.8)): sc.ajoute((u, u + 1.2, v, v + 0.8, 0, 1.0), palette(u, v), 'palette de cartons')
    # chambre froide (au fond de la salle)
    def froid():
        sc.box(42.0, 50.0, 0.5, 3.2, 0.0, 2.4, (214, 222, 230), toit=(232, 238, 244)); sc.fv(3.2, 42.0, 50.0, 0.0, 2.4, (206, 214, 224), (150, 156, 164)); sc.box(46.0, 48.4, 1.0, 2.6, 2.4, 3.0, (120, 132, 146)); sc.cyl(47.2, 1.8, 3.0, 3.06, 0.7, (60, 64, 70), toit=(90, 96, 104))
        for uu in np.arange(42.0, 50.0, 1.0): d.line([P(uu, 3.2, 0), P(uu, 3.2, 2.4)], fill=(190, 198, 208), width=1)
        sc.fv(3.2, 44.0, 45.4, 0.0, 2.1, (70, 120, 180), (240, 244, 248)); sc.fv(3.2, 44.15, 45.25, 1.0, 1.7, (190, 224, 240))
        sc.fu(50.0, 0.5, 3.2, 0.0, 2.4, (176, 184, 194))
    sc.ajoute((42.0, 50.0, 0.5, 3.2, 0, 3.1), froid, 'chambre froide')

    # ---- trémie d'aliment jaune (bout gauche) alimentée par la vis du silo extérieur ; chaîne d'aliment le long du mur
    def tremie():
        sc.box(1.2, 3.4, 11.0, 12.8, 0.0, 1.5, JAUNE, toit=JAUNE_CLAIR)
        sc.poly([P(1.2, 12.8, 1.5), P(3.4, 12.8, 1.5), P(3.0, 12.4, 2.3), P(1.6, 12.4, 2.3)], sh(JAUNE_CLAIR, 0.92), sh(JAUNE, 0.5)); sc.poly([P(3.4, 12.8, 1.5), P(3.4, 11.0, 1.5), P(3.0, 11.4, 2.3), P(3.0, 12.4, 2.3)], sh(JAUNE_CLAIR, 0.7), sh(JAUNE, 0.5))
        sc.top(2.3, 1.6, 3.0, 11.4, 12.4, sh(JAUNE_CLAIR, 1.0), sh(JAUNE, 0.5)); sc.fv(12.8, 1.2, 3.4, 0.0, 0.5, sh(ACIER, 0.8))
        sc.thick(P(6.9, 14.0, 3.4), P(2.4, 11.9, 2.4), 0.34, (150, 156, 164)); sc.thick(P(6.9, 14.0, 3.4), P(2.4, 11.9, 2.4), 0.2, (196, 202, 208))          # vis sans fin venant du silo
        sc.feeders.append(dict(type='tremie', u=2.3, v=11.9))
    sc.ajoute((1.2, 3.4, 11.0, 12.8, 0, 2.4), tremie, 'trémie jaune')
    def chaine_aliment():                                                                                       # tuyau jaune de la trémie vers les étages (long du pignon)
        sc.top(0.12, 0.5, 0.78, 1.2, 11.0, JAUNE, sh(JAUNE, 0.5)); sc.fu(0.78, 1.2, 11.0, 0.0, 0.12, sh(JAUNE, 0.66))
        for vv in np.arange(1.8, 11.0, 1.6): d.line([P(0.64, vv, 0.12), P(0.64, vv + 0.5, 0.12)], fill=sh(JAUNE, 0.6), width=S)
        sc.feeders.append(dict(type='ligne_chaine', u=0.64, v0=1.2, v1=11.0))
    sc.ajoute((0.5, 0.78, 1.2, 11.0, 0, 0.12), chaine_aliment, 'ligne d\'aliment')

    def pal_sacs():
        u, v = 4.0, 12.7
        sc.box(u, u + 1.2, v, v + 0.8, 0.0, 0.14, (176, 140, 90))
        for k in range(3):
            for (a, b) in ((0.0, 0.0), (0.6, 0.0), (0.0, 0.4), (0.6, 0.4)): sc.box(u + a, u + a + 0.6, v + b, v + b + 0.4, 0.14 + k * 0.2, 0.34 + k * 0.2, (232, 220, 190), toit=(244, 234, 204))
        sc.fv(v + 0.8, u, u + 1.2, 0.3, 0.4, (238, 190, 50)); sc.fv(v + 0.8, u, u + 1.2, 0.7, 0.8, (238, 190, 50)); sc.fu(u + 1.2, v, v + 0.8, 0.3, 0.4, (200, 158, 40))
    sc.ajoute((4.0, 5.2, 12.7, 13.5, 0, 0.8), pal_sacs, 'palette de sacs d\'aliment')
    # ---- chariot de sacs d'aliment (+ ouvrier qui le pousse) ; ouvrier à la trémie avec un sac
    def sac(u, v, z):
        sc.box(u, u + 0.7, v, v + 0.45, z, z + 0.22, (232, 220, 190), toit=(244, 234, 204)); sc.fv(v + 0.45, u + 0.05, u + 0.65, z + 0.07, z + 0.15, (238, 190, 50))
    def chariot():
        u, v = 17.2, 12.3
        sc.box(u, u + 1.6, v, v + 0.8, 0.22, 0.32, (92, 98, 106)); [d.ellipse([P(u + a, v + 0.85, 0.12)[0] - 4 * S, P(u + a, v + 0.85, 0.12)[1] - 4 * S, P(u + a, v + 0.85, 0.12)[0] + 4 * S, P(u + a, v + 0.85, 0.12)[1] + 4 * S], fill=(40, 42, 46)) for a in (0.2, 1.4)]
        for (a, b, z) in ((0.05, 0.05, 0.32), (0.8, 0.05, 0.32), (0.05, 0.4, 0.32), (0.8, 0.4, 0.32), (0.3, 0.2, 0.54), (0.7, 0.2, 0.54)): sac(u + a * 0.9, v + b * 0.9, z) if False else sc.box(u + a, u + a + 0.7, v + b - 0.0, v + b + 0.38, z, z + 0.22, (232, 220, 190), toit=(244, 234, 204))
        sc.fv(v + 0.43, u + 0.05, u + 1.55, 0.4, 0.5, (238, 190, 50))
        sc.box(u - 0.35, u - 0.2, v + 0.05, v + 0.75, 0.3, 1.05, (92, 98, 106))                                  # poignée
    sc.ajoute((17.2, 18.8, 12.3, 13.1, 0, 0.9), chariot, 'chariot de sacs')

    # ---- tracé des ombres au sol (avant tout objet) : on dessine d'abord les ombres sur le sol, puis on empile les objets
    for nom_r, vb in rangs:
        for (u0, u1) in mods: sc.ombre_sol(u0, u1, vb, vb + D, Z3, 78)
    sc.ombre_sol(1.2, 3.4, 11.0, 12.8, 2.3, 70); sc.ombre_sol(41.0, 47.5, 10.0, 11.7, 1.5, 60); sc.ombre_sol(47.8, 51.6, 9.4, 12.0, 1.0, 55); sc.ombre_sol(42.0, 50.0, 0.5, 3.2, 2.6, 60)
    for u, v in ((48.2, 4.6), (48.2, 6.5), (45.6, 4.8)): sc.ombre_sol(u, u + 1.2, v, v + 0.8, 1.0, 55)
    sc.ombre_sol(17.2, 18.8, 12.3, 13.1, 0.7, 55); sc.ombre_sol(4.0, 5.2, 12.7, 13.5, 0.8, 55); sc.ombre_sol(0.0, 0.6, 0.0, 14.0, 1.2, 35)
    lay = Image.new('L', (W * S, H * S), 0); dl = ImageDraw.Draw(lay)
    for pts, al in sc.sombre: dl.polygon(pts, fill=al)
    dl.polygon([P(0, 0), P(52, 0), P(52, 0.9), P(0, 0.9)], fill=38)                                              # contact mur / sol
    lay = lay.filter(ImageFilter.GaussianBlur(7 * S)); sh_img = Image.new('RGBA', lay.size, (20, 18, 12, 0)); sh_img.putalpha(lay)
    # ombre appliquée seulement sur le sol (pas sur le fond transparent) : multiplie par l'alpha du sol
    base_a = sc.im.getchannel('A'); sh_img.putalpha(Image.fromarray((np.asarray(lay).astype(np.float32) * (np.asarray(base_a) > 250)).astype(np.uint8))); sc.im.alpha_composite(sh_img)
    sc.d = ImageDraw.Draw(sc.im); d = sc.d

    # ---- poules au sol (zone de grattage devant la rangée B) + dans les passages
    rects_sol = []
    def poule_sol(u, v):
        esp = 'blanche' if rnd.random() < 0.5 else 'brune'; pose = rnd.choice([1, 2, 2, 3, 3, 4]); mir = rnd.random() < 0.5
        sc.ajoute((u - 0.2, u + 0.2, v - 0.15, v + 0.15, 0, 0.4), (lambda u=u, v=v, esp=esp, pose=pose, mir=mir: sc.poule(u, v, 0.0, esp, pose, mir)), 'poule au sol')
    nsol = 0; essais = 0
    while nsol < 70 and essais < 6000:
        essais += 1; u = rnd.uniform(3.0, 37.0); v = rnd.uniform(8.5, 10.9)
        x, y = P(u, v, 0)
        if any(abs(x - a) < 0.42 * KX * S and abs(y - b) < 0.27 * KX * S for a, b in rects_sol): continue
        if 16.5 < u < 19.6 and v > 10.0: continue
        if u < 7.0 and v > 9.8: continue
        rects_sol.append((x, y)); poule_sol(u, v); nsol += 1

    # ---- ouvriers (sprites propres, échelle réelle 1,75 m)
    def hum(u, v, nom, pose, mir=False, sac=False):
        sc.ajoute((u - 0.3, u + 0.3, v - 0.3, v + 0.3, 0, 1.8), (lambda: sc.humain(u, v, nom, pose, mir, sac)), f'ouvrier {pose}')
    hum(44.0, 12.6, 'h1', 'machine', True)                  # opérateur de la calibreuse (pupitre)
    hum(49.7, 8.7, 'f1', 'porte_carton', True)               # emballeuse derrière la table (le carton en main = elle emballe)
    hum(49.7, 12.8, 'f2', 'porte_carton')                    # emballeuse devant la table
    hum(46.5, 7.4, 'gilet_orange', 'porte_carton')           # emporte un carton vers les palettes
    hum(16.15, 12.75, 'gilet_bleu', 'marche', True)          # pousse le chariot de sacs (tourné vers +u, le chariot devant lui)
    hum(5.6, 12.3, 'gilet_orange', 'porte_carton', sac=True) # sac d'aliment vers la trémie
    hum(25.0, 10.1, 'h2', 'debout')                          # contrôle des poules dans la zone de grattage
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items()
    # trusses / poutres : fines, au-dessus de tout (tirants à z = 4,0 + arbalétriers jusqu'au faîte) ; barres LED au-dessus des volières
    d = ImageDraw.Draw(sc.im); sc.d = d
    AC = (96, 102, 110)
    for uu in (13.0, 26.0, 39.0):
        d.line([P(uu, 0, EG), P(uu, WB, EG)], fill=(128, 134, 142), width=S + 1)
    for vc in (2.6, 6.8):
        for k in range(3):                                                                                       # barres LED suspendues
            a, b = 3.0 + k * 11.5, 3.0 + k * 11.5 + 9.5
            for uu in (a + 1, (a + b) / 2, b - 1): d.line([P(uu, vc, EG), P(uu, vc, 3.1)], fill=(120, 126, 132), width=S)
            d.polygon([P(a, vc - 0.035, 3.1), P(b, vc - 0.035, 3.1), P(b, vc + 0.035, 3.1), P(a, vc + 0.035, 3.1)], fill=(244, 246, 240), outline=(150, 156, 162))
    return sc


def visibilites(sc):
    arr = np.asarray(sc.im)
    # visibilité mesurée de chaque poule / ouvrier : fraction de ses pixels opaques encore identiques dans l'image finale
    vis = []
    for s_ in sc.suivi:
        h, w = s_['al'].shape; y0, x0 = s_['y0'], s_['x0']; ys0, xs0 = max(0, y0), max(0, x0); ys1, xs1 = min(arr.shape[0], y0 + h), min(arr.shape[1], x0 + w)
        sub = arr[ys0:ys1, xs0:xs1, :3].astype(int); sp = s_['rgb'][ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0].astype(int); al = s_['al'][ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
        ok = (np.abs(sub - sp).max(axis=2) <= 2) & al; v = float(ok.sum() / max(1, al.sum())); vis.append(v)
        (sc.hens if s_['type'] == 'poule' else sc.humains)[s_['idx']]['visible'] = round(v, 3)
    return vis


def finaliser(sc, sortie, nom='ferme_poulets_int_v2'):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True); visibilites(sc)
    fin = sc.im.resize((W, H), Image.LANCZOS)
    fin.save(os.path.join(sortie, nom + '.png'))
    meta = dict(nom=nom, taille=[W, H], kx_px_par_m=KX, kz_px_par_m=round(KZ, 2), batiment=dict(L=L, W=WB, egout=EG, faite=FA), poules=sc.hens, humains=sc.humains, oeufs=sc.eggs, objets=sc.ordre, tapis=sc.belts, mangeoires=sc.feeders, abreuvoirs=sc.drinkers, rangs=sc.stats)
    json.dump(meta, open(os.path.join(sortie, '_meta', nom + '.json'), 'w'), indent=1)
    return fin, meta


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int2'); sc = rendre(); visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = rendre(ignore=cachees); fin, meta = finaliser(sc, out); print('poules retirées (cachées derrière un volume) :', len(cachees))
    print('poules', len(meta['poules']), 'humains', len(meta['humains']), 'oeufs', meta['oeufs'], 'visibles', sum(1 for h in meta['poules'] if h.get('visible', 0) >= 0.6))
