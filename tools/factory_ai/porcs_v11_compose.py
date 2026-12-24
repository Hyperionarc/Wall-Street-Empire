#!/usr/bin/env python3
"""Exterieur cochons v6 (refus audit ext v5 : F+6 camion-citerne a lait aux silos, F+5 pas d'humain actif / pas d'activite, F+3/F+8 semis uniforme).
Reprend la chaine v5 (base FLUX 201, retouches, ecarte, sans_halo) ; NOUVEAUX : camion-silo pneumatique (citerne repeinte), 5 humains en action, porcs en groupes (autour des auges, a l'ombre de l'abri, dans la bauge, a l'abreuvoir),
sol pietine autour des auges et abreuvoirs, traces de roues. Aucun appel FLUX."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ouvertures_porcs as OV, porcs_v11_velux as VX, porcs_v3_compose as PC, porcs_v4_compose as P4, porcs_v5_compose as P5
import porcs_v2_compose as C2, porcs_v2_equip as EQ, scenes_poulets2 as S2m
import dossier_porcs_v3 as D, scenes_porcs3 as S3, porcs_v6_camion as CAM, porcs_v10_couloir as CL, porcs_v10_sprites as SP, porcs_v10_sol as SOL, grade_anno as GA
NOM = 'ferme_cochons_ext_v11'; T3 = PC.T3; GRAINE_PORCS = 61
FHD = PC.FHD
C2.ROBES['boue'] = (0.72, 0.54, 0.44); C2.ROBES['boue_claire'] = (0.84, 0.66, 0.56); C2.ROBES['pie'] = (0.95, 0.92, 0.90)
REV = {(tuple(v) if v is not None else None): k for k, v in C2.ROBES.items()}


# ------------------------------------------------------------------ obstacles et validation (meme logique que P5.ecarte)
def hull_mask(cam_, shape, u0, u1, v0, v1, z0, z1):
    from scipy.spatial import ConvexHull
    P = np.array([cam_.p(u, v, z)[:2] for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)]); h = ConvexHull(P); m = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(P[i]) for i in h.vertices], fill=255); return np.asarray(m) > 0


def corps_equipements(cam_, shape):
    """Masques (par equipement) du CORPS de l'auge / de l'abreuvoir (sans la dalle de beton autour) : les porcs peuvent se tenir sur la dalle."""
    out = []
    for (nom, u, v) in PC.EQUIP:
        if nom == 'auge': m = hull_mask(cam_, shape, u - 3.0, u + 3.0, v - 0.45, v + 0.45, 0.0, 0.9)
        else: m = hull_mask(cam_, shape, u - 0.8, u + 0.8, v - 0.8, v + 0.8, 0.0, 1.9)
        out.append(dict(nom=nom, u=u, v=v, mask=m))
    return out


class Zone:
    def __init__(self, cam_, M):
        self.cam, self.M = cam_, M; self.H, self.W = M['parc'].shape; self.parc = ndi.binary_erosion(M['parc'], iterations=4)
        self.corps = corps_equipements(cam_, (self.H, self.W)); occ = {o['nom']: o for o in json.load(open(P5.V3_META)).get('occulteurs', [])} if False else None
        sc, meta = S3.exterieur_porcs3(); oc = {o['nom']: o for o in meta['occulteurs']}
        dalle = S2m.masque_occulteurs(cam_, [dict(nom='dalle', rect=[(D.DALLE_AUGES[0], D.DALLE_AUGES[1]), (D.DALLE_AUGES[2], D.DALLE_AUGES[3])], haut=0.3)], marge=3)
        a = D.ABRI; roof = hull_mask(cam_, (self.H, self.W), a[0], a[2], a[1], a[3], 2.4, 3.8)
        self.corpsm = np.logical_or.reduce([c['mask'] for c in self.corps]); self.obst = ndi.binary_dilation(dalle | roof, iterations=3); self.obst_toit = ndi.binary_dilation(roof, iterations=3)
    def plein(self, p):
        m, x0, y0 = P5.masque_porc(p); full = np.zeros((self.H, self.W), bool); yc0, xc0 = max(0, y0), max(0, x0); yc1, xc1 = min(self.H, y0 + m.shape[0]), min(self.W, x0 + m.shape[1])
        if yc1 > yc0 and xc1 > xc0: full[yc0:yc1, xc0:xc1] = m[yc0 - y0:yc1 - y0, xc0 - x0:xc1 - x0]
        return full
    def libre(self, p, autres, marge=2):
        ob = self.obst_toit if p.get('grp') == 'dalle' else self.obst                                  # v11 : les porcs de la dalle des auges se tiennent SUR la dalle (au sol)
        if not (0 <= p['x'] < self.W and 0 <= p['y'] < self.H) or not self.parc[p['y'], p['x']] or ob[p['y'], p['x']] or self.corpsm[p['y'], p['x']]: return False
        mm = self.plein(p)
        if (mm & self.corpsm).sum() > 90 or (mm & ob).any() or (mm & self.M['bat']).any() or (mm & ~self.M['parc'] & ~self.M['bat']).sum() > 3: return False
        a = ndi.binary_dilation(mm, iterations=marge)
        for q in autres:
            if abs(p['x'] - q['x']) > 60 or abs(p['y'] - q['y']) > 36: continue
            if (a & self.plein(q)).any(): return False
        return True


def polygone_contient(poly, u, v):
    n = len(poly); ok = False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > v) != (y2 > v) and u < (x2 - x1) * (v - y1) / (y2 - y1) + x1: ok = not ok
    return ok


def plan_porcs(cam_, Z, rnd):
    """Porcs en groupes : (1) 4-6 autour de chaque auge d'angle (cote -v, tete vers l'auge ; deux a l'extremite, tete vers +u) ; (2) groupes le long des 3 auges de la dalle ; (3) couches a l'ombre de l'abri ;
    (4) couches dans la bauge (robe boueuse) ; (5) 1-2 a chaque abreuvoir ; (6) quelques isoles. Les sprites ne regardent que +u (mir) ou +v : tete orientee vers l'auge quand c'est possible."""
    out = []; ROB = ['rose'] * 4 + ['clair'] * 2 + ['rose_fonce'] * 3 + ['duroc'] * 3 + ['duroc_clair'] * 2 + ['pie'] * 4
    G = ['x']
    def mk(u, v, pose, mir, robe=None, k=None):
        x, y = cam_.p(u, v, 0)[:2]; return dict(u=round(u, 2), v=round(v, 2), x=int(round(x)), y=int(round(y)), pose=pose, mir=mir, ech=round(k or rnd.uniform(0.93, 1.07), 3), robe=robe or rnd.choice(ROB), grp=G[0])
    def pose_(u, v, pose, mir, robe=None, essais=60, jit=(0.6, 0.45), k=None):
        for i in range(essais):
            p = mk(u + rnd.uniform(-jit[0], jit[0]) * (1 + i / 20), v + rnd.uniform(-jit[1], jit[1]) * (1 + i / 20), pose, mir, robe, k)
            if Z.libre(p, out): out.append(p); return True
        return False
    for (nom, ut, vt) in [e for e in PC.EQUIP if e[0] == 'auge']:
        G[0] = f'auge_{ut:.0f}_{vt:.0f}'; n = rnd.choice((5, 5, 6)); xs = [-2.6, -1.0, 0.7, 2.3, 3.6][:n]
        for j, du in enumerate(xs): pose_(ut + du, vt - 1.45, 3, False, jit=(0.3, 0.25))
        pose_(ut - 4.2, vt + 0.1, 3, True, jit=(0.3, 0.3))
        for du in rnd.sample([-3.2, -1.6, 0.2, 1.9, 3.5], 3): pose_(ut + du, vt - 2.9, rnd.choice((4, 4, 1, 2)), rnd.random() < 0.5, jit=(0.4, 0.3))
    G[0] = 'dalle'
    for (ut, vt) in ((24.0, 4.5), (30.5, 4.0), (37.75, 4.0)):                           # v11 : dalle des auges FLUX : 2 porcs par auge, cote +v, tete basse dans l'auge (cap -v)
        for du in (-1.0, 1.0): pose_(ut + du, vt + 1.35, 3, 'm_v', jit=(0.25, 0.2))
    G[0] = 'abri'
    for (ua, va) in ((17.6, 8.4), (16.4, 9.9), (14.6, 9.8), (12.6, 10.0), (18.4, 6.6), (10.2, 10.2), (14.4, 8.8), (16.9, 7.6)):          # abri : couches a l'ombre, cote visible sous le bord du toit
        pose_(ua, va, 4, rnd.random() < 0.5, jit=(0.5, 0.35))
    pose_(17.0, 9.9, 1, False, jit=(0.5, 0.3))
    G[0] = 'bauge'
    cx = np.mean([p[0] for p in D.BAUGE]); cy = np.mean([p[1] for p in D.BAUGE])
    for j in range(8):                                                                  # bauge : porcs couches dans la boue
        for _ in range(40):
            u = cx + rnd.uniform(-5.2, 5.2); v = cy + rnd.uniform(-3.8, 3.8)
            if polygone_contient(D.BAUGE, u, v) and pose_(u, v, 4 if j < 7 else 1, rnd.random() < 0.5, rnd.choice(('boue', 'boue_claire', 'rose', 'rose_fonce', 'clair', 'duroc_clair')), essais=3, jit=(0.2, 0.2)): break
    G[0] = 'abreuvoir'
    for k_, (nom, ua, va) in enumerate([e for e in PC.EQUIP if e[0] == 'abreuvoir']):       # v11 : abreuvoirs : 1 porc tete basse a chacun, un 2e a un abreuvoir sur deux (petits groupes, pas d'attroupement)
        pose_(ua - 1.3, va - 0.5, 3, False, jit=(0.3, 0.3))
        if k_ % 2 == 0 and not pose_(ua - 0.1, va - 1.5, 3, False, jit=(0.5, 0.4), essais=200): pose_(ua - 2.2, va + 0.2, 3, True, jit=(0.5, 0.4), essais=200)
    G[0] = 'isole'
    for _ in range(40):                                                                  # isoles : debout / en marche, loin des groupes
        u = rnd.uniform(3, 57); v = rnd.uniform(2, 24); x, y = cam_.p(u, v, 0)[:2]
        if sum(1 for q in out if q['grp'] == 'isole') < 20 and all(abs(x - q['x']) > 34 or abs(y - q['y']) > 19 for q in out): pose_(u, v, rnd.choice((1, 2)), rnd.random() < 0.5, essais=4, jit=(0.2, 0.2))
    return out


def poser_parc6(im, cam_, M, pigs, eq, corps):
    """Dalles/auges d'abord (la dalle est AU SOL : les porcs s'y tiennent), puis tri par profondeur : porcs et CORPS des auges (re-colle par-dessus les porcs situes derriere) ; ombres comme P5.poser_parc."""
    im = im.convert('RGBA'); base = np.asarray(im).copy(); EQs = EQ.sprites(); ombres = Image.new('L', im.size, 0); dr = ImageDraw.Draw(ombres)
    for p in pigs:
        imp, _a = C2.sprite_porc(p['pose'], p['mir'], p['ech'], C2.ROBES[p['robe']]); w = imp.width * 0.40
        dr.ellipse([p['x'] - w * 0.85 + 2.0, p['y'] - w * 0.26 + 0.8, p['x'] + w * 0.95 + 2.0, p['y'] + w * 0.22 + 2.2], fill=150 if p['pose'] != 4 else 165)
    sh = np.asarray(ombres.filter(ImageFilter.GaussianBlur(1.1))).astype(float) / 255
    arr = base[..., :3].astype(float) * (1 - 0.6 * (sh * (M['parc'] & ~M['bat']))[..., None]); im = Image.fromarray(np.dstack([arr, base[..., 3]]).clip(0, 255).astype('uint8'), 'RGBA')
    couche_e = Image.new('RGBA', im.size, (0, 0, 0, 0)); couche_p = Image.new('RGBA', im.size, (0, 0, 0, 0)); eqs = []
    ia = [0]
    for e in eq:
        imp, (ax, ay) = EQs[e['nom']]
        if e['nom'] == 'auge': imp = SOL.variante_auge(imp, ia[0], random.Random(ia[0])); ia[0] += 1
        pos = (round(e['x'] - ax), round(e['y'] - ay)); couche_e.alpha_composite(imp, pos); im.alpha_composite(imp, pos); eqs.append((e, imp, pos))
    corps_m = {(c['nom'], c['u'], c['v']): c['mask'] for c in corps}
    items = [('pig', p['y'], p) for p in pigs] + [('corps', e['y'] + 1.0, (e, imp, pos)) for (e, imp, pos) in eqs]
    for kind, _y, o in sorted(items, key=lambda t: t[1]):
        if kind == 'pig':
            imp, (ax, ay) = C2.sprite_porc(o['pose'], o['mir'], o['ech'], C2.ROBES[o['robe']]); tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(imp, (round(o['x'] - ax), round(o['y'] - ay)))
            a = np.asarray(tmp).copy(); a[M['bat'], 3] = 0; ca = Image.fromarray(a, 'RGBA'); im.alpha_composite(ca); couche_p.alpha_composite(ca)
        else:
            e, imp, pos = o; mk = corps_m.get((e['nom'], e.get('u'), e.get('v')))
            if mk is None: continue
            tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(imp, pos); a = np.asarray(tmp).copy(); a[~mk, 3] = 0; im.alpha_composite(Image.fromarray(a, 'RGBA'))
    return im, couche_p, couche_e


# ------------------------------------------------------------------ sol pietine, traces
def pietinement(im, cam_, M, centres, rnd, force=1.0):
    """Terre battue plus sombre et humide autour des auges et abreuvoirs (pietinement) ; flaque bleutee a l'abreuvoir ; quelques empreintes de boue entre auges."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; m = np.zeros((H, W)); fl = np.zeros((H, W)); yy, xx = np.mgrid[:H, :W]
    for (u, v, r, typ) in centres:
        x, y = cam_.p(u, v, 0)[:2]; d = ((xx - x) / (r * cam_.kx * 0.9)) ** 2 + ((yy - y) / (r * cam_.ky * 1.0)) ** 2; m = np.maximum(m, np.exp(-d * 1.6))
        if typ == 'abreuvoir':
            d2 = ((xx - x + 1) / (r * 0.7 * cam_.kx)) ** 2 + ((yy - y - 2) / (r * 0.7 * cam_.ky)) ** 2; fl = np.maximum(fl, (d2 < 0.55).astype(float))
    rng = np.random.default_rng(7); n = ndi.gaussian_filter(rng.normal(0, 1, (H, W)), 3.0); n = (n - n.mean()) / n.std(); m = np.clip(m * (0.75 + 0.3 * n), 0, 1) * (M['parc'] & ~M['bat']) * force
    fl = ndi.gaussian_filter(fl, 1.0) * (M['parc'] & ~M['bat'])
    out = a[..., :3] * (1 - 0.32 * m[..., None]) + np.array([48, 36, 24]) * 0.32 * m[..., None]
    out = out * (1 - 0.5 * fl[..., None]) + np.array([70, 86, 98]) * 0.5 * fl[..., None]
    return Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'), 'RGBA')


