#!/usr/bin/env python3
"""Extérieur poulets v9 = v8 + TRAPPES D'ACCÈS (pop-holes) avec RAMPES, pour la règle d'audit F+9 (circulation) :
  - 3 trappes coulissantes + rampes en bois sur le PIGNON visible du bâtiment (côté +u), qui donnent sur la bande grillagée du parc ; la lisse de la clôture est ouverte (portillon) à chaque rampe ;
  - 2 trappes + rampes sur chacune des 3 cabanes (face longue +v et face courte +u) ;
  - des poules qui les empruntent : sur la rampe (montée / descente), à l'embrasure (tête qui sort), et au pied.
Tout le reste identique à v8 (mêmes poules sauf celles gênées par une rampe, mêmes ouvriers, camion, palettes, rampe de quai).
    /root/imggen/venv/bin/python ferme_poulets9.py -> travail/v2/cand/poulets_v9/"""
import json, math, os, random, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import fermes_post as FP, scenes_poulets4 as S4, poules_lib as PL, verifier_poulets4 as V4, ferme_poulets6 as F6, ferme_poulets7 as F7, ferme_poulets8 as F8, humains_acteurs as HA
T = FP.T; NOM = 'ferme_poulets_ext_v9'; PIL_D = FP.PIL_D; ndi = F6.ndi
SS = 4
BOIS = (172, 130, 80); BOIS_SOMBRE = (118, 84, 50); BOIS_CLAIR = (204, 164, 112); INOX = (196, 200, 200)

# trappes : (face, position le long de la face, descriptif)
#  face '+u' : mur à u = U, s = v ; face '+v' : mur à v = V, s = u. Dimensions en mètres.
PIGNON_U = 54.0; PIGNON_V = (34.2, 38.0, 41.8)               # 3 trappes sur le pignon
TR_L, TR_H, TR_SILL = 1.4, 0.80, 0.30                          # trappe : 1,0 m de large, 0,62 m de haut, seuil à 0,50 m
RAMPE_D, RAMPE_L = 2.3, 1.7                                  # rampe : longueur horizontale 2,3 m, largeur 1,25 m
CAB_H = 1.9


def monde(face, W, s, z, d=0.0):
    """Point monde d'une face : W = position du mur (u pour '+u', v pour '+v'), s = abscisse le long du mur, z = hauteur, d = distance vers l'extérieur."""
    return (W + d, s, z) if face == '+u' else (s, W + d, z)


