#!/usr/bin/env python3
"""Planche de démonstration : une parcelle d'élevage cloud (grande échelle, sans animaux) + un troupeau posé par code, profondeur par y.
    python3 demo_troupeau.py <espece> [sortie.png] [--n N]      espece : fchicken | fcattle | fpig | fsheep | tout
Même principe que le jeu (HERD) : le jeu garde l'effectif réel et n'affiche qu'une fraction lisible (voir INTEGRATION_CLOUD.md).
Les polygones (sol libre de chaque parcelle, coordonnées du PNG final) sont repérés à la main sur le sprite retenu : à refaire si le sprite change."""
import json, math, os, random, sys
from PIL import Image, ImageDraw

RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
D = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
BG = (118, 150, 112)
# espece -> (parcelle, [(sprite, poids)], effectif affiché, largeur px d'une bête, polygones du sol libre, polygones exclus, distance mini)
CFG = {
    'fchicken': ('fchicken', [('poule_blanche', 0.55), ('poule_brune', 0.40), ('coq', 0.05)], 280, 17,
                 [[(345, 545), (430, 470), (520, 410), (600, 390), (700, 435), (722, 462), (650, 560), (520, 655), (420, 690), (350, 630)], [(130, 470), (190, 475), (230, 520), (320, 610), (380, 670), (320, 650), (200, 570), (140, 510)]],
                 [[(625, 405), (670, 365), (715, 385), (715, 425), (660, 435)]], 10),
    'fcattle': ('fcattle', [('vache', 1.0)], 32, 52,
                [[(270, 410), (385, 355), (450, 320), (520, 290), (600, 300), (700, 360), (780, 400), (600, 500), (470, 550), (380, 500)]],
                [[(515, 330), (560, 290), (640, 300), (645, 350), (590, 400), (525, 375)]], 30),
    'fpig': ('fpig', [('porc', 1.0)], 65, 36,
             [[(300, 430), (380, 395), (430, 330), (490, 300), (560, 330), (600, 380), (560, 420), (520, 440)], [(230, 470), (300, 440), (370, 490), (300, 520)], [(440, 560), (520, 500), (600, 540), (500, 620)]],
             [[(510, 400), (580, 365), (640, 410), (630, 455), (570, 495), (510, 470)]], 20),
    'fsheep': ('fsheep', [('mouton', 1.0)], 80, 34,
               [[(70, 405), (150, 410), (330, 455), (300, 530), (270, 550), (190, 500), (110, 445)], [(330, 595), (400, 645), (470, 600), (540, 545), (500, 515), (420, 525), (345, 560)], [(480, 455), (570, 400), (700, 335), (740, 385), (600, 500), (540, 530)]],
               [], 20),
}
POIDS_POSE = [0.30, 0.35, 0.20, 0.15]


def charge(nom):
    p = os.path.join(D, nom + '.png')
    if not os.path.exists(p):
        return None, None
    s = Image.open(p).convert('RGBA'); o = os.path.join(D, 'ombres', nom + '.png')
    return s, (Image.open(o).convert('RGBA') if os.path.exists(o) else None)


def compose(espece, n=None, graine=7):
    parc, bestiaire, n0, larg, poly, excl, dmin = CFG[espece]
    n = n or n0
    base, _ = charge(parc)
    img = Image.new('RGBA', base.size, BG + (255,)); img.alpha_composite(base)
    anc = json.load(open(os.path.join(D, 'ancres.json')))
    m = Image.new('L', base.size, 0); dm = ImageDraw.Draw(m)
    for pl in poly:
        dm.polygon(pl, fill=255)
    for pl in excl:
        dm.polygon(pl, fill=0)
    xs = [p[0] for pl in poly for p in pl]; ys = [p[1] for pl in poly for p in pl]
    rnd = random.Random(graine); pts = []
    d = dmin
    for essai in range(60000):
        if len(pts) >= n:
            break
        if essai and essai % 6000 == 0:
            d *= 0.85
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if m.getpixel((int(x), int(y))) and all(math.hypot((x - q[0]) * 1.0, (y - q[1]) * 1.8) > d for q in pts):
            pts.append((x, y))
    pts.sort(key=lambda p: p[1])
    noms = [b[0] for b in bestiaire]; pw = [b[1] for b in bestiaire]
    cache = {}
    for (x, y) in pts:
        nom = rnd.choices(noms, pw)[0]
        pose = rnd.choices([1, 2, 3, 4], POIDS_POSE if espece == 'fchicken' else [0.4, 0.3, 0.2, 0.1])[0]
        key = f'{nom}_{pose}'
        if key not in cache:
            cache[key] = charge(key)
        s, o = cache[key]
        if s is None:
            continue
        a = anc[key + '.png']; k = larg / s.width * (1.15 if nom == 'coq' else 1.0)
        sz = (max(1, round(s.width * k)), max(1, round(s.height * k)))
        flip = rnd.random() < 0.5
        for im in (o, s):
            if im is None:
                continue
            t = im.resize(sz, Image.LANCZOS)
            if flip:
                t = t.transpose(Image.FLIP_LEFT_RIGHT)
            ax = (s.width - a['ancre_x'] if flip else a['ancre_x']) * k
            img.alpha_composite(t, (round(x - ax), round(y - a['ancre_y'] * k)))
    return img.convert('RGB'), len(pts)


def planche_tout(sortie):
    """Les 4 parcelles avec leur troupeau, en 2 x 2 (compteurs en légende)."""
    from PIL import ImageFont
    cases = []
    for e in ('fchicken', 'fcattle', 'fpig', 'fsheep'):
        im, k = compose(e)
        from PIL import ImageChops
        bb = ImageChops.difference(im.convert('RGB'), Image.new('RGB', im.size, BG)).getbbox() or (0, 0) + im.size
        cases.append((e, k, im.crop(bb)))
    cw = max(c[2].width for c in cases) + 20; ch = max(c[2].height for c in cases) + 50
    s_ = 1
    pl = Image.new('RGB', (cw * 2, ch * 2), BG)
    d = ImageDraw.Draw(pl)
    for i, (e, k, im) in enumerate(cases):
        x, y = (i % 2) * cw + 10, (i // 2) * ch + 40
        pl.paste(im, (x, y), im if im.mode == 'RGBA' else None)
        d.text((x, y - 28), f'{e} : {k} betes affichees', fill=(255, 255, 255))
    pl.save(sortie); print('tout ->', sortie)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    esp = args[0] if args else 'fchicken'
    if esp == 'tout':
        planche_tout(args[1] if len(args) > 1 else os.path.join(D, '_apercus', 'demo_troupeaux.png')); sys.exit(0)
    n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else None
    sortie = args[1] if len(args) > 1 else os.path.join(D, '_apercus', f'demo_troupeau_{esp}.png')
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    im, k = compose(esp, n)
    im.save(sortie); print(esp, k, 'bêtes ->', sortie)
