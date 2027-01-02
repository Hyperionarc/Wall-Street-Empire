"""Atelier FLUX.2 klein 4B du Mac : lit les commandes de jobs/*.json l'une apres l'autre, sans s'arreter. Ne touche a rien d'autre que son dossier.
commande : {"images":[{"id":..,"refs":[chemins],"prompt":..,"graines":[..]}]}  ou  {"cmd":[...]}   -> sorties/<commande>/<id>_<graine>.png + planche.jpg
python atelier.py   (fichier STOP dans le dossier = arret propre)"""
import gc, glob, json, os, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(ICI)
os.environ['HF_HOME'] = R + '/hf'; os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
import torch
from PIL import Image, ImageDraw
from diffusers import Flux2KleinPipeline
REPO = R + '/hf/hub/models--black-forest-labs--FLUX.2-klein-4B/snapshots/e7b7dc27f91deacad38e78976d1f2b499d76a294'
GRIS = (128, 130, 126)
os.chdir(ICI)
def libere(): gc.collect(); torch.mps.empty_cache()
def ref(f, w, h):                                                                  # sprite transparent : centre sur fond gris uni, aux proportions de la sortie
    im = Image.open(f)
    if im.mode != 'RGBA': return im.convert('RGB')
    im = im.crop(im.getchannel('A').getbbox()); k = min(w * .92 / im.width, h * .92 / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    F = Image.new('RGBA', (w, h), GRIS + (255,)); F.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2)); return F.convert('RGB')
def images(nom, d):
    out = f'{ICI}/sorties/{nom}'; os.makedirs(out, exist_ok=True); w, h = d.get('taille', [1344, 1008])
    T = [(j, g) for j in d['images'] for g in j.get('graines', [42])]; F = [x for x in T if not os.path.exists(f"{out}/{x[0]['id']}_{x[1]}.png")]
    if F:
        p = Flux2KleinPipeline.from_pretrained(REPO, transformer=None, vae=None, torch_dtype=torch.bfloat16); p.to('mps'); E = {}
        for j, _ in F:
            if j['id'] not in E:
                with torch.no_grad(): E[j['id']] = p.encode_prompt(prompt=j['prompt'], device='mps', num_images_per_prompt=1)[0].to(torch.bfloat16).cpu()
        del p; libere(); p = Flux2KleinPipeline.from_pretrained(REPO, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); p.to('mps'); p.set_progress_bar_config(disable=True)
        for j, g in F:
            t = time.time(); W, H = j.get('taille', [w, h]); kw = dict(image=[ref(f, W, H) for f in j['refs']]) if j.get('refs') else {}
            with torch.no_grad(): im = p(prompt_embeds=E[j['id']].to('mps'), height=H, width=W, guidance_scale=1.0, num_inference_steps=4, generator=torch.Generator('cpu').manual_seed(g), **kw).images[0]
            im.save(f"{out}/{j['id']}_{g}.png"); libere(); print(nom, j['id'], g, round(time.time() - t), 's', flush=True); planche(nom, T, out)
        del p; libere()
    planche(nom, T, out)
def planche(nom, T, out, cw=760):
    L = [f"{out}/{j['id']}_{g}.png" for j, g in T if os.path.exists(f"{out}/{j['id']}_{g}.png")]
    if not L: return
    nc = 2 if len(L) < 5 else 3 if len(L) < 10 else 4; v = [Image.open(f).convert('RGB') for f in L]; ch = round(cw * v[0].height / v[0].width); nl = -(-len(L) // nc); S = Image.new('RGB', (nc * cw, nl * (ch + 22)), (20, 24, 40)); D = ImageDraw.Draw(S)
    for i, (f, im) in enumerate(zip(L, v)): im.thumbnail((cw, ch)); S.paste(im, (i % nc * cw, i // nc * (ch + 22))); D.text((i % nc * cw + 6, i // nc * (ch + 22) + ch + 5), os.path.basename(f)[:-4], fill=(255, 255, 255))
    S.save(out + '/planche.jpg', quality=88)
while not os.path.exists(ICI + '/STOP'):
    J = [f for f in sorted(glob.glob(ICI + '/jobs/*.json')) if not os.path.exists(f[:-5] + '.fait') and not os.path.exists(f[:-5] + '.erreur')]
    if not J: time.sleep(5); continue
    f = J[0]; nom = os.path.basename(f)[:-5]; print('==', nom, flush=True)
    try:
        d = json.load(open(f))
        if 'cmd' in d: subprocess.run([sys.executable] + d['cmd'], cwd=d.get('dossier', ICI), check=True)
        else: images(nom, d)
        open(f[:-5] + '.fait', 'w').write(time.strftime('%H:%M'))
    except Exception as e: open(f[:-5] + '.erreur', 'w').write(repr(e)); print('ERREUR', nom, repr(e)[:400], flush=True); libere()
print('arret', flush=True)
