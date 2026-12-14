#!/usr/bin/env python3
"""Objets nets v6 : mêmes mangeoires / abreuvoirs que objets_nets.py (importés, non modifiés), avec une pose qui marche à n'importe quelle échelle d'image (ombre proportionnelle)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from objets_nets import *            # noqa
import objets_nets as _ON


def pose(im, R, cam, u, v, ombre=True, f=1.0, ech=1.0):
    """f = échelle de l'image par rapport au gabarit 1024 (2 pour l'extérieur v6)."""
    spr, (ax, ay) = R.sprite(); x, y = cam.p(u, v, 0); im = im.convert('RGBA')
    if ombre:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = 1.3 * cam.kx * 1.2 * ech
        ImageDraw.Draw(sh).ellipse([x - a * 0.7 + 4 * f, y - a * 0.26 + 2 * f, x + a * 1.05 + 4 * f, y + a * 0.30 + 3 * f], fill=(0, 0, 0, 90)); sh = sh.filter(ImageFilter.GaussianBlur(1.3 * f))
        al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
        rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.40 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA')
    im.alpha_composite(spr, (round(x - ax), round(y - ay))); return im


class CamEch:
    """Caméra qui réduit un objet d'un facteur s autour de son pied (u0, v0) : mêmes angles, même point au sol, objet s fois plus petit (rayons, hauteurs)."""
    def __init__(self, cam, s, u0, v0):
        self._c = cam; self.s = s; self.u0, self.v0 = u0, v0; self.kx = cam.kx * s; self.ky = cam.ky * s; self.kz = cam.kz * s; self.W = cam.W; self.H = cam.H

    def p(self, u, v, z=0.0):
        return self._c.p(self.u0 + (u - self.u0) * self.s, self.v0 + (v - self.v0) * self.s, z * self.s)

    def __getattr__(self, k):
        return getattr(self._c, k)


def mangeoire_ech(cam, u, v, s=0.75):
    return _ON.mangeoire(CamEch(cam, s, u, v), u, v)


def abreuvoir_ech(cam, u, v, s=0.75):
    return _ON.abreuvoir(CamEch(cam, s, u, v), u, v)
