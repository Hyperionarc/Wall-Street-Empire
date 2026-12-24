#!/usr/bin/env python3
"""INTÉRIEUR v8 : le MÊME bâtiment que l'extérieur v7 (scenes_laiterie7), même échelle métrique.
  4 rangs de logettes (104), vaches TÊTE au cornadis / ARRIÈRE vers l'allée, allées de raclage sale/propre, passages transversaux, allée de bout -> aire d'attente -> entrée unique du carrousel
  -> 16 postes avec griffes -> sortie -> couloir de retour (porte de tri) -> passage 2 -> étable.  Preuve de flux : flèches de tous les trajets projetées sur l'image.
  Sans brut FLUX : le gabarit sert de décor (essai de composition) :  /root/imggen/venv/bin/python laiterie8_int.py --gabarit 1
  Avec brut :  GI=11 /root/imggen/venv/bin/python laiterie8_int.py --brut chemin.png 801"""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie7 as S7
import laiterie7_int as L7
import interieur_compose as IC, vaches_v3_lib as VL, fermes_post as FP, laiterie3_int as L3, laiterie5_int as L5
IC.BROUTE_FOND = False; IC.TH_PROFIL = 0.8
CARRE = S7.CARRE; CU, CV, HP = CARRE['cu'], CARRE['cv'], CARRE['h']
L7.CU, L7.CV, L7.HP = CU, CV, HP; L7.RC = CARRE['r_cow']; L7.NB = CARRE['nb']; L7.VIDES = (0, CARRE['nb'] - 1)
E_COW = float(os.environ.get('E_COW', '1.0')); E_CARR = float(os.environ.get('E_CARR', '0.9')); H_HUM = 1.75
NOM = 'ferme_bovins_int_v8'
T7 = os.path.join(ICI, 'travail', 'v7')
ROBES = ['holstein'] * 6 + ['pie_rousse'] * 2 + ['rousse_claire']


# ---------------------------------------------------------------- sol des allées : sale devant le racleur, propre derrière (masque = pixels du gabarit qui sont exactement le sol d'allée)
def allees_sale_propre(vide, cam, tpl, spec):
    """spec : liste de (nom_allée, v_racleur) ; sale = v > v_racleur (lisier), propre = v < v_racleur. Le masque est le sol d'allée du gabarit (couleur exacte), érodé de 1 px : rien n'est peint sur une barrière, une logette ou un équipement."""
    a = np.asarray(vide).astype(float); H, W = a.shape[:2]; U, V = L7.monde_inverse(cam, W, H); rgb = a[..., :3]
    t = np.asarray(tpl.convert('RGB')).astype(int); plan = (np.abs(t - np.array([160, 158, 152])).max(axis=2) <= 2)
    plan = ndi.binary_erosion(plan, iterations=1)
    n1 = L7.bruit((H, W), 1.0, 5); n2 = L7.bruit((H, W), 5, 6); n3 = L7.bruit((H, W), 2.2, 8); n4 = L7.bruit((H, W), 11, 9)
    out = a.copy()
    for (nom, v_rac) in spec:
        u0, u1 = S7.BU[nom]; bande = plan & (U > u0 + 0.05) & (U < u1 - 0.05) & (V > 3.4) & (V < 44.6)
        front = v_rac + 0.5 * L7.bruit((H, W), 8, 3) * 0.5 + 0.25 * L7.bruit((H, W), 3, 4)
        sale = bande & (V > front); propre = bande & (V <= front)
        nappe = ndi.binary_opening(((n2 * 0.8 + n4 * 0.5 + 0.35) > 0) & sale, iterations=1)
        cov = ndi.gaussian_filter(nappe.astype(float), 0.55)[..., None]; bord = nappe & ~ndi.binary_erosion(nappe, iterations=1); bordf = ndi.gaussian_filter(bord.astype(float), 0.5)[..., None]
        trainee = (np.sin(U * 17.0 + 3.0 * n4) > 0.55) & sale & (V < v_rac + 7.0)
        base = np.array([58, 44, 27.0]) + n3[..., None] * 5 + trainee[..., None] * np.array([-14, -11, -8.0])
        flaq = (n2 > 1.15) & nappe; fl = ndi.gaussian_filter(flaq.astype(float), 0.55)[..., None]; base = base * (1 - fl) + np.array([88, 86, 74.0]) * fl
        bz = ndi.gaussian_filter(((L7.bruit((H, W), 2.0, 7) > 1.45) & sale).astype(float), 0.5)[..., None]; base = base * (1 - bz) + np.array([36, 28, 15.0]) * bz
        pro = ndi.gaussian_filter(propre.astype(float), 1.0)[..., None]
        stries = np.sin((U * 11.0) + 2.5 * n2) * 0.5 + 0.5
        clair = np.array([176, 170, 158.0]) + (n1[..., None] * 3.0) + (stries[..., None] - 0.5) * 13
        joints = (np.abs(((V + 0.0) % 3.0) - 1.5) > 1.44).astype(float)[..., None]; clair = clair + L7.bruit((H, W), 0.8, 12)[..., None] * 4.5 - joints * 26
        res = out[..., :3] * (1 - cov - pro).clip(0, 1) + base * cov + clair * pro
        res = res * (1 - bordf * 0.6) + np.array([112, 92, 62.0]) * bordf * 0.6
        d = np.abs(V - (v_rac + 0.9)); tas = np.exp(-(d / 0.5) ** 2) * (bande & (U > u0 + 0.4) & (U < u1 - 0.4)).astype(float); tas = ndi.gaussian_filter(tas, 1.5)[..., None]
        res = res * (1 - tas * 0.65) + np.array([40, 32, 18.0]) * tas * 0.65
        m = (sale | propre)[..., None]; out[..., :3] = np.where(m, res, out[..., :3])
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'), 'RGBA')


