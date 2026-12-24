#!/usr/bin/env python3
"""Chaîne EXTÉRIEUR v7 (plan large, métrique) : brut FLUX (gabarit scenes_laiterie7) -> détourage + sol + toit réparé -> pile de balles au sol, abreuvoirs -> vaches du paddock et du couloir (E = 1,0 : 2,4 m),
véhicules à l'échelle (camion 9 m), ouvriers à 1,75 m, flexible de lait réel (prise du mur -> vanne du camion).    /root/imggen/venv/bin/python laiterie7_chaine.py --brut brut.png seed"""
import os, sys, math, json, random
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import laiterie3_chaine as C
import laiterie6_chaine as C6                      # réutilise abreuvoir(), pile_au_sol(), charge5() ; ses patchs (placer2, repare_et_decor) sont REMPLACÉS ci-dessous
import scenes_laiterie7 as S7, scenes_laiterie3 as S3, scenes_pilote as SP, vaches_v3_lib as VL, interieur_compose as IC, ferme_poulets4 as FP4
C.NOM = 'ferme_bovins_ext_v7'; C.D = S7.D; C.DM = 9
VL.RX = (0.4, 0.6); VL.EXACT = 2
T7 = os.path.join(ICI, 'travail', 'v7'); RACINE = C.RACINE; SPR5 = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v5')
E_VACHE = float(os.environ.get('E_VACHE', '1.0')); H_HUM = 1.75
PILE_UV = (29.8, 50.6)
HUM_EXT = [('ouvrier_tuyau', 4.9, 46.6, False), ('ouvrier_brouette', 21.0, 49.3, False), ('ouvrier_berger', 43.9, 48.9, True)]            # chauffeur au tuyau, ouvrier aux niches, berger au portail du couloir


def _scene():
    s, m = S7.exterieur_laiterie7(); mur = S3.MUR
    meta = dict(type=S7.D['nom'], emprise=S7.D['emprise'], face_l=list(mur), face_r=[round(c * 0.72) for c in mur], hauteur_max_m=S7.STAB['faite'], zones={}, objets={}, ferme='laiterie_v7', vehicules=m['vehicules'],
                animaux=[], occulteurs=m['occulteurs'], _m=m)
    m['abreuvoirs'] = S7.D['abreuvoirs']; m['rateliers'] = S7.D['rateliers']
    return s, meta


SP.SCENES[C.NOM] = _scene


def tuyau_lait(im, cam):
    """Flexible de collecte : prise inox du mur de la laiterie (3,4 ; 45 ; 1,1) -> vanne arrière du camion (2,9 ; 48,7 ; 0,8), noir cannelé, brides inox. Dessin 6x sur-échantillonné, coordonnées monde."""
    S = 6; W, H = im.size; lay = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda u, v, z: tuple(c * S for c in cam.p(u, v, z))
    pts = [P(3.4, 45.9, 1.1), P(3.3, 46.6, 0.5), P(3.0, 47.2, 0.2), P(2.6, 47.6, 0.35), P(2.65, 47.9, 0.75)]
    d.line(pts, fill=(22, 22, 25, 255), width=int(2.6 * S), joint='curve'); d.line(pts, fill=(70, 72, 78, 255), width=int(0.9 * S), joint='curve')
    for (u, v, z) in ((3.4, 45.9, 1.1), (2.65, 47.9, 0.75)):
        x, y = P(u, v, z); d.ellipse([x - 2.0 * S, y - 2.0 * S, x + 2.0 * S, y + 2.0 * S], fill=(205, 210, 214, 255), outline=(100, 105, 110, 255), width=int(0.5 * S))
    lay = lay.resize((W, H), Image.LANCZOS); im = im.convert('RGBA'); im.alpha_composite(lay); return im


def e_humain(nom, gen):
    im, meta = gen[nom][0]; b = im.getchannel('A').getbbox(); return H_HUM * meta['kx_gen'] / (b[3] - b[1])


