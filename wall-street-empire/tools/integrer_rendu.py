#!/usr/bin/env python3
"""Intégration incrémentale des sprites FLUX dans le rendu par défaut du jeu (?rendu=aaa). Idempotent, rapide (les images déjà converties et inchangées sont sautées : empreinte SHA-1).

    python3 wall-street-empire/tools/integrer_rendu.py              # relit l'état FLUX, reconvertit ce qui a changé, réécrit index.json + mapping.json + docs/RENDU_MAPPING.md
    python3 wall-street-empire/tools/integrer_rendu.py --verifier   # n'écrit rien : dit ce qui changerait (code retour 1 s'il y a du travail à faire)
    python3 wall-street-empire/tools/integrer_rendu.py --build      # puis reconstruit city.html (3 à 10 min ; nice, TMPDIR=/dev/shm si présent)
    options : --audits-anterieurs-acceptes (lève la règle « image non modifiée depuis l'audit »), --travail DOSSIER (défaut tools/factory_ai/flux_tout/travail ; ou FLUX_TOUT_TRAVAIL), --hd (convertit final_hd au lieu de final), --seuil 6.5

Ce que fait l'intégration, dans l'ordre :
 1. ÉTAT : travail/etat.json (écrit par le lot FLUX) : seuls les ids `aaa_*` au statut `ok` (QC de forme et d'alpha passés) sont considérés. Rien n'est jamais lu dans a_faire / a_revoir.
 2. CONVERSION : travail/final/<id>.png (taille du jeu) -> assets/batiments_flux/aaa_<id>.webp (qualité 92, alpha sans perte), ancres (emprise, losange de la dalle) relues dans l'image,
    comme batiments_aaa_donnees.py pour les sprites Blender. Nouveaux noms, dans un dossier à part : assets/batiments_aaa/ (Blender) et tout asset verrouillé ne sont JAMAIS touchés.
 3. HARMONISATION : luminance et saturation moyennes ramenées à la lisière de la bande de cohérence du sprite Blender voisin (--brut pour la désactiver). La matière et la forme ne sont pas touchées.
    COHÉRENCE : le sprite FLUX remplace le sprite Blender de même id (mêmes emprise, étages, emplacements). Mesures contre ce sprite Blender : écart de luminance moyenne, de saturation moyenne
    et recouvrement de silhouette. Au-delà des seuils (|dL| > 12 %, |dS| > 30 %, IoU < 0,85) le sprite reste candidat (jamais actif par défaut) : un voisin à la teinte différente est un patchwork.
 4. DÉCISION PAR DÉFAUT (index.json -> champ `defaut`) : statut ok ET refusé par personne ET audit indépendant dans tools/flux_audits.json avec note >= seuil, verdict GARDER, image non modifiée depuis l'audit (date) ET cohérence mesurée.
    Les autres sont des CANDIDATS : convertis, visibles avec ?flux=tout, jamais actifs par défaut. Pour promouvoir un candidat : le faire auditer, noter l'audit dans flux_audits.json, relancer ce script.
 5. MAPPING : mapping.json (lisible) donne, pour chaque emplacement du jeu (variante d'habitat, famille de quartier, type d'équipement, tour de la ville), le sprite Blender, le sprite FLUX éventuel,
    son statut, son audit et s'il est actif par défaut ; docs/RENDU_MAPPING.md en est la version à lire. Les emplacements sont relus dans game.template.html (BAT_AAA_SLOTS, _EXTRA, _P2, _CITY).
 6. index.json : {id: {a, dim, x, defaut}} que build.py injecte dans le jeu (__BATFLUX_JSON__). Il faut relancer build.py (ou --build) pour que city.html le contienne ; les images, elles, sont lues à l'exécution.
"""
import argparse, hashlib, json, os, re, subprocess, sys, time

ICI = os.path.dirname(os.path.abspath(__file__)); WSE = os.path.dirname(ICI); REPO = os.path.dirname(WSE)
sys.path.insert(0, ICI)
from PIL import Image
import batiments_aaa_donnees as BD

DST = os.path.join(WSE, 'assets', 'batiments_flux'); BLENDER = os.path.join(WSE, 'assets', 'batiments_aaa')
TEMPLATE = os.path.join(WSE, 'game.template.html'); AUDITS = os.path.join(ICI, 'flux_audits.json')
DOC = os.path.join(WSE, 'docs', 'RENDU_MAPPING.md')
SEUILS = dict(dL=12.0, dS=30.0, iou=0.85)   # cohérence avec le sprite Blender voisin (en %, IoU en fraction)
FAMILLES_DEFAUT = ('habitat', 'commerces_coin', 'bureaux', 'tours')   # familles dont le rendu AAA est actif par défaut (voir docs/RENDU_DEFAUT.md)


