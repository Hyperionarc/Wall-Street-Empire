/*
 * Gestion : couche « chef d'entreprise » posée sur le moteur de simulation.
 *  - économie par jour (CA, matières, salaires, amortissement, entretien, en-cours, frais fixes) ;
 *  - robotiser un poste manuel (cadence, régularité, pannes, investissement, effectif) ;
 *  - politique RH (salaire face au marché, prime, congés) -> productivité, absentéisme, rotation ;
 *  - carte « et si ? » : prévision chiffrée de chaque action AVANT de l'acheter.
 *
 * Tous les coefficients ci-dessous sont des HYPOTHÈSES DE JEU (elles sont affichées comme telles) :
 * à calibrer avec la littérature (salaire d'efficience, absentéisme, rotation) avant un usage en école.
 * Les prévisions sont de vraies simulations du moteur (FS.forecast), jamais des formules d'approximation.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))

  /* ---------- hypothèses : investissement (€) et effectif par machine ---------- */
  const MACH = {
    bench: { capex: 4000, crew: 1 }, laser: { capex: 180000, crew: 0.5 }, tunnel: { capex: 260000, crew: 0.3 },
    vision: { capex: 90000, crew: 0.2 }, packer: { capex: 70000, crew: 0.3 }, cnc: { capex: 240000, crew: 0.5 },
    cell: { capex: 120000, crew: 0.4 }, oven: { capex: 150000, crew: 0.3 }, robot: { capex: 140000, crew: 0.25 },
    press: { capex: 200000, crew: 0.4 }, winder: { capex: 160000, crew: 0.4 }, mixer: { capex: 110000, crew: 0.3 },
    filler: { capex: 280000, crew: 0.4 }, formation: { capex: 300000, crew: 0.3 }, tank: { capex: 130000, crew: 0.2 },
    coater: { capex: 600000, crew: 0.5 }, smt: { capex: 450000, crew: 0.5 }, tester: { capex: 80000, crew: 0.4 },
    turntable: { capex: 60000, crew: 0.3 }, cage: { capex: 90000, crew: 0.4 }, bay: { capex: 350000, crew: 1.5 },
    chamber: { capex: 500000, crew: 0.5 }, kitting: { capex: 50000, crew: 0.8 }, stacker: { capex: 350000, crew: 0.4 },
    spiral: { capex: 320000, crew: 0.3 }, rollers: { capex: 220000, crew: 0.4 },
  }
  // cellule robotisée qui remplace un poste manuel (bench) : plus rapide, plus régulière, mais elle tombe en panne
  const ROBOT = { capex: 140000, ctK: 0.55, cv: 0.04, mtbf: 5 * 3600, mttr: 12 * 60, crew: 0.25 }
  const HR0 = { wr: 1, bonus: 0, leave: 0 } // salaire / marché, prime (part du salaire), jours de congé en plus
  const ECO0 = { price: 1, material: 0.5, wage: 90, fixed: 0, clearance: 0.6, amortYears: 8, maintPct: 0.04, wipRate: 0.15, days: 330 }

  const baseOf = (d) => d.baseMachine || d.machine
  const kindOf = (d) => MACH[baseOf(d)] || { capex: 150000, crew: 0.4 }
  const isManual = (d) => baseOf(d) === 'bench'
  const crewOf = (d, robot) => (robot ? ROBOT.crew : isManual(d) ? d.operators || 1 : kindOf(d).crew)

  /** effets de la politique RH sur les postes manuels (neutres quand wr=1, prime=0, congés=0) */
  function hrEffects(h) {
    h = Object.assign({}, HR0, h)
    const raw = (x) => {
      const prodW = 1 + 0.08 * Math.tanh(2.2 * (x.wr - 1)) // salaire d'efficience, rendements décroissants
      const prodB = 1 + 0.08 * (1 - Math.exp(-12 * x.bonus)) // prime : plafonnée
      const abs = clamp(0.06 - 0.003 * x.leave - 0.04 * (x.wr - 1), 0.02, 0.1) // absentéisme
      const cap = 1 - abs - x.leave / 220 // les congés en plus retirent de la capacité
      const turn = clamp(0.25 - 0.4 * (x.wr - 1) - 0.012 * x.leave - 0.5 * x.bonus, 0.04, 0.5) // rotation annuelle
      const learn = 1 - turn * 0.031 // temps de remise à niveau des remplaçants
      return { prodW, prodB, abs, cap, turn, learn }
    }
    const a = raw(h), b = raw(HR0)
    const mult = (a.prodW * a.prodB * a.cap * a.learn) / (b.prodW * b.prodB * b.cap * b.learn)
    return { mult, cvK: clamp(1 + 1.2 * (a.turn - b.turn), 0.6, 1.5), abs: a.abs, turn: a.turn, prodW: a.prodW, prodB: a.prodB }
  }

  /** surcharges de simulation pour une configuration : cfg = { servers:{id:slots}, ct:{id:nominal}, buffer:{id}, robot:{id:true}, hr } */
  function overrides(plan, cfg) {
    const hr = hrEffects(cfg.hr)
    const o = {}
    for (const d of plan.stations) {
      const nom = cfg.ct && cfg.ct[d.id] != null ? cfg.ct[d.id] : d.ct
      const x = { servers: cfg.servers && cfg.servers[d.id] != null ? cfg.servers[d.id] : d.servers, buffer: cfg.buffer && cfg.buffer[d.id] != null ? cfg.buffer[d.id] : d.buffer }
      if (cfg.robot && cfg.robot[d.id]) Object.assign(x, { ct: nom * ROBOT.ctK, cv: ROBOT.cv, mtbf: ROBOT.mtbf, mttr: ROBOT.mttr })
      else if (isManual(d)) Object.assign(x, { ct: nom / hr.mult, cv: d.cv * hr.cvK })
      else x.ct = nom
      o[d.id] = x
    }
    return o
  }

  /** compte de résultat par jour pour une prévision `res` (sortie de FS.forecast) */
  function economics(plan, spec, cfg, res) {
    const E = Object.assign({}, ECO0, spec.eco || {})
    const hr = hrEffects(cfg.hr), h = Object.assign({}, HR0, cfg.hr)
    const shifts = (spec.calendar && spec.calendar.shifts) || 2
    let heads = 0, capex = 0
    for (const d of plan.stations) {
      const pm = Math.max(1, d.perMachine || 1), slots = res.servers[d.id], n = slots / pm, robot = !!(cfg.robot && cfg.robot[d.id])
      heads += n * crewOf(d, robot) * shifts
      capex += n * (robot ? ROBOT.capex : kindOf(d).capex)
    }
    const out = res.perDay, scrap = res.scrapPerDay || 0, D = plan.perDay
    const sold = Math.min(out, D), unsold = Math.max(0, out - D)
    const revenue = sold * E.price + unsold * E.price * E.clearance
    const materials = (out + scrap) * E.material
    const labor = heads * E.wage * h.wr * (1 + h.bonus) * (1 + 0.4 * hr.turn)
    const amort = capex / (E.amortYears * E.days)
    const maint = (capex * E.maintPct) / E.days
    const wip = (res.wip * plan.perToken * E.material * E.wipRate) / E.days
    const margin = revenue - materials - labor - amort - maint - wip - E.fixed
    return { revenue, materials, labor, amort, maint, wip, fixed: E.fixed, margin, heads, capex, sold, unsold, out, hr }
  }

  FS.Gestion = { MACH, ROBOT, HR0, ECO0, hrEffects, overrides, economics, isManual, crewOf, kindOf }

  if (typeof document === 'undefined') return

  /* ===================== interface ===================== */
  const nf = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 })
  const eur = (v) => (v < 0 ? '−' : '') + nf.format(Math.abs(Math.round(v))) + ' €'
  const sgn = (v, f) => (v >= 0 ? '+' : '−') + f(Math.abs(v))
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
  const $ = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild }


  // cellule robotisée compacte (même empreinte qu'un établi : 2,2 x 1,8 m)
  if (FS.Kit && FS.Kit.def) {
    const K = FS.Kit, V = (x, y, z) => new root.THREE.Vector3(x, y, z)
    K.def('cobot', (o) => {
      const w = 2.2, d = 1.8
      const { g, M, body } = K.sideBase(o, w, d)
      K.box(g, w, 0.04, d, K.paint('#9aa0a6', 0.7), 0, 0, 0, { r: 0.01 })
      K.fence(g, w, d, 1.6, 'nz', 1.2)
      K.box(g, 0.9, 0.8, 0.7, M.dark, -0.5, 0, -0.4, { r: 0.04 })
      K.box(g, 0.8, 0.05, 0.6, M.steel, -0.5, 0.8, -0.4)
      K.box(g, 0.6, 0.85, 0.6, body, 0.65, 0, 0.4, { r: 0.04 })
      const arm = K.arm(g, 0.45, 0, 0.1, o.accent || K.C.orange, 0.8)
      K.live(arm.g)
      return K.finish({
        g, kind: 'side', w, d, h: 1.9, entry: V(-0.5, 0.9, -d / 2 - 0.1), work: K.workFixed(-0.5, 0.86, -0.4),
        anim(s) {
          const run = s.state === 'busy', t = run ? s.t * 1.6 + s.k : 0
          arm.pose(-1.0 + Math.sin(t * 0.8) * 0.5, run ? 0.5 + Math.sin(t) * 0.25 : 0.2, run ? 1.4 + Math.sin(t * 1.3) * 0.3 : 1.9, 0, run ? 0.9 + Math.sin(t * 2) * 0.2 : 1.2, run ? 0.6 : 0)
        },
      }, o, [-1.0, 1.6, -0.8])
    })
  }

  const realDefine = FS.define
  FS.define = function (spec) {
    realDefine(spec)
    const go = () => (root.factory && root.factory.spec === spec ? init(root.factory) : setTimeout(go, 40))
    go()
  }

  function init(app) {
    const { plan, sim, world, spec } = app
    if (!spec.eco || app.gestion) return
    const G = (app.gestion = { cfg: { servers: {}, ct: {}, buffer: {}, robot: {}, hr: Object.assign({}, HR0) }, last: null, base: null })
    const E = Object.assign({}, ECO0, spec.eco)
    app.nom = {}
    for (const d of plan.stations) app.nom[d.id] = d.ct
    G.cfg.ct = app.nom
    const live = (id) => sim.st[id].servers.filter((x) => !x.retire).length
    const cfgNow = () => {
      const c = { servers: {}, ct: app.nom, buffer: {}, robot: G.cfg.robot, hr: G.cfg.hr }
      for (const d of plan.stations) { c.servers[d.id] = live(d.id); c.buffer[d.id] = sim.st[d.id].cap }
      return c
    }
    const fc = (cfg) => FS.forecast(plan, overrides(plan, cfg), { days: 4, warm: 0.4, release: sim.release })

    // la simulation affichée et les prévisions du moteur voient aussi le robot et les effets RH
    const origOver = sim.overrides.bind(sim)
    sim.overrides = () => { const o = origOver(), x = overrides(plan, cfgNow()); for (const id in o) Object.assign(o[id], { cv: x[id].cv, mtbf: x[id].mtbf, mttr: x[id].mttr }); return o }

    function applyLive(id) {
      const d = plan.byId[id], s = sim.st[id], x = overrides(plan, cfgNow())[id]
      s.cv = x.cv != null ? x.cv : d.cv
      s.mtbf = x.mtbf != null ? x.mtbf : d.mtbf
      s.mttr = x.mttr != null ? x.mttr : d.mttr
      for (const sv of s.servers) sv.ttf = s.mtbf > 0 ? Math.min(sv.ttf, s.mtbf * (0.4 + Math.random())) : Infinity
      s.ct = Math.max(0.01, x.ct)
    }
    for (const d of plan.stations) d.baseMachine = d.machine
    function reskin(id, robot) { // remplace les machines affichées de la station : établis <-> cellules robotisées
      const d = plan.byId[id], S = world.st[id]
      d.machine = robot ? 'cobot' : d.baseMachine
      const n = S.machines.length
      S.machines.forEach((m) => S.local.remove(m.wrap)); S.machines.length = 0
      for (let k = 0; k < n; k++) world._addMachine(S, k, true)
    }
    const applyAll = () => { for (const d of plan.stations) if (isManual(d) || G.cfg.robot[d.id]) applyLive(d.id) }

    // les curseurs et boutons du moteur passent par ces fonctions : on y ajoute le recalcul économique
    const oSet = app.setMachines, oCT = app.setCT, oBuf = app.setBuffer
    app.setMachines = (id, n) => { oSet(id, n); refresh() }
    app.setCT = (id, v) => { app.nom[id] = v; applyLive(id); oCT(id, sim.st[id].ct); refresh() }
    app.setBuffer = (id, v) => { oBuf(id, v); refresh() }

    /* ---- panneau de gauche : résultat et RH */
    const card = $(`<div class="fs-card fs-fade fs-hidden fs-gest">
      <div class="fs-lab">Résultat par jour</div>
      <div class="fs-big" id="gs-m">…<small>/ jour</small></div>
      <div class="gs-lines" id="gs-l"></div>
      <div class="fs-lab gs-h">Politique RH</div>
      <div class="fs-ctl"><label>Salaire / marché</label><input class="fs-range" type="range" data-h="wr" min="0.8" max="1.4" step="0.01" value="1"><output data-o="wr">100 %</output></div>
      <div class="fs-ctl"><label>Prime</label><input class="fs-range" type="range" data-h="bonus" min="0" max="0.2" step="0.005" value="0"><output data-o="bonus">0 %</output></div>
      <div class="fs-ctl"><label>Congés en +</label><input class="fs-range" type="range" data-h="leave" min="0" max="10" step="1" value="0"><output data-o="leave">0 j</output></div>
      <div class="gs-fx" id="gs-fx"></div>
      <div class="gs-note">Hypothèses du jeu, à calibrer. Les postes manuels (en bleu clair sur la ligne) réagissent à la politique RH.</div>
    </div>`)
    document.body.appendChild(card)
    const q = (s) => card.querySelector(s)
    card.addEventListener('input', (e) => {
      const k = e.target.dataset && e.target.dataset.h
      if (!k) return
      G.cfg.hr[k] = Number(e.target.value)
      q(`[data-o="${k}"]`).textContent = k === 'leave' ? e.target.value + ' j' : Math.round(e.target.value * 100) + ' %'
      applyAll()
      oBuf(plan.stations[0].id, sim.st[plan.stations[0].id].cap) // déclenche la remise à zéro de la fenêtre de mesure
      refresh()
    })

    let timer = null
    function refresh() {
      clearTimeout(timer)
      timer = setTimeout(() => {
        const cfg = cfgNow(), res = fc(cfg), eco = economics(plan, spec, cfg, res)
        G.last = { cfg, res, eco }
        paint(eco, res)
        paintWhatIf()
      }, 160)
    }
    function paint(eco, res) {
      const m = q('#gs-m')
      m.firstChild.nodeValue = (eco.margin >= 0 ? '+' : '−') + nf.format(Math.abs(Math.round(eco.margin))) + ' €'
      m.style.color = eco.margin >= 0 ? 'var(--fs-busy)' : 'var(--fs-down)'
      const L = (a, b, c) => `<div class="gs-r"><span>${a}</span><b${c ? ` class="${c}"` : ''}>${b}</b></div>`
      q('#gs-l').innerHTML =
        L('Chiffre d\'affaires', eur(eco.revenue)) + L('Matières', eur(-eco.materials)) + L('Salaires', eur(-eco.labor)) +
        L('Amortissement + entretien', eur(-(eco.amort + eco.maint))) + L('Frais fixes + en-cours', eur(-(eco.fixed + eco.wip))) +
        L('Production / demande', `${nf.format(eco.out)} / ${nf.format(plan.perDay)}`, eco.out < plan.perDay ? 'neg' : '') +
        (eco.unsold > 1 ? L('Invendus bradés', nf.format(eco.unsold), 'neg') : '') +
        L('Effectif', `${nf.format(eco.heads)} pers.`) + L('Investissement', `${(eco.capex / 1e6).toFixed(2).replace('.', ',')} M€`)
      const h = hrEffects(G.cfg.hr)
      q('#gs-fx').innerHTML = `Postes manuels ×${h.mult.toFixed(2).replace('.', ',')} · absentéisme ${(h.abs * 100).toFixed(1).replace('.', ',')} % · rotation ${Math.round(h.turn * 100)} %/an`
    }

    /* ---- « et si ? » dans l'inspecteur */
    const insp = document.getElementById('fs-insp')
    const variants = (id) => {
      const d = plan.byId[id], S = world.st[id], pm = S.I.pm, n = live(id), v = []
      const robot = !!G.cfg.robot[id], base = cfgNow()
      if (Math.ceil(n / pm) < S.I.Pmax) v.push({ key: 'plus', label: '+1 machine', cfg: Object.assign({}, base, { servers: Object.assign({}, base.servers, { [id]: n + pm }) }) })
      if (Math.ceil(n / pm) > 1) v.push({ key: 'moins', label: '−1 machine', cfg: Object.assign({}, base, { servers: Object.assign({}, base.servers, { [id]: n - pm }) }) })
      if (isManual(d)) v.push({ key: 'robot', label: robot ? 'Revenir au manuel' : 'Robotiser le poste', cfg: Object.assign({}, base, { robot: Object.assign({}, base.robot, { [id]: !robot }) }) })
      return v
    }
    let wiToken = 0
    function paintWhatIf() {
      const box = insp && insp.querySelector('.gs-wi')
      if (!box || !app.sel || !G.last) return
      const id = app.sel, tok = ++wiToken, vs = variants(id), base = G.last.eco, baseRes = G.last.res
      box.innerHTML = '<div class="fs-lab">Et si… ?</div>' + vs.map((v) => `<div class="gs-v" data-k="${v.key}"><button class="fs-btn">${v.label}</button><span class="gs-d">calcul…</span></div>`).join('')
      let i = 0
      const next = () => {
        if (tok !== wiToken || i >= vs.length) return
        const v = vs[i++], res = fc(v.cfg), eco = economics(plan, spec, v.cfg, res), el = box.querySelector(`[data-k="${v.key}"] .gs-d`)
        if (el) {
          const dm = eco.margin - base.margin, dq = res.perDay - baseRes.perDay, dc = eco.capex - base.capex
          const pay = dc > 0 ? (dm > 0 ? `retour ${nf.format(dc / dm)} j` : 'ne se rembourse pas') : 'sans investissement'
          const flat = Math.abs(dq) < baseRes.perDay * 0.01
          el.innerHTML = `<b class="${flat ? '' : dq >= 0 ? 'pos' : 'neg'}">${flat ? '≈ 0' : sgn(dq, (x) => nf.format(x))}</b> ${esc(spec.product.unit)}/j · <b class="${dm >= 0 ? 'pos' : 'neg'}">${sgn(dm, (x) => nf.format(x))} €</b>/j · ${pay}<br><small>goulot → ${esc(plan.byId[res.bottleneck].name)}</small>`
        }
        setTimeout(next, 0)
      }
      setTimeout(next, 0)
      box.onclick = (e) => {
        const b = e.target.closest('.gs-v'); if (!b) return
        const v = vs.find((x) => x.key === b.dataset.k); if (!v) return
        if (v.key === 'robot') { G.cfg.robot[id] = !G.cfg.robot[id]; reskin(id, G.cfg.robot[id]); applyLive(id); app.setCT(id, app.nom[id]); app.select(id) }
        else app.setMachines(id, Math.ceil((v.key === 'plus' ? live(id) + world.st[id].I.pm : live(id) - world.st[id].I.pm) / world.st[id].I.pm))
      }
    }
    new MutationObserver(() => {
      if (!insp.classList.contains('on') || insp.querySelector('.gs-wi')) return
      const slot = $('<div class="gs-wi"></div>')
      insp.insertBefore(slot, insp.querySelector('.fs-formula'))
      paintWhatIf()
    }).observe(insp, { childList: true })

    // les stations manuelles sont repérables dans la liste
    document.querySelectorAll('.fs-st').forEach((r) => { if (isManual(plan.byId[r.dataset.id])) r.classList.add('gs-manual') })
    refresh()
    app.gestion.refresh = refresh
    app.gestion.eval = (cfg) => { const c = cfg || cfgNow(), res = fc(c); return { res, eco: economics(plan, spec, c, res) } }
  }
})(typeof globalThis !== 'undefined' ? globalThis : window)
