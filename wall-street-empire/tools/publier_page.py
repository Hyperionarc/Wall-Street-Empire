#!/usr/bin/env python3
"""Prépare la version « page publiée » du jeu : city.html + images des dossiers servis (mêmes que le Dockerfile) regroupées en quelques paquets JSON.
    python3 tools/publier_page.py <city.html> <dossier de sortie>
Sortie : index.html, paquet-<n>.json ({chemin: base64}). L'interception d'Image.src lit les paquets ; un chemin inconnu suit le cours normal (repli du jeu)."""
import base64, glob, json, os, sys
ICI = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DOS = ['terrain_aaa_v2', 'terrain_aaa', 'batiments_aaa', 'batiments_flux', 'chantier_naval_v2', 'mall_v3', 'interieurs_aaa']
MIME = {'webp': 'image/webp', 'png': 'image/png', 'jpg': 'image/jpeg'}
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
index = {}; noms = []
for i, d in enumerate(DOS):
    p = {}
    for f in sorted(glob.glob(os.path.join(ICI, 'assets', d, '*'))):
        if f.rsplit('.', 1)[-1] in MIME:
            k = os.path.relpath(f, ICI); p[k] = base64.b64encode(open(f, 'rb').read()).decode(); index[k] = i
    n = f'paquet-{i}.json'; json.dump(p, open(os.path.join(out, n), 'w'), indent=0); noms.append(n)
SHIM = '''<meta name="claude:search" content="Wall Street Empire, jeu de gestion et de construction de ville en vue isométrique, dans l'esprit d'un tycoon économique : usines, fermes, commerces, bourse et concurrents gérés par l'ordinateur.">
<script>
/* Page publiée : les images « assets/… » viennent de paquets JSON chargés une fois chacun (tools/publier_page.py). */
{
  const IDX = __IDX__, NOMS = __NOMS__, MIME = { webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg' }, charge = [], url = {};
  const paquet = i => charge[i] || (charge[i] = fetch(NOMS[i]).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }));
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
h = open(src, encoding='utf-8').read(); t = '<title>Wall Street Empire</title>\n'
assert h.count(t) == 1
open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(h.replace(t, t + SHIM))
for f in sorted(os.listdir(out)): print(f, round(os.path.getsize(os.path.join(out, f)) / 1e6, 1), 'Mo')