# ---------------------------------------------------------------- plan des vivants
def plan_vivants(seed=3):
    rnd = random.Random(seed); cows = []                                        # (u, v, cap, mode, type_log)
    for l in S7.logettes():
        if rnd.random() < 0.14: continue                                         # logettes vides : ~86 % d'occupation (une vache couchée n'a pas de sprite : on laisse le lit visible)
        mode = 'broute' if rnd.random() < 0.45 else 'debout'
        cows.append(dict(u=l['u'] + rnd.uniform(-0.12, 0.12), v=l['v'] + rnd.uniform(-0.1, 0.1), th=l['cap'], mode=mode, zone='logette', rang=l['rang'], bloc=l['bloc'], i=l['i']))
    walk = [(37.9, 12.0, math.pi / 2), (37.9, 25.0, math.pi / 2), (37.9, 37.5, math.pi / 2), (49.9, 9.0, math.pi / 2), (49.9, 36.5, math.pi / 2),    # allées de raclage : elles vont vers l'allée de bout
            (47.0, 43.0, math.pi), (40.0, 43.1, math.pi), (34.0, 43.2, math.pi), (53.0, 43.1, math.pi),                                                # allée de bout, vers l'ouest : vers la sortie
            (36.5, 18.4, 0.0), (47.5, 30.9, 0.0),                                                                                                       # passages transversaux
            (34.0, 31.4, math.pi), (32.3, 31.4, math.pi)]                                                                                               # retour par le passage 2 (vers l'étable : cap +u)
    for (u, v, th) in walk[:-2]: cows.append(dict(u=u, v=v, th=th, mode='marche', zone='allee'))
    cows.append(dict(u=34.2, v=31.4, th=0.0, mode='marche', zone='retour')); cows.append(dict(u=36.7, v=31.5, th=0.0, mode='marche', zone='retour'))
    # aire d'attente : ~16 vaches serrées face à l'entrée du carrousel (cap -u), couloir d'entrée : 1 vache
    slots = [(u, v) for u in (22.6, 25.2, 27.8, 30.0) for v in (34.5, 36.0, 37.5, 39.0, 40.5, 42.0, 43.5)]
    rnd.shuffle(slots)
    for (u, v) in slots[:17]: cows.append(dict(u=u + rnd.uniform(-0.3, 0.3), v=v + rnd.uniform(-0.2, 0.2), th=math.pi + rnd.uniform(-0.45, 0.45), mode='debout', zone='attente'))
    cows.append(dict(u=20.4, v=38.5, th=math.pi, mode='marche', zone='entree'))
    # couloir de retour : file de 4 vaches qui marchent vers l'étable, 1 vache qui descend du carrousel
    for u in (20.6, 23.4, 29.7): cows.append(dict(u=u, v=31.2, th=0.0, mode='marche', zone='retour'))
    cows.append(dict(u=18.3, v=34.2, th=-math.pi / 2, mode='marche', zone='sortie'))
    hp = [(h[1], h[2]) for h in HUMAINS if math.hypot(h[1] - CU, h[2] - CV) > 4]                                 # aucune vache à moins de 1,9 m (écran) d'un ouvrier hors fosse : il reste entièrement visible
    return [c for c in cows if not any(math.hypot(c['u'] - u, c['v'] - v) < 2.3 for (u, v) in hp)]


