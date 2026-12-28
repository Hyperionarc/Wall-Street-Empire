"""Pilote de rendu des tuiles du terrain AAA (?terrain=aaa). Deux façons de le lancer, même résultat :
    Blender --background --python rendre.py -- [options]        (Mac : Blender embarque numpy et bpy)
    python3 rendre.py [options]                                  (module bpy : pip install bpy numpy)
Options : --sortie png  --ppc 1584  --samples 256  --gpu  --lot k/n  --filtre ta_herbe  --ids a,b  --max 10  --force  --liste
Reprise : une tuile déjà présente est sautée ; chaque PNG est écrit sous un nom provisoire puis renommé. Code de sortie : 0 = tout rendu, 3 = il en reste, 4 = rien n'aboutit.
Journaux dans le dossier de sortie : temps.txt (durées), erreurs.txt. Aucune dépendance hors numpy et bpy ; seuls les PNG (ta_<famille>_<n>.png) sont à rapatrier."""
import json, os, sys, time, traceback

ICI = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(ICI, 'src'), ICI):
    if os.path.exists(os.path.join(d, 'catalogue.py')): sys.path.insert(0, d); break


def args():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--sortie', default=os.path.join(ICI, 'png')); ap.add_argument('--manifeste', default='')
    ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=0); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--lot', default='1/1')
    ap.add_argument('--filtre', default=''); ap.add_argument('--ids', default=''); ap.add_argument('--max', type=int, default=0); ap.add_argument('--force', action='store_true'); ap.add_argument('--liste', action='store_true')
    ap.add_argument('--gain', type=float, default=1.10); ap.add_argument('--threads', type=int, default=4)
    return ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])


def main():
    a = args(); import catalogue
    man = json.load(open(a.manifeste or os.path.join(ICI, 'manifeste.json'), encoding='utf-8')) if os.path.exists(a.manifeste or os.path.join(ICI, 'manifeste.json')) else {'ppc': 1584, 'samples': 256}
    ppc = a.ppc or man['ppc']; spl = a.samples or man['samples']; k, n = [int(x) for x in a.lot.split('/')]
    ent = [e for i, e in enumerate(catalogue.liste()) if i % n == k - 1 and (not a.filtre or a.filtre in e[0]) and (not a.ids or e[0] in a.ids.split(','))]
    os.makedirs(a.sortie, exist_ok=True)
    fait = lambda e: os.path.exists(os.path.join(a.sortie, e[0] + '.png'))
    reste = [e for e in ent if a.force or not fait(e)]
    if a.liste: print(len(ent), 'tuiles,', len(reste), 'a faire'); return 0
    import rendu
    rendu.init(samples=spl, ppc=ppc, threads=a.threads, gpu=a.gpu); t00 = time.time(); fa = 0
    for e in reste:
        if a.max and fa >= a.max: break
        out = os.path.join(a.sortie, e[0] + '.png'); tmp = out[:-4] + '.encours.png'; t0 = time.time(); fa += 1
        try:
            rendu.rendre(e[3](), tmp, gain=a.gain); os.replace(tmp, out); ok = 'ok'
        except Exception:
            ok = 'ECHEC'; open(os.path.join(a.sortie, 'erreurs.txt'), 'a').write('%s\n%s\n' % (e[0], traceback.format_exc()[-1500:]))
            if os.path.exists(tmp): os.remove(tmp)
        open(os.path.join(a.sortie, 'temps.txt'), 'a').write('%s %s %.1f s (ppc %d, %d echantillons, %s)\n' % (e[0], ok, time.time() - t0, ppc, spl, 'GPU' if a.gpu else 'CPU'))
        print(e[0], ok, '%.1f s' % (time.time() - t0), '(total %.0f s)' % (time.time() - t00), flush=True)
    restants = [e for e in ent if not fait(e)]
    if restants and fa and not any(fait(e) for e in reste[:fa]): return 4
    return 3 if restants else 0


if __name__ == '__main__':
    rc = main(); sys.stdout.flush(); os._exit(rc)
