#!/usr/bin/env python3
"""Production en masse des sprites HD de l'usine avec mflux (FLUX.2 klein 4B) sur Mac Apple Silicon.

    .venv/bin/python batch.py --lot test            # 3 sprites d'essai
    .venv/bin/python batch.py --lot lot1            # les 29 sprites à gabarit
    .venv/bin/python batch.py --lot lot2 --limite 20
    .venv/bin/python batch.py --seul presse --forcer
    .venv/bin/python batch.py --planches            # assemble les planches d'ouvriers
    python3 batch.py --lot lot1 --simuler           # sans mflux : vérifie cadrage, ancres, planches

Chaîne par sprite : entrée (gabarit sur fond uni) -> mflux -> détourage -> recadrage sur l'ancre
-> ombre -> assets/factory_hd/<nom>.png + ombres/<nom>.png + ancres.json.
Reprise : un sprite déjà « ok » dans etat.json est sauté (sauf --forcer).

Moteur « diffusers » (PRODUCTEUR CLOUD : Linux, CPU, sans GPU ; voir AGENT.md) :
    python batch.py --moteur diffusers --lot test                      # 3 sprites (manifeste : test_cloud)
    python batch.py --moteur diffusers --lot plastiques --limite 20    # essais auto (3 seeds max), contrôle auto
    python batch.py --moteur diffusers --lot plastiques --candidats 3  # BOUCLE D'AMÉLIORATION : 3 seeds, pas de choix auto
    python batch.py --moteur diffusers --retenir bat_usine_plastique=143:8 --retenir ...   # finalise le candidat choisi (seed:note)
    python batch.py --moteur diffusers --seul X --tour 2 --candidats 3 # nouveau prompt (prompts_cloud.json, variante 2), seeds décalées
    python batch.py --moteur diffusers --retenir X=143 --raffiner      # passe de raffinement 1024 (expérimental)
"""
import argparse, json, os, shutil, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, '..', '..'))
GAB = os.path.join(RACINE, 'assets', 'factory')          # gabarits procéduraux (lot 1 d'origine)
GABV = os.path.join(ICI, 'gabarits')                      # gabarits exportés du dessin vectoriel du jeu (export_gabarits.js)
OUT = os.path.join(RACINE, 'assets', 'factory_hd')       # sortie
TRAV = os.path.join(ICI, 'travail')                      # fichiers intermédiaires (non versionnés)
STYLE = os.path.join(ICI, 'style')                       # références de style validées (versionnées)
CFG = json.load(open(os.path.join(ICI, 'config.json')))
MAN = json.load(open(os.path.join(ICI, 'manifest.json')))
ETAT_F = os.path.join(ICI, 'etat.json')
FOND = (205, 205, 205)


def gab_png(nom, sous=''):
    """Chemin d'un gabarit : assets/factory (lot 1) puis tools/factory_ai/gabarits (export vectoriel)."""
    for d in (GAB, GABV):
        p = os.path.join(d, sous, nom + '.png')
        if os.path.exists(p):
            return p
    return os.path.join(GAB, sous, nom + '.png')


def charge(p, defaut):
    return json.load(open(p)) if os.path.exists(p) else defaut


def ecrit(p, o):
    json.dump(o, open(p, 'w'), indent=1, ensure_ascii=False)


def mkdir_pour(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)


def out_of(sp):
    """Dossier de sortie d'un sprite : assets/<sortie> pour le manifeste cloud (factory_hd_cloud, phase2_hd_cloud), sinon factory_hd."""
    return os.path.join(RACINE, 'assets', sp['sortie']) if sp.get('sortie') else OUT


_ANC = {}


def ancres_de(d):
    if d not in _ANC:
        _ANC[d] = charge(os.path.join(d, 'ancres.json'), {})
    return _ANC[d]


def sauve_ancres():
    for d, a in _ANC.items():
        os.makedirs(d, exist_ok=True)
        ecrit(os.path.join(d, 'ancres.json'), a)


def sauve_png(img, p):
    """PNG en palette (config png_couleurs) pour limiter le poids embarqué dans city.html."""
    mkdir_pour(p)
    n = CFG.get('png_couleurs', 0)
    if n and img.mode == 'RGBA':
        img = img.quantize(colors=n, method=Image.Quantize.FASTOCTREE)
    img.save(p, optimize=True)
    return os.path.getsize(p)


def bbox_alpha(im, seuil=12):
    a = np.asarray(im.getchannel('A'))
    ys, xs = np.where(a > seuil)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


