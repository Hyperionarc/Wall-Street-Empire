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
  // hypothèses de l'atelier : taux de charge moyen des machines, prix du kWh, seuil de bruit (dB) au-delà duquel l'équipe pâtit, coût par dB au-dessus (part du salaire)
  const ATELIER = { load: 0.6, kwh: 0.15, dbMax: 75, dbCost: 0.006 }
  const HR0 = { wr: 1, bonus: 0, leave: 0 } // salaire / marché, prime (part du salaire), jours de congé en plus
  const ECO0 = { price: 1, material: 0.5, wage: 90, fixed: 0, clearance: 0.6, amortYears: 8, maintPct: 0.04, wipRate: 0.15, days: 330 }

  const baseOf = (d) => d.baseMachine || d.machine
  const kindOf = (d) => MACH[baseOf(d)] || { capex: 150000, crew: 0.4 }
  const isManual = (d) => baseOf(d) === 'bench'
  /** paramètres de simulation d'une station avant pièces d'atelier (manuelle ou robotisée) */
  const baseParams = (d, robot) => (robot ? { ct: d.ct * ROBOT.ctK, cv: ROBOT.cv, mtbf: ROBOT.mtbf, mttr: ROBOT.mttr, yield: d.yield } : { ct: d.ct, cv: d.cv, mtbf: d.mtbf, mttr: d.mttr, yield: d.yield })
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

  /** pièces de l'atelier (FS.Atelier, atelier.js) : famille du catalogue d'une station (null : pas d'atelier) et choix en cours */
  const A = () => FS.Atelier
  const atelierKind = (d, robot) => (A() ? (robot ? 'robot' : A().kindOf(baseOf(d))) : null)
  const partsOf = (cfg, d, robot) => { const k = atelierKind(d, robot), c = k && cfg.parts && cfg.parts[d.id]; return c && !A().isDefault(k, c) ? { kind: k, choix: c } : null }

  /** surcharges de simulation pour une configuration : cfg = { servers:{id:slots}, ct:{id:nominal}, buffer:{id}, robot:{id:true}, hr, parts:{id:{emplacement:option}} } */
  function overrides(plan, cfg) {
    const hr = hrEffects(cfg.hr)
    const o = {}
    for (const d of plan.stations) {
      const nom = cfg.ct && cfg.ct[d.id] != null ? cfg.ct[d.id] : d.ct
      const robot = !!(cfg.robot && cfg.robot[d.id])
      const x = { servers: cfg.servers && cfg.servers[d.id] != null ? cfg.servers[d.id] : d.servers, buffer: cfg.buffer && cfg.buffer[d.id] != null ? cfg.buffer[d.id] : d.buffer }
      if (robot) Object.assign(x, { ct: nom * ROBOT.ctK, cv: ROBOT.cv, mtbf: ROBOT.mtbf, mttr: ROBOT.mttr })
      else if (isManual(d)) Object.assign(x, { ct: nom / hr.mult, cv: d.cv * hr.cvK })
      else x.ct = nom
      const p = partsOf(cfg, d, robot)
      if (p) { // les pièces choisies agissent sur la cadence, la régularité, les pannes et les rebuts de la station
        const y = A().overrides(p.kind, p.choix, { ct: x.ct, cv: x.cv != null ? x.cv : d.cv, mtbf: x.mtbf != null ? x.mtbf : d.mtbf, mttr: x.mttr != null ? x.mttr : d.mttr, yield: d.yield })
        Object.assign(x, { ct: y.ct, cv: y.cv, mtbf: y.mtbf, mttr: y.mttr, yield: y.yield })
      }
      o[d.id] = x
    }
    return o
  }

  const specShifts = (spec) => (spec.calendar && spec.calendar.shifts) || 2

  /** compte de résultat par jour pour une prévision `res` (sortie de FS.forecast) ; cfg.shifts : équipes, cfg.demand : commandes par jour */
  function economics(plan, spec, cfg, res) {
    const E = Object.assign({}, ECO0, spec.eco || {})
    const hr = hrEffects(cfg.hr), h = Object.assign({}, HR0, cfg.hr)
    const shifts = cfg.shifts || specShifts(spec), sf = shifts / specShifts(spec)
    let heads = 0, capex = 0, energy = 0, upkeep = 0, noise = 0, rebutGain = 0
    const out = res.perDay * sf, scrap = (res.scrapPerDay || 0) * sf, D = cfg.demand != null ? cfg.demand : plan.perDay
    const hoursDay = shifts * ((spec.calendar && spec.calendar.hoursPerShift) || 8)
    for (const d of plan.stations) {
      const pm = Math.max(1, d.perMachine || 1), slots = res.servers[d.id], n = slots / pm, robot = !!(cfg.robot && cfg.robot[d.id])
      heads += n * crewOf(d, robot) * shifts
      capex += n * (robot ? ROBOT.capex : kindOf(d).capex)
      const p = partsOf(cfg, d, robot)
      if (p) { // pièces : investissement, énergie, entretien, bruit (sur l'équipe du poste), rebuts qu'une station sans perte ne peut pas montrer
        const e = A().econ(p.kind, p.choix), y = A().overrides(p.kind, p.choix, { yield: d.yield })
        capex += n * e.dcapex
        energy += n * e.dkw * hoursDay * ATELIER.load * ATELIER.kwh
        upkeep += (n * e.dent * 12) / E.days
        const db0 = A().CATALOG[p.kind].base.db, over = (db) => Math.max(0, db - ATELIER.dbMax)
        noise += n * crewOf(d, robot) * shifts * (over(db0 + e.ddb) - over(db0)) * ATELIER.dbCost
        rebutGain += y.rebutGain * (out + scrap) * E.material
      }
    }
    const sold = Math.min(out, D), unsold = Math.max(0, out - D)
    const revenue = sold * E.price + unsold * E.price * E.clearance
    const materials = (out + scrap) * E.material - rebutGain
    const labor = heads * E.wage * h.wr * (1 + h.bonus) * (1 + 0.4 * hr.turn) + noise * E.wage * h.wr
    const amort = capex / (E.amortYears * E.days)
    const maint = (capex * E.maintPct) / E.days + upkeep + energy
    const wip = (res.wip * plan.perToken * E.material * E.wipRate) / E.days
    const margin = revenue - materials - labor - amort - maint - wip - E.fixed
    return { revenue, materials, labor, amort, maint, wip, fixed: E.fixed, margin, heads, capex, sold, unsold, out, scrap, hr, shifts, sf, other: amort + maint + wip + E.fixed, materialPerUnit: out > 0 ? (materials / out) : E.material }
  }

  /** effectif et investissement d'une configuration (sans simulation) */
  function snapshot(plan, spec, cfg) {
    const shifts = cfg.shifts || specShifts(spec), st = {}
    let heads = 0
    for (const d of plan.stations) {
      const pm = Math.max(1, d.perMachine || 1), n = cfg.servers[d.id] / pm, robot = !!(cfg.robot && cfg.robot[d.id])
      const p = partsOf(cfg, d, robot), dp = p ? A().econ(p.kind, p.choix).dcapex : 0 // pièces d'atelier : montées aussi sur les machines achetées ensuite
      st[d.id] = { n, robot, unit: (robot ? ROBOT.capex : kindOf(d).capex) + dp, bench: kindOf(d).capex }
      heads += n * crewOf(d, robot) * shifts
    }
    return { st, heads }
  }

  /** trésorerie immédiate d'un changement de configuration a -> b : achats, reventes, embauches, indemnités */
  function cashDelta(plan, spec, a, b, params, wage) {
    const A = snapshot(plan, spec, a), B = snapshot(plan, spec, b), r = params.resale
    let buy = 0, resale = 0
    const lines = []
    for (const d of plan.stations) {
      const x = A.st[d.id], y = B.st[d.id]
      if (x.robot !== y.robot) { buy += y.n * y.unit; resale += x.n * x.unit * r; lines.push(`${d.name} : ${y.robot ? 'robotisation' : 'retour au manuel'}`) }
      else if (y.n > x.n + 1e-9) { buy += (y.n - x.n) * y.unit; lines.push(`${d.name} : +${(y.n - x.n)} machine`) }
      else if (y.n < x.n - 1e-9) { resale += (x.n - y.n) * y.unit * r; lines.push(`${d.name} : −${(x.n - y.n)} machine`) }
    }
    const dh = B.heads - A.heads, month = wage * JOURS_M
    const hiring = dh > 1e-9 ? dh * month * params.hiring : 0, severance = dh < -1e-9 ? -dh * month * params.severance : 0
    return { buy, resale, hiring, severance, heads: dh, net: resale - buy - hiring - severance, lines }
  }
  const JOURS_M = 22

  FS.Gestion = { MACH, ROBOT, ATELIER, HR0, ECO0, baseParams, hrEffects, overrides, economics, snapshot, cashDelta, isManual, crewOf, kindOf }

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
      const arm = K.arm(g, 0.45, 0, 0.1, o.accent || K.C.orange, 0.8, { reach: o.armReach, servo: o.servoSize }) // pièces de l'atelier : longueur du bras, taille des servomoteurs
      K.live(arm.g)
      K.camPost(g, -0.95, 0.55, o.cam || 0, M) // caméra de contrôle (atelier)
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
    const G = (app.gestion = { cfg: { servers: {}, ct: {}, buffer: {}, robot: {}, hr: Object.assign({}, HR0), parts: {}, look: {} }, last: null, base: null })
    const E = Object.assign({}, ECO0, spec.eco)
    app.nom = {}
    for (const d of plan.stations) app.nom[d.id] = d.ct
    G.cfg.ct = app.nom
    const live = (id) => sim.st[id].servers.filter((x) => !x.retire).length
    const cfgNow = () => {
      const c = { servers: {}, ct: app.nom, buffer: {}, robot: G.cfg.robot, parts: G.cfg.parts, hr: G.cfg.hr, shifts: G.cfg.shifts, demand: G.co ? G.co.mois.plannedOrders / 22 : undefined }
      for (const d of plan.stations) { c.servers[d.id] = live(d.id); c.buffer[d.id] = sim.st[d.id].cap }
      return c
    }
    const fc = (cfg) => FS.forecast(plan, overrides(plan, cfg), { days: 4, warm: 0.4, release: sim.release })

    // la simulation affichée et les prévisions du moteur voient aussi le robot et les effets RH
    const origOver = sim.overrides.bind(sim)
    sim.overrides = () => { const o = origOver(), x = overrides(plan, cfgNow()); for (const id in o) for (const k of ['cv', 'mtbf', 'mttr', 'yield']) if (x[id][k] != null) o[id][k] = x[id][k]; return o }

    function applyLive(id) {
      const d = plan.byId[id], s = sim.st[id], x = overrides(plan, cfgNow())[id]
      s.cv = x.cv != null ? x.cv : d.cv
      s.mtbf = x.mtbf != null ? x.mtbf : d.mtbf
      s.mttr = x.mttr != null ? x.mttr : d.mttr
      s.yield = x.yield != null ? x.yield : d.yield
      for (const sv of s.servers) sv.ttf = s.mtbf > 0 ? Math.min(sv.ttf, s.mtbf * (0.4 + Math.random())) : Infinity
      s.ct = Math.max(0.01, x.ct)
    }
    for (const d of plan.stations) d.baseMachine = d.machine
    function reskin(id, robot, pop = true) { // remplace les machines affichées de la station : établis <-> cellules robotisées (ou nouvelles pièces / couleurs)
      const d = plan.byId[id], S = world.st[id]
      d.machine = robot ? 'cobot' : d.baseMachine
      const n = S.machines.length
      S.machines.forEach((m) => S.local.remove(m.wrap)); S.machines.length = 0
      for (let k = 0; k < n; k++) world._addMachine(S, k, pop)
    }
    const applyAll = () => { for (const d of plan.stations) if (isManual(d) || G.cfg.robot[d.id] || G.cfg.parts[d.id]) applyLive(d.id) }

    // les curseurs et boutons du moteur passent par ces fonctions : on y ajoute le recalcul économique
    const oSet = app.setMachines, oCT = app.setCT, oBuf = app.setBuffer
    app.setMachines = (id, n) => { oSet(id, n); commit() }
    app.setCT = (id, v) => { app.nom[id] = v; applyLive(id); oCT(id, sim.st[id].ct); refresh() }
    app.setBuffer = (id, v) => { oBuf(id, v); refresh() }

    /* ---- l'entreprise : carnet mensuel, trésorerie, stock (modèle pur carnet.js) */
    const K = FS.Carnet
    const co = (G.co = K.creer(spec, plan))
    G.cfg.shifts = (spec.calendar && spec.calendar.shifts) || 2
    G.prev = null
    const unit = (spec.product && spec.product.unit) || 'pièces'
    const fmtN = (v) => nf.format(Math.round(v))
    const tip = (t) => ` title="${esc(t)}"`
    const eur0 = (v) => eur(v)

    /* mouvements de trésorerie dus à un changement de configuration (achat, revente, embauche, indemnités) */
    function commit() {
      const now = cfgNow()
      if (!G.prev) { G.prev = now; return }
      const d = cashDelta(plan, spec, G.prev, now, co.P, E.wage)
      if (d.buy > 0) K.mouvement(co, 'Achat : ' + d.lines.join(', '), -d.buy)
      if (d.resale > 0) K.mouvement(co, 'Revente de matériel', d.resale)
      if (d.hiring > 0) K.mouvement(co, 'Embauche et formation (' + d.heads.toFixed(1).replace('.', ',') + ' pers.)', -d.hiring)
      if (d.severance > 0) K.mouvement(co, 'Indemnités de licenciement (' + (-d.heads).toFixed(1).replace('.', ',') + ' pers.)', -d.severance)
      G.prev = now; refresh(); render()
    }
    G.commit = commit

    /* ---- panneau de gauche : le carnet du mois, le stock, la trésorerie, les équipes et la politique RH */
    const card = $(`<div class="fs-card fs-fade fs-hidden fs-gest">
      <div class="gp-head"><b id="gp-mois">…</b><span id="gp-jour"></span></div>
      <div class="gp-cash"><span class="fs-lab"${tip('Argent disponible. Il baisse quand vous achetez, licenciez ou produisez à perte ; il monte quand vous livrez, revendez une machine ou bradez du stock. En dessous de zéro : découvert, et des intérêts (1,2 % par mois).')}>Trésorerie ⓘ</span><b id="gp-tre">…</b></div>
      <div class="fs-lab gs-h"${tip('Le carnet de commandes est ce que vos clients vous demandent ce mois-ci. Il varie d’un mois à l’autre : saisons, grands clients, aléas. Vous ne visez pas une cible fixe : vous suivez le carnet.')}>Carnet de commandes ⓘ</div>
      <div id="gp-carnet"></div>
      <div class="fs-lab gs-h"${tip('Les pièces finies que vous avez fabriquées en trop restent en stock. Elles coûtent (2 % de leur valeur matière par mois) mais permettent d’absorber un pic de commandes. On peut les brader pour récupérer de la trésorerie.')}>Stock de produits finis ⓘ</div>
      <div id="gp-stock"></div>
      <div class="gp-brade">
        <div class="fs-ctl"><label>Remise</label><input class="fs-range" type="range" id="gp-rem" min="0.05" max="0.5" step="0.05" value="0.3"><output id="gp-remo">30 %</output></div>
        <div class="gs-d" id="gp-remd"></div>
        <button class="fs-btn" id="gp-brade">Brader le stock</button>
      </div>
      <div class="fs-lab gs-h"${tip('Résultat du mois en cours, jour après jour : ce que vous avez facturé moins ce que l’usine a coûté (matières, salaires, amortissement, entretien, frais fixes, possession du stock, achats ou reventes ponctuels).')}>Résultat du mois ⓘ</div>
      <div class="gs-lines" id="gp-res"></div>
      <div class="fs-lab gs-h"${tip('Le nombre d’équipes décide de la production et des salaires. Passer de 2x8 à 3x8 augmente la production de 50 % mais les salaires aussi. Réduire les équipes entraîne des indemnités de licenciement.')}>Équipes ⓘ</div>
      <div class="gp-shifts" id="gp-sh">${[1, 2, 3].map((n) => `<button class="fs-btn" data-sh="${n}">${n}×8</button>`).join('')}</div>
      <div class="gs-fx" id="gs-fx"></div>
      <div class="fs-lab gs-h"${tip('Ces réglages jouent sur la productivité, l’absentéisme et la rotation du personnel des postes manuels. Les coefficients sont des hypothèses de jeu, à calibrer.')}>Politique RH ⓘ</div>
      <div class="fs-ctl"><label>Salaire / marché</label><input class="fs-range" type="range" data-h="wr" min="0.8" max="1.4" step="0.01" value="1"><output data-o="wr">100 %</output></div>
      <div class="fs-ctl"><label>Prime</label><input class="fs-range" type="range" data-h="bonus" min="0" max="0.2" step="0.005" value="0"><output data-o="bonus">0 %</output></div>
      <div class="fs-ctl"><label>Congés en +</label><input class="fs-range" type="range" data-h="leave" min="0" max="10" step="1" value="0"><output data-o="leave">0 j</output></div>
      <div class="fs-lab gs-h">Journal</div>
      <div class="gp-log" id="gp-log"></div>
    </div>`)
    document.body.appendChild(card)
    const q = (s) => card.querySelector(s)
    card.addEventListener('input', (e) => {
      const k = e.target.dataset && e.target.dataset.h
      if (e.target.id === 'gp-rem') { render(); return }
      if (!k) return
      G.cfg.hr[k] = Number(e.target.value)
      q(`[data-o="${k}"]`).textContent = k === 'leave' ? e.target.value + ' j' : Math.round(e.target.value * 100) + ' %'
      applyAll()
      oBuf(plan.stations[0].id, sim.st[plan.stations[0].id].cap) // déclenche la remise à zéro de la fenêtre de mesure
      refresh(); render()
    })
    card.addEventListener('click', (e) => {
      const sh = e.target.closest('[data-sh]')
      if (sh) { G.cfg.shifts = Number(sh.dataset.sh); applyAll(); commit(); return }
      if (e.target.id === 'gp-brade') { K.liquider(co, Number(q('#gp-rem').value)); render() }
    })

    let timer = null
    function refresh() {
      clearTimeout(timer)
      timer = setTimeout(() => {
        const cfg = cfgNow(), res = fc(cfg), eco = economics(plan, spec, cfg, res)
        G.last = { cfg, res, eco }
        render(); paintWhatIf()
      }, 160)
    }

    /* ---- le temps se lit par mois : pause / 1 mois = 60 s / 1 mois = 20 s / mois suivant */
    const bar = $(`<div class="gp-time"><button class="fs-btn on" data-t="0" title="Pause : le temps s’arrête, vous pouvez régler tranquillement.">⏸ Pause</button><button class="fs-btn" data-t="1" title="Un mois d’usine dure 60 secondes réelles.">▶ 1 mois = 60 s</button><button class="fs-btn" data-t="2" title="Un mois d’usine dure 20 secondes réelles.">▶▶ 1 mois = 20 s</button><button class="fs-btn" data-t="3" title="Fait défiler les jours restants du mois, puis s’arrête sur le bilan.">⏭ Fin du mois</button><span id="gp-clock"></span></div>`)
    document.body.appendChild(bar)
    let mode = 0, acc = 0, stopAt = -1
    const dayLen = [Infinity, 60 / K.JOURS, 20 / K.JOURS, 0.06]
    bar.addEventListener('click', (e) => {
      const b = e.target.closest('[data-t]'); if (!b) return
      mode = Number(b.dataset.t); acc = 0; stopAt = mode === 3 ? co.m + 1 : -1
      bar.querySelectorAll('[data-t]').forEach((x) => x.classList.toggle('on', Number(x.dataset.t) === (mode === 3 ? 3 : mode)))
    })
    const setMode = (m) => { mode = m; bar.querySelectorAll('[data-t]').forEach((x) => x.classList.toggle('on', Number(x.dataset.t) === m)) }
    // la 3D montre une « journée type » à allure lisible : plus de multiplicateur de vitesse à l'écran
    app.speed = Math.max(6, Math.min(60, Math.round(plan.taktToken / 4)))
    let lastT = performance.now()
    function loop(t) {
      const dt = Math.min(0.25, (t - lastT) / 1000); lastT = t
      if (mode && G.last) {
        acc += dt
        while (acc >= dayLen[mode] && mode) {
          acc -= dayLen[mode]
          const eco = G.last.eco, out = eco.out * (0.97 + 0.06 * Math.random())
          const mAvant = co.m
          K.jour(co, out, { materialPerUnit: eco.materialPerUnit, labor: eco.labor, other: eco.other })
          if (co.m !== mAvant) { announce(co.hist[co.hist.length - 1]); if (stopAt >= 0 && co.m >= stopAt) { setMode(0); stopAt = -1 } else if (mode !== 3) { /* le jeu continue */ } }
        }
      }
      render()
      requestAnimationFrame(loop)
    }
    function announce(M) {
      const b = $(`<div class="gp-bilan"><b>Bilan de ${esc(M.name)}</b><span>Résultat ${eur(M.result)} · ${Math.round(M.service * 100)} % du carnet livré · stock ${fmtN(M.stockEnd)} · retard ${fmtN(M.backlogEnd)}</span></div>`)
      document.body.appendChild(b); setTimeout(() => b.remove(), 6500)
    }

    function render() {
      if (!G.last) return
      const M = co.mois, eco = G.last.eco, jr = K.JOURS
      q('#gp-mois').textContent = K.nomMois(co).charAt(0).toUpperCase() + K.nomMois(co).slice(1) + ' · année ' + K.annee(co)
      q('#gp-jour').textContent = 'jour ' + Math.min(jr, co.d + 1) + ' / ' + jr
      const tre = q('#gp-tre'); tre.textContent = eur(co.cash); tre.style.color = co.cash >= 0 ? 'var(--fs-ink)' : 'var(--fs-down)'
      const aL = K.aLivrer(co), serv = M.shipped / Math.max(1, aL), cap = eco.out, jCouv = co.stock / Math.max(1, K.commandesParJour(co))
      const pct = Math.round(serv * 100)
      const prevu = M.plannedOrders + M.carry
      const tipServ = `${fmtN(M.shipped)} ${unit} livrées sur ${fmtN(aL)} à livrer à ce stade du mois (${fmtN(M.orders)} commandées depuis le 1er + ${fmtN(M.carry)} de retard reporté du mois précédent) : ${pct} %. Objectif : au moins 95 % en fin de mois. Au-dessus de 100 % de capacité l’usine ne vend pas plus, elle stocke.`
      const fc1 = K.prevision(co), ev = M.event ? `<div class="gp-ev">⚠ ${esc(M.event.label)}</div>` : ''
      q('#gp-carnet').innerHTML = ev +
        `<div class="gp-bar"${tip(tipServ)}><i style="width:${Math.min(100, (M.shipped / Math.max(1, prevu)) * 100)}%"></i><u style="left:${Math.min(100, (aL / Math.max(1, prevu)) * 100)}%"></u></div>` +
        row('Commandé ce mois-ci', fmtN(M.plannedOrders) + ' ' + unit, 'Total des commandes attendues ce mois-ci, selon la saison et les clients. Ce n’est pas une cible fixe : ça change chaque mois.') +
        row('Retard reporté', fmtN(M.carry), 'Commandes non livrées le mois précédent. Chaque fin de mois, 20 % du retard s’annule (clients qui partent).') +
        row('Livré / à livrer', aL < 1 ? 'début de mois' : `${fmtN(M.shipped)} / ${fmtN(aL)} · ${pct} %`, tipServ, aL >= 1 && pct < 90 && co.d > 5 ? 'neg' : '') +
        row('Retard actuel', `${fmtN(co.backlog)} (${(co.backlog / Math.max(1, cap)).toFixed(1).replace('.', ',')} j)`, 'Pièces commandées pas encore livrées, et ce que ça représente en jours de production au rythme actuel.', co.backlog > cap * 2 ? 'neg' : '') +
        row('Prévision du mois suivant', '≈ ' + fmtN(fc1) + ' ' + unit, 'Prévision commerciale : la demande réelle brouillée de ±8 %. Elle sert à anticiper : monter les équipes, constituer du stock, ou au contraire en réduire.')
      q('#gp-stock').innerHTML =
        row('En stock', fmtN(co.stock) + ' ' + unit, 'Pièces finies fabriquées et non vendues.', '') +
        row('Couverture', jCouv.toFixed(1).replace('.', ',') + ' jours de commandes', 'Combien de jours de commandes ce stock couvre. Trop haut : de l’argent immobilisé. Trop bas : un pic de commandes vous prendra de court.') +
        row('Valeur / possession', `${eur(co.stock * E.material)} · −${eur((co.stock * E.material * co.P.holdRate))}/mois`, 'Valeur du stock au coût matière, et coût mensuel de possession (2 % : entrepôt, assurance, immobilisation de trésorerie, obsolescence).')
      const rem = Number(q('#gp-rem').value), dv = K.devis(co, rem)
      q('#gp-remo').textContent = Math.round(rem * 100) + ' %'
      q('#gp-remd').innerHTML = co.stock < 1 ? 'Pas de stock à brader.' : `Vend ${fmtN(dv.units)} ${unit} pour <b>${eur(dv.cash)}</b>${dv.vsCost < 0 ? ` · <b class="neg">sous le coût matière (${eur(dv.vsCost)})</b>` : ` · ${sgn(dv.vsCost, eur0)} sur le coût matière`}<br><small>À partir de ${Math.round(co.P.liquidateAt * 100)} % de remise, tout le stock part ; en dessous, une partie seulement.</small>`
      q('#gp-brade').disabled = co.stock < 1
      const res = M.revenue - M.materials - M.labor - M.other - M.hold + M.oneoff
      q('#gp-res').innerHTML = row('Chiffre d’affaires', eur(M.revenue)) + row('Matières', eur(-M.materials)) + row('Salaires', eur(-M.labor)) + row('Amort., entretien, frais fixes', eur(-M.other)) + row('Possession du stock', eur(-M.hold)) +
        (M.oneoff ? row('Achats, reventes, indemnités', eur(M.oneoff), 'Mouvements ponctuels du mois : machines achetées ou revendues, embauches, indemnités de licenciement, intérêts du découvert.') : '') +
        row('Résultat du mois (en cours)', eur(res), '', res < 0 ? 'neg' : 'pos') +
        (co.hist.length ? row('Mois précédent', eur(co.hist[co.hist.length - 1].result) + ' · ' + Math.round(co.hist[co.hist.length - 1].service * 100) + ' % livré', 'Résultat et taux de livraison du mois précédent.') : '')
      q('#gp-sh').querySelectorAll('[data-sh]').forEach((b) => b.classList.toggle('on', Number(b.dataset.sh) === G.cfg.shifts))
      const h = hrEffects(G.cfg.hr)
      q('#gs-fx').innerHTML = `Effectif ${eco.heads.toFixed(0)} pers. · production ${fmtN(eco.out)} ${unit}/jour · postes manuels ×${h.mult.toFixed(2).replace('.', ',')} · absentéisme ${(h.abs * 100).toFixed(1).replace('.', ',')} % · rotation ${Math.round(h.turn * 100)} %/an`
      q('#gp-log').innerHTML = co.journal.slice(0, 6).map((j) => `<div><small>${esc(K.MOIS[(co.m0 + j.m) % 12].slice(0, 4))}. j${j.d}</small> ${esc(j.t)}</div>`).join('') || '<div><small>Rien à signaler.</small></div>'
      q('#gp-pt') && 0
      const clk = document.getElementById('gp-clock'); if (clk) clk.textContent = K.nomMois(co) + ' · jour ' + Math.min(jr, co.d + 1) + '/' + jr
    }
    function row(a, b, t, c) { return `<div class="gs-r"${t ? tip(t) : ''}><span>${a}</span><b${c ? ` class="${c}"` : ''}>${b}</b></div>` }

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
          const dm = (eco.margin - base.margin) * 22, dq = res.perDay - baseRes.perDay, cd = cashDelta(plan, spec, G.last.cfg, v.cfg, co.P, E.wage)
          const pay = cd.net < 0 ? (dm > 0 ? `retour en ${(-cd.net / dm).toFixed(1).replace('.', ',')} mois` : 'ne se rembourse pas') : 'sans investissement'
          const flat = Math.abs(dq) < baseRes.perDay * 0.01
          const cash = cd.net ? `<br>trésorerie tout de suite : <b class="${cd.net >= 0 ? 'pos' : 'neg'}">${sgn(cd.net, (x) => nf.format(x))} €</b>${cd.severance ? ` (dont indemnités −${nf.format(cd.severance)} €)` : ''}${cd.resale ? ` (revente +${nf.format(cd.resale)} €)` : ''}` : ''
          el.innerHTML = `<b class="${flat ? '' : dq >= 0 ? 'pos' : 'neg'}">${flat ? '≈ 0' : sgn(dq, (x) => nf.format(x))}</b> ${esc(spec.product.unit)}/j · <b class="${dm >= 0 ? 'pos' : 'neg'}">${sgn(dm, (x) => nf.format(x))} €</b>/mois · ${pay}${cash}<br><small>goulot → ${esc(plan.byId[res.bottleneck].name)}</small>`
        }
        setTimeout(next, 0)
      }
      setTimeout(next, 0)
      box.onclick = (e) => {
        const b = e.target.closest('.gs-v'); if (!b) return
        const v = vs.find((x) => x.key === b.dataset.k); if (!v) return
        if (v.key === 'robot') { G.cfg.robot[id] = !G.cfg.robot[id]; delete G.cfg.parts[id]; if (G.atelier) G.atelier.reset(id); reskin(id, G.cfg.robot[id]); applyLive(id); app.setCT(id, app.nom[id]); app.select(id); commit() }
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
    G.prev = cfgNow(); refresh(); requestAnimationFrame(loop)
    app.gestion.refresh = refresh
    // l'atelier (pièces et couleurs) : voir atelier.js
    if (FS.Atelier && FS.Atelier.mount) {
      G.atelier = FS.Atelier.mount(app, G, {
        cfgNow, refresh, commit, applyLive, co, Carnet: K,
        rebuild: (id, pop) => reskin(id, !!G.cfg.robot[id], pop),
        baseOf: (id, robot) => baseParams(plan.byId[id], robot),
        nMachines: (id) => Math.max(1, Math.ceil(live(id) / Math.max(1, world.st[id].I.pm))),
        evalCfg: (c) => { const res = fc(c); return { res, eco: economics(plan, spec, c, res) } },
      })
    }
    app.gestion.eval = (cfg) => { const c = cfg || cfgNow(), res = fc(c); return { res, eco: economics(plan, spec, c, res) } }
  }
})(typeof globalThis !== 'undefined' ? globalThis : window)
