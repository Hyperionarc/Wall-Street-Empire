"""inventaire_ouvertures_laiterie.py : compare, chiffres à l'appui, les ouvertures (portes, fenêtres) dessinées dans la vue INTÉRIEURE et dans la vue EXTÉRIEURE de la ferme laitière.
Entrées : <image_int>_meta.json et <image_ext>_meta.json (champ « ouvertures » écrit par blender_laiterie_axe.py : une ligne par porte/fenêtre réellement construite).
Référence : la liste UNIQUE de scenes_laiterie_axe.py (OUV_*, FEN_*, fen_est(), fen_nord()).
Sorties : tableau markdown + schéma annoté (plan vu de dessus : ouvertures numérotées, chemins des vaches).
Usage : python inventaire_ouvertures_laiterie.py META_INT.json META_EXT.json SORTIE_PREFIXE
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes_laiterie_axe as SA

TOL = 0.021


def attendu():
    """[(id, genre, axe, p, a, b, h_ou_z0, z1, libellé)] depuis la liste unique. axe 'v' : mur à u constant (face est/ouest) ; 'u' : mur à v constant (nord/sud)."""
    S = SA.STAB; L = SA.LAITERIE; N = SA.NURSERIE; t = 0.3; out = []
    for (i, nom, a, b, h) in SA.OUV_EST: out.append((i, 'porte', 'v', S['u1'] - 0.1, a, b, h, None, nom))
    for (i, nom, a, b, h) in SA.OUV_SUD: out.append((i, 'porte', 'u', S['v1'] - 0.1, a, b, h, None, nom))
    for (i, nom, a, b, h) in SA.OUV_NORD: out.append((i, 'porte', 'u', S['v0'] + t / 2, a, b, h, None, nom))
    for (i, nom, a, b, h) in SA.OUV_AILE_SUD: out.append((i, 'porte', 'u', L['v1'] - 0.1, a, b, h, None, nom))
    for (i, nom, a, b, h) in SA.OUV_NURS_SUD: out.append((i, 'porte', 'u', N['v1'] - 0.1, a, b, h, None, nom))
    for k, (a, b, z0, z1) in enumerate(SA.fen_est()): out.append(('FE%d' % (k + 1), 'fenetre', 'v', S['u1'], a, b, z0, z1, 'fenêtre mur est'))
    for k, (a, b, z0, z1) in enumerate(SA.FEN_SUD): out.append(('FS%d' % (k + 1), 'fenetre', 'u', S['v1'], a, b, z0, z1, 'fenêtre pignon sud'))
    for k, (a, b, z0, z1) in enumerate(SA.fen_nord()): out.append(('FN%d' % (k + 1), 'fenetre', 'u', S['v0'] + t, a, b, z0, z1, 'fenêtre mur nord'))
    for k, (a, b, z0, z1) in enumerate(SA.FEN_OUEST): out.append(('FO%d' % (k + 1), 'fenetre', 'v', S['u0'] + t, a, b, z0, z1, 'fenêtre mur ouest'))
    for k, (a, b, z0, z1) in enumerate(SA.FEN_AILE_SUD): out.append(('FA%d' % (k + 1), 'fenetre', 'u', L['v1'], a, b, z0, z1, 'fenêtre aile sud'))
    for k, (a, b, z0, z1) in enumerate(SA.FEN_AILE_NORD): out.append(('FB%d' % (k + 1), 'fenetre', 'u', L['v0'] + 0.3, a, b, z0, z1, 'fenêtre aile nord'))
    for k, (a, b, z0, z1) in enumerate(SA.FEN_NURS_SUD): out.append(('FR%d' % (k + 1), 'fenetre', 'u', N['v1'], a, b, z0, z1, 'fenêtre nurserie sud'))
    return out


def trouver(log, e):
    (i, genre, axe, p, a, b, h, z1, nom) = e
    for l in log:
        if l[0] != genre or l[1] != axe: continue
        if abs(l[3] - a) > TOL or abs(l[4] - b) > TOL: continue
        if genre == 'porte' and abs(l[5] - h) <= TOL: return l
        if genre == 'fenetre' and abs(l[5] - h) <= TOL and abs(l[6] - z1) <= TOL: return l
    return None


def comparer(meta_int, meta_ext):
    att = attendu(); li = json.load(open(meta_int)).get('ouvertures', []); le = json.load(open(meta_ext)).get('ouvertures', [])
    rows = []
    for e in att:
        ri = trouver(li, e); re_ = trouver(le, e); rows.append((e, ri is not None, re_ is not None))
    return rows, li, le


def tableau(rows):
    L = ['| id | genre | mur | position le long du mur (m) | largeur x hauteur (m) | intérieur | extérieur | libellé |', '|---|---|---|---|---|---|---|---|']
    for (e, ii, ee) in rows:
        (i, genre, axe, p, a, b, h, z1, nom) = e
        mur = {'v': 'est/ouest (u=%.1f)' % p, 'u': 'nord/sud (v=%.1f)' % p}[axe]; pos = ('v %.1f-%.1f' if axe == 'v' else 'u %.1f-%.1f') % (a, b)
        dim = ('%.1f x %.1f' % (b - a, h)) if genre == 'porte' else ('%.1f x %.1f (z %.1f-%.1f)' % (b - a, z1 - h, h, z1))
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (i, genre, mur, pos, dim, 'OUI' if ii else 'NON', 'OUI' if ee else 'NON', nom))
    return '\n'.join(L)


def schema(chemin, rows, K=14):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 78 * K, 62 * K; im = Image.new('RGB', (W, H + 150), (246, 244, 236)); d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13); fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
    except Exception: f = fb = ImageFont.load_default()
    # repère : u -> x (vers la droite), v -> y (vers le bas) : PLAN vu de dessus (pas l'axonométrie)
    X = lambda u: 20 + u * K; Y = lambda v: 20 + v * K
    def rect(r, fill=None, out=(90, 90, 90), w=2): d.rectangle([X(r[0]), Y(r[1]), X(r[2]), Y(r[3])], fill=fill, outline=out, width=w)
    S = SA.STAB; rect((S['u0'], S['v0'], S['u1'], S['v1']), (232, 226, 208)); rect((SA.IN['u0'], SA.IN['v0'], SA.IN['u1'], SA.IN['v1']), (214, 214, 208), (150, 150, 150), 1)
    L = SA.LAITERIE; N = SA.NURSERIE; rect((L['u0'], L['v0'], L['u1'], L['v1']), (226, 232, 236)); rect((N['u0'], N['v0'], N['u1'], N['v1']), (236, 232, 226))
    rect(SA.PADDOCK, (190, 170, 130), (40, 120, 60)); rect(SA.LANE_EST, (205, 205, 200), (60, 60, 60), 1); rect(SA.LANE_P2, (205, 205, 200), (60, 60, 60), 1)
    for (b, bd) in SA.BU.items(): pass
    for lg in SA.logettes(): d.rectangle([X(lg['u'] - 1.2), Y(lg['v'] - SA.LOG_W / 2), X(lg['u'] + 1.2), Y(lg['v'] + SA.LOG_W / 2)], outline=(160, 150, 120))
    cx, cy, R_ = SA.CARRE['cu'], SA.CARRE['cv'], SA.CARRE['R']; d.ellipse([X(cx - R_), Y(cy - R_), X(cx + R_), Y(cy + R_)], outline=(60, 90, 140), width=3)
    # chemins des vaches (rouge) : logette -> allée -> passage transversal -> porte est -> couloir clôturé -> portail -> paddock
    def fl(pts, col=(200, 30, 30)):
        P_ = [(X(u), Y(v)) for (u, v) in pts]; d.line(P_, fill=col, width=4)
        (x0, y0), (x1, y1) = P_[-2], P_[-1]; import math
        a = math.atan2(y1 - y0, x1 - x0); d.polygon([(x1, y1), (x1 - 12 * math.cos(a - 0.4), y1 - 12 * math.sin(a - 0.4)), (x1 - 12 * math.cos(a + 0.4), y1 - 12 * math.sin(a + 0.4))], fill=col)
    e2 = SA.OUV_EST[1]; e3 = SA.OUV_EST[2]; ym2 = (e2[2] + e2[3]) / 2; ym3 = (e3[2] + e3[3]) / 2
    fl([(27.0, 30.0), (27.0, ym2), (S['u1'] + 0.3, ym2), (49.0, ym2), (50.0 + 1.5, ym2)])                                       # passage 2 : sortie libre
    fl([(33.4, 52.7), (45.0, 52.7), (45.0, ym3), (49.0, ym3), (48.4, 46.4), (51.5, 46.4)])                                   # post-traite : couloir sud -> E3 -> couloir clôturé -> portail -> paddock
    fl([(46.0, 13.3), (50.0, 13.3)], (30, 100, 30)); d.text((X(50.3), Y(11.2)), 'tracteur + remorque (balles)', fill=(30, 100, 30), font=f)
    for (e, ii, ee) in rows:
        (i, genre, axe, p, a, b, h, z1, nom) = e
        col = (0, 120, 200) if genre == 'porte' else (120, 160, 120); w = 7 if genre == 'porte' else 4
        if not (ii and ee): col = (255, 0, 255)
        if axe == 'v': d.line([(X(p), Y(a)), (X(p), Y(b))], fill=col, width=w); tx, ty = X(p) + (6 if p > 30 else -34), Y((a + b) / 2) - 7
        else: d.line([(X(a), Y(p)), (X(b), Y(p))], fill=col, width=w); tx, ty = X((a + b) / 2) - 8, Y(p) + (6 if p > 30 else -20)
        if genre == 'porte': d.text((tx, ty), i, fill=col, font=fb)
    d.text((20, H + 10), 'PLAN vu de dessus (u vers la droite, v vers le bas). Bleu = portes ; vert = fenêtres ; rouge = chemin des vaches ; magenta = écart intérieur/extérieur.', fill=(0, 0, 0), font=f)
    ny = H + 34
    for (e, ii, ee) in rows:
        if e[1] == 'porte': d.text((20, ny), '%s  %s  v/u %.1f-%.1f  larg %.1f m  haut %.1f m  [int %s / ext %s]' % (e[0], e[8], e[4], e[5], e[5] - e[4], e[6], 'OUI' if ii else 'NON', 'OUI' if ee else 'NON'), fill=(30, 30, 30), font=f); ny += 15
        if ny > H + 140: break
    im.save(chemin)


if __name__ == '__main__':
    mi, me, pre = sys.argv[1:4]; rows, li, le = comparer(mi, me)
    t = tableau(rows); open(pre + '.md', 'w').write(t + '\n'); schema(pre + '_schema.png', rows)
    for nom, lg in (('int', li), ('ext', le)):
        att = attendu(); ex = [l for l in lg if not any(trouver([l], e) for e in att)]
        print('%s : %d appels de dessin hors liste de reference (cloisons internes, vantaux) : %s' % (nom, len(ex), ex))
    n = len(rows); nd = sum(1 for r in rows if r[0][1] == 'porte'); print('ouvertures de reference : %d (portes %d, fenetres %d)' % (n, nd, n - nd))
    print('dessinees int : %d / %d ; ext : %d / %d ; ecarts : %d' % (sum(r[1] for r in rows), n, sum(r[2] for r in rows), n, sum(1 for r in rows if not (r[1] and r[2]))))
    print(t)
