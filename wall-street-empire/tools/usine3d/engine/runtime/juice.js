/*
 * Juice : le plaisir immédiat. Une couche AUTONOME posée sur l'usine, qui n'écrit dans aucun autre module.
 * Elle s'accroche à `window.factory` (app.sim, app.world, app.gestion, app.bn) en OBSERVANT les valeurs publiques :
 *  1. compteurs qui défilent (débit prévu, marge/mois, livraison prévue) avec l'ancienne valeur en fantôme et le delta ~3 s ;
 *  2. onde « le goulot saute » dans la scène 3D (halos et anneaux three.js, dans l'ordre du flux) + tintement dont la hauteur suit le gain ;
 *  3. seuil franchi (100 % livré, record de résultat, première fois sans retard) : bandeau + stations qui passent au vert en cascade + son ;
 *  4. alerte courte et un peu fausse sur la machine en panne ou affamée (jamais plus de 2 s, jamais en boucle) ;
 *  5. nappe sonore WebAudio : une couche par machine active, tempo = utilisation, se fissure quand une machine cale.
 * Tout le son est synthétisé (aucun fichier). Démarre après le premier geste de l'utilisateur. Se dégrade sans WebAudio.
 * Réglages (intensité 0..100 %, muet) mémorisés en localStorage (try/catch). `?juice=0` coupe tout, `?film=1` aussi.
 *
 * La première partie est PURE (pas de DOM, pas de three.js, pas de WebAudio) : testée sous Node par test_juice.mjs.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
  const ease = (k) => 1 - Math.pow(1 - clamp(k, 0, 1), 3) // easeOutCubic

  /* ===================================================================== PARTIE PURE ===================================================================== */
  const CFG = {
    TWEEN_MS: 900, // durée du défilement d'un compteur
    EPISODE_MS: 3000, // durée d'affichage du fantôme et du delta
    WAVE_MIN_GAIN: 0.05, // le débit prévu progresse de plus de 5 % : onde
    WAVE_BN_GAIN: 0.005, // le goulot change ET le débit ne baisse pas : onde
    WAVE_COOLDOWN: 1.4, // s entre deux ondes
    ALERT_MAX_S: 2, // une alerte ne dure jamais plus
    ALERT_GAP_S: 6, // s minimum entre deux alertes (toutes machines)
    ALERT_COOL_S: 45, // s minimum entre deux alertes de la même machine
    STARVE_ON: 0.9, // part de temps « sans rien à faire » au-delà de laquelle la machine est dite affamée
    STARVE_OFF: 0.5, // en dessous, la machine est de nouveau saine (réarme l'alerte)
    MAX_LAYERS: 12, // couches de la nappe
    MASTER_CAP: 0.3, // plafond absolu du gain principal (volume plafonné)
    DRONE_LEVEL: 0.085, // part du gain principal pour la nappe (discrète : bien en dessous des tintements)
    DEFAULT_INTENSITY: 0.7,
  }

  /** profondeur de chaque station dans le flux (0 = tête de ligne) : l'ordre de passage de l'onde */
  function flowOrder(stations) {
    const by = {}, memo = {}
    for (const s of stations) by[s.id] = s
    const depth = (id, guard) => {
      if (memo[id] != null) return memo[id]
      if (guard > stations.length) return 0
      const s = by[id]
      let d = 0
      if (s && s.after) for (const p of s.after) if (by[p]) d = Math.max(d, depth(p, guard + 1) + 1)
      return (memo[id] = d)
    }
    const out = stations.map((s, i) => ({ id: s.id, depth: depth(s.id, 0), i }))
    out.sort((a, b) => a.depth - b.depth || a.i - b.i)
    return out.map(({ id, depth: d }) => ({ id, depth: d }))
  }

  /* gamme pentatonique : un gain plus fort donne toujours une note plus haute, sans fausse note */
  const PENTA = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
  const BASE_HZ = 392 // sol4
  const hzOf = (semi) => BASE_HZ * Math.pow(2, semi / 12)
  /** note (Hz) pour un gain relatif de débit (0 .. 0,6 et plus) */
  function pitchForGain(gain) {
    const g = clamp(Number.isFinite(gain) ? gain : 0, 0, 0.6)
    const step = Math.round((g / 0.6) * (PENTA.length - 1))
    return { step, hz: hzOf(PENTA[step]) }
  }
  /** n notes ascendantes qui courent avec l'onde ; la première note suit le gain */
  function arpeggio(gain, n) {
    const g = clamp(Number.isFinite(gain) ? gain : 0, 0, 0.6)
    n = clamp(Math.round(n) || 1, 1, 5)
    const base = Math.round((g / 0.6) * (PENTA.length - 1 - (n - 1)))
    const out = []
    for (let j = 0; j < n; j++) out.push(hzOf(PENTA[Math.min(PENTA.length - 1, base + j)]))
    return out
  }

  /** livraison prévue : production par jour / commandes par jour, plafonnée à 100 % */
  const serviceForecast = (out, ordersPerDay) => (ordersPerDay > 0 ? clamp(out / ordersPerDay, 0, 1) : 1)

  /**
   * Compteur animé. `set(valeur, now)` à chaque mesure ; `view(now)` donne la valeur affichée (qui défile),
   * l'ancienne valeur « fantôme » et le delta tant que l'épisode dure (il se prolonge à chaque nouveau changement).
   */
  function makeMeter(o) {
    o = o || {}
    const tw = o.tween != null ? o.tween : CFG.TWEEN_MS, ep = o.episode != null ? o.episode : CFG.EPISODE_MS
    const epsOf = typeof o.eps === 'function' ? o.eps : () => o.eps || 0
    let ready = false, from = 0, target = 0, t0 = 0, ghost = 0, epEnd = -1
    const shown = (now) => (tw <= 0 ? target : from + (target - from) * ease((now - t0) / tw))
    return {
      set(v, now) {
        if (!Number.isFinite(v)) return false
        if (!ready) { ready = true; from = target = v; t0 = now; return false }
        if (Math.abs(v - target) <= epsOf(target)) return false
        const cur = shown(now)
        if (now >= epEnd) ghost = target // nouvel épisode : le fantôme est la valeur d'avant
        from = cur; target = v; t0 = now; epEnd = now + ep
        return true
      },
      view(now) {
        if (!ready) return { ready: false, value: 0, target: 0, ghost: null, delta: 0, active: false, left: 0, moving: false }
        const active = now < epEnd
        return { ready: true, value: shown(now), target, ghost: active ? ghost : null, delta: active ? target - ghost : 0, active, left: active ? (epEnd - now) / ep : 0, moving: now - t0 < tw }
      },
    }
  }

  /**
   * Décide s'il faut lancer l'onde. state = { ref, bn } (null au premier appel), next = { out, bn }.
   * L'onde part si le débit prévu a progressé de plus de 5 % depuis la dernière référence,
   * ou si le goulot a changé sans que le débit baisse. `ref` suit le débit à la baisse (pour qu'un retour en arrière compte).
   */
  function waveStep(state, next) {
    if (!state) return { state: { ref: next.out, bn: next.bn }, fire: false, gain: 0, bnChanged: false }
    const gain = (next.out - state.ref) / Math.max(1e-9, Math.abs(state.ref))
    const bnChanged = next.bn != null && state.bn != null && next.bn !== state.bn
    const fire = gain > CFG.WAVE_MIN_GAIN || (bnChanged && gain > CFG.WAVE_BN_GAIN)
    const ref = fire ? next.out : Math.min(state.ref, next.out)
    return { state: { ref, bn: next.bn != null ? next.bn : state.bn }, fire, gain, bnChanged }
  }

  /** seuils franchis à la clôture du dernier mois de `hist` (liste des mois clos : service, result, backlogEnd) */
  function milestones(hist) {
    const n = hist ? hist.length : 0
    if (!n) return []
    const M = hist[n - 1], prev = hist.slice(0, n - 1), out = []
    const nm = M.name ? M.name.charAt(0).toUpperCase() + M.name.slice(1) : 'ce mois'
    const eur = (v) => (v < 0 ? '−' : '') + Math.round(Math.abs(v)).toLocaleString('fr-FR') + ' €'
    if (M.service >= 0.995) out.push({ kind: 'service', title: 'Carnet livré à 100 %', sub: nm + ' : toutes les commandes sont parties' })
    if (prev.length && M.result > 0 && M.result > Math.max.apply(null, prev.map((p) => p.result))) out.push({ kind: 'record', title: 'Record de résultat', sub: eur(M.result) + ' en ' + nm.toLowerCase() + ', le meilleur mois jusqu’ici' })
    if ((M.backlogEnd || 0) < 1 && prev.every((p) => (p.backlogEnd || 0) >= 1)) out.push({ kind: 'noLate', title: 'Première fois sans retard', sub: nm + ' se termine sans aucune commande en souffrance' })
    return out
  }

  /**
   * Portillon d'alertes : au plus une alerte par épisode de panne / famine (réarmé quand la machine redevient saine),
   * avec un écart minimal entre deux alertes. feed(id, { down, starve }, now) -> 'down' | 'starved' | null.
   * Un état déjà mauvais à la première mesure ne déclenche rien (on n'alerte pas sur ce qui existait avant).
   */
  function makeAlertGate(o) {
    o = Object.assign({ gap: CFG.ALERT_GAP_S, cool: CFG.ALERT_COOL_S, on: CFG.STARVE_ON, off: CFG.STARVE_OFF }, o)
    const st = {}
    let lastAt = -1e9
    return {
      feed(id, s, now) {
        const g = st[id] || (st[id] = { init: false, armed: false, last: -1e9 })
        const bad = !!s.down || s.starve >= o.on
        const ok = !s.down && s.starve <= o.off
        if (!g.init) { g.init = true; g.armed = ok; return null }
        if (ok) { g.armed = true; return null }
        if (!bad || !g.armed) return null
        g.armed = false // l'épisode est consommé, alerté ou non : une alerte retardée serait périmée
        if (now - lastAt < o.gap || now - g.last < o.cool) return null
        g.last = now; lastAt = now
        return s.down ? 'down' : 'starved'
      },
    }
  }

  /* ---- nappe sonore : paramètres déduits de l'état de la ligne */
  const clampLayers = (n) => clamp(Math.round(n) || 0, 0, CFG.MAX_LAYERS)
  /** { active : machines actives, total : machines, util : 0..1, down : machines en panne } -> réglages de la nappe */
  function droneParams(p) {
    const util = clamp(p.util || 0, 0, 1)
    const down = Math.max(0, p.down || 0)
    const crack = down > 0 ? clamp(0.4 + 0.3 * (down - 1), 0, 1) : 0
    return {
      layers: clampLayers(p.active),
      tempo: 0.9 + 3.1 * util, // battements par seconde
      cutoff: clamp(520 + 1700 * util - 800 * crack, 220, 2400),
      detune: 3 + crack * 42, // centièmes de ton entre les deux oscillateurs de chaque couche
      crack,
    }
  }
  /** gain d'une couche (i = 0 ..) quand `layers` couches sont actives : la somme reste bornée */
  const layerGain = (i, layers) => (i < layers ? (1 / Math.sqrt(Math.max(layers, 4))) * (1 - 0.03 * i) : 0)
  /** gain principal : toujours <= MASTER_CAP, nul si muet */
  const masterGain = (intensity, muted) => (muted ? 0 : CFG.MASTER_CAP * Math.pow(clamp(Number.isFinite(intensity) ? intensity : 0, 0, 1), 1.6))

  /* ---- enveloppes : suites de points [t(s), niveau] */
  const ENV = {
    chime: [[0, 0], [0.006, 1], [0.12, 0.45], [0.9, 0.0001]],
    alert: [[0, 0], [0.03, 1], [0.35, 0.7], [0.8, 0.0001]], // 0,8 s : bien sous ALERT_MAX_S
    pulse: [[0, 0], [0.01, 1], [0.05, 0.0001]],
  }
  const envAt = (pts, t) => {
    if (t <= pts[0][0]) return pts[0][1]
    for (let i = 1; i < pts.length; i++) {
      if (t <= pts[i][0]) { const a = pts[i - 1], b = pts[i], k = (t - a[0]) / (b[0] - a[0]); return a[1] + (b[1] - a[1]) * k }
    }
    return pts[pts.length - 1][1]
  }
  const envLen = (pts) => pts[pts.length - 1][0]

  /** réglages mémorisés : tolère n'importe quoi */
  function sanitizePrefs(o) {
    o = o && typeof o === 'object' ? o : {}
    const i = Number(o.intensity)
    return { intensity: Number.isFinite(i) ? clamp(i, 0, 1) : CFG.DEFAULT_INTENSITY, muted: !!o.muted }
  }

  FS.Juice = { CFG, clamp, ease, flowOrder, pitchForGain, arpeggio, serviceForecast, makeMeter, waveStep, milestones, makeAlertGate, droneParams, layerGain, masterGain, clampLayers, ENV, envAt, envLen, sanitizePrefs, PENTA }

  if (typeof document === 'undefined') return

  /* ===================================================================== INTERFACE ===================================================================== */
  const Q = new URLSearchParams(root.location ? root.location.search : '')
  if (Q.get('juice') === '0' || Q.get('film') === '1') return

  const J = FS.Juice
  const nf = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 })
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
  const warn = (e) => { try { root.console && root.console.warn('[juice]', e && e.message ? e.message : e) } catch (_) { /* rien */ } }
  const KEY = 'usine3d.juice.v1'

  function loadPrefs() { try { return sanitizePrefs(JSON.parse(root.localStorage.getItem(KEY))) } catch (_) { return sanitizePrefs(null) } }
  function savePrefs(p) { try { root.localStorage.setItem(KEY, JSON.stringify({ intensity: p.intensity, muted: p.muted })) } catch (_) { /* navigation privée : tant pis */ } }

  /* ----------------------------------------------------------------- audio : synthèse WebAudio uniquement */
  function makeAudio(getVol) {
    const AC = root.AudioContext || root.webkitAudioContext
    const A = { supported: !!AC, ctx: null, unlocked: false }
    let master, sfx, droneBus, trem, lfo, lfoDepth, filt, layers = [], noiseBuf, timer = null, nextTick = 0, dp = null
    const ROOT = 55, RATIOS = [1, 1.5, 2, 3, 4, 5, 6, 8, 9, 10, 12, 16]

    function build(ctx) {
      master = ctx.createGain(); master.gain.value = 0
      const comp = ctx.createDynamicsCompressor()
      comp.threshold.value = -16; comp.knee.value = 8; comp.ratio.value = 10; comp.attack.value = 0.004; comp.release.value = 0.2
      master.connect(comp); comp.connect(ctx.destination)
      sfx = ctx.createGain(); sfx.gain.value = 0.9; sfx.connect(master)
      droneBus = ctx.createGain(); droneBus.gain.value = J.CFG.DRONE_LEVEL; droneBus.connect(master)
      trem = ctx.createGain(); trem.gain.value = 0.78
      filt = ctx.createBiquadFilter(); filt.type = 'lowpass'; filt.frequency.value = 600; filt.Q.value = 0.5
      filt.connect(trem); trem.connect(droneBus)
      lfo = ctx.createOscillator(); lfo.frequency.value = 1; lfoDepth = ctx.createGain(); lfoDepth.gain.value = 0.22
      lfo.connect(lfoDepth); lfoDepth.connect(trem.gain); lfo.start()
      for (let i = 0; i < J.CFG.MAX_LAYERS; i++) {
        const g = ctx.createGain(); g.gain.value = 0
        const f = ROOT * RATIOS[i % RATIOS.length], type = i < 4 ? 'sine' : 'triangle'
        const o1 = ctx.createOscillator(), o2 = ctx.createOscillator()
        o1.type = o2.type = type; o1.frequency.value = o2.frequency.value = f
        o1.detune.value = -3 - (i % 3); o2.detune.value = 3
        o1.connect(g); o2.connect(g); g.connect(filt); o1.start(); o2.start()
        layers.push({ g, o1, o2 })
      }
      const len = Math.floor(ctx.sampleRate * 0.08)
      noiseBuf = ctx.createBuffer(1, len, ctx.sampleRate)
      const d = noiseBuf.getChannelData(0)
      for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1
    }

    A.unlock = function () {
      if (!AC || A.unlocked) return A.unlocked
      try {
        const ctx = (A.ctx = A.ctx || new AC())
        if (ctx.state === 'suspended') ctx.resume().catch(() => {})
        if (!master) build(ctx)
        A.unlocked = true
        A.applyVolume()
        timer = root.setInterval(schedule, 60)
        nextTick = ctx.currentTime + 0.2
      } catch (e) { A.supported = false; A.ctx = null; warn(e) }
      return A.unlocked
    }
    A.ready = () => A.unlocked && !!A.ctx && A.ctx.state !== 'closed'
    A.applyVolume = function () {
      if (!A.ready()) return
      const v = getVol()
      master.gain.setTargetAtTime(J.masterGain(v.intensity, v.muted), A.ctx.currentTime, 0.05)
    }
    A.suspend = (on) => { if (!A.ctx) return; try { on ? A.ctx.suspend() : A.ctx.resume() } catch (_) { /* rien */ } }
    A.silent = () => { const v = getVol(); return !A.ready() || v.muted || v.intensity < 0.02 }

    /** nappe : appelée ~5 fois par seconde avec l'état de la ligne */
    A.drone = function (p) {
      if (!A.ready()) return
      dp = J.droneParams(p)
      const t = A.ctx.currentTime
      layers.forEach((L, i) => {
        L.g.gain.setTargetAtTime(J.layerGain(i, dp.layers) * 0.9, t, 0.35)
        L.o2.detune.setTargetAtTime(dp.detune * (1 + (i % 4) * 0.12), t, 0.3)
      })
      filt.frequency.setTargetAtTime(dp.cutoff, t, 0.4)
      lfo.frequency.setTargetAtTime(dp.tempo * 0.5, t, 0.5)
    }
    function noiseHit(when, f, q, vol, dur, type) {
      const ctx = A.ctx, s = ctx.createBufferSource(), bp = ctx.createBiquadFilter(), g = ctx.createGain()
      s.buffer = noiseBuf; bp.type = type; bp.frequency.value = f; bp.Q.value = q
      g.gain.setValueAtTime(0, when); g.gain.linearRampToValueAtTime(vol, when + 0.003); g.gain.exponentialRampToValueAtTime(0.0001, when + dur)
      s.connect(bp); bp.connect(g); g.connect(droneBus); s.start(when); s.stop(when + dur + 0.02)
    }
    function schedule() { // tic de machine au rythme de l'utilisation ; craquements quand une machine cale
      if (!A.ready() || !dp || A.silent() || A.ctx.state !== 'running') return
      const now = A.ctx.currentTime
      if (nextTick < now - 0.3) nextTick = now
      while (nextTick < now + 0.15) {
        if (dp.layers > 0) noiseHit(nextTick, 1500 + 500 * ((nextTick * 7) % 1), 1.1, 0.35, 0.05, 'bandpass')
        nextTick += 1 / dp.tempo
      }
      if (dp.crack > 0 && Math.random() < 0.08 + 0.3 * dp.crack) noiseHit(now + Math.random() * 0.05, 3500 + Math.random() * 2500, 0.8, 0.5 + 0.5 * dp.crack, 0.012 + Math.random() * 0.02, 'highpass')
    }

    /** une note de cloche ; `when` en secondes à partir de maintenant ; ne dépasse jamais l'enveloppe donnée */
    function bell(hz, when, vol, env, detuneCents) {
      const ctx = A.ctx, t0 = ctx.currentTime + when, g = ctx.createGain()
      const o1 = ctx.createOscillator(), o2 = ctx.createOscillator(), g2 = ctx.createGain()
      o1.type = 'sine'; o2.type = 'sine'
      o1.frequency.value = hz; o2.frequency.value = hz * 2.76
      if (detuneCents) o1.detune.value = detuneCents
      g2.gain.value = 0.18
      o1.connect(g); o2.connect(g2); g2.connect(g); g.connect(sfx)
      g.gain.setValueAtTime(0.0001, t0)
      for (const [t, k] of env) g.gain.linearRampToValueAtTime(Math.max(0.0001, vol * k), t0 + t)
      const end = t0 + J.envLen(env) + 0.05
      o1.start(t0); o2.start(t0); o1.stop(end); o2.stop(end)
    }
    A.chime = function (freqs, step, vol) { // l'onde : notes qui courent
      if (A.silent()) return
      freqs.forEach((f, i) => bell(f, i * step, vol == null ? 0.32 : vol, J.ENV.chime))
    }
    A.fanfare = function (n) { // seuil franchi : arpège majeur, accord final
      if (A.silent()) return
      const semis = [0, 4, 7, 12, 16, 19, 24, 28]
      const k = Math.min(semis.length, Math.max(3, n))
      for (let i = 0; i < k; i++) bell(hzOf(semis[i] - 5), i * 0.12, 0.26, J.ENV.chime)
      const tEnd = k * 0.12 + 0.05
      for (const s of [0, 4, 7, 12]) bell(hzOf(s + 7), tEnd, 0.2, J.ENV.chime)
    }
    A.alert = function (kind) { // note désaccordée : deux sons à un quart de ton, qui retombent
      if (A.silent()) return
      const f = kind === 'down' ? 233 : 277
      bell(f, 0, 0.3, J.ENV.alert, 0)
      bell(f * 1.0293, 0.012, 0.26, J.ENV.alert, -30)
      bell(f * 0.5, 0.0, 0.14, J.ENV.alert, 0)
    }
    A.tap = function () { // sonde de contrôle (tests) : un analyseur branché en dérivation sur le gain principal
      if (!A.ready()) return null
      if (!A.analyser) { A.analyser = A.ctx.createAnalyser(); A.analyser.fftSize = 2048; master.connect(A.analyser) }
      return A.analyser
    }
    A.stop = function () { if (timer) root.clearInterval(timer); timer = null }
    return A
  }

  /* ----------------------------------------------------------------- scène 3D : halos et anneaux pas chers */
  function makeSceneFx(app, getAmp) {
    const T = root.THREE
    if (!T || !app.look || !app.world || !app.world.st) return null
    const scene = app.look.scene, W = app.world
    let built = false, tex = null, ringGeo = null, planeGeo = null, comet = null
    const halos = {}, effects = [], tmp = new T.Vector3()
    let clock = 0, last = 0, raf = 0
    const col = (hex) => new T.Color(hex)
    const COLORS = { wave: '#00bfa5', cascade: '#18c964', down: '#ff7a00', starved: '#f5a800' }
    let frozen = false

    function build() {
      if (built) return
      built = true
      const c = document.createElement('canvas'); c.width = c.height = 128
      const x = c.getContext('2d'), gr = x.createRadialGradient(64, 64, 0, 64, 64, 64)
      gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)')
      x.fillStyle = gr; x.fillRect(0, 0, 128, 128)
      tex = new T.CanvasTexture(c)
      ringGeo = new T.RingGeometry(0.74, 1, 64); planeGeo = new T.PlaneGeometry(1, 1)
      for (const id in W.st) {
        const S = W.st[id]
        S.g.getWorldPosition(tmp)
        const g = new T.Group(); g.position.set(tmp.x, 0.1, tmp.z); g.visible = false
        const w = (S.I && S.I.W) || 4, d = (S.I && S.I.D) || 4
        const gm = new T.MeshBasicMaterial({ map: tex, color: col(COLORS.wave), transparent: true, opacity: 0, depthWrite: false, toneMapped: false, fog: false })
        const glow = new T.Mesh(planeGeo, gm); glow.rotation.x = -Math.PI / 2; glow.scale.set(w * 1.5, d * 1.5, 1); glow.renderOrder = 60; glow.raycast = () => {}
        const rm = new T.MeshBasicMaterial({ color: col(COLORS.wave), transparent: true, opacity: 0, side: T.DoubleSide, depthWrite: false, toneMapped: false, fog: false })
        const ring = new T.Mesh(ringGeo, rm); ring.rotation.x = -Math.PI / 2; ring.renderOrder = 61; ring.raycast = () => {}
        g.add(glow, ring); scene.add(g)
        // une « lampe » au-dessus de la station (Points : invisible pour la passe d'occlusion ambiante)
        const lg = new T.BufferGeometry(); lg.setAttribute('position', new T.BufferAttribute(new Float32Array([0, 2.3, 0]), 3))
        const lm = new T.PointsMaterial({ map: tex, color: col(COLORS.wave), size: Math.max(3.2, Math.min(w, d) * 0.9), sizeAttenuation: true, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false, fog: false })
        const lamp = new T.Points(lg, lm); lamp.frustumCulled = false; lamp.renderOrder = 62; g.add(lamp)
        halos[id] = { g, glow, ring, gm, rm, lm, w, d, ga: 0, ra: 0, rs: 1, c: null }
      }
      // des Points, pas des Sprites : la passe d'occlusion ambiante masque les Points et dessinerait un carré noir pour un Sprite
      const mk = (s) => {
        const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(new Float32Array(3), 3))
        const m = new T.PointsMaterial({ map: tex, color: col('#2ee6d0'), size: s, sizeAttenuation: true, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false, fog: false })
        const sp = new T.Points(geo, m); sp.frustumCulled = false; sp.renderOrder = 70; sp.visible = false; scene.add(sp); return sp
      }
      comet = [mk(5), mk(3.6), mk(2.4)]
    }

    const bump = (lt, rise, tau) => (lt < 0 ? 0 : lt < rise ? lt / rise : Math.exp(-(lt - rise) / tau))
    function paint(h, ga, ra, rs, hex) { if (ga > h.ga) h.ga = ga; if (ra > h.ra) { h.ra = ra; h.rs = rs }; h.c = hex }

    function step(dt) {
      clock += dt
      for (const id in halos) { const h = halos[id]; h.ga = 0; h.ra = 0; h.c = null }
      let cometOn = false
      for (let n = effects.length - 1; n >= 0; n--) {
        const e = effects[n], t = clock - e.t0
        if (t > e.len) { effects.splice(n, 1); continue }
        if (e.kind === 'wave') {
          for (const it of e.order) {
            const h = halos[it.id]; if (!h) continue
            const lt = t - it.depth * e.step
            if (lt < 0 || lt > 1.2) continue
            paint(h, bump(lt, 0.07, 0.3) * 0.85 * e.amp, Math.pow(1 - lt / 1.2, 1.4) * 0.95 * e.amp, 0.55 + 1.0 * ease(lt / 1.2), COLORS.wave)
          }
          if (comet && e.path.length) {
            cometOn = true
            for (let k = 0; k < comet.length; k++) {
              const u = (t - 0.11 * k) / e.step, sp = comet[k]
              if (u < -0.4 || u > e.path.length - 1 + 0.9) { sp.visible = false; continue }
              const f = clamp(u, 0, e.path.length - 1), i = Math.min(e.path.length - 2, Math.floor(f)), a = e.path[i], b = e.path[Math.min(e.path.length - 1, i + 1)] || a, q = e.path.length > 1 ? f - i : 0
              sp.position.set(a.x + (b.x - a.x) * q, 1.3, a.z + (b.z - a.z) * q)
              sp.material.opacity = e.amp * (1 - 0.3 * k) * clamp(Math.min((u + 0.4) / 0.4, (e.path.length - 1 + 0.9 - u) / 0.6), 0, 1)
              sp.visible = sp.material.opacity > 0.01
            }
          }
        } else if (e.kind === 'cascade') {
          for (const it of e.order) {
            const h = halos[it.id]; if (!h) continue
            const lt = t - it.depth * e.step
            if (lt < 0) continue
            const on = clamp(lt / 0.16, 0, 1), off = lt > e.hold ? clamp(1 - (lt - e.hold) / 1.1, 0, 1) : 1
            const pulse = lt < 0.9 ? Math.pow(1 - lt / 0.9, 1.3) : 0
            paint(h, on * off * 0.8 * e.amp, Math.max(pulse * 0.95, on * off * 0.55) * e.amp, 0.7 + 0.7 * ease(lt / 0.9), COLORS.cascade)
          }
        } else if (e.kind === 'alert') {
          const h = halos[e.id]; if (!h) continue
          const k = 0.5 - 0.5 * Math.cos(t * Math.PI * 2 * 1.25), fade = clamp((e.len - t) / 0.35, 0, 1) * clamp(t / 0.06, 0, 1) // deux battements
          paint(h, k * 0.75 * fade * e.amp, (0.35 + 0.6 * k) * fade * e.amp, 0.85 + 0.12 * k, COLORS[e.cls])
        }
      }
      if (!cometOn && comet) for (const sp of comet) sp.visible = false
      for (const id in halos) {
        const h = halos[id], on = h.ga > 0.004 || h.ra > 0.004
        h.g.visible = on
        if (!on) continue
        if (h.c) { h.gm.color.set(h.c); h.rm.color.set(h.c); h.lm.color.set(h.c) }
        h.gm.opacity = h.ga; h.rm.opacity = h.ra; h.lm.opacity = Math.min(1, h.ga * 0.95)
        h.ring.scale.set((h.w * 0.62) * h.rs, (h.d * 0.62) * h.rs, 1)
      }
      return effects.length > 0
    }
    function loop(now) {
      raf = 0
      const dt = frozen ? 0 : Math.min(0.05, (now - last) / 1000); last = now
      if (step(dt)) raf = root.requestAnimationFrame(loop)
    }
    function start(e) {
      build()
      e.t0 = clock; effects.push(e)
      if (!raf) { last = root.performance.now(); raf = root.requestAnimationFrame(loop) }
    }
    const orderOf = () => J.flowOrder(app.plan.stations)
    function pathOf(order) { // centroïde de chaque niveau du flux : le trajet de la comète
      const lv = []
      for (const it of order) {
        const h = halos[it.id]; if (!h) continue
        const L = lv[it.depth] || (lv[it.depth] = { x: 0, z: 0, n: 0 })
        L.x += h.g.position.x; L.z += h.g.position.z; L.n++
      }
      return lv.filter(Boolean).map((L) => ({ x: L.x / L.n, z: L.z / L.n }))
    }
    const levels = (order) => order.reduce((m, it) => Math.max(m, it.depth), 0) + 1
    return {
      levels: () => levels(orderOf()),
      wave(amp) {
        const amplitude = clamp(amp == null ? getAmp() : amp, 0, 1); if (amplitude < 0.02) return 0
        build()
        const order = orderOf(), lv = levels(order), stepS = clamp(1.5 / lv, 0.07, 0.2)
        start({ kind: 'wave', order, step: stepS, amp: amplitude, path: pathOf(order), len: lv * stepS + 1.5 })
        return { levels: lv, step: stepS }
      },
      cascade(amp) {
        const amplitude = clamp(amp == null ? getAmp() : amp, 0, 1); if (amplitude < 0.02) return 0
        build()
        const order = orderOf(), lv = levels(order), stepS = clamp(1.6 / lv, 0.08, 0.16)
        start({ kind: 'cascade', order, step: stepS, hold: 1.9, amp: amplitude, len: lv * stepS + 1.9 + 1.2 })
        return { levels: lv, step: stepS }
      },
      alert(id, kind, amp) {
        const amplitude = clamp(amp == null ? getAmp() : amp, 0, 1); if (amplitude < 0.02) return false
        build()
        if (!halos[id]) return false
        start({ kind: 'alert', id, cls: kind === 'down' ? 'down' : 'starved', amp: amplitude, len: J.CFG.ALERT_MAX_S - 0.2 })
        return true
      },
      active: () => effects.length,
      freeze: (on) => { frozen = !!on }, // pour les tests et captures : fige l'horloge des effets
      stepDt: (dt) => step(dt), // ... puis l'avance à la main
      halos: () => halos,
    }
  }

  /* ----------------------------------------------------------------- DOM : compteurs, bulles, bandeau, réglages */
  function makeDock(app, prefs, hooks) {
    const unit = (app.spec.product && app.spec.product.unit) || 'pièces'
    const el = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild }
    const dock = el(`<div class="fs-card jc-dock" id="jc-dock" aria-live="off">
      <div class="jc-chip" id="jc-chip" hidden></div>
      <div class="jc-rows"></div>
      <div class="jc-ctl">
        <button class="jc-mute" id="jc-mute" type="button" aria-label="Couper le son" title="Couper ou remettre le son"></button>
        <label for="jc-int" title="Dose de plaisir : animations, lumières et sons. 0 % : tout est coupé, sauf les chiffres.">Juice</label>
        <input class="fs-range" id="jc-int" type="range" min="0" max="100" step="5" value="${Math.round(prefs.intensity * 100)}" aria-label="Intensité du juice">
        <output id="jc-out"></output>
      </div>
    </div>`)
    const defs = [
      { k: 'out', lab: 'Débit prévu', tip: 'Production par jour prévue par la simulation avec vos réglages actuels.', fmt: (v) => nf.format(Math.round(v)), unit: unit + ' / j', dfmt: (d) => (d >= 0 ? '+' : '−') + nf.format(Math.abs(Math.round(d))), eps: (v) => Math.max(0.5, Math.abs(v) * 0.002) },
      { k: 'margin', lab: 'Marge / mois', tip: 'Marge prévue sur un mois de 22 jours, aux réglages actuels.', fmt: (v) => (v < 0 ? '−' : '') + nf.format(Math.abs(Math.round(v))) + ' €', unit: '', dfmt: (d) => (d >= 0 ? '+' : '−') + nf.format(Math.abs(Math.round(d))) + ' €', eps: (v) => Math.max(40, Math.abs(v) * 0.002) },
      { k: 'serv', lab: 'Livraison prévue', tip: 'Part du carnet de commandes que la production prévue couvre (100 % maximum).', fmt: (v) => Math.round(v * 100) + ' %', unit: '', dfmt: (d) => (d >= 0 ? '+' : '−') + Math.abs(Math.round(d * 100)) + ' pts', eps: () => 0.004 },
    ]
    const rows = dock.querySelector('.jc-rows')
    const M = {}
    for (const d of defs) {
      const r = el(`<div class="jc-row" data-k="${d.k}" title="${esc(d.tip)}"><span class="jc-lab">${esc(d.lab)}</span><div class="jc-line"><b class="jc-val">–</b><small class="jc-unit">${esc(d.unit)}</small></div><div class="jc-trail"><s class="jc-ghost"></s><i class="jc-delta"></i></div></div>`)
      rows.appendChild(r)
      M[d.k] = { def: d, meter: J.makeMeter({ eps: d.eps }), row: r, val: r.querySelector('.jc-val'), ghost: r.querySelector('.jc-ghost'), delta: r.querySelector('.jc-delta'), sv: '', sg: '', sd: '', dir: 0 }
    }
    document.body.appendChild(dock)
    const muteBtn = dock.querySelector('#jc-mute'), slider = dock.querySelector('#jc-int'), outEl = dock.querySelector('#jc-out'), chip = dock.querySelector('#jc-chip')
    const icon = (muted, off) => `<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M3 8v4h3l4 3.5v-11L6 8z" fill="currentColor"/>${muted || off ? '<path d="M13 7l5 6M18 7l-5 6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>' : '<path d="M13 7.5c1.3 1.4 1.3 3.6 0 5M15.5 5.5c2.6 2.7 2.6 6.3 0 9" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/>'}</svg>`
    const paintCtl = () => {
      outEl.textContent = Math.round(prefs.intensity * 100) + ' %'
      const off = !hooks.audio.supported
      muteBtn.innerHTML = icon(prefs.muted, off); muteBtn.classList.toggle('on', !prefs.muted && !off)
      muteBtn.setAttribute('aria-pressed', String(prefs.muted)); muteBtn.disabled = off
      muteBtn.title = off ? 'Son indisponible dans ce navigateur (les effets visuels restent actifs)' : prefs.muted ? 'Remettre le son' : 'Couper le son'
      dock.classList.toggle('jc-off', prefs.intensity < 0.02)
    }
    muteBtn.addEventListener('click', () => { prefs.muted = !prefs.muted; savePrefs(prefs); hooks.audio.unlock(); hooks.audio.applyVolume(); paintCtl() })
    slider.addEventListener('input', () => { prefs.intensity = clamp(Number(slider.value) / 100, 0, 1); savePrefs(prefs); hooks.audio.applyVolume(); paintCtl() })
    paintCtl()

    function pop(node) { try { node.animate([{ transform: 'scale(0.5)', opacity: 0 }, { transform: 'scale(1.22)', opacity: 1, offset: 0.55 }, { transform: 'scale(1)', opacity: 1 }], { duration: 420, easing: 'cubic-bezier(.2,.8,.3,1)' }) } catch (_) { /* rien */ } }
    function flash(m, up) {
      m.row.classList.remove('up', 'dn'); void m.row.offsetWidth; m.row.classList.add(up ? 'up' : 'dn')
    }
    const nowMs = () => root.performance.now()
    return {
      dock,
      /** valeurs mesurées : { out, margin, serv } ; chaque appel peut lancer un défilement */
      feed(v) {
        const t = nowMs()
        for (const k in M) {
          const m = M[k]; if (v[k] == null) { m.row.hidden = true; continue }
          m.row.hidden = false
          const before = m.meter.view(t).target
          if (m.meter.set(v[k], t)) {
            if (prefs.intensity < 0.02) { /* pas d'effet, juste le chiffre */ }
            else { pop(m.delta); flash(m, v[k] > before) }
          }
        }
      },
      /** met à jour le texte ; renvoie vrai tant que quelque chose bouge (pour garder la boucle d'animation) */
      paint() {
        const t = nowMs(), calm = prefs.intensity < 0.02
        let busy = false
        for (const k in M) {
          const m = M[k], vw = m.meter.view(t); if (!vw.ready) continue
          const sv = m.def.fmt(calm ? vw.target : vw.value)
          if (sv !== m.sv) { m.val.textContent = sv; m.sv = sv }
          const show = !calm && vw.active && Math.abs(vw.delta) > m.def.eps(vw.target)
          const sg = show ? m.def.fmt(vw.ghost) : '', sd = show ? m.def.dfmt(vw.delta) : ''
          if (sg !== m.sg) { m.ghost.textContent = sg; m.sg = sg }
          if (sd !== m.sd) { m.delta.textContent = sd; m.sd = sd }
          const dir = show ? (vw.delta > 0 ? 1 : -1) : 0
          if (dir !== m.dir) { m.row.dataset.dir = dir > 0 ? 'up' : dir < 0 ? 'dn' : ''; m.dir = dir }
          m.row.classList.toggle('jc-live', show)
          m.delta.style.opacity = show ? String(clamp(vw.left * 4, 0, 1)) : '0'
          m.ghost.style.opacity = show ? String(0.2 + 0.5 * clamp(vw.left * 3, 0, 1)) : '0'
          if (vw.moving || show) busy = true
        }
        return busy
      },
      chip(text, cls) {
        chip.textContent = text; chip.className = 'jc-chip ' + (cls || ''); chip.hidden = false
        clearTimeout(chip._t); chip._t = setTimeout(() => { chip.hidden = true }, J.CFG.ALERT_MAX_S * 1000)
      },
      banner(items) {
        const b = el(`<div class="jc-banner" role="status"><div class="jc-conf">${Array.from({ length: 16 }, (_, i) => `<i style="--x:${((i * 37) % 100) - 50}px;--d:${(i % 5) * 0.06}s;--h:${(i * 53) % 360}"></i>`).join('')}</div><b>${esc(items[0].title)}</b>${items.map((x, i) => `<span>${esc(i ? x.title + ' : ' + x.sub : x.sub)}</span>`).join('')}</div>`)
        document.body.appendChild(b)
        setTimeout(() => { b.classList.add('out'); setTimeout(() => b.remove(), 600) }, 3800)
      },
      paintCtl,
    }
  }

  /* ----------------------------------------------------------------- lecture de l'état public de l'usine */
  const JOURS = () => (FS.Carnet && FS.Carnet.JOURS) || 22
  function readMetrics(app) {
    const G = app.gestion
    if (G && G.last && G.last.eco && G.last.res) {
      const eco = G.last.eco, res = G.last.res
      const co = G.co, per = co && co.mois ? co.mois.plannedOrders / JOURS() : 0
      return { out: eco.out, margin: eco.margin * JOURS(), serv: per > 0 ? J.serviceForecast(eco.out, per) : null, bn: res.bottleneck }
    }
    const r = app.forecastRes
    if (r && Number.isFinite(r.perDay)) return { out: r.perDay, margin: null, serv: null, bn: r.bottleneck }
    return null
  }
  /** état des machines : actives, en panne, utilisation, et part de temps « sans rien à faire » de chaque station */
  function sampleLine(app) {
    const sim = app.sim, world = app.world
    let active = 0, total = 0, down = 0, busyS = 0, allS = 0
    const st = {}
    for (const id in world.st) {
      const S = world.st[id], s = sim.st[id]; if (!s) continue
      const pm = (S.I && S.I.pm) || 1, svs = s.servers.filter((x) => !x.retire)
      const nPhys = Math.ceil(svs.length / pm)
      let stDown = false
      for (let k = 0; k < nPhys; k++) {
        const g = svs.slice(k * pm, k * pm + pm); total++
        if (g.some((x) => x.state === 'busy')) active++
        if (g.some((x) => x.state === 'down')) { down++; stDown = true }
      }
      for (const x of svs) { allS++; if (x.state === 'busy') busyS++ }
      const keys = Object.keys(s.inputs)
      const head = keys.length === 1 && keys[0] === '$src' // tête de ligne : la matière arrive par lots, pas « affamée »
      const hungry = !head && svs.length > 0 && svs.every((x) => x.state === 'idle') && keys.every((k) => s.inputs[k].length < (s.batch || 1))
      st[id] = { down: stDown, idleNoWork: hungry ? 1 : 0 }
    }
    return { active, total, down, util: allS ? busyS / allS : 0, st }
  }

  /* ----------------------------------------------------------------- assemblage */
  function start(app) {
    const prefs = loadPrefs()
    const vol = () => prefs
    const audio = makeAudio(vol)
    const fx = (() => { try { return makeSceneFx(app, () => (prefs.intensity < 0.02 ? 0 : 0.45 + 0.55 * prefs.intensity)) } catch (e) { warn(e); return null } })()
    const dock = makeDock(app, prefs, { audio })
    const nowS = () => root.performance.now() / 1000
    let rafUI = 0
    const kick = () => { if (!rafUI) rafUI = root.requestAnimationFrame(uiLoop) }
    function uiLoop() { rafUI = 0; if (dock.paint()) kick() }

    // geste de l'utilisateur : la politique d'autoplay autorise alors le son
    const gestures = ['pointerdown', 'keydown', 'touchstart']
    const onGesture = () => { if (audio.unlock()) gestures.forEach((g) => root.removeEventListener(g, onGesture, true)) }
    gestures.forEach((g) => root.addEventListener(g, onGesture, { capture: true, passive: true }))
    document.addEventListener('visibilitychange', () => audio.suspend(document.hidden))

    const nameOf = (id) => (app.plan.byId[id] && app.plan.byId[id].name) || id
    const J2 = {
      wave(gain) {
        const g = gain == null ? 0.12 : gain, r = fx && fx.wave()
        if (fx && !r) return false // intensité nulle : rien du tout
        const n = Math.min(5, r ? r.levels : 3)
        audio.chime(J.arpeggio(g, n), r ? (r.step * r.levels) / n : 0.1, 0.42) // les notes courent avec le front de l'onde
        return true
      },
      cascade(items) {
        const r = fx && fx.cascade()
        if (r || !fx) audio.fanfare(Math.min(8, r ? r.levels : 5))
        if (items && items.length && prefs.intensity >= 0.02) dock.banner(items)
        return !!r
      },
      alert(id, kind) { const ok = fx ? fx.alert(id, kind) : prefs.intensity >= 0.02; if (ok) { audio.alert(kind); dock.chip((kind === 'down' ? 'Panne : ' : 'À sec : ') + nameOf(id), kind === 'down' ? 'dn' : 'wn') } return !!ok },
      setIntensity(v) { prefs.intensity = clamp(Number(v), 0, 1); savePrefs(prefs); audio.applyVolume(); dock.paintCtl() },
      mute(on) { prefs.muted = !!on; savePrefs(prefs); audio.applyVolume(); dock.paintCtl() },
      prefs, audio, fx, dock, nowS,
      state: { wave: null, lastWave: -1e9, hist: 0, alerts: 0, waves: 0, cascades: 0, log: [] }, // log : derniers événements (diagnostic)
    }
    app.juice = J2

    const gate = J.makeAlertGate()
    const starve = {}
    let lastPoll = nowS()
    const st = J2.state
    st.hist = app.gestion && app.gestion.co ? app.gestion.co.hist.length : 0

    function poll() {
      try {
        const t = nowS(), dt = Math.min(1, t - lastPoll); lastPoll = t
        const m = readMetrics(app)
        if (m) {
          dock.feed(m); kick()
          if (t - st.lastWave >= J.CFG.WAVE_COOLDOWN) {
            const w = J.waveStep(st.wave, m)
            st.wave = w.state
            if (w.fire) { st.lastWave = t; st.waves++; st.log.push({ t: +t.toFixed(1), what: 'onde', gain: +w.gain.toFixed(3), bnChanged: w.bnChanged }); if (st.log.length > 60) st.log.shift(); J2.wave(w.gain) }
          }
        }
        // fin de mois : seuils franchis
        const co = app.gestion && app.gestion.co
        if (co && co.hist.length !== st.hist) {
          const grown = co.hist.length > st.hist
          st.hist = co.hist.length
          if (grown) { const items = J.milestones(co.hist); if (items.length) { st.cascades++; st.log.push({ t: +t.toFixed(1), what: 'seuil', kinds: items.map((x) => x.kind) }); J2.cascade(items) } }
        }
        // machines : nappe sonore et alertes
        if (app.world && app.sim && !app.paused) {
          const s = sampleLine(app)
          audio.drone({ active: s.active, total: s.total, util: s.util, down: s.down })
          const a = 1 - Math.exp(-dt / 3)
          for (const id in s.st) {
            starve[id] = starve[id] == null ? s.st[id].idleNoWork : starve[id] + (s.st[id].idleNoWork - starve[id]) * a
            const kind = gate.feed(id, { down: s.st[id].down, starve: starve[id] }, t)
            if (kind) { st.alerts++; st.log.push({ t: +t.toFixed(1), what: 'alerte ' + kind, id }); if (st.log.length > 60) st.log.shift(); J2.alert(id, kind) }
          }
        }
      } catch (e) { warn(e) }
    }
    root.setInterval(poll, 200)
    poll()
  }

  function boot() {
    let waited = 0
    const go = () => {
      const app = root.factory
      if (app && app.sim && app.world && app.look && !app.juice) {
        const ready = (app.gestion && app.gestion.last) || waited > 4000
        if (ready) { try { start(app) } catch (e) { warn(e) } return }
      }
      if (waited > 120000) return
      waited += 120; setTimeout(go, 120)
    }
    go()
  }
  boot()
})(typeof globalThis !== 'undefined' ? globalThis : window)
