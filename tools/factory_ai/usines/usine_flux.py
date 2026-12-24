#!/usr/bin/env python3
"""Plan -> empreintes, grille de marche à 25 cm, preuve de flux (`verifier_flux`), schéma coté (`schema_flux.png`), flèches projetées sur l'image (`flux_F9.jpg`).
Aucune dépendance à Blender (numpy + PIL) : le relecteur de plan (porte P1) peut relancer la preuve seul : `python3 -I tools/factory_ai/usines/usine_flux.py pain`."""
import os, sys, math, json, heapq, importlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FA = os.path.dirname(HERE); sys.path.insert(0, FA); sys.path.insert(0, HERE)

PU, PV = 20.0, 10.0
PAS = 0.25
FZ = 1.15
# empreinte locale par défaut [x0, x1, y0, y1] (m) selon le type d'objet ; repère de l'objet (x = cap)
FP = {'palette': (-0.6, 0.6, -0.4, 0.4), 'chariot': (-1.3, 1.6, -0.6, 0.6), 'camion': (0.0, 9.0, -1.25, 1.25), 'transpalette': (-0.15, 1.2, -0.3, 0.3), 'rack': None, 'silo': None,
      'transformateur': (-1.0, 1.0, -0.75, 0.75), 'compresseur': (-1.0, 1.0, -0.7, 0.7), 'cuve': (-1.5, 1.5, -0.8, 0.8), 'benne': (-0.9, 0.9, -0.6, 0.6), 'armoire_elec': (-0.4, 0.4, -0.25, 0.25),
      'voiture': (-2.0, 2.0, -0.9, 0.9), 'guerite': (-0.8, 1.7, -0.7, 0.7)}
CLEAR_PERSONNE = 0.30          # demi-largeur d'un piéton + marge (m)
CLEAR_CHARIOT = 0.70           # demi-largeur d'un chariot / transpalette chargé + marge (m)


def charger(type_):
    mod = importlib.import_module('usine_' + type_)
    return mod.PLAN


def fp_de(e):
    t = e['type'] if 'type' in e else e.get('kind')
    if 'fp' in e: return tuple(e['fp'])
    if t == 'convoyeur': return (0.0, e['L'], -e.get('w', 0.6) / 2 - 0.05, e.get('w', 0.6) / 2 + 0.05)
    if t == 'table': return (-e['L'] / 2, e['L'] / 2, -e.get('w', 0.8) / 2, e.get('w', 0.8) / 2)
    if t == 'rack': return (0.0, 2.7 * e.get('travees', 2), -0.5, 0.5)
    if t == 'silo': r = e.get('r', 0.9); return (-r, r, -r, r)
    return FP.get(t)


def empreinte(e):
    """Polygone (u, v) de l'empreinte au sol, ou None."""
    f = fp_de(e)
    if f is None: return None
    x0, x1, y0, y1 = f; hd = math.radians(e.get('hd', 0.0)); c, s = math.cos(hd), math.sin(hd)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    # repère plan : cap hd mesuré de +u vers +v ; local +y = à gauche vue de dessus = vers -v quand hd = 0  -> (u, v) = (x c + y s , x s - y c)
    return [(e['u'] + x * c + y * s, e['v'] + x * s - y * c) for x, y in pts]


def point_local(e, x, y):
    hd = math.radians(e.get('hd', 0.0)); c, s = math.cos(hd), math.sin(hd)
    return (e['u'] + x * c + y * s, e['v'] + x * s - y * c)


def _raster_poly(grid, poly, val=True):
    H, W = grid.shape
    us = [p[0] for p in poly]; vs = [p[1] for p in poly]
    i0, i1 = max(0, int(min(vs) / PAS)), min(H - 1, int(max(vs) / PAS)); j0, j1 = max(0, int(min(us) / PAS)), min(W - 1, int(max(us) / PAS))
    n = len(poly)
    for i in range(i0, i1 + 1):
        for j in range(j0, j1 + 1):
            u, v = (j + 0.5) * PAS, (i + 0.5) * PAS; inside = False
            for k in range(n):
                a, b = poly[k], poly[(k + 1) % n]
                if (a[1] > v) != (b[1] > v) and u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] + 1e-12) + a[0]: inside = not inside
            if inside: grid[i, j] = val


