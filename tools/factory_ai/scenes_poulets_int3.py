#!/usr/bin/env python3
"""Intérieur du poulailler de pondeuses v3 (correctif de l'audit v2) : rendu procédural + sprites isolés, SANS FLUX. Même bâtiment (52 x 14 m), même échelle réelle (poule 0,45 m, ouvrier 1,75 m), même image 2560 x 1600 à fond transparent.
Ce qui change par rapport à la v2 (fichier scenes_poulets_int2.py laissé intact) :
 1. 3 rangées de volières (A, B : 3 étages ; C : 2 étages), 9 modules DIFFÉRENTS (longueurs, remplissage par étage, nids bois / gris / vert, tapis plein / demi / vide, grillage sombre / galvanisé, étage vide, ouvrier de maintenance + échelle + caisse à outils) : aucune copie ;
 2. poules DANS les nids (>= 1 poule sur 3), tapis plus larges, ŒUFS de >= 8 px sur les tapis, qui convergent vers le tapis transversal puis la calibreuse ;
 3. aliment : silo intérieur en tôle galvanisée (même gris que le silo extérieur), vis grise, sacs et chariot JAUNES, 3 ouvriers qui portent / poussent l'aliment, mangeoires rondes jaunes (même dessin que l'extérieur v6) au sol ;
 4. matière : paille (brins), béton taché, murs striés, grain multi-échelle, ombres de contact et dégradé de lumière ; plus de fil ni de barre LED flottants ; tuyau jaune du pignon supprimé ; chambre froide avec enseigne, 2e porte, bandeau bleu.
    /root/imggen/venv/bin/python scenes_poulets_int3.py"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_poulets_int2 as SI2
from scenes_poulets_int2 import P, sh, S, W, H, KX, KY, KZ, OX, OY, L, WB, EG, FA, JAUNE, JAUNE_CLAIR, BLEU_AB, Z1, Z2, Z3, BELT, HD, PL, FP
import objets_nets6 as ON6
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SILO_GRIS = (140, 148, 150)                       # tôle galvanisée : même gris que le silo de l'extérieur (mesuré sur ferme_poulets_ext_v4 : ~ 118, 126, 121 au milieu du fût)
SAC_J = (240, 198, 52); SAC_J2 = (255, 244, 214)    # sac d'aliment : toile jaune, bande blanche
ECH_MANGEOIRE_INT = 0.28                           # mangeoire ronde de l'extérieur réduite à ~0,65 m de diamètre (une vraie assiette de poulailler : 0,4-0,6 m)
OEUF_PX = 9.6                                      # largeur d'un œuf à l'image finale (px) : lisible ; un vrai œuf ferait 2,3 px


class CamInt:
    """Caméra de la scène intérieure (pixels sur-échantillonnés) au format attendu par objets_nets."""
    def __init__(self): self.kx = KX * S; self.ky = KY * S; self.kz = KZ * S; self.W = W * S; self.H = H * S
    def p(self, u, v, z=0.0): return P(u, v, z)


class Scene3(SI2.Scene):
    def __init__(self, graine=21):
        super().__init__(graine); self.modules = []; self.nids_poules = 0; self.cam = CamInt(); self.oeuf_px = OEUF_PX

    def humain(self, u, v, nom, pose, mir=False, sac=False):
        spr, (ax, ay) = self.spr_humain(nom, pose)
        if sac:                                                           # le carton porté devient un SAC d'aliment JAUNE à bande blanche
            a = np.asarray(spr).copy(); r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
            m = (a[..., 3] > 200) & (r > 170) & (g > 140) & (b > 90) & (r - b > 40) & (r - b < 110); ys, xs = np.nonzero(m)
            if len(ys):                                                       # zone du carton = enveloppe du masque clair + faces sombres brunes voisines ; on garde l'ombrage (luminance) et on teint en jaune
                zb = np.zeros_like(m); zb[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5] = True
                lo = zb & (a[..., 3] > 200) & (r > 95) & (g > 70) & (b > 35) & (r - b > 28) & (r >= g) & ~((r > 200) & (g < 140) & (b < 60)) & ~((g > r) & (g > 150))      # ni le gilet orange ni le gilet vert fluo
                lum = (0.3 * r + 0.59 * g + 0.11 * b) / 215.0; k = np.clip(0.62 + 0.55 * lum, 0.5, 1.12)[..., None]
                a[lo, :3] = np.clip(np.array(SAC_J)[None, :] * k[lo], 0, 255)
                cy = int(ys.mean()); band = lo & (np.abs(np.arange(a.shape[0])[:, None] - cy) < max(1, (ys.max() - ys.min()) // 14)); a[band, 0], a[band, 1], a[band, 2] = SAC_J2
            spr = Image.fromarray(a, 'RGBA')
        if mir: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        x, y = P(u, v, 0); x0, y0 = round(x - ax), round(y - ay)
        ov = Image.new('RGBA', (int(0.62 * KX * S * 2) + 6, int(0.62 * KX * S) + 6), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse([2, 2, ov.width - 3, ov.height - 3], fill=(0, 0, 0, 62)); ov = ov.filter(ImageFilter.GaussianBlur(2 * S))
        self.im.alpha_composite(ov, (int(x - ov.width / 2 + 0.25 * KX * S), int(y - ov.height / 2)))
        self.im.alpha_composite(spr, (x0, y0))
        al = np.asarray(spr.getchannel('A')); ys, xs = np.nonzero(al >= 128)
        self.suivi.append(dict(type='humain', idx=len(self.humains), x0=x0, y0=y0, rgb=np.asarray(spr.convert('RGB')), al=al >= 250))
        self.humains.append(dict(u=round(u, 2), v=round(v, 2), nom=nom, pose=pose, haut_px=round((ay - ys.min()) / S, 1), bbox=[x0 // S, y0 // S, spr.width // S, spr.height // S], sac=bool(sac)))

    def texte_fv(self, txt, u0, u1, z0, z1, v, col, fond=None, taille=0.6):
        """Texte collé sur une face tournée vers +v (cisaillée comme la face : pente 1/2)."""
        w = int((u1 - u0) * KX * S); h = int((z1 - z0) * KZ * S); t = Image.new('RGBA', (w, h), fond or (0, 0, 0, 0))
        f = ImageFont.truetype(FONT, max(6, int(h * taille))); dr = ImageDraw.Draw(t); bb = dr.textbbox((0, 0), txt, font=f); dr.text(((w - (bb[2] - bb[0])) / 2 - bb[0], (h - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=col)
        o = t.transform((w, h + int(0.5 * w) + 2), Image.AFFINE, (1, 0, 0, -0.5, 1, 0), resample=Image.BILINEAR); x, y = P(u0, v, z1); self.im.alpha_composite(o, (int(x), int(y)))

    def mangeoire_ronde(self, u, v, ech=ECH_MANGEOIRE_INT):
        """Mangeoire ronde jaune (le MÊME objet dessiné que l'extérieur v6, objets_nets.mangeoire) posée au sol, avec ombre."""
        R = ON6.mangeoire_ech(self.cam, u, v, ech); spr, (ax, ay) = R.sprite(); x, y = P(u, v, 0)
        ov = Image.new('RGBA', (int(0.9 * KX * S * 2), int(0.9 * KX * S)), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse([2, 2, ov.width - 3, ov.height - 3], fill=(0, 0, 0, 70)); ov = ov.filter(ImageFilter.GaussianBlur(1.5 * S))
        self.im.alpha_composite(ov, (int(x - ov.width / 2 + 0.2 * KX * S), int(y - ov.height / 2 + 0.05 * KX * S))); self.im.alpha_composite(spr, (round(x - ax), round(y - ay)))
        self.feeders.append(dict(type='mangeoire_ronde', u=round(u, 2), v=round(v, 2), r_m=round(1.15 * ech, 2)))

    def egg(self, x, y, rnd):
        ew = OEUF_PX * S; eh = ew * 0.82; c = (251, 249, 240) if rnd.random() < 0.55 else (206, 152, 100)
        self.d.ellipse([x - ew / 2, y - eh / 2, x + ew / 2, y + eh / 2], fill=c, outline=sh(c, 0.6), width=max(1, S // 2)); self.d.ellipse([x - ew * 0.3, y - eh * 0.34, x - ew * 0.02, y - eh * 0.06], fill=sh(c, 1.08) if c[0] < 250 else (255, 255, 255)); self.eggs += 1


# ---------------------------------------------------------------- scène
Y_LITIERE = 12.5                                   # fin de la litière (v) ; couloir béton ensuite
RANGS = [dict(nom='A', vb=0.6, nt=3, D=3.4, recul=[0.0, 0.9, 2.2], mods=[(2.5, 12.0), (14.0, 26.0), (28.0, 37.0)]),
         dict(nom='B', vb=4.6, nt=3, D=3.4, recul=[0.0, 0.9, 2.2], mods=[(2.5, 13.0), (15.0, 26.0), (28.0, 37.0)]),
         dict(nom='C', vb=8.6, nt=2, D=2.9, recul=[0.0, 1.6], mods=[(2.5, 10.5), (12.5, 24.0), (26.0, 37.0)])]
VARIANTES = {                                      # remplissage par étage (0 = vide), nids, tapis, grillage : chaque module est DIFFÉRENT
    'A1': dict(teinte=1.0, sale=0.8, fill=(0.8, 0.7, 0.9), nid_p=0.85, nid='bois', belt='plein', mesh='sombre', rideaux=0.33, pas=2.4),
    'A2': dict(teinte=1.12, sale=1.4, fill=(0.55, 0.9, 0.6), nid_p=0.7, nid='gris', belt='demi', mesh='galva', rideaux=0.5, pas=3.0),
    'A3': dict(teinte=0.9, sale=0.5, fill=(1.0, 0.5, 0.8), nid_p=0.95, nid='bois', belt='vide', mesh='sombre', rideaux=0.2, pas=2.0),
    'B1': dict(teinte=1.05, sale=1.0, fill=(0.7, 0.8, 0.0), nid_p=0.6, nid='vert', belt='plein', mesh='galva', rideaux=0.25, pas=2.6, maintenance=True),
    'B2': dict(teinte=0.95, sale=1.6, fill=(0.9, 0.6, 0.7), nid_p=0.9, nid='bois', belt='vide', mesh='sombre', rideaux=0.4, pas=2.2),
    'B3': dict(teinte=1.15, sale=0.7, fill=(0.6, 1.0, 0.5), nid_p=0.75, nid='gris', belt='plein', mesh='galva', rideaux=0.15, pas=3.0),
    'C1': dict(teinte=0.92, sale=1.2, fill=(1.0, 0.7), nid_p=0.8, nid='vert', belt='demi', mesh='sombre', rideaux=0.3, pas=2.5),
    'C2': dict(teinte=1.08, sale=0.6, fill=(0.6, 0.9), nid_p=0.9, nid='bois', belt='plein', mesh='galva', rideaux=0.5, pas=2.1),
    'C3': dict(teinte=1.0, sale=1.5, fill=(0.85, 0.55), nid_p=0.7, nid='gris', belt='vide', mesh='sombre', rideaux=0.2, pas=2.8)}
NIDS = {'bois': ((200, 152, 96), (58, 36, 22)), 'gris': ((172, 178, 184), (46, 50, 56)), 'vert': ((132, 164, 134), (34, 52, 40))}
MESHES = {'sombre': ((62, 66, 72), (118, 124, 132)), 'galva': ((104, 110, 116), (176, 182, 190))}
DENS = (1.3, 1.0, 1.4)                             # poules par mètre et par étage (avant coefficient de remplissage)


def paille_et_beton(sc, rnd):
    """Matière du sol : brins de paille (clairs / sombres, dans le sens du bâtiment), crottes, plumes ; béton taché, traces de roues."""
    d = sc.d; LIT = (196, 168, 108)
    for _ in range(9000):
        u = rnd.uniform(0.2, 39.8); v = rnd.uniform(0.2, Y_LITIERE - 0.1); x, y = P(u, v); a = rnd.uniform(-0.5, 0.5) if rnd.random() < 0.6 else rnd.uniform(0, math.pi); ln = rnd.uniform(0.15, 0.42) * KX * S
        f = rnd.choice((0.8, 0.88, 0.94, 1.08, 1.16, 1.24)); d.line([(x, y), (x + ln * math.cos(a), y + ln * math.sin(a) * 0.5)], fill=sh(LIT, f), width=max(1, S // 2 + (1 if rnd.random() < 0.2 else 0)))
    for _ in range(260):                                                                    # crottes sombres
        u = rnd.uniform(0.3, 39.7); v = rnd.uniform(0.3, Y_LITIERE - 0.1); x, y = P(u, v); r = rnd.uniform(0.8, 1.7) * S; d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=(92 + rnd.randint(0, 20), 74 + rnd.randint(0, 14), 52))
    BET = (168, 166, 158)
    ma = Image.new('L', (W * S, H * S), 0); dm = ImageDraw.Draw(ma)
    for _ in range(36):                                                                      # taches d'huile / de poussière sur le béton (floues, irrégulières)
        u = rnd.uniform(0.5, 39.5); v = rnd.uniform(Y_LITIERE + 0.15, 13.85)
        for _k in range(rnd.randint(2, 4)): x, y = P(u + rnd.uniform(-0.5, 0.5), v + rnd.uniform(-0.12, 0.12)); r = rnd.uniform(4, 14) * S; dm.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=rnd.randint(40, 90))
    ma = ma.filter(ImageFilter.GaussianBlur(5 * S)); base_a = np.asarray(sc.im.getchannel('A')) > 250; ma = Image.fromarray((np.asarray(ma) * base_a).astype(np.uint8)); tc = Image.new('RGBA', ma.size, (70, 68, 62, 0)); tc.putalpha(ma); sc.im.alpha_composite(tc); sc.d = ImageDraw.Draw(sc.im); d = sc.d
    for vv in (12.95, 13.3):                                                                 # traces de roues du chariot
        d.line([P(0.8, vv), P(39.5, vv)], fill=sh(BET, 0.9), width=S)
    EP = (186, 190, 192)
    for _ in range(26):
        u = rnd.uniform(40.3, 51.7); v = rnd.uniform(0.2, 13.8); x, y = P(u, v); r = rnd.uniform(5, 16) * S; d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], fill=sh(EP, rnd.uniform(0.9, 0.96)))


def construire(graine=21, ignore=None):
    sc = Scene3(graine); sc.ignore = set(ignore or []); d = sc.d; rnd = sc.rnd; sc.sombre = []
    CREME = (234, 228, 210); BETON = (168, 166, 158); EPOXY = (186, 190, 192); LITIERE = (196, 168, 108); ACIER = (150, 156, 162); BOIS = (200, 152, 96)
    # ---- dalle et sol
    sol_p = lambda u0, u1, v0, v1: [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
    sc.remplir(sol_p(0, 40, 0, Y_LITIERE), LITIERE, amp=13)
    sc.remplir(sol_p(0, 40, Y_LITIERE, 14), BETON, amp=6)
    sc.remplir(sol_p(40, 52, 0, 14), EPOXY, amp=4)
    for uu in range(8, 40, 8): d.line([P(uu, Y_LITIERE), P(uu, 14)], fill=sh(BETON, 0.82), width=S)                    # joints de dilatation du couloir béton
    d.line([P(0, Y_LITIERE), P(40, Y_LITIERE)], fill=sh(BETON, 0.75), width=2 * S)
    paille_et_beton(sc, random.Random(graine + 5))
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

    # salissures des murs : coulures verticales sous les volets, bas de mur sali
    wr = random.Random(graine + 9)
    for uc in np.arange(3.0, L - 2, 4.5):
        for _ in range(6):
            uu = uc + wr.uniform(-0.8, 0.8); d.line([P(uu, 0, 2.7), P(uu, 0, 2.7 - wr.uniform(0.3, 1.1))], fill=(214, 206, 186), width=max(1, S // 2))
    for _ in range(260):
        uu = wr.uniform(0.1, L - 0.1); h0 = wr.uniform(0.45, 1.3); d.line([P(uu, 0, 0.45), P(uu, 0, 0.45 + h0)], fill=sh(CREME, wr.uniform(0.86, 0.95)), width=max(1, S // 2))

    # ---- volières : 3 rangées (A, B : 3 étages ; C : 2 étages) x 3 modules, tous différents
    zts = [Z1, Z2, Z3]
    DECK = (84, 94, 90); DECK_L = (112, 124, 118)

    def deck(u0, u1, v0, v1, z, rg=None, teinte=1.0, sale=1.0):
        dk = tuple(int(c * teinte) for c in DECK); sc.top(z, u0, u1, v0, v1, dk, sh(dk, 0.6))
        for uu in np.arange(u0 + 0.15, u1, 0.15): d.line([P(uu, v0, z), P(uu, v1, z)], fill=sh(DECK_L, teinte) if int(uu / 0.15) % 3 == 0 else sh(dk, 1.12), width=1)
        if rg is not None:                                                                  # salissures propres à chaque plancher (fientes, litière, plumes) : deux modules ne se ressemblent jamais au pixel près
            for _ in range(int((u1 - u0) * (v1 - v0) * 5 * sale)):
                x, y = P(rg.uniform(u0 + 0.1, u1 - 0.1), rg.uniform(v0 + 0.05, v1 - 0.05), z); r = rg.uniform(0.7, 2.4) * S; f = rg.choice((0.72, 0.8, 0.88, 1.15, 1.28)); d.ellipse([x - r * 1.6, y - r * 0.7, x + r * 1.6, y + r * 0.7], fill=sh(dk, f))

    def mesh_v(v, u0, u1, z0, z1, mc):
        sc.fv(v, u0, u1, z0, z1, mc[0], (200, 206, 212))
        for uu in np.arange(u0 + 0.1, u1, 0.12): d.line([P(uu, v, z0 + 0.02), P(uu, v, z1 - 0.02)], fill=mc[1], width=1)

    def mesh_u(u, v0, v1, z0, z1, mc):
        sc.fu(u, v0, v1, z0, z1, sh(mc[0], 0.9), (170, 176, 184))
        for vv in np.arange(v0 + 0.1, v1, 0.12): d.line([P(u, vv, z0 + 0.02), P(u, vv, z1 - 0.02)], fill=sh(mc[1], 0.85), width=1)

    def poules_zone(u0, u1, v0, v1, z, n, mix, poses, rects, rg):
        """n poules dans la zone, emprises d'écran disjointes (pas de recouvrement)."""
        pos = []; essais = 0
        if v1 <= v0 + 0.05: return 0
        while len(pos) < n and essais < n * 60 + 20:
            essais += 1; u, v = rg.uniform(u0, u1), rg.uniform(v0, v1); x, y = P(u, v, z)
            if any(abs(x - a) < 0.44 * KX * S and abs(y - b) < 0.28 * KX * S for a, b in rects): continue
            rects.append((x, y)); pos.append((u, v))
        for (u, v) in sorted(pos, key=lambda p: p[0] + p[1]):
            esp = 'blanche' if rg.random() < mix else 'brune'; sc.poule(u, v, z, esp, rg.choice(poses), rg.random() < 0.5)
        return len(pos)

    def belt_seg(u0, u1, v0, v1, z, mode, rg, direction='u', fleches=True, pas_oeuf=0.4):
        """Tapis à œufs beige (rebords gris, flèches de sens) ; mode 'plein' / 'demi' / 'vide' ; les ŒUFS font OEUF_PX px (lisibles)."""
        sc.top(z, u0, u1, v0, v1, BELT, sh(BELT, 0.55)); sc.fv(v1, u0, u1, z - 0.04, z, sh(ACIER, 0.9)); sc.fu(u1, v0, v1, z - 0.04, z, sh(ACIER, 0.7))
        p_ = {'plein': 0.92, 'demi': 0.42, 'vide': 0.0}[mode]
        if direction == 'u':
            vm = (v0 + v1) / 2
            for uu in np.arange(u0 + 0.4, u1 - 0.2, 0.5): d.line([P(uu, v0 + 0.04, z), P(uu, v1 - 0.04, z)], fill=sh(BELT, 0.93), width=1)
            if fleches:
                for uu in np.arange(u0 + 1.0, u1 - 0.5, 3.0): d.polygon([P(uu - 0.22, vm - 0.12, z), P(uu + 0.12, vm, z), P(uu - 0.22, vm + 0.12, z), P(uu - 0.1, vm, z)], fill=(150, 126, 70))
            for uu in np.arange(u0 + 0.25, u1 - 0.2, pas_oeuf):
                if rg.random() < p_: x, y = P(uu + rg.uniform(-0.08, 0.08), vm + rg.uniform(-(v1 - v0) * 0.18, (v1 - v0) * 0.18), z); sc.egg(x, y, rg)
        else:
            um = (u0 + u1) / 2
            for vv in np.arange(v0 + 0.4, v1 - 0.2, 0.5): d.line([P(u0 + 0.04, vv, z), P(u1 - 0.04, vv, z)], fill=sh(BELT, 0.93), width=1)
            if fleches:
                for vv in np.arange(v0 + 1.0, v1 - 0.5, 3.0): d.polygon([P(um - 0.12, vv - 0.22, z), P(um, vv + 0.12, z), P(um + 0.12, vv - 0.22, z), P(um, vv - 0.1, z)], fill=(150, 126, 70))
            for vv in np.arange(v0 + 0.25, v1 - 0.2, pas_oeuf):
                if rg.random() < p_: x, y = P(um + rg.uniform(-(u1 - u0) * 0.15, (u1 - u0) * 0.15), vv + rg.uniform(-0.06, 0.06), z); sc.egg(x, y, rg)
        sc.belts.append(dict(u0=u0, u1=u1, v0=v0, v1=v1, z=z, dir=direction, mode=mode))

    def nid_face(vf, u0, u1, z0, z1, p_nid, style, rideaux, rects, rg, nom):
        """Face des nids : panneau (bois / plastique gris / vert), ouvertures sombres, poule qui pond DANS le nid (seuil qui la cache à mi-corps), rideaux rouille."""
        col, ouv = NIDS[style]; sc.fv(vf, u0, u1, z0, z1, sh(col, 0.9), sh(col, 0.5)); pas = 0.6; n_nids = 0; n_p = 0
        for uc in np.arange(u0 + 0.35, u1 - 0.3, pas):
            sc.fv(vf, uc - 0.2, uc + 0.2, z0 + 0.07, z1 - 0.07, ouv, sh(col, 0.6)); n_nids += 1
            if rg.random() < p_nid:
                esp = 'blanche' if rg.random() < 0.5 else 'brune'; sc.poule(uc, vf - 0.14, z0 + 0.13, esp, 1, rg.random() < 0.5, ombre=False, nid=True); rects.append(P(uc, vf - 0.14, z0 + 0.13)); n_p += 1
                sc.fv(vf, uc - 0.2, uc + 0.2, z0 + 0.07, z0 + 0.2, sh(col, 0.82), sh(col, 0.5))
            elif rg.random() < rideaux: sc.poly([P(uc - 0.2, vf, z1 - 0.07), P(uc + 0.2, vf, z1 - 0.07), P(uc + 0.2, vf, z0 + 0.3), P(uc - 0.2, vf, z0 + 0.3)], (176, 84, 52), (120, 56, 34))
        sc.fv(vf, u0, u1, z1 - 0.04, z1, (208, 214, 220)); sc.nids_poules += n_p
        return n_nids, n_p

    def trough(u0, u1, vf, z, larg=0.26):
        """Auge à chaîne JAUNE (même teinte que les mangeoires de l'extérieur), par tronçons."""
        for (a, b) in [(x, min(x + 1.5, u1)) for x in np.arange(u0, u1 - 0.2, 1.55)]:
            sc.fv(vf, a, b, z, z + 0.15, JAUNE, sh(JAUNE, 0.5)); sc.top(z + 0.15, a, b, vf - larg, vf, JAUNE_CLAIR, sh(JAUNE, 0.5)); sc.top(z + 0.15, a + 0.03, b - 0.03, vf - larg + 0.05, vf - 0.05, sh(JAUNE, 0.55))
            sc.fu(b, vf - larg, vf, z, z + 0.15, sh(JAUNE, 0.68), sh(JAUNE, 0.5))
        sc.feeders.append(dict(type='auge_chaine', u0=u0, u1=u1, v=vf, z=z))

    def pipe_abreuvoir(u0, u1, v, z):
        sc.top(z, u0, u1, v - 0.045, v + 0.045, BLEU_AB, sh(BLEU_AB, 0.5)); sc.fv(v + 0.045, u0, u1, z - 0.09, z, sh(BLEU_AB, 0.8))
        for uu in np.arange(u0 + 0.3, u1 - 0.1, 0.3): d.line([P(uu, v, z - 0.01), P(uu, v + 0.02, z - 0.16)], fill=(236, 240, 246), width=S); x_, y_ = P(uu, v + 0.02, z - 0.16); d.ellipse([x_ - 1.5 * S, y_ - 1.5 * S, x_ + 1.5 * S, y_ + 1.5 * S], fill=(200, 224, 250))
        sc.drinkers.append(dict(type='ligne_tetines', u0=u0, u1=u1, v=v, z=z))

    stats = dict(par_rang={}); axes = {}; sc.rangs_meta = []
    for ri, R in enumerate(RANGS):
        nom_r, vb, nt, D, recul = R['nom'], R['vb'], R['nt'], R['D'], R['recul']; zt = zts[:nt]; vfs = [vb + D - r for r in recul]; kn = nt - 1
        bw = 0.55 if nt == 3 else 0.6; zbelt = zt[kn - 1] + 0.03; vc = vfs[kn] + 0.02 + bw / 2; axes[nom_r] = dict(vc=vc, bw=bw, zbelt=zbelt, vb=vb, D=D, nt=nt, vfs=vfs)
        for mi, (u0, u1) in enumerate(R['mods']):
            var = VARIANTES[f'{nom_r}{mi + 1}']
            def dessine_module(R=R, nom_r=nom_r, vb=vb, nt=nt, D=D, zt=zt, vfs=vfs, kn=kn, bw=bw, zbelt=zbelt, mi=mi, u0=u0, u1=u1, var=var, ri=ri):
                rg = random.Random(graine * 100 + ri * 10 + mi); mc = MESHES[var['mesh']]; mix = {'A': 0.62, 'B': 0.34, 'C': 0.5}[nom_r]; rects = []; fill = var['fill']
                for k in range(nt):                                                         # corps des étages (bas -> haut)
                    zb = 0.0 if k == 0 else zt[k - 1]; vf = vfs[k]; z = zt[k]
                    mesh_u(u1, vb, vf, zb, z, mc)
                    if k != kn: mesh_v(vf, u0, u1, zb, z, mc)
                    deck(u0, u1, vb, vf, z, rg, var['teinte'], var['sale']); d.line([P(u0, vf, z), P(u1, vf, z)], fill=(218, 222, 226), width=2 * S)
                for uu in (u0, u1):                                                          # montants d'angle
                    for vv in (vb, vfs[0]): d.line([P(uu, vv, 0), P(uu, vv, zt[0] + 0.02)], fill=(206, 212, 218), width=2 * S)
                for uu in np.arange(u0 + var['pas'], u1 - 0.8, var['pas']): d.line([P(uu, vfs[0], 0), P(uu, vfs[0], zt[0])], fill=(196, 202, 210), width=S + 1)       # poteaux intermédiaires (pas différent par module)
                nn, npn = nid_face(vfs[kn], u0, u1, zt[kn - 1], zt[kn], var['nid_p'], var['nid'], var['rideaux'], rects, rg, nom_r)
                nb = 0
                # étage 0 : auge jaune au bord avant + poules sur la bande
                trough(u0 + 0.25, u1 - 0.25, vfs[0] - 0.04, zt[0])
                zone0 = (vfs[1] + (bw + 0.1 if nt == 2 else 0.08), vfs[0] - 0.42)
                nb += poules_zone(u0 + 0.3, u1 - 0.3, zone0[0], zone0[1], zt[0], int((u1 - u0) * DENS[0] * fill[0]), mix, [1, 2, 2, 3, 2, 1], rects, rg)
                if nt == 3:                                                                   # étage 1 : tapis au pied des nids, tétines au bord, poules
                    pipe_abreuvoir(u0 + 0.3, u1 - 0.3, vfs[1] - 0.1, zt[1] + 0.3)
                    nb += poules_zone(u0 + 0.3, u1 - 0.3, vfs[2] + bw + 0.08, vfs[1] - 0.26, zt[1], int((u1 - u0) * DENS[1] * fill[1]), mix, [1, 2, 3, 2, 1], rects, rg)
                else: pipe_abreuvoir(u0 + 0.3, u1 - 0.3, vfs[0] - 0.55, zt[0] + 0.3)
                belt_seg(u0, u1, vfs[kn] + 0.02, vfs[kn] + 0.02 + bw, zbelt, var['belt'], rg)                     # tapis d'œufs au pied de la face des nids
                # étage du haut : auge au bord des nids, tétines au fond, poules
                kt = nt - 1; trough(u0 + 0.25, u1 - 0.25, vfs[kt] - 0.04, zt[kt]); pipe_abreuvoir(u0 + 0.3, u1 - 0.3, vb + 0.16, zt[kt] + 0.3)
                nb += poules_zone(u0 + 0.3, u1 - 0.3, vb + 0.3, vfs[kt] - 0.36, zt[kt], int((u1 - u0) * DENS[2 if nt == 3 else 1] * fill[nt - 1]), mix, [1, 2, 2, 3, 1, 4], rects, rg)
                for uu in (u0 + 0.9, u1 - 0.9):                                              # bande lumineuse POSÉE sur 2 pieds courts au-dessus du dernier étage (pas de barre qui flotte)
                    d.line([P(uu, vb + 0.5, zt[kt]), P(uu, vb + 0.5, zt[kt] + 0.34)], fill=(120, 126, 132), width=S + 1)
                d.polygon([P(u0 + 0.9, vb + 0.5 - 0.035, zt[kt] + 0.34), P(u1 - 0.9, vb + 0.5 - 0.035, zt[kt] + 0.34), P(u1 - 0.9, vb + 0.5 + 0.035, zt[kt] + 0.34), P(u0 + 0.9, vb + 0.5 + 0.035, zt[kt] + 0.34)], fill=(244, 246, 240), outline=(150, 156, 162))
                sc.texte_fv(f'{nom_r}{mi + 1}', u1 - 1.2, u1 - 0.2, 0.05, 0.3, vfs[0], (30, 40, 60), fond=(246, 246, 240, 255), taille=0.7)   # plaque du module
                stats['par_rang'][nom_r] = stats['par_rang'].get(nom_r, 0) + nb + npn
                sc.modules.append(dict(nom=f'{nom_r}{mi + 1}', u0=u0, u1=u1, vb=vb, vf=vfs[0], vfs=vfs, etages=nt, variante={k: v for k, v in var.items()}, poules_nids=npn, nids=nn, poules_etages=nb, ztop=zt[-1]))
            sc.ajoute((u0, u1 + 0.02, vb, vb + D, 0, zts[nt - 1] + 0.45), dessine_module, f'volière {nom_r}{mi + 1}')
    sc.stats = stats

    # ---- tapis d'œufs : ponts dans les passages + prolongements -> tapis transversal -> montée vers la calibreuse (les 3 rangées CONVERGENT)
    CX = 38.5; vA = axes['A']['vc']; Lmax = 37.0
    for ri, R in enumerate(RANGS):
        ax = axes[R['nom']]; vc, bw, zb_ = ax['vc'], ax['bw'], ax['zbelt']; mods = R['mods']; modeb = {'A': 'plein', 'B': 'plein', 'C': 'plein'}[R['nom']]
        for (m1, m2) in zip(mods[:-1], mods[1:]):
            a, b = m1[1], m2[0]
            def pont(a=a, b=b, vc=vc, bw=bw, zb_=zb_, ri=ri):
                belt_seg(a, b, vc - bw / 2, vc + bw / 2, zb_, 'demi', random.Random(graine + 70 + ri + int(a)), fleches=False)
                for k in range(2): d.line([P(a + 0.3 + k * (b - a - 0.6), vc + bw / 2 - 0.03, 0), P(a + 0.3 + k * (b - a - 0.6), vc + bw / 2 - 0.03, zb_)], fill=(170, 176, 184), width=2 * S)
            sc.ajoute((a, b, vc - bw / 2 - 0.02, vc + bw / 2 + 0.02, zb_ - 0.1, zb_ + 0.05), pont, f'pont tapis {R["nom"]}')
        if R['nom'] != 'C':
            sc.ajoute((Lmax, CX - 0.3, vc - bw / 2 - 0.02, vc + bw / 2 + 0.02, zb_ - 0.1, zb_ + 0.05), (lambda vc=vc, bw=bw, zb_=zb_, ri=ri: belt_seg(Lmax, CX - 0.3, vc - bw / 2, vc + bw / 2, zb_, 'plein', random.Random(graine + 90 + ri), pas_oeuf=0.5)), f'prolongement tapis {R["nom"]}')
        else:                                                                                   # rangée C : le tapis est plus bas (0,48 m) : petite RAMPE jusqu'au tapis transversal (1,08 m)
            def ramp(vc=vc, bw=bw, zb_=zb_):
                belt_seg(Lmax, 37.8, vc - bw / 2, vc + bw / 2, zb_, 'plein', random.Random(graine + 93), pas_oeuf=0.5)
                z2 = axes['A']['zbelt']; pts = [P(37.8, vc - bw / 2, zb_), P(CX - 0.3, vc - bw / 2, z2), P(CX - 0.3, vc + bw / 2, z2), P(37.8, vc + bw / 2, zb_)]; sc.poly(pts, sh(BELT, 0.9), sh(BELT, 0.5)); sc.fv(vc + bw / 2, 37.8, CX - 0.3, zb_ - 0.04, z2 - 0.04, sh(ACIER, 0.85))
                for k in range(3): d.line([P(37.9 + k * 0.1, vc + bw / 2, 0), P(37.9 + k * 0.1, vc + bw / 2, zb_ + 0.1 * k)], fill=(170, 176, 184), width=S)
            sc.ajoute((Lmax, CX - 0.3, vc - bw / 2 - 0.02, vc + bw / 2 + 0.02, 0.3, 1.12), ramp, 'rampe tapis C')
    def tapis_transversal():
        belt_seg(CX - 0.3, CX + 0.3, vA - 0.3, 11.05, axes['A']['zbelt'], 'plein', random.Random(graine + 95), direction='v', pas_oeuf=0.5)
        for vv in np.arange(3.0, 10.9, 2.0): d.line([P(CX + 0.18, vv, 0), P(CX + 0.18, vv, axes['A']['zbelt'])], fill=(170, 176, 184), width=2 * S)
    sc.ajoute((CX - 0.32, CX + 0.32, vA - 0.32, 11.07, 0.95, 1.12), tapis_transversal, 'tapis transversal')
    def montee():
        belt_seg(CX - 0.3, 41.0, 10.72, 11.05, axes['A']['zbelt'], 'plein', random.Random(graine + 96), pas_oeuf=0.5)
        for uu in (39.3, 40.5): d.line([P(uu, 10.9, 0), P(uu, 10.9, axes['A']['zbelt'])], fill=(170, 176, 184), width=2 * S)
    sc.ajoute((CX + 0.3, 41.0, 10.7, 11.07, 0.95, 1.12), montee, 'tapis vers calibreuse')
    sc.axes = axes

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

    # ---- chambre froide (au fond de la salle) : enseigne, afficheur, 2e porte, bandeau bleu, poignées
    def froid():
        sc.box(42.0, 50.0, 0.5, 3.2, 0.0, 2.4, (214, 222, 230), toit=(232, 238, 244)); sc.fv(3.2, 42.0, 50.0, 0.0, 2.4, (206, 214, 224), (150, 156, 164)); sc.box(46.0, 48.4, 1.0, 2.6, 2.4, 3.0, (120, 132, 146)); sc.cyl(47.2, 1.8, 3.0, 3.06, 0.7, (60, 64, 70), toit=(90, 96, 104))
        for uu in np.arange(42.0, 50.0, 1.0): d.line([P(uu, 3.2, 0), P(uu, 3.2, 2.4)], fill=(190, 198, 208), width=1)
        sc.fv(3.2, 42.0, 50.0, 1.0, 1.12, (70, 120, 180))                                                   # bandeau bleu
        sc.fv(3.2, 43.9, 45.5, 0.0, 2.05, (70, 120, 180), (240, 244, 248)); sc.fv(3.2, 44.05, 45.35, 1.0, 1.7, (190, 224, 240)); d.line([P(45.3, 3.2, 0.8), P(45.3, 3.2, 1.3)], fill=(240, 244, 248), width=2 * S)
        sc.fv(3.2, 46.3, 47.9, 0.0, 2.05, (214, 222, 232), (150, 156, 164)); d.line([P(47.1, 3.2, 0), P(47.1, 3.2, 2.05)], fill=(150, 156, 164), width=S); d.line([P(46.95, 3.2, 0.9), P(46.95, 3.2, 1.3)], fill=(90, 96, 104), width=2 * S); d.line([P(47.25, 3.2, 0.9), P(47.25, 3.2, 1.3)], fill=(90, 96, 104), width=2 * S)   # 2e porte (double battant)
        sc.fv(3.2, 43.8, 45.6, 2.08, 2.38, (30, 70, 130), (240, 244, 248)); sc.texte_fv('FROID  4 °C', 43.85, 45.55, 2.1, 2.36, 3.2, (244, 248, 252), taille=0.62)       # enseigne
        sc.fv(3.2, 45.75, 46.2, 1.35, 1.65, (24, 30, 36), (160, 166, 172)); sc.texte_fv('4.0', 45.78, 46.17, 1.37, 1.63, 3.2, (90, 240, 120), taille=0.7)            # afficheur de température
        sc.fu(50.0, 0.5, 3.2, 0.0, 2.4, (176, 184, 194))
    sc.ajoute((42.0, 50.0, 0.5, 3.2, 0, 3.1), froid, 'chambre froide')

    # ---- silo d'aliment INTÉRIEUR en tôle galvanisée (même gris que le silo de l'extérieur), vis grise venant du silo extérieur, sacs JAUNES
    SX, SV = 2.2, 12.9; SR = 0.75
    def silo_int():
        for (a, b) in ((-0.55, -0.4), (0.55, -0.4), (-0.55, 0.4), (0.55, 0.4)): d.line([P(SX + a, SV + b, 0), P(SX + a * 0.9, SV + b * 0.9, 0.95)], fill=(96, 102, 110), width=3 * S)     # 4 pieds
        cx0, cy0 = P(SX, SV, 0.95); a_ = SR * KX * math.sqrt(2) * S; b_ = a_ / 2; ox, oy = P(SX, SV, 0.42)
        d.polygon([(cx0 - a_, cy0), (cx0 + a_, cy0), (ox + 0.1 * a_, oy), (ox - 0.1 * a_, oy)], fill=sh(SILO_GRIS, 0.7), outline=sh(SILO_GRIS, 0.45))      # cône de vidange
        sc.cyl(SX, SV, 0.95, 3.3, SR, SILO_GRIS, toit=sh(SILO_GRIS, 1.12))
        for z in np.arange(1.25, 3.3, 0.3): cx, cy = P(SX, SV, z); d.arc([cx - a_, cy - b_, cx + a_, cy + b_], 0, 180, fill=sh(SILO_GRIS, 0.62), width=max(1, S // 2 + 1))
        cx1, cy1 = P(SX, SV, 3.3); ax_, ay_ = P(SX, SV, 3.9); d.polygon([(cx1 - a_, cy1), (ax_, ay_), (cx1 + a_, cy1)], fill=sh(SILO_GRIS, 0.92), outline=sh(SILO_GRIS, 0.55)); d.polygon([(cx1, cy1 + b_), (ax_, ay_), (cx1 + a_, cy1)], fill=sh(SILO_GRIS, 0.74))
        sc.thick(P(7.0, 14.4, 3.7), P(SX + 0.35, SV + 0.2, 3.55), 0.34, sh(SILO_GRIS, 0.8)); sc.thick(P(7.0, 14.4, 3.7), P(SX + 0.35, SV + 0.2, 3.55), 0.2, sh(SILO_GRIS, 1.15))              # vis sans fin du silo extérieur
        sc.thick(P(SX + 0.35, SV + 0.2, 3.55), P(SX, SV, 3.75), 0.25, sh(SILO_GRIS, 0.9))
        sc.feeders.append(dict(type='silo_galva', u=SX, v=SV, r=SR, couleur=list(SILO_GRIS)))
    sc.ajoute((SX - SR, SX + SR, SV - SR, SV + SR, 0, 3.9), silo_int, 'silo galvanisé')

    def sac_j(u, v, z, lg=0.7, la=0.4):
        sc.box(u, u + lg, v, v + la, z, z + 0.22, SAC_J, toit=sh(SAC_J, 1.1)); sc.fv(v + la, u + 0.05, u + lg - 0.05, z + 0.07, z + 0.15, SAC_J2)
    def pal_sacs():
        u, v = 4.2, 12.8
        sc.box(u, u + 1.2, v, v + 0.8, 0.0, 0.14, (176, 140, 90))
        for k in range(3):
            for (a, b) in ((0.0, 0.0), (0.6, 0.0), (0.0, 0.4), (0.6, 0.4)): sac_j(u + a, v + b, 0.14 + k * 0.2, 0.6, 0.4)
    sc.ajoute((4.2, 5.4, 12.8, 13.6, 0, 0.8), pal_sacs, 'palette de sacs d\'aliment jaunes')
    def chariot():
        u, v = 17.2, 12.8
        sc.box(u, u + 1.6, v, v + 0.8, 0.22, 0.32, (92, 98, 106)); [d.ellipse([P(u + a, v + 0.85, 0.12)[0] - 4 * S, P(u + a, v + 0.85, 0.12)[1] - 4 * S, P(u + a, v + 0.85, 0.12)[0] + 4 * S, P(u + a, v + 0.85, 0.12)[1] + 4 * S], fill=(40, 42, 46)) for a in (0.2, 1.4)]
        for (a, b, z) in ((0.05, 0.05, 0.32), (0.8, 0.05, 0.32), (0.05, 0.4, 0.32), (0.8, 0.4, 0.32), (0.3, 0.2, 0.54), (0.7, 0.2, 0.54)): sac_j(u + a, v + b, z)
        for vv in (v + 0.08, v + 0.72):
            d.line([P(u, vv, 0.32), P(u - 0.35, vv, 1.05)], fill=(92, 98, 106), width=2 * S)
        d.line([P(u - 0.35, v + 0.08, 1.05), P(u - 0.35, v + 0.72, 1.05)], fill=(92, 98, 106), width=2 * S)
    sc.ajoute((17.2, 18.8, 12.8, 13.6, 0, 0.9), chariot, 'chariot de sacs jaunes')

    # ---- mangeoires rondes jaunes au sol (le même objet dessiné que l'extérieur) sur la bande de litière devant la rangée C
    for uf in (7.0, 13.5, 20.5, 27.5, 33.5, 37.8): sc.ajoute((uf - 0.35, uf + 0.35, 12.0 - 0.35, 12.0 + 0.35, 0, 0.6), (lambda uf=uf: sc.mangeoire_ronde(uf, 12.0)), 'mangeoire ronde')

    # ---- maintenance (module B1) : échelle, caisse à outils, ouvrier
    def echelle():
        for vv in (5.75, 6.35):
            d.line([P(13.45, vv, 0), P(13.05, vv, 1.7)], fill=(196, 200, 206), width=2 * S)
        for z in np.arange(0.3, 1.6, 0.32): t = z / 1.7; u_ = 13.45 - 0.4 * t; d.line([P(u_, 5.75, z), P(u_, 6.35, z)], fill=(150, 156, 164), width=S)
        sc.box(14.0, 14.45, 7.1, 7.4, 0.0, 0.22, (200, 52, 40), toit=(224, 80, 60))
    sc.ajoute((13.0, 14.5, 5.7, 7.4, 0, 1.7), echelle, 'échelle et caisse à outils')

    # ---- ombres au sol (avant tout objet)
    for R in RANGS:
        for (u0, u1) in R['mods']: sc.ombre_sol(u0, u1, R['vb'], R['vb'] + R['D'], zts[R['nt'] - 1], 78)
    sc.ombre_sol(SX - SR, SX + SR, SV - SR, SV + SR, 3.9, 70); sc.ombre_sol(41.0, 47.5, 10.0, 11.7, 1.5, 60); sc.ombre_sol(47.8, 51.6, 9.4, 12.0, 1.0, 55); sc.ombre_sol(42.0, 50.0, 0.5, 3.2, 2.6, 60)
    for u, v in ((48.2, 4.6), (48.2, 6.5), (45.6, 4.8)): sc.ombre_sol(u, u + 1.2, v, v + 0.8, 1.0, 55)
    sc.ombre_sol(17.2, 18.8, 12.8, 13.6, 0.7, 55); sc.ombre_sol(4.2, 5.4, 12.8, 13.6, 0.8, 55); sc.ombre_sol(0.0, 0.6, 0.0, 14.0, 1.2, 35)
    for uf in (7.0, 13.5, 20.5, 27.5, 33.5, 37.8): sc.ombre_sol(uf - 0.3, uf + 0.3, 11.7, 12.3, 0.6, 40)
    lay = Image.new('L', (W * S, H * S), 0); dl = ImageDraw.Draw(lay)
    for pts, al in sc.sombre: dl.polygon(pts, fill=al)
    dl.polygon([P(0, 0), P(52, 0), P(52, 0.9), P(0, 0.9)], fill=38)                                              # contact mur / sol
    lay = lay.filter(ImageFilter.GaussianBlur(7 * S)); sh_img = Image.new('RGBA', lay.size, (20, 18, 12, 0)); sh_img.putalpha(lay)
    base_a = sc.im.getchannel('A'); sh_img.putalpha(Image.fromarray((np.asarray(lay).astype(np.float32) * (np.asarray(base_a) > 250)).astype(np.uint8))); sc.im.alpha_composite(sh_img)
    sc.d = ImageDraw.Draw(sc.im); d = sc.d

    # ---- poules au sol : bande de litière devant la rangée C (autour des mangeoires rondes), allée du pignon, passages entre modules
    rects_sol = [P(uf, 12.0) for uf in (7.0, 13.5, 20.5, 27.5, 33.5, 37.8)]
    def poule_sol(u, v):
        esp = 'blanche' if rnd.random() < 0.5 else 'brune'; pose = rnd.choice([1, 2, 2, 3, 3, 4]); mir = rnd.random() < 0.5
        sc.ajoute((u - 0.2, u + 0.2, v - 0.15, v + 0.15, 0, 0.4), (lambda u=u, v=v, esp=esp, pose=pose, mir=mir: sc.poule(u, v, 0.0, esp, pose, mir)), 'poule au sol')
    def semis(n, u0, u1, v0, v1, evite=None):
        k = 0; essais = 0
        while k < n and essais < 4000:
            essais += 1; u = rnd.uniform(u0, u1); v = rnd.uniform(v0, v1); x, y = P(u, v, 0)
            if any(abs(x - a) < 0.5 * KX * S and abs(y - b) < 0.3 * KX * S for a, b in rects_sol): continue
            if evite and evite(u, v): continue
            rects_sol.append((x, y)); poule_sol(u, v); k += 1
    ev_chariot = lambda u, v: (16.5 < u < 19.6 and v > 12.4) or (u < 6.5 and v > 12.4)
    semis(26, 5.0, 38.0, 11.65, 12.4, ev_chariot)
    semis(14, 0.6, 2.2, 1.0, 11.0)
    for R in RANGS[:2]:
        for (m1, m2) in zip(R['mods'][:-1], R['mods'][1:]): semis(3, m1[1] + 0.3, m2[0] - 0.3, R['vb'] + 0.4, R['vb'] + R['D'] - 0.3)

    # ---- ouvriers (sprites propres, échelle réelle 1,75 m)
    def hum(u, v, nom, pose, mir=False, sac=False):
        sc.ajoute((u - 0.3, u + 0.3, v - 0.3, v + 0.3, 0, 1.8), (lambda: sc.humain(u, v, nom, pose, mir, sac)), f'ouvrier {pose}')
    hum(44.0, 12.6, 'h1', 'machine', True)                  # opérateur de la calibreuse (pupitre)
    hum(49.7, 8.7, 'f1', 'porte_carton', True)               # emballeuse derrière la table
    hum(49.7, 12.8, 'f2', 'porte_carton')                    # emballeuse devant la table
    hum(46.5, 7.4, 'gilet_orange', 'porte_carton')           # emporte un carton vers les palettes
    hum(16.15, 13.25, 'gilet_bleu', 'marche', True)          # POUSSE le chariot de sacs jaunes (tourné vers +u)
    hum(3.5, 13.5, 'h3', 'porte_carton', False, True)        # PORTE un sac jaune du silo
    hum(24.0, 13.1, 'f3', 'porte_carton', True, True)        # PORTE un sac jaune vers les mangeoires rondes
    hum(14.4, 6.7, 'h2', 'debout')                           # maintenance du module B1 (échelle, caisse à outils)
    return sc


def rendre(graine=21, ignore=None):
    sc = construire(graine, ignore); sc.ordre = sc.dessine_items()
    return sc                                                 # plus de tirants ni de barres LED suspendues : rien ne flotte


def matiere(fin, graine=7):
    """Matière / lumière appliquées à l'image finale : grain multi-échelle, dégradé de lumière (plus clair à gauche), ombre de contact (creux plus sombres que leur entourage), vignette douce."""
    a = np.asarray(fin).astype(np.float32); rgb = a[..., :3]; rng = np.random.default_rng(graine); h, w = rgb.shape[:2]
    def nz(sig, amp):
        g = ndi.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), sig); return g / (g.std() + 1e-6) * amp
    n = nz(0.7, 0.020) + nz(3, 0.016) + nz(14, 0.020) + nz(60, 0.028)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32) / w, np.arange(h, dtype=np.float32) / h)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32); cav = np.clip((ndi.gaussian_filter(lum, 3.5) - lum) / 70.0, 0, 0.45)
    ecl = 1.07 - 0.12 * X - 0.05 * Y + 0.03 * np.sin(X * 9.0) * 0.5
    out = rgb * ((1 + n) * ecl * (1 - 0.6 * cav))[..., None]
    out = np.clip(out, 0, 255); a[..., :3] = out
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def visibilites(sc):
    return SI2.visibilites(sc)


def finaliser(sc, sortie, nom='ferme_poulets_int_v3'):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True); visibilites(sc)
    fin = sc.im.resize((W, H), Image.LANCZOS); fin.save(os.path.join(sortie, '_meta', nom + '_sans_grain.png')); fin = matiere(fin); fin.save(os.path.join(sortie, nom + '.png'))
    meta = dict(nom=nom, taille=[W, H], kx_px_par_m=KX, kz_px_par_m=round(KZ, 2), batiment=dict(L=L, W=WB, egout=EG, faite=FA), poules=sc.hens, humains=sc.humains, oeufs=sc.eggs, oeuf_px=OEUF_PX, objets=sc.ordre, tapis=sc.belts, mangeoires=sc.feeders, abreuvoirs=sc.drinkers, rangs=sc.stats,
                modules=sc.modules, poules_nids=sc.nids_poules, axes=sc.axes, silo_gris=list(SILO_GRIS))
    json.dump(meta, open(os.path.join(sortie, '_meta', nom + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return fin, meta


if __name__ == '__main__':
    out = os.path.join(FP.T, 'cand', 'poulets_int3'); sc = rendre(); visibilites(sc)
    cachees = [(h['u'], h['v'], h['z']) for h in sc.hens if h.get('visible', 1) < 0.6 and not h.get('nid')]
    sc = rendre(ignore=cachees); fin, meta = finaliser(sc, out); print('poules retirées (cachées derrière un volume) :', len(cachees))
    print('poules', len(meta['poules']), 'dans les nids', meta['poules_nids'], 'humains', len(meta['humains']), 'oeufs', meta['oeufs'], 'visibles', sum(1 for h in meta['poules'] if h.get('visible', 0) >= 0.6))