class Calque:
    """Petit calque sur-échantillonné x4 (arêtes lissées) posé ensuite sur l'image."""
    def __init__(self, cam, pts_monde, marge=14):
        P = [cam.p(*p) for p in pts_monde]; self.cam = cam; self.bx = int(min(p[0] for p in P)) - marge; self.by = int(min(p[1] for p in P)) - marge
        self.w = int(max(p[0] for p in P)) + marge - self.bx; self.h = int(max(p[1] for p in P)) + marge - self.by
        self.im = Image.new('RGBA', (self.w * SS, self.h * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def l(self, p): x, y = self.cam.p(*p); return ((x - self.bx) * SS, (y - self.by) * SS)

    def poly(self, pts, fill, contour=None, lw=1):
        q = [self.l(p) for p in pts]; self.d.polygon(q, fill=fill + (255,) if len(fill) == 3 else fill)
        if contour: self.d.line(q + [q[0]], fill=contour + (255,), width=lw * SS)

    def ligne(self, a, b, c, lw=1): self.d.line([self.l(a), self.l(b)], fill=c + (255,), width=max(1, int(lw * SS)))

    def pose(self, im, bruit=3.5, graine=1):
        a = np.asarray(self.im.resize((self.w, self.h), Image.BOX if False else Image.LANCZOS)).astype(float)
        big = np.asarray(self.im).astype(float); al = big[..., 3:4] / 255.0; pm = big[..., :3] * al                               # moyenne pondérée par l'alpha (pas de liseré noir)
        pm = pm.reshape(self.h, SS, self.w, SS, 3).sum(axis=(1, 3)); aa = al.reshape(self.h, SS, self.w, SS, 1).sum(axis=(1, 3)); rgb = pm / np.maximum(aa, 1e-6); alpha = aa[..., 0] / (SS * SS)
        rng = np.random.default_rng(graine); n = ndi.gaussian_filter(rng.normal(0, bruit, (self.h, self.w)), 0.6); rgb = np.clip(rgb + n[..., None], 0, 255)
        lay = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA'); im.alpha_composite(lay, (self.bx, self.by)); return (self.bx, self.by, self.bx + self.w, self.by + self.h)


def ouvrir_lisse(im, cam, v0, v1, u=54.8, zmax=1.4):
    """Retire la lisse et les poteaux de la clôture entre v0 et v1 (portillon) : masque des pixels bruns/sombres dans le parallélogramme, puis rebouchage (inpainting)."""
    W, H = im.size; poly = [cam.p(u, v0, 0), cam.p(u, v1, 0), cam.p(u, v1, zmax), cam.p(u, v0, zmax)]
    pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(poly, fill=255); zone = np.asarray(pm) > 0
    a = np.asarray(im.convert('RGB')).astype(int); lum = a.mean(axis=2); brun = (a[..., 0] + 9 >= a[..., 1]) & (lum < 125) & (a[..., 2] < a[..., 0] + 25)
    m = zone & brun; m = ndi.binary_dilation(m, iterations=2) & ndi.binary_dilation(zone, iterations=2)
    bgr = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR); out = cv2.inpaint(bgr, (m * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
    rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB); res = np.asarray(im).copy(); res[..., :3] = np.where(m[..., None], rgb, res[..., :3]); im.paste(Image.fromarray(res, 'RGBA')); return int(m.sum())


def trappe(im, cam, face, W, s, z_base=0.0, largeur=TR_L, haut=TR_H, seuil=TR_SILL, d_ramp=RAMPE_D, l_ramp=RAMPE_L, volet=-1, graine=1, plein_mur=False):
    """Dessine UNE trappe coulissante + sa rampe sur une face visible (face '+u' ou '+v'). Retourne dict (rectangles écran, points monde utiles)."""
    h2 = largeur / 2; sm = s + l_ramp / 2; s0 = s - l_ramp / 2; z0 = seuil
    pts = [monde(face, W, s - 0.9, 0), monde(face, W, s + 0.9, 2.4), monde(face, W, s0, 0, d_ramp + 0.7), monde(face, W, sm + 0.5, 0, d_ramp + 0.7)]
    C = Calque(cam, pts, marge=10)
    # ombre portée de la rampe sur le sol (vers +u/+v, légèrement décalée)
    off = 0.35
    C.poly([monde(face, W, s0 + off, 0, 0.1), monde(face, W, sm + off, 0, 0.1), monde(face, W, sm + off, 0, d_ramp + 0.3), monde(face, W, s0 + off, 0, d_ramp + 0.3)], (10, 14, 8, 90))
    # embrasure : cadre bois, intérieur sombre, litière claire, volet coulissant inox + rail
    fr = 0.08
    C.poly([monde(face, W, s - h2 - fr, z0 - 0.06), monde(face, W, s + h2 + fr, z0 - 0.06), monde(face, W, s + h2 + fr, z0 + haut + fr), monde(face, W, s - h2 - fr, z0 + haut + fr)], BOIS_CLAIR, contour=BOIS_SOMBRE)
    C.poly([monde(face, W, s - h2, z0), monde(face, W, s + h2, z0), monde(face, W, s + h2, z0 + haut), monde(face, W, s - h2, z0 + haut)], (34, 28, 22))
    C.poly([monde(face, W, s - h2, z0), monde(face, W, s + h2, z0), monde(face, W, s + h2, z0 + 0.07), monde(face, W, s - h2, z0 + 0.07)], (142, 122, 92))               # seuil / litière
    C.poly([monde(face, W, s - h2, z0 + haut * 0.55), monde(face, W, s + h2, z0 + haut * 0.55), monde(face, W, s + h2, z0 + haut), monde(face, W, s - h2, z0 + haut)], (24, 20, 16))        # fond plus sombre en haut
    # volet : panneau inox coulissé à moitié (sur le côté volet), devant l'ouverture
    vs = volet; a0, a1 = (s + h2 - largeur * 0.38, s + h2 + fr * 0.5) if vs > 0 else (s - h2 - fr * 0.5, s - h2 + largeur * 0.38)
    C.poly([monde(face, W, a0, z0 - 0.02, -0.03), monde(face, W, a1, z0 - 0.02, -0.03), monde(face, W, a1, z0 + haut + 0.03, -0.03), monde(face, W, a0, z0 + haut + 0.03, -0.03)], INOX, contour=(120, 124, 124))
    for k in range(1, 4): zz = z0 + haut * k / 4; C.ligne(monde(face, W, a0, zz, -0.03), monde(face, W, a1, zz, -0.03), (168, 172, 172))
    C.ligne(monde(face, W, s - h2 - 0.2, z0 + haut + fr + 0.03, -0.04), monde(face, W, s + h2 + 0.2, z0 + haut + fr + 0.03, -0.04), (92, 96, 98), 1.4)                                   # rail de coulisse
    # rampe en bois : flanc (côté +s visible), dessus incliné, tasseaux antidérapants, rebords
    ep = 0.07
    C.poly([monde(face, W, sm, z0, 0), monde(face, W, sm, 0, 0), monde(face, W, sm, 0, d_ramp)], BOIS_SOMBRE, contour=(78, 54, 30))                                                   # flanc triangulaire
    top = [monde(face, W, s0, z0, 0), monde(face, W, sm, z0, 0), monde(face, W, sm, 0.0, d_ramp), monde(face, W, s0, 0.0, d_ramp)]
    C.poly(top, BOIS, contour=(88, 62, 34))
    n_t = 9
    for k in range(1, n_t + 1):
        t = k / (n_t + 1); zz = z0 * (1 - t); dd = d_ramp * t
        C.ligne(monde(face, W, s0, zz, dd), monde(face, W, sm, zz, dd), BOIS_SOMBRE, 1.3); C.ligne(monde(face, W, s0, zz + 0.012, dd - 0.03), monde(face, W, sm, zz + 0.012, dd - 0.03), BOIS_CLAIR, 0.8)
    for ss in (s0, sm): C.ligne(monde(face, W, ss, z0 + 0.01, 0), monde(face, W, ss, 0.01, d_ramp), (210, 172, 122), 1.0)                                                                 # arêtes claires des rebords
    r = C.pose(im, graine=graine)
    ob = [cam.p(*monde(face, W, a, b, c)) for (a, b, c) in ((s0, z0, 0), (sm, z0, 0), (sm, 0, d_ramp), (s0, 0, d_ramp), (sm, 0, 0), (s - h2 - fr, z0 + haut + fr, 0), (s + h2 + fr, z0 + haut + fr, 0))]
    return dict(face=face, W=W, s=s, rect=list(r), obj=[min(p[0] for p in ob), min(p[1] for p in ob), max(p[0] for p in ob), max(p[1] for p in ob)], sommet=cam.p(*monde(face, W, s, z0 + haut / 2, 0)), pied=cam.p(*monde(face, W, s, 0, d_ramp)),
                ouverture=[cam.p(*monde(face, W, s - h2, z0)), cam.p(*monde(face, W, s + h2, z0)), cam.p(*monde(face, W, s + h2, z0 + haut)), cam.p(*monde(face, W, s - h2, z0 + haut))],
                ramp_pts=[(monde(face, W, s, z0 * (1 - t), d_ramp * t)) for t in (0.1, 0.3, 0.5, 0.7, 0.9)], largeur=largeur, haut=haut, seuil=seuil, d_ramp=d_ramp)


def poteaux_portillon(im, cam, v, demi=1.2, u=54.8, graine=2, cote=None):
    """Deux poteaux de portillon (bois) de chaque côté de la rampe, sur la ligne de clôture (rail ouvert entre les deux)."""
    pts = [(u - 0.1, v - demi - 0.12, 0), (u + 0.1, v + demi + 0.12, 1.45)]; C = Calque(cam, pts, marge=8)
    for vv in ((v - demi, v + demi) if cote is None else (v + cote * demi,)):
        C.poly([(u - 0.07, vv, 0), (u + 0.07, vv, 0), (u + 0.07, vv, 1.25), (u - 0.07, vv, 1.25)], BOIS_SOMBRE)
        C.poly([(u + 0.07, vv, 0), (u + 0.07, vv + 0.11, 0), (u + 0.07, vv + 0.11, 1.25), (u + 0.07, vv, 1.25)], BOIS)
        C.poly([(u - 0.07, vv, 1.25), (u + 0.07, vv, 1.25), (u + 0.07, vv + 0.11, 1.25), (u - 0.07, vv + 0.11, 1.25)], BOIS_CLAIR)
    return C.pose(im, graine=graine)


def rect_poule(cam, u, v, z, esp, pose, e, mir):
    spr, (ax, ay) = PL.charge(esp, pose, cam.kx * F8.E_POULE * e)
    if mir: ax = spr.width - ax
    x, y = cam.p(u, v, z); return [round(x - ax), round(y - ay), spr.width, spr.height]


def poser_poule(im, cam, u, v, z, esp, pose, e, mir, clip=None, ombre=True):
    """Pose une poule précise à (u, v, z). clip = polygone écran (la poule n'est visible que dans l'ouverture)."""
    spr, (ax, ay) = PL.charge(esp, pose, cam.kx * F8.E_POULE * e); spr = spr.transpose(Image.FLIP_LEFT_RIGHT) if mir else spr
    if mir: ax = spr.width - ax
    x, y = cam.p(u, v, z); x0, y0 = round(x - ax), round(y - ay)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    if ombre and clip is None:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); w = spr.width * 0.5; ImageDraw.Draw(sh).ellipse([x - w * 0.8, y - w * 0.18, x + w * 0.9, y + w * 0.26], fill=(0, 0, 0, 70)); sh = sh.filter(ImageFilter.GaussianBlur(0.9)); im.alpha_composite(sh)
    lay.alpha_composite(spr, (x0, y0))
    if clip is not None:
        mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).polygon(clip, fill=255); la = np.asarray(lay.getchannel('A')).astype(float) * (np.asarray(mk) / 255.0); lay.putalpha(Image.fromarray(la.astype(np.uint8)))
    im.alpha_composite(lay); return [x0, y0, spr.width, spr.height]