def grilles(plan):
    """Renvoie (libre_sol, obstacles) : libre_sol = plancher praticable (hall, annexe, cour) ; obstacles = machines, racks, murs."""
    W, H = int(PU / PAS), int(PV / PAS)
    sol = np.zeros((H, W), bool); obst = np.zeros((H, W), bool)
    hl, an = plan['hall'], plan['annexe']
    _raster_poly(sol, [(hl['u0'] + 0.3, hl['v0'] + 0.3), (hl['u1'] - 0.3, hl['v0'] + 0.3), (hl['u1'] - 0.3, hl['v1'] - 0.3), (hl['u0'] + 0.3, hl['v1'] - 0.3)])
    _raster_poly(sol, [(an['u0'] + 0.25, an['v0'] - 0.3), (an['u1'] - 0.25, an['v0'] - 0.3), (an['u1'] - 0.25, an['v1'] - 0.25), (an['u0'] + 0.25, an['v1'] - 0.25)])
    # cour : tout le reste de la parcelle à partir du quai, hors emprise du plinthe
    yard = np.ones((H, W), bool)
    _raster_poly(yard, [(hl['u0'] - 0.1, hl['v0'] - 0.1), (hl['u1'] + 0.05, hl['v0'] - 0.1), (hl['u1'] + 0.05, hl['v1'] + 0.1), (hl['u0'] - 0.1, hl['v1'] + 0.1)], False)
    _raster_poly(yard, [(an['u0'] - 0.1, an['v0'] - 0.1), (an['u1'] + 0.05, an['v0'] - 0.1), (an['u1'] + 0.05, an['v1'] + 0.1), (an['u0'] - 0.1, an['v1'] + 0.1)], False)
    cour = yard.copy()
    # portes : ouvertures du mur (hall <-> cour) : on ouvre un passage dans le mur
    passages = np.zeros((H, W), bool)
    for d in plan['portes_quai']:
        _raster_poly(passages, [(hl['u1'] - 0.35, d['v'] - d['w'] / 2), (hl['u1'] + 0.35, d['v'] - d['w'] / 2), (hl['u1'] + 0.35, d['v'] + d['w'] / 2), (hl['u1'] - 0.35, d['v'] + d['w'] / 2)])
    for p in plan['portes_pieton']:
        if p['face'] == '+v': _raster_poly(passages, [(p['u'] - p['w'] / 2, hl['v1'] - 0.35), (p['u'] + p['w'] / 2, hl['v1'] - 0.35), (p['u'] + p['w'] / 2, hl['v1'] + 0.35), (p['u'] - p['w'] / 2, hl['v1'] + 0.35)])
    pa = plan['porte_annexe']
    _raster_poly(passages, [(an['u1'] - 0.35, pa['v'] - pa['w'] / 2), (an['u1'] + 0.35, pa['v'] - pa['w'] / 2), (an['u1'] + 0.35, pa['v'] + pa['w'] / 2), (an['u1'] - 0.35, pa['v'] + pa['w'] / 2)])
    # passage annexe <-> hall (porte intérieure)
    for p in plan['portes_pieton']:
        if p['zone'] == 'hall' and p['face'] == '+v' and p['u'] < an['u1']:
            _raster_poly(passages, [(p['u'] - p['w'] / 2, hl['v1'] - 0.4), (p['u'] + p['w'] / 2, hl['v1'] - 0.4), (p['u'] + p['w'] / 2, hl['v1'] + 0.4), (p['u'] - p['w'] / 2, hl['v1'] + 0.4)])
    libre = sol | cour | passages
    # escalier : praticable
    esc = plan.get('escalier')
    if esc: _raster_poly(libre, esc)
    # quai surélevé : le camion (plateau) est praticable pour le chariot (niveleur), pas pour le piéton hors chauffeur -> traité en zone chariot
    for e in plan['equipements']:
        if e.get('obstacle', True) and e.get('type') not in ('camion', 'voiture', 'marquage'):
            p = empreinte(e)
            if p: _raster_poly(obst, p)
    return libre, obst, passages, cour


