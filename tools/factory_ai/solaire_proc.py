"""Centrale solaire 12x12 rendue géométriquement : panneaux identiques, plans, régulièrement espacés (orientation sud-est, face inclinée vers +u)."""
import random, json, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFilter
random.seed(3); np.random.seed(3)
N = 12; S = 128; M = 24; HB = 200
W = 2 * N * S + 2 * M; H = N * S + HB + 2 * M; ox = W / 2; oy = M + HB
P = lambda u, v, z=0: ((u - v) * S + ox, (u + v) * S / 2 - z + oy)
K = 2                                  # sur-échantillonnage x2 puis réduction (bords nets)
im = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
def Q(pts, fill, out=None, w=1):
    d.polygon([(x * K, y * K) for x, y in (P(*p) for p in pts)], fill=fill, outline=out)
def Ln(a, b, fill, w=2):
    d.line([(P(*a)[0] * K, P(*a)[1] * K), (P(*b)[0] * K, P(*b)[1] * K)], fill=fill, width=w * K)
# --- sol : gravier clair
Q([(0, 0), (N, 0), (N, N), (0, N)], (176, 171, 160, 255))
sol = Image.new('RGBA', im.size, (0, 0, 0, 0)); a = np.array(sol)
g = np.random.randint(-14, 14, (im.size[1], im.size[0], 1))
msk = np.array(im.split()[3]) > 0
base = np.array(im.convert('RGB')).astype(int) + g
base = np.clip(base, 0, 255).astype('uint8')
res = np.dstack([base, np.array(im.split()[3])]); im = Image.fromarray(res, 'RGBA'); d = ImageDraw.Draw(im)
# --- rangées
UB, DP, HI, LO = 0.35, 0.62, 80, 16
PITCH = 1.18; CELL_V = 0.34
rows = []
u = UB
while u + DP < N - 0.35:
    rows.append(u); u += PITCH
def face(u0, v, z_u):                      # z sur la face inclinée
    return HI - (z_u - u0) / DP * (HI - LO)
for u0 in rows:
    v1 = 9.5 if u0 > 9.4 else N - 0.45
    v0 = 0.45
    # ombre au sol (lumière haut-gauche -> ombre vers +u)
    Q([(u0 + DP * 0.2, v0, 0), (u0 + DP + 0.42, v0, 0), (u0 + DP + 0.42, v1, 0), (u0 + DP * 0.2, v1, 0)], (120, 116, 108, 255))
    # pieds sous le bord bas
    v = v0 + 0.3
    while v < v1:
        Ln((u0 + DP, v, 0), (u0 + DP, v, LO), (70, 72, 78, 255), 3); v += 1.02
    # face inclinée : modules identiques
    nv = int((v1 - v0) / CELL_V)
    for i in range(nv):
        va, vb = v0 + i * CELL_V, v0 + (i + 1) * CELL_V - 0.015
        for j in range(3):                 # 3 rangées de cellules dans la profondeur
            ua, ub = u0 + j * DP / 3, u0 + (j + 1) * DP / 3
            shade = 0.86 + j * 0.16
            c = tuple(min(255, int(x * shade)) for x in (34, 62, 132)) + (255,)
            Q([(ua, va, face(u0, 0, ua)), (ua, vb, face(u0, 0, ua)), (ub, vb, face(u0, 0, ub)), (ub, va, face(u0, 0, ub))], c)
    # cadre : liseré clair du bord bas et du bord haut
    Ln((u0 + DP, v0, LO), (u0 + DP, v1, LO), (200, 205, 215, 255), 2)
    Ln((u0, v0, HI), (u0, v1, HI), (150, 158, 175, 255), 2)
    # tranche visible à l'extrémité v1
    Q([(u0, v1, 0), (u0, v1, HI), (u0 + DP, v1, LO), (u0 + DP, v1, 0)], (36, 40, 52, 255))
    Q([(u0, v1, HI - 4), (u0, v1, HI), (u0 + DP, v1, LO), (u0 + DP, v1, LO - 4)], (190, 195, 205, 255))
# --- local technique : conteneur blanc + onduleurs
def box(u0, u1, v0, v1, h, ct, cf, cd):
    Q([(u0, v1, 0), (u1, v1, 0), (u1, v1, h), (u0, v1, h)], cf)
    Q([(u1, v0, 0), (u1, v1, 0), (u1, v1, h), (u1, v0, h)], cd)
    Q([(u0, v0, h), (u1, v0, h), (u1, v1, h), (u0, v1, h)], ct)
for (a0, a1) in ((10.0, 10.5), (10.65, 11.15)):
    box(a0, a1, 8.6, 9.2, 55, (225, 225, 222, 255), (238, 238, 236, 255), (205, 205, 203, 255))
box(10.2, 11.7, 10.0, 11.6, 120, (246, 246, 246, 255), (232, 232, 230, 255), (206, 206, 204, 255))
for k in range(1, 6):
    Ln((10.2 + k * 1.5 / 6, 11.6, 6), (10.2 + k * 1.5 / 6, 11.6, 114), (190, 190, 188, 255), 2)
Q([(10.95, 10.3, 120), (11.4, 10.3, 120), (11.1, 10.78, 120), (11.5, 10.78, 120), (10.75, 11.45, 120), (10.9, 10.95, 120), (10.6, 10.95, 120)], (20, 105, 232, 255))   # éclair bleu
# --- clôture blanche (bords arrière puis bords avant)
def clot(a, b, n):
    for i in range(n + 1):
        t = i / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        Ln((p[0], p[1], 0), (p[0], p[1], 34), (245, 245, 245, 255), 3)
    Ln((a[0], a[1], 30), (b[0], b[1], 30), (240, 240, 240, 255), 2); Ln((a[0], a[1], 18), (b[0], b[1], 18), (240, 240, 240, 255), 2)
clot((0.05, 0.05), (N - 0.05, 0.05), 48); clot((0.05, 0.05), (0.05, N - 0.05), 48)
clot((N - 0.05, 0.05), (N - 0.05, N - 0.05), 48); clot((0.05, N - 0.05), (N - 0.05, N - 0.05), 48)
im = im.resize((W, H), Image.LANCZOS)
im.save('../../assets/factory_hd/bat_centrale_solaire_12x12_d.png')
bb = im.getbbox(); print(im.size, bb)
a = json.load(open('../../assets/factory_hd/ancres.json'))
e = dict(a['bat_centrale_solaire_12x12_c.png']); e['largeur'], e['hauteur'], e['ancre_y'] = W, H, bb[3]; e['emprise_cases'] = 12
a['bat_centrale_solaire_12x12_d.png'] = e; json.dump(a, open('../../assets/factory_hd/ancres.json', 'w'), indent=1, ensure_ascii=False)
shutil.copy('../../assets/factory_hd/ombres/bat_centrale_solaire_12x12_c.png', '../../assets/factory_hd/ombres/bat_centrale_solaire_12x12_d.png')
v = im.copy(); v.thumbnail((1500, 1500)); b = Image.new('RGBA', v.size, (236, 236, 232, 255)); b.alpha_composite(v); b.convert('RGB').save('s41_solaire.png')
