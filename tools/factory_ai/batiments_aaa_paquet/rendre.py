"""Rendu d'un lot de sprites de bâtiments à partir de manifeste.json. Se lance AVEC Blender (son Python embarque numpy ; aucun autre module requis) :

    Blender --background --python rendre.py -- --manifeste manifeste.json --sortie png [--gpu] [--ppc 792 --samples 256] [--lot habitat] [--ids a,b] [--max 12] [--force]

Reprise : un sprite déjà dans le dossier de sortie est sauté ; chaque PNG est écrit sous un nom provisoire puis renommé (une coupure ne laisse jamais de fichier à moitié rendu).
Code de sortie : 0 = tout est rendu, 3 = il en reste (relancer ; lancer.sh le fait seul), 4 = plus rien n'aboutit (voir erreurs.txt). Journaux : temps.txt (durées), erreurs.txt (échecs avec l'erreur).
Sans option --ppc/--samples, ce sont les valeurs du manifeste (ppc 396 = 1x ; 792 = deux fois la résolution : le jeu cale le losange de la dalle sur la case, aucun code à changer)."""
import json, os, sys, time, traceback

ICI = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(ICI, 'src'), os.path.dirname(ICI)):   # sources embarquées (src/), sinon celles du dépôt (tools/factory_ai)
    if os.path.exists(os.path.join(d, 'blender_bat_gen.py')): sys.path.insert(0, d); break


def args():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--manifeste', default=os.path.join(ICI, 'manifeste.json')); ap.add_argument('--sortie', default=os.path.join(ICI, 'png'))
    ap.add_argument('--ppc', type=int, default=0); ap.add_argument('--samples', type=int, default=0); ap.add_argument('--gpu', action='store_true'); ap.add_argument('--lot', default=''); ap.add_argument('--ids', default='')
    ap.add_argument('--max', type=int, default=0); ap.add_argument('--force', action='store_true'); ap.add_argument('--liste', action='store_true')
    return ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])


def main():
    a = args(); m = json.load(open(a.manifeste, encoding='utf-8')); ent = m['rendus']
    if a.lot: ent = [e for e in ent if e['lot'] in a.lot.split(',')]
    if a.ids: ent = [e for e in ent if e['id'] in a.ids.split(',')]
    os.makedirs(a.sortie, exist_ok=True)
    fait = lambda e: os.path.exists(os.path.join(a.sortie, e['sortie']))
    reste = [e for e in ent if a.force or not fait(e)]
    if a.liste:
        print(len(ent), 'rendus,', len(reste), 'a faire'); return 0
    import blender_bat_gen as G
    G.GPU = a.gpu; n = 0
    for e in reste:
        if a.max and n >= a.max: break
        ppc = a.ppc or e['ppc']; spl = a.samples or e['samples']; out = os.path.join(a.sortie, e['sortie']); tmp = out[:-4] + '.encours.png'; t0 = time.time(); n += 1
        try:
            top, res = G.rendre_un(e['id'], ppc, spl, tmp)
            os.replace(tmp, out); ok = 'ok %dx%d, %.1f m' % (res[0], res[1], top)
        except Exception:
            ok = 'ECHEC'; open(os.path.join(a.sortie, 'erreurs.txt'), 'a').write('%s\n%s\n' % (e['id'], traceback.format_exc()[-1500:]))
            if os.path.exists(tmp): os.remove(tmp)
        open(os.path.join(a.sortie, 'temps.txt'), 'a').write('%s %s %.0f s (ppc %d, %d echantillons)\n' % (e['id'], ok, time.time() - t0, ppc, spl)); print(e['id'], ok, '%.0f s' % (time.time() - t0), flush=True)
    restants = [e for e in ent if not fait(e)]
    if restants and not any(fait(e) for e in reste[:n]) and n: return 4   # rien n'a abouti dans cette tranche : inutile de boucler
    return 3 if restants else 0


if __name__ == '__main__':
    rc = main()
    sys.stdout.flush(); os._exit(rc)   # code de sortie fiable sous Blender (--python ne le propage pas autrement)
