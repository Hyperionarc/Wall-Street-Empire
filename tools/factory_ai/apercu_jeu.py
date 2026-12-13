#!/usr/bin/env python3
"""Prévisualisation DANS LE JEU, hors dépôt (rien n'est modifié dans wall-street-empire/ ni dans assets/) : construit deux copies de test du jeu
(avant : sprites actuels ; après : sprites pilotes posés par-dessus fpig / usine_petite_f1 / eolienne) avec le build.py du jeu.
    python3 apercu_jeu.py <dossier_de_test>      -> <dossier>/city_avant.html, <dossier>/city_apres.html
Les sprites pilotes remplacent, dans la COPIE seulement, le sprite de même type (fpig <- fpig_6x6 de démo avec porcs, etc.)."""
import json, os, shutil, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
P2, MAC = os.path.join(RACINE, 'assets', 'phase2_hd'), os.path.join(RACINE, 'assets', 'factory_hd')
PIL = os.path.join(RACINE, 'assets', 'phase2_hd_cloud', 'pilote')
P2C = os.path.join(RACINE, 'assets', 'phase2_hd_cloud')
REMPLACE_AVANT = {'fpig': 'fpig_grande_echelle.png', 'usine_petite_f1': 'usine_petite_f1.png', 'eolienne': 'eolienne.png'}   # « avant » = sprites cloud actuels jugés mauvais (couche géologique, pente 0,6-0,8)
REMPLACE = {'fpig': 'fpig_6x6.png', 'usine_petite_f1': 'usine_petite_f1.png', 'eolienne': 'eolienne.png'}   # nom du jeu <- sprite pilote


def main(T):
    os.makedirs(T, exist_ok=True)
    jeu = os.path.join(T, 'jeu')
    shutil.rmtree(jeu, ignore_errors=True); os.makedirs(os.path.join(jeu, 'assets'))
    shutil.copytree(os.path.join(RACINE, 'wall-street-empire'), os.path.join(jeu, 'wall-street-empire'),
                    ignore=shutil.ignore_patterns('docs', 'city.html', 'node_modules', 'dist', 'server'), symlinks=True)
    # COPIE DE TEST SEULEMENT : build.py impose pour `fpig` le losange procédural de meta.json (PROC_META) ; un sprite pilote a son propre losange (mesuré) -> on l'écarte par variable d'environnement
    bp = os.path.join(jeu, 'wall-street-empire', 'tools', 'build.py'); b = open(bp, encoding='utf-8').read()
    ancre = "PROC_META = json.load(open(_pm)) if os.path.exists(_pm) else {}"
    assert ancre in b
    open(bp, 'w', encoding='utf-8').write(b.replace(ancre, ancre + "\n[PROC_META.pop(_k, None) for _k in os.environ.get('WSE_TEST_NOPROC', '').split(',') if _k]"))
    p2v = os.path.join(T, 'p2_avant'); shutil.rmtree(p2v, ignore_errors=True)
    shutil.copytree(P2, p2v, ignore=shutil.ignore_patterns('_apercus', '*.jpg'))
    av = json.load(open(os.path.join(p2v, 'ancres.json')))
    for nom, f in REMPLACE_AVANT.items():
        shutil.copy(os.path.join(P2C, f), os.path.join(p2v, nom + '.png')); ac = json.load(open(os.path.join(P2C, 'ancres.json'))).get(f, {}); av[nom + '.png'] = {k: ac[k] for k in ('largeur', 'hauteur', 'ancre_x', 'ancre_y') if k in ac}
    json.dump(av, open(os.path.join(p2v, 'ancres.json'), 'w'))
    p2a = os.path.join(T, 'p2_apres'); shutil.rmtree(p2a, ignore_errors=True)
    shutil.copytree(P2, p2a, ignore=shutil.ignore_patterns('_apercus', '*.jpg'))
    anc = json.load(open(os.path.join(p2a, 'ancres.json'))); ancp = json.load(open(os.path.join(PIL, 'ancres.json'))) if os.path.exists(os.path.join(PIL, 'ancres.json')) else {}
    for nom, f in REMPLACE.items():
        if not os.path.exists(os.path.join(PIL, f)): print('absent :', f); continue
        shutil.copy(os.path.join(PIL, f), os.path.join(p2a, nom + '.png'))
        anc[nom + '.png'] = {k: ancp[f][k] for k in ('largeur', 'hauteur', 'ancre_x', 'ancre_y') if k in ancp[f]}
    json.dump(anc, open(os.path.join(p2a, 'ancres.json'), 'w'))
    for sous, cible in (('assets/factory', os.path.join(RACINE, 'assets', 'factory')), ('assets/guide_hd', os.path.join(RACINE, 'assets', 'guide_hd')),
                        ('assets/factory_hd', MAC), ('tools/factory_ai', ICI)):
        dst = os.path.join(jeu, sous); os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.lexists(dst): os.symlink(cible, dst)
    for nom, p2 in (('avant', p2v), ('apres', p2a)):
        d = os.path.join(jeu, 'assets', 'phase2_hd')
        if os.path.lexists(d): os.remove(d)
        os.symlink(p2, d)
        subprocess.run([sys.executable, os.path.join(jeu, 'wall-street-empire', 'tools', 'build.py')], env=dict(os.environ, WSE_HD_DIR=MAC, WSE_TEST_NOPROC='fpig' if nom == 'apres' else ''), check=True, stdout=subprocess.DEVNULL)
        shutil.move(os.path.join(jeu, 'wall-street-empire', 'city.html'), os.path.join(T, f'city_{nom}.html')); print('->', os.path.join(T, f'city_{nom}.html'))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/008671911035/scratchpad/apercu_jeu')