def dilater(mask, r):
    """Dilatation disque de rayon r (m) sans scipy : décalages du masque."""
    n = int(math.ceil(r / PAS)); out = mask.copy(); H, W = mask.shape
    for di in range(-n, n + 1):
        for dj in range(-n, n + 1):
            if (di * di + dj * dj) * PAS * PAS > r * r + 1e-9 or (di == 0 and dj == 0): continue
            sh = np.zeros_like(mask)
            sh[max(0, di):H + min(0, di), max(0, dj):W + min(0, dj)] = mask[max(0, -di):H + min(0, -di), max(0, -dj):W + min(0, -dj)]
            out |= sh
    return out


def dist_obstacles(obst, libre):
    """Distance (m) de chaque case libre au plus proche obstacle ou au bord de la zone libre (force brute, grille 80 x 40)."""
    bloc = obst | ~libre; ys, xs = np.nonzero(bloc); H, W = obst.shape
    if len(ys) == 0: return np.full((H, W), 9.0)
    I, J = np.indices((H, W)); d = np.full((H, W), 9.0)
    for y0, x0 in zip(ys, xs):
        d = np.minimum(d, np.hypot(I - y0, J - x0) * PAS)
    return d


def chemin(libre_eff, a, b):
    """A* 8-voisins sur la grille ; renvoie la liste de points (u, v) ou None."""
    H, W = libre_eff.shape
    ia, ja = int(a[1] / PAS), int(a[0] / PAS); ib, jb = int(b[1] / PAS), int(b[0] / PAS)
    def ok(i, j): return 0 <= i < H and 0 <= j < W and libre_eff[i, j]
    # on tolère un départ / une arrivée juste hors grille libre : on cherche la case libre la plus proche (rayon 0,6 m)
    def snap(i, j):
        if ok(i, j): return i, j
        for r in range(1, 5):
            for di in range(-r, r + 1):
                for dj in range(-r, r + 1):
                    if ok(i + di, j + dj): return i + di, j + dj
        return None
    sa, sb = snap(ia, ja), snap(ib, jb)
    if sa is None or sb is None: return None
    pq = [(0.0, sa)]; g = {sa: 0.0}; came = {}
    while pq:
        f, cur = heapq.heappop(pq)
        if cur == sb:
            path = [cur]
            while cur in came: cur = came[cur]; path.append(cur)
            return [((j + 0.5) * PAS, (i + 0.5) * PAS) for i, j in reversed(path)]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (cur[0] + di, cur[1] + dj)
            if not ok(*n): continue
            if di and dj and not (ok(cur[0] + di, cur[1]) and ok(cur[0], cur[1] + dj)): continue
            c = g[cur] + (1.414 if di and dj else 1.0)
            if c < g.get(n, 1e9):
                g[n] = c; came[n] = cur; heapq.heappush(pq, (c + math.hypot(n[0] - sb[0], n[1] - sb[1]), n))
    return None


def largeur_min(libre, obst, path):
    """Largeur libre minimale (m) le long du chemin : 2 x distance au plus proche obstacle (transformée de distance), plafonnée."""
    d = dist_obstacles(obst, libre)
    vals = []
    for (u, v) in path:
        i, j = int(v / PAS), int(u / PAS)
        if 0 <= i < d.shape[0] and 0 <= j < d.shape[1]: vals.append(d[i, j])
    return 2 * min(vals) if vals else 0.0


def point_nomme(plan, nom):
    if nom in plan['points']: return tuple(plan['points'][nom][:2])
    for e in plan['equipements']:
        if e['id'] == nom: return (e['u'], e['v'])
    if '.' in nom:
        i, p = nom.split('.')
        for e in plan['equipements']:
            if e['id'] != i: continue
            if e['type'] == 'convoyeur' and p in ('in', 'out'): return point_local(e, 0.0 if p == 'in' else e['L'], 0.0)
            if p in e.get('ports', {}): x, y = e['ports'][p]; return point_local(e, x, y)
    raise KeyError(nom)


