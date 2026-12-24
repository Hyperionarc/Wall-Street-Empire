#!/usr/bin/env python3
"""Chaîne EXTÉRIEUR v5 = v4 + correctifs du ré-audit fonctionnel (F+1 balles sur le toit, F+2 ouvrier en lévitation, F+4 humains qui agissent, F+3 répartition des vaches, abreuvoirs lisibles).
Brut = brut v4 retouché (laiterie5_ext_retouche.py : pyramide de balles effacée du toit, abreuvoirs FLUX coupés par le bord effacés).  /root/imggen/venv/bin/python laiterie5_chaine.py seed"""
import os, sys, math, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import laiterie4_chaine as C4
C = C4.C
import scenes_laiterie3 as S3, scenes_pilote as SP, vaches_v3_lib as VL, interieur_compose as IC
C.NOM = 'ferme_bovins_ext_v5'; SP.SCENES[C.NOM] = C._scene
T5 = os.path.join(ICI, 'travail', 'v5'); RACINE = C.RACINE; SPR5 = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote', 'laiterie_v5')
S3.D['abreuvoirs'] = [(26.0, 19.5, 0.0), (24.0, 6.0, 0.0), (48.0, 5.0, 0.0)]
ABR_DESSINES = [(26.0, 19.5), (24.0, 6.0)]
PILE = (300, 300)            # pied de la pile de balles posée au sol, dans la cour de gravier (pixels)


def charge5(noms):
    out = {}
    for n in noms:
        f = os.path.join(SPR5, n + '.png')
        if os.path.exists(f): out[n.rsplit('_', 1)[0]] = [(Image.open(f).convert('RGBA'), json.load(open(f[:-4] + '.json')))]
    return out


def abreuvoir(im, cam, u, v, L=3.6, W=1.0, H=0.55):
    """Long bac à eau en béton, eau bleue lisible (dégradé, reflet), boue piétinée autour. Dessin 4x sur-échantillonné."""
    S = 4; Wd, Hd = im.size; lay = Image.new('RGBA', (Wd * S, Hd * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    P = lambda uu, vv, z: tuple(c * S for c in cam.p(uu, vv, z))
    u0, u1, v0, v1 = u - L / 2, u + L / 2, v - W / 2, v + W / 2
    pass
    d.polygon([P(u0, v1, 0), P(u1, v1, 0), P(u1, v1, H), P(u0, v1, H)], fill=(168, 166, 158, 255))                  # long côté (+v)
    d.polygon([P(u1, v0, 0), P(u1, v1, 0), P(u1, v1, H), P(u1, v0, H)], fill=(142, 140, 134, 255))                  # bout (+u)
    d.polygon([P(u0, v0, H), P(u1, v0, H), P(u1, v1, H), P(u0, v1, H)], fill=(206, 204, 196, 255))                  # dessus du rebord
    e = 0.11; z = H - 0.07
    d.polygon([P(u0 + e, v0 + e, H), P(u1 - e, v0 + e, H), P(u1 - e, v0 + e, z), P(u0 + e, v0 + e, z)], fill=(112, 110, 104, 255))   # face intérieure fond (-v)
    d.polygon([P(u0 + e, v0 + e, H), P(u0 + e, v1 - e, H), P(u0 + e, v1 - e, z), P(u0 + e, v0 + e, z)], fill=(98, 96, 92, 255))     # face intérieure fond (-u)
    n = 14                                                                                                          # eau : bandes de dégradé du fond vers l'avant
    for i in range(n):
        a = i / n; b = (i + 1) / n; va = v0 + e + (v1 - v0 - 2 * e) * a; vb = v0 + e + (v1 - v0 - 2 * e) * b
        col = (int(58 + 70 * a), int(124 + 58 * a), int(172 + 36 * a), 255)
        d.polygon([P(u0 + e, va, z), P(u1 - e, va, z), P(u1 - e, vb, z), P(u0 + e, vb, z)], fill=col)
    for (ua, ub, vv) in ((u0 + 0.5, u0 + 1.5, v0 + 0.35), (u0 + 1.9, u0 + 3.0, v0 + 0.55)):                        # reflets / rides
        d.line([P(ua, vv, z), P(ub, vv, z)], fill=(214, 236, 250, 230), width=int(1.4 * S))
    d.polygon([P(u1 - 0.9, v0 + e, z), P(u1 - 0.55, v0 + e, z), P(u1 - 0.55, v0 + 0.33, z), P(u1 - 0.9, v0 + 0.33, z)], fill=(40, 60, 70, 255)); d.ellipse([P(u1 - 0.9, v0 + 0.3, z + 0.02)[0] - 3 * S, P(u1 - 0.9, v0 + 0.3, z + 0.02)[1] - 2 * S, P(u1 - 0.9, v0 + 0.3, z + 0.02)[0] + 3 * S, P(u1 - 0.9, v0 + 0.3, z + 0.02)[1] + 2 * S], fill=(236, 238, 240, 255))   # flotteur
    d.line([P(u1 - 0.2, v0 + e, z), P(u1 + 0.5, v0 - 0.4, 0.05)], fill=(60, 64, 70, 255), width=int(1.6 * S))        # tuyau d'arrivée d'eau
    lay = lay.resize((Wd, Hd), Image.LANCZOS)
    mud = Image.new('L', im.size, 0); md = ImageDraw.Draw(mud)                                                   # boue piétinée : taches elliptiques floutées autour du bac
    for (cu, cv, ru, rv, al) in ((u, v + W / 2 + 0.5, L / 2 + 0.9, 1.0, 170), (u - L / 2 - 0.4, v, 0.9, 1.1, 130), (u + L / 2 + 0.5, v + 0.3, 0.9, 1.2, 150)):
        md.polygon([cam.p(cu + ru * math.cos(t), cv + rv * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)], fill=al)
    mm = np.asarray(mud.filter(ImageFilter.GaussianBlur(2.2))).astype(float)[..., None] / 255; a0 = np.asarray(im.convert('RGBA')).astype(float)
    a0[..., :3] = a0[..., :3] * (1 - 0.55 * mm * (a0[..., 3:4] > 200)) + np.array([88, 68, 44]) * 0.55 * mm * (a0[..., 3:4] > 200); im = Image.fromarray(a0.clip(0, 255).astype('uint8'), 'RGBA')
    # ombre portée du bac vers le bas-droite
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).polygon([cam.p(u0 + 0.2, v1, 0), cam.p(u1 + 0.2, v1, 0), cam.p(u1 + 1.2, v1 + 0.9, 0), cam.p(u0 + 1.2, v1 + 0.9, 0)], fill=110)
    sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255; a = np.asarray(im.convert('RGBA')).astype(float); a[..., :3] *= (1 - 0.35 * sm[..., None] * (a[..., 3:4] > 200)); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    im.alpha_composite(lay); return im


def pile_au_sol(im, cam):
    spr = Image.open(os.path.join(T5, 'pile_balles_sprite_ok.png')).convert('RGBA'); k = float(os.environ.get('K_PILE', '1.0'))
    spr = spr.resize((round(spr.width * k), round(spr.height * k)), Image.LANCZOS); x, y = PILE
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).ellipse([x - spr.width * 0.45, y - 5, x + spr.width * 0.62, y + 5], fill=150)
    sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255; a = np.asarray(im.convert('RGBA')).astype(float); a[..., :3] *= (1 - 0.45 * sm[..., None] * (a[..., 3:4] > 200)); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    im.alpha_composite(spr, (round(x - spr.width / 2), round(y - spr.height + 4))); return im


