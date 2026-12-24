#!/usr/bin/env python3
"""Post-traitement des usines (numpy + PIL, sans scipy) : étalonnage Anno (RGB seul, jamais l'alpha), calque d'émission, réduction, recadrage, flèches de flux, planche avant / après."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def courbe(rgb, gamma=1.30, gain=1.08, sat=1.14, chaud=0.06, froid=0.07):
    """Courbe en S Anno : ombres creusées, hautes lumières tenues, virage chaud (lumières) / froid (ombres) - même formule que grade_anno.courbe, réglée plus douce (la scène a déjà un soleil à 4 500 K)."""
    L = np.clip(lum(rgb), 1e-3, 1); y = np.clip(np.power(L, gamma) * gain, 0, 1); k = (y / L)[..., None]; out = rgb * k
    g = lum(out)[..., None]; out = g + (out - g) * sat
    w_h = np.clip((y - 0.45) / 0.5, 0, 1)[..., None] ** 1.2; w_s = np.clip((0.45 - y) / 0.45, 0, 1)[..., None] ** 1.2
    out = out * (1 + w_h * np.array([chaud, chaud * 0.35, -chaud * 1.2])) * (1 + w_s * np.array([-froid * 0.8, -froid * 0.1, froid]))
    return np.clip(out, 0, 1)


def graduer(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; rgb = courbe(a[..., :3]); out = a.copy(); out[..., :3] = np.where(a[..., 3:4] > 0.01, rgb, a[..., :3])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


def emission_alpha(im):
    """Passe d'émission : fond noir opaque -> alpha = max(r, g, b), couleur dépremultipliée (additif propre sur l'image de jour)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; rgb = a[..., :3] * a[..., 3:4]; m = rgb.max(axis=2); al = np.clip(m * 1.6, 0, 1)
    col = np.where(al[..., None] > 1e-3, rgb / np.maximum(al[..., None], 1e-3), 0); out = np.dstack([np.clip(col, 0, 1), al])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


def recadrer(im, bbox=None, marge=2):
    bb = bbox or im.getchannel('A').getbbox(); bb = (max(0, bb[0] - marge), max(0, bb[1] - marge), min(im.width, bb[2] + marge), min(im.height, bb[3] + marge)); return im.crop(bb), bb


def sur_fond(im, fond=(226, 223, 214)):
    bg = Image.new('RGBA', im.size, fond + (255,)); bg.alpha_composite(im.convert('RGBA')); return bg.convert('RGB')


def police(n, gras=False):
    try: return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if gras else ''), n)
    except Exception: return ImageFont.load_default()


def fleches(plan, rap, proj, img, label='', echelle=1.0):
    """Dessine sur `img` (RGBA, déjà à la taille finale) les chemins de la preuve : vert = matière, bleu = personnes, orange = véhicules, rouge = rupture. proj(u, v, z) -> (x, y) en px de `img`."""
    bg = Image.new('RGBA', img.size, (232, 229, 220, 255)); bg.alpha_composite(img.convert('RGBA')); d = ImageDraw.Draw(bg, 'RGBA'); FZ = 1.15
    col = {'matiere': (30, 170, 60), 'personnes': (40, 100, 235), 'vehicules': (240, 140, 20)}; f = police(max(11, int(13 * echelle)), True); n = 0; lw = max(3, int(4 * echelle)); hall = plan['hall']
    for fl in rap['flux']:
        for ar in fl['aretes']:
            n += 1; pts = ar['path']
            if len(pts) < 2: continue
            c = col.get(fl['mode'], (0, 0, 0)) if ar['ok'] else (235, 30, 30); dans_hall = min(p[0] for p in pts) < hall['u1'] + 0.2 and max(p[0] for p in pts) < hall['u1'] + 0.6
            z = (FZ + 0.12) if dans_hall else (0.15 if fl['mode'] != 'matiere' else FZ + 0.3)
            if ar['moyen'] in ('tuyau', 'vis'): z = FZ + 3.3
            pp = [proj(p[0], p[1], z) for p in pts]
            d.line(pp, fill=c + (235,), width=lw, joint='curve')
            a, b = pp[-2], pp[-1]; ang = math.atan2(b[1] - a[1], b[0] - a[0]); r = 6.5 * lw / 2
            for s in (-0.45, 0.45): d.line([b, (b[0] - r * math.cos(ang + s), b[1] - r * math.sin(ang + s))], fill=c + (255,), width=lw)
            x, y = pp[0]; rr = lw * 1.9; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(255, 255, 255, 240), outline=c + (255,), width=2); d.text((x - rr * 0.55, y - rr * 0.8), str(n), fill=(20, 20, 20, 255), font=police(max(9, int(rr * 1.2)), True))
    d.rectangle([0, 0, bg.width, 20 + int(8 * echelle)], fill=(255, 255, 255, 200)); d.text((6, 4), label + '   vert = matière, bleu = personnes, orange = véhicules, rouge = rupture   (%d arêtes)' % n, fill=(10, 10, 10, 255), font=police(max(11, int(12 * echelle))))
    return bg.convert('RGB')


def planche_avant_apres(avant, apres_ext, apres_int, sortie, titre):
    """Planche : l'ancienne usine (sprite du jeu) à gauche, nouvelles vues extérieure et intérieure à droite, même échelle de pixel."""
    h = 640; ims = []
    for im in (avant, apres_ext, apres_int):
        s = h / im.height; ims.append(im.resize((int(im.width * s), h), Image.LANCZOS))
    W = sum(i.width for i in ims) + 40 * 4; sheet = Image.new('RGB', (W, h + 120), (236, 233, 224)); d = ImageDraw.Draw(sheet); x = 40
    for im, t in zip(ims, ('AVANT : usine_moyenne_f2 (sprite actuel)', 'APRÈS : extérieur v2', 'APRÈS : intérieur v2 (coupe)')):
        d.text((x, 20), t, fill=(20, 20, 20), font=police(20, True)); sheet.paste(sur_fond(im, (236, 233, 224)), (x, 70)); x += im.width + 40
    d.text((40, h + 84), titre, fill=(60, 60, 60), font=police(16)); sheet.save(sortie, quality=92); return sortie
