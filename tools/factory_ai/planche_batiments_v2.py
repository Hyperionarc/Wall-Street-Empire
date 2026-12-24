#!/usr/bin/env python3
"""Planche « avant / après » de la banque et de l'éolienne v2 dans le VRAI jeu (captures headless 1280 x 800, zoom normal et zoom maximal, à côté de bâtiments voisins).

Le rendu par défaut du jeu n'est PAS modifié : on construit une COPIE DE TEST du jeu dans un dossier temporaire (liens symboliques vers le dépôt, sauf :
  - assets/phase2_hd/banque.png et eolienne.png = les sprites v2 ;
  - tools/build.py copié sans 'eolienne' dans P2_FLIP : le miroir horizontal du build était fait pour l'ancien sprite rendu avec la lumière à droite ; le v2 est déjà éclairé à gauche).
« Avant » = le city.html du dépôt (build actuel). Les emplacements des bâtiments (spots.json) sont figés : mêmes cases avant et après.

Usage :
    python3 tools/factory_ai/planche_batiments_v2.py --banque assets/phase2_hd/banque_v2.png --eolienne assets/phase2_hd/eolienne_v2.png [--sans-build] [--tmp /tmp/ws_bat_v2]
Sorties : wall-street-empire/assets/_apercus_jeu/batiments_v2/{avant,apres}_{banque,eolienne}_{normal,max}.png, planche_avant_apres.png, spots.json
"""
import argparse, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
JEU = os.path.join(RACINE, 'wall-street-empire')


def preparer(tmp, banque, eolienne):
    shutil.rmtree(tmp, ignore_errors=True)
    for d in ('wall-street-empire/tools', 'wall-street-empire/assets/phase2_hd', 'assets'):
        os.makedirs(os.path.join(tmp, d), exist_ok=True)
    for f in os.listdir(JEU):
        if f not in ('tools', 'assets', 'city.html'): os.symlink(os.path.join(JEU, f), os.path.join(tmp, 'wall-street-empire', f))
    for f in os.listdir(os.path.join(JEU, 'tools')):
        if f != 'build.py': os.symlink(os.path.join(JEU, 'tools', f), os.path.join(tmp, 'wall-street-empire', 'tools', f))
    for f in os.listdir(os.path.join(JEU, 'assets')):
        if f != 'phase2_hd': os.symlink(os.path.join(JEU, 'assets', f), os.path.join(tmp, 'wall-street-empire', 'assets', f))
    for f in os.listdir(os.path.join(RACINE, 'assets')): os.symlink(os.path.join(RACINE, 'assets', f), os.path.join(tmp, 'assets', f))
    os.symlink(os.path.join(RACINE, 'tools'), os.path.join(tmp, 'tools'))
    src = open(os.path.join(JEU, 'tools', 'build.py'), encoding='utf-8').read()
    assert "'stade_sport', 'eolienne', 'puits_petrole'" in src, 'P2_FLIP a changé : adapter le script'
    open(os.path.join(tmp, 'wall-street-empire', 'tools', 'build.py'), 'w', encoding='utf-8').write(src.replace("'stade_sport', 'eolienne', 'puits_petrole'", "'stade_sport', 'puits_petrole'"))
    shutil.copy(banque, os.path.join(tmp, 'wall-street-empire', 'assets', 'phase2_hd', 'banque.png'))
    shutil.copy(eolienne, os.path.join(tmp, 'wall-street-empire', 'assets', 'phase2_hd', 'eolienne.png'))


def construire(tmp):
    env = dict(os.environ, WSE_OUT=os.path.join(tmp, 'city_v2.html'))
    subprocess.check_call([sys.executable, os.path.join(tmp, 'wall-street-empire', 'tools', 'build.py')], cwd=os.path.join(tmp, 'wall-street-empire'), env=env)
    return env['WSE_OUT']


def capturer(url, out, pre):
    env = dict(os.environ, WSE_URL='file://' + url)
    if 'NODE_PATH' not in env: env['NODE_PATH'] = subprocess.check_output(['npm', 'root', '-g'], text=True).strip()
    subprocess.check_call(['node', os.path.join(JEU, 'tools', 'capture_batiments_v2.js'), out, pre], env=env)


def police(n, gras=False):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if gras else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()


def planche(out):
    lignes = [('Banque (type bank, 1 x 1)', 'banque', 'normal', 'zoom normal'), ('Banque', 'banque', 'max', 'zoom maximal'), ('Éolienne (type wind, 1 x 1)', 'eolienne', 'normal', 'zoom normal'), ('Éolienne', 'eolienne', 'max', 'zoom maximal')]
    cw, ch = 940, 600; marge = 16; titre = 64; leg = 34
    W = 2 * cw + 3 * marge; H = titre + len(lignes) * (ch + leg + marge) + marge
    im = Image.new('RGB', (W, H), (21, 24, 40)); d = ImageDraw.Draw(im)
    d.text((marge, 16), 'AVANT (jeu actuel)', font=police(30, True), fill=(235, 235, 235)); d.text((2 * marge + cw, 16), 'APRÈS : banque néoclassique et éolienne tripale v2', font=police(30, True), fill=(255, 208, 120))
    y = titre
    for (nom, k, z, lz) in lignes:
        for ci, pre in enumerate(('avant', 'apres')):
            f = os.path.join(out, '%s_%s_%s.png' % (pre, k, z))
            if not os.path.exists(f): continue
            a = Image.open(f).convert('RGB'); x0 = (a.width - cw) // 2; y0 = max(0, (a.height - 100 - ch) // 2)
            im.paste(a.crop((x0, y0, x0 + cw, y0 + ch)), (marge + ci * (cw + marge), y + leg))
        d.text((marge, y + 4), '%s · %s · capture du jeu 1280 x 800' % (nom, lz), font=police(20), fill=(200, 204, 220))
        y += ch + leg + marge
    im.save(os.path.join(out, 'planche_avant_apres.png'), optimize=True)
    return os.path.join(out, 'planche_avant_apres.png')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--banque', required=True); ap.add_argument('--eolienne', required=True); ap.add_argument('--tmp', default='/tmp/ws_bat_v2')
    ap.add_argument('--sans-build', action='store_true'); ap.add_argument('--sans-avant', action='store_true'); ap.add_argument('--out', default=os.path.join(JEU, 'assets', '_apercus_jeu', 'batiments_v2'))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    if not a.sans_build:
        preparer(a.tmp, os.path.abspath(a.banque), os.path.abspath(a.eolienne)); construire(a.tmp)
    if not a.sans_avant: capturer(os.path.join(JEU, 'city.html'), a.out, 'avant')
    capturer(os.path.join(a.tmp, 'city_v2.html'), a.out, 'apres')
    print(planche(a.out))


if __name__ == '__main__':
    main()
