#!/usr/bin/env python3
"""Moteur « diffusers » : FLUX.2 klein 4B sur CPU (Linux, sans GPU), pour le PRODUCTEUR CLOUD.

Contraintes mesurées (4 CPU, 15 Go de RAM) :
  - le modèle ne tient pas en entier : l'encodeur de texte (Qwen3 4B) et le transformeur (4B) pèsent ~8 Go chacun.
    Chargement en DEUX TEMPS : 1) embeddings de tous les textes, encodeur libéré ; 2) transformeur + VAE, gardés en mémoire
    pour tout le lot (processus long). Les embeddings sont mis en cache sur disque (travail/emb/<sha1>.pt).
  - pic mesuré 9,8 Go, garde-fou à 13 Go (le processus s'arrête plutôt que de laisser le noyau tuer la machine).
  - ~110-140 s par image 768 en texte-vers-image, ~210-230 s en édition avec gabarit, 4 threads.
  - VITESSE (voir VITESSE.md) : options `diffusers.rapide` de config.json (sans effet sur la qualité du rendu) + rendus d'aperçu à échelle réduite (`echelle`).
Ce module n'est importé que par `batch.py --moteur diffusers` et `flux_tout/orchestrateur.py --moteur diffusers`.

MAC (Apple Silicon, backend MPS) : même code, réglé par variables d'environnement (valeurs par défaut = comportement du conteneur Linux CPU, inchangé) :
  U2_DEVICE=mps        périphérique du transformeur + VAE (défaut : cpu) ; l'encodeur de texte suit U2_ENC_DEVICE (défaut : celui de U2_DEVICE ; repli CPU si échec)
  U2_HF_HOME=<dossier> cache Hugging Face (défaut : config.json diffusers.hf_home, soit /root/imggen/hf au conteneur)
  U2_EMB_DIR=<dossier> cache des embeddings de texte (défaut : travail/emb à côté de ce fichier)
  U2_THREADS=<n>       fils CPU (défaut : config.json, 4)
  U2_RAM_MAX_MO=<mo>   garde-fou mémoire (défaut : config.json, 13000 ; sur macOS : 85 % de la RAM)
  U2_RAM_EXIT=<code>   code de sortie du garde-fou (défaut 3 ; le Mac utilise 4 : 3 signifie « plus rien d'éligible » pour lot.sh)
"""
import gc, glob, hashlib, os, sys, threading, time

ICI = os.path.dirname(os.path.abspath(__file__))
MAC = sys.platform == 'darwin'


JEMALLOC = '/lib/x86_64-linux-gnu/libjemalloc.so.2'
CONF_JEMALLOC = 'oversize_threshold:0,background_thread:true,metadata_thp:auto,dirty_decay_ms:-1,muzzy_decay_ms:-1'


def relance_jemalloc():
    """À appeler tout en haut d'un script de génération, avant d'importer torch : relance le processus avec jemalloc (allocateur qui garde
    la mémoire au lieu de la rendre au noyau à chaque gros tenseur). Sans effet si jemalloc est absent ou déjà chargé. Désactiver : WSE_SANS_JEMALLOC=1."""
    if os.environ.get('WSE_SANS_JEMALLOC') or 'jemalloc' in os.environ.get('LD_PRELOAD', '') or not os.path.exists(JEMALLOC):
        return
    os.environ['LD_PRELOAD'] = (os.environ.get('LD_PRELOAD', '') + ' ' + JEMALLOC).strip()
    os.environ.setdefault('MALLOC_CONF', CONF_JEMALLOC)
    os.execv(sys.executable, [sys.executable] + sys.argv)


def _ram_totale_mo():
    """RAM totale en Mo (Linux : /proc/meminfo ; macOS : sysctl hw.memsize)."""
    if MAC:
        import subprocess
        return int(subprocess.check_output(['sysctl', '-n', 'hw.memsize']).decode().strip()) // (1 << 20)
    with open('/proc/meminfo') as f:
        for ligne in f:
            if ligne.startswith('MemTotal'):
                return int(ligne.split()[1]) // 1024


def _ram_utilisee_mo_mac():
    """macOS : total - (libre + inactive + spéculative + purgeable), via vm_stat (aucune dépendance) ; psutil si présent."""
    try:
        import psutil
        m = psutil.virtual_memory()
        return (m.total - m.available) // (1 << 20)
    except Exception:
        pass
    import re, subprocess
    out = subprocess.check_output(['vm_stat']).decode()
    page = int(re.search(r'page size of (\d+) bytes', out).group(1))
    n = {k.strip(): int(v.strip().rstrip('.')) for k, v in (l.split(':') for l in out.splitlines() if ':' in l and 'page size' not in l)}
    dispo = n.get('Pages free', 0) + n.get('Pages inactive', 0) + n.get('Pages speculative', 0) + n.get('Pages purgeable', 0)
    return _ram_totale_mo() - dispo * page // (1 << 20)


