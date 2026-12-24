#!/usr/bin/env python3
"""Interieur cochons v5 : assemble decor (int5_decor), porcs (int5_pigs), humains en action et accessoires (int5_props), rendu en profondeur (int5_render)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import int5_decor as DC, int9_pigs as IP, int5_render as IR, int5_props as PR, int9_props as P7, scenes_porcs3_int as SI

LAMPES_U = (6.0, 18.0, 30.0, 42.0)
TRI_AUGES = (38.4, 44.4); TRI_ABREUV = (36.2, 42.2)
ETAT = {0: 'sale', 1: 'normal', 2: 'lavage', 3: 'lave', 4: 'sale', 5: 'normal', 6: 'lave', 7: 'normal', 8: 'sale', 9: 'lavage', 10: 'lave', 11: 'normal', 12: 'normal', 13: 'sale'}
BASE = os.path.join(ICI, 'travail', 'v3', 'int_v4', 'ferme_cochons_int_v4_sans_vivants.png')


def uv_depuis_xy(cam, x, y, z):
    a = (x - cam.ox) / cam.kx; b = (y - cam.oy + cam.kz * z) / cam.ky; return (a + b) / 2, (b - a) / 2


def decor(seed=5):
    sc, meta = SI.interieur_porcs3(); cam = sc.cam_int; cs = SI.cases(); im = Image.open(BASE).convert('RGBA'); rng = np.random.default_rng(seed); DC.FM.update(DC.floor_masks(sc, im.size[::-1]))
    for i, c in enumerate(cs):
        e = ETAT[i]
        if e == 'sale': im = DC.etat_sale(im, cam, c, rng, 1.0)
        elif e == 'lave': im = DC.etat_lave(im, cam, c, rng, 1.0)
        elif e == 'lavage': im = DC.etat_sale(DC.etat_lave(im, cam, c, rng, 0.8), cam, c, rng, 0.35)
    for i, c in enumerate(cs): im = DC.nourrit_auge(im, cam, c, rng, 'vide' if ETAT[i] == 'lavage' else ('soupe' if i % 5 == 3 else 'granules'), 0.9)
    im = DC.trace_allee(im, cam, rng); im = DC.detail_mur(im, cam, rng)
    img, pos = P7.litiere(cam, 35.7, 47.6, 0.5, 6.0).result(); im.alpha_composite(img, pos)
    for ul in LAMPES_U: img, pos = P7.lampe_murale(cam, ul).result(); im.alpha_composite(img, pos)
    img, pos = P7.porte_double_mur(cam, 7.0, 9.0).result(); im.alpha_composite(img, pos)                                   # porte de service double (mur du fond, axe de l'allee)
    img, pos = P7.pediluve(cam, 0.5, 1.9, 7.35, 8.65).result(); im.alpha_composite(img, pos)                                # sas : pediluve devant la porte
    img, pos = P7.marquage(cam, [((2.55, 6.95), (2.55, 9.05)), ((0.15, 6.95), (2.55, 6.95)), ((0.15, 9.05), (2.55, 9.05))], 0.1); im.alpha_composite(img, pos)
    img, pos = P7.plaque_quai(cam, 40.2, 44.3, 15.15, 15.95).result(); im.alpha_composite(img, pos)                         # pont de quai devant la porte du quai
    for uc in TRI_AUGES:                                                                                     # parc de tri : 2 auges inox + granules, 2 abreuvoirs
        img, pos = P7.auge(cam, uc, 6.4); im.alpha_composite(img, pos); im = DC.nourrit_auge(im, cam, dict(u0=uc - 1.5, u1=uc + 1.5, v_auge=6.4), rng, 'granules', 0.9)
    for ua in TRI_ABREUV: img, pos = P7.abreuvoir(cam, ua, 0.9); im.alpha_composite(img, pos)
    img, pos = P7.marquage(cam, [((36.5, 9.7), (47.2, 9.7)), ((36.5, 9.7), (36.5, 15.5)), ((36.9, 15.5), (36.9, 15.5))] + [((36.5 + 1.2 * k, 15.55), (37.1 + 1.2 * k, 15.55)) for k in range(0, 9, 2)]); im.alpha_composite(img, pos)
    for pts in (((38.5, 15.0), (40.5, 11.5), (41.8, 9.4), (42.4, 8.6)), ((44.5, 14.6), (44.4, 12.0), (43.6, 9.9)), ((7.6, 5.4), (7.9, 6.9), (8.6, 8.2), (9.6, 8.6)), ((22.3, 9.5), (21.8, 8.9), (21.2, 8.1), (20.0, 7.8)), ((30.0, 8.0), (30.8, 8.3), (31.6, 8.1))):
        im = DC.trace_chemin(im, cam, list(pts), rng, 0.45, (92, 78, 52), 0.42 if pts[0][0] < 36 else 0.2)
    return sc, cam, cs, im, rng


def item_calque(cam, calque, u, v, depth_dec=0.0, **kw):
    img, pos = calque.result() if hasattr(calque, 'result') else calque
    d = dict(img=img, pos=pos, u=u, v=v, depth=u + v + depth_dec); d.update(kw); return d


def item_humain(cam, nom, u, v, mir, sombre=100, **kw):
    spr, pos, anc, mains = PR.humain(cam, nom, u, v, mir)
    return dict(img=spr, pos=pos, u=u, v=v, depth=u + v, kind='humain', sprite=nom, mir=mir, shadow=(anc[0], anc[1], spr.width * 0.30, 0.30), sombre=sombre, mains=mains, **kw)


def porcs(cam, cs, rnd, E=0.80):
    plan = []
    for i, c in enumerate(cs):
        if ETAT[i] == 'lavage': continue
        n = rnd.randint(8, 10) if ETAT[i] != 'lave' else rnd.randint(8, 9)
        tg = IP.augeocc(cam, c) if c['rangee'] == 'arriere' else None
        for p in IP.plan_case(c, n, rnd):
            p.update(robe=rnd.choice(IP.ROBES8), tache=rnd.random() < 0.2, etat=ETAT[i], E=E, case=i); p['tough'] = tg if (tg and p['v'] > 4.3) else None; plan.append(p)
    # parc de tri (aire de chargement) : 2 sous-enclos de 6 m, auge et abreuvoir, 9-10 porcs
    for (u0, u1, i) in ((35.4, 41.4, 100), (41.4, 47.4, 101)):
        c = dict(u0=u0, u1=u1, v0=0.3, v1=6.8, rangee='arriere', v_auge=6.4, v_fond=0.3); tg = IP.augeocc(cam, c); n = rnd.randint(5, 6)
        for p in IP.plan_case(c, n, rnd):
            p.update(robe=rnd.choice(IP.ROBES8), tache=rnd.random() < 0.2, etat='normal', E=E, case=-1, tough=tg if p['v'] > 4.3 else None); plan.append(p)
    for case_, (u, v, pose, th) in enumerate(((41.3, 12.05, 'stand', 0.0), (39.4, 13.9, 'walk', 0.3), (42.4, 10.9, 'stand', math.pi / 2))):                # pesee : un porc dans la cage, deux en attente
        plan.append(dict(u=u, v=v, pose=pose, th=th, robe=IP.ROBES[0] if case_ == 0 else rnd.choice(IP.ROBES[:4]), etat='normal', E=E, case=-2, tough=None, **(dict(z=0.1, ddec=0.0, kk=1.12) if (u, v) == (41.3, 12.05) else {})))
    for (u, v, pose, th, z_) in ((14.05, 7.5, 'walk', math.pi / 2, 0), (14.3, 8.5, 'walk', -math.pi / 2, 0), (24.05, 7.55, 'walk', math.pi / 2, 0), (34.1, 8.45, 'walk', -math.pi / 2, 0), (42.1, 7.6, 'walk', math.pi / 2, 0), (46.5, 14.45, 'walk', 0.0, 0), (45.1, 15.0, 'stand', 0.0, 0)):   # F+9 : porcs qui franchissent portillons, porte de tri et porte du couloir
        plan.append(dict(u=u, v=v, pose=pose, th=th, robe=rnd.choice(IP.ROBES8[:5]), etat='normal', E=E, case=-3, tough=None, tache=False))
    return plan


OUVERTS = {(0, 2), (1, 2), (0, 4), (1, 6)}            # (rangee 0 arriere / 1 avant, k) : portillons ouverts (porcs qui sortent dans l'allee)
PORTE_COULOIR = (14.0, 15.5)          # porte vers le couloir exterieur : pignon u=48, meme axe que la trappe de l'ext v8 (ext v 41,0-42,5 = int v 14,0-15,5)


def portes(cam):
    """Toutes les portes de l'interieur (items depth-sorted, sans decoupe par les cloisons)."""
    items = []; I = lambda c, u, v, dd, kind: dict(item_calque(cam, c, u, v, dd, kind=kind), noclip=True)
    for k in range(7):
        for rang in (0, 1):
            v = 6.8 if rang == 0 else 9.2; op = (rang, k) in OUVERTS; uh = 5 * k + 4.95
            items.append(I(P7.portillon(cam, uh, v, ouvert=op, sens=+1 if rang == 0 else -1), uh - 0.4, v + (0.05 if rang == 0 else 0.0), 0.1, 'portillon_ouvert' if op else 'portillon'))
    items.append(I(P7.porte_coulissante(cam, 40.1, 41.5, 6.82), 41.5, 6.9, 0.2, 'porte_tri_coulissante'))
    items.append(I(P7.cadre_porte(cam, 2.55, 6.95, 9.05, h=2.1, rideau=False, bande=False), 2.55, 9.05, 0.0, 'porte_sas'))
    items.append(I(P7.cadre_porte(cam, 47.9, PORTE_COULOIR[0], PORTE_COULOIR[1], h=2.2, rideau=True), 47.9, PORTE_COULOIR[1], 0.0, 'porte_couloir_exterieur'))
    items.append(I(P7.cadre_porte_v(cam, 15.95, 40.0, 44.5), 42.25, 15.95, 0.0, 'porte_quai'))
    return items


