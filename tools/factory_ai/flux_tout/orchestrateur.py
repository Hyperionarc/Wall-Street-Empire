#!/usr/bin/env python3
"""ORCHESTRATEUR UNIQUE « FLUX pour tout » (à lancer sur le Mac) : liste de jobs reprenable, un job = une image FLUX.2 klein 4B en mode édition, un seul FLUX à la fois.
Chaque rendu Blender sert de gabarit de géométrie ; le style est unique (style_ville.py). Écriture atomique, journal, reprise après coupure, nice 10, contrôle de géométrie par image.

    python3 orchestrateur.py env                         # vérifie mflux, scipy, Pillow, OCR, disque
    python3 orchestrateur.py jobs                        # construit travail/jobs.json (manifestes bâtiments + terrain + vaches)
    python3 orchestrateur.py estime [--s-par-mpx 92]     # durée totale par famille + ordre de priorité proposé
    python3 orchestrateur.py run --pilote                # PILOTE : une image par famille (herbe, route, maison, tour, équipement, port, vache), contrôle en mode MESURE
    python3 orchestrateur.py planche --pilote            # planche gabarit | FLUX | final à juger
    python3 orchestrateur.py choisir vache_heros_s12     # fixe le héros vache (copié dans travail/choix/heros_vache.png) : débloque poses et directions
    python3 orchestrateur.py calibrer --bons id1,id2     # recale les seuils du contrôle sur les images que Rémy a jugées bonnes
    python3 orchestrateur.py run [--famille vache|terrain|sol_route|batiment] [--lot habitat] [--ids a,b] [--max 20] [--duree-max 240] [--qc strict]
    python3 orchestrateur.py etat                        # avancement, secondes mesurées, rejets
Arrêt propre : créer travail/STOP (ou Ctrl-C : l'image en cours est abandonnée, rien n'est écrit à moitié ; relancer reprend à cette image).
Lancer au Mac : caffeinate -i nice -n 10 .venv/bin/python flux_tout/orchestrateur.py run ...   (un second lancement est refusé : verrou)"""
import argparse, fcntl, glob, json, os, shutil, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); FA = os.path.normpath(os.path.join(ICI, '..')); REPO = os.path.normpath(os.path.join(FA, '..', '..'))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, 'vaches'))
import style_ville as SV

T = os.environ.get('FLUX_TOUT_TRAVAIL', os.path.join(ICI, 'travail'))
JOBS_F, ETAT_F, JOURNAL_F, LOCK_F, STOP_F = [os.path.join(T, n) for n in ('jobs.json', 'etat.json', 'journal.jsonl', 'verrou.lock', 'STOP')]
HOME = os.path.expanduser('~')
RENDUS_BAT = [os.environ.get('U2_RENDUS_BATIMENTS', ''), os.path.join(ICI, 'gabarits_v3'), os.path.join(ICI, 'gabarits_mac'), os.path.join(HOME, 'Documents', 'u2-rendus', 'batiments'), os.path.join(HOME, 'Documents', 'u2-rendus', 'batiments', 'png')]
RENDUS_TER = [os.environ.get('U2_RENDUS_TERRAIN', ''), os.path.join(HOME, 'Documents', 'u2-rendus', 'terrain', 'png'), os.path.join(HOME, 'Documents', 'u2-rendus', 'terrain')]
REPO_BAT = os.path.join(REPO, 'wall-street-empire', 'assets', 'batiments_aaa'); REPO_TER = os.path.join(REPO, 'wall-street-empire', 'assets', 'terrain_aaa')
REFS_VACHES = os.path.join(ICI, 'vaches', 'refs')
EMB_DIR = os.environ.get('U2_EMB_DIR') or os.path.join(FA, 'travail', 'emb')
IDS_MAC_F = os.path.join(ICI, 'mac', 'ids_mac.txt'); MAC_ACTIF_F = os.path.join(T, 'MAC_ACTIF')


def ids_confies_au_mac():
    """Ids que le Mac produit : `mac/ids_mac.txt` (un id par ligne, # = commentaire). Le conteneur les IGNORE (eligible) SEULEMENT si le fichier travail/MAC_ACTIF existe (le créer = Mac en marche ; le supprimer = le conteneur reprend tout, sans rien casser) ;
    sur le Mac (U2_ROLE=mac) la liste n'est jamais appliquée (il la reçoit en --ids). Relue à chaque appel : aucun redémarrage nécessaire."""
    if os.environ.get('U2_ROLE') == 'mac' or not (os.path.exists(IDS_MAC_F) and os.path.exists(MAC_ACTIF_F)): return set()
    return {x.split('#')[0].strip() for x in open(IDS_MAC_F) if x.split('#')[0].strip()}

# Durée : mesures du dépôt. Mac (mflux, 4 pas, 768 x 768 avec gabarit) : 47 à 54 s par image (JOURNAL.md, lots phase 1) = ~90 s / Mpx. Conteneur CPU : 157 à 172 s pour 1024 x 640 (0,66 Mpx) = ~250 s / Mpx.
# Deux images de référence (gabarit + héros) : x2,2 (mesuré au conteneur : ~350 s au lieu de ~160 s).
S_PAR_MPX = dict(mac=90.0, conteneur=250.0); FACTEUR_2_REFS = 2.2; SURCOUT_PROCESSUS_S = 12.0; TAUX_REJET_PRIOR = 0.25
PREP = {'batiment': dict(cote_max=1536, mp_max=1.05, s_max=2.0), 'vache': dict(cote_max=1024, mp_max=0.80, s_max=1.0), 'terrain': dict(cote_max=1600, mp_max=0.5, s_max=1.0), 'sol_route': dict(cote_max=1600, mp_max=0.5, s_max=1.0)}
LOT_PRIO = {'vache': 90, 'habitat': 20, 'commerces': 10, 'bureaux': 12, 'tours': 14, 'equipements': 16, 'speciaux': 5, 'terrain_base': 200, 'terrain_route': 201, 'terrain_champ': 202, 'terrain_gis': 203}      # ordre du 29/12 : vaches, habitat, commerces, bureaux, tours, équipements, spéciaux ; port en dernier
PILOTE = {   # une image par famille visuelle : identifiant de job
    'herbe': 'ta_herbe_0', 'route': 'ta_route_croix_0', 'maison': 'aaa_mai_h_a', 'tour': 'aaa_tw25_a', 'equipement': 'aaa_eq_police_a', 'port': 'aaa_spc_port_a', 'vache': 'vache_heros_s11',
}
PILOTE_EXTRA = []
HERO_REF = {'E': 'choix/heros_vache.png', 'SE': 'choix/heros_vache_SE.png'}       # 2e référence : celle dont le cap est le plus proche (un héros de profil E imposait son cap et son décor aux vues NE : constaté)
def ref_vache(pose, d):
    """[ABANDONNÉ hors cap E : un 2e réf. de pose E était recopiée telle quelle (cap et pose), constaté 29/12] 2e référence d'une vache : identité (même animal) SANS imposer une pose étrangère. Profil E : héros broute_E ; autres caps : le sprite VALIDÉ de la MÊME pose vu de profil (E), sur gris uni
    (un héros d'une autre pose faisait copier ses pattes avant aux 4 poses SE : audit v3). Construit par fixer_ref_E() dès que le sprite E existe."""
    return 'choix/heros_vache.png' if d == 'E' else f'choix/ref_{pose}_E.png'


