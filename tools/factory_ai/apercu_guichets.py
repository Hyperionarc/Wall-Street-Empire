#!/usr/bin/env python3
"""Aperçu des 4 intérieurs « guichets » v2 (port de plaisance, chantier naval, station-service, bornes de recharge) DANS LE JEU RÉEL, sur une COPIE de test hors dépôt.
    python3 tools/factory_ai/apercu_guichets.py <dossier_de_test> [avant,apres]
Sorties : <dossier>/city_avant.html (jeu inchangé) et <dossier>/city_apres.html (même jeu, mais l'onglet Intérieur de marina / shipyd / sfuel / scharge affiche l'image 3D *_int_v3.png).
Ne modifie ni wall-street-empire/city.html, ni game.template.html, ni build.py, ni dist/ : les deux petits correctifs (nom des images dans P2_NAMES/P2_FP du build, crochet drawOff + sceneReset du gabarit)
sont appliqués à la copie. Le rendu par défaut du jeu n'est PAS changé ; pour l'adopter, il faudrait reporter ces deux correctifs (voir CRO_BUILD / CRO_SCENE / CRO_DRAW ci-dessous) après l'audit indépendant."""
import os, shutil, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
IMGS = {'marina': 'port_plaisance_int_v3', 'shipyd': 'chantier_naval_int_v3', 'sfuel': 'station_service_int_v3', 'scharge': 'station_recharge_int_v3'}
LEG = {'marina': 'port de plaisance', 'shipyd': 'chantier naval', 'sfuel': 'station-service', 'scharge': 'bornes de recharge'}

CRO_BUILD = "P2_NAMES += %r; P2_FP.update({n: 8 for n in %r})   # intérieurs guichets v3 (aperçu de test)\n" % (list(IMGS.values()), list(IMGS.values()))
CRO_SCENE = ("  { const gi = scene.kind === 'off' && GUI_INT[c.t]; if (gi && vvOk(gi)) { const d = P2DIM[gi]; scene.hd = gi; scene.W = d[0]; scene.H = d[1]; } }   "
             "// intérieurs guichets v3 (aperçu de test) : coupe 3D fixe à la place du bureau de bureaux vides\n")
CRO_DRAW = ("  if (sc.hd) { const e = P2_IMG[sc.hd]; if (e && e.ok) g.drawImage(e.im, 0, 0, sc.W, sc.H); setCap(`${fmt(jobsOf(c) * fillOf(c))} employés · ${mj(c.pRev || 0)}/mois`); return; }\n")


def main(T, noms=('avant', 'apres')):
    os.makedirs(T, exist_ok=True)
    jeu = os.path.join(T, 'jeu')
    if os.path.exists(jeu): shutil.rmtree(jeu)
    os.makedirs(os.path.join(jeu, 'assets'))
    shutil.copytree(os.path.join(RACINE, 'wall-street-empire'), os.path.join(jeu, 'wall-street-empire'), ignore=shutil.ignore_patterns('docs', 'city.html', 'node_modules', 'dist', 'server'), symlinks=True)
    for sous in ('factory', 'guide_hd', 'factory_hd', 'phase2_hd', 'phase2_hd_cloud', 'factory_hd_cloud'):
        src = os.path.join(RACINE, 'assets', sous)
        if os.path.exists(src): os.symlink(src, os.path.join(jeu, 'assets', sous))
    os.makedirs(os.path.join(jeu, 'tools'), exist_ok=True); os.symlink(ICI, os.path.join(jeu, 'tools', 'factory_ai'))
    tp = os.path.join(jeu, 'wall-street-empire', 'game.template.html'); bp = os.path.join(jeu, 'wall-street-empire', 'tools', 'build.py')
    sv_t = open(tp, encoding='utf-8').read(); sv_b = open(bp, encoding='utf-8').read()
    for nom in noms:
        t, b = sv_t, sv_b
        if nom == 'apres':
            ancre = "P2_DEFRINGE = {}\n"; assert ancre in b; b = b.replace(ancre, CRO_BUILD + ancre, 1)
            a1 = "  scene.cid = c.t + c.x + '_' + c.y;"; assert a1 in t; t = t.replace(a1, CRO_SCENE + a1, 1)
            a2 = "function drawOff(sc, c, g) {\n"; assert a2 in t; t = t.replace(a2, a2 + CRO_DRAW, 1)
            a3 = "const ELEV_T = ["; assert a3 in t; t = t.replace(a3, "const GUI_INT = %r;\n" % IMGS + a3, 1)
        open(tp, 'w', encoding='utf-8').write(t); open(bp, 'w', encoding='utf-8').write(b)
        subprocess.run([sys.executable, bp], check=True, stdout=subprocess.DEVNULL)
        shutil.move(os.path.join(jeu, 'wall-street-empire', 'city.html'), os.path.join(T, 'city_%s.html' % nom)); print('->', os.path.join(T, 'city_%s.html' % nom))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get('TMPDIR', '/tmp'), 'apercu_guichets'), tuple(sys.argv[2].split(',')) if len(sys.argv) > 2 else ('avant', 'apres'))