def traces_sol(im, pts_px, rnd, col=(56, 52, 46), alpha=0.35, larg=3):
    """Deux traces de roues (polylignes en pixels) floues : bandes sombres le long du trajet."""
    a = np.asarray(im).astype(float); H, W = a.shape[:2]; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for off in (-larg * 1.6, larg * 1.6):
        d.line([(x, y + off) for (x, y) in pts_px], fill=255, width=larg, joint='curve')
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.1))).astype(float) / 255; n = ndi.gaussian_filter(np.random.default_rng(3).normal(0, 1, (H, W)), 2.2); m = m * np.clip(0.8 + 0.25 * n, 0, 1) * alpha
    out = a[..., :3] * (1 - m[..., None]) + np.array(col, float) * m[..., None]
    return Image.fromarray(np.dstack([out.clip(0, 255), a[..., 3]]).astype('uint8'), 'RGBA')


# ------------------------------------------------------------------ humains en action
def sprite_action(fn, efface_machine=True):
    anc = json.load(open(os.path.join(FHD, 'ancres.json')))['poses/' + fn + '.png']; im = Image.open(os.path.join(FHD, 'poses', fn + '.png')).convert('RGBA')
    if efface_machine:
        a = np.asarray(im).copy(); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; a[((xx >= 58) & (yy >= 88)) | ((xx >= 88) & (yy >= 78)), 3] = 0; im = Image.fromarray(a, 'RGBA')
    ys = np.nonzero(np.asarray(im.getchannel('A')) > 40)[0]; hs = anc['ancre_y'] - ys.min(); kz = 9.8073; kx = 8.0
    return im, dict(ancre_sol=[anc['ancre_x'], anc['ancre_y']], kx_gen=kx * hs / (1.75 * kz), dims_m=[0.6, 0.6], mains=[74.0, 82.0])