HUMAINS = [   # (nom, u, v, cap, miroir)
    ('ouvrier_traire', CU - 1.0, CV + 1.15, math.pi / 2, False), ('ouvrier_spray', CU - 1.25, CV - 1.20, 5 * math.pi / 4, False), ('ouvrier_tablette', CU + 1.55, CV - 0.55, math.pi / 4, False),
    ('ouvrier_racloir', 49.0, 23.5, math.pi / 2, False),              # racle l'allée A2 : sale derrière (v > 23.5), propre devant
    ('ouvrier_brouette', 43.9, 33.8, math.pi / 2, False),             # pousse le foin le long de la table F2
    ('ouvrier_berger', 29.0, 41.5, math.pi, True),                     # pousse la dernière vache de l'aire d'attente
    ('ouvrier_tablette', 26.6, 29.95, 0.0, False),                      # à la porte de tri du couloir de retour
]
V_RAC = {'A2': 23.5, 'A1': 33.0}


def e_humain(nom, gen, cam):
    im, meta = gen[nom][0]; H = im.getchannel('A').getbbox(); h = H[3] - H[1]
    return H_HUM * meta['kx_gen'] / h


# ---------------------------------------------------------------- composition
def composer8(base, cam, gen, cows, graine=11):
    rnd = random.Random(graine); im = base.convert('RGBA'); W, H = im.size
    arr = np.asarray(im).astype(float); lum = arr[..., :3] @ np.array([0.299, 0.587, 0.114])
    items = []; ombres = Image.new('L', im.size, 0); log = []; ops = []
    def eclairage(x, y):
        loc = lum[max(0, int(y) - 5):int(y) + 5, max(0, int(x) - 12):int(x) + 12]; fl = float(np.median(loc)) if loc.size else 150.0
        return float(np.clip(0.52 + 0.55 * fl / 200.0, 0.62, 1.02))
    def ajoute(spr, anc, u, v, z, nom, th=None, prof=0.0, extra=None):
        x, y = cam.p(u, v, z); x0, y0 = round(x - anc[0]), round(y - anc[1])
        items.append((u + v + prof, spr, (x0, y0), x, y, len(log))); IC.ombre_sol(ombres, x + 2, y, spr.width * 0.7)
        log.append(dict(nom=nom, u=round(u, 2), v=round(v, 2), z=z, th=None if th is None else round(th, 2), bbox=[x0, y0, spr.width, spr.height], **(extra or {})))
    for c in cows:                                                                  # toutes les vaches du plan (logettes, allées, attente, retour)
        r = IC.sprite_vache(cam, E_COW * rnd.uniform(0.97, 1.03), c['th'], rnd, gen, rnd.choice(ROBES), broute=(c['mode'] == 'broute'))
        if r: ajoute(r[0], r[1], c['u'], c['v'], 0.0, 'vache', c['th'], extra=dict(type=r[2], zone=c['zone'], mode=c['mode'], rang=c.get('rang'), bloc=c.get('bloc'), i=c.get('i')))
    nb_claw = 0
    for k in range(CARRE['nb']):                                                    # carrousel : un poste = une vache = une griffe
        if k in L7.VIDES: continue
        a = 2 * math.pi * (k + 0.5) / CARRE['nb']; r = L7.sprite_poste(cam, a, rnd, gen, E=E_CARR, robe=L7.ROBES[k % len(L7.ROBES)])
        if not r: continue
        ajoute(r[0], r[1], CU + CARRE['r_cow'] * math.cos(a), CV + CARRE['r_cow'] * math.sin(a), HP, 'vache_carrousel', a, extra=dict(type=r[2], poste=k))
        dx, dy = IC.cap_ecran(a); face = (dy > 0 and abs(dx) / math.hypot(dx, dy) < 0.88)
        ops.append(L7.griffe(cam, a, face)); nb_claw += 1
    for (nom, u, v, th, flip) in HUMAINS:
        r = IC.sprite_humain(cam, e_humain(nom, gen, cam), nom, gen, flip)
        if r: ajoute(r[0], r[1], u, v, HP if nom in ('ouvrier_traire', 'ouvrier_spray', 'ouvrier_tablette') and math.hypot(u - CU, v - CV) < 3 else 0.0, nom, th, prof=1.5)
        else: log.append(dict(nom=nom, manque=True))
    ops += L7.anneau_segments(cam) + conduite8(cam) + L7.ecran_moyeu(cam)
    ombres = ombres.filter(ImageFilter.GaussianBlur(1.1)); sm = np.asarray(ombres).astype(float) / 255; al = arr[..., 3] > 128
    arr[..., :3] *= (1 - 0.42 * (sm * al)[..., None]); im = Image.fromarray(arr.astype('uint8'), 'RGBA')
    cl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    liste = [(p, 'spr', s, pos, x, y, log[_i]['nom'] == 'vache_carrousel') for (p, s, pos, x, y, _i) in items] + [(p, 'op', t, None, None, None, False) for (p, t) in ops]
    for (p, typ, s, pos, x, y, carr) in sorted(liste, key=lambda t: t[0]):
        if typ == 'spr':
            a = np.asarray(s).astype(float); a[..., :3] = np.clip(a[..., :3] * eclairage(x, y), 0, 255)
            if carr: cl = L7.separe(cl, a, pos)
            cl.alpha_composite(Image.fromarray(a.astype('uint8'), 'RGBA'), pos)
        else: cl.alpha_composite(s[0], (s[1][0], s[1][1]))
    im.alpha_composite(cl)
    ordre = sorted(items, key=lambda t_: t_[0]); devant = np.zeros((H, W), bool)
    for (p, s, pos, x, y, i) in reversed(ordre):
        mk = np.zeros((H, W), bool); a = np.asarray(s.getchannel('A')) > 90; h, w = a.shape; ys, xs = max(0, pos[1]), max(0, pos[0]); ye, xe = min(H, pos[1] + h), min(W, pos[0] + w)
        if ye > ys and xe > xs: mk[ys:ye, xs:xe] = a[ys - pos[1]:ye - pos[1], xs - pos[0]:xe - pos[0]]
        log[i]['visible'] = round(float((mk & ~devant).sum() / max(1, mk.sum())), 3); devant |= mk
    return im, log, nb_claw


