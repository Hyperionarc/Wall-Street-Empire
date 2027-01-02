#!/usr/bin/env python3
"""Prépare la version « page publiée » du jeu : city.html + images des dossiers servis (mêmes que le Dockerfile) regroupées en quelques paquets JSON.
    python3 tools/publier_page.py <city.html> <dossier de sortie> [--site]
--site : pour un hébergement web (Hostinger…) : ajoute salle.php, la salle de jeu à plusieurs, et y branche le jeu.
Sortie : index.html (le code), p-<dossier>-<n>.json ({chemin: base64}, 0,7 Mo environ chacun, chargés à la demande). Les gros lots d'images collés dans city.html (P2HD, CITYHD) sortent aussi
en paquets : la page s'ouvre sans attendre les images. L'interception d'Image.src lit les paquets ; un chemin inconnu suit le cours normal (repli du jeu)."""
import re, base64, glob, json, os, sys
ICI = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DOS = ['terrain_aaa_v2', 'terrain_aaa', 'batiments_aaa', 'batiments_flux', 'chantier_naval_v2', 'mall_v3', 'interieurs_aaa']
MIME = {'webp': 'image/webp', 'png': 'image/png', 'jpg': 'image/jpeg'}
src, out = sys.argv[1], sys.argv[2]; SITE = '--site' in sys.argv[3:]
os.makedirs(out, exist_ok=True)
index = {}; noms = []; PAQUET = 700_000
h = open(src, encoding='utf-8').read(); lots = []
for nom in ('P2HD', 'CITYHD', 'FAC_DATA', 'PRODHD'):                       # images collées dans le code : remplacées par un chemin servi par les paquets
    i = h.index(nom + ' = {') + len(nom + ' = '); d, n = json.JSONDecoder().raw_decode(h[i:]); ch = {}; lot = {}
    for k, u in d.items():
        if not u.startswith('data:image/') or ';base64,' not in u: ch[k] = u; continue
        t, c = u.split(';base64,', 1); ext = {'webp': 'webp', 'png': 'png', 'jpeg': 'jpg'}[t.split('/')[1]]; ch[k] = f'i/{nom.lower()}/{k}.{ext}'; lot[ch[k]] = c
    h = h[:i] + json.dumps(ch) + h[i + n:]; lots.append((nom.lower(), lot))
m = re.search(r"ATLAS\.src = 'data:image/png;base64,([A-Za-z0-9+/=]+)'", h); lots.append(('atlas', {'i/atlas.png': m[1]})); h = h[:m.start()] + "ATLAS.src = 'i/atlas.png'" + h[m.end():]
for d in DOS:
    lots.append((d.replace('_', ''), {os.path.relpath(f, ICI): base64.b64encode(open(f, 'rb').read()).decode() for f in sorted(glob.glob(os.path.join(ICI, 'assets', d, '*'))) if f.rsplit('.', 1)[-1] in MIME}))
for f in glob.glob(os.path.join(out, 'p*.json')): os.remove(f)      # nos anciens paquets
# images demandées pendant les premières secondes (mesuré, tools/images_depart.json) : dans leurs propres paquets, pour ne pas télécharger leurs voisines inutiles
DEP = set(json.load(open(os.path.join(ICI, 'tools', 'images_depart.json')))); dep = {}
for _, lot in lots: dep.update({k: lot.pop(k) for k in list(lot) if k in DEP})
lots.insert(0, ('depart', dep))
for d, lot in lots:
    p, t, n = {}, 0, 0
    def ecrire():
        global p, t, n
        if not p: return
        f = f'p-{d}-{n}.json'; json.dump(p, open(os.path.join(out, f), 'w'), indent=0); [index.__setitem__(k, len(noms)) for k in p]; noms.append(f); p, t, n = {}, 0, n + 1
    for k, c in sorted(lot.items()):
        if t and t + len(c) > PAQUET: ecrire()
        p[k] = c; t += len(c)
    ecrire()
SHIM = '''<meta name="claude:search" content="Wall Street Empire, jeu de gestion et de construction de ville en vue isométrique, dans l'esprit d'un tycoon économique : usines, fermes, commerces, bourse et concurrents gérés par l'ordinateur.">
<script>
/* Page publiée : les images « assets/… » viennent de paquets JSON chargés une fois chacun (tools/publier_page.py). */
{
  const IDX = __IDX__, NOMS = __NOMS__, MIME = { webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg' }, charge = [], url = {};
  const paquet = i => charge[i] || (charge[i] = fetch(NOMS[i]).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).catch(e => { delete charge[i]; throw e; }));
  NOMS.forEach((n, i) => { if (n.startsWith('p-depart-')) paquet(i).catch(() => {}); });   // images des premières secondes : demandées tout de suite, pendant que le code se lit
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', { configurable: true, enumerable: true, get() { return d.get.call(this); }, set(v) {
    const k = String(v); this._voulu = k;
    if (!(k in IDX)) { d.set.call(this, v); return; }
    if (url[k]) { d.set.call(this, url[k]); return; }
    paquet(IDX[k]).then(p => {
      if (!url[k]) { const b = atob(p[k]), u = new Uint8Array(b.length); for (let j = 0; j < b.length; j++) u[j] = b.charCodeAt(j); url[k] = URL.createObjectURL(new Blob([u], { type: MIME[k.split('.').pop()] })); p[k] = null; }
      if (this._voulu === k) d.set.call(this, url[k]);
    }).catch(() => { if (this._voulu === k) this.dispatchEvent(new Event('error')); });
  } });
}
</script>
'''.replace('__IDX__', json.dumps(index, separators=(',', ':'))).replace('__NOMS__', json.dumps(noms))
t = '<title>Wall Street Empire</title>\n'
assert h.count(t) == 1
if SITE:
    import shutil; shutil.copy(os.path.join(ICI, 'server', 'salle.php'), os.path.join(out, 'salle.php')); SHIM += "<script>window.WSE_SALLE = 'salle.php';</script>\n"
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h.replace(t, t + SHIM))
T = [os.path.getsize(os.path.join(out, f)) for f in noms]
print('index.html', round(os.path.getsize(os.path.join(out, 'index.html')) / 1e6, 1), 'Mo ;', len(noms), 'paquets', round(sum(T) / 1e6, 1), 'Mo, le plus gros', round(max(T) / 1e6, 2), 'Mo')