def poser9(im, cam, poules, saute):
    """Identique à F8.poser8 (même tirage de luminosité par poule, dans le même ordre) mais ne dessine pas les poules d'indices `saute` (gênées par une rampe) : toutes les autres poules restent pixel pour pixel celles de v8."""
    im = im.convert('RGBA'); kx0 = cam.kx * F8.E_POULE; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); pl = Image.new('RGBA', im.size, (0, 0, 0, 0)); cache = {}; rr = random.Random(7)
    for p in sorted(poules, key=lambda p: p['u'] + p['v']):
        k = (p['espece'], p['pose'], p['taille'])
        if k not in cache: cache[k] = PL.charge(p['espece'], p['pose'], kx0 * p['taille'])
        spr, (ax, ay) = cache[k]
        if p['mir']: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); ax = spr.width - ax
        f = rr.uniform(0.93, 1.07)
        if id(p) in saute: continue
        if abs(f - 1) > 0.02:
            a = np.asarray(spr).astype(float); a[..., :3] = np.clip(a[..., :3] * f, 0, 255); spr = Image.fromarray(a.astype(np.uint8), 'RGBA')
        x, y = cam.p(p['u'], p['v'], 0); w = spr.width * 0.5
        ImageDraw.Draw(sh).ellipse([x - w * 0.9 + 1, y - w * 0.22 + 1, x + w * 1.0 + 1, y + w * 0.3 + 2], fill=(0, 0, 0, 95)); pl.alpha_composite(spr, (round(x - ax), round(y - ay)))
    sh = sh.filter(ImageFilter.GaussianBlur(0.9)); al = np.asarray(im.getchannel('A')).astype(float) / 255; s_ = np.asarray(sh.getchannel('A')).astype(float) / 255 * (al > 0.5)
    rgb = np.asarray(im.convert('RGB')).astype(float) * (1 - 0.45 * s_[..., None]); im = Image.fromarray(np.dstack([rgb, al * 255]).astype('uint8'), 'RGBA'); im.alpha_composite(pl); return im