_repare = C.FP4.repare_toit
def repare_et_decor(im, sc, occ, brut_arr):
    im, n = _repare(im, sc, occ, brut_arr); cam = sc.cam
    for (u, v) in ABR_DESSINES: im = abreuvoir(im, cam, u, v)
    im = pile_au_sol(im, cam); return im, n
C.FP4.repare_toit = repare_et_decor

COWS = []
_placer = VL.placer
def placer2(cam, meta, E, n=36, graine=11, mv=None, shape=(640, 1024), recul=2.2, centres_actifs=True, deja=None, dist_min=17):
    if n >= 30 and centres_actifs:                                          # F+3 : 2/3 des vaches réparties sur tout le pré, 1/3 autour des abreuvoirs / râteliers
        a = _placer(cam, meta, E, 22, graine, mv, shape, recul, False, deja, dist_min)
        b = _placer(cam, meta, E, n - 22, graine + 1, mv, shape, recul, True, (deja or []) + a, dist_min)
        COWS[:] = a + b; return a + b
    return _placer(cam, meta, E, n, graine, mv, shape, recul, centres_actifs, deja, dist_min)
VL.placer = placer2

# humains : (sprite, x_pied, y_pied, miroir, action) ; positions en pixels de l'image ; ajustées à l'œil sur la sortie
HUM5 = json.loads(os.environ['HUM5']) if os.environ.get('HUM5') else [
    ['ouvrier_tuyau', 297, 421, False], ['ouvrier_brouette', 262, 335, False], ['ouvrier_berger', 640, 300, True]]


def poser_humains5(im, cam, gen, E=None):
    from interieur_compose import sprite_humain
    E = E or C.D['E_ouvrier']; im = im.convert('RGBA'); out = []; liste = []
    for (nom, x, y, flip) in HUM5:
        r = sprite_humain(cam, E, nom, gen, flip=flip)
        if not r: print('sprite absent', nom); continue
        spr, anc = r; liste.append((y, spr, (round(x - anc[0]), round(y - anc[1])), x, y, nom))
    sh = Image.new('L', im.size, 0)
    for (_, spr, pos, x, y, nom) in liste: ImageDraw.Draw(sh).ellipse([x - spr.width * 0.30 + 2, y - 2, x + spr.width * 0.42 + 3, y + 3], fill=150)
    a = np.asarray(im).astype(float); sm = np.asarray(sh.filter(ImageFilter.GaussianBlur(1.0))).astype(float) / 255; a[..., :3] *= (1 - 0.4 * (sm * (a[..., 3] > 200))[..., None]); im = Image.fromarray(a.astype('uint8'), 'RGBA')
    cl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    for (_, spr, pos, x, y, nom) in sorted(liste, key=lambda t: t[0]):
        cl.alpha_composite(spr, pos); out.append(dict(nom=nom, x=x, y=y, bbox=[pos[0], pos[1], spr.width, spr.height]))
    im.alpha_composite(cl); return im, out


def poser_humains_final(im, cam, gen, E=None):
    im = C4.tuyau(im, cam); return poser_humains5(im, cam, gen, E)
C.poser_humains = poser_humains_final

if __name__ == '__main__':
    args = sys.argv[1:]; brut = os.path.join(T5, 'brut_ext_v5_b.png')
    gen = IC.charge_generes(C.CHOIX_OBJ); gen.update(charge5(['ouvrier_tuyau_21', 'ouvrier_brouette_21', 'ouvrier_berger_21']))
    for sd in args:
        sortie = os.path.join(C.T4, 'cand', f'laiterie_v5_{sd}'); fich, M = C.finaliser(int(sd), brut=brut, sortie=sortie, graine_vaches=int(os.environ.get('GV', '23')), gen=gen)
        print('seed', sd, fich, 'vaches', len(M['vaches']), 'humains', len(M['humains']), flush=True)