def acteurs(cam, rnd):
    """Humains en action + accessoires. Retourne (items, journal)."""
    items = []; J = []
    def note(**k): J.append(k)
    # 1. NOURRIT : ouvrier pousse le chariot d'aliment dans l'allee (cap +u)
    h = item_humain(cam, 'ouvrier_gilet_orange_machine', 11.0, 7.95, False); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86)
    ch = PR.chariot(cam, hu - 0.27, 7.95); items += [h, item_calque(cam, ch, hu + 1.0, 7.95, 0.3, kind='chariot')]; note(verbe='pousse le chariot d\'aliment', sprite=h['sprite'], u=11.0, v=7.95)
    # 2. NOURRIT : ouvrier verse un seau de granules dans l'auge de l'enclos avant (cap +v)
    h = item_humain(cam, 'ouvrier_h3_machine', 17.6, 8.55, True); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86); items.append(h)
    sa = PR.seau_granules(cam, hu, hv, 0.92); items.append(item_calque(cam, sa, hu, hv, 0.4, kind='seau'))
    j = PR.chute_granules(cam, (hu + 0.05, hv + 0.1, 0.9), (hu + 0.25, 9.6, 0.32)); items.append(item_calque(cam, j, hu, 9.62, 0.5, kind='granules')); note(verbe='verse le seau de granules dans l\'auge', sprite=h['sprite'], u=17.6, v=8.55)
    # 3. NETTOIE : jet haute pression dans l'enclos arriere 2 (cap +v), flexible raccorde a l'enrouleur mural
    h = item_humain(cam, 'ouvrier_gilet_bleu_machine', 7.3, 3.25, True); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86); items.append(h)
    j = P7.jet_eau2(cam, (hu, hv + 0.15, 0.80), (hu - 0.1, 5.0, 0.0), 3); items.append(item_calque(cam, j, hu, 5.0, 0.6, kind='jet'))
    tub = PR.tuyau(cam, [(9.69, 1.45, 0.03), (9.3, 2.0, 0.03), (8.6, 2.5, 0.03), (8.1, 2.8, 0.03), (7.6, 3.0, 0.05), (hu + 0.05, hv + 0.0, 0.8)]); items.append(item_calque(cam, tub, 8.0, 2.8, 0.2, kind='tuyau'))
    note(verbe='lave l\'enclos au jet haute pression', sprite=h['sprite'], u=7.3, v=3.25)
    # 4. NETTOIE : raclette, pousse le lisier vers le caillebotis dans l'enclos avant 4 (cap +v)
    h = item_humain(cam, 'ouvrier_h3_machine', 22.3, 11.0, True); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86); items.append(h)
    rc = PR.raclette(cam, (hu, hv, 0.86), (hu - 0.05, hv + 0.95)); items.append(item_calque(cam, rc, hu, hv + 0.95, 0.4, kind='raclette'))
    note(verbe='racle le lisier vers le caillebotis', sprite=h['sprite'], u=22.3, v=11.0)
    # 5. NETTOIE / EVACUE : brouette de lisier poussee dans l'allee vers l'aire de chargement (cap +u)
    h = item_humain(cam, 'ouvrier_gilet_orange_machine', 29.0, 8.05, False); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86)
    br = PR.brouette(cam, hu - 0.3, 8.05); items += [h, item_calque(cam, br, hu + 1.0, 8.05, 0.3, kind='brouette')]; note(verbe='evacue le lisier a la brouette', sprite=h['sprite'], u=29.0, v=8.05)
    # 6. PESEE : technicien en blouse note les poids a la tablette ; deux porcs dans la cage / en attente (avant-plan)
    items.append(item_calque(cam, P7.balance(cam, 40.4, 11.6, 'arr'), 41.4, 12.2, -1.0, kind='balance')); items.append(item_calque(cam, P7.balance(cam, 40.4, 11.6, 'av'), 41.4, 12.2, 1.0, kind='balance_av'))
    h = item_humain(cam, 'ingenieur_tablette', 39.0, 12.05, False); items.append(h); note(verbe='pese le porc et note le poids sur la tablette', sprite=h['sprite'], u=39.0, v=12.05)
    # 7. NOURRIT : ouvrier remplit des seaux au chariot d'aliment gare (avant-plan droit)
    h = item_humain(cam, 'ouvrier_gilet_orange_machine', 44.2, 13.5, True); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86); items.append(h)
    items.append(item_calque(cam, PR.chariot(cam, hu - 2.2, hv + 0.75), hu - 1.0, hv + 0.8, 0.3, kind='chariot'))
    sa = PR.seau_granules(cam, hu, hv, 0.9); items.append(item_calque(cam, sa, hu, hv, 0.4, kind='seau')); items.append(item_calque(cam, PR.pot_seaux(cam, hu + 0.9, hv - 0.2, 2), hu + 1.0, hv, 0.0, kind='seaux'))
    note(verbe="remplit des seaux au chariot d'aliment", sprite=h['sprite'], u=44.2, v=13.5)
    # 8. NETTOIE : lave la dalle de chargement au jet (tuyau enroule raccorde)
    h = item_humain(cam, 'ouvrier_gilet_bleu_machine', 38.2, 14.9, False); hu, hv = uv_depuis_xy(cam, h['mains'][0], h['mains'][1], 0.86); items.append(h)
    items.append(item_calque(cam, P7.tuyau_enroule(cam, 36.9, 14.2), 37.2, 14.4, 0.2, kind='tuyau_enroule'))
    items.append(item_calque(cam, PR.tuyau(cam, [(37.7, 14.7, 0.03), (37.9, 15.0, 0.03), (hu - 0.2, hv + 0.2, 0.04), (hu, hv, 0.8)]), 38.0, 15.0, 0.3, kind='tuyau'))
    items.append(item_calque(cam, P7.jet_eau2(cam, (hu, hv + 0.1, 0.8), (hu + 1.8, hv - 0.2, 0.0), 8), hu + 1.8, hv, 0.6, kind='jet'))
    note(verbe="lave la dalle de chargement au jet", sprite=h['sprite'], u=38.2, v=14.9)
    # accessoires : palettes de sacs, grille, seaux (le long du mur de droite, hors du passage)
    for (u, v, h_) in ((45.4, 10.3, 3), (46.4, 11.9, 2)): items.append(item_calque(cam, PR.sacs_palette(cam, u, v, 2, h_), u + 0.6, v + 0.5, 0.0, kind='palette'))
    items.append(item_calque(cam, PR.grille_sol(cam, 42.6, 14.8), 43.3, 15.1, -30.0, kind='grille'))
    return items, J