def verifier_flux(plan, verbose=True):
    """Pour chaque flux : chaque arête a un moyen et, selon le moyen, soit un convoyeur dont les extrémités touchent les ports des machines (<= 0,45 m), soit un chemin libre (piéton / chariot) sur la grille 25 cm.
    Renvoie (ok, rapport dict)."""
    libre, obst, passages, cour = grilles(plan)
    # un objet « posé sur » le sol n'est pas un obstacle pour son propre chemin : on dilate les obstacles de la marge d'un piéton / d'un chariot
    ob_p = dilater(obst, CLEAR_PERSONNE); ob_c = dilater(obst, CLEAR_CHARIOT)
    # les ouvertures de portes restent praticables malgré la dilatation des murs : les murs ne sont pas dans `obst`
    lib_p = libre & ~ob_p; lib_c = libre & ~ob_c
    rap = dict(flux=[], n_aretes=0, n_ok=0, ruptures=[], largeur_min_m={}); ok_all = True; traces = {}
    for fl in plan['flux']:
        lm = 9.0; chems = []
        for (a, b, moyen) in fl['aretes']:
            rap['n_aretes'] += 1; pa, pb = point_nomme(plan, a), point_nomme(plan, b); res = None; ok = False; detail = ''
            if moyen == 'convoyeur':
                cv = [e for e in plan['equipements'] if e['type'] == 'convoyeur']
                # un convoyeur relie a -> b si ses extrémités sont à <= 0,45 m de a et de b (ports) : l'aller et le retour sont acceptés
                for c in cv:
                    s_ = point_local(c, 0, 0); t_ = point_local(c, c['L'], 0)
                    if (math.dist(s_, pa) <= 0.45 and math.dist(t_, pb) <= 0.45) or (math.dist(t_, pa) <= 0.45 and math.dist(s_, pb) <= 0.45): ok = True; res = [s_, t_]; detail = c['id']; break
                if not ok: detail = 'aucun convoyeur ne relie %s à %s' % (a, b)
            elif moyen in ('machine', 'direct'):    # transfert direct entre deux machines accolées (ports à <= 0,45 m)
                ok = math.dist(pa, pb) <= 0.6; res = [pa, pb]; detail = 'machines accolées (%.2f m)' % math.dist(pa, pb)
                if not ok: detail = 'ports distants de %.2f m' % math.dist(pa, pb)
            elif moyen in ('pied', 'transpalette', 'chariot', 'vis', 'tuyau', 'camion', 'chariot_cour'):
                if moyen in ('vis', 'tuyau'):
                    ok = True; res = [pa, pb]; detail = 'liaison fixe (%s) : tracé en l\'air entre les deux ports (%.1f m)' % (moyen, math.dist(pa, pb))
                else:
                    ref = lib_p if moyen == 'pied' else lib_c; res = chemin(ref, pa, pb); ok = res is not None
                    if ok: lm = min(lm, largeur_min(libre, obst, res)); detail = '%s : %d points' % (moyen, len(res))
                    else: detail = 'pas de chemin %s de %s à %s' % (moyen, a, b)
            else:
                detail = 'moyen inconnu : ' + moyen
            if ok: rap['n_ok'] += 1
            else: rap['ruptures'].append('%s : %s -> %s (%s) : %s' % (fl['id'], a, b, moyen, detail)); ok_all = False
            chems.append(dict(a=a, b=b, moyen=moyen, ok=ok, detail=detail, path=[list(p) for p in (res or [])]))
        rap['flux'].append(dict(id=fl['id'], mode=fl['mode'], aretes=chems)); rap['largeur_min_m'][fl['id']] = round(lm, 2) if lm < 9 else None
    # impasses : tout ce qui entre sort (chaque flux de matière a un point d'entrée et un point de sortie de `plan['points']`)
    for fl in plan['flux']:
        if fl['mode'] == 'matiere':
            pts = [a for (a, b, m) in fl['aretes']] + [fl['aretes'][-1][1]]
            if not (fl.get('entree') and fl.get('sortie')): rap['ruptures'].append('%s : flux de matière sans entrée ou sans sortie déclarée' % fl['id']); ok_all = False
    rap['resume'] = '%d/%d arêtes avec moyen et chemin libre, %d rupture(s)' % (rap['n_ok'], rap['n_aretes'], len(rap['ruptures']))
    if verbose: print('verifier_flux :', rap['resume']); [print('  RUPTURE', r) for r in rap['ruptures']]
    return ok_all, rap


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
#  Schéma coté du plan (vue de dessus, un repère unique) : zones, équipements, portes, flux
# ----------------------------------------------------------------------------------------------------------------------------------------------------------------
COUL_FLUX = {'matiere': (40, 170, 70), 'personnes': (60, 110, 220), 'vehicules': (230, 150, 30)}


