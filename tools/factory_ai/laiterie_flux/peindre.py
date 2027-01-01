"""Laiterie VIDE repeinte en realiste par FLUX.2 klein 4B (Mac, hors ligne), morceau par morceau ; les vaches sont posees apres (poser.py).
python peindre.py <image.png> <int|ext> <graine> [x0 y0 x1 y1]   -> <image>_<graine>.png, deux fois plus fin ; reprend la ou il s'est arrete"""
import gc, os, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('U2_RENDUS') or os.path.dirname(os.path.dirname(ICI))
os.environ['HF_HOME'] = R + '/hf'; os.environ['HF_HUB_OFFLINE'] = '1'; os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
import numpy as np, torch
from PIL import Image, ImageFilter
from diffusers import Flux2KleinPipeline
REPO = R + '/hf/hub/models--black-forest-labs--FLUX.2-klein-4B/snapshots/e7b7dc27f91deacad38e78976d1f2b499d76a294'
GARDE = (' Keep exactly the same high isometric camera angle and framing, the same layout, every wall, post, gate, fence, machine and person at the same place, same size and same colour as in the reference image. There are no animals at all: the stalls are empty. '
         'Real photograph, not a 3D render: true materials with fine grain, crisp detail, soft natural daylight, soft contact shadows. No text, no letters, no logo.')
P = {'int': 'Turn this 3D render into a real aerial photograph of the inside of a clean modern European dairy barn: brushed concrete floor with a few damp marks, dark slatted manure channels, deep loose golden straw bedding, chopped green silage and hay along the feed barriers, '
            'galvanised steel tubes, green painted steel gates, polished stainless steel milk tanks, rotary milking platform, cream rendered walls, real farm workers in blue work clothes.' + GARDE,
     'ext': 'Turn this 3D render into a real aerial photograph of a modern European dairy farm: cream rendered walls, grey corrugated fibre cement roof with clear skylights, green doors, earth paddock with hoof marks and some straw, real grass, white calf hutches, galvanised fences, '
            'green tractor, round hay bales, leafy trees, concrete yard.' + GARDE}
src_f, k, g = sys.argv[1], sys.argv[2], int(sys.argv[3]); nom = os.path.splitext(src_f)[0] + f'_{g}'
E, TW, TH, REC = 3, 432, 288, 72
src = Image.open(src_f).convert('RGBA'); z = tuple(map(int, sys.argv[4:8])) if len(sys.argv) > 7 else (0, 0) + src.size
if len(sys.argv) > 7: nom += f'_{z[0]}'
A = src.getchannel('A'); fond = Image.new('RGBA', src.size, (128, 130, 126, 255)); fond.alpha_composite(src); ref0 = fond.convert('RGB').crop(z); al = A.crop(z); w, h = ref0.size
ref = np.asarray(ref0.resize((w * E, h * E), Image.LANCZOS)).astype(np.float32); reprise = nom + '_reprise.npz'
if os.path.exists(reprise): q = np.load(reprise); toile, fait, deja = q['t'].astype(np.float32), q['f'].astype(np.float32), int(q['n'])
else: toile, fait, deja = ref.copy(), np.zeros(ref.shape[:2], np.float32), 0
def pas(L, T):
    if L <= T: return [0]
    n = int(np.ceil((L - REC) / (T - REC))); return [round(i * (L - T) / (n - 1)) for i in range(n)] if n > 1 else [0]
J = [(x, y) for y in pas(h, TH) for x in pas(w, TW) if (np.asarray(al.crop((x, y, min(w, x + TW), min(h, y + TH)))) > 40).mean() > .015]
print(len(J), 'morceaux,', deja, 'deja faits', flush=True)
p1 = Flux2KleinPipeline.from_pretrained(REPO, transformer=None, vae=None, torch_dtype=torch.bfloat16); p1.to('mps')
with torch.no_grad(): emb = p1.encode_prompt(prompt=P[k], device='mps', num_images_per_prompt=1)[0].to(torch.bfloat16).cpu()
del p1; gc.collect(); torch.mps.empty_cache()
pipe = Flux2KleinPipeline.from_pretrained(REPO, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16); pipe.to('mps')
def flou(a, r): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
for n, (x, y) in enumerate(J):
    if n < deja: continue
    t = time.time(); W, H = min(TW, w) * E // 16 * 16, min(TH, h) * E // 16 * 16; s = np.s_[y * E:y * E + H, x * E:x * E + W]
    with torch.no_grad():
        im = pipe(image=Image.fromarray(np.clip(toile[s], 0, 255).astype(np.uint8)), prompt_embeds=emb.to('mps'), height=H, width=W, guidance_scale=1.0, num_inference_steps=4, generator=torch.Generator('cpu').manual_seed(g)).images[0]
    o = np.asarray(im.convert('RGB')).astype(np.float32); d = flou(ref[s], 24) - flou(o, 24); lum = d.mean(2, keepdims=True); o = o + .6 * lum + .6 * (d - lum)
    m = np.ones((H, W), np.float32); rx, ry = np.arange(W), np.arange(H)
    if x > 0: m = np.minimum(m, np.clip((rx - 50) / 110, 0, 1)[None, :])
    if y > 0: m = np.minimum(m, np.clip((ry - 50) / 110, 0, 1)[:, None])
    m = np.maximum(m, 1 - fait[s])[..., None]; toile[s] = toile[s] * (1 - m) + o * m; fait[s] = 1
    gc.collect(); torch.mps.empty_cache(); print(n + 1, '/', len(J), (x, y), round(time.time() - t), 's', flush=True)
    if (n + 1) % 4 == 0: np.savez(reprise, t=np.clip(toile, 0, 255).astype(np.uint8), f=fait.astype(np.uint8), n=n + 1)
S = Image.fromarray(np.clip(toile, 0, 255).astype(np.uint8)).resize((w * 2, h * 2), Image.LANCZOS).convert('RGBA'); S.putalpha(al.resize(S.size, Image.LANCZOS)); S.save(nom + '.png')
v = Image.new('RGBA', S.size, (40, 48, 70, 255)); v.alpha_composite(S); v.convert('RGB').resize((min(1920, w * 2), round(min(1920, w * 2) * h / w))).save(nom + '.jpg', quality=90); print('fini', flush=True)