def fixer_ref_E():
    from PIL import Image
    for pose in ('debout', 'broute', 'couchee', 'marche'):
        src = os.path.join(T, 'final_hd', f"vache_{pose}{'f0' if pose == 'marche' else ''}_E.png"); dst = os.path.join(T, 'choix', f'ref_{pose}_E.png')
        if os.path.exists(src) and not os.path.exists(dst):
            f = Image.open(src).convert('RGBA'); g = Image.new('RGB', (1024, 768), (205, 205, 205)); g.paste(f, ((1024 - f.width) // 2, (768 - f.height) // 2), f); os.makedirs(os.path.dirname(dst), exist_ok=True); g.save(dst)


RETOUCHES = {'vache_broute_E': [(585, 565, 665, 630)]}       # brindille plantée dans le sabot (audit lot 1) : ouverture 11x11 dans la boîte (x0, y0, x1, y1)       # 2 graines pour le héros (le choix compte)


# ------------------------------------------------------------------------------------------------------------------------------ utilitaires
def ecrit_json(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True); t = p + '.tmp'
    with open(t, 'w') as f: json.dump(d, f, indent=1, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    os.replace(t, p)


def lit_json(p, defaut):
    return json.load(open(p)) if os.path.exists(p) else defaut


def journal(**kw):
    kw['t'] = time.strftime('%Y-%m-%d %H:%M:%S'); os.makedirs(T, exist_ok=True)
    with open(JOURNAL_F, 'a') as f: f.write(json.dumps(kw, ensure_ascii=False) + '\n'); f.flush(); os.fsync(f.fileno())


def premier(chemins):
    for c in chemins:
        if c and os.path.exists(c): return c
    return None


def dims_prevues(src_wh, famille):
    p = PREP[famille]; w0, h0 = src_wh
    s = min(p['s_max'], p['cote_max'] / max(w0, h0), (p['mp_max'] * 1e6 / (w0 * h0)) ** 0.5); w, h = round(w0 * s), round(h0 * s)
    return -(-w // 16) * 16, -(-h // 16) * 16


# ------------------------------------------------------------------------------------------------------------------------------ jobs
def construire_jobs():
    jobs = []
    # --- bâtiments, port, équipements : manifeste du paquet de rendu (119)
    man = json.load(open(os.path.join(FA, 'batiments_aaa_paquet', 'manifeste.json')))['rendus']
    for r in man:
        ident = 'aaa_' + r['id']; nom = r['sortie']; webp = nom.replace('.png', '.webp')
        src = [os.path.join(d, nom) for d in RENDUS_BAT] + [os.path.join(REPO_BAT, webp)]
        wh = (444, 574)
        w_ = premier(src)
        if w_:
            from PIL import Image
            wh = Image.open(w_).size
        w, h = dims_prevues(wh, 'batiment')
        jobs.append(dict(id=ident, famille='batiment', lot=r['lot'], prio=LOT_PRIO[r['lot']] + (50 if ident.startswith('aaa_spc_port') else 0), src=src, prompt=SV.prompt_batiment(r['id'], r.get('etages_visibles')), seeds=[42, 143, 777], refs_extra=[], attend=[],
                         wh=[w, h], nrefs=1, qc='tour' if ident.startswith(('aaa_tw', 'aaa_bur')) else 'batiment', cases=r['cases']))
    # --- terrain (115 tuiles) : sols, routes, gisements, champs
    tm = json.load(open(os.path.join(FA, 'terrain_aaa_paquet', 'manifeste.json')))['rendus'] if os.environ.get('FLUX_TERRAIN') == '1' else []       # décision du 29/12 : le terrain reste en Blender (audit : herbe 2/10) ; FLUX_TERRAIN=1 pour réactiver
    for r in tm:
        fam = r['famille']; nom = r['sortie']
        src = [os.path.join(d, nom) for d in RENDUS_TER] + [os.path.join(REPO_TER, nom.replace('.png', '.webp'))]
        route = fam.startswith('route'); champ = fam.startswith('champ'); gis = fam.startswith('gis')
        lot = 'terrain_route' if route else 'terrain_champ' if champ else 'terrain_gis' if gis else 'terrain_base'
        wh = dims_prevues((792, 396), 'terrain')
        jobs.append(dict(id=r['id'], famille='sol_route' if route else 'terrain', lot=lot, prio=LOT_PRIO[lot] + (0 if fam in ('herbe', 'route_droite_ne', 'route_droite_nw', 'asphalte') else 1), src=src, prompt=SV.prompt_terrain_texture(fam) if not route else SV.prompt_terrain(fam),
                         seeds=[42, 143, 777], refs_extra=[], attend=[], wh=list(wh), nrefs=1, qc='sol_route' if route else 'terrain', post='C', tuile_famille=fam, contexte=False, texture=not route))
    # --- vaches : héros (4 graines, choix humain), poses et directions (2 images de référence : gabarit + héros)
    # héros : retenu par Rémy parmi les rendus (broute_E, costaude) -> travail/choix/heros_vache.png ; s11 (grêle) refusé le 29/12
    order = [('debout', None, ['SE', 'NE', 'E', 'S', 'N']), ('broute', None, ['SE', 'NE', 'E', 'S', 'N']), ('couchee', None, ['SE', 'NE', 'E', 'S', 'N']), ('marche', 0, ['SE', 'NE', 'E', 'S', 'N']), ('marche', 6, ['SE'])]
    k = 0
    for pose, fr, dirs in order:
        for d in dirs:
            nomref = f"gab_{pose}{'' if fr is None else 'f%d' % fr}_{d}_r01"; k += 1
            jobs.append(dict(id=f"vache_{pose}{'' if fr is None else 'f%d' % fr}_{d}", famille='vache', lot='vache', prio=90 + (0 if d in ('SE', 'E') else 20), src=[os.path.join(REFS_VACHES, nomref + '_alpha.png')],
                             prompt=SV.prompt_vache(pose, 'r01', avec_ref_heros=(d == 'E')), seeds=([21, 22, 23, 24, 25] if d == 'SE' else [21, 22, 23]), refs_extra=([ref_vache(pose, d)] if d == 'E' else []), attend=([ref_vache(pose, d)] if d == 'E' else []), wh=[1024, 768], nrefs=(2 if d == 'E' else 1), qc='vache_pose', pose=pose, cap=d))
    for d in ('SO', 'NO', 'O'):       # option : caps miroirs rendus par FLUX (lumière haut-gauche correcte) au lieu du miroir d'image
        jobs.append(dict(id=f'vache_debout_{d}', famille='vache', lot='vache', prio=80, src=[os.path.join(REFS_VACHES, f'gab_debout_{d}_r01_alpha.png')], prompt=SV.prompt_vache('debout', 'r01', True), seeds=[21, 22, 23],
                         refs_extra=['choix/heros_vache.png'], attend=['choix/heros_vache.png'], wh=[1024, 768], nrefs=2, qc='vache', pose='debout', cap=d, option=True))
    for rb in ('r03', 'r07', 'r10', 'r12'):       # robes UNIES : la recoloration d'un héros Holstein garde un fantôme des taches (constaté sur planche) -> héros FLUX propre à la robe, héros Holstein en 2e référence (même animal, même lumière)
        jobs.append(dict(id=f'vache_robe_{rb}_debout_SE', famille='vache', lot='vache', prio=70, src=[os.path.join(REFS_VACHES, f'gab_debout_SE_{rb}_alpha.png')], prompt=SV.prompt_vache('debout', rb, True), seeds=[31, 32, 33],
                         refs_extra=['choix/heros_vache.png'], attend=['choix/heros_vache.png'], wh=[1024, 768], nrefs=2, qc='vache', pose='debout', cap='SE', robe=rb, option=True))
    jobs.sort(key=lambda j: (j['prio'], j['id']))
    pil = set(PILOTE.values()) | set(PILOTE_EXTRA)
    for j in jobs: j['pilote'] = j['id'] in pil
    return jobs


def mpx(j):
    return j['wh'][0] * j['wh'][1] / 1e6


def secondes(j, s_par_mpx):
    return SURCOUT_PROCESSUS_S + s_par_mpx * mpx(j) * (FACTEUR_2_REFS if j['nrefs'] >= 2 else 1.0)


def cmd_jobs(a):
    jobs = construire_jobs(); ecrit_json(JOBS_F, jobs)
    import collections
    c = collections.Counter(j['famille'] for j in jobs); print(len(jobs), 'jobs :', dict(c), '->', JOBS_F)


def cmd_estime(a):
    jobs = lit_json(JOBS_F, None) or construire_jobs(); taux = a.rejet
    lignes = {}
    for j in jobs:
        g = j['lot'] if j['famille'] != 'batiment' else 'bat_' + j['lot']
        n = 1.0 if (j.get('heros') or j.get('option')) else 1.0 + taux
        lignes.setdefault(g, [0, 0.0, 0.0, 0.0]); L = lignes[g]; L[0] += 1; L[1] += mpx(j)
        L[2] += n * secondes(j, S_PAR_MPX['mac'] if a.s_par_mpx is None else a.s_par_mpx); L[3] += n * secondes(j, S_PAR_MPX['conteneur'])
    print(f"{'famille / lot':<22}{'images':>7}{'Mpx':>8}{'Mac (h)':>10}{'lent (h)':>10}   (taux de rejet supposé {taux:.0%}, 2e essai ; héros vache = 4 graines sans rejet)")
    tot = [0, 0, 0, 0]
    for g, L in sorted(lignes.items(), key=lambda x: min(j['prio'] for j in jobs if (j['lot'] if j['famille'] != 'batiment' else 'bat_' + j['lot']) == x[0])):
        print(f'{g:<22}{L[0]:>7}{L[1]:>8.1f}{L[2] / 3600:>10.1f}{L[3] / 3600:>10.1f}'); tot = [tot[i] + L[i] for i in range(4)]
    print(f"{'TOTAL':<22}{tot[0]:>7}{tot[1]:>8.1f}{tot[2] / 3600:>10.1f}{tot[3] / 3600:>10.1f}   (Mac : {S_PAR_MPX['mac']:.0f} s/Mpx ; lent : {S_PAR_MPX['conteneur']:.0f} s/Mpx = cadence mesurée au conteneur)")
    pil = [j for j in jobs if j['pilote']]
    print(f"\nPilote ({len(pil)} images) : {sum(secondes(j, S_PAR_MPX['mac']) for j in pil) / 60:.0f} min (Mac) à {sum(secondes(j, S_PAR_MPX['conteneur']) for j in pil) / 60:.0f} min (lent), 1 essai chacun.")
    print("\nORDRE DE PRIORITÉ proposé : 0 pilote -> jugement ; 1 vaches (héros + 4 poses x 5 caps) ; 2 terrain de base (herbe, routes droites, asphalte, pavé, béton) ; 3 spéciaux (port, usines, centrales) et équipements ; "
          "4 tours, bureaux, commerces ; 5 habitat (44, le plus nombreux, le moins visible un par un) ; 6 routes coudes/T/croix ; 7 champs puis gisements.")


# ------------------------------------------------------------------------------------------------------------------------------ moteur
def cfg_flux():
    c = json.load(open(os.path.join(FA, 'config.json'))); return dict(modele=c.get('modele', 'flux2-klein-4b'), steps=c.get('steps', 4), quantize=c.get('quantize', 8))


def moteur_mflux(prompt, seed, w, h, images, sortie):
    c = cfg_flux(); exe = os.path.join(FA, '.venv', 'bin', 'mflux-generate-flux2-edit')
    if not os.path.exists(exe): exe = shutil.which('mflux-generate-flux2-edit') or exe
    if os.path.exists(sortie): os.remove(sortie)                 # mflux n'écrase pas : il écrit « nom_1.png »
    base = [exe, '--model', c['modele'], '--prompt', prompt, '--steps', str(c['steps']), '--seed', str(seed), '--output', sortie, '--image-paths'] + images
    opt = ['--width', str(w), '--height', str(h), '-q', str(c['quantize'])]
    for essai in (opt, opt[:4], []):                              # options refusées par cette version de mflux : retirées une à une (comme batch.py)
        r = subprocess.run(base + essai, capture_output=True, text=True, timeout=3 * 3600)
        if r.returncode == 0 and os.path.exists(sortie): return True, ''
        if 'unrecognized arguments' not in r.stderr and 'invalid choice' not in r.stderr: break
    return False, (r.stderr or r.stdout)[-1200:]


def moteur_importe(prompt, seed, w, h, images, sortie):
    """Mode « générer au Mac, contrôler au conteneur » : reprend le rendu brut <id>_s<graine>.png produit par `mac/generer_seul.py` (dossier U2_IMPORT_DIR) ; l'id se déduit du gabarit (travail/gabarits/<id>_gab.png). Contrôle de géométrie, détourage, alpha : inchangés."""
    ident = os.path.basename(images[0])[:-len('_gab.png')]; f = os.path.join(os.environ.get('U2_IMPORT_DIR', ''), f'{ident}_s{seed}.png')
    if not os.path.exists(f): return False, 'rendu absent : ' + f
    shutil.copy(f, sortie); return True, ''


def cmd_importer(a):
    """`importer DOSSIER` : passe en contrôle (comme `run`) les rendus bruts <id>_s<graine>.png de DOSSIER pour les jobs dont la prochaine graine y figure ; les autres ne sont pas touchés. Demande le verrou (un `lot.sh` en cours le tient : arrêt propre avec travail/STOP, ou attendre)."""
    os.environ['U2_IMPORT_DIR'] = os.path.abspath(a.dossier); jobs = lit_json(JOBS_F, None) or construire_jobs(); etat = lit_json(ETAT_F, {}); ids = []
    for j in jobs:
        n = len((etat.get(j['id']) or {}).get('essais', []))
        if n < len(j['seeds']) and (etat.get(j['id']) or {}).get('statut') not in ('ok', 'a_revoir', 'ok_humain') and os.path.exists(os.path.join(a.dossier, f"{j['id']}_s{j['seeds'][n]}.png")): ids.append(j['id'])
    if not ids: print('rien à importer dans', a.dossier); return
    print(len(ids), 'rendu(s) à contrôler :', ','.join(ids), flush=True)
    for k, v in dict(ids=','.join(ids), moteur='importe', pilote=False, famille=None, lot=None, max=None, duree_max=None, qc='auto', options=False, avec_ref_style=False, garde_stop=False, une_fois=True).items(): setattr(a, k, v)
    cmd_run(a)


_PROD = {}


def moteur_diffusers(prompt, seed, w, h, images, sortie):
    """Moteur du conteneur Linux (CPU) : EXACTEMENT celui du cochon 3D+FLUX (moteur_diffusers.Producteur : FLUX.2 klein 4B, 4 pas, guidance 1.0, image(s) de référence = mode édition).
    Le modèle est chargé une fois pour tout le lot ; les textes sont encodés d'avance (`preparer_embeddings`) car l'encodeur et le transformeur ne tiennent pas ensemble en RAM (garde-fou 13 Go)."""
    from PIL import Image
    P = _PROD['P']
    out = P.generer(prompt, seed, w, h, image=[Image.open(x) for x in images] if len(images) > 1 else Image.open(images[0]))
    out.save(sortie); return True, ''


def preparer_embeddings(prompts):
    sys.path.insert(0, FA)
    from moteur_diffusers import Producteur
    cfg = json.load(open(os.path.join(FA, 'config.json'))); P = Producteur(cfg); _PROD['P'] = P
    P.embeddings(list(dict.fromkeys(prompts)))


def moteur_factice(prompt, seed, w, h, images, sortie):
    """Pour tester l'orchestrateur SANS FLUX : le gabarit + un grain léger tient lieu de sortie."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(images[0]).convert('RGB')).astype(float); rng = np.random.RandomState(seed)
    Image.fromarray((a + rng.randn(*a.shape) * 3).clip(0, 255).astype('uint8')).save(sortie); return True, ''


# ------------------------------------------------------------------------------------------------------------------------------ préparation, contrôle, finition
def resolu(j):
    return premier(j['src'])


def gab_paths(j):
    d = os.path.join(T, 'gabarits'); return os.path.join(d, j['id'] + '_gab.png'), os.path.join(d, j['id'] + '_gab_alpha.png')


def preparer(j):
    g, ga = gab_paths(j)
    if os.path.exists(g) and os.path.exists(ga): return json.load(open(g.replace('_gab.png', '_gab.json')))
    import gabarits
    p = PREP[j['famille']]
    meta = gabarits.preparer(resolu(j), os.path.dirname(g), j['id'], cote_max=p['cote_max'], mp_max=p['mp_max'], s_max=p['s_max'])[2]
    if j.get('texture'):                  # sols : entrée = rectangle PLEIN de sol rogné à l'intérieur du losange (aucun bord, aucun fond gris), agrandi au cadre de la tuile ; le gabarit de contrôle est ce rognage
        import numpy as np
        from PIL import Image
        al = Image.open(ga).convert('RGBA'); W, H = al.size; ox, oy = meta['decalage']; w0, h0 = [round(v * meta['echelle']) for v in meta['taille_source']]
        box = (ox + int(0.27 * w0), oy + int(0.27 * h0), ox + int(0.73 * w0), oy + int(0.73 * h0))
        crop = al.crop(box).resize((W, H), Image.LANCZOS); crop = Image.fromarray(np.dstack([np.asarray(crop)[..., :3], np.full((H, W), 255, np.uint8)]), 'RGBA')
        crop.convert('RGB').save(g); crop.save(g.replace('_gab.png', '_gab_qc.png'))
    return meta


def finaliser(j, brut, meta, essai=None):
    """Sprite final RGBA : détourage guidé borné au gabarit (bâtiments, vaches). Contrôle de l'alpha BLOQUANT : écrit candidats/<id>_s<graine>.png (toujours) ; l'appelant le copie dans final/ + final_hd/ SEULEMENT si tout est OK.
    Renvoie (rgba_hd_rogne, rapport_alpha)."""
    import numpy as np, controle_geometrie as CG
    from scipy import ndimage as ndi
    from PIL import Image
    g, ga = gab_paths(j); gaim = Image.open(ga).convert('RGBA'); ox, oy = meta['decalage']; w0, h0 = meta['taille_source']
    if j['famille'] in ('terrain', 'sol_route'):
        import terrain_couture as TC
        im = TC.harmoniser(ga, brut, j.get('post', 'C'))
    else:
        import declinaison as DC
        if j['famille'] == 'batiment':
            import detourage_fin as DF
            im, _ = DF.detourer(Image.open(brut), gaim)
        else: im, _ = DC.detourer(Image.open(brut), gaim, marge=40 if j['qc'] == 'vache_pose' else 2 if j['famille'] == 'vache' else 3)
    for bx in RETOUCHES.get(j['id'], []):          # retouches locales décidées après audit (ex. brindille au sabot)
        a_ = np.asarray(im).copy(); x0, y0, x1, y1 = bx; ouv = ndi.binary_opening(a_[..., 3] > 127, structure=np.ones((11, 11))); zone = np.zeros(ouv.shape, bool); zone[y0:y1, x0:x1] = True
        a_[..., 3][zone & ~ndi.binary_dilation(ouv, iterations=1)] = 0; im = Image.fromarray(a_, 'RGBA')
    ra = CG.controle_alpha(gaim, im, avec_corpulence=(j['famille'] == 'vache' and j.get('pose') != 'couchee'), cap=(j.get('cap') if j['famille'] == 'vache' else None), pose=j.get('pose'), seuils=dict(hors_gab_pct=(None, 40.0), manque_gab_pct=(None, 25.0), panneau_pct=(None, 40.0)) if j['qc'] == 'vache_pose' else dict(hors_gab_pct=(None, 7.0), panneau_pct=(None, 6.5)) if j['famille'] == 'batiment' else None)   # bâtiments : ce qui dépasse du toit est voulu (detourage_fin ne garde que ce qui touche le bâtiment)
    if j['famille'] == 'vache' and j.get('cap'):                  # unicité inter-poses : deux poses d'une même direction ne doivent pas être la même silhouette (doublon debout_SE / broute_SE, IoU 0,99)
        import glob
        a1 = np.asarray(im)[..., 3] > 127; u = 0.0; avec = ''
        for q in glob.glob(os.path.join(T, 'final_hd', 'vache_*_%s.png' % j['cap'])):
            ident = os.path.basename(q)[:-4]
            if ident == j['id']: continue
            a2 = np.asarray(Image.open(q).convert('RGBA'))[..., 3] > 127
            if a2.shape != a1.shape: continue
            iou = float((a1 & a2).sum() / max(1, (a1 | a2).sum()))
            if iou > u: u, avec = iou, ident
        ra['mesures']['iou_autre_pose'] = round(u, 3)
        if u >= 0.90: ra['raisons'].append(f'unicite:silhouette identique à {avec} (IoU {u:.3f} >= 0.90)'); ra['ok'] = False
    s = meta['echelle']; w, h = round(w0 * s), round(h0 * s)
    return im.crop((ox, oy, ox + w, oy + h)), ra


def ecrit_final(j, hd, meta):
    from PIL import Image
    w0, h0 = meta['taille_source']
    for dossier, img in (('final_hd', hd), ('final', hd.resize((w0, h0), Image.LANCZOS) if (w0, h0) != hd.size else hd)):
        p = os.path.join(T, dossier, j['id'] + '.png'); os.makedirs(os.path.dirname(p), exist_ok=True); img.save(p + '.tmp.png', optimize=True); os.replace(p + '.tmp.png', p)
    return os.path.join(T, 'final', j['id'] + '.png')


def ecrit_rejet(j, seed, hd):
    p = os.path.join(T, 'rejets', f"{j['id']}_s{seed}.png"); os.makedirs(os.path.dirname(p), exist_ok=True); hd.save(p + '.tmp.png', optimize=True); os.replace(p + '.tmp.png', p); return p


def fixer_heros(j, e):
    """Héros vache retenu (QC + alpha OK) : image de référence des poses/directions = sprite détouré posé sur le gris uni (pas d'ombre ni de décor : « même animal, même lumière »)."""
    from PIL import Image
    p = os.path.join(T, 'choix', 'heros_vache.png')
    if not (j.get('heros') and e.get('statut') == 'ok' and e.get('final') and not os.path.exists(p)): return
    f = Image.open(os.path.join(T, e['final'].replace('/final/', '/final_hd/') if False else os.path.join('final_hd', j['id'] + '.png'))).convert('RGBA')
    W, H = 1024, 768; g = Image.new('RGB', (W, H), (205, 205, 205)); g.paste(f, ((W - f.width) // 2, (H - f.height) // 2), f)
    os.makedirs(os.path.dirname(p), exist_ok=True); g.save(p + '.tmp.png'); os.replace(p + '.tmp.png', p)


def supprimer_emb(j, avec_ref_style=False):
    """Disque serré : l'embedding du texte (7,9 Mo) d'un job terminé n'a plus d'utilité (cache partagé travail/emb : on ne supprime QUE ceux de nos prompts)."""
    import hashlib
    ref = avec_ref_style and os.path.exists(os.path.join(T, 'choix', f"style_{j['famille']}.png"))
    p = os.path.join(EMB_DIR, hashlib.sha1(prompt_final(j, ref).encode('utf-8')).hexdigest() + '.pt')
    if os.path.exists(p): os.remove(p)


def compacter(j, e):
    """Disque serré : bruts -> WebP (q92) et gabarits intermédiaires supprimés une fois le job terminé."""
    from PIL import Image
    for x in e['essais']:
        b = x.get('brut')
        if b and b.endswith('.png') and os.path.exists(os.path.join(T, b)):
            w = b[:-4] + '.webp'; Image.open(os.path.join(T, b)).convert('RGB').save(os.path.join(T, w), quality=92, method=4); os.remove(os.path.join(T, b)); x['brut'] = w
    for f in glob.glob(os.path.join(T, 'gabarits', j['id'] + '_gab*.png')):
        if not j.get('heros'): os.remove(f)


def prompt_final(j, avec_ref_style=False):
    """Prompt du job + couleurs dominantes du gabarit (hors vaches : leur robe est dans le prompt) + éventuelle référence de style."""
    p = j['prompt']
    if j['famille'] != 'vache':
        preparer(j); p += ' ' + SV.couleurs_gabarit(gab_paths(j)[1])
    if avec_ref_style: p += ' Same style, lighting and colour grading as the last reference image.'
    return p.strip()


def tentative(j, seed, moteur, qc_mode, avec_ref_style):
    import controle_geometrie as CG
    meta = preparer(j); g, ga = gab_paths(j); W, H = meta['taille']
    ref_style = avec_ref_style and os.path.exists(os.path.join(T, 'choix', f"style_{j['famille']}.png"))
    images = [g] + [os.path.join(T, x) for x in j['refs_extra']] + ([os.path.join(T, 'choix', f"style_{j['famille']}.png")] if ref_style else []); prompt = prompt_final(j, ref_style)
    brut = os.path.join(T, 'brut', f"{j['id']}_s{seed}.png"); os.makedirs(os.path.dirname(brut), exist_ok=True); tmp = brut.replace('.png', '.tmp.png')
    t0 = time.time(); ok, err = moteur(prompt, seed, W, H, images, tmp); sec = round(time.time() - t0, 1)
    if not ok or not os.path.exists(tmp): return dict(seed=seed, secondes=sec, ok=False, erreur=err, raisons=['moteur : ' + err[:200]])
    os.replace(tmp, brut)
    qc_ref = ga.replace('_gab_alpha.png', '_gab_qc.png') if j.get('texture') else ga
    r = CG.controle(qc_ref, brut, 'terrain_tex' if j.get('texture') else j['qc'])
    if j['qc'] == 'vache_pose':           # détourage BiRefNet (9 Go de RAM) impossible à côté de FLUX (8 Go) : différé à la commande `decouper` (lot.sh l'appelle entre deux tranches)
        return dict(seed=seed, secondes=sec, ok=r['ok'], qc_ok=r['ok'], raisons=r['raisons'], mesures=r['mesures'], brut=os.path.relpath(brut, T), differe=True, mpx=round(W * H / 1e6, 3), empreinte_prompt=SV.empreinte(prompt))
    hd, ra = finaliser(j, brut, meta); r['mesures'].update(ra['mesures']); r['raisons'] += ra['raisons']; r['ok'] = r['ok'] and ra['ok']
    cand = os.path.join(T, 'candidats', f"{j['id']}_s{seed}.png"); os.makedirs(os.path.dirname(cand), exist_ok=True); hd.save(cand + '.tmp.png', optimize=True); os.replace(cand + '.tmp.png', cand)
    ok_qc = r['ok'] if qc_mode == 'strict' else True
    return dict(seed=seed, secondes=sec, ok=ok_qc, qc_ok=r['ok'], raisons=r['raisons'], mesures=r['mesures'], brut=os.path.relpath(brut, T), candidat=os.path.relpath(cand, T), mpx=round(W * H / 1e6, 3), empreinte_prompt=SV.empreinte(prompt))


def eligible(j, etat, args):
    e = etat.get(j['id'], {})
    if e.get('statut') in ('ok', 'a_revoir', 'qc_mesure', 'brut_ok', 'ok_humain', 'gabarit_a_refaire'): return False
    if args.pilote and not j['pilote']: return False
    if not args.pilote and j.get('option') and not args.options: return False
    if args.famille and j['famille'] != args.famille: return False
    if args.lot and j['lot'] != args.lot: return False
    if args.ids and j['id'] not in args.ids.split(','): return False
    if args.moteur != 'importe' and j['id'] in ids_confies_au_mac(): return False          # produits par le Mac (voir ids_confies_au_mac)
    if not resolu(j): return False
    if any(not os.path.exists(os.path.join(T, x)) for x in j['attend']): return False
    return True


def migrer_gabarits_v3(jobs, etat):
    """Port : le gabarit v3 (quai, eau, navire, deux portiques, parc de conteneurs ; flux_tout/gabarits_v3/aaa_spc_port_a.png, produit par batiments_aaa_paquet/src/blender_port_v3.py) remplace l'ancien gabarit
    rejeté par l'audit (portiques « tables à 4 pieds »). Quand le fichier existe ET que le job est encore `gabarit_a_refaire` : source, prompt et taille du job sont mis à jour, les anciens bruts archivés dans
    travail/avant_port_v3/, le gabarit mis en cache effacé, statut -> a_faire. Une seule fois (le statut change) ; tourne sous le verrou, au début d'une tranche : aucune course avec le lot en cours."""
    ident = 'aaa_spc_port_a'; f = os.path.join(ICI, 'gabarits_v3', ident + '.png'); e = etat.get(ident)
    j = next((x for x in jobs if x['id'] == ident), None)
    if not (os.path.exists(f) and e and e.get('statut') == 'gabarit_a_refaire' and j): return False
    from PIL import Image
    j['src'] = [f] + [x for x in j['src'] if x != f]; j['prompt'] = SV.prompt_batiment('spc_port_a', 1); j['wh'] = list(dims_prevues(Image.open(f).size, 'batiment'))
    arch = os.path.join(T, 'avant_port_v3'); os.makedirs(arch, exist_ok=True)
    for pat in (f'brut/{ident}_s*', f'candidats/{ident}_s*', f'rejets/{ident}_s*', f'final/{ident}.png', f'final_hd/{ident}.png'):
        for x in glob.glob(os.path.join(T, pat)): shutil.move(x, os.path.join(arch, os.path.basename(x)))
    for x in glob.glob(os.path.join(T, 'gabarits', ident + '_gab*')): os.remove(x)
    ecrit_json(os.path.join(arch, 'etat_ancien.json'), e); etat[ident] = dict(statut='a_faire', essais=[])
    ecrit_json(JOBS_F, jobs); journal(evt='migration_gabarit_v3', job=ident, wh=j['wh'])
    print(f'{ident} : gabarit v3 pris en compte ({j["wh"][0]}x{j["wh"][1]}), statut a_faire (anciens essais : travail/avant_port_v3/)', flush=True); return True


def migrer_gabarits(jobs, etat):
    """Migration générique de gabarits (audit commerces 29/12 : voitures de parking en blocs de béton, devantures vitrées absentes). `gabarits_v3/migrations.json` = {"ids": ["aaa_eq_super_a", ...]} ;
    pour chaque id dont le gabarit `gabarits_v3/<id>.png` existe et n'a pas encore été pris en compte (clé id@date du fichier dans travail/migrations_faites.json) : source, taille et prompt du job sont mis à jour,
    anciens bruts/finals archivés dans travail/avant_migration/, gabarit en cache effacé, statut -> a_faire. Tourne sous le verrou, au début d'une tranche (aucune course avec le lot).
    Rafraîchit aussi le prompt de tous les jobs bâtiment encore jamais lancés (les changements d'EXTRA_BAT ne passaient pas, jobs.json étant mis en cache)."""
    from PIL import Image
    chg = False; man = {('aaa_' + r['id']): r for r in json.load(open(os.path.join(FA, 'batiments_aaa_paquet', 'manifeste.json')))['rendus']}
    for j in jobs:
        if j['famille'] == 'batiment' and not (etat.get(j['id']) or {}).get('essais') and j['id'] in man and not j['id'].startswith('aaa_spc_port'):
            p = SV.prompt_batiment(man[j['id']]['id'], man[j['id']].get('etages_visibles'))
            if p != j['prompt']: j['prompt'] = p; chg = True
    mf = os.path.join(ICI, 'gabarits_v3', 'migrations.json'); fait_f = os.path.join(T, 'migrations_faites.json'); fait = lit_json(fait_f, {})
    ids = (lit_json(mf, {}) or {}).get('ids', [])
    for ident in ids:
        f = os.path.join(ICI, 'gabarits_v3', ident + '.png'); j = next((x for x in jobs if x['id'] == ident), None)
        if not (os.path.exists(f) and j): continue
        cle = '%s@%d' % (ident, os.path.getmtime(f))
        if fait.get(ident) == cle: continue
        j['src'] = [f] + [x for x in j['src'] if x != f]; j['wh'] = list(dims_prevues(Image.open(f).size, 'batiment')); j['prompt'] = SV.prompt_batiment(man[ident]['id'], man[ident].get('etages_visibles'))
        arch = os.path.join(T, 'avant_migration'); os.makedirs(arch, exist_ok=True)
        for pat in (f'brut/{ident}_s*', f'candidats/{ident}_s*', f'rejets/{ident}_s*', f'final/{ident}.png', f'final_hd/{ident}.png'):
            for x in glob.glob(os.path.join(T, pat)): shutil.move(x, os.path.join(arch, os.path.basename(x)))
        for x in glob.glob(os.path.join(T, 'gabarits', ident + '_gab*')): os.remove(x)
        if etat.get(ident): ecrit_json(os.path.join(arch, ident + '_etat_ancien.json'), etat[ident])
        etat[ident] = dict(statut='a_faire', essais=[]); fait[ident] = cle; chg = True
        journal(evt='migration_gabarit', job=ident, wh=j['wh']); print(f'{ident} : nouveau gabarit pris en compte ({j["wh"][0]}x{j["wh"][1]}), statut a_faire (anciens fichiers : travail/avant_migration/)', flush=True)
    for ident in (lit_json(mf, {}) or {}).get('regenerer', []):          # régénération SANS nouveau gabarit (prompt renforcé : enseigne vide, teintes nommées) : une seule fois par id
        j = next((x for x in jobs if x['id'] == ident), None)
        if not j or fait.get('regen:' + ident): continue
        arch = os.path.join(T, 'avant_migration'); os.makedirs(arch, exist_ok=True)
        for pat in (f'brut/{ident}_s*', f'candidats/{ident}_s*', f'rejets/{ident}_s*', f'final/{ident}.png', f'final_hd/{ident}.png'):
            for x in glob.glob(os.path.join(T, pat)): shutil.move(x, os.path.join(arch, os.path.basename(x)))
        for x in glob.glob(os.path.join(T, 'gabarits', ident + '_gab*')): os.remove(x)
        if etat.get(ident): ecrit_json(os.path.join(arch, ident + '_etat_ancien.json'), etat[ident])
        j['prompt'] = SV.prompt_batiment(man[ident]['id'], man[ident].get('etages_visibles')); etat[ident] = dict(statut='a_faire', essais=[]); fait['regen:' + ident] = 1; chg = True
        journal(evt='regeneration', job=ident); print(f'{ident} : régénération demandée (prompt renforcé), statut a_faire', flush=True)
    if chg: ecrit_json(JOBS_F, jobs); ecrit_json(fait_f, fait)
    return chg


def cmd_run(a):
    os.makedirs(T, exist_ok=True); lock = open(LOCK_F, 'w')
    try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: print('Un orchestrateur tourne déjà (verrou travail/verrou.lock) : un seul FLUX à la fois.'); sys.exit(2)
    try: os.nice(10)
    except OSError: pass
    fixer_ref_E()
    for f in glob.glob(os.path.join(T, 'brut', '*.tmp.png')) + glob.glob(os.path.join(T, '*', '*.tmp.png')): os.remove(f)       # restes d'une coupure
    if os.path.exists(STOP_F) and not a.garde_stop: os.remove(STOP_F)
    jobs = lit_json(JOBS_F, None) or construire_jobs(); ecrit_json(JOBS_F, jobs); etat = lit_json(ETAT_F, {})
    if os.environ.get('U2_ROLE') != 'mac':          # Mac : état neuf et jobs reconstruits à chaque lancement (gabarits_v3 déjà en tête de `src`, prompts à jour) ; la migration (clé = date du fichier) re-réinitialiserait des ids terminés après un nouveau clonage
        if migrer_gabarits_v3(jobs, etat): ecrit_json(ETAT_F, etat)
        if migrer_gabarits(jobs, etat): ecrit_json(ETAT_F, etat)
    moteur = {'factice': moteur_factice, 'diffusers': moteur_diffusers, 'importe': moteur_importe}.get(a.moteur, moteur_mflux)
    qc_mode = 'strict' if a.qc in ('auto', 'strict') else 'mesure'       # BLOQUANT par défaut, pilote compris (audit du 29/12)
    if a.moteur == 'diffusers':           # textes de TOUS les jobs éligibles encodés d'abord (l'encodeur est libéré ensuite), puis le transformeur reste en mémoire
        elig = [j for j in jobs if eligible(j, etat, a)]
        elig = elig[:a.max] if a.max else elig
        pr = []
        for j in elig:
            pr.append(prompt_final(j, a.avec_ref_style and os.path.exists(os.path.join(T, 'choix', f"style_{j['famille']}.png"))))
        preparer_embeddings(pr)
    fini_tout = False; t_debut = time.time(); faits = 0; sec_mes = []; erreurs_moteur = 0; vus = set()          # vus : avec `importer`, une seule tentative par id et par appel
    journal(evt='debut', args=vars(a), qc_mode=qc_mode, style_version=SV.STYLE_VERSION)
    try:
        while not os.path.exists(STOP_F):
            if a.max and faits >= a.max: break
            if a.duree_max and (time.time() - t_debut) / 60 > a.duree_max: print('durée max atteinte'); break
            cand = [j for j in sorted(jobs, key=lambda j: (j['prio'], j['id'])) if eligible(j, etat, a) and not (getattr(a, 'une_fois', False) and j['id'] in vus)]
            if not cand: print('plus rien d\'éligible (voir `etat` : jobs en attente du héros ou sans gabarit)'); fini_tout = True; break
            j = cand[0]; vus.add(j['id']); e = etat.setdefault(j['id'], dict(statut='a_faire', essais=[])); n = len(e['essais'])
            if n >= len(j['seeds']): e['statut'] = 'a_revoir'; continue
            seed = j['seeds'][n]
            restant = [x for x in cand if True]; eta = sum(secondes(x, (sum(sec_mes) / len(sec_mes) / max(mpx(j), 0.1)) if sec_mes else S_PAR_MPX['mac']) for x in restant[:200]) / 3600
            print(f"[{time.strftime('%H:%M:%S')}] {j['id']} graine {seed} ({j['wh'][0]}x{j['wh'][1]}, {j['nrefs']} réf.) ; {len(cand)} jobs éligibles, ~{eta:.1f} h restantes", flush=True)
            try: r = tentative(j, seed, moteur, qc_mode, a.avec_ref_style)
            except KeyboardInterrupt: raise
            except Exception as ex: r = dict(seed=seed, ok=False, raisons=['exception ' + repr(ex)[:200]], secondes=0)
            e['essais'].append(r); faits += 1
            erreurs_moteur = erreurs_moteur + 1 if (not r.get('brut') and r.get('raisons', [''])[0].startswith(('moteur', 'exception'))) else 0
            if r.get('secondes'): sec_mes.append(r['secondes'])
            meta = preparer(j)
            if r['ok'] and r.get('differe'):
                e['statut'] = 'brut_ok'          # attend `decouper`
            elif r['ok'] and r.get('candidat'):
                from PIL import Image
                e['final'] = os.path.relpath(ecrit_final(j, Image.open(os.path.join(T, r['candidat'])), meta), T)
                e['statut'] = 'qc_mesure' if qc_mode == 'mesure' else 'ok'
                if j.get('heros'): e['statut'] = 'ok'; r['heros_ok'] = True
            elif len(e['essais']) >= len(j['seeds']) and r.get('brut'):
                bons = [x for x in e['essais'] if x.get('candidat')]
                if bons:
                    from PIL import Image
                    mx = min(bons, key=lambda x: len(x['raisons'])); e['rejet'] = os.path.relpath(ecrit_rejet(j, mx['seed'], Image.open(os.path.join(T, mx['candidat']))), T)
                e['statut'] = 'a_revoir'
            fixer_heros(j, e)
            if e.get('statut') in ('ok', 'a_revoir', 'qc_mesure'):
                for x in e['essais']:
                    c = x.pop('candidat', None)
                    if c and os.path.exists(os.path.join(T, c)): os.remove(os.path.join(T, c))
                compacter(j, e)
            print('   ', 'OK' if r['ok'] else 'REJET', f"{r.get('secondes')} s", '; '.join(r.get('raisons', []))[:240], flush=True)
            journal(evt='essai', job=j['id'], **{k: v for k, v in r.items() if k != 'mesures'}, mesures=r.get('mesures'))
            ecrit_json(ETAT_F, etat)
            if erreurs_moteur >= 3: print('3 erreurs moteur de suite : arrêt (voir journal.jsonl ; `env` vérifie mflux)'); break
    except KeyboardInterrupt:
        print('interrompu : l\'image en cours est abandonnée, relancer reprend ici'); journal(evt='interrompu')
    if a.moteur == 'diffusers':           # fin de tranche : embeddings de nos prompts supprimés (cache partagé : eux seuls)
        for j in jobs:
            if j['id'] in etat or (a.pilote and j['pilote']): supprimer_emb(j, a.avec_ref_style)
    ecrit_json(ETAT_F, etat); journal(evt='fin', faits=faits, minutes=round((time.time() - t_debut) / 60, 1)); print(f'{faits} image(s) en {(time.time() - t_debut) / 60:.1f} min')
    if fini_tout: sys.exit(3)          # code 3 : plus rien d'éligible (utilisé par lot.sh)


# ------------------------------------------------------------------------------------------------------------------------------ autres commandes
def cmd_etat(a):
    jobs = lit_json(JOBS_F, None) or construire_jobs(); etat = lit_json(ETAT_F, {}); import collections
    c = collections.Counter(); sec = []
    for j in jobs:
        e = etat.get(j['id']); s = e['statut'] if e else ('attente_heros' if j['attend'] and not all(os.path.exists(os.path.join(T, x)) for x in j['attend']) else ('sans_gabarit' if not resolu(j) else 'a_faire'))
        c[s] += 1
        if e: sec += [x['secondes'] for x in e['essais'] if x.get('secondes')]
    print(dict(c)); print(f'secondes moyennes mesurées : {sum(sec) / len(sec):.0f} s sur {len(sec)} image(s)' if sec else 'aucune mesure')
    for j in jobs:
        e = etat.get(j['id'])
        if e and e['statut'] in ('a_revoir',) or (e and e['essais'] and not e['essais'][-1]['ok']): print(' ', j['id'], e['statut'], e['essais'][-1].get('raisons', [])[:3])


def cmd_requalifier(a):
    """Rejoue contrôle + détourage + contrôle d'alpha sur les rendus bruts déjà produits (sans FLUX) ; final/ est RECONSTRUIT : seules les images conformes y restent, les autres vont dans rejets/."""
    import controle_geometrie as CG
    from PIL import Image
    jobs = {j['id']: j for j in (lit_json(JOBS_F, None) or construire_jobs())}; etat = lit_json(ETAT_F, {}); n = 0
    for ident, e in list(etat.items()):
        j = jobs.get(ident)
        if not j or (a.pilote and not j['pilote']):
            continue
        if e.get('statut') == 'gabarit_a_refaire': continue
        meta = preparer(j); ok_x = None
        for x in e['essais']:
            if not x.get('brut'): continue
            r = CG.controle(gab_paths(j)[1], os.path.join(T, x['brut']), j['qc']); hd, ra = finaliser(j, os.path.join(T, x['brut']), meta)
            r['mesures'].update(ra['mesures']); x.update(qc_ok=r['ok'] and ra['ok'], ok=r['ok'] and ra['ok'], raisons=r['raisons'] + ra['raisons'], mesures=r['mesures']); n += 1; x['_hd'] = hd
        bons = [x for x in e['essais'] if x.get('ok')]
        for f in (os.path.join(T, 'final', ident + '.png'), os.path.join(T, 'final_hd', ident + '.png')):
            if os.path.exists(f): os.remove(f)
        if bons:
            e['final'] = os.path.relpath(ecrit_final(j, bons[0].pop('_hd'), meta), T); e['statut'] = 'ok'
        else:
            vus = [x for x in e['essais'] if '_hd' in x]
            if vus: mx = min(vus, key=lambda x: len(x['raisons'])); e['rejet'] = os.path.relpath(ecrit_rejet(j, mx['seed'], mx['_hd']), T); e['statut'] = 'a_revoir'; e.pop('final', None)
        for x in e['essais']: x.pop('_hd', None)
        fixer_heros(j, e)
    ecrit_json(ETAT_F, etat); print(n, 'rendu(s) requalifié(s)')


def cmd_decouper(a):
    """Phase 2 des poses de vache : détourage BiRefNet + contrôle d'alpha des rendus bruts en attente (statut `brut_ok`). Échec : la graine suivante sera tentée par `run`, ou `a_revoir` s'il n'en reste pas."""
    from PIL import Image
    jobs = {j['id']: j for j in (lit_json(JOBS_F, None) or construire_jobs())}; etat = lit_json(ETAT_F, {}); n = 0
    for ident, e in etat.items():
        if e.get('statut') != 'brut_ok' or ident not in jobs: continue
        j = jobs[ident]; meta = preparer(j); x = e['essais'][-1]; hd, ra = finaliser(j, os.path.join(T, x['brut']), meta)
        x['mesures'].update(ra['mesures']); x['raisons'] = x['raisons'] + ra['raisons']; x['ok'] = x['qc_ok'] = x['ok'] and ra['ok']; x.pop('differe', None); n += 1
        if x['ok']: e['final'] = os.path.relpath(ecrit_final(j, hd, meta), T); e['statut'] = 'ok'
        elif len(e['essais']) >= len(j['seeds']): e['rejet'] = os.path.relpath(ecrit_rejet(j, x['seed'], hd), T); e['statut'] = 'a_revoir'
        else: e['statut'] = 'a_faire'; ecrit_rejet(j, x['seed'], hd)
        if e['statut'] in ('ok', 'a_revoir'): compacter(j, e)
        print(f"   decoupe {ident} : {e['statut']} {x['raisons']}", flush=True); ecrit_json(ETAT_F, etat); journal(evt='decoupe', job=ident, statut=e['statut'], raisons=x['raisons'])
    print(n, 'découpe(s)')


def cmd_accepter(a):
    """Décision HUMAINE sur un job `a_revoir` : le meilleur rendu rejeté (travail/rejets/) est copié dans final/ + final_hd/ (statut `ok_humain`, tracé au journal). À n'utiliser qu'après avoir regardé l'image."""
    from PIL import Image
    jobs = {j['id']: j for j in (lit_json(JOBS_F, None) or construire_jobs())}; etat = lit_json(ETAT_F, {})
    for ident in a.jobs:
        e = etat.get(ident)
        if not e or not e.get('rejet'): print('pas de rejet pour', ident); continue
        j = jobs[ident]; meta = preparer(j); e['final'] = os.path.relpath(ecrit_final(j, Image.open(os.path.join(T, e['rejet'])), meta), T); e['statut'] = 'ok_humain'
        journal(evt='accepte_par_humain', job=ident, raisons=e['essais'][-1].get('raisons')); print('accepté :', ident)
    ecrit_json(ETAT_F, etat)


def cmd_choisir(a):
    e = lit_json(ETAT_F, {}).get(a.job)
    if not e or not e['essais'] or not e['essais'][-1].get('brut'): print('rendu introuvable pour', a.job); sys.exit(1)
    src = os.path.join(T, e['essais'][-1]['brut']); dst = os.path.join(T, 'choix', 'heros_vache.png'); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy(src, dst + '.tmp'); os.replace(dst + '.tmp', dst)
    print('héros fixé :', dst, '(les poses et directions des vaches sont maintenant éligibles)')


def cmd_calibrer(a):
    import controle_geometrie as CG
    etat = lit_json(ETAT_F, {}); bons = a.bons.split(','); vals = {}
    jobs = {j['id']: j for j in (lit_json(JOBS_F, None) or construire_jobs())}
    for b in bons:
        e = etat.get(b)
        if not e: continue
        fam = jobs[b]['qc']
        for k, v in e['essais'][-1].get('mesures', {}).items():
            if isinstance(v, (int, float)): vals.setdefault(fam, {}).setdefault(k, []).append(v)
    out = {}
    for fam, d in vals.items():
        out[fam] = {}
        for k, L in d.items():
            if k not in CG.SEUILS.get(fam, {}): continue
            lo, hi = CG.SEUILS[fam][k]; m = 0.15 * (max(L) - min(L)) + 0.02 * (abs(max(L)) + 1e-9)
            out[fam][k] = [None if lo is None else round(min(L) - m, 3), None if hi is None else round(max(L) + m, 3)]
    ecrit_json(os.path.join(ICI, 'seuils_calibres.json'), out); print(json.dumps(out, indent=1)); print('écrit seuils_calibres.json (chargé automatiquement par controle_geometrie)')


def cmd_planche_finale(a):
    """travail/planche.png : planche-contact de TOUS les sprites bâtiments finaux (final_hd), groupés par famille/lot, bordure verte = ok, orange = ok_humain, rouge = a_revoir ; + travail/etat_familles.txt (ok / a_revoir par lot)."""
    from PIL import Image, ImageDraw
    jobs = lit_json(JOBS_F, None) or construire_jobs(); etat = lit_json(ETAT_F, {}); lots = {}
    for j in jobs:
        if j['famille'] != 'batiment': continue
        e = etat.get(j['id'], {}); lots.setdefault(j['lot'], []).append((j, e.get('statut', 'a_faire')))
    lignes = []; cell = 300; cols = 6; ordre = sorted(lots, key=lambda l: LOT_PRIO.get(l, 999)); tuiles = []
    for lot in ordre:
        st = {}
        for j, s in lots[lot]: st[s] = st.get(s, 0) + 1
        lignes.append(f"{lot} ({len(lots[lot])}) : " + ', '.join(f'{k} {v}' for k, v in sorted(st.items())) + ' | a_revoir : ' + (', '.join(j['id'] for j, s in lots[lot] if s == 'a_revoir') or '-'))
        for j, s in lots[lot]:
            p = os.path.join(T, 'final_hd', j['id'] + '.png')
            if s in ('ok', 'ok_humain') and os.path.exists(p): tuiles.append((lot, j['id'], s, p))
    open(os.path.join(T, 'etat_familles.txt'), 'w').write('\n'.join(lignes) + '\n'); print('\n'.join(lignes))
    if not tuiles: return
    rows = -(-len(tuiles) // cols); pl = Image.new('RGB', (cols * cell, rows * (cell + 16)), (40, 40, 44)); d = ImageDraw.Draw(pl)
    for k, (lot, ident, s, p) in enumerate(tuiles):
        im = Image.open(p).convert('RGBA'); bb = im.getbbox() or (0, 0) + im.size; im = im.crop(bb); sc = min((cell - 8) / im.width, (cell - 8) / im.height); im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))))
        x, y = (k % cols) * cell, (k // cols) * (cell + 16); b = Image.new('RGBA', (cell, cell), (205, 205, 205, 255)); b.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2)); pl.paste(b.convert('RGB'), (x, y + 16))
        d.text((x + 3, y + 2), f'{ident[4:]} [{lot}]' + (' *' if s == 'ok_humain' else ''), fill=(230, 230, 230))
    pl.save(os.path.join(T, 'planche.png.tmp.png')); os.replace(os.path.join(T, 'planche.png.tmp.png'), os.path.join(T, 'planche.png'))


def cmd_planche(a):
    from PIL import Image, ImageDraw
    jobs = lit_json(JOBS_F, None) or construire_jobs(); etat = lit_json(ETAT_F, {}); lignes = []
    for j in jobs:
        e = etat.get(j['id'])
        if not e or (a.pilote and not j['pilote']): continue
        for x in e['essais']:
            if x.get('brut'): lignes.append((j, x))
    if not lignes: print('rien à montrer'); return
    H = 360; rows = []
    for j, x in lignes:
        g, _ = gab_paths(j); ims = [Image.open(g).convert('RGB'), Image.open(os.path.join(T, x['brut'])).convert('RGB')]
        fin = os.path.join(T, 'final_hd', j['id'] + '.png')
        if os.path.exists(fin): f = Image.open(fin).convert('RGBA'); b = Image.new('RGB', f.size, (205, 205, 205)); b.paste(f, (0, 0), f); ims.append(b)
        ims = [i.resize((round(i.width * H / i.height), H), Image.LANCZOS) for i in ims]
        row = Image.new('RGB', (sum(i.width for i in ims) + 10 * len(ims), H + 20), (30, 32, 40)); xx = 0
        for i in ims: row.paste(i, (xx, 20)); xx += i.width + 10
        ImageDraw.Draw(row).text((4, 4), f"{j['id']} s{x['seed']} {x.get('secondes')} s  QC {'ok' if x.get('qc_ok') else 'REJET'}  {'; '.join(x.get('raisons', []))[:150]}", fill=(255, 255, 255)); rows.append(row)
    W = max(r.width for r in rows); pl = Image.new('RGB', (W, sum(r.height for r in rows)), (30, 32, 40)); y = 0
    for r in rows: pl.paste(r, (0, y)); y += r.height
    p = os.path.join(T, 'planche_pilote.png' if a.pilote else 'planche.png'); pl.save(p); print(p)


def cmd_env(a):
    ok = True
    for m in ('PIL', 'numpy', 'scipy'):
        try: __import__(m); print(m, 'ok')
        except ImportError: print(m, 'MANQUE : uv pip install --python .venv/bin/python', 'pillow' if m == 'PIL' else m); ok = False
    try: import rapidocr_onnxruntime; print('OCR rapidocr ok')
    except ImportError: print('OCR absent (repli heuristique) : uv pip install --python .venv/bin/python rapidocr-onnxruntime')
    try:
        import torch, diffusers, transformers; dev = os.environ.get('U2_DEVICE', 'cpu'); mps = torch.backends.mps.is_available()
        print(f'torch {torch.__version__}, diffusers {diffusers.__version__}, transformers {transformers.__version__} ; périphérique demandé {dev} ; MPS disponible : {mps}'); MOTEUR_DIFFUSERS_OK = not (dev == 'mps' and not mps)
        if dev == 'mps' and not mps: print('ERREUR : U2_DEVICE=mps mais MPS indisponible (macOS >= 13 et Python arm64 natif requis)')
    except ImportError: MOTEUR_DIFFUSERS_OK = False; print('torch / diffusers absents : moteur `diffusers` indisponible')
    exe = os.path.join(FA, '.venv', 'bin', 'mflux-generate-flux2-edit'); print('mflux', 'ok' if os.path.exists(exe) else f'MANQUE ({exe}) : lancer tools/factory_ai/install.sh'); ok &= os.path.exists(exe) or MOTEUR_DIFFUSERS_OK
    d = shutil.disk_usage(os.path.dirname(T) if os.path.isdir(os.path.dirname(T)) else '/'); print(f'disque libre : {d.free / 1e9:.0f} Go (besoin ~3 Go pour 250 images)')
    nb, nt = len(glob.glob(os.path.join(RENDUS_BAT[1], '*.png'))), len(glob.glob(os.path.join(RENDUS_TER[1], '*.png')))
    print('rendus Blender trouvés : bâtiments PNG', nb, '(sinon WebP du dépôt, 1x) ; terrain PNG', nt, '(sinon WebP du dépôt, 2x)'); print('vaches refs :', len(glob.glob(os.path.join(REFS_VACHES, 'gab_*.png'))), 'fichiers')
    sys.exit(0 if ok else 1)


def main():
    if 'diffusers' in sys.argv:           # allocateur jemalloc (voir moteur_diffusers.relance_jemalloc) : doit précéder l'import de torch
        sys.path.insert(0, FA); import moteur_diffusers; moteur_diffusers.relance_jemalloc()
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('env'); sp.add_parser('jobs'); sp.add_parser('etat')
    e = sp.add_parser('estime'); e.add_argument('--s-par-mpx', type=float); e.add_argument('--rejet', type=float, default=TAUX_REJET_PRIOR)
    r = sp.add_parser('run'); r.add_argument('--pilote', action='store_true'); r.add_argument('--famille'); r.add_argument('--lot'); r.add_argument('--ids'); r.add_argument('--max', type=int); r.add_argument('--duree-max', type=float, help='minutes')
    r.add_argument('--qc', choices=['auto', 'strict', 'mesure'], default='auto', help='auto : mesure seule au pilote, rejet automatique ensuite'); r.add_argument('--moteur', choices=['mflux', 'diffusers', 'factice', 'importe'], default='mflux', help='mflux = Mac ; diffusers = conteneur Linux CPU (moteur_diffusers.py, interpréteur /root/imggen/venv/bin/python)')
    r.add_argument('--options', action='store_true', help='inclut les jobs optionnels (caps miroirs rendus par FLUX)'); r.add_argument('--avec-ref-style', action='store_true', help='ajoute travail/choix/style_<famille>.png comme dernière référence'); r.add_argument('--garde-stop', action='store_true')
    sp.add_parser('decouper'); im = sp.add_parser('importer'); im.add_argument('dossier'); ac = sp.add_parser('accepter'); ac.add_argument('jobs', nargs='+')
    q = sp.add_parser('requalifier'); q.add_argument('--pilote', action='store_true')
    c = sp.add_parser('choisir'); c.add_argument('job'); k = sp.add_parser('calibrer'); k.add_argument('--bons', required=True)
    p = sp.add_parser('planche'); p.add_argument('--pilote', action='store_true'); sp.add_parser('planche_finale')
    a = ap.parse_args()
    {'planche_finale': cmd_planche_finale, 'env': cmd_env, 'jobs': cmd_jobs, 'etat': cmd_etat, 'estime': cmd_estime, 'run': cmd_run, 'choisir': cmd_choisir, 'requalifier': cmd_requalifier, 'decouper': cmd_decouper, 'importer': cmd_importer, 'accepter': cmd_accepter, 'calibrer': cmd_calibrer, 'planche': cmd_planche}[a.cmd](a)


if __name__ == '__main__':
    main()
