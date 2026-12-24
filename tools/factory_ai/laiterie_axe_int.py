#!/usr/bin/env python3
"""INTÉRIEUR v9 « dans l'axe » : étable + salle de traite dans UN seul bâtiment (scenes_laiterie_axe). Vaches / ouvriers / mobilier à UNE échelle (vache E 0,85, ouvrier 1,75 m, u = 14,2 px/m).
Un ouvrier gère le flux : poste d'ENTRÉE (portillon du carrousel, repousse la file dans l'entonnoir) et poste de SORTIE (porte de tri) ; deux ouvriers à la fosse.
   GI=11 /root/imggen/venv/bin/python laiterie_axe_int.py --brut travail/v8/out/laiterie_v9_int_901.png 901      (ou --gabarit)"""
import os, sys, math, random
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie_axe as SA
sys.modules['scenes_laiterie7'] = SA                 # tout le code aval (laiterie8_int, laiterie7_int, vérificateurs) lit le NOUVEAU plan
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import laiterie8_int as L8, laiterie7_int as L7
S7 = SA
L8.NOM = 'ferme_bovins_int_v9'; L8.E_COW = float(os.environ.get('E_COW', '0.86')); L8.E_CARR = float(os.environ.get('E_CARR', '0.74')); L8.H_HUM = 1.75
NB = SA.CARRE['nb']; L7.VIDES = (3, 7, 8, 11, 12)
CU, CV = SA.CARRE['cu'], SA.CARRE['cv']
L8.HUMAINS[:] = [h for h in L8.HUMAINS[:3]] + [
    ('ouvrier_racloir', 38.9, 23.5, math.pi / 2, False),                 # racle l'allée A2 : sale derrière, propre devant
    ('ouvrier_brouette', 32.9, 30.0, math.pi / 2, False),                # pousse le foin le long de la table F2
    ('ouvrier_berger', 35.3, 44.3, math.pi, True),                       # POSTE D'ENTRÉE : repousse la file de l'entonnoir vers le portillon du carrousel
    ('ouvrier_tablette', 21.2, 44.0, 0.0, False),                        # POSTE DE SORTIE : à la porte de tri du couloir de retour
]
L8.V_RAC = {'A2': 23.5, 'A1': 12.0}
POSTES = dict(entree=(35.3, 44.3), sortie=(21.2, 44.0))


def plan_vivants(seed=5):
    rnd = random.Random(seed); cows = []
    for (rang, (uc, cap, al)) in S7.RANGS.items():
        for b, (v0, nb) in enumerate(S7.BLOCS):
            run = 0
            for i in range(nb):
                prend = rnd.random() < 0.62 and run < 2
                run = run + 1 if prend else 0
                if not prend: continue
                cows.append(dict(u=uc + rnd.uniform(-0.1, 0.1), v=v0 + S7.LOG_W * (i + 0.5) + rnd.uniform(-0.1, 0.1), th=cap, mode='broute' if rnd.random() < 0.5 else 'debout', zone='logette', rang=rang, bloc=b, i=i))
    for (u, v, th) in [(26.9, 8.5, math.pi / 2), (26.9, 20.0, math.pi / 2), (26.9, 31.0, math.pi / 2), (38.9, 9.5, math.pi / 2), (38.9, 29.5, math.pi / 2),      # allées de raclage : elles vont vers l'allée de bout
                       (30.5, 36.2, math.pi / 2), (36.5, 36.1, math.pi / 2),                                                                                       # allée de bout : vers l'entonnoir
                       (33.0, 12.9, 0.0), (21.6, 24.6, math.pi / 2)]:                                                                                              # passage transversal ; une vache déjà traite qui remonte par F1
        cows.append(dict(u=u, v=v, th=th, mode='marche', zone='allee'))
    for (u, v, d) in [(33.0, 44.0, 0.0), (32.4, 42.2, 0.25), (34.0, 41.0, -0.2), (30.6, 40.8, 0.3), (36.6, 40.2, -0.35), (32.8, 38.8, 0.1), (28.6, 39.0, 0.5), (38.4, 39.2, -0.5)]:   # file naturelle dans l'entonnoir : tête vers le portillon
        cows.append(dict(u=u, v=v, th=math.pi / 2 + d, mode='marche' if v < 42 else 'debout', zone='file'))
    cows.append(dict(u=22.4, v=47.5, th=-math.pi / 2, mode='marche', zone='retour')); cows.append(dict(u=22.4, v=38.7, th=-math.pi / 2, mode='marche', zone='retour')); cows.append(dict(u=24.4, v=50.9, th=math.pi, mode='marche', zone='sortie'))
    cows.append(dict(u=43.7, v=43.2, th=math.pi / 2, mode='debout', zone='soins')); cows.append(dict(u=43.7, v=49.0, th=-math.pi / 2, mode='broute', zone='soins'))
    cows.append(dict(u=41.8, v=36.3, th=0.0, mode='marche', zone='paddock'))                                                                                       # vers la porte est
    hp = [(h[1], h[2]) for h in L8.HUMAINS if math.hypot(h[1] - CU, h[2] - CV) > 4]
    return [c for c in cows if not any(math.hypot(c['u'] - u, c['v'] - v) < 2.3 for (u, v) in hp)]