def mains_px(cam_, it, meta):
    """Position ecran des mains d'un ouvrier pose (sprite non retourne : mains a (74, 82) ; retourne si cap 'u')."""
    ech = cam_.kx / meta['kx_gen'] * it['facteur']; x, y = cam_.p(it['u'], it['v'], it.get('z', 0.0))[:2]; ax, ay = meta['ancre_sol'][0] * ech, meta['ancre_sol'][1] * ech; mx, my = meta['mains'][0] * ech, meta['mains'][1] * ech
    if it['cap'] == 'u': return x + (mx - ax) * -1.0 + 0.0, y - ay + my       # sprite retourne : x' = largeur - x
    return x - ax + mx, y - ay + my


def hose_px(im, A, B, sag=5.0, col=(30, 30, 34), epais=2.4, clair=(92, 96, 104)):
    sc = 3; big = Image.new('RGBA', (im.width * sc, im.height * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(big); pts = []
    for t in np.linspace(0, 1, 30): x = A[0] + (B[0] - A[0]) * t; y = A[1] + (B[1] - A[1]) * t + sag * math.sin(math.pi * t); pts.append((x * sc, y * sc))
    d.line(pts, fill=col + (255,), width=int(epais * sc), joint='curve'); d.line([(x, y - 0.9 * sc) for x, y in pts], fill=clair + (255,), width=max(1, int(0.8 * sc)), joint='curve')
    big = big.resize(im.size, Image.LANCZOS); out = im.convert('RGBA'); out.alpha_composite(big); return out


# ------------------------------------------------------------------ composition
QUAI_UV = (49.29, 46.05)
ACT_POS = [('silo_raccord', 'ouvrier_gilet_orange_machine', 60.0, 41.0, 'v', ''), ('camion_vanne', 'ouvrier_h3_machine', 59.57, 43.58, 'v', ''), ('seau_auge', 'ouvrier_gilet_bleu_machine', 28.6, 12.9, 'v', ''),
           ('brouette', 'ouvrier_gilet_orange_machine', 33.5, 8.6, 'v', ''), ('fosse_pompage', 'ouvrier_h3_machine', 31.0, 52.4, 'v', '')]
OUV6 = [  # (cle, sprite_fn, machine_effacee, u, v, z, cap, role)
    ('quai', 'ouvrier_gilet_bleu_marche', False, QUAI_UV[0], QUAI_UV[1], 1.3, 'v', 'quai'),
    ('sas', 'ouvrier_gilet_bleu_marche', False, 9.4, 48.6, 0.0, 'v', 'sas'),
    ('equarrissage', 'ouvrier_h2_debout', False, 7.7, 54.0, 0.0, 'v', 'equarrissage'),
]


def composer_v11(sortie=None, graine=GRAINE_PORCS):
    PC.FACT['ouvrier'] = 1.08                                                                   # audit F+10 : ouvriers a 1,75 m (x1,2 par rapport a v7)
    sc, meta = S3.exterieur_porcs3(); cam_ = sc.cam; mes = {}; rnd = random.Random(graine)
    base_png = os.path.join(T3, 'base', f'{PC.NOM}_base_{P5.GRAINE_FLUX}.png')
    bim = PC.retire_parasites(Image.open(base_png).convert('RGBA'), P5.GRAINE_FLUX, cam_)
    bim = P5.retire_cloture_toit(bim, cam_, meta, mes); bim = P5.retire_blob_quai(bim, mes); bim = P5.nettoie_alpha(bim, mes)
    bim = VX.poser_velux(bim, cam_)                                                              # v11 : 4 fenetres de toit alignees sur le pan visible (face +v)
    M = PC.masques(cam_, meta); C2.E_PORC = 2.0 * P5.ECH_PORC / 1.7; C2.sprite_porc = (lambda pose, mir, ech, col=None: SP.sprite_porc9(pose, mir, ech, col, REV.get(tuple(col) if col is not None else None, 'rose')))
    sans_vivants = bim.copy()
    # sol pietine (avant les sprites)
    centres = [(e[1], e[2], 2.3, e[0]) for e in PC.EQUIP] + [(ut, 4.7, 3.2, 'auge') for ut in (24.5, 32.0, 39.5)]
    bim = pietinement(bim, cam_, M, centres, rnd)
    # traces de roues devant le quai/sur le couloir d'aliment (pixels) : de l'apron vers le couloir des silos
    bim = traces_sol(bim, [tuple(cam_.p(u, v, 0)[:2]) for (u, v) in ((38.0, 55.0), (47.0, 55.2), (54.0, 54.0), (58.0, 51.0), (58.2, 44.0))], rnd, (60, 56, 52), 0.18, 2)
    bim = SOL.relief_sol(bim, M, rnd)
    drink = [(e[1], e[2]) for e in PC.EQUIP if e[0] == 'abreuvoir']; cand = [(u + 1.3, v + 1.0) for (u, v) in drink] + [(u + 0.8, v + 2.6) for (n_, u, v) in [(e[0], e[1], e[2]) for e in PC.EQUIP if e[0] == 'auge']] + [(rnd.uniform(4, 56), rnd.uniform(3, 23)) for _ in range(14)]
    bim, mflaq = SOL.flaques(bim, cam_, M, rnd, cand)
    bim = CL.fond(bim, cam_, rnd)
    Z = Zone(cam_, M); pigs = plan_porcs(cam_, Z, rnd)
    pigs = [q for q in pigs if not (q['u'] > 55.0 and q['v'] > 23.0)]                                               # rien dans le couloir ni a son entree, sauf les porcs ajoutes ci-dessous
    from collections import Counter
    quota = dict(isole=2, dalle=6, abreuvoir=9)                                                                  # porcs plus petits : plus de places libres -> on garde 45-60 porcs au total
    vus = Counter(); gard = []
    for q in pigs:
        g = q['grp'] if q['grp'] in quota else None
        if g: vus[g] += 1
        if g and vus[g] > quota[g]: continue
        gard.append(q)
    pigs = gard; ok_ = []                                                                                           # distance minimale entre pieds 1,1 m (cochon de 1,5 m)
    for q in pigs:
        if all((q['u'] - o['u']) ** 2 + (q['v'] - o['v']) ** 2 >= 1.1 ** 2 for o in ok_): ok_.append(q)
    pigs = ok_
    for (u, v, pose, mir) in ((58.0, 28.8, 2, False), (58.05, 32.9, 2, False), (57.95, 36.6, 1, False), (58.1, 26.9, 2, False), (56.3, 41.85, 2, 'm_u')):      # vers la trappe : N-S cap +v, E-O cap -u
        x, y = cam_.p(u, v, 0)[:2]; pigs.append(dict(u=u, v=v, x=int(round(x)), y=int(round(y)), pose=pose, mir=mir, ech=round(rnd.uniform(0.97, 1.03), 3), robe=rnd.choice(('rose', 'rose_fonce', 'duroc', 'clair')), grp='couloir'))
    pw = [cam_.p(u, v, 0)[:2] for (_c, _f, u, v, _cap, _t) in ACT_POS]                                   # les porcs ne se tiennent pas sous / dans les ouvriers
    pigs = [q for q in pigs if all(not (abs(q['x'] - x) < 22 and -10 < q['y'] - y < 24 or abs(q['x'] - x) < 16 and abs(q['y'] - y) < 30) for (x, y) in pw)]
    # eq pour poser_parc
    v3 = json.load(open(P5.V3_META)); im, couche_p, couche_e = poser_parc6(bim, cam_, M, pigs, v3['equipements'], Z.corps)
    im = CL.devant(im, cam_)
    items = []; PC.combo_tracteur_tonne()
    def add(nom_spr, u, v, cap, fk, spr=None, **kw):
        spr = spr or PC.sprite_vehicule(nom_spr)
        if spr is not None and nom_spr in ('camion_betail', 'tracteur_tonne', 'camion_citerne', 'camion_aliment', 'voiture_a', 'voiture_b', 'voiture_c', 'bac_equarrissage') and not isinstance(spr, tuple): pass
        items.append(dict(nom=nom_spr, u=u, v=v, cap=cap, facteur=PC.FACT[fk], spr=spr, **kw))
    camion = None
    for (nom, u, v, cap, f) in D.VEHICULES:
        if nom == 'tracteur_tonne': add('tracteur_tonne', u, v, cap, 'tracteur_tonne', spr=(lambda s: (P5.sans_halo(s[0]), s[1]))(PC.sprite_vehicule('tracteur_tonne')))
        elif nom == 'camion_citerne':
            s0, m0 = PC.sprite_vehicule('camion_citerne'); s0 = P5.ferme_trous_citerne(P5.sans_halo(s0)); s1, T = CAM.camion_aliment(s0); camion = (nom, u, v)
            add('camion_citerne', u, v, cap, 'camion_citerne', spr=(s1, m0), role='camion-silo pneumatique (cuve blanche mate, 3 trappes) ; cle historique camion_citerne')
        else: add(nom, u, v, cap, nom, spr=(lambda s: (P5.sans_halo(s[0]), s[1]))(PC.sprite_vehicule(nom)))
    for (nom, u, v, cap) in D.VOITURES: add(nom, u, v, cap, 'voiture', spr=(lambda s: (P5.sans_halo(s[0]), s[1]))(PC.sprite_vehicule(nom)))
    for (nom, u, v) in D.BACS: add(nom, u, v, 'v', 'bac_equarrissage', spr=(lambda s: (P5.sans_halo(s[0]), s[1]))(PC.sprite_vehicule(nom)))
    sl = D.SILOS[-1]; vc = [x for x in D.VEHICULES if x[0] == 'camion_citerne'][0]
    ACT = [  # humains en action : cle, sprite, u, v, cap, verbe
        ('silo_raccord', 'ouvrier_gilet_orange_machine', 60.0, 41.0, 'v', "branche le flexible d'aliment au silo"),
        ('camion_vanne', 'ouvrier_h3_machine', 59.57, 43.58, 'v', "ouvre la vanne de decharge du camion-silo"),
        ('seau_auge', 'ouvrier_gilet_bleu_machine', 28.6, 12.9, 'v', "verse un seau de granules dans l'auge"),
        ('brouette', 'ouvrier_gilet_orange_machine', 33.5, 8.6, 'v', "pousse une brouette de paille vers la bauge"),
        ('fosse_pompage', 'ouvrier_h3_machine', 31.0, 52.4, 'v', "brasse le lisier de la fosse avec une perche"),
    ]
    acts = []
    for (cle, fn, u, v, cap, verbe) in ACT:
        spr = sprite_action(fn); add('ouvrier_' + cle, u, v, cap, 'ouvrier', spr=spr, ordre=u + v + 0.5); acts.append(dict(cle=cle, sprite=fn, u=u, v=v, verbe=verbe))
    for (cle, fn, mach, u, v, z, cap, role) in OUV6: add('ouvrier_' + cle, u, v, cap, 'ouvrier', spr=sprite_action(fn, False), z=z, ordre=u + v + 0.5)
    # flexible d'aliment : de l'arriere du camion (vanne) au raccord du silo (tenu par l'ouvrier)
    im, items = PC.poser_sprites(im, cam_, items)
    # accessoires a la main (apres les sprites) : seau + granules, brouette de paille, flexible de pompage
    by = {it['nom']: it for it in items}
    def mains(cle): it = by[cle]; return mains_px(cam_, it, it['spr'][1])
    d = ImageDraw.Draw(im)
    hx, hy = mains('ouvrier_seau_auge'); d.ellipse([hx - 2.4, hy - 1.2, hx + 2.4, hy + 3.4], fill=(226, 112, 28, 255)); d.ellipse([hx - 2.4, hy - 1.6, hx + 2.4, hy + 0.4], fill=(120, 90, 56, 255))
    for k in range(9): d.point((hx - 3 - k * 0.5 + rnd.uniform(-.8, .8), hy + 1 + k * 1.6 + rnd.uniform(-.5, .5)), fill=(140, 104, 62, 255))
    hx, hy = mains('ouvrier_brouette'); d.polygon([(hx + 1, hy - 1), (hx + 10, hy + 3), (hx + 8, hy + 8), (hx - 1, hy + 4)], fill=(58, 98, 72, 255)); d.polygon([(hx + 1, hy - 3), (hx + 10, hy + 1), (hx + 9, hy + 3), (hx, hy - 1)], fill=(214, 186, 96, 255))
    d.ellipse([hx + 8, hy + 6, hx + 13, hy + 10], fill=(24, 24, 26, 255)); d.line([(hx, hy), (hx - 4, hy + 4)], fill=(200, 160, 40, 255), width=1)
    hx, hy = mains('ouvrier_fosse_pompage'); d = ImageDraw.Draw(im)
    d.line([(hx, hy), (hx - 9, hy - 15)], fill=(150, 152, 158, 255), width=1); d.line([(hx + 0.6, hy), (hx - 8.4, hy - 15)], fill=(70, 72, 78, 255), width=1)
    hx, hy = mains('ouvrier_silo_raccord'); B = (651.0, 522.0); A = (629.5, 541.0)                       # B : pied de la colonne de remplissage du silo 3 ; A : vanne arriere du camion
    im = hose_px(im, A, B, sag=-8.0, col=(30, 30, 34), epais=2.6); d = ImageDraw.Draw(im)
    d.ellipse([B[0] - 2.0, B[1] - 2.0, B[0] + 2.0, B[1] + 2.0], fill=(176, 180, 186, 255), outline=(70, 72, 78, 255)); d.ellipse([A[0] - 1.6, A[1] - 1.6, A[0] + 1.6, A[1] + 1.6], fill=(176, 180, 186, 255), outline=(70, 72, 78, 255))
    sortie = sortie or os.path.join(T3, "v11"); os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    im.save(os.path.join(sortie, '_meta', 'avant_etalonnage.png'), compress_level=3)
    P_ = lambda u, v, z=0.0: tuple(float(t) for t in cam_.p(u, v, z)[:2])
    emis = [(*P_(52.0, 41.75, 3.3), 2.4, (120, 190, 255), 0.9), (*P_(47.7, 44.46, 2.6), 1.8, (255, 210, 120), 0.7)]                  # panneau lumineux de la trappe ; feu du quai
    im = GA.grader(im, lampes=[], emissions=emis, humide=mflaq, reflets=(), vignette=0.14, gamma=1.55, gain=1.17, chaud=0.09, froid=0.09)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    mb = dict(v3); mb.update(scene=NOM, E_porc=C2.E_PORC, porcs=pigs, retouches=mes, actions=acts, graine_pose=graine,
                              sprites=[{k: v for k, v in it.items() if k in ('nom', 'u', 'v', 'cap', 'facteur', 'z', 'bbox', 'role')} for it in items])
    couche_p.save(os.path.join(sortie, '_meta', 'couche_animaux.png')); couche_e.save(os.path.join(sortie, '_meta', 'couche_equipements.png'))
    ab = json.load(open(os.path.join(T3, 'base', 'ancres.json'))); json.dump({NOM + '.png': ab[f'{PC.NOM}_base_{P5.GRAINE_FLUX}.png']}, open(os.path.join(sortie, 'ancres.json'), 'w'), indent=1)
    sans_vivants.save(os.path.join(sortie, '_meta', 'sans_vivants.png')); mb['base'] = os.path.relpath(os.path.join(sortie, '_meta', 'sans_vivants.png'), PC.RACINE)
    json.dump(mb, open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1)
    return f, pigs, mes


if __name__ == '__main__':
    f, pigs, mes = composer_v11(); print(f, len(pigs), 'porcs')
