/*
 * Gestion : couche « chef d'entreprise » posée sur le moteur de simulation.
 *  - économie par jour (CA, matières, salaires, amortissement, entretien, en-cours, frais fixes) ;
 *  - robotiser un poste manuel (cadence, régularité, pannes, investissement, effectif) ;
 *  - politique RH (salaire face au marché, prime, congés) -> productivité, absentéisme, rotation ;
 *  - levier PRODUCTION : « à pleine capacité » ou « piloter au stock cible » (production = min(capacité, besoin)) ;
 *  - carte « et si ? » : prévision chiffrée de chaque action AVANT de l'acheter ;
 *  - la boucle quotidienne `jourUsine` (partagée avec le score hors ligne, score.mjs) : capacité, production, matières, approvisionnement, bureau d'études.
 *
 * Les prévisions sont de vraies simulations du moteur (FS.forecast), jamais des formules d'approximation.
 *
 * ================================ HYPOTHÈSES DE JEU (tout est ici, à calibrer) ================================
 * Aucune de ces valeurs n'est une donnée du métier : ce sont des ordres de grandeur choisis pour que chaque décision ait une CONSÉQUENCE
 * (un coût, un risque, un délai) et qu'aucune stratégie « tout au maximum » ou « tout au minimum » ne domine (ARCHITECTURE.md, piège 2).
 * À relire avec un enseignant de supply chain avant un usage noté. Les mémoires (climat social, rodage, érosion du prix) vivent dans carnet.js.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))

  const COEF = {
    // ---- ROBOT : cellule collaborative qui remplace un poste manuel (bras, préhenseur, vision, sécurité, intégration) ----
    robot: {
      capex: 200000, // € par cellule, intégration comprise (une cellule collaborative livrée = 100 à 250 k€ ; un établi coûte 4 k€)
      ctK: 0.5, // une cellule fait le travail d'un établi en 50 % du temps
      cv: 0.04, mtbf: 5 * 3600, mttr: 12 * 60, // régulière mais elle tombe en panne (5 h de marche entre deux arrêts de 12 min)
      crew: 0.25, // un surveillant pour 4 cellules
      maintPct: 0.10, // entretien annuel du matériel : 10 % du prix (4 % pour une machine classique)
    },
    // RODAGE : cellules neuves = dégradées au départ, normales ensuite (la durée, 4 mois, est dans carnet.js : rodageMois)
    rodage: { ct: 0.25, mtbf: 0.4, mttr: 0.4, rebut: 0.03 }, // à rodage = 1 (cellules neuves) : cadence −20 %, pannes 1,7x plus fréquentes et 1,4x plus longues, +3 pts de rebut
    // MAINTENANCE QUALIFIÉE : l'équipe de techniciens est proportionnelle au parc robotisé et par équipe de jour/nuit
    maintQ: { tech: 0.1, salaireK: 1.8 }, // 0,1 technicien par cellule et par équipe, payé 1,8 fois le salaire d'un opérateur
    // ÉQUIPES : l'indice k de chaque tableau = la (k+1)-ième équipe de la journée (1x8 = jour ; 3x8 = jour, après-midi, NUIT)
    equipes: {
      prime: [0, 0.1, 0.4], // majoration de salaire : après-midi +10 %, nuit +40 % (prime de nuit, repos compensateur, encadrement)
      prod: [1, 1, 0.9], // productivité : la nuit rend 10 % de moins (fatigue)
      abs: [0, 0.005, 0.03], // absentéisme supplémentaire : +3 points la nuit
      mtbf3: 0.8, mttr3: 1.15, // 3x8 : plus de fenêtre d'entretien, les machines s'usent : temps entre pannes −20 %, réparation +15 %
    },
    // CLIMAT SOCIAL (tension 0 à 1, carnet.js) : effets à tension = 1
    social: { prod: 0.12, abs: 0.06, rotation: 0.3 }, // productivité −12 %, absentéisme +6 pts, rotation +30 pts/an
    prod: { bruit: 0.03 }, // aléa journalier de la capacité (±3 %, comme dans le jeu)
    // CHANGEMENT DE SÉRIE (bureau d'études) : part de capacité déjà perdue dans le préréglage (mttr des presses) et nombre de changements de moule par jour et par presse
    presse: { base: 0.06, parJour: 0.3 }, // un changement de 4 h tous les ≈ 3 jours ; le changement rapide (x0,45 ou x0,15) en récupère l'essentiel
  }
  const ROBOT = COEF.robot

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
  // hypothèses de l'atelier : taux de charge moyen des machines, prix du kWh, seuil de bruit (dB) au-delà duquel l'équipe pâtit, coût par dB au-dessus (part du salaire)
  const ATELIER = { load: 0.6, kwh: 0.15, dbMax: 75, dbCost: 0.006 }
  const HR0 = { wr: 1, bonus: 0, leave: 0 } // salaire / marché, prime (part du salaire), jours de congé en plus
  const ECO0 = { price: 1, material: 0.5, wage: 90, fixed: 0, clearance: 0.6, amortYears: 8, maintPct: 0.04, wipRate: 0.15, days: 330 }
  // levier Production : mode 'pleine' (pleine capacité) ou 'stock' (piloter au stock cible, en jours de commandes) ; marge = sécurité sur le programme
  const PROD0 = { mode: 'pleine', cible: 5, marge: 0 }

  const baseOf = (d) => d.baseMachine || d.machine
  const kindOf = (d) => MACH[baseOf(d)] || { capex: 150000, crew: 0.4 }
  const isManual = (d) => baseOf(d) === 'bench'
  /** paramètres de simulation d'une station avant pièces d'atelier (manuelle ou robotisée, robot rodé) */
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

  /**
   * effets des ÉQUIPES (fatigue, prime de nuit) et du CLIMAT SOCIAL sur toute l'usine.
   * → { prodK (multiplicateur de production), primeMoy (majoration moyenne des salaires), absExtra, turn (rotation supplémentaire), fatigue, social }
   */
  function climat(shifts, tension) {
    const Q = COEF.equipes, n = clamp(Math.round(shifts || 2), 1, 3), t = clamp(tension || 0, 0, 1)
    let p = 0, pr = 0, ab = 0
    for (let k = 0; k < n; k++) { p += Q.prod[k] * (1 - Q.abs[k]); pr += Q.prime[k]; ab += Q.abs[k] }
    const fatigue = p / n, S = COEF.social, social = (1 - S.prod * t) * (1 - S.abs * t)
    return { prodK: fatigue * social, primeMoy: 1 + pr / n, absExtra: ab / n + S.abs * t, turn: S.rotation * t, fatigue, social, tension: t }
  }

  /** pièces de l'atelier (FS.Atelier, atelier.js) : famille du catalogue d'une station (null : pas d'atelier) et choix en cours */
  const A = () => FS.Atelier
  const atelierKind = (d, robot) => (A() ? (robot ? 'robot' : A().kindOf(baseOf(d))) : null)
  const partsOf = (cfg, d, robot) => { const k = atelierKind(d, robot), c = k && cfg.parts && cfg.parts[d.id]; return c && !A().isDefault(k, c) ? { kind: k, choix: c } : null }

  /**
   * surcharges de simulation pour une configuration :
   * cfg = { servers:{id:slots}, ct:{id:nominal}, buffer:{id}, robot:{id:true}, hr, parts:{id:{emplacement:option}},
   *         shifts (3x8 : usure), rodage (0 à 1, robots neufs), pressMult (changements de série, bureau d'études) }
   */
  function overrides(plan, cfg) {
    const hr = hrEffects(cfg.hr), R = COEF.rodage, E3 = COEF.equipes
    const r = clamp(cfg.rodage || 0, 0, 1), usure = (cfg.shifts || 0) >= 3, pm = cfg.pressMult
    const o = {}
    for (const d of plan.stations) {
      const nom = cfg.ct && cfg.ct[d.id] != null ? cfg.ct[d.id] : d.ct
      const robot = !!(cfg.robot && cfg.robot[d.id])
      const x = { servers: cfg.servers && cfg.servers[d.id] != null ? cfg.servers[d.id] : d.servers, buffer: cfg.buffer && cfg.buffer[d.id] != null ? cfg.buffer[d.id] : d.buffer }
      if (robot) {
        Object.assign(x, { ct: nom * ROBOT.ctK * (1 + R.ct * r), cv: ROBOT.cv, mtbf: ROBOT.mtbf * (1 - R.mtbf * r), mttr: ROBOT.mttr * (1 + R.mttr * r) })
        if (r > 0) x.yield = (d.yield != null ? d.yield : 1) * (1 - R.rebut * r) // rodage : rebuts en plus
      } else if (isManual(d)) Object.assign(x, { ct: nom / hr.mult, cv: d.cv * hr.cvK })
      else x.ct = nom
      const p = partsOf(cfg, d, robot)
      if (p) { // les pièces choisies agissent sur la cadence, la régularité, les pannes et les rebuts de la station
        const y = A().overrides(p.kind, p.choix, { ct: x.ct, cv: x.cv != null ? x.cv : d.cv, mtbf: x.mtbf != null ? x.mtbf : d.mtbf, mttr: x.mttr != null ? x.mttr : d.mttr, yield: x.yield != null ? x.yield : d.yield })
        Object.assign(x, { ct: y.ct, cv: y.cv, mtbf: y.mtbf, mttr: y.mttr, yield: y.yield })
      }
      if (usure) { // 3x8 : plus de créneau d'entretien, les machines s'usent
        const mt = x.mtbf != null ? x.mtbf : d.mtbf
        if (mt > 0) { x.mtbf = mt * E3.mtbf3; x.mttr = (x.mttr != null ? x.mttr : d.mttr) * E3.mttr3 }
      }
      if (pm != null && pm !== 1 && baseOf(d) === 'press') x.ct = x.ct / pm // changements de série : cadence effective des presses
      o[d.id] = x
    }
    return o
  }

  const specShifts = (spec) => (spec.calendar && spec.calendar.shifts) || 2
  const hasRobots = (cfg) => !!cfg.robot && Object.keys(cfg.robot).some((k) => cfg.robot[k])

  /**
   * capacité de l'usine (sortie de FS.forecast) avec le RODAGE : deux simulations, robots rodés et robots neufs, puis interpolation selon cfg.rodage.
   * run(overrides) → résultat d'une simulation (l'appelant fournit le cache). Renvoie { res, res0, res1 }.
   */
  function capacite(plan, cfg, run) {
    const r = clamp(cfg.rodage || 0, 0, 1)
    const res0 = run(overrides(plan, Object.assign({}, cfg, { rodage: 0 })), 0)
    const res1 = r > 1e-6 && hasRobots(cfg) ? run(overrides(plan, Object.assign({}, cfg, { rodage: 1 })), 1) : null
    return { res: mixRes(res0, res1, r), res0, res1 }
  }
  /** interpolation des résultats entre robots rodés (res0) et neufs (res1) selon le rodage r */
  function mixRes(r0, r1, r) {
    if (!r1 || !(r > 1e-6)) return r0
    const k = clamp(r, 0, 1), o = Object.assign({}, r0)
    for (const f of ['perDay', 'scrapPerDay', 'wip']) if (r0[f] != null && r1[f] != null) o[f] = r0[f] + k * (r1[f] - r0[f])
    if (k > 0.5) o.bottleneck = r1.bottleneck
    return o
  }

  /** compte de résultat par jour pour une prévision `res` (sortie de FS.forecast) ; cfg.shifts : équipes, cfg.demand : commandes par jour, cfg.social : tension */
  function economics(plan, spec, cfg, res) {
    const E = Object.assign({}, ECO0, spec.eco || {})
    const hr = hrEffects(cfg.hr), h = Object.assign({}, HR0, cfg.hr)
    const shifts = cfg.shifts || specShifts(spec), sf = shifts / specShifts(spec)
    const cl = climat(shifts, cfg.social)
    let heads = 0, capex = 0, capexRobot = 0, cells = 0, energy = 0, upkeep = 0, noise = 0, rebutGain = 0
    const out = res.perDay * sf * cl.prodK, scrap = (res.scrapPerDay || 0) * sf * cl.prodK, D = cfg.demand != null ? cfg.demand : plan.perDay
    const hoursDay = shifts * ((spec.calendar && spec.calendar.hoursPerShift) || 8)
    for (const d of plan.stations) {
      const pm = Math.max(1, d.perMachine || 1), slots = res.servers[d.id], n = slots / pm, robot = !!(cfg.robot && cfg.robot[d.id])
      heads += n * crewOf(d, robot) * shifts
      capex += n * (robot ? ROBOT.capex : kindOf(d).capex)
      if (robot) { cells += n; capexRobot += n * ROBOT.capex }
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
    // salaires : effectif x salaire x politique RH x majoration d'équipes (prime de nuit) x rotation (RH + climat social) ; + équipe de maintenance qualifiée des robots
    const tech = cells * COEF.maintQ.tech * shifts * E.wage * h.wr * COEF.maintQ.salaireK
    const labor = heads * E.wage * h.wr * (1 + h.bonus) * (1 + 0.4 * (hr.turn + cl.turn)) * cl.primeMoy + noise * E.wage * h.wr + tech
    const amort = capex / (E.amortYears * E.days)
    const maint = ((capex - capexRobot) * E.maintPct + capexRobot * ROBOT.maintPct) / E.days + upkeep + energy
    const wip = (res.wip * plan.perToken * E.material * E.wipRate) / E.days
    const margin = revenue - materials - labor - amort - maint - wip - E.fixed // marge comptable (amortissement compris)
    // `other` = charges payées en trésorerie ; l'amortissement est à part (résultat seulement, jamais une sortie d'argent)
    return { revenue, materials, labor, tech, amort, maint, wip, fixed: E.fixed, margin, cash: margin + amort, heads, capex, cells, sold, unsold, out, scrap, hr, cl, shifts, sf, other: maint + wip + E.fixed, materialPerUnit: out > 0 ? (materials / out) : E.material }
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

  /** trésorerie immédiate d'un changement de configuration a -> b : achats, reventes, embauches, indemnités ; + effectifs touchés et cellules neuves (climat social, rodage) */
  function cashDelta(plan, spec, a, b, params, wage) {
    const A = snapshot(plan, spec, a), B = snapshot(plan, spec, b), r = params.resale
    let buy = 0, resale = 0, newRobots = 0, robotsAfter = 0
    const lines = []
    for (const d of plan.stations) {
      const x = A.st[d.id], y = B.st[d.id]
      if (y.robot) robotsAfter += y.n
      if (x.robot !== y.robot) { buy += y.n * y.unit; resale += x.n * x.unit * r; lines.push(`${d.name} : ${y.robot ? 'robotisation' : 'retour au manuel'}`); if (y.robot) newRobots += y.n }
      else if (y.n > x.n + 1e-9) { buy += (y.n - x.n) * y.unit; lines.push(`${d.name} : +${(y.n - x.n)} machine`); if (y.robot) newRobots += y.n - x.n }
      else if (y.n < x.n - 1e-9) { resale += (x.n - y.n) * y.unit * r; lines.push(`${d.name} : −${(x.n - y.n)} machine`) }
    }
    const dh = B.heads - A.heads, month = wage * JOURS_M
    const hiring = dh > 1e-9 ? dh * month * params.hiring : 0, severance = dh < -1e-9 ? -dh * month * params.severance : 0
    return { buy, resale, hiring, severance, heads: dh, headsBefore: A.heads, newRobots, robotsAfter, net: resale - buy - hiring - severance, lines }
  }
  const JOURS_M = 22

  /**
   * applique un changement de configuration a -> b à l'entreprise `co` (carnet.js) : achats et reventes (capex), embauches, indemnités (charges),
   * et leurs CONSÉQUENCES : licencier ou remplacer des personnes fait monter la tension sociale, des cellules robotisées neuves relancent le rodage.
   */
  function changement(K, co, plan, spec, a, b, wage) {
    const d = cashDelta(plan, spec, a, b, co.P, wage)
    const pers = (x) => x.toFixed(1).replace('.', ',')
    if (d.buy > 0) K.mouvement(co, 'Achat : ' + d.lines.join(', '), -d.buy, 'capex')
    if (d.resale > 0) K.mouvement(co, 'Revente de matériel', d.resale, 'capex')
    if (d.hiring > 0) K.mouvement(co, 'Embauche et formation (' + pers(d.heads) + ' pers.)', -d.hiring, 'autre')
    if (d.severance > 0) K.mouvement(co, 'Indemnités de licenciement (' + pers(-d.heads) + ' pers.)', -d.severance, 'autre')
    if (d.heads < -1e-9) K.tensionSociale(co, -d.heads / Math.max(1, d.headsBefore), 'licenciements ou postes remplacés')
    if (d.newRobots > 1e-9) K.robotiser(co, d.newRobots / Math.max(1, d.robotsAfter))
    return d
  }

  /* ---------- approvisionnement et bureau d'études dans la boucle quotidienne ---------- */
  const finalOf = (ap) => Object.keys(ap.recettes || {}).find((k) => ap.recettes[k].final)

  /**
   * BUREAU D'ÉTUDES, effet GLOBAL seulement (pas de gestion moule par moule) : (1) le coût mensuel de l'équipe (salaires, licences : Bureau.jour) ;
   * (2) la perte de capacité des presses à chaque changement de série (Bureau.capacitePresse) : multiplicateur de cadence, que le changement rapide
   * de moule (réglage de presse du bureau, `presses.p1.chgt`) améliore. Le préréglage contient déjà `presse.base` de pertes dans le mttr des presses.
   */
  function pressMult(bu, shifts, hoursPerShift) {
    if (!bu || !FS.Bureau) return 1
    const cp = FS.Bureau.capacitePresse(bu, 'p1', { changementsParJour: COEF.presse.parJour, heuresOuvertes: (shifts || 2) * (hoursPerShift || 8) })
    return clamp(cp.mult / (1 - COEF.presse.base), 0.5, 1 / (1 - COEF.presse.base))
  }

  /**
   * UN JOUR D'USINE (partagé entre le jeu et le score hors ligne). S = { co, appro?, bureau? } (états JSON) ;
   * o = { plan, spec, cfg (équipes, robots, prod…), res0, res1 (capacité : robots rodés / neufs), bruit (0 à 1 : aléa du jour) }.
   * 1. capacité du jour = capacité de l'oracle (rodage interpolé) x équipes x climat, avec son aléa ;
   * 2. production demandée = min(capacité, besoin) selon le levier Production ; 3. approvisionnement : la production est limitée par la matière disponible,
   *    les matières sont payées À LA RÉCEPTION ; 4. bureau d'études : salaires, usure des moules ; 5. carnet : livraisons, stock, trésorerie.
   */
  function jourUsine(S, o) {
    const K = FS.Carnet, co = K.ensure(S.co), plan = o.plan, spec = o.spec, cfg = o.cfg
    const E = Object.assign({}, ECO0, spec.eco || {})
    const dyn = Object.assign({}, cfg, { social: co.social.tension, rodage: co.rodage })
    const res = mixRes(o.res0, o.res1, co.rodage)
    const eco = economics(plan, spec, dyn, res)
    const nb = COEF.prod.bruit, cap = eco.out * (1 - nb + 2 * nb * (o.bruit != null ? o.bruit : 0.5))
    const voulu = K.besoin(co, cfg.prod, cap)
    let fait = voulu
    const cost = { materialPerUnit: eco.materialPerUnit, labor: eco.labor, other: eco.other, amort: eco.amort }
    const out = { eco, cap, voulu, fait, appro: null, bureau: null }
    const ap = S.appro && FS.Appro ? S.appro : null, bu = S.bureau && FS.Bureau ? S.bureau : null
    if (ap) {
      const fin = finalOf(ap)
      if (fin) {
        const rec = ap.recettes[fin], prod = {}
        prod[fin] = voulu
        for (const a in rec.in) if (ap.recettes[a]) { // intermédiaire fabriqué sur place (granulés) : le besoin du jour + un réassort du stock
          const st = ap.stocks[a], gap = st && st.max != null ? Math.max(0, 0.5 * st.max - st.niveau) : 0
          prod[a] = voulu * rec.in[a] + 0.3 * gap
        }
        const r = FS.Appro.jour(ap, { prod })
        fait = r.fait[fin] || 0
        // coût STANDARD (prévu) : un intermédiaire fabriqué sur place vaut ses entrants (granulés = naphta x 1,15), pas son prix d'achat ; l'écart prévu / réalisé ne montre alors que les chocs de marché
        const stdCost = (a) => (ap.recettes[a] ? Object.keys(ap.recettes[a].in).reduce((x, b) => x + ap.recettes[a].in[b] * stdCost(b), 0) : ap.arts[a] ? ap.arts[a].valeur : 0)
        let real = 0, prevu = 0, std = 0
        for (const a in rec.in) { const c = r.conso[a]; if (c) { real += c.valeur; prevu += c.qte * stdCost(a) }; std += rec.in[a] * stdCost(a) }
        const autres = Math.max(0, E.material - std) * fait // colorants, additifs : hors approvisionnement, payés à la production
        Object.assign(cost, { matReal: real + autres, matPrevu: prevu + autres, achats: r.achats + autres, approFrais: r.possession + r.penalites })
        if (r.ruptures.length) cost.rupt = Object.fromEntries(r.ruptures.map((a) => [a, 1]))
        out.appro = r
      }
    }
    if (bu) { // bureau d'études : salaires et licences de l'équipe, dépenses décidées dans l'écran du bureau (payées à la décision)
      const r = FS.Bureau.jour(bu, {})
      cost.bureau = r.depenses
      for (const e of r.evenements) K.note(co, e)
      out.bureau = r
    }
    out.fait = fait
    K.jour(co, fait, cost)
    return out
  }

  FS.Gestion = { COEF, MACH, ROBOT, ATELIER, HR0, ECO0, PROD0, baseParams, hrEffects, climat, overrides, capacite, mixRes, hasRobots, economics, snapshot, cashDelta, changement, jourUsine, pressMult, isManual, crewOf, kindOf }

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
    // G.cfg = les RÉGLAGES du joueur (JSON : machines, robots, RH, pièces, couleurs, équipes, levier Production) ; G.co = le carnet (JSON) ;
    // G.appro / G.bureau = approvisionnement et bureau d'études (JSON, quand le préréglage en a) : tout l'état se sauvegarde tel quel.
    const G = (app.gestion = { cfg: { servers: {}, ct: {}, buffer: {}, robot: {}, hr: Object.assign({}, HR0), parts: {}, look: {}, prod: Object.assign({}, PROD0) }, last: null, base: null, appro: null, bureau: null })
    const E = Object.assign({}, ECO0, spec.eco)
    app.nom = {}
    for (const d of plan.stations) app.nom[d.id] = d.ct
    G.cfg.ct = app.nom
    const live = (id) => sim.st[id].servers.filter((x) => !x.retire).length
    const hps = (spec.calendar && spec.calendar.hoursPerShift) || 8
    const cfgNow = () => {
      const c = { servers: {}, ct: app.nom, buffer: {}, robot: G.cfg.robot, parts: G.cfg.parts, hr: G.cfg.hr, shifts: G.cfg.shifts, prod: G.cfg.prod, demand: G.co ? G.co.mois.plannedOrders / 22 : undefined,
        social: G.co ? G.co.social.tension : 0, rodage: G.co ? G.co.rodage : 0, pressMult: G.bureau ? pressMult(G.bureau, G.cfg.shifts, hps) : undefined }
      for (const d of plan.stations) { c.servers[d.id] = live(d.id); c.buffer[d.id] = sim.st[d.id].cap }
      return c
    }
    // l'oracle de prévision mesure TOUJOURS la capacité (release 'capacity'), même si le préréglage lance ses matières au rythme de la demande (release 'takt') :
    // sinon la ligne, limitée par la demande, afficherait « ≈ 0 pièce/jour » pour tout renfort. Avec des robots neufs : deux simulations (rodés / neufs), interpolées.
    const run = (over) => FS.forecast(plan, over, { days: 4, warm: 0.4, release: 'capacity' })
    const fc2 = (cfg) => capacite(plan, cfg, run)
    const fc = (cfg) => fc2(cfg).res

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
    // approvisionnement (appro.js) et bureau d'études (bureau.js) : si le préréglage les décrit (spec.appro, spec.bureau) ; plasturgie : valeurs par défaut sinon
    if (FS.Appro) {
      const opt = { seed: co.seed, startMonth: co.m0 }
      if (spec.appro && spec.appro.articles) G.appro = FS.Appro.creer(spec.appro, opt)
      else if (spec.id === 'plasturgie' && FS.Appro.exemplePlasturgie) G.appro = FS.Appro.exemplePlasturgie(Object.assign({ perDay: (spec.demand && spec.demand.perDay) || plan.perDay, kgPiece: 0.134 }, opt))
    }
    if (FS.Bureau && (spec.bureau || spec.id === 'plasturgie')) {
      const b = spec.bureau || {}
      G.bureau = FS.Bureau.creer(b.equipe || b.params ? { equipe: b.equipe, bureau: b.params } : spec, { seed: co.seed }) // l'équipe seulement : aucun moule n'est géré ici
    }
    G.prev = null
    const unit = (spec.product && spec.product.unit) || 'pièces'
    const fmtN = (v) => nf.format(Math.round(v))
    const tip = (t) => ` title="${esc(t)}"`
    const eur0 = (v) => eur(v)

    /* mouvements de trésorerie dus à un changement de configuration (achat, revente, embauche, indemnités) */
    function commit() {
      const now = cfgNow()
      if (!G.prev) { G.prev = now; return }
      changement(K, co, plan, spec, G.prev, now, E.wage) // achats, reventes, embauches, indemnités ; climat social et rodage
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
      <div class="fs-lab gs-h"${tip('Le levier de pilotage de la production. « À pleine capacité » : l’usine produit tout ce qu’elle peut, le surplus part en stock (et coûte). « Piloter au stock cible » : elle produit juste ce qu’il faut pour finir la journée avec le stock de produits finis voulu, en jours de commandes ; les matières ne sont consommées ni payées que pour ce qui est produit. Les salaires, eux, restent dus.')}>Production ⓘ</div>
      <div class="gp-shifts" id="gp-prod">${[['pleine', 'À pleine capacité'], ['stock', 'Piloter au stock cible']].map((m) => `<button class="fs-btn" data-pm="${m[0]}">${m[1]}</button>`).join('')}</div>
      <div class="fs-ctl" id="gp-cibc"><label>Stock cible</label><input class="fs-range" type="range" data-p="cible" min="0" max="30" step="1" value="${G.cfg.prod.cible}"><output data-o="cible">${G.cfg.prod.cible} j</output></div>
      <div class="gs-d" id="gp-prodd"></div>
      <div class="fs-lab gs-h"${tip('Le nombre d’équipes décide de la capacité et des salaires. Passer de 2x8 à 3x8 augmente la capacité de 50 % mais coûte plus qu’une équipe de plus : prime de nuit, fatigue (productivité et absentéisme), usure des machines sans fenêtre d’entretien. Réduire les équipes entraîne des indemnités de licenciement et tend le climat social.')}>Équipes ⓘ</div>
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
      if (e.target.dataset && e.target.dataset.p) { // levier Production : stock cible en jours de commandes
        G.cfg.prod[e.target.dataset.p] = Number(e.target.value); q('[data-o="cible"]').textContent = e.target.value + ' j'; refresh(); render(); return
      }
      if (!k) return
      G.cfg.hr[k] = Number(e.target.value)
      q(`[data-o="${k}"]`).textContent = k === 'leave' ? e.target.value + ' j' : Math.round(e.target.value * 100) + ' %'
      applyAll()
      oBuf(plan.stations[0].id, sim.st[plan.stations[0].id].cap) // déclenche la remise à zéro de la fenêtre de mesure
      refresh(); render()
    })
    card.addEventListener('click', (e) => {
      const pm = e.target.closest('[data-pm]')
      if (pm) { G.cfg.prod.mode = pm.dataset.pm; refresh(); render(); return }
      const sh = e.target.closest('[data-sh]')
      if (sh) { G.cfg.shifts = Number(sh.dataset.sh); applyAll(); commit(); return }
      if (e.target.id === 'gp-brade') { K.liquider(co, Number(q('#gp-rem').value)); render() }
    })

    let timer = null
    function refresh() {
      clearTimeout(timer)
      timer = setTimeout(() => {
        const cfg = cfgNow(), cp = fc2(cfg), eco = economics(plan, spec, cfg, cp.res)
        G.last = { cfg, res: cp.res, res0: cp.res0, res1: cp.res1, eco }
        G.pressKey = cfg.pressMult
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
          const mAvant = co.m
          // un jour d'usine : capacité (rodage, équipes, climat social), production selon le levier, matières payées à la réception, bureau d'études
          G.jour = jourUsine({ co, appro: G.appro, bureau: G.bureau }, { plan, spec, cfg: cfgNow(), res0: G.last.res0, res1: G.last.res1, bruit: Math.random() })
          if (G.bureau && pressMult(G.bureau, G.cfg.shifts, hps) !== G.pressKey) refresh() // références ou changement rapide modifiés : la cadence des presses change
          if (co.m !== mAvant) {
            bilanMatieres(co.hist[co.hist.length - 1])
            applyAll() // le rodage a baissé : la 3D suit
            announce(co.hist[co.hist.length - 1]); if (stopAt >= 0 && co.m >= stopAt) { setMode(0); stopAt = -1 } else if (mode !== 3) { /* le jeu continue */ }
            refresh()
          }
        }
      }
      render()
      requestAnimationFrame(loop)
    }
    /** écart de coût matière du mois (prévu / réalisé) et ruptures : une ligne dans le journal quand le préréglage a un approvisionnement */
    const pc = (x) => (x >= 0 ? '+' : '−') + Math.abs(x * 100).toFixed(1).replace('.', ',') + ' %'
    function bilanMatieres(M) {
      if (!G.appro) return
      const ec = M.matPrevu > 0 ? M.materials / M.matPrevu - 1 : 0, nr = Object.keys(M.rupt || {}).length
      K.note(co, `Matières ${M.name} : prévu ${eur(M.matPrevu)}, réalisé ${eur(M.materials)} (${pc(ec)})` + (M.jRupt ? ` · ruptures : ${M.jRupt} jour${M.jRupt > 1 ? 's' : ''} d’arrêt (${Object.keys(M.rupt).join(', ')})` : ' · aucune rupture') + (nr ? '' : ''))
    }
    function announce(M) {
      const mat = G.appro ? ` · matières ${eur(M.materials)} pour ${eur(M.matPrevu)} prévus` + (M.jRupt ? ` · ${M.jRupt} j de rupture` : '') : ''
      const b = $(`<div class="gp-bilan"><b>Bilan de ${esc(M.name)}</b><span>Résultat ${eur(M.result)} · ${Math.round(M.service * 100)} % du carnet livré · stock ${fmtN(M.stockEnd)} · retard ${fmtN(M.backlogEnd)}${mat}</span></div>`)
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
        row('Valeur / possession', `${eur(co.stock * E.material)} · −${eur((co.stock * E.material * co.P.holdRate))}/mois`, 'Valeur du stock au coût matière, et coût mensuel de possession (2 % : entrepôt, assurance, immobilisation de trésorerie, obsolescence).') +
        (co.eros > 0.002 ? row('Prix de vente', `−${(co.eros * 100).toFixed(1).replace('.', ',')} %`, 'Vos bradages ont appris à vos clients à attendre les soldes : le prix de vente à plein tarif baisse, proportionnellement aux volumes bradés, puis se rétablit peu à peu (30 % par mois).', 'neg') : '')
      const rem = Number(q('#gp-rem').value), dv = K.devis(co, rem)
      q('#gp-remo').textContent = Math.round(rem * 100) + ' %'
      q('#gp-remd').innerHTML = co.stock < 1 ? 'Pas de stock à brader.' : `Vend ${fmtN(dv.units)} ${unit} pour <b>${eur(dv.cash)}</b>${dv.vsCost < 0 ? ` · <b class="neg">sous le coût matière (${eur(dv.vsCost)})</b>` : ` · ${sgn(dv.vsCost, eur0)} sur le coût matière`}<br><small>À partir de ${Math.round(co.P.liquidateAt * 100)} % de remise, tout le stock part ; en dessous, une partie seulement.</small>`
      q('#gp-brade').disabled = co.stock < 1
      const res = M.revenue - M.materials - M.labor - M.other - M.amort - M.hold - M.bureau - M.approFrais + M.oneoff
      const flux = M.revenue - M.achats - M.labor - M.other - M.hold - M.bureau - M.approFrais + M.oneoff + M.capex
      const ecM = M.matPrevu > 0 ? M.materials / M.matPrevu - 1 : 0
      q('#gp-res').innerHTML = row('Chiffre d’affaires', eur(M.revenue)) + row('Matières consommées', eur(-M.materials), G.appro ? 'Coût réalisé des matières consommées par la production. Elles sont PAYÉES à la réception (ligne « Flux de trésorerie »), pas à la production.' : '') +
        (G.appro ? row('Matières : prévu / réalisé', `${eur(M.matPrevu)} / ${eur(M.materials)} (${pc(ecM)})`, 'Coût standard (prévu) des matières consommées ce mois-ci, contre le coût réellement payé (prix spot, contrat, import d’urgence). L’écart vient du marché et des ruptures.', ecM > 0.02 ? 'neg' : '') +
          row('Ruptures de matière', M.jRupt ? `${M.jRupt} j d’arrêt` : 'aucune', 'Jours du mois où une matière a manqué : la production s’arrête pour la part non couverte.', M.jRupt ? 'neg' : '') : '') +
        row('Salaires', eur(-M.labor), 'Dont prime de nuit, rotation due au climat social et équipe de maintenance des robots.') + row('Amortissement (non décaissé)', eur(-M.amort), 'Charge comptable : le matériel est payé le jour de l’achat (ligne « Achats de matériel »), pas chaque jour. L’amortissement baisse le résultat, pas la trésorerie.') +
        row('Entretien, énergie, frais fixes', eur(-M.other)) + row('Possession du stock', eur(-(M.hold + M.approFrais)), G.appro ? 'Produits finis, matières et intermédiaires en stock, plus les pénalités de contrat.' : '') +
        (G.bureau ? row('Bureau d’études', eur(-M.bureau), 'Salaires, licences, stockage et fabrication des moules, recrutements.') : '') +
        (M.oneoff ? row('Indemnités, embauches, intérêts', eur(M.oneoff), 'Charges ponctuelles du mois : embauches, indemnités de licenciement, intérêts du découvert.') : '') +
        row('Résultat du mois (en cours)', eur(res), 'Résultat comptable : amortissement compris, achats de matériel exclus.', res < 0 ? 'neg' : 'pos') +
        (M.capex ? row('Achats de matériel', eur(M.capex), 'Sorties de trésorerie pour acheter (ou rentrées pour revendre) des machines et des pièces : ce n’est pas une charge, c’est un investissement.') : '') +
        row('Flux de trésorerie', eur(flux), 'Ce qui entre et sort réellement de la caisse ce mois-ci : résultat + amortissement + achats ou reventes de matériel.', flux < 0 ? 'neg' : '') +
        (co.hist.length ? row('Mois précédent', eur(co.hist[co.hist.length - 1].result) + ' · ' + Math.round(co.hist[co.hist.length - 1].service * 100) + ' % livré', 'Résultat et taux de livraison du mois précédent.') : '')
      q('#gp-sh').querySelectorAll('[data-sh]').forEach((b) => b.classList.toggle('on', Number(b.dataset.sh) === G.cfg.shifts))
      q('#gp-prod').querySelectorAll('[data-pm]').forEach((b) => b.classList.toggle('on', b.dataset.pm === G.cfg.prod.mode))
      const cib = q('[data-p="cible"]'); cib.disabled = G.cfg.prod.mode !== 'stock'; q('#gp-cibc').style.opacity = cib.disabled ? 0.45 : 1
      const cmdJ = K.commandesParJour(co), jr0 = G.jour
      q('#gp-prodd').innerHTML = G.cfg.prod.mode === 'stock'
        ? `Cible : ${fmtN(G.cfg.prod.cible * cmdJ)} ${unit} (${G.cfg.prod.cible} j de commandes en stock).` + (jr0 ? `<br>Hier : ${fmtN(jr0.fait)} ${unit} produites pour une capacité de ${fmtN(jr0.cap)}.` : `<br>Capacité ${fmtN(cap)} ${unit}/jour pour ${fmtN(cmdJ)} commandés.`)
        : `Pleine capacité : ${fmtN(cap)} ${unit}/jour pour ${fmtN(cmdJ)} commandés${cap > cmdJ * 1.02 ? ` : le surplus (${fmtN(cap - cmdJ)}/jour) part en stock.` : '.'}`
      const h = hrEffects(G.cfg.hr), cl = eco.cl, ten = co.social.tension
      q('#gs-fx').innerHTML = `Effectif ${eco.heads.toFixed(0)} pers. · production ${fmtN(eco.out)} ${unit}/jour · postes manuels ×${h.mult.toFixed(2).replace('.', ',')} · absentéisme ${((h.abs + cl.absExtra) * 100).toFixed(1).replace('.', ',')} % · rotation ${Math.round((h.turn + cl.turn) * 100)} %/an` +
        `<br>Climat social : <b class="${ten > 0.25 ? 'neg' : ''}">${ten < 0.05 ? 'serein' : ten < 0.25 ? 'sensible' : ten < 0.5 ? 'tendu' : 'très tendu'}</b> (${Math.round(ten * 100)} %)${co.rodage > 0.02 ? ` · robots en rodage : ${Math.round(co.rodage * 100)} %` : ''}${G.cfg.shifts >= 3 ? ' · équipe de nuit : fatigue et usure' : ''}${eco.cells ? ` · maintenance qualifiée : ${eur(eco.tech)}/jour` : ''}`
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
      // comparaison en RÉGIME ÉTABLI (robots rodés) : le rodage des cellules neuves est détaillé à part
      const id = app.sel, tok = ++wiToken, vs = variants(id), bCfg = Object.assign({}, G.last.cfg, { rodage: 0 }), baseRes = fc(bCfg), base = economics(plan, spec, bCfg, baseRes)
      box.innerHTML = '<div class="fs-lab">Et si… ?</div>' + vs.map((v) => `<div class="gs-v" data-k="${v.key}"><button class="fs-btn">${v.label}</button><span class="gs-d">calcul…</span></div>`).join('')
      let i = 0
      const next = () => {
        if (tok !== wiToken || i >= vs.length) return
        const v = vs[i++], vc = Object.assign({}, v.cfg, { rodage: 0 }), res = fc(vc), eco = economics(plan, spec, vc, res), el = box.querySelector(`[data-k="${v.key}"] .gs-d`)
        if (el) {
          const dm = (eco.margin - base.margin) * 22, dmCash = (eco.cash - base.cash) * 22, dq = res.perDay - baseRes.perDay, cd = cashDelta(plan, spec, G.last.cfg, v.cfg, co.P, E.wage)
          const pay = cd.net < 0 ? (dmCash > 0 ? `retour en ${(-cd.net / dmCash).toFixed(1).replace('.', ',')} mois` : 'ne se rembourse pas') : 'sans investissement'
          let suite = ''
          if (cd.newRobots > 0) { // conséquences de la robotisation : rodage et climat social
            const r1 = fc(Object.assign({}, v.cfg, { rodage: 1 }))
            suite += `<br>rodage (${co.P.rodageMois} mois) : ${nf.format(Math.round(r1.perDay - res.perDay))} ${esc(spec.product.unit)}/j au départ, pannes et rebuts en plus`
          }
          if (cd.heads < -1e-9) suite += `<br>climat social : +${(co.P.socialChoc * (-cd.heads / Math.max(1, cd.headsBefore)) * 100).toFixed(0)} points de tension (absentéisme, rotation, productivité pendant quelques mois)`
          const flat = Math.abs(dq) < baseRes.perDay * 0.01
          const cash = cd.net ? `<br>trésorerie tout de suite : <b class="${cd.net >= 0 ? 'pos' : 'neg'}">${sgn(cd.net, (x) => nf.format(x))} €</b>${cd.severance ? ` (dont indemnités −${nf.format(cd.severance)} €)` : ''}${cd.resale ? ` (revente +${nf.format(cd.resale)} €)` : ''}` : ''
          el.innerHTML = `<b class="${flat ? '' : dq >= 0 ? 'pos' : 'neg'}">${flat ? '≈ 0' : sgn(dq, (x) => nf.format(x))}</b> ${esc(spec.product.unit)}/j · <b class="${dm >= 0 ? 'pos' : 'neg'}">${sgn(dm, (x) => nf.format(x))} €</b>/mois · ${pay}${cash}${suite}<br><small>goulot → ${esc(plan.byId[res.bottleneck].name)}</small>`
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
    /** tout l'état de la partie, en JSON pur (sauvegarde, rejeu) : carnet (avec climat social, rodage, érosion du prix), approvisionnement, bureau, réglages */
    app.gestion.etat = () => JSON.parse(JSON.stringify({ co: G.co, appro: G.appro, bureau: G.bureau, reglages: G.cfg }))
    app.gestion.cfgNow = cfgNow
    // l'écran d'approvisionnement et du bureau d'études (appro_ui.js) s'accroche à app.gestion.appro / app.gestion.bureau
    if (FS.ApproUI && FS.ApproUI.mount) FS.ApproUI.mount(app)
  }
})(typeof globalThis !== 'undefined' ? globalThis : window)