def _ram_utilisee_mo():
    """RAM réellement occupée (hors cache disque), en Mo."""
    if MAC:
        return _ram_utilisee_mo_mac()
    mem = {}
    with open('/proc/meminfo') as f:
        for ligne in f:
            k, v = ligne.split(':')
            mem[k] = int(v.split()[0])
    return (mem['MemTotal'] - mem['MemAvailable']) // 1024


class Producteur:
    def __init__(self, cfg):
        self.cfg = cfg
        d = cfg.get('diffusers', {})
        self.repo = os.environ.get('U2_MODELE_DIR') or d.get('repo', 'black-forest-labs/FLUX.2-klein-4B')      # U2_MODELE_DIR : dossier local du modèle (Mac)
        os.environ.setdefault('HF_HOME', os.environ.get('U2_HF_HOME') or d.get('hf_home', '/root/imggen/hf'))
        if os.environ.get('U2_HF_HOME'):
            os.environ['HF_HOME'] = os.environ['U2_HF_HOME']
        self.device = os.environ.get('U2_DEVICE') or d.get('device', 'cpu')
        self.enc_device = os.environ.get('U2_ENC_DEVICE') or self.device
        self.threads = int(os.environ.get('U2_THREADS') or d.get('threads', 4))
        self.ram_max = int(os.environ.get('U2_RAM_MAX_MO') or (int(0.85 * _ram_totale_mo()) if MAC else d.get('ram_max_mo', 13000)))
        self.ram_exit = int(os.environ.get('U2_RAM_EXIT', 3))
        self.steps = int(d.get('steps', cfg.get('steps', 4)))
        # options de vitesse (VITESSE.md) : sans effet sur la qualité ; `False` partout = comportement d'origine
        self.rapide = dict(cache_ref=True, vae_channels_last=False, compile=False, trim_texte=False)
        self.rapide.update(d.get('rapide', {}))
        self._cache_vae = {}
        self.emb_dir = os.environ.get('U2_EMB_DIR') or os.path.join(ICI, 'travail', 'emb')
        os.makedirs(self.emb_dir, exist_ok=True)
        self.pic = 0
        self.pipe = None
        self._garde_fou()

    # -------------------------------------------------------------- RAM
    def _garde_fou(self):
        def veille():
            while True:
                u = _ram_utilisee_mo()
                self.pic = max(self.pic, u)
                if u > self.ram_max:
                    print(f'!! RAM {u} Mo > {self.ram_max} Mo : arrêt de sécurité', flush=True)
                    os._exit(self.ram_exit)
                time.sleep(1)
        threading.Thread(target=veille, daemon=True).start()

    @staticmethod
    def _libere():
        gc.collect()
        try:
            import torch
            if torch.backends.mps.is_available():
                torch.mps.empty_cache()
        except Exception:
            pass
        try:
            import ctypes
            ctypes.CDLL('libc.so.6').malloc_trim(0)
        except Exception:
            pass

    def _torch(self):
        import torch
        torch.set_num_threads(self.threads)
        return torch

    def prechauffe(self):
        """Lit les poids une fois pour les mettre dans le cache disque (le chargement suivant dure 1 s)."""
        from huggingface_hub import snapshot_download
        rep = (self.repo if os.path.isdir(self.repo) else snapshot_download(self.repo, local_files_only=True))
        for f in glob.glob(os.path.join(rep, '**', '*.safetensors'), recursive=True):
            with open(f, 'rb') as h:
                while h.read(64 << 20):
                    pass

    # -------------------------------------------------------------- temps 1 : textes
    def _chemin_emb(self, prompt):
        return os.path.join(self.emb_dir, hashlib.sha1(prompt.encode('utf-8')).hexdigest() + '.pt')

    def embeddings(self, prompts):
        """Calcule (ou relit du cache) l'embedding de chaque texte, puis libère l'encodeur."""
        torch = self._torch()
        manquants = [p for p in dict.fromkeys(prompts) if not os.path.exists(self._chemin_emb(p))]
        if manquants:
            from diffusers import Flux2KleinPipeline
            t0 = time.time()
            self.prechauffe()
            p1 = Flux2KleinPipeline.from_pretrained(self.repo, transformer=None, vae=None, torch_dtype=torch.bfloat16)
            dev = self.enc_device
            if dev != 'cpu':
                try:
                    p1.to(dev)
                except Exception as ex:
                    print(f'   encodeur de texte : {dev} indisponible ({ex!r}), repli CPU', flush=True)
                    dev = 'cpu'
                    p1.to('cpu')
            print(f'   encodeur de texte chargé en {time.time() - t0:.0f} s, {len(manquants)} texte(s) à encoder', flush=True)
            for p in manquants:
                t1 = time.time()
                with torch.no_grad():
                    emb, _ = p1.encode_prompt(prompt=p, device=dev, num_images_per_prompt=1)
                torch.save(emb.to(torch.bfloat16).cpu().clone(), self._chemin_emb(p))
                print(f'   embedding {time.time() - t1:.0f} s (pic RAM {self.pic} Mo)', flush=True)
            del p1
            self._libere()
        return True

    # -------------------------------------------------------------- temps 2 : image
    def charge_modele(self):
        if self.pipe is not None:
            return
        torch = self._torch()
        from diffusers import Flux2KleinPipeline
        t0 = time.time()
        self.prechauffe()
        self.pipe = Flux2KleinPipeline.from_pretrained(self.repo, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
        if self.device != 'cpu':
            self.pipe.to(self.device)
        self._optimise(torch)
        print(f'   transformeur + VAE chargés en {time.time() - t0:.0f} s (pic RAM {self.pic} Mo)', flush=True)

    def _optimise(self, torch):
        """Accélérations qui ne changent pas le rendu (aux arrondis numériques près)."""
        r = self.rapide
        vae = self.pipe.vae
        if r.get('vae_channels_last'):
            vae.to(memory_format=torch.channels_last)
        if r.get('cache_ref'):
            # l'encodage VAE de l'image de référence est déterministe (mode « argmax ») : même gabarit = même résultat, on ne le refait pas pour chaque seed
            enc = vae.encode
            def encode_cache(x, *a, **k):
                cle = hashlib.sha1(x.detach().contiguous().cpu().view(torch.uint8).numpy().tobytes()).hexdigest() + str(tuple(x.shape)) + str(x.dtype)
                if cle not in self._cache_vae:
                    if len(self._cache_vae) >= 8:
                        self._cache_vae.pop(next(iter(self._cache_vae)))
                    self._cache_vae[cle] = enc(x, *a, **k)
                return self._cache_vae[cle]
            vae.encode = encode_cache
        if r.get('compile'):
            os.environ.setdefault('TORCHINDUCTOR_CACHE_DIR', os.path.join(ICI, 'travail', 'inductor'))
            torch._dynamo.config.cache_size_limit = 64
            self.pipe.transformer = torch.compile(self.pipe.transformer, dynamic=False)

    def decharge_modele(self):
        self.pipe = None
        self._libere()

    def _n_tokens(self, prompt):
        """Nombre de jetons réels du texte (sans le bourrage jusqu'à 512)."""
        if not hasattr(self, '_tok'):
            from huggingface_hub import snapshot_download
            from transformers import AutoTokenizer
            self._tok = AutoTokenizer.from_pretrained(os.path.join((self.repo if os.path.isdir(self.repo) else snapshot_download(self.repo, local_files_only=True)), 'tokenizer'))
        txt = self._tok.apply_chat_template([{'role': 'user', 'content': prompt}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return len(self._tok(txt)['input_ids'])

    @staticmethod
    def _taille_echelle(w, h, echelle):
        return max(128, round(w * echelle / 16) * 16), max(128, round(h * echelle / 16) * 16)

    def generer(self, prompt, seed, w, h, image=None, steps=None, echelle=1.0):
        """Une image PIL. `image` : gabarit ou image de référence (mode édition).
        echelle < 1 : APERÇU de filtrage (taille et références réduites, ~échelle^2 fois moins de calcul) : jamais livré tel quel."""
        torch = self._torch()
        self.charge_modele()
        emb = torch.load(self._chemin_emb(prompt)).to(self.device)
        if self.rapide.get('trim_texte'):
            emb = emb[:, :self._n_tokens(prompt)].contiguous()
        if echelle < 1:
            from PIL import Image
            w, h = self._taille_echelle(w, h, echelle)
            if image is not None:
                imgs = image if isinstance(image, (list, tuple)) else [image]
                imgs = [i.resize(self._taille_echelle(i.width, i.height, echelle), Image.LANCZOS) for i in imgs]
                image = imgs if isinstance(image, (list, tuple)) else imgs[0]
        kw = dict(prompt_embeds=emb, height=int(h), width=int(w), guidance_scale=1.0,
                  num_inference_steps=int(steps or self.steps), generator=torch.Generator('cpu').manual_seed(int(seed)))
        if image is not None:      # une image, ou une liste d'images de référence (gabarit + image de cohérence)
            kw['image'] = [i.convert('RGB') for i in image] if isinstance(image, (list, tuple)) else image.convert('RGB')
        with torch.no_grad():
            return self.pipe(**kw).images[0]
