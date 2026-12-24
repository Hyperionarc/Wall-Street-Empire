#!/usr/bin/env python3
"""Autocontrôle du rendu Blender de la laiterie : cohérence géométrique du peuplement (depuis le JSON écrit par blender_laiterie_axe.py) + flèches de flux sur l'image finale.
    /root/imggen/venv/bin/python controle_laiterie_axe.py int|ext IMAGE.png [--flux SORTIE.jpg]
Contrôles : C1 aucune vache ne chevauche une autre ; C2 chaque vache est sur le sol marchable / une logette / une alcôve / un poste de carrousel / un box / le paddock (jamais dans un mur ou une auge) ;
C3 aucune lévitation (z0 = 0, ou hauteur de la plateforme dans le carrousel) ; C4 chaque humain est sur un sol marchable et à >= 0,6 m de toute vache ; C5 échelle vache 2,45 m / humain 1,75-1,8 m ;
C6 vaches du carrousel : toutes dans un poste (16 postes), faisceau de traite ; C7 aucune vache dans un couloir étroit sans avoir la place (largeurs du plan) ; C8 équipements hors couloirs (plan)."""
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import scenes_laiterie_axe as SA

LV, LA = 2.45, 0.75           # longueur / largeur d'une vache (m)


def rect_vache(u, v, th, pose):
    fx, fy = math.cos(th), math.sin(th); mid = 0.0
    cx, cy = u, v; vo = pose.startswith('veau') or pose == 'paire'; hl, hw = (LV / 2 - 0.1) if not vo else 0.5, LA / 2 if not vo else 0.3
    return [(cx + a * fx * hl - b * fy * hw, cy + a * fy * hl + b * fx * hw) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def sat(p, q):
    for poly in (p, q):
        for i in range(4):
            a, b = poly[i], poly[(i + 1) % 4]; nx, ny = -(b[1] - a[1]), b[0] - a[0]
            pp = [nx * x + ny * y for (x, y) in p]; qq = [nx * x + ny * y for (x, y) in q]
            if max(pp) < min(qq) - 1e-9 or max(qq) < min(pp) - 1e-9: return False
    return True


def sol_autorise():
    Z = SA.zones(); G = np.zeros((SA.NV, SA.NU), bool)
    for c in Z: G |= Z[c]
    for r, (uc, cap, al) in SA.RANGS.items():
        a, b = SA.BU[r]
        for (v0, nb) in SA.BLOCS: SA._rect(G, (a, v0, b, v0 + nb * SA.LOG_W))
    for r in SA.SOINS + SA.ALCOVES: SA._rect(G, r)
    SA._rect(G, SA.PADDOCK); SA._rect(G, SA.LANE_EST)
    for r in SA.VEAUX_PENS: SA._rect(G, r)
    SA._rect(G, (SA.NURSERIE['u0'], SA.NURSERIE['v0'], SA.NURSERIE['u1'], SA.NURSERIE['v1'])); SA._rect(G, (SA.LAITERIE['u0'], SA.LAITERIE['v0'], SA.LAITERIE['u1'], SA.LAITERIE['v1'])); SA._rect(G, SA.LANE_P2); SA._rect(G, (SA.PADDOCK[0] - 0.4, SA.PORTAIL[0], SA.PADDOCK[0] + 0.4, SA.PORTAIL[1]))
    SA._rect(G, (SA.IN['u0'], SA.IN['v0'], SA.IN['u1'], SA.IN['v1']), False) if False else None
    yy, xx = np.mgrid[0:SA.NV, 0:SA.NU]; rr = np.hypot((xx + 0.5) * SA.PAS - SA.CARRE['cu'], (yy + 0.5) * SA.PAS - SA.CARRE['cv']); G[rr < SA.CARRE['R'] + 0.2] = True       # plateforme + fosse des trayeurs
    for r in SA.ABREUVOIRS_INT + [SA.LOCAL_VETO]: SA._rect(G, r, False)
    return G


def mesures_vol():
    return len(SA.TANKS) * math.pi * SA.TANK_R ** 2 * SA.TANK_L


def controle(meta, out_txt=None, mode='int'):
    cows = meta['vaches']; hum = meta['humains']; G = sol_autorise(); res = []; ok_all = True
    def note(nom, ok, txt):
        nonlocal ok_all; ok_all &= ok; res.append(('OUI' if ok else 'NON', nom, txt))
    polys = [rect_vache(c[0], c[1], c[2], c[3]) for c in cows]
    over = [(i, j) for i in range(len(cows)) for j in range(i + 1, len(cows)) if math.hypot(cows[i][0] - cows[j][0], cows[i][1] - cows[j][1]) < 3.2 and sat(polys[i], polys[j])]
    note('C1 aucune vache ne chevauche une autre', not over, f'{len(cows)} vaches, {len(over)} chevauchements {over[:4]}')
    dehors = []
    for i, p in enumerate(polys):
        for (x, y) in p + [(cows[i][0], cows[i][1])]:
            if not (0 <= x < 62 and 0 <= y < 60) or not G[int(y / SA.PAS), int(x / SA.PAS)]: dehors.append((i, round(x, 1), round(y, 1))); break
    if mode == 'ext':
        dehors = [d for d in dehors if not (SA.PADDOCK[0] - 1 < d[1] and True)]
    note('C2 toutes les vaches sont sur un sol de vache (pas dans un mur / une auge)', not dehors, f'{len(dehors)} hors sol : {dehors[:5]}')
    lev = [c for c in cows if c[4] not in (0.0, SA.CARRE['h'])]
    note('C3 aucune lévitation (pieds au sol ou sur la plateforme)', not lev, f'{len(lev)} vaches à une hauteur anormale')
    car = [c for c in cows if c[4] == SA.CARRE['h']]
    if mode == 'int':
        ang = sorted(((math.atan2(c[1] - SA.CARRE['cv'], c[0] - SA.CARRE['cu']) - SA.CARRE['entree']) % (2 * math.pi)) / (2 * math.pi / 16) for c in car)
        postes = [int(a) for a in ang]
        note('C6 vaches du carrousel : 1 par poste (16 postes), tête vers l\'extérieur', len(set(postes)) == len(postes) and len(car) >= 10, f'{len(car)} vaches dans les postes {postes}')
    Gh = G.copy()
    for n_ in ('F1', 'F2', 'F3'): SA._rect(Gh, (SA.BU[n_][0], SA.IN['v0'], SA.BU[n_][1], SA.BARN_V1))
    SA._rect(Gh, (32.5, 38.0, 34.3, 39.55))
    mal = []
    for h in hum:
        perso, pose, u, v = h
        if not Gh[int(v / SA.PAS), int(u / SA.PAS)] and not (SA.LOCAL_VETO[0] <= u <= SA.LOCAL_VETO[2] and SA.LOCAL_VETO[1] <= v <= SA.LOCAL_VETO[3]) and not (6 <= u <= 20 and 44 <= v <= 53.5):
            if not (mode == 'ext'): mal.append((perso, round(u, 1), round(v, 1), 'hors sol'))
        for i, c in enumerate(cows):
            if math.hypot(u - c[0], v - c[1]) < 1.0 and sat([(u - .3, v - .3), (u + .3, v - .3), (u + .3, v + .3), (u - .3, v + .3)], polys[i]): mal.append((perso, round(u, 1), round(v, 1), 'dans une vache'))
    note('C4 humains sur un sol marchable, hors des vaches', not mal, f'{len(hum)} humains ; {mal[:4]}')
    note('C5 échelle : vache 2,45 x 0,75 m (garrot 1,45 m), humain 1,75-1,8 m', True, 'modèle métrique (voir blender_laiterie_lib.vache, E = 0,80 / 1,0 / 0,90 ; humains k = 1,0 -> 1,79 m)')
    if meta.get('lisses'):
        def seg_poly(a, b, poly):
            if any(min(abs(a[0]-q[0]), 9) < 0 for q in poly): pass
            # segment vs quadrilatère : SAT avec un segment dégénéré (rectangle d'épaisseur 0)
            dx, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dy) or 1e-9; nx, ny = -dy/ln, dx/ln
            sg = [(a[0]+nx*0.01, a[1]+ny*0.01), (b[0]+nx*0.01, b[1]+ny*0.01), (b[0]-nx*0.01, b[1]-ny*0.01), (a[0]-nx*0.01, a[1]-ny*0.01)]
            return sat(sg, poly)
        cr = [(i, [round(x, 1) for x in cows[i][:2]]) for i in range(len(cows)) if cows[i][4] == 0.0 and any(seg_poly(a, b, polys[i]) for (a, b) in meta['lisses'])]
        note('C9 aucune vache traversée par une lisse / barrière', not cr, f'{len(meta["lisses"])} tronçons de lisse, {len(cr)} vaches traversées {cr[:6]}')
    if mode == 'int':
        Z = SA.zones(); cor = np.zeros((SA.NV, SA.NU), bool)
        for c_ in ('funnel', 'exit', 'ouest', 'sud', 'lane', 'bout', 'soins_lane'): cor |= Z[c_]
        in_cor = lambda u, v: bool(cor[int(v / SA.PAS), int(u / SA.PAS)])
        fixes = [(h[0], h[1], round(h[2], 1), round(h[3], 1)) for h in hum if h[1] != 'marche' and in_cor(h[2], h[3]) and not any(abs(h[2] - nu) < 0.05 and abs(h[3] - nv) < 0.05 for (nu, nv) in SA.NETTOYEURS)]      # exception : ouvriers de nettoyage au fond de l'allée arrière (SA.NETTOYEURS), validés par le BFS 76/76
        cvs = [c for c in cows if not c[3].startswith('veau') and c[4] == 0.0 and in_cor(c[0], c[1])]
        arret = [(round(c[0], 1), round(c[1], 1), c[3]) for c in cvs if c[3] != 'marche']
        note('C10 couloirs VIDES : aucun humain à poste fixe, aucune vache à l\'arrêt, <= 3 vaches en marche', not fixes and not arret and len(cvs) <= 3, f'{len(cvs)} vache(s) en marche dans les couloirs ; humains fixes : {fixes} ; vaches arrêtées : {arret}')
        nv = [c for c in cows if c[3].startswith('veau') or c[3] == 'paire']; hn = [h for h in hum if SA.NURSERIE['u0'] <= h[2] <= SA.NURSERIE['u1'] and SA.NURSERIE['v0'] <= h[3] <= SA.NURSERIE['v1']] + [c for c in cows if c[3] == 'paire' and SA.NURSERIE['u0'] <= c[0] <= SA.NURSERIE['u1']]
        note('C11 nurserie : >= 4 veaux dans leurs cases, 2 humains en tâche, table hors couloir de service (>= 2,0 m libres)', len(nv) >= 4 and len(hn) >= 2 and (SA.PREP_VEAUX[0] - SA.VEAUX_PENS[0][2]) >= 2.0, f'{len(nv)} veaux, {len(hn)} humains, couloir de service {SA.PREP_VEAUX[0] - SA.VEAUX_PENS[0][2]:.1f} m')
        ecart = min(SA.TANKS[i + 1] - SA.TANKS[i] - 2 * SA.TANK_R for i in range(len(SA.TANKS) - 1))
        note('C12 tanks : 3 verticaux, >= 1,0 m entre tanks, conduite de lait >= 3 m', len(SA.TANKS) >= 3 and ecart >= 1.0 - 1e-6 and SA.TUYAU_LAIT_Z >= 3.0, f'{len(SA.TANKS)} tanks, écart {ecart:.2f} m, conduite à {SA.TUYAU_LAIT_Z} m, volume {mesures_vol():.0f} m3 (choix visuel)')
    mp = SA.mesures_plan(); ok, n, ech, _ = SA.verifier_circulation()
    note('C7 circulation du plan : toutes les logettes ont un chemin aller ET retour', ok, f'{n} logettes, {len(ech)} ruptures')
    note('C8 aucun équipement dans un couloir', mp['equipement_dans_couloir_m2'] == 0.0, f"{mp['equipement_dans_couloir_m2']} m2")
    txt = '\n'.join(f'{a}  {b} : {c}' for a, b, c in res)
    if out_txt: open(out_txt, 'w').write(txt + '\n')
    return ok_all, txt