def sha1(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f: h.update(f.read())
    return h.hexdigest()


def js_obj(src, nom):
    """Extrait `const NOM = { ... };` du gabarit JS et le convertit en Python (littéraux simples : clés nues, apostrophes, commentaires //)."""
    m = re.search(r'const %s = (\{.*?\n?\});' % nom, src, re.S)
    if not m: raise SystemExit('introuvable dans le gabarit : ' + nom)
    t = re.sub(r'//[^\n]*', '', m.group(1)); t = t.replace("'", '"')
    t = re.sub(r'([{,\s])([A-Za-z_][A-Za-z0-9_]*)\s*:', r'\1"\2":', t); t = re.sub(r',\s*([}\]])', r'\1', t)
    return json.loads(t)


def famille_de(i):
    """Famille de quartier d'un id de sprite (pour les décisions de cohérence) : préfixe de l'id."""
    n = i[4:] if i.startswith('aaa_') else i
    if re.match(r'(tw|tour)', n): return 'tours'
    if re.match(r'bur', n) or n.startswith('eq_siege') or n.startswith('eq_banque'): return 'bureaux'
    if re.match(r'(bou|rap4_co)', n): return 'commerces_coin'
    if re.match(r'(eq_super|eq_hyper|eq_marche|eq_agence|eq_mall)', n): return 'commerces_equip'
    if n.startswith('eq_'): return 'equipements'
    if n.startswith('spc_'): return 'speciaux'
    return 'habitat'


def stats(im):
    """Luminance moyenne, saturation moyenne (pixels opaques) et masque d'alpha réduit."""
    im = im.convert('RGBA'); w = 128; h = max(1, round(im.height * w / im.width)); r = im.resize((w, h), Image.LANCZOS)
    px = r.get_flattened_data() if hasattr(r, 'get_flattened_data') else r.getdata(); n = 0; L = 0.0; S = 0.0; m = []
    for (R, G, B, A) in px:
        if A > 128:
            n += 1; mx = max(R, G, B); mn = min(R, G, B); L += 0.299 * R + 0.587 * G + 0.114 * B; S += (mx - mn) / mx if mx else 0; m.append(1)
        else: m.append(0)
    return (L / max(1, n), 100.0 * S / max(1, n), m, (w, h))


def coherence(flux_png, blender_webp):
    if not os.path.exists(blender_webp): return None
    a = Image.open(flux_png).convert('RGBA'); b = Image.open(blender_webp).convert('RGBA')
    La, Sa, ma, sa = stats(a); Lb, Sb, mb, sb = stats(b)
    # silhouette : on recale les deux sur la même grille 128 px de large, ancrées en bas-centre (même emprise au sol)
    ha, hb = sa[1], sb[1]; H = max(ha, hb); inter = uni = 0
    for y in range(H):
        for x in range(128):
            ya, yb = y - (H - ha), y - (H - hb); va = ma[ya * 128 + x] if 0 <= ya < ha else 0; vb = mb[yb * 128 + x] if 0 <= yb < hb else 0
            inter += va & vb; uni += va | vb
    return {'dL_pct': round(100.0 * (La - Lb) / max(1.0, Lb), 1), 'dS_pct': round(100.0 * (Sa - Sb) / max(0.1, Sb), 1), 'iou': round(inter / max(1, uni), 3), 'L_flux': round(La, 1), 'L_blender': round(Lb, 1), 'S_flux': round(Sa, 1), 'S_blender': round(Sb, 1)}


def harmoniser(im, blender_webp, marge_L=0.10, marge_S=0.25):
    """Ramène la luminance et la saturation MOYENNES du sprite FLUX à la lisière de la bande de cohérence du sprite Blender voisin (|dL| <= marge_L, |dS| <= marge_S) : gain linéaire sur le RVB,
    puis mélange chroma/luma. Ne touche ni l'alpha, ni la forme, ni la matière (les contrastes locaux sont conservés). Renvoie (image, {gain_L, gain_S}) ; sans voisin Blender : inchangé."""
    import numpy as np
    if not os.path.exists(blender_webp): return im, None
    L0, S0, _, _ = stats(im); Lb, Sb, _, _ = stats(Image.open(blender_webp)); gL = gS = 1.0
    a = np.asarray(im.convert('RGBA'), dtype=np.float32); rgb = a[..., :3]
    if L0 < Lb * (1 - marge_L): gL = min(1.6, Lb * (1 - marge_L) / L0)
    elif L0 > Lb * (1 + marge_L): gL = max(0.6, Lb * (1 + marge_L) / L0)
    rgb = np.clip(rgb * gL, 0, 255)
    im2 = Image.fromarray(np.dstack([rgb, a[..., 3:]]).astype(np.uint8), 'RGBA'); L1, S1, _, _ = stats(im2)
    if S1 < Sb * (1 - marge_S): gS = min(1.8, Sb * (1 - marge_S) / max(S1, 0.1))
    elif S1 > Sb * (1 + marge_S): gS = max(0.5, Sb * (1 + marge_S) / S1)
    if gS != 1.0:
        luma = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])[..., None]; rgb = np.clip(luma + (rgb - luma) * gS, 0, 255)
    if gL == 1.0 and gS == 1.0: return im, {'gain_L': 1.0, 'gain_S': 1.0}
    return Image.fromarray(np.dstack([rgb, a[..., 3:]]).astype(np.uint8), 'RGBA'), {'gain_L': round(gL, 3), 'gain_S': round(gS, 3)}


