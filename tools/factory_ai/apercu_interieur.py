#!/usr/bin/env python3
"""Prévisualisation de cohérence intérieur/extérieur SANS toucher au jeu : construit deux copies de test (hors dépôt) du jeu à partir du gabarit et de build.py.
    python3 apercu_interieur.py <dossier_de_test>
- avant : extérieurs cloud (phase2_hd_cloud + bat_* de factory_hd_cloud, validés) + intérieur du Mac (assets/factory_hd)
- apres : mêmes extérieurs + sprites d'intérieur cloud (assets/factory_hd_cloud, même nom, même contrat png + ombres/ + ancres.json)
Sorties : <dossier>/city_avant.html, <dossier>/city_apres.html. Ne modifie ni wall-street-empire/city.html, ni game.template.html, ni dist/."""
import json, os, shutil, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
MAC, CLOUD = (os.path.join(RACINE, 'assets', d) for d in ('factory_hd', 'factory_hd_cloud'))
P2, P2C = (os.path.join(RACINE, 'assets', d) for d in ('phase2_hd', 'phase2_hd_cloud'))


def copie_png(src, dst, ancres_dst, garde=lambda n: True):
    ac = json.load(open(os.path.join(src, 'ancres.json')))
    n = 0
    for f in sorted(os.listdir(src)):
        if f.endswith('.png') and f in ac and garde(f[:-4]):
            shutil.copy(os.path.join(src, f), dst)
            so, do = os.path.join(src, 'ombres', f), os.path.join(dst, 'ombres', f)
            if os.path.exists(so):
                os.makedirs(os.path.dirname(do), exist_ok=True)
                shutil.copy(so, do)
            elif os.path.exists(do):
                os.remove(do)
            ancres_dst[f] = ac[f]
            n += 1
    return n


def fusion(base, nom, garde, T, est_phase2=False):
    """base (Mac) copié puis recouvert par les sprites cloud retenus -> dossier T/nom"""
    d = os.path.join(T, nom)
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(base, d, ignore=shutil.ignore_patterns('_apercus', '*.jpg') if est_phase2 else shutil.ignore_patterns('_apercus'))
    anc = json.load(open(os.path.join(base, 'ancres.json')))
    n = copie_png(P2C if est_phase2 else CLOUD, d, anc, garde)
    json.dump(anc, open(os.path.join(d, 'ancres.json'), 'w'))
    return d, n


def main(T):
    os.makedirs(T, exist_ok=True)
    jeu = os.path.join(T, 'jeu')
    if os.path.exists(jeu):
        shutil.rmtree(jeu)
    os.makedirs(os.path.join(jeu, 'assets'))
    shutil.copytree(os.path.join(RACINE, 'wall-street-empire'), os.path.join(jeu, 'wall-street-empire'),
                    ignore=shutil.ignore_patterns('docs', 'city.html', 'node_modules', 'dist', 'server'), symlinks=True)
    p2, n2 = fusion(P2, 'p2_fusion', lambda n: True, T, True)
    av, na = fusion(MAC, 'hd_avant', lambda n: n.startswith('bat_'), T)
    ap, nb = fusion(MAC, 'hd_apres', lambda n: True, T)
    print(f'extérieurs cloud : {n2} (phase2) ; intérieur après : {nb} sprites cloud posés ; avant : {na} bat_*')
    for sous, cible in (('assets/factory', os.path.join(RACINE, 'assets', 'factory')), ('assets/guide_hd', os.path.join(RACINE, 'assets', 'guide_hd')),
                        ('assets/factory_hd', MAC), ('assets/phase2_hd', p2), ('tools/factory_ai', ICI)):
        dst = os.path.join(jeu, sous)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.lexists(dst):
            os.symlink(cible, dst)
    for nom, hd in (('avant', av), ('apres', ap)):
        subprocess.run([sys.executable, os.path.join(jeu, 'wall-street-empire', 'tools', 'build.py')], env=dict(os.environ, WSE_HD_DIR=hd), check=True, stdout=subprocess.DEVNULL)
        shutil.move(os.path.join(jeu, 'wall-street-empire', 'city.html'), os.path.join(T, f'city_{nom}.html'))
        print('->', os.path.join(T, f'city_{nom}.html'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('TMPDIR', '/tmp'), 'apercu_interieur'))