def bruit_lisse(shape, sig, seed):
    r = np.random.default_rng(seed).normal(0, 1, shape); r = ndi.gaussian_filter(r, sig); return r / (r.std() + 1e-6)


def allees_sale_propre(vide, cam, tpl, spec):
    """Lisier à contours NETS (isoligne d'un champ lisse, antialiasée) : sale derrière le racleur, béton propre rainuré devant."""
    a = np.asarray(vide).astype(float); H, W = a.shape[:2]; U, V = L7.monde_inverse(cam, W, H)
    t = np.asarray(tpl.convert('RGB')).astype(int); plan = ndi.binary_erosion(np.abs(t - np.array([160, 158, 152])).max(axis=2) <= 2, iterations=1)
    n2 = bruit_lisse((H, W), 6, 6); n4 = bruit_lisse((H, W), 12, 9); n3 = bruit_lisse((H, W), 3, 8); out = a.copy()
    lum = a[..., :3].mean(axis=2, keepdims=True); tex = lum / (ndi.gaussian_filter(lum[..., 0], 6)[..., None] + 1e-3)
    for (nom, v_rac) in spec:
        u0, u1 = S7.BU[nom]; bande = plan & (U > u0 + 0.05) & (U < u1 - 0.05) & (V > 3.4) & (V < S7.BARN_V1 - 0.2)
        front = v_rac + 1.2 * bruit_lisse((H, W), 12, 3); sale = bande & (V > front); propre = bande & (V <= front)
        champ = ndi.gaussian_filter(n2 * 0.8 + n4 * 0.6 + 0.4, 1.5)
        nappe_f = ndi.gaussian_filter(((champ > -0.1) & sale).astype(float), 3.0)
        cov = np.clip((nappe_f - 0.5) / 0.10 + 0.5, 0, 1)[..., None] * 0.86; nappe = nappe_f > 0.5
        bord = np.clip(1 - np.abs(nappe_f - 0.5) / 0.09, 0, 1)[..., None]
        base = (np.array([74, 56, 36.0]) + n3[..., None] * 3.5) * np.clip(tex, 0.7, 1.35)
        flaq = ndi.gaussian_filter(((champ > 1.1) & nappe).astype(float), 1.5)[..., None]; base = base * (1 - 0.6 * flaq) + np.array([92, 88, 76.0]) * 0.6 * flaq
        pro = ndi.gaussian_filter(propre.astype(float), 1.5)[..., None]
        stries = np.sin(U * 9.0 + 2.0 * n2) * 0.5 + 0.5
        clair = np.array([176, 170, 158.0]) + (stries[..., None] - 0.5) * 9 + n3[..., None] * 2.0
        joints = ndi.gaussian_filter((np.abs(((V + 0.0) % 3.0) - 1.5) > 1.46).astype(float), 0.8)[..., None]; clair = clair - joints * 22
        res = out[..., :3] * (1 - cov - pro).clip(0, 1) + base * cov + clair * pro
        res = res * (1 - bord * 0.5) + np.array([108, 90, 62.0]) * bord * 0.5
        m = (sale | propre)[..., None]; out[..., :3] = np.where(m, res, out[..., :3])
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'), 'RGBA')


def conduite8(cam):
    pts = [(CU - L7.R_ANNEAU, CV, L7.Z_ANNEAU), (CU - 3.3, CV, L7.Z_ANNEAU), (21.0, 50.8, 3.0), (SA.TANKS[0], 51.2, 3.0)]
    return [(CU + CV - 2.8, L7.tube_ecran(cam, pts, 3.6, (196, 201, 208)))]