def schema(plan, rap, chemin_png, echelle=60):
    W, H = int(PU * echelle) + 160, int(PV * echelle) + 150
    im = Image.new('RGB', (W, H), (246, 244, 238)); d = ImageDraw.Draw(im)
    try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11); fnt2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
    except Exception: fnt = fnt2 = ImageFont.load_default()
    ox, oy = 70, 60
    P = lambda u, v: (ox + u * echelle, oy + v * echelle)
    d.rectangle([P(0, 0), P(PU, PV)], fill=(214, 214, 208), outline=(60, 60, 60), width=2)
    hl, an = plan['hall'], plan['annexe']
    d.rectangle([P(hl['u0'], hl['v0']), P(hl['u1'], hl['v1'])], fill=(232, 236, 232), outline=(40, 40, 40), width=4)
    d.rectangle([P(an['u0'], an['v0']), P(an['u1'], an['v1'])], fill=(236, 230, 214), outline=(40, 40, 40), width=3)
    for dq in plan['portes_quai']:
        d.rectangle([P(hl['u1'] - 0.12, dq['v'] - dq['w'] / 2), P(hl['u1'] + 0.12, dq['v'] + dq['w'] / 2)], fill=(250, 250, 250), outline=(200, 90, 30), width=3)
        d.text(P(hl['u1'] + 0.2, dq['v'] - 0.1), dq['id'], fill=(150, 60, 10), font=fnt2)
    for p in plan['portes_pieton']:
        if p['face'] == '+v': d.rectangle([P(p['u'] - p['w'] / 2, hl['v1'] - 0.12), P(p['u'] + p['w'] / 2, hl['v1'] + 0.12)], fill=(255, 255, 255), outline=(200, 90, 30), width=2); d.text(P(p['u'] - 0.3, hl['v1'] + 0.15), p['id'], fill=(150, 60, 10), font=fnt)
    pa = plan['porte_annexe']; d.rectangle([P(an['u1'] - 0.12, pa['v'] - pa['w'] / 2), P(an['u1'] + 0.12, pa['v'] + pa['w'] / 2)], fill=(255, 255, 255), outline=(200, 90, 30), width=2); d.text(P(an['u1'] + 0.15, pa['v'] - 0.1), pa['id'], fill=(150, 60, 10), font=fnt)
    for e in plan['equipements']:
        poly = empreinte(e)
        if not poly: continue
        col = {'camion': (255, 255, 255), 'chariot': (236, 140, 40), 'palette': (200, 170, 120), 'convoyeur': (150, 170, 190), 'silo': (190, 200, 206), 'voiture': (120, 150, 190)}.get(e['type'], (170, 180, 190))
        d.polygon([P(*p) for p in poly], fill=col, outline=(30, 30, 30))
        cu = sum(p[0] for p in poly) / 4; cv = sum(p[1] for p in poly) / 4
        if e['type'] not in ('palette',) or True: d.text(P(cu - 0.25, cv - 0.1), e['id'][:7], fill=(20, 20, 20), font=fnt)
    for a in plan.get('acteurs', []):
        x, y = P(a['u'], a['v']); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(220, 40, 120), outline=(255, 255, 255)); d.text((x + 6, y - 6), a['id'], fill=(150, 20, 80), font=fnt)
    for fl in rap['flux']:
        col = COUL_FLUX.get(fl['mode'], (0, 0, 0))
        for ar in fl['aretes']:
            pts = ar['path']
            if len(pts) < 2: continue
            c = col if ar['ok'] else (220, 30, 30)
            d.line([P(*p) for p in pts], fill=c, width=4)
            a, b = pts[-2], pts[-1]
            if len(pts) >= 2:
                ang = math.atan2(b[1] - a[1], b[0] - a[0]); x, y = P(*b)
                for s in (-0.5, 0.5): d.line([(x, y), (x - 11 * math.cos(ang + s), y - 11 * math.sin(ang + s))], fill=c, width=3)
    # cotes : parcelle, hall
    d.text((ox, 12), plan['nom'] + ' : plan de flux, parcelle 20 x 10 m (u vers la droite-bas de l\'écran, v vers le bas)', fill=(10, 10, 10), font=fnt2)
    d.text((ox, 32), 'Preuve (grille 25 cm) : ' + rap['resume'] + '   |  vert = matière, bleu = personnes, orange = véhicules, rouge = rupture', fill=(10, 80, 10) if not rap['ruptures'] else (200, 20, 20), font=fnt)
    d.text((ox, oy + PV * echelle + 8), 'hall %.1f x %.1f m (%d m2)   annexe %.1f x %.1f m   quai surélevé %.2f m   échelle : 1 m = %d px' % (hl['u1'] - hl['u0'], hl['v1'] - hl['v0'], (hl['u1'] - hl['u0']) * (hl['v1'] - hl['v0']), an['u1'] - an['u0'], an['v1'] - an['v0'], FZ, echelle), fill=(30, 30, 30), font=fnt)
    for k in range(0, 21, 5):
        x, y = P(k, PV); d.line([(x, y), (x, y + 6)], fill=(0, 0, 0)); d.text((x - 6, y + 22), str(k), fill=(0, 0, 0), font=fnt)
    for k in range(0, 11, 5):
        x, y = P(0, k); d.line([(x - 6, y), (x, y)], fill=(0, 0, 0)); d.text((x - 30, y - 6), str(k), fill=(0, 0, 0), font=fnt)
    im.save(chemin_png); return chemin_png