def poser_humains(im, cam, gen, E=None):
    im = tuyau_lait(im, cam); im = im.convert('RGBA'); sh = Image.new('L', im.size, 0); cl = Image.new('RGBA', im.size, (0, 0, 0, 0)); liste = []; out = []
    for (nom, u, v, flip) in HUM_EXT:
        r = IC.sprite_humain(cam, e_humain(nom, gen), nom, gen, flip=flip)
        if not r: print('sprite absent', nom); continue
        spr, anc = r; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, nom, u, v))
    rc = random.Random(4)
    for (u, v, th, robe) in ((44.0, 46.6, -math.pi / 2, 'holstein'),):                                           # une vache dans le couloir clôturé, en route vers la porte de l'étable
        r = IC.sprite_vache(cam, E_VACHE, th, rc, gen, robe)
        if r: spr, anc = r[0], r[1]; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, 'vache_couloir', u, v))
    for k in (0, 1, 3, 4):                                                                                      # veaux devant 4 des 6 niches (vaches réduites à 0,45 : 1,1 m)
        u = S7.D['niches']['u0'] + k * S7.D['niches']['pas'] + 0.8; v = S7.D['niches']['v'] + 1.7; th = rc.choice((0.0, math.pi))
        r = IC.sprite_vache(cam, 0.45, th, rc, gen, 'holstein' if k % 2 == 0 else 'pie_rousse')
        if r: spr, anc = r[0], r[1]; x, y = cam.p(u, v, 0); liste.append((u + v, spr, (round(x - anc[0]), round(y - anc[1])), x, y, 'veau', u, v))
    for (_, spr, pos, x, y, nom, u, v) in liste: ImageDraw.Draw(sh).ellipse([x - spr.width * 0.30 + 2, y - 2, x + spr.width * 0.42 + 3, y + 3], fill=150)
    a = np.asarray(im).astype(float); sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.0))).astype(float) / 255; a[..., :3] *= (1 - 0.4 * (sm * (a[..., 3] > 200))[..., None]); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    for (_, spr, pos, x, y, nom, u, v) in sorted(liste, key=lambda t: t[0]):
        cl.alpha_composite(spr, pos); out.append(dict(nom=nom, u=u, v=v, bbox=[pos[0], pos[1], spr.width, spr.height], hauteur_px=spr.getchannel('A').getbbox()[3] - spr.getchannel('A').getbbox()[1]))
    im.alpha_composite(cl); return im, out


C.poser_humains = poser_humains


def pile(im, cam):
    x, y = cam.p(PILE_UV[0], PILE_UV[1], 0); C6.PILE = (int(round(x)), int(round(y))); return C6.pile_au_sol(im, cam)


_repare = C6._repare
def repare_et_decor(im, sc, occ, brut_arr):
    im, n = _repare(im, sc, occ, brut_arr); cam = sc.cam
    for (au, av, th) in S7.D['abreuvoirs']: im = C6.abreuvoir(im, cam, au, av)
    im = pile(im, cam); return im, n
FP4.repare_toit = repare_et_decor

COWS = []
_placer0 = C6._placer


def placer2(cam, meta, E, n=36, graine=11, mv=None, shape=(640, 1024), recul=2.2, centres_actifs=True, deja=None, dist_min=17):
    return _placer0(cam, meta, E, n, graine, mv, shape, min(recul, 0.8), centres_actifs, deja, dist_min)
VL.placer = placer2


def finaliser7(sd, brut, sortie, graine=23, gen=None):
    C.D['E_vache'] = E_VACHE; gen = gen or IC.charge_generes(C.CHOIX_OBJ); gen.update(C6.charge5(['ouvrier_tuyau_21', 'ouvrier_brouette_21', 'ouvrier_berger_21']))
    return C.finaliser(sd, brut=brut, sortie=sortie, graine_vaches=graine, gen=gen, n_pre=int(os.environ.get('NPRE', '12')))


if __name__ == '__main__':
    args = sys.argv[1:]; brut = None
    if args and args[0] == '--brut': brut = args[1]; args = args[2:]
    for sd in args:
        sortie = os.path.join(T7, 'cand', f'laiterie_v7_ext_{sd}'); fich, M = finaliser7(int(sd), brut, sortie, graine=int(os.environ.get('GV', '23')))
        print('seed', sd, fich, 'vaches', len(M['vaches']), 'véhicules', [v['nom'] for v in M['vehicules_poses']], 'humains', len(M['humains']), flush=True)