def construire(sortie):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    sc, m_ = S4.exterieur_poulets4(); cam2 = F6.Cam2(sc.cam); mj = json.load(open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6.json')))
    base = Image.open(os.path.join(PIL_D, '_meta', 'ferme_poulets_ext_v6_sans_poules.png')).convert('RGBA'); base, npx = F7.efface_objet_noir(base)
    rect_rampe = F8.rampe_beton(base, cam2)
    eq = F6.equipements(); ed = F6.a_dessiner(eq)
    F7.palette_oeufs(base, cam2, 41.0, 46.9, 1.3); F7.palette_oeufs(base, cam2, 49.7, 46.7, 1.3)
    zones = [h[2] for h in F7.HUMAINS if h[1] == 'marche']
    poules, ombres, seuil = F8.placer_poules8(cam2, m_, ed, base, zones)                  # mêmes poules que v8 (même tirage) : on retire ensuite celles gênées par une rampe
    # ---- trappes ----
    trs = []; gares = []
    for k, v in enumerate(PIGNON_V):
        gares.append(ouvrir_lisse(base, cam2, v - 1.25, v + 1.25)); poteaux_portillon(base, cam2, v, cote=-1)
        trs.append(dict(lieu='pignon', **trappe(base, cam2, '+u', PIGNON_U, v, volet=(1 if k % 2 == 0 else -1), graine=10 + k))); poteaux_portillon(base, cam2, v, cote=1)
    for i, (au, av, th) in enumerate(m_['arks']):
        if th != 0 or av > 31: continue
        Lh, Wh = 4.6, 2.8
        trs.append(dict(lieu='cabane%d' % i, **trappe(base, cam2, '+v', av + Wh / 2, au + 0.9, seuil=0.30, haut=0.55, largeur=0.8, d_ramp=1.5, l_ramp=1.0, volet=1, graine=20 + i)))
        trs.append(dict(lieu='cabane%d' % i, **trappe(base, cam2, '+u', au + Lh / 2, av + 0.1, seuil=0.30, haut=0.55, largeur=0.8, d_ramp=1.5, l_ramp=1.0, volet=-1, graine=30 + i)))
    # ---- poules gênées par une rampe : retirées ; poules de v8 conservées ----
    def chevauche(p, rc, m=2):
        x, y, w, h = p['bbox']; return not (x + w < rc[0] - m or x > rc[2] + m or y + h < rc[1] - m or y > rc[3] + m)
    saute = {id(p) for p in poules if any(chevauche(p, t['obj']) for t in trs)}; gardees = [p for p in poules if id(p) not in saute]; retirees = len(saute)
    im = poser9(base, cam2, poules, saute)
    # ---- poules qui empruntent les trappes ----
    rnd = random.Random(97); sup = []
    cyc = ['brune', 'blanche', 'blanche', 'brune', 'brune', 'blanche', 'blanche']; cnt = [0]
    def esp(): cnt[0] += 1; return cyc[cnt[0] % len(cyc)]
    for k, t in enumerate(trs):
        f, W, s = t['face'], t['W'], t['s']; z0 = t['seuil']; dd = t['d_ramp']; lg = t['largeur']
        # 1) poule à l'embrasure : seule la moitié haute visible (clippée dans l'ouverture)
        if t['lieu'] == 'pignon' or k % 2 == 0:
            u_, v_, z_ = monde(f, W, s + rnd.uniform(-0.1, 0.1), z0 + 0.04, 0.0)
            rc = poser_poule(im, cam2, u_, v_, z_, esp(), 1, 0.9, bool(rnd.random() < 0.5), clip=t['ouverture']); sup.append(dict(trappe=k, role='embrasure', bbox=rc))
        # 2) poule sur la rampe (qui monte ou descend)
        for (tt, pose, role) in ((0.38, 3, 'descend'),) + (((0.72, 3, 'monte'),) if t['lieu'] == 'pignon' else ()):
            ss = s + rnd.uniform(-0.15, 0.15) * t['largeur']; u_, v_, z_ = monde(f, W, ss, z0 * (1 - tt), dd * tt)
            mir = (role == 'monte') ^ (f == '+v'); rc = poser_poule(im, cam2, u_, v_, z_, esp(), pose, 0.9, mir); sup.append(dict(trappe=k, role=role, bbox=rc))
        # 3) poules au pied de la rampe (dehors)
        for j in range(2 if t['lieu'] == 'pignon' else 1):
            ss = s + rnd.uniform(-0.8, 0.8); dist = dd + rnd.uniform(0.35, 1.1); u_, v_, z_ = monde(f, W, ss, 0, dist)
            rc = poser_poule(im, cam2, u_, v_, z_, esp(), rnd.choice([2, 2, 1]), rnd.choice([0.9, 1.0, 1.1]), rnd.random() < 0.5); sup.append(dict(trappe=k, role='pied', bbox=rc))
    # ---- ouvriers + véhicules ----
    hum = []
    for (nom, pose, (u, v, z), mir, ret, acc, role) in sorted(F7.HUMAINS, key=lambda h: h[2][0] + h[2][1]):
        hh = HA.pose_humain(im, cam2, u, v, nom, pose, z=z, mir=mir, retouche=ret, accessoire=acc, ombre=1.0); hh['role'] = role; hum.append(hh)
    vl = [dict(x) for x in mj['vehicules_poses']]
    for x in vl:
        if x['nom'] == 'camion_betail': x['v'] = F7.CAMION_V
    vehs = {'camion_betail': V4.PLEIN, 'tracteur': os.path.join(FP.VEH_D, 'tracteur.png')}
    out = FP.pose_vehicules(im, F6.ScG(cam2), vl, vehs); out.save(os.path.join(sortie, NOM + '.png'))
    M = dict(mj); M.update(scene=NOM, poules=gardees, poules_trappes=sup, trappes=trs, poules_retirees_v8=retirees, humains=hum, vehicules_poses=vl, px_objet_noir_effaces=npx, E_poule=F8.E_POULE, graine_poules=F8.GRAINE, palettes_quai=[[41.0, 46.9], [49.7, 46.7]],
              rampe_rect_px=rect_rampe, zones_ombre=ombres, seuil_ombre=seuil, lisse_px_retires=gares,
              points_interet=dict(mangeoires=m_['feed'] + [(c[0], c[1]) for c in m_.get('augets', [])], abreuvoirs=m_['drink'], abris=[(a[0], a[1]) for a in m_['arks']]))
    json.dump(M, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    return out, M


if __name__ == '__main__':
    sortie = os.path.join(T, 'cand', 'poulets_v9'); out, M = construire(sortie); print('ok trappes', len(M['trappes']), 'poules', len(M['poules']), '+', len(M['poules_trappes']), 'retirées', M['poules_retirees_v8'], out.size)
