#!/usr/bin/env python3
"""Chaîne EXTÉRIEUR v8 « dans l'axe » : brut FLUX (gabarit scenes_laiterie_axe) -> détourage + sol + toit réparé -> abreuvoirs / pile de balles -> vaches du paddock et du couloir
-> véhicules à l'échelle (camion rigide 7,6 m) -> ouvriers 1,75 m, flexible de lait réel.   /root/imggen/venv/bin/python laiterie_axe_chaine.py --brut brut.png seed"""
import os, sys, math, random
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie_axe as SA
sys.modules['scenes_laiterie7'] = SA
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import laiterie3_chaine as C, laiterie7_chaine as L7c, scenes_pilote as SP, interieur_compose as IC
C.NOM = 'ferme_bovins_ext_v8'; SP.SCENES[C.NOM] = L7c._scene; C.D = SA.D
L7c.PILE_UV = (47.6, 44.5)
L7c.HUM_EXT = [('ouvrier_tuyau', 7.6, 56.3, False), ('ouvrier_brouette', 53.2, 48.6, False), ('ouvrier_berger', 47.0, 39.4, True)]


def tuyau_lait(im, cam):
    """Flexible de collecte : prise inox de la salle du tank (7,6 ; 53,5 ; 1,1) -> vanne arrière du camion (9,1 ; 55,0 ; 0,8)."""
    S = 6; W, H = im.size; lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda u, v, z: tuple(c * S for c in cam.p(u, v, z))
    pts = [P(7.6, 54.1, 1.1), P(7.5, 54.8, 0.5), P(7.9, 55.4, 0.2), P(8.5, 55.5, 0.3), P(9.0, 55.1, 0.75)]
    d.line(pts, fill=(22, 22, 25, 255), width=int(2.6 * S), joint='curve'); d.line(pts, fill=(70, 72, 78, 255), width=int(0.9 * S), joint='curve')
    for (u, v, z) in ((7.6, 54.1, 1.1), (9.0, 55.1, 0.75)):
        x, y = P(u, v, z); d.ellipse([x - 2.0 * S, y - 2.0 * S, x + 2.0 * S, y + 2.0 * S], fill=(205, 210, 214, 255), outline=(100, 105, 110, 255), width=int(0.5 * S))
    lay = lay.resize((W, H), Image.LANCZOS); im = im.convert('RGBA'); im.alpha_composite(lay); return im


L7c.tuyau_lait = tuyau_lait
_src = L7c.poser_humains


def poser_humains(im, cam, gen, E=None):
    im = tuyau_lait(im, cam); im = im.convert('RGBA'); sh = Image.new('L', im.size, 0); cl = Image.new('RGBA', im.size, (0, 0, 0, 0)); liste = []; out = []
    for (nom, u, v, flip) in L7c.HUM_EXT:
        r = IC.sprite_humain(cam, L7c.e_humain(nom, gen), nom, gen, flip=flip)
        if not r: print('sprite absent', nom); continue
        spr, anc = r; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, nom, u, v))
    rc = random.Random(4)
    for (u, v, th, robe) in ((48.6, 36.2, 0.0, 'holstein'),):                                           # une vache dans le couloir clôturé, en route vers le paddock
        r = IC.sprite_vache(cam, L7c.E_VACHE, th, rc, gen, robe)
        if r: spr, anc = r[0], r[1]; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, 'vache_couloir', u, v))
    for k in (0, 1, 3, 4):                                                                              # veaux devant 4 des 6 niches
        u = SA.D['niches']['u0'] + k * SA.D['niches']['pas'] + 0.8; v = SA.D['niches']['v'] + 1.7; th = rc.choice((0.0, math.pi))
        r = IC.sprite_vache(cam, 0.45, th, rc, gen, 'holstein' if k % 2 == 0 else 'pie_rousse')
        if r: spr, anc = r[0], r[1]; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, 'veau', u, v))
    for (_, spr, pos, x, y, nom, u, v) in liste: ImageDraw.Draw(sh).ellipse([x - spr.width * 0.30 + 2, y - 2, x + spr.width * 0.42 + 3, y + 3], fill=150)
    a = np.asarray(im).astype(float); sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.0))).astype(float) / 255; a[..., :3] *= (1 - 0.4 * (sm * (a[..., 3] > 200))[..., None]); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    for (_, spr, pos, x, y, nom, u, v) in sorted(liste, key=lambda t: t[0]):
        cl.alpha_composite(spr, pos); out.append(dict(nom=nom, u=u, v=v, bbox=[pos[0], pos[1], spr.width, spr.height], hauteur_px=spr.getchannel('A').getbbox()[3] - spr.getchannel('A').getbbox()[1]))
    im.alpha_composite(cl); return im, out


C.poser_humains = poser_humains; L7c.poser_humains = poser_humains

if __name__ == '__main__':
    args = sys.argv[1:]; brut = None
    if args and args[0] == '--brut': brut = args[1]; args = args[2:]
    T8 = os.path.join(ICI, 'travail', 'v8')
    for sd in args:
        sortie = os.path.join(T8, 'cand', f'laiterie_v8_ext_{sd}'); fich, M = L7c.finaliser7(int(sd), brut, sortie, graine=int(os.environ.get('GV', '31')))
        print('seed', sd, fich, 'vaches', len(M['vaches']), 'véhicules', [v['nom'] for v in M['vehicules_poses']], 'humains', len(M['humains']), flush=True)
