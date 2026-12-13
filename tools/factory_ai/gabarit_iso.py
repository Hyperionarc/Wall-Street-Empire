#!/usr/bin/env python3
"""Gabarit 3D à la projection EXACTE du jeu (Pillow/numpy, sans Blender : Blender n'est pas installé sous Linux).

Projection du jeu, lue dans contrat_jeu.json (extrait de game.template.html : `iso = (x, y) => ({ x: (x - y) * TW / 2, y: (x + y) * TH / 2 })`) :
  - pente des arêtes du sol = TH / TW = 0,5 (losange 2:1) ;
  - une case = losange de 132 x 66 px au zoom de base ; une parcelle n x m cases = losange de (n + m) * 66 px de large ;
  - métrage : 1 case = 10 m (INTEGRATION_CLOUD / REGLES_PROMPT p5 ; FARM_M = 8,5 px par mètre de haut ~ 80,8 / 10 pour une caméra de 30 degrés) ;
    un mètre de hauteur = 8,08 px au zoom de base, soit 0,0612 x largeur d'une case.
Repère de scène (mètres) : u le long de l'axe x du jeu (vers le bas-droite de l'écran), v le long de l'axe y (vers le bas-gauche), z vers le haut.
Sol à ZÉRO épaisseur : le losange s'arrête net, aucun flanc de terre.
"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw

from contrat import TW, TH, PENTE as PENTE_JEU, CASE_M, HPM as HPM_JEU   # toutes les constantes viennent du contrat (contrat_jeu.json)
SS = 2                              # sur-échantillonnage du gabarit


class Cam:
    """Caméra du jeu pour une parcelle de nu x nv cases, rendue sur un canevas W x H avec une case de `wc` px de large."""

    def __init__(self, nu, nv, wc, W, H, marge_haut=None, marge_bas=24):
        self.nu, self.nv, self.wc, self.W, self.H = nu, nv, wc, W, H
        self.Lu, self.Lv = nu * CASE_M, nv * CASE_M
        self.kx = wc / (2 * CASE_M)          # px horizontaux par mètre de (u - v)
        self.ky = self.kx / 2                # px verticaux par mètre de (u + v)  -> pente 0,5
        self.kz = wc * HPM_JEU / TW          # px par mètre de hauteur (0,0612 x wc)
        larg = (nu + nv) * wc / 2
        haut = (nu + nv) * wc / 4
        self.ox = W / 2 + (nv - nu) * wc / 4                     # x du point (u = 0, v = 0)
        top_y = (H - marge_bas - haut) if marge_haut is None else marge_haut
        self.oy = top_y                                          # y du sommet haut du losange
        self.larg, self.haut = larg, haut

    def p(self, u, v, z=0.0):
        return (self.ox + (u - v) * self.kx, self.oy + (u + v) * self.ky - z * self.kz)

    def losange(self):
        return [self.p(0, 0), self.p(self.Lu, 0), self.p(self.Lu, self.Lv), self.p(0, self.Lv)]


def ombre(c, f):
    return tuple(max(0, min(255, int(x * f))) for x in c)


class Scene:
    def __init__(self, cam, fond=(255, 255, 255), sol=(124, 147, 60)):
        self.cam, self.fond, self.sol = cam, fond, sol
        self.plats = []     # (u0, v0, u1, v1, couleur, nom)
        self.objs = []      # (profondeur, fonction de dessin)
        self.zones = {}     # nom -> liste de polygones (u,v) : zones de sol libre / exclues

    # ---- sol plat (z = 0)
    def plat(self, u0, v0, u1, v1, col, nom=None):
        self.plats.append((u0, v0, u1, v1, col, nom))

    def _poly(self, d, pts, fill, outline=None):
        d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)
        if outline:
            d.line([(x * SS, y * SS) for x, y in pts + [pts[0]]], fill=outline, width=SS)

    # ---- volumes
    def boite(self, u0, v0, u1, v1, z0, z1, col, toit=None):
        c = self.cam; col_l, col_r = ombre(col, 1.0), ombre(col, 0.72)
        toit = toit or ombre(col, 1.18)

        def dessin(d):
            P = c.p
            self._poly(d, [P(u0, v1, z0), P(u1, v1, z0), P(u1, v1, z1), P(u0, v1, z1)], col_l)      # face +v (bas-gauche)
            self._poly(d, [P(u1, v0, z0), P(u1, v1, z0), P(u1, v1, z1), P(u1, v0, z1)], col_r)      # face +u (bas-droite)
            self._poly(d, [P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)], toit)       # dessus
        self.objs.append(((u0 + u1 + v0 + v1) / 2 + 0.001 * z1, dessin))

    def batiment(self, u0, v0, u1, v1, h_egout, h_faite, mur, toit, axe='u'):
        """Long bâtiment à toit à deux pans. axe = sens du faîtage."""
        c = self.cam; P = c.p
        m_l, m_r = ombre(mur, 1.0), ombre(mur, 0.72)
        t_l, t_r = ombre(toit, 1.15), ombre(toit, 0.8)

        def dessin(d):
            if axe == 'u':
                vm = (v0 + v1) / 2
                self._poly(d, [P(u0, v1, 0), P(u1, v1, 0), P(u1, v1, h_egout), P(u0, v1, h_egout)], m_l)          # long pan +v
                self._poly(d, [P(u1, v0, 0), P(u1, v1, 0), P(u1, v1, h_egout), P(u1, vm, h_faite), P(u1, v0, h_egout)], m_r)  # pignon +u
                self._poly(d, [P(u0, v0, h_egout), P(u1, v0, h_egout), P(u1, vm, h_faite), P(u0, vm, h_faite)], t_r)  # pan arrière
                self._poly(d, [P(u0, vm, h_faite), P(u1, vm, h_faite), P(u1, v1, h_egout), P(u0, v1, h_egout)], t_l)  # pan avant
            else:
                um = (u0 + u1) / 2
                self._poly(d, [P(u0, v1, 0), P(u1, v1, 0), P(u1, v1, h_egout), P(um, v1, h_faite), P(u0, v1, h_egout)], m_l)  # pignon +v
                self._poly(d, [P(u1, v0, 0), P(u1, v1, 0), P(u1, v1, h_egout), P(u1, v0, h_egout)], m_r)
                self._poly(d, [P(u0, v0, h_egout), P(um, v0, h_faite), P(um, v1, h_faite), P(u0, v1, h_egout)], t_l)
                self._poly(d, [P(um, v0, h_faite), P(u1, v0, h_egout), P(u1, v1, h_egout), P(um, v1, h_faite)], t_r)
        self.objs.append(((u0 + u1 + v0 + v1) / 2 + 0.001 * h_faite, dessin))

    def cylindre(self, uc, vc, r, h, col, cone=0.0):
        c = self.cam

        def dessin(d):
            n = 40
            bas = [c.p(uc + r * math.cos(a), vc + r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
            haut = [c.p(uc + r * math.cos(a), vc + r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
            # contour latéral = enveloppe des deux ellipses
            xs0 = min(p[0] for p in bas); xs1 = max(p[0] for p in bas)
            pts = [p for p in bas if p[1] >= c.p(uc, vc, 0)[1]] + [p for p in haut]
            body = [(xs0, c.p(uc, vc, 0)[1]), (xs0, c.p(uc, vc, h)[1]), (xs1, c.p(uc, vc, h)[1]), (xs1, c.p(uc, vc, 0)[1])]
            self._poly(d, body, ombre(col, 0.9))
            self._poly(d, [p for p in bas if p[1] >= c.p(uc, vc, 0)[1]], ombre(col, 0.9))
            self._poly(d, haut, ombre(col, 1.15))
            if cone:
                self._poly(d, [c.p(uc + r * math.cos(a), vc + r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], ombre(col, 1.1))
        self.objs.append((uc + vc + 0.001 * h, dessin))

    def poly3d(self, pts3, col, prof):
        """Polygone quelconque (u, v, z) : pales, panneaux."""
        c = self.cam
        self.objs.append((prof, lambda d: self._poly(d, [c.p(*q) for q in pts3], col)))

    def barriere(self, pts, h=1.2, col=(150, 150, 150)):
        """Clôture : polyligne (u, v) de poteaux et lisses, épaisseur ~ 0."""
        c = self.cam

        def dessin(d):
            for (a, b) in zip(pts[:-1], pts[1:]):
                for z in (h * 0.35, h):
                    d.line([(x * SS, y * SS) for x, y in (c.p(a[0], a[1], z), c.p(b[0], b[1], z))], fill=col + (255,), width=SS * 2)
                n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.5))
                for k in range(n + 1):
                    u = a[0] + (b[0] - a[0]) * k / n; v = a[1] + (b[1] - a[1]) * k / n
                    d.line([(x * SS, y * SS) for x, y in (c.p(u, v, 0), c.p(u, v, h))], fill=ombre(col, 0.8) + (255,), width=SS * 2)
        self.objs.append((max(pts[0][0] + pts[0][1], pts[-1][0] + pts[-1][1]) - 0.5 + 0.001, dessin))

    # ---- rendu
    def rendu(self, avec_sol=True):
        c = self.cam
        im = Image.new('RGBA', (c.W * SS, c.H * SS), self.fond + (255,))
        d = ImageDraw.Draw(im)
        if avec_sol:
            self._poly(d, c.losange(), self.sol + (255,))
            for (u0, v0, u1, v1, col, nom) in self.plats:
                self._poly(d, [c.p(u0, v0), c.p(u1, v0), c.p(u1, v1), c.p(u0, v1)], col + (255,))
        for _, f in sorted(self.objs, key=lambda t: t[0]):
            f(d)
        return im.resize((c.W, c.H), Image.LANCZOS)

    def masque_volumes(self):
        """Masque des volumes seuls (sans le sol) : pour le détourage au-dessus du losange."""
        c = self.cam
        im = Image.new('RGBA', (c.W * SS, c.H * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for _, f in sorted(self.objs, key=lambda t: t[0]):
            f(d)
        return im.resize((c.W, c.H), Image.LANCZOS).getchannel('A')

    def masque_losange(self):
        c = self.cam
        m = Image.new('L', (c.W * SS, c.H * SS), 0)
        ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in c.losange()], fill=255)
        return m.resize((c.W, c.H), Image.LANCZOS)

    def poly_ecran(self, poly_uv):
        return [self.cam.p(u, v) for u, v in poly_uv]
