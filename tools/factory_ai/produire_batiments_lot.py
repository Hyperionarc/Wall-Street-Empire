#!/usr/bin/env python3
"""Produit un LOT de sprites de bâtiments AAA (un processus Blender par sprite) : le même script tourne dans le conteneur (module bpy) ou sur le Mac de Rémy (Blender.app) ; seuls les PNG reviennent.

  Conteneur (CPU) :   python3 tools/factory_ai/produire_batiments_lot.py --ppc 396 --samples 64 --sortie /dev/shm/bat/lot
  Mac (Metal, HD) :   python3 tools/factory_ai/produire_batiments_lot.py --blender "/Applications/Blender.app/Contents/MacOS/Blender" --ppc 792 --samples 256 --sortie ~/Documents/u2-rendus/batiments
                      (--ppc 792 = sprites à DEUX fois la résolution ; le jeu cale le losange de la dalle sur la case : aucune retouche de code, les ancres sont relues dans l'image)
  Reprise :           les sprites déjà présents sont sautés (--force pour tout refaire) ; --ids a,b,c pour un sous-lot ; --liste pour voir le catalogue ; temps.txt cumule les durées.
Une fois les PNG rapatriés : les copier dans wall-street-empire/assets/batiments_aaa/ (aaa_<id>.png) puis python3 wall-street-empire/tools/batiments_aaa_donnees.py (WebP + ancres).
"""
import argparse, os, subprocess, sys, time

ICI = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.join(ICI, 'blender_bat_gen.py')
ORDRE = ['mai_', 'rap4', 'rap5', 'bou', 'mdv', 'rap3', 'res', 'bur', 'hau', 'tw', 'spc_', 'eq_', 'hab_']


def ids_catalogue():
    sys.path.insert(0, ICI)
    sortie = subprocess.run([sys.executable, GEN, '--liste'], capture_output=True, text=True).stdout
    ids = [l.split()[0] for l in sortie.splitlines() if l.strip() and not l.startswith(('Blender', 'Read', 'Warning'))]
    return sorted(ids, key=lambda i: next((k for k, o in enumerate(ORDRE) if i.startswith(o)), 99))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ppc', type=int, default=396); ap.add_argument('--samples', type=int, default=64); ap.add_argument('--sortie', required=True); ap.add_argument('--ids', default='')
    ap.add_argument('--blender', default=''); ap.add_argument('--force', action='store_true'); ap.add_argument('--liste', action='store_true'); ap.add_argument('--nice', type=int, default=10)
    a = ap.parse_args()
    ids = a.ids.split(',') if a.ids else ids_catalogue()
    if a.liste: print('\n'.join(ids)); return
    os.makedirs(a.sortie, exist_ok=True); env = dict(os.environ)
    if 'TMPDIR' not in env and os.path.isdir('/dev/shm'): env['TMPDIR'] = '/dev/shm'
    for i in ids:
        out = os.path.join(a.sortie, 'aaa_%s.png' % i)
        if os.path.exists(out) and not a.force: continue
        args = ['--id', i, '--ppc', str(a.ppc), '--samples', str(a.samples), '--out', out]
        cmd = ([a.blender, '-b', '-P', GEN, '--'] + args) if a.blender else ([sys.executable, GEN] + args)
        if a.nice and os.name == 'posix' and not a.blender: cmd = ['nice', '-n', str(a.nice)] + cmd
        t0 = time.time(); r = subprocess.run(cmd, env=env, capture_output=True, text=True); dt = time.time() - t0
        ok = os.path.exists(out) and r.returncode == 0
        open(os.path.join(a.sortie, 'temps.txt'), 'a').write('%s %s %.0f s\n' % (i, 'ok' if ok else 'ECHEC', dt))
        if not ok: open(os.path.join(a.sortie, 'erreur_%s.log' % i), 'w').write((r.stdout or '')[-3000:] + (r.stderr or '')[-3000:])
        print(i, 'ok' if ok else 'ECHEC', '%.0f s' % dt, flush=True)


if __name__ == '__main__':
    main()