def preuve_flux(im, cam, chemin_png):
    """Projette sur l'image finale le trajet de CHAQUE logette : recul (jaune) -> allée -> entonnoir -> entrée du carrousel (orange) ; sortie -> retour (bleu) ; + flèches principales. Rupture = cercle rouge vif."""
    ok, n, echecs, ch = S7.verifier_circulation()
    S = 2; base = im.convert('RGB').resize((im.width * S, im.height * S), Image.LANCZOS).convert('RGBA'); ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    P = lambda u, v: tuple(S * c for c in cam.p(u, v, 0.05))
    for key, (c1, c2) in ch.items():
        if c1: d.line([P(*p) for p in c1[::3]] + [P(*c1[-1])], fill=(255, 140, 0, 90), width=2 * S)
        if c2: d.line([P(*p) for p in c2[::3]] + [P(*c2[-1])], fill=(30, 90, 255, 70), width=2 * S)
    for l in S7.logettes():
        b = P(*S7.point_arriere(l)); a = P(l['u'], l['v']); d.line([a, b], fill=(255, 220, 0, 230), width=2 * S); d.ellipse([b[0] - 2 * S, b[1] - 2 * S, b[0] + 2 * S, b[1] + 2 * S], fill=(255, 220, 0, 255))
    def fleche(pts_uv, col, w=4):
        pp = [P(*p) for p in pts_uv]; d.line(pp, fill=col, width=w * S); (x0, y0), (x1, y1) = pp[-2], pp[-1]; a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1, y1), (x1 - 14 * S * math.cos(a - 0.4), y1 - 14 * S * math.sin(a - 0.4)), (x1 - 14 * S * math.cos(a + 0.4), y1 - 14 * S * math.sin(a + 0.4))], fill=col)
    for nom in ('A1', 'A2'):
        u = sum(S7.BU[nom]) / 2
        for (a, b) in ((3.8, 11.0), (15.0, 22.6), (26.6, 34.2)): fleche([(u, a), (u, b)], (255, 90, 0, 255))
    fleche([(26.9, 35.0), (28.5, 40.0), (32.0, 45.0), (32.9, 47.0)], (255, 90, 0, 255), 5); fleche([(38.9, 35.0), (37.0, 40.0), (34.0, 45.0), (32.9, 47.0)], (255, 90, 0, 255), 5)
    a0 = S7.CARRE['entree']; a1 = S7.CARRE['sortie'] + (2 * math.pi if S7.CARRE['sortie'] < a0 else 0)
    fleche([(CU + 3.55 * math.cos(a0 + (a1 - a0) * t / 30), CV + 3.55 * math.sin(a0 + (a1 - a0) * t / 30)) for t in range(31)], (40, 80, 255, 255), 5)
    VERT = (20, 170, 40, 255)
    fleche([(29.0, 50.8), (22.4, 50.8), (22.4, 40.0), (22.0, 36.0), (21.6, 30.0)], VERT, 5)
    for u in (S7.BU['F1'][0] + 1.2, S7.BU['F2'][0] + 1.9, S7.BU['F3'][0] + 1.2): fleche([(u, 31.0), (u, 25.0)], VERT, 3)
    fleche([(24.0, 36.2), (44.0, 36.2), (49.0, 36.2)], (150, 90, 30, 255), 4)
    for e in echecs:
        if len(e) == 4 and e[0] in S7.RANGS:
            l = [x for x in S7.logettes() if x['rang'] == e[0] and x['bloc'] == e[1] and x['i'] == e[2]][0]; x, y = P(l['u'], l['v']); d.ellipse([x - 8 * S, y - 8 * S, x + 8 * S, y + 8 * S], outline=(255, 0, 0, 255), width=3 * S)
    out = Image.alpha_composite(base, ov).convert('RGB'); dd = ImageDraw.Draw(out)
    dd.rectangle([0, 0, out.width, 34], fill=(255, 255, 255))
    dd.text((8, 5), f"Preuve de flux : {n} logettes. Jaune = la vache RECULE dans l'allee. Orange = allees prolongees en corridor -> entonnoir -> entree du carrousel ; bleu = tour du carrousel ; vert = couloir de retour (porte de tri) puis etable ; marron = porte est -> paddock.", fill=(0, 0, 0))
    dd.text((8, 19), f"Ruptures (cercle rouge vif) : {len(echecs)} {'(AUCUNE)' if not echecs else echecs[:3]}. Un ouvrier gere le flux : poste d'entree (portillon) et poste de sortie (porte de tri).", fill=(0, 0, 0))
    out.save(chemin_png, quality=92) if chemin_png.endswith('.jpg') else out.save(chemin_png); return n, len(echecs)


L8.plan_vivants = plan_vivants; L8.allees_sale_propre = allees_sale_propre; L8.conduite8 = conduite8; L8.preuve_flux = preuve_flux
L8.T7 = os.path.join(ICI, 'travail', 'v8')

if __name__ == '__main__':
    a = sys.argv[1:]; brut = 'GABARIT'
    if a and a[0] == '--brut': brut = a[1]; a = a[2:]
    elif a and a[0] == '--gabarit': a = a[1:] or ['0']
    for sd in a:
        sortie = os.path.join(L8.T7, 'cand', f'laiterie_v9_int_{sd}'); f, log, rupt = L8.finaliser(int(sd), brut, sortie, graine=int(os.environ.get('GI', '11')))
        print(sd, f, 'éléments', len(log), 'visibilité min', min(l.get('visible', 1) for l in log if 'visible' in l), 'ruptures', rupt)