def fleches_sur_image(plan, rap, cam, img_png, out_jpg, offset=(0, 0), scale=1.0, label=''):
    """Projette les chemins de la preuve sur l'image finale (mêmes équations que la caméra du jeu). cam = dict de GAB.camera ; offset = recadrage (px) ; scale = réduction appliquée."""
    import blender_iso_gabarit as GAB
    im = Image.open(img_png).convert('RGBA'); bg = Image.new('RGBA', im.size, (236, 233, 226, 255)); bg.alpha_composite(im); d = ImageDraw.Draw(bg)
    def proj(u, v, z):
        x, y = GAB.projeter(cam, (u - PU / 2, PV / 2 - v, z)); return ((x - offset[0]) * scale, (y - offset[1]) * scale)
    try: fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(11, int(15 * scale * cam['ppc'] / 396 * 0.6)))
    except Exception: fnt = ImageFont.load_default()
    n = 0
    for fl in rap['flux']:
        col = COUL_FLUX.get(fl['mode'], (0, 0, 0))
        for ar in fl['aretes']:
            n += 1; c = (60, 200, 80) if ar['ok'] else (240, 40, 40)
            pts = ar['path']
            if len(pts) < 2: continue
            z = FZ + 0.15 if (min(p[0] for p in pts) < plan['hall']['u1'] + 0.2 and fl['mode'] != 'vehicules') else 0.25
            pp = [proj(p[0], p[1], z if not (len(p) > 2) else p[2]) for p in pts]
            lw = max(3, int(4 * scale * cam['ppc'] / 396))
            d.line(pp, fill=c + (255,), width=lw, joint='curve')
            a, b = pp[-2], pp[-1]; ang = math.atan2(b[1] - a[1], b[0] - a[0]); r = 7 * lw / 3
            for s_ in (-0.45, 0.45): d.line([b, (b[0] - r * math.cos(ang + s_), b[1] - r * math.sin(ang + s_))], fill=c + (255,), width=lw)
            x, y = pp[0]; d.ellipse([x - lw * 1.4, y - lw * 1.4, x + lw * 1.4, y + lw * 1.4], fill=(255, 255, 255, 255), outline=c + (255,), width=2); d.text((x - lw * 0.7, y - lw * 1.1), str(n), fill=(20, 20, 20, 255), font=fnt)
    d.text((8, 6), label, fill=(20, 20, 20, 255), font=fnt)
    bg.convert('RGB').save(out_jpg, quality=90); return out_jpg


if __name__ == '__main__':
    t = sys.argv[1]; plan = charger(t); ok, rap = verifier_flux(plan)
    out = os.path.join(HERE, t); os.makedirs(out, exist_ok=True)
    schema(plan, rap, os.path.join(out, 'schema_flux.png')); json.dump(rap, open(os.path.join(out, 'verif_flux.json'), 'w'), ensure_ascii=False, indent=1)
    print('schéma :', os.path.join(out, 'schema_flux.png')); sys.exit(0 if ok else 1)