def conduite8(cam):
    """Conduite de lait en inox : anneau (côté ouest) -> collecteur au-dessus des cuves."""
    pts = [(CU - L7.R_ANNEAU, CV, L7.Z_ANNEAU), (CU - 3.3, CV, L7.Z_ANNEAU), (CU - 5.0, CV + 0.4, 3.0), (S7.TANKS[1] + 0.2, 39.5, 3.0), (S7.TANKS[0], 39.5, 3.0)]
    return [(CU + CV - 2.8, L7.tube_ecran(cam, pts, 3.6, (196, 201, 208)))]


# ---------------------------------------------------------------- preuve de flux
def preuve_flux(im, cam, chemin_png):
    """Projette sur l'image finale le trajet de CHAQUE vache de logette (recul dans l'allée -> allée -> sortie -> aire d'attente -> entrée du carrousel) en orange->rouge ; puis le retour (bleu) : toute rupture serait en ROUGE VIF épais. Retourne (nb vaches, nb ruptures)."""
    ok, n, echecs, ch = S7.verifier_circulation()
    S = 2; base = im.convert('RGB').resize((im.width * S, im.height * S), Image.LANCZOS).convert('RGBA'); ov = Image.new('RGBA', base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    P = lambda u, v: tuple(S * c for c in cam.p(u, v, 0.05))
    G = S7.grille()
    for (key, (c1, c2)) in ch.items():
        pts = [P(*p) for p in c1[::3]] + [P(*c1[-1])]; d.line(pts, fill=(255, 140, 0, 90), width=2 * S)
        pts = [P(*p) for p in c2[::3]] + [P(*c2[-1])]; d.line(pts, fill=(30, 90, 255, 70), width=2 * S)
    for l in S7.logettes():
        p0 = S7.point_arriere(l); a = P(l['u'], l['v']); b = P(*p0); d.line([a, b], fill=(255, 220, 0, 230), width=2 * S); d.ellipse([b[0] - 2 * S, b[1] - 2 * S, b[0] + 2 * S, b[1] + 2 * S], fill=(255, 220, 0, 255))
    def fleche(pts_uv, col, w=4):
        pp = [P(*p) for p in pts_uv]; d.line(pp, fill=col, width=w * S)
        (x0, y0), (x1, y1) = pp[-2], pp[-1]; a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1, y1), (x1 - 14 * S * math.cos(a - 0.4), y1 - 14 * S * math.sin(a - 0.4)), (x1 - 14 * S * math.cos(a + 0.4), y1 - 14 * S * math.sin(a + 0.4))], fill=col)
    ROUGE, VERT = (220, 20, 20, 255), (20, 170, 40, 255)
    for nom in ('A1', 'A2'):
        u = sum(S7.BU[nom]) / 2
        for (a, b) in ((3.8, 16.4), (20.4, 29.4), (33.4, 41.2)): fleche([(u, a), (u, b)], (255, 90, 0, 255))
    fleche([(52.0, 43.1), (31.0, 43.1), (24.0, 41.0), (21.5, 38.5), (19.9, 38.5)], (255, 90, 0, 255), 5)
    a0, a1 = CARRE['entree'], CARRE['sortie'] + 2 * math.pi
    fleche([(CU + 3.9 * math.cos(a0 + (a1 - a0) * t / 30), CV + 3.9 * math.sin(a0 + (a1 - a0) * t / 30)) for t in range(31)], (40, 80, 255, 255), 5)
    fleche([(18.4, 34.4), (18.4, 31.3), (31.0, 31.3), (38.0, 31.3), (44.0, 31.3)], VERT, 5)
    for u in (S7.BU['F1'][0] + 1.2, S7.BU['F2'][0] + 1.9, S7.BU['F3'][0] + 1.2): fleche([(u, 31.0), (u, 24.0)], VERT, 3)
    for (rang, bloc, i, why) in [e for e in echecs if len(e) == 4]: pass
    for e in echecs:                                                             # ruptures : cercles rouges vifs sur la logette concernée
        if len(e) == 4:
            l = [x for x in S7.logettes() if x['rang'] == e[0] and x['bloc'] == e[1] and x['i'] == e[2]][0]; x, y = P(l['u'], l['v']); d.ellipse([x - 8 * S, y - 8 * S, x + 8 * S, y + 8 * S], outline=(255, 0, 0, 255), width=3 * S)
    out = Image.alpha_composite(base, ov).convert('RGB'); dd = ImageDraw.Draw(out)
    dd.rectangle([0, 0, out.width, 28 * S // 2 + 14], fill=(255, 255, 255)); dd.text((8, 6), f"Preuve de flux : {n} logettes. Jaune = la vache RECULE dans l'allee (tete au cornadis). Orange = aller vers l'aire d'attente / carrousel ; bleu = tour du carrousel ; vert = couloir de retour puis etable. Ruptures (rouge vif) : {len([e for e in echecs])}", fill=(0, 0, 0))
    out.save(chemin_png, quality=92) if chemin_png.endswith('.jpg') else out.save(chemin_png); return n, len(echecs)


# ---------------------------------------------------------------- chaîne
def finaliser(sd, brut, sortie, graine=11):
    os.makedirs(os.path.join(sortie, '_meta'), exist_ok=True)
    s, m = S7.interieur_laiterie7(); cam = s.cam_int; tpl = s.rendu(avec_sol=True).convert('RGB')
    if brut == 'GABARIT':
        vide = tpl.convert('RGBA'); fond = np.array(s.fond); a = np.asarray(tpl).astype(int); al = (np.abs(a - fond).max(axis=2) > 6); vide.putalpha(Image.fromarray((al * 255).astype('uint8')))
    else:
        raw = Image.open(brut).convert('RGB')
        if raw.size != (cam.W, cam.H): raw = raw.resize((cam.W, cam.H), Image.LANCZOS)
        vide = FP.detoure_interieur(raw, L3.AvecSols(s))
    vide = allees_sale_propre(vide, cam, tpl, [('A2', V_RAC['A2']), ('A1', V_RAC['A1'])])
    vide.save(os.path.join(sortie, NOM + '_sans_vivants.png'), compress_level=3)
    from choix_laiterie3 import CHOIX
    gen = IC.charge_generes(dict(CHOIX, vache_dos34=['vache_dos34_11'])); gen.update(L7.charge5(L7.SEED_HUM))
    cows = plan_vivants()
    im, log, nb_claw = composer8(vide, cam, gen, cows, graine=graine)
    f = os.path.join(sortie, NOM + '.png'); im.save(f, compress_level=3)
    n, rupt = preuve_flux(im, cam, os.path.join(sortie, 'preuve_flux.jpg'))
    json.dump(dict(scene=NOM, seed=sd, canvas=[cam.W, cam.H], kx=cam.kx, log=log, griffes=nb_claw, postes=CARRE['nb'], carrousel=CARRE, humains=[h[0] for h in HUMAINS], V_RAC=V_RAC, logettes=n, ruptures=rupt,
                    batiment=dict(stab=S7.STAB, rangs=4, logettes=n)), open(os.path.join(sortie, '_meta', NOM + '.json'), 'w'), indent=1, ensure_ascii=False)
    return f, log, rupt


if __name__ == '__main__':
    a = sys.argv[1:]; brut = 'GABARIT'
    if a and a[0] == '--gabarit': a = a[2:] or ['0']
    elif a and a[0] == '--brut': brut = a[1]; a = a[2:]
    for sd in a:
        sortie = os.path.join(T7, 'cand', f'laiterie_v8_int_{sd}'); f, log, rupt = finaliser(int(sd), brut, sortie, graine=int(os.environ.get('GI', '11')))
        print(sd, f, 'éléments', len(log), 'visibilité min', min(l.get('visible', 1) for l in log if 'visible' in l), 'manquants', [l['nom'] for l in log if l.get('manque')], 'ruptures', rupt)