def anno(im, cam, cs):
    """Etalonnage « Anno » : poches de lumiere chaude sous les appliques, halo des sources emissives, dalle mouillee brillante avec reflets des appliques."""
    import grade_anno as GA
    shape = im.size[::-1]; P = lambda u, v, z=0.0: tuple(float(t) for t in cam.p(u, v, z)[:2])
    lampes = []; emis = []; refl = []
    for ul in LAMPES_U:
        x, y = P(ul, 0.5, 1.9); lampes.append((x, y, 62, 40, (255, 214, 150), 0.55))                                   # lavis de lumiere sur le mur
        x, y = P(ul, 7.6, 0.0); lampes.append((x, y, 120, 46, (255, 218, 160), 0.8)); refl.append((x, y - 6))             # poche de lumiere sur l'allee
        x, y = P(ul, 0.43, 3.17); emis.append((x, y, 3.0, (255, 214, 140), 1.0))
    emis.append((*P(0.05, 8.0, 2.85), 2.2, (70, 230, 130), 1.0))                                                          # bloc « sortie »
    emis.append((*P(14.6, 0.12, 1.55), 2.0, (90, 230, 150), 0.7))                                                         # ecran de l'armoire de commande
    emis.append((*P(43.85, 16.15, 2.88), 1.8, (70, 235, 100), 1.0)); emis.append((*P(44.2, 16.15, 2.88), 1.8, (240, 60, 40), 0.8))   # feux du quai
    emis.append((*P(42.75, 11.7, 1.2), 1.8, (255, 200, 40), 0.7))                                                         # afficheur de la balance
    wet = np.zeros(shape, bool)
    for i, c in enumerate(cs):
        if ETAT[i] in ('lave', 'lavage'): wet |= DC.rect_mask(shape, cam, DC.zones_case(c)['repos'])
    wet |= DC.rect_mask(shape, cam, (36.5, 47.0, 9.8, 15.9)); wet |= DC.rect_mask(shape, cam, (7.0, 13.0, 6.9, 9.1)); wet |= DC.rect_mask(shape, cam, (37.0, 47.0, 0.5, 6.3)) & False
    return GA.grader(im, lampes=lampes, emissions=emis, humide=wet, reflets=refl, vignette=0.16, gamma=1.7, gain=1.2)