def coherent(c):
    return bool(c) and abs(c['dL_pct']) <= SEUILS['dL'] and abs(c['dS_pct']) <= SEUILS['dS'] and c['iou'] >= SEUILS['iou']


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--travail'); ap.add_argument('--verifier', action='store_true'); ap.add_argument('--build', action='store_true')
    ap.add_argument('--hd', action='store_true'); ap.add_argument('--audits-anterieurs-acceptes', action='store_true', dest='audits_anterieurs_acceptes', help='ne pas exiger que l\'image soit antérieure à son audit'); ap.add_argument('--brut', action='store_true', help='sans harmonisation de luminance/saturation'); ap.add_argument('--seuil', type=float); a = ap.parse_args()
    T = a.travail or os.environ.get('FLUX_TOUT_TRAVAIL') or os.path.join(REPO, 'tools', 'factory_ai', 'flux_tout', 'travail')
    src_dir = os.path.join(T, 'final_hd' if a.hd else 'final'); etat_f = os.path.join(T, 'etat.json'); jobs_f = os.path.join(T, 'jobs.json')
    if not os.path.exists(etat_f): raise SystemExit('état FLUX introuvable : %s (--travail DOSSIER)' % etat_f)
    etat = json.load(open(etat_f, encoding='utf-8')); jobs = json.load(open(jobs_f, encoding='utf-8')) if os.path.exists(jobs_f) else []
    cfg = json.load(open(AUDITS, encoding='utf-8')); seuil = a.seuil if a.seuil is not None else cfg.get('seuil_defaut', 6.5); refuses = set(cfg['refuses_par_remy']); audits = cfg['audits']
    os.makedirs(DST, exist_ok=True); sj = os.path.join(DST, 'sources.json'); anc = json.load(open(sj)) if os.path.exists(sj) else {}
    ok_ids = sorted(i for i, v in etat.items() if i.startswith('aaa_') and isinstance(v, dict) and v.get('statut') == 'ok')
    travail = []; index = {}; sprites = {}; conv = skip = 0; t0 = time.time(); hj = os.path.join(DST, 'harmonisation.json'); harmo = json.load(open(hj)) if os.path.exists(hj) else {}
    for i in ok_ids:
        p = os.path.join(src_dir, i + '.png'); sid = i[4:]
        if not os.path.exists(p): sprites[i] = {'statut_flux': 'ok', 'probleme': 'fichier %s absent' % p}; continue
        if sid in refuses: sprites[i] = {'statut_flux': 'ok', 'defaut': False, 'raison': 'refusé par Rémy : ' + refuses[sid]}; continue
        w = os.path.join(DST, i + '.webp'); h = sha1(p) + ('' if a.brut else '+h1'); a_jour = os.path.exists(w) and anc.get(i) == h
        if a_jour: skip += 1
        else:
            travail.append(i + ' (converti)')
            if not a.verifier:
                im0 = Image.open(p).convert('RGBA'); harm = None
                if not a.brut: im0, harm = harmoniser(im0, os.path.join(BLENDER, i + '.webp'))
                im0.save(w, 'WEBP', quality=92, alpha_quality=100, method=6); anc[i] = h; conv += 1; harmo[i] = harm
        if not os.path.exists(w): continue   # --verifier : pas encore converti
        im = Image.open(w).convert('RGBA'); bb = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); dm = BD.diamant(im); dw = max(1, dm[1] - dm[0])
        ancres = {'largeur': im.width, 'hauteur': im.height, 'ancre_x': im.width / 2, 'ancre_y': im.height, 'emprise_px': im.width, 'bb': list(bb), 'dm': dm, 'sy': 1.0, 'hc': round((dm[2] - bb[1]) / (24.25 * dw / 396.0) / 10.0, 2)}
        coh = coherence(w, os.path.join(BLENDER, i + '.webp')); au = audits.get(i)
        raisons = []
        if not au: raisons.append('pas d\'audit indépendant (candidat)')
        else:
            if au['note'] < seuil: raisons.append('audit %.1f < %.1f' % (au['note'], seuil))
            if au['verdict'] != 'GARDER': raisons.append('verdict ' + au['verdict'])
            import calendar
            t_audit = calendar.timegm(time.strptime(au['date'], '%Y-%m-%dT%H:%M:%SZ')); t_img = os.path.getmtime(p)
            if t_img > t_audit + 60 and not a.audits_anterieurs_acceptes: raisons.append('sprite modifié après l\'audit (image du %s, audit du %s) : à re-auditer' % (time.strftime('%d/%m %H:%M', time.gmtime(t_img)), au['date'][5:16].replace('T', ' ')))
        if not coh: raisons.append('pas de sprite Blender de même id pour comparer')
        elif not coherent(coh): raisons.append('teinte/silhouette incohérente avec le voisin Blender (%s)' % json.dumps({k: coh[k] for k in ('dL_pct', 'dS_pct', 'iou')}))
        defaut = not raisons
        index[i[4:]] = {'a': ancres, 'dim': [im.width, im.height] + list(bb) + dm + [1.0], 'x': 'webp', 'defaut': defaut}
        sprites[i] = {'statut_flux': 'ok', 'famille': famille_de(i), 'audit': au, 'coherence': coh, 'defaut': defaut, 'harmonisation': harmo.get(i), 'raison_non_defaut': raisons, 'fichier': 'assets/batiments_flux/%s.webp' % i, 'taille_ko': os.path.getsize(w) // 1024}
    # sprites convertis devenus inutiles (statut changé, refusé) : retirés
    for f in sorted(os.listdir(DST)):
        if not (f.startswith('aaa_') and f.endswith('.webp')): continue
        if 'fichier' not in sprites.get(f[:-5], {}):
            travail.append(f + ' (retiré)')
            if not a.verifier: os.remove(os.path.join(DST, f)); anc.pop(f[:-5], None)
    # emplacements du jeu
    src = open(TEMPLATE, encoding='utf-8').read(); slots = js_obj(src, 'BAT_AAA_SLOTS'); extra = js_obj(src, 'BAT_AAA_EXTRA'); p2 = js_obj(src, 'BAT_AAA_P2'); city = js_obj(src, 'BAT_AAA_CITY')
    def etat_sprite(sid):
        k = 'aaa_' + sid; s = sprites.get(k)
        if s and 'fichier' in s: return {'rendu': 'flux' if s['defaut'] else 'blender (flux candidat)', 'flux': k, 'defaut_flux': s['defaut']}
        return {'rendu': 'blender', 'flux': None, 'defaut_flux': False}
    types = []
    def add(couche, cle, ids, famille_hint=None):
        for sid in ids:
            fam = famille_hint or famille_de('aaa_' + sid); ref = sid in refuses
            e = {'couche': couche, 'emplacement': cle, 'id': sid, 'famille': fam, 'refuse': ref, 'blender_existe': os.path.exists(os.path.join(BLENDER, 'aaa_%s.webp' % sid))}
            e.update(etat_sprite(sid)); e['actif_par_defaut'] = (not ref) and fam in FAMILLES_DEFAUT; types.append(e)
    for k, v in slots.items(): add('variante_habitat', k, [v])
    for f, l in extra.items(): add('famille_quartier ' + f, f, [q[0] for q in l])
    for t, l in p2.items(): add('type_equipement', t, l, 'tours' if t.startswith('tour_') else None)
    for t, sid in city.items(): add('tour_ville', t, [sid], 'tours')
    fam = {}
    for j in jobs:
        if j.get('famille') != 'batiment': continue
        st = etat.get(j['id'], {}).get('statut', 'a_faire'); fam.setdefault(j.get('lot', '?'), {}).setdefault(st, []).append(j['id'])
    out = {'genere': time.strftime('%Y-%m-%d %H:%M:%S'), 'regle': 'FLUX actif par défaut = état ok + audit indépendant >= %.1f + verdict GARDER + cohérence mesurée ; sinon candidat (?flux=tout). Blender sinon. Ancien sprite pour les familles non auditées.' % seuil,
           'seuils_coherence': SEUILS, 'familles_actives_par_defaut': FAMILLES_DEFAUT, 'refuses_par_remy': sorted(refuses), 'sprites_flux': sprites, 'emplacements': types, 'familles_flux': {k: {s: len(v) for s, v in d.items()} for k, d in fam.items()}}
    if not a.verifier:
        json.dump(index, open(os.path.join(DST, 'index.json'), 'w', encoding='utf-8'), separators=(',', ':'), sort_keys=True)
        json.dump(anc, open(sj, 'w'), indent=0, sort_keys=True); json.dump(harmo, open(hj, 'w'), indent=0, sort_keys=True)
        # mapping.json : version stable (sans horodatage) pour que deux lancements successifs donnent le même fichier
        stable = dict(out); stable.pop('genere'); json.dump(stable, open(os.path.join(DST, 'mapping.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
        ecrire_doc(out, fam)
    print('FLUX ok : %d sprites ; convertis %d, inchangés %d ; actifs par défaut : %s ; candidats : %s ; en %.1f s' % (len(ok_ids), conv, skip,
          ', '.join(sorted(k for k, v in sprites.items() if v.get('defaut'))) or 'aucun', ', '.join(sorted(k for k, v in sprites.items() if 'fichier' in v and not v['defaut'])) or 'aucun', time.time() - t0))
    if a.verifier:
        print('à faire :', ', '.join(travail) if travail else 'rien (déjà à jour)'); return 1 if travail else 0
    if a.build:
        env = dict(os.environ); env.setdefault('TMPDIR', '/dev/shm' if os.path.isdir('/dev/shm') else '/tmp')
        print('build.py ...'); r = subprocess.call(['nice', '-n', '10', sys.executable, os.path.join(ICI, 'build.py')], env=env); return r
    print('Relancer python3 wall-street-empire/tools/build.py pour que city.html embarque index.json (les images, elles, sont déjà lues à l\'exécution).')
    return 0


def ecrire_doc(out, fam):
    L = ['# Mapping type de bâtiment du jeu -> sprite (généré par tools/integrer_rendu.py, ne pas éditer à la main)', '',
         'Source de vérité lisible par machine : `assets/batiments_flux/mapping.json`. Règles : `docs/RENDU_DEFAUT.md`. (Sans horodatage : relancer le script sans changement d\'état ne modifie aucun fichier.)', '', '**' + out['regle'] + '**', '',
         'Refusés par Rémy (jamais utilisés) : ' + ', '.join(out['refuses_par_remy']) + '.', '',
         'Familles actives par défaut avec `?rendu=aaa` : ' + ', '.join(out['familles_actives_par_defaut']) + ' (équipements et spéciaux : seulement avec `?batiments=aaa` explicite).', '',
         '## Avancement des familles FLUX (lot du conteneur)', '', '| famille FLUX | ok | a_revoir | a_faire |', '|---|---|---|---|']
    for k, d in sorted(out['familles_flux'].items()): L.append('| %s | %d | %d | %d |' % (k, d.get('ok', 0) + d.get('ok_humain', 0), d.get('a_revoir', 0), d.get('a_faire', 0)))
    L += ['', '## Sprites FLUX terminés (état ok)', '', '| id | famille | audit | dL % | dS % | IoU | défaut | pourquoi pas |', '|---|---|---|---|---|---|---|---|']
    for k, s in sorted(out['sprites_flux'].items()):
        au = s.get('audit'); c = s.get('coherence') or {}
        L.append('| %s | %s | %s | %s | %s | %s | %s | %s |' % (k, s.get('famille', '-'), ('%.1f %s' % (au['note'], au['verdict'])) if au else 'aucun', c.get('dL_pct', '-'), c.get('dS_pct', '-'), c.get('iou', '-'),
                 'OUI' if s.get('defaut') else 'non', '; '.join(s.get('raison_non_defaut', [])) or s.get('raison', s.get('probleme', ''))))
    L += ['', '## Emplacements du jeu', '', '| couche | emplacement | sprite | famille | rendu retenu | actif par défaut |', '|---|---|---|---|---|---|']
    for e in out['emplacements']:
        L.append('| %s | %s | %s | %s | %s | %s |' % (e['couche'], e['emplacement'], e['id'], e['famille'], 'REFUSÉ (ancien sprite)' if e['refuse'] else e['rendu'] if e['blender_existe'] or e['flux'] else 'absent', 'oui' if e['actif_par_defaut'] else 'non'))
    open(DOC, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    sys.exit(main())