# ---------------------------------------------------------------- entrée
def prepare_entree(sp):
    """Pose le gabarit, agrandi, au centre d'un carré à fond uni."""
    T = CFG['taille']
    g = Image.open(gab_png(sp['gabarit'])).convert('RGBA')
    g = g.crop(bbox_alpha(g))
    k = (T * 0.8) / max(g.size)
    g = g.resize((max(1, round(g.width * k)), max(1, round(g.height * k))), Image.LANCZOS)
    fond = Image.new('RGBA', (T, T), FOND + (255,))
    fond.alpha_composite(g, ((T - g.width) // 2, (T - g.height) // 2))
    p = os.path.join(TRAV, 'entree', sp['nom'] + '.png')
    mkdir_pour(p)
    fond.convert('RGB').save(p)
    return p


def refs_style(maxi=2):
    if not os.path.isdir(STYLE):
        return []
    return [os.path.join(STYLE, f) for f in sorted(os.listdir(STYLE)) if f.endswith('.png')][:maxi]


PROMPTS_CLOUD = charge(os.path.join(ICI, 'prompts_cloud.json'), {})   # {nom: [sujet du tour 1, sujet du tour 2, ...]} (boucle d'amélioration)


def sujet_du_tour(sp, tour=0):
    """tour 0 : sujet du manifeste ; tour N : variante N de prompts_cloud.json (la dernière disponible si N la dépasse)."""
    v = PROMPTS_CLOUD.get(sp['nom'], [])
    return v[min(tour, len(v)) - 1] if tour and v else sp['sujet']


def prompt_pour(sp, tour=0, libre_sans_ref=False):
    style = CFG['style'].format(fond=CFG['fond'])
    sujet = sujet_du_tour(sp, tour)
    tete = CFG['consigne_gabarit'] if sp['gabarit'] else (CFG['consigne_libre'] if (refs_style() and not libre_sans_ref) else '')
    if sp.get('texture_sol'):          # texture plane : ni vue iso ni « objet isolé » de la config
        return sujet
    return tete.format(sujet=sujet) + (sujet + ', ' if not tete else '') + style


# ---------------------------------------------------------------- génération
def mflux(sp, seed, brut):
    exe = os.path.join(ICI, '.venv', 'bin')
    refs = [prepare_entree(sp)] if sp['gabarit'] else refs_style()   # la référence de style ne sert qu'aux sprites sans gabarit
    base = ['--model', CFG['modele'], '--prompt', prompt_pour(sp), '--steps', str(CFG['steps']),
            '--seed', str(seed), '--output', brut]
    opt = ['--width', str(sp.get('gen_w', CFG['taille'])), '--height', str(sp.get('gen_h', CFG['taille'])), '-q', str(CFG['quantize'])]
    if refs:
        cmd = [os.path.join(exe, 'mflux-generate-flux2-edit')] + base + ['--image-paths'] + refs
    else:
        cmd = [os.path.join(exe, 'mflux-generate-flux2')] + base
    # Les options facultatives sont retirées une à une si cette version de mflux les refuse.
    for essai in (opt, opt[:4], []):
        r = subprocess.run(cmd + essai, capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(brut):
            return True, ''
        if 'unrecognized arguments' not in r.stderr and 'invalid choice' not in r.stderr:
            break
    return False, (r.stderr or r.stdout)[-1500:]


# ---------------------------------------------------------------- détourage
def detoure_cle(im, tol=26):
    """Repli sans rembg : supprime le fond uni relié aux bords."""
    rgb = np.asarray(im.convert('RGB')).astype(int)
    bord = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    ref = np.median(bord, axis=0)
    proche = (np.abs(rgb - ref).max(axis=2) < tol)
    m = Image.new('L', (rgb.shape[1], rgb.shape[0]))
    m.putdata((proche * 255).astype('uint8').ravel().tolist())
    w, h = m.size
    for x in range(0, w, 8):
        for y in (0, h - 1):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 128)
    for y in range(0, h, 8):
        for x in (0, w - 1):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 128)
    a = Image.fromarray(((np.asarray(m) != 128) * 255).astype('uint8'))
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    out = im.convert('RGBA')
    out.putalpha(a)
    return out


def retire_ombre(dec, rgb_origine):
    """Enlève l'ombre portée au sol qui reste collée à l'objet après le détourage.
    Un pixel est « ombre » s'il a la teinte du fond en plus sombre (gris neutre, 45 à 97 % du fond). On ne retire que les
    plages d'ombre minces, en bordure du silhouette (au moins 70 % de leurs pixels à moins de 10 px du vide) : une dalle
    ou une pièce grise pleine, qui a de la profondeur, est conservée."""
    try:
        from scipy import ndimage as ndi
    except Exception:
        return dec
    rgb = np.asarray(rgb_origine.convert('RGB')).astype(float)
    bord = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    fond = np.median(bord, axis=0)
    rapport = rgb / np.maximum(fond, 1)
    lum = rapport.mean(axis=2)
    neutre = (rapport.max(axis=2) - rapport.min(axis=2)) < 0.07
    g = rgb.mean(axis=2)
    texture = np.sqrt(np.maximum(ndi.uniform_filter(g * g, 3) - ndi.uniform_filter(g, 3) ** 2, 0))
    pas_de_texture = texture < 3.5
    a = np.asarray(dec.getchannel('A')).astype(float)
    plein = a > 12
    ombre = plein & neutre & (lum > 0.45) & (lum < 0.97) & pas_de_texture
    if not ombre.any():
        return dec
    dist = ndi.distance_transform_edt(plein)           # distance au vide
    lab, n = ndi.label(ombre)
    retire = np.zeros_like(plein)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() >= 40 and (dist[m] <= 10).mean() >= 0.7:
            retire |= m
    if not retire.any():
        return dec
    retire = ndi.binary_dilation(retire, iterations=1)
    a2 = a.copy()
    a2[retire] = 0
    a2 = ndi.gaussian_filter(a2, 0.6)
    out = dec.copy()
    out.putalpha(Image.fromarray(np.clip(a2, 0, 255).astype('uint8')))
    print(f'   ombre au sol retirée : {int(retire.sum())} px')
    return out


def detoure(im, simuler):
    dec = None
    if not simuler:
        try:
            from rembg import remove, new_session
            global _SESSION                              # BiRefNet (licence MIT) ; le modèle par défaut de rembg, BRIA RMBG, est réservé à l'usage non commercial
            if '_SESSION' not in globals():
                try:                                     # sans « arena » mémoire : 8 Go de pic au lieu de 13 Go+ (mesuré sur CPU)
                    import onnxruntime as ort
                    so = ort.SessionOptions()
                    so.enable_cpu_mem_arena = False
                    so.enable_mem_pattern = False
                    _SESSION = new_session(CFG.get('detourage', 'birefnet-general'), sess_opts=so)
                except TypeError:
                    _SESSION = new_session(CFG.get('detourage', 'birefnet-general'))
            dec = remove(im, session=_SESSION).convert('RGBA')
        except Exception as e:                      # rembg absent ou en échec : repli
            print('   (rembg indisponible, repli sur la clé de fond :', str(e)[:80], ')')
    if dec is None:
        dec = detoure_cle(im)
    if CFG.get('_retire_ombre') and not simuler:
        dec = retire_ombre(dec, im)
    return dec


def controle(decoupe, T):
    """Refuse un rendu vide, plein cadre ou coupé par le bord."""
    bb = bbox_alpha(decoupe)
    if bb is None:
        return 'vide'
    a = np.asarray(decoupe.getchannel('A')) > 12
    part = a.mean()
    if part < 0.02:
        return f'objet trop petit ({part:.1%})'
    if part > 0.85:
        return f'fond non retiré ({part:.1%})'
    Wd, Hd = decoupe.size
    if bb[0] <= 1 or bb[1] <= 1 or bb[2] >= Wd - 1 or bb[3] >= Hd - 1:
        return 'objet coupé par le bord'
    return None


# ---------------------------------------------------------------- cadrage, ancre, ombre
def ombre_auto(spr, ancre, court=False):
    """Ombre portée vers le bas-droite déduite de la silhouette (sprites sans gabarit). court=True : ombre courte et douce (personnages 128 px de large)."""
    a = spr.getchannel('A')
    w, h = a.size
    k = 0.30 if court else 0.42
    hh = max(1, round(h * k))
    plat = a.resize((w, hh), Image.BILINEAR)
    marge = round(h * (0.2 if court else 0.45))
    toile = Image.new('L', (w + marge, h), 0)
    cis = plat.transform((w + marge, hh), Image.AFFINE, (1, 0.55 if court else 0.95, -marge * (0.55 if court else 0.98), 0, 1, 0), Image.BILINEAR)
    toile.paste(cis, (0, ancre[1] - hh + 4))
    toile = toile.crop((0, 0, w, h)).filter(ImageFilter.GaussianBlur(3))
    z = np.zeros((h, w), 'uint8')
    return Image.fromarray(np.dstack([z, z, z, (np.asarray(toile) * 0.42).astype('uint8')]), 'RGBA')



def allonger(obj, cible):
    """Allonge le fût d'une tour : répète une tranche d'étages (alignée sur la période des étages) jusqu'à la hauteur cible."""
    h0 = obj.height
    if cible <= h0 + 4:
        return obj
    a = np.asarray(obj).astype(float)
    al = a[..., 3] > 128
    ys0, ys1 = int(h0 * 0.32), int(h0 * 0.52)
    cols = np.nonzero(al[ys0:ys1].all(axis=0))[0]
    cx = int(np.median(cols)) if len(cols) else obj.width // 2
    lo, hi = max(0, cx - 12), min(obj.width, cx + 12)
    prof = a[ys0:ys1, lo:hi, :3].mean(axis=(1, 2)); prof = prof - prof.mean()
    best, per = -1, 0
    for lag in range(8, min(90, len(prof) // 2)):
        c = float(np.dot(prof[:-lag], prof[lag:]) / (np.linalg.norm(prof[:-lag]) * np.linalg.norm(prof[lag:]) + 1e-9))
        if c > best:
            best, per = c, lag
    if per == 0:
        per = 40
    k = max(1, round(160 / per)); band = per * k
    ya = ys0; yb = ya + band
    extra = cible - h0
    reps = [a[ya + (i % band)] for i in range(extra)]
    out = np.concatenate([a[:yb], np.array(reps), a[yb:]], axis=0)
    print(f'   allonger : période {per}px (corr {best:.2f}), +{extra}px', flush=True)
    return Image.fromarray(out.astype('uint8'), 'RGBA')

def cadre(sp, decoupe, ancres_gab):
    obj = decoupe.crop(bbox_alpha(decoupe))
    if sp['gabarit']:
        ref = Image.open(gab_png(sp['gabarit'])).convert('RGBA')
        bb = bbox_alpha(ref)
        k = (bb[2] - bb[0]) / obj.width
        obj = obj.resize((bb[2] - bb[0], max(1, round(obj.height * k))), Image.LANCZOS)
        haut = max(0, obj.height - (bb[3] - bb[1]))          # si le rendu est plus haut, on agrandit vers le haut
        spr = Image.new('RGBA', (ref.width, ref.height + haut), (0, 0, 0, 0))
        spr.alpha_composite(obj, (bb[0], bb[3] + haut - obj.height))
        info = dict(ancres_gab.get(sp['gabarit'] + '.png', {}))
        info.update(largeur=spr.width, hauteur=spr.height, ancre_y=info.get('ancre_y', bb[3]) + haut)
        omb = Image.new('RGBA', spr.size, (0, 0, 0, 0))
        po = gab_png(sp['gabarit'], 'ombres')
        if os.path.exists(po):
            omb.alpha_composite(Image.open(po).convert('RGBA'), (0, haut))
        else:                                                   # gabarit vectoriel : pas d'ombre dessinée, on la déduit de la silhouette
            omb = ombre_auto(spr, (int(info.get('ancre_x', spr.width // 2)), int(info['ancre_y'])))
        return spr, omb, info
    if sp.get('ref'):                                         # cloud : même canevas et même ancre que le sprite d'origine (assets/phase2_hd, factory_hd...)
        refp = os.path.join(RACINE, sp['ref'])
        ref = Image.open(refp).convert('RGBA')
        bb = bbox_alpha(ref)
        k = (bb[2] - bb[0]) * sp.get('facteur_largeur', 1.0) / obj.width
        w = max(1, min(ref.width - 2, round(obj.width * k)))   # jamais plus large que le canevas d'origine
        k = w / obj.width
        obj = obj.resize((w, max(1, round(obj.height * k))), Image.LANCZOS)
        haut = max(0, obj.height - (bb[3] - bb[1]))
        spr = Image.new('RGBA', (ref.width, ref.height + haut), (0, 0, 0, 0))
        spr.alpha_composite(obj, (max(0, min(ref.width - w, bb[0] + (bb[2] - bb[0] - w) // 2)), bb[3] + haut - obj.height))
        info = dict(charge(os.path.join(os.path.dirname(refp), 'ancres.json'), {}).get(os.path.basename(refp), {}))
        info.pop('bbox', None)
        info.update(largeur=spr.width, hauteur=spr.height, ancre_y=info.get('ancre_y', bb[3]) + haut, source='cloud (diffusers)')
        info.setdefault('ancre_x', ref.width // 2)
        return spr, ombre_auto(spr, (int(info['ancre_x']), int(info['ancre_y']))), info
    L = sp['largeur']
    if sp.get('ajuster') == 'hauteur':
        k = sp['contenu_px'] / obj.height
    else:
        k = sp['contenu_px'] / obj.width
    obj = obj.resize((max(1, round(obj.width * k)), max(1, round(obj.height * k))), Image.LANCZOS)
    if sp.get('hauteur_objet'):
        obj = allonger(obj, sp['hauteur_objet'])
    H = sp.get('hauteur') or obj.height + 3 + max(14, round(obj.height * 0.2))
    bas = (H - 24) if sp.get('hauteur') else obj.height + 3
    spr = Image.new('RGBA', (L, H), (0, 0, 0, 0))
    spr.alpha_composite(obj, ((L - obj.width) // 2, max(0, bas - obj.height)))
    ancre = (L // 2, bas)
    info = {'largeur': L, 'hauteur': H, 'ancre_x': ancre[0], 'ancre_y': ancre[1], 'echelle_px_par_m': sp['echelle_px_par_m']}
    return spr, ombre_auto(spr, ancre, court=(L <= 128)), info


# ---------------------------------------------------------------- planches et aperçus
def planches(ancres):
    for nom, poses in MAN.get('planches', {}).items():
        fichiers = [os.path.join(OUT, p + '.png') for p in poses]
        if not all(os.path.exists(f) for f in fichiers):
            continue
        for sous in ('', 'ombres'):
            S = Image.new('RGBA', (128 * len(poses), 200), (0, 0, 0, 0))
            for i, p in enumerate(poses):
                S.paste(Image.open(os.path.join(OUT, sous, p + '.png')).convert('RGBA'), (128 * i, 0))
            sauve_png(S, os.path.join(OUT, sous, nom + '.png'))
        a = ancres[poses[0] + '.png']
        ancres[nom + '.png'] = {'largeur': 128 * len(poses), 'hauteur': 200, 'ancre_x': a['ancre_x'], 'ancre_y': a['ancre_y'],
                                'planche': f'{len(poses)} vignettes de 128x200 : marche, porte_carton, machine, debout', 'ancre': 'par vignette'}
        print('planche', nom)


def apercu(noms, chemin, cols=5):
    """Planche de contrôle : à gauche le gabarit (s'il existe), à droite le rendu, sur fond vert."""
    cw, ch = 560, 330
    cols = max(1, min(cols, len(noms)))
    rows = (len(noms) + cols - 1) // cols
    im = Image.new('RGBA', (cols * cw, rows * ch), (120, 150, 110, 255))
    d = ImageDraw.Draw(im)
    par_nom = {s['nom']: s for s in MAN['sprites']}

    def pose(p, x, y, po=None, L=275):
        s = Image.open(p).convert('RGBA')
        k = min(1.0, (L - 5) / s.width, 290 / s.height)
        t = (max(1, round(s.width * k)), max(1, round(s.height * k)))
        if po and os.path.exists(po):
            im.alpha_composite(Image.open(po).convert('RGBA').resize(t, Image.LANCZOS), (x + (L - t[0]) // 2, y + ch - 18 - t[1]))
        im.alpha_composite(s.resize(t, Image.LANCZOS), (x + (L - t[0]) // 2, y + ch - 18 - t[1]))

    for i, nom in enumerate(noms):
        x, y = (i % cols) * cw, (i // cols) * ch
        gab = par_nom[nom]['gabarit']
        if gab:
            pose(gab_png(gab), x, y)
            pose(os.path.join(out_of(par_nom[nom]), nom + '.png'), x + 280, y, os.path.join(out_of(par_nom[nom]), 'ombres', nom + '.png'))
        else:                                                   # sans gabarit : rendu seul, centré, plus grand
            pose(os.path.join(out_of(par_nom[nom]), nom + '.png'), x, y, os.path.join(out_of(par_nom[nom]), 'ombres', nom + '.png'), L=cw)
        d.text((x + 6, y + 4), nom, fill=(255, 255, 255))
        d.line([(x, y), (x, y + ch)], fill=(90, 115, 85))
    mkdir_pour(chemin)
    im.convert('RGB').save(chemin)
    print('aperçu ->', os.path.relpath(chemin, RACINE))


# ---------------------------------------------------------------- boucle
def ollama_residents():
    if not shutil.which('ollama'):
        return []
    r = subprocess.run(['ollama', 'ps'], capture_output=True, text=True)
    return [l.split()[0] for l in r.stdout.strip().splitlines()[1:] if l.strip()]


# ---------------------------------------------------------------- moteur diffusers (PRODUCTEUR CLOUD)
CAND = os.path.join(TRAV, 'cand')


def seeds_pour(sp, n, tour):
    return [CFG['seed'] + tour * 1000 + k * 101 for k in range(n)]


def taille_gen(sp, a):
    w, h = sp.get('gen_w', CFG['taille']), sp.get('gen_h', CFG['taille'])
    if a.taille:
        k = a.taille / max(w, h)
        w, h = round(w * k / 16) * 16, round(h * k / 16) * 16
    return w, h


SUFFIXE_TAILLE = ''     # '_1024' quand --taille 1024 : les rendus 1024 ne se mélangent pas avec les rendus 768


def chemin_brut(nom, seed, tour=0, suffixe=''):
    suffixe = SUFFIXE_TAILLE + suffixe
    return os.path.join(TRAV, 'brut', f'{nom}__{seed}{suffixe}.png')


def genere_brut(P, sp, seed, tour, a, etat, echelle=1.0):
    """Génère (ou relit) le rendu brut d'un sprite pour une seed ; journalise les secondes dans etat.json.
    echelle < 1 : APERÇU (taille et gabarit réduits, fichier `..._apercuNNN.png`), sert seulement à filtrer les candidats avant le rendu pleine qualité."""
    brut = chemin_brut(sp['nom'], seed, suffixe=(f'_apercu{echelle:g}' if echelle < 1 else ''))
    if os.path.exists(brut) and not a.forcer:
        return brut
    w, h = taille_gen(sp, a)
    prompt = prompt_pour(sp, tour, libre_sans_ref=True)
    ref = Image.open(prepare_entree(sp)) if sp['gabarit'] else None
    if echelle < 1:
        w, h = max(128, round(w * echelle / 16) * 16), max(128, round(h * echelle / 16) * 16)
        if ref is not None:
            ref = ref.resize((max(128, round(ref.width * echelle / 16) * 16), max(128, round(ref.height * echelle / 16) * 16)), Image.LANCZOS)
    t0 = time.time()
    img = P.generer(prompt, seed, w, h, image=ref)
    sec = round(time.time() - t0, 1)
    mkdir_pour(brut)
    img.save(brut)
    j = etat.setdefault(sp['nom'], {}).setdefault('generations', {})
    j[str(seed) + ('_apercu' if echelle < 1 else '')] = {'secondes': sec, 'taille': f'{w}x{h}', 'mode': 'edition' if ref else 'texte', 'tour': tour, 'pic_ram_mo': P.pic}
    print(f'   {sp["nom"]} seed {seed} : {sec:.0f} s ({w}x{h}{" aperçu" if echelle < 1 else ""}, {"édition" if ref else "texte"}, pic RAM {P.pic} Mo)', flush=True)
    return brut


def planche_candidats(nom, seeds, chemin, notes=None):
    """Planche de choix : les candidats bruts côte à côte (512 px de large chacun), seed écrite en haut."""
    ims = [(s, Image.open(chemin_brut(nom, s)).convert('RGB')) for s in seeds if os.path.exists(chemin_brut(nom, s))]
    if not ims:
        return
    T = 512
    feuille = Image.new('RGB', (T * len(ims), T + 18), (30, 30, 30))
    d = ImageDraw.Draw(feuille)
    for i, (s, im) in enumerate(ims):
        feuille.paste(im.resize((T, round(T * im.height / im.width))) if im.width >= im.height else im.resize((round(T * im.width / im.height), T)), (i * T, 18))
        d.text((i * T + 6, 3), f'{nom}  seed {s}', fill=(255, 255, 255))
    mkdir_pour(chemin)
    feuille.save(chemin)
    print('   planche de choix ->', os.path.relpath(chemin, RACINE))


def fragmente(dec, sp):
    """Refuse un détourage en morceaux : la plus grande plage opaque doit porter 88 % de l'opacité (sauf sprite marqué `multi`)."""
    if sp.get('multi'):
        return None
    try:
        from scipy import ndimage as ndi
    except Exception:
        return None
    a = np.asarray(dec.getchannel('A')) > 12
    lab, n = ndi.label(ndi.binary_dilation(a, iterations=6))
    if n <= 1:
        return None
    tailles = np.bincount(lab.ravel())[1:]
    part = tailles.max() / tailles.sum()
    return f'détourage en morceaux ({part:.0%} dans la plus grande plage)' if part < 0.88 else None


def score_brut(chemin):
    """Note automatique d'un rendu brut (sans détourage) : détail (gradient moyen dans l'objet), cadrage, pas de plein cadre."""
    im = np.asarray(Image.open(chemin).convert('RGB')).astype(float)
    bord = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
    fond = np.median(bord, axis=0)
    m = np.abs(im - fond).max(axis=2) > 30
    cov = m.mean()
    g = im.mean(axis=2)
    gy, gx = np.gradient(g)
    grad = np.hypot(gx, gy)
    detail = float(grad[m].mean()) if m.any() else 0.0
    touche = float(m[0].mean() + m[-1].mean() + m[:, 0].mean() + m[:, -1].mean())
    pen = (60 if cov < 0.04 or cov > 0.75 else 0) + 80 * touche
    return round(detail * 10 - pen, 1)


def sauve_precedent(sp):
    """Avant d'écrire un sprite, copie la version déjà présente dans travail/prev/ (jamais perdre une meilleure version : voir restaure_precedent.py)."""
    sortie = out_of(sp)
    for sous in ('', 'ombres'):
        p = os.path.join(sortie, sous, sp['nom'] + '.png')
        if os.path.exists(p):
            d = os.path.join(TRAV, 'prev', sp['sortie'] if sp.get('sortie') else 'factory_hd', sous)
            os.makedirs(d, exist_ok=True)
            shutil.copy(p, os.path.join(d, f"{sp['nom']}__{time.strftime('%H%M%S')}.png"))


def spr_planche(dec, sp):
    """Planche d'ouvriers : sépare les N silhouettes (de gauche à droite), les met à la même échelle et les range en vignettes 128x200
    (même contrat que les planches du Mac : marche, porte_carton, machine, debout ; ancre par vignette 48,155)."""
    from scipy import ndimage as ndi
    n = sp['planche']
    a = np.asarray(dec.getchannel('A')) > 12
    lab, nn = ndi.label(ndi.binary_dilation(a, iterations=8))
    if nn < n:
        return None, f'{nn} silhouettes au lieu de {n}'
    tail = np.bincount(lab.ravel())[1:]
    gros = np.argsort(tail)[::-1][:n] + 1
    if tail[gros - 1].min() < 0.25 * tail[gros - 1].max():
        return None, 'silhouette trop petite ou fusionnée'
    cx = {int(l): ndi.center_of_mass(lab == l)[1] for l in gros}
    ordre = sorted(gros, key=lambda l: cx[int(l)])
    H, W = sp.get('vignette', (200, 128))
    spr = Image.new('RGBA', (W * n, H), (0, 0, 0, 0))
    omb = Image.new('RGBA', (W * n, H), (0, 0, 0, 0))
    haut = sp.get('hauteurs', [158] * n)
    for i, l in enumerate(ordre):
        m = (ndi.binary_dilation(lab == l, iterations=8))
        piece = Image.fromarray((np.asarray(dec) * m[..., None]).astype('uint8'), 'RGBA')
        piece = piece.crop(bbox_alpha(piece))
        k = haut[i] / piece.height
        piece = piece.resize((max(1, round(piece.width * k)), haut[i]), Image.LANCZOS)
        if piece.width > W - 4:
            piece = piece.resize((W - 4, max(1, round(piece.height * (W - 4) / piece.width))), Image.LANCZOS)
        v = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        v.alpha_composite(piece, (max(0, min(W - piece.width, sp.get('ancre_x', 48) - piece.width // 2)), sp.get('pied', 163) - piece.height))
        spr.alpha_composite(v, (i * W, 0))
        omb.alpha_composite(ombre_auto(v, (sp.get('ancre_x', 48), sp.get('ancre_y', 155)), court=True), (i * W, 0))
    return (spr, omb, {'largeur': W * n, 'hauteur': H, 'ancre_x': sp.get('ancre_x', 48), 'ancre_y': sp.get('ancre_y', 155),
                       'planche': f'{n} vignettes de {W}x{H} : ' + sp.get('poses', 'marche, porte_carton, machine, debout'), 'ancre': 'par vignette',
                       'source': 'cloud (diffusers)'}), None


def spr_planche_separee(dec, sp):
    """Planche d'animaux : N silhouettes (gauche -> droite) enregistrées une par une (<nom>_1.png ... <nom>_N.png, sans sol, ancre aux pieds, ombre) + <nom>.png = les N poses côte à côte.
    Échelle commune : la largeur moyenne des poses vaut sp['larg_px'] ; les poses gardent leurs proportions relatives."""
    from scipy import ndimage as ndi
    n = sp['planche']
    a = np.asarray(dec.getchannel('A')) > 12
    lab, nn = ndi.label(ndi.binary_dilation(a, iterations=6))
    if nn < n:
        return None, f'{nn} silhouettes au lieu de {n}'
    tail = np.bincount(lab.ravel())[1:]
    gros = np.argsort(tail)[::-1][:n] + 1
    if tail[gros - 1].min() < 0.2 * tail[gros - 1].max():
        return None, 'silhouette trop petite ou fusionnée'
    ordre = sorted(gros, key=lambda l: ndi.center_of_mass(lab == l)[1])
    pieces = []
    for l in ordre:
        m = ndi.binary_dilation(lab == l, iterations=6)
        p = Image.fromarray((np.asarray(dec) * m[..., None]).astype('uint8'), 'RGBA')
        pieces.append(p.crop(bbox_alpha(p)))
    k = sp.get('larg_px', 128) / (sum(p.width for p in pieces) / len(pieces))
    pieces = [p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS) for p in pieces]
    sorties = []
    for i, p in enumerate(pieces):
        W, H = p.width + 12, p.height + 12
        v = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        v.alpha_composite(p, (6, 4))
        pied = H - 8 - round(p.height * 0.04)
        sorties.append((f'{sp["nom"]}_{i + 1}', v, ombre_auto(v, (W // 2, pied), court=True),
                        {'largeur': W, 'hauteur': H, 'ancre_x': W // 2, 'ancre_y': pied, 'echelle_px_par_m': sp.get('echelle_px_par_m', 64.0),
                         'longueur_reelle_m': sp.get('longueur_m'), 'pose': sp.get('poses_noms', ['debout', 'marche', 'pose3', 'pose4'])[i], 'source': 'cloud (diffusers)'}))
    H = max(s[1].height for s in sorties)
    feuille = Image.new('RGBA', (sum(s[1].width for s in sorties), H), (0, 0, 0, 0))
    ofeuille = Image.new('RGBA', feuille.size, (0, 0, 0, 0))
    x = 0
    for _, v, o, _ in sorties:
        feuille.alpha_composite(v, (x, H - v.height)); ofeuille.alpha_composite(o, (x, H - v.height)); x += v.width
    return sorties, feuille, ofeuille


def spr_texture(brut, sp):
    """Tuile de sol : texture plane vue du dessus, rendue sans bord (fondu par décalage), puis couchée en losange 256x128 (2x2 cases du jeu)."""
    im = Image.open(brut).convert('RGB')
    S = min(im.size)
    im = im.crop(((im.width - S) // 2, (im.height - S) // 2, (im.width + S) // 2, (im.height + S) // 2)).resize((512, 512), Image.LANCZOS)
    t = np.asarray(im).astype(float)
    h = 256
    w = np.clip(1 - np.abs(np.arange(512) - 256) / 256.0, 0, 1)    # 1 au centre, 0 aux bords
    wx = w[None, :, None]
    t = t * wx + np.roll(t, h, axis=1) * (1 - wx)
    wy = w[:, None, None]
    t = t * wy + np.roll(t, h, axis=0) * (1 - wy)
    tex = Image.fromarray(np.clip(t, 0, 255).astype('uint8')).resize((sp.get('tex_px', 512), sp.get('tex_px', 512)), Image.LANCZOS)
    # sol vu en iso 2:1 : u (vers le bas-droite), v (vers le bas-gauche) -> x = 128 + 128 (u - v), y = 64 (u + v), sur-échantillonné x2
    SS = 2
    W2, H2 = 256 * SS, 128 * SS
    n = tex.width
    ys, xs = np.mgrid[0:H2, 0:W2]
    u = (ys / (64.0 * SS) + (xs - 128.0 * SS) / (128.0 * SS)) / 2
    v = (ys / (64.0 * SS) - (xs - 128.0 * SS) / (128.0 * SS)) / 2
    mask = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    ti = np.asarray(tex)
    uu = np.clip((u * (n - 1)).round().astype(int), 0, n - 1)
    vv = np.clip((v * (n - 1)).round().astype(int), 0, n - 1)
    rgb = ti[vv, uu]
    rgba = np.dstack([rgb, (mask * 255).astype('uint8')])
    spr = Image.fromarray(rgba, 'RGBA').resize((256, 128), Image.LANCZOS)
    omb = Image.new('RGBA', spr.size, (0, 0, 0, 0))
    return spr, omb, {'largeur': 256, 'hauteur': 128, 'ancre_x': 128, 'ancre_y': 128, 'echelle_px_par_m': 64.0, 'source': 'cloud (diffusers, texture couchée en losange)'}


def finalise(sp, brut, seed, ancres, ancres_gab, etat, essai, t0, extra=None):
    """Détourage + ombre au sol retirée + contrôle + cadrage + écriture du contrat (png palette, ombre, ancre)."""
    nom = sp['nom']
    im = Image.open(brut)
    if sp.get('texture_sol'):
        spr, omb, info = spr_texture(brut, sp)
    else:
        t1 = time.time()
        dec = detoure(im, False)
        print('   chrono détourage : %.1f s' % (time.time() - t1))
        raison = controle(dec, im.width)
        if raison is not None:
            return False, raison
        if sp.get('planche') and sp.get('separees'):
            r = spr_planche_separee(dec, sp)
            if r[0] is None:
                return False, r[1]
            sorties, spr, omb = r
            sortie = out_of(sp)
            sauve_precedent(sp)
            for nm, v, o, inf in sorties:
                sauve_png(v, os.path.join(sortie, nm + '.png')); sauve_png(o, os.path.join(sortie, 'ombres', nm + '.png'))
                ancres_de(sortie)[nm + '.png'] = inf
            poids = sauve_png(spr, os.path.join(sortie, nom + '.png'))
            sauve_png(omb, os.path.join(sortie, 'ombres', nom + '.png'))
            ancres_de(sortie)[nom + '.png'] = {'largeur': spr.width, 'hauteur': spr.height, 'planche': 'poses côte à côte (planche de contrôle) : voir ' + nom + '_1..N.png', 'source': 'cloud (diffusers)'}
            etat[nom] = dict(etat.get(nom, {}), statut='ok', seed=seed, essais=essai, simule=False, moteur='diffusers', poids_ko=poids // 1000, **(extra or {}))
            return True, ''
        if sp.get('planche'):
            r, raison = spr_planche(dec, sp)
            if r is None:
                return False, raison
            spr, omb, info = r
        else:
            raison = fragmente(dec, sp)
            if raison is not None:
                return False, raison
            spr, omb, info = cadre(sp, dec, ancres_gab)
    assert omb.size == spr.size
    sortie = out_of(sp)
    sauve_precedent(sp)
    poids = sauve_png(spr, os.path.join(sortie, nom + '.png'))
    sauve_png(omb, os.path.join(sortie, 'ombres', nom + '.png'))
    if poids > 150_000:
        print(f'   ! {nom}.png pèse {poids // 1000} Ko (> 150 Ko) : à signaler dans JOURNAL.md')
    ancres_de(sortie)[nom + '.png'] = info
    gen = etat.get(nom, {}).get('generations', {}).get(str(seed), {})
    prev = etat.get(nom, {})
    etat[nom] = dict(prev, statut='ok', seed=seed, essais=essai, secondes=gen.get('secondes', round(time.time() - t0, 1)), simule=False,
                     moteur='diffusers', poids_ko=poids // 1000, **(extra or {}))
    return True, ''


def raffine(P, sp, brut, seed, tour, a, etat):
    """Passe de raffinement (expérimentale) : rendu agrandi à 1024 puis édition « ajoute du détail »."""
    sortie = chemin_brut(sp['nom'], seed, suffixe='_raf')
    if os.path.exists(sortie) and not a.forcer:
        return sortie
    im = Image.open(brut).convert('RGB')
    T = a.taille or 1024
    k = T / max(im.size)
    im = im.resize((round(im.width * k / 16) * 16, round(im.height * k / 16) * 16), Image.LANCZOS)
    prompt = CFG['consigne_raffinage'].format(sujet=sujet_du_tour(sp, tour)) + CFG['style'].format(fond=CFG['fond'])
    P.embeddings([prompt])
    t0 = time.time()
    out = P.generer(prompt, seed, im.width, im.height, image=im)
    sec = round(time.time() - t0, 1)
    out.save(sortie)
    etat.setdefault(sp['nom'], {}).setdefault('raffinage', {})[str(seed)] = {'secondes': sec, 'taille': f'{im.width}x{im.height}'}
    print(f'   raffinage {sp["nom"]} seed {seed} : {sec:.0f} s ({im.width}x{im.height})', flush=True)
    return sortie


def main_diffusers(a, cibles, etat, ancres, ancres_gab):
    global SUFFIXE_TAILLE
    SUFFIXE_TAILLE = f'_{a.taille}' if a.taille and a.taille != CFG['taille'] and not a.raffiner else ''
    CFG['_retire_ombre'] = True
    from moteur_diffusers import Producteur
    t_lot = time.time()
    tour = a.tour
    P = Producteur(CFG)
    faits = []
    sauve = lambda: (ecrit(ETAT_F, etat), sauve_ancres())
    par_nom = {s['nom']: s for s in MAN['sprites']}

    # --- retenir : finalise des candidats déjà générés (sans modèle de génération), éventuellement avec raffinement
    if a.retenir:
        choix = []
        for r in a.retenir:
            nom, _, reste = r.partition('=')
            seed, _, note = reste.partition(':')
            choix.append((par_nom[nom], int(seed), note))
        if a.raffiner:
            P.embeddings([CFG['consigne_raffinage'].format(sujet=sujet_du_tour(sp, tour)) + CFG['style'].format(fond=CFG['fond']) for sp, _, _ in choix])
        for i, (sp, seed, note) in enumerate(choix):
            t0 = time.time()
            brut = chemin_brut(sp['nom'], seed)
            if a.raffiner:
                brut = raffine(P, sp, brut, seed, tour, a, etat)
            ok, raison = finalise(sp, brut, seed, ancres, ancres_gab, etat, 1, t0,
                                  {'note': note, 'tour': tour, 'raffine': bool(a.raffiner)} if note or a.raffiner else {'tour': tour})
            if not ok:
                etat.setdefault(sp['nom'], {})['raison'] = raison
                print(f'[{i + 1}/{len(choix)}] {sp["nom"]} : refusé au contrôle ({raison})')
            else:
                faits.append(sp['nom'])
                print(f'[{i + 1}/{len(choix)}] {sp["nom"]} : ok (seed {seed})')
            sauve()
        return faits, t_lot

    # --- temps 1 : tous les textes du lot (la boucle d'amélioration réécrit les prompts entre deux passes)
    P.embeddings([prompt_pour(s, tour, libre_sans_ref=True) for s in cibles])

    if a.choix_auto and a.apercu:    # VITESSE : N aperçus à échelle réduite, classés par score_brut ; rendu PLEINE QUALITÉ du seul meilleur (puis du suivant si le contrôle le refuse)
        seeds_de = {s['nom']: seeds_pour(s, min(a.choix_auto, s.get('candidats', a.choix_auto)), tour) for s in cibles}
        ordre = {}
        for i, sp in enumerate(cibles):
            nom = sp['nom']
            for sd in seeds_de[nom]:
                genere_brut(P, sp, sd, tour, a, etat, echelle=a.apercu)
                sauve()
            notes = sorted(((score_brut(chemin_brut(nom, sd, suffixe=f'_apercu{a.apercu:g}')), sd) for sd in seeds_de[nom]), reverse=True)
            ordre[nom] = [sd for _, sd in notes]
            etat.setdefault(nom, {})['notes_apercu'] = {str(sd): sc for sc, sd in notes}
            print(f'[aperçus {i + 1}/{len(cibles)}] {nom} : ordre {ordre[nom]}', flush=True)
        reste = {s['nom']: s for s in cibles}
        t_debut = {n: time.time() for n in reste}
        for rang in range(max(len(v) for v in ordre.values())):
            if not reste:
                break
            for n, s in reste.items():
                if rang < len(ordre[n]):
                    genere_brut(P, s, ordre[n][rang], tour, a, etat)
                    sauve()
            P.decharge_modele()                       # libère ~8 Go avant le détourage (BiRefNet)
            suivant = {}
            for n, s in reste.items():
                if rang >= len(ordre[n]):
                    etat[n].update(statut='echec', raison='tous les candidats refusés')
                    continue
                sd = ordre[n][rang]
                ok, raison = finalise(s, chemin_brut(n, sd), sd, ancres, ancres_gab, etat, rang + 1, t_debut[n], {'tour': tour, 'apercu': a.apercu})
                if ok:
                    faits.append(n); print(f'[ok] {n} seed {sd} (rang {rang + 1} des aperçus)', flush=True)
                else:
                    print(f'   {n} seed {sd} refusé : {raison}', flush=True); suivant[n] = s
                    etat.setdefault(n, {}).update(statut='echec', raison=str(raison))
                sauve()
            reste = suivant
        return faits, t_lot

    if a.choix_auto:       # lot sans supervision : N candidats, détourage et choix automatiques ; on ne regarde que la planche d'ensemble
        seeds_de = {s['nom']: seeds_pour(s, min(a.choix_auto, s.get('candidats', a.choix_auto)), tour) for s in cibles}   # champ `candidats` du manifeste : 1 à 3 selon la complexité
        for i, sp in enumerate(cibles):
            for sd in seeds_de[sp['nom']]:
                genere_brut(P, sp, sd, tour, a, etat)
                sauve()
            print(f'[gen {i + 1}/{len(cibles)}] {sp["nom"]}', flush=True)
        P.decharge_modele()
        for i, sp in enumerate(cibles):
            nom = sp['nom']
            notes = sorted(((score_brut(chemin_brut(nom, sd)), sd) for sd in seeds_de[nom]), reverse=True)
            etat.setdefault(nom, {})['notes_auto'] = {str(sd): sc for sc, sd in notes}
            t0 = time.time()
            for rang, (sc, sd) in enumerate(notes):
                ok, raison = finalise(sp, chemin_brut(nom, sd), sd, ancres, ancres_gab, etat, rang + 1, t0, {'tour': tour, 'score_auto': sc})
                if ok:
                    faits.append(nom)
                    print(f'[ok {i + 1}/{len(cibles)}] {nom} seed {sd} (score {sc}, rang {rang + 1})', flush=True)
                    break
                print(f'   {nom} seed {sd} refusé : {raison}', flush=True)
            else:
                etat[nom].update(statut='echec', raison='3 candidats refusés (' + str(raison) + ')')
                print(f'[RATÉ {i + 1}/{len(cibles)}] {nom} : {raison}', flush=True)
            sauve()
        return faits, t_lot

    if a.candidats:        # boucle d'amélioration : N candidats par sprite, pas de choix automatique
        for i, sp in enumerate(cibles):
            nom = sp['nom']
            seeds = seeds_pour(sp, a.candidats, tour)
            for sd in seeds:
                genere_brut(P, sp, sd, tour, a, etat)
                sauve()
            planche_candidats(nom, seeds, os.path.join(CAND, f'{nom}_tour{tour}.png'))
            etat.setdefault(nom, {}).setdefault('statut', 'candidats')
            etat[nom]['candidats'] = seeds
            sauve()
            print(f'[{i + 1}/{len(cibles)}] {nom} : {len(seeds)} candidats', flush=True)
        return faits, t_lot

    # --- essais automatiques : une passe de génération (modèle chargé), puis détourage/contrôle, puis nouvelle passe pour les ratés
    reste = {s['nom']: s for s in cibles}
    t_debut = {n: time.time() for n in reste}
    for essai in range(CFG['essais_max']):
        if not reste:
            break
        seeds = {n: seeds_pour(s, CFG['essais_max'], tour)[essai] for n, s in reste.items()}
        for n, s in reste.items():
            genere_brut(P, s, seeds[n], tour, a, etat)
            sauve()
        P.decharge_modele()                       # libère ~8 Go avant le détourage (BiRefNet)
        suivant = {}
        for n, s in reste.items():
            ok, raison = finalise(s, chemin_brut(n, seeds[n]), seeds[n], ancres, ancres_gab, etat, essai + 1, t_debut[n], {'tour': tour})
            if ok:
                faits.append(n)
                print(f'[ok] {n} (essai {essai + 1}, seed {seeds[n]})', flush=True)
            else:
                print(f'[raté] {n} essai {essai + 1} : {raison}', flush=True)
                suivant[n] = s
                etat.setdefault(n, {}).update(statut='echec', raison=str(raison), essais=essai + 1)
            sauve()
        reste = suivant
    return faits, t_lot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--lot', default=None, help='test, lot1, lot2, phase1 (lot1 + lot2), optionnel ou tout')
    ap.add_argument('--seul', action='append', help='nom exact d\'un sprite (répétable)')
    ap.add_argument('--limite', type=int, default=0)
    ap.add_argument('--forcer', action='store_true')
    ap.add_argument('--simuler', action='store_true', help='sans mflux : le gabarit sert de rendu')
    ap.add_argument('--planches', action='store_true')
    ap.add_argument('--manifeste', choices=['principal', 'cloud'], default='principal', help='cloud : manifest_cloud.json, etat_cloud.json, sorties assets/factory_hd_cloud et assets/phase2_hd_cloud')
    ap.add_argument('--choix-auto', type=int, default=0, help='diffusers : N candidats puis choix automatique du meilleur (score_brut, contrôle, détourage), sans regarder les images')
    ap.add_argument('--moteur', choices=['mflux', 'diffusers'], default='mflux', help='mflux (Mac, défaut) ou diffusers (Linux CPU, producteur cloud)')
    ap.add_argument('--candidats', type=int, default=0, help='diffusers : N candidats par sprite (boucle d\'amélioration), choix à la main avec --retenir')
    ap.add_argument('--tour', type=int, default=0, help='diffusers : tour d\'amélioration (variante de prompt dans prompts_cloud.json, seeds décalées)')
    ap.add_argument('--retenir', action='append', help='diffusers : nom=seed[:note] à finaliser (détourage, cadrage, écriture)')
    ap.add_argument('--raffiner', action='store_true', help='diffusers : avec --retenir, passe de raffinement 1024 (expérimental)')
    ap.add_argument('--taille', type=int, default=0, help='diffusers : taille de génération (768 par défaut ; 1024 possible, ~2x plus lent)')
    ap.add_argument('--apercu', type=float, default=0, help='diffusers + --choix-auto : échelle (ex. 0.5) des aperçus de filtrage ; seul le meilleur aperçu reçoit le rendu pleine qualité (voir VITESSE.md)')
    ap.add_argument('--arreter-ollama', action='store_true', help='décharge les modèles Ollama résidents avant le lot')
    a = ap.parse_args()
    if a.manifeste == 'cloud':
        global MAN, ETAT_F
        MAN = json.load(open(os.path.join(ICI, 'manifest_cloud.json')))
        ETAT_F = os.path.join(ICI, 'etat_cloud.json')

    etat = charge(ETAT_F, {})
    ancres = charge(os.path.join(OUT, 'ancres.json'), {})
    ancres_gab = dict(charge(os.path.join(GABV, 'ancres.json'), {}), **charge(os.path.join(GAB, 'ancres.json'), {}))
    os.makedirs(OUT, exist_ok=True)

    if a.seul:
        cibles = [s for s in MAN['sprites'] if s['nom'] in a.seul]
    elif a.lot == 'test':
        cle = 'test_cloud' if (a.moteur == 'diffusers' and MAN.get('test_cloud')) else 'test'
        cibles = [s for s in MAN['sprites'] if s['nom'] in MAN[cle]]
    elif a.lot == 'phase1':          # tout l'usine, dans l'ordre du manifeste, sans les sprites optionnels
        cibles = [s for s in MAN['sprites'] if s['lot'] in ('lot1', 'lot2')]
    elif a.lot:
        cibles = [s for s in MAN['sprites'] if a.lot == 'tout' or s['lot'] == a.lot]
    else:
        cibles = []
    if a.simuler:
        cibles = [s for s in cibles if s['gabarit']]
    if a.retenir:
        cibles = []
    if not a.forcer and not a.retenir:
        cibles = [s for s in cibles if etat.get(s['nom'], {}).get('statut') != 'ok']
    if a.limite:
        cibles = cibles[:a.limite]

    if a.moteur == 'diffusers':
        if not (cibles or a.retenir):
            print('Rien à produire.')
            return 0
        faits, t_lot = main_diffusers(a, cibles, etat, ancres, ancres_gab)
        if faits:
            horo = time.strftime('%Y%m%d_%H%M%S')
            n = CFG['taille_lot_apercu']
            par = {x['nom']: x for x in MAN['sprites']}
            for j in range(0, len(faits), n):
                apercu(faits[j:j + n], os.path.join(out_of(par[faits[j]]), '_apercus', f'{a.lot or "seul"}_{horo}_{j // n + 1:02d}.png'))
            sec = [etat[x]['secondes'] for x in faits if 'secondes' in etat[x]]
            with open(os.path.join(ICI, 'JOURNAL.md'), 'a', encoding='utf-8') as jf:
                jf.write(f"- {time.strftime('%Y-%m-%d %H:%M')} · cloud/diffusers · lot {a.lot or 'seul'} · {len(faits)} produits ({', '.join(faits)}) · {sum(sec) / max(1, len(sec)):.0f} s par image · poids max {max((os.path.getsize(os.path.join(out_of(par[x]), x + '.png')) for x in faits), default=0) // 1000} Ko\n")
        ko = [k for k, v in etat.items() if v.get('statut') == 'echec']
        print(f'Terminé : {len(faits)} produits en {time.time() - t_lot:.0f} s. Échecs : {ko or "aucun"}')
        return 0

    if cibles and not a.simuler:
        res = ollama_residents()
        if res and a.arreter_ollama:
            for m in res:
                subprocess.run(['ollama', 'stop', m])
            print('Ollama : modèles déchargés :', ', '.join(res))
        elif res:
            print('ATTENTION : modèle(s) Ollama en mémoire :', ', '.join(res), '- relancer avec --arreter-ollama si la génération rame.')

    faits, t_lot = [], time.time()
    for i, sp in enumerate(cibles):
        nom, t0, raison = sp['nom'], time.time(), ''
        for essai in range(CFG['essais_max']):
            seed = CFG['seed'] + essai * 101
            brut = os.path.join(TRAV, 'brut', f'{nom}__{seed}.png')
            mkdir_pour(brut)
            if a.simuler:
                shutil.copy(prepare_entree(sp), brut)
                ok, raison = True, ''
            else:
                if os.path.exists(brut):
                    os.remove(brut)   # mflux n'écrase pas : il écrit « nom_1.png » et on relirait l'ancien rendu
                _t0 = time.time()
                ok, raison = mflux(sp, seed, brut)
                print('   chrono mflux : %.1f s' % (time.time() - _t0))
            if not ok:
                if 'Repository Not Found' in raison or '401' in raison or 'gated' in raison.lower():
                    CFG['modele'] = CFG['modele_secours']        # poids d'origine inaccessibles : dépôt de secours
                continue
            im = Image.open(brut)
            _t1 = time.time()
            dec = detoure(im, a.simuler)
            print('   chrono détourage : %.1f s' % (time.time() - _t1))
            raison = controle(dec, im.width)
            if raison is None:
                spr, omb, info = cadre(sp, dec, ancres_gab)
                assert omb.size == spr.size
                poids = sauve_png(spr, os.path.join(OUT, nom + '.png'))
                sauve_png(omb, os.path.join(OUT, 'ombres', nom + '.png'))
                if poids > 150_000:
                    print(f'   ! {nom}.png pèse {poids // 1000} Ko (> 150 Ko) : à signaler dans JOURNAL.md')
                ancres[nom + '.png'] = info
                etat[nom] = {'statut': 'ok', 'seed': seed, 'essais': essai + 1, 'secondes': round(time.time() - t0, 1), 'simule': a.simuler}
                faits.append(nom)
                break
        else:
            etat[nom] = {'statut': 'echec', 'raison': str(raison)[-400:], 'essais': CFG['essais_max']}
        print(f'[{i + 1}/{len(cibles)}] {nom} : {etat[nom]["statut"]}', etat[nom].get('secondes', etat[nom].get('raison', '')))
        ecrit(ETAT_F, etat)
        ecrit(os.path.join(OUT, 'ancres.json'), ancres)

    if a.planches or faits:
        planches(ancres)
        ecrit(os.path.join(OUT, 'ancres.json'), ancres)
    n = CFG['taille_lot_apercu']
    for j in range(0, len(faits), n):
        horo = time.strftime('%Y%m%d_%H%M%S')
        apercu(faits[j:j + n], os.path.join(OUT, '_apercus', f'{a.lot or "seul"}_{horo}_{j // n + 1:02d}.png'))
    if faits and not a.simuler:   # journal automatique : une ligne par exécution
        sec = [etat[n]['secondes'] for n in faits if 'secondes' in etat[n]]
        with open(os.path.join(ICI, 'JOURNAL.md'), 'a', encoding='utf-8') as jf:
            jf.write(f"- {time.strftime('%Y-%m-%d %H:%M')} · lot {a.lot or 'seul'} · {len(faits)} produits · échecs : {', '.join(n for n, v in etat.items() if v.get('statut') == 'echec') or 'aucun'} · {sum(sec) / max(1, len(sec)):.0f} s par image · poids max {max((os.path.getsize(os.path.join(OUT, n + '.png')) for n in faits), default=0) // 1000} Ko\n")
    ok = sum(1 for v in etat.values() if v.get('statut') == 'ok')
    ko = [k for k, v in etat.items() if v.get('statut') == 'echec']
    print(f'Terminé : {len(faits)} produits en {time.time() - t_lot:.0f} s. Total ok : {ok}/{len(MAN["sprites"])}. Échecs : {ko or "aucun"}')
    return 1 if (cibles and not faits) else 0


if __name__ == '__main__':
    sys.exit(main())