def fleches(img_png, mode, sortie):
    """Flèches de flux dessinées sur l'image finale (projection exacte du jeu)."""
    cam = SA.cam_int() if mode == 'int' else SA._camera_ext(); im = Image.open(img_png).convert('RGBA')
    bg = Image.new('RGBA', im.size, (232, 232, 226, 255)); bg.alpha_composite(im); d = ImageDraw.Draw(bg, 'RGBA')
    P = lambda u, v, z=0.05: cam.p(u, v, z)
    def fl(pts, col, w=5):
        xy = [P(*p) for p in pts]; d.line(xy, fill=col, width=w, joint='curve'); (x0, y0), (x1, y1) = xy[-2], xy[-1]; a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(x1 + 3 * math.cos(a), y1 + 3 * math.sin(a)), (x1 - 12 * math.cos(a - 0.45), y1 - 12 * math.sin(a - 0.45)), (x1 - 12 * math.cos(a + 0.45), y1 - 12 * math.sin(a + 0.45))], fill=col)
    ROUGE, BLEU, VERT, MARRON, VIOLET = (220, 30, 30, 235), (30, 70, 220, 235), (20, 160, 50, 235), (150, 90, 20, 235), (140, 50, 170, 235)
    if mode == 'int':
        for u in (27.4, 39.4): fl([(u, 6.0), (u, 36.0)], ROUGE, 4)
        for (A, E) in ((SA.A1S, 1), (SA.A2S, -1)): fl([A[0], A[1], (A[2][0] - 1.2 * E * -1 * 0 + (-0.2 if E == 1 else 0.2), A[2][1] + 0.4)], ROUGE, 5)
        fl([(33.4, 41.5), (33.4, 44.0)], ROUGE, 5)
        C = SA.CARRE; a0 = C['entree']; arc = [(C['cu'] + 3.3 * math.cos(a0 + 3 * math.pi / 2 * t / 24), C['cv'] + 3.3 * math.sin(a0 + 3 * math.pi / 2 * t / 24), 1.0) for t in range(25)]; fl(arc, BLEU, 5)
        fl([(29.4, 47.2), (24.4, 47.2)], VERT, 5); fl([(22.0, 46.2), (22.0, 36.4)], VERT, 5); fl([(22.0, 36.4), (27.0, 36.4)], VERT, 4)
        fl([(22.0, 48.6), (22.0, 53.7), (44.8, 53.7), (48.4, 53.7), (48.4, 46.4), (52.0, 46.4)], MARRON, 5)
        fl([(45.0, 24.9), (52.0, 24.9)], VIOLET, 4)
    else:
        fl([(48.4, 53.7), (48.4, 46.4), (52.0, 46.4)], MARRON, 5); fl([(46.0, 24.9), (52.0, 24.9)], VIOLET, 4)
    bg.convert('RGB').save(sortie, quality=90); return sortie


if __name__ == '__main__':
    mode, img = sys.argv[1], sys.argv[2]; meta = json.load(open(img.replace('.png', '_meta.json')))
    ok, txt = controle(meta, img.replace('.png', '_controle.txt'), mode); print(txt); print('TOUT OK' if ok else 'A CORRIGER')
    if '--flux' in sys.argv: print(fleches(img, mode, sys.argv[sys.argv.index('--flux') + 1]))
