/*
 * Carnet de commandes : le « monde » dans lequel l'usine tourne, mois par mois.
 *  - demande mensuelle vivante : saisonnalité + chocs persistants + événements (pic de commandes, client qui réduit) ;
 *  - carnet, retard cumulé (backlog), stock de produits finis, trésorerie ;
 *  - si l'usine dépasse le carnet, le surplus devient du stock (qui coûte) ; si elle reste en dessous, le retard grossit ;
 *  - bradage du stock, mouvements de trésorerie ponctuels (achat, revente de machine, indemnités…).
 * Modèle PUR : l'état est un objet JSON (sauvegarde, rejeu), les fonctions le font évoluer. Deux flux aléatoires séparés
 * (demande / aléas du jour) : les décisions du joueur ne décalent jamais le scénario de demande, donc deux joueurs
 * avec la même graine vivent la même demande.
 * Tous les coefficients sont des HYPOTHÈSES DE JEU, à calibrer avant un usage pédagogique.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const JOURS = 22 // jours ouvrés par mois
  const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))

  const PARAMS = {
    vol: 0.1, // écart-type du choc mensuel de demande
    persist: 0.5, // mémoire du choc d'un mois sur l'autre
    holdRate: 0.02, // possession du stock : 2 % de sa valeur matière par mois
    lostShare: 0.2, // part du retard qui s'annule chaque fin de mois (clients qui partent)
    resale: 0.55, // revente d'une machine : part du prix d'achat
    overdraft: 0.012, // intérêts mensuels du découvert
    severance: 1.5, // indemnité de licenciement, en mois de salaire
    hiring: 0.4, // embauche et formation, en mois de salaire
    liquidateAt: 0.4, // remise qui vide tout le stock : en dessous on n'en vend qu'une partie
    cash0: 1500000,
  }

  /* ---- flux aléatoires : état = un entier, avancé à chaque tirage (mulberry32) ---- */
  function tirer(s, k) {
    let a = (s.rs[k] = (s.rs[k] + 0x6d2b79f5) | 0)
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
  const gauss = (s, k) => Math.sqrt(-2 * Math.log(1 - tirer(s, k))) * Math.cos(2 * Math.PI * tirer(s, k))
  const hash = (x) => { let t = (x | 0) + 0x6d2b79f5; t = Math.imul(t ^ (t >>> 15), 1 | t); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }

  const P = (s) => s.P

  /** génère le mois m de demande (flux « d » : indépendant de tout ce que fait le joueur) */
  function genMonth(s, m) {
    const p = P(s)
    s.dem.shock = p.persist * s.dem.shock + gauss(s, 'd') * p.vol * Math.sqrt(1 - p.persist * p.persist)
    let event = null
    if (s.dem.ev && s.dem.ev.left > 0) { s.dem.ev.left--; event = s.dem.ev.def; if (!s.dem.ev.left) s.dem.ev = null }
    else if (m > 1 && tirer(s, 'd') < 0.14) {
      const pic = tirer(s, 'd') < 0.5
      const def = pic
        ? { kind: 'pic', mult: 1.3, label: 'Pic de commandes : un grand client passe un ordre exceptionnel.' }
        : { kind: 'creux', mult: 0.72, label: 'Un client majeur réduit ses commandes pendant deux mois.' }
      s.dem.ev = { left: pic ? 0 : 1, def }; event = def; if (!s.dem.ev.left) s.dem.ev = null
    }
    const sais = s.dem.season[(s.m0 + m) % 12]
    return { orders: Math.round(s.dem.baseDay * JOURS * sais * clamp(1 + s.dem.shock, 0.6, 1.5) * (event ? event.mult : 1)), event, season: sais }
  }
  const demande = (s, m) => { while (s.dem.mois.length <= m + 1) s.dem.mois.push(genMonth(s, s.dem.mois.length)); return s.dem.mois[m] }

  const blank = () => ({ orders: 0, carry: 0, shipped: 0, produced: 0, revenue: 0, materials: 0, labor: 0, other: 0, hold: 0, oneoff: 0, lost: 0, bradage: 0 })

  function log(s, t) { s.journal.unshift({ m: s.m, d: s.d, t }); if (s.journal.length > 40) s.journal.pop() }

  function ouvrirMois(s) {
    const dm = demande(s, s.m)
    s.mois = Object.assign(blank(), { carry: s.backlog, plannedOrders: dm.orders, event: dm.event, season: dm.season })
    if (dm.event) log(s, dm.event.label)
  }

  /** nouvel état. spec = spécification de l'usine (eco, demand, seed), plan = plan du moteur */
  function creer(spec, plan, opt) {
    opt = opt || {}
    const D = spec.demand || {}
    const seed = opt.seed != null ? opt.seed : (spec.seed || 1) * 7919 + 13
    const s = {
      v: 1, seed, m0: opt.startMonth || 0, m: 0, d: 0,
      P: Object.assign({}, PARAMS, spec.carnet || {}, opt.params || {}),
      E: Object.assign({ price: 1, material: 0.5, wage: 90 }, spec.eco || {}),
      rs: { d: seed >>> 0, j: (seed * 31 + 7) >>> 0 },
      dem: { baseDay: D.perDay || (plan && plan.perDay) || 1000, season: D.season || [1, 0.96, 1, 1.02, 1.03, 1, 0.92, 0.88, 1.06, 1.1, 1.18, 1.22], shock: 0, ev: null, mois: [] },
      cash: 0, stock: 0, backlog: 0, journal: [], hist: [], mois: null,
    }
    s.cash = s.P.cash0
    ouvrirMois(s)
    return s
  }

  const nomMois = (s) => MOIS[(s.m0 + s.m) % 12]
  const annee = (s) => 1 + Math.floor((s.m0 + s.m) / 12)
  const commandesParJour = (s) => s.mois.plannedOrders / JOURS
  /** prévision commerciale du mois suivant : la vraie valeur brouillée de ±8 % (bruit lié à la graine et au mois) */
  const prevision = (s) => Math.round(demande(s, s.m + 1).orders * (0.92 + 0.16 * hash(s.seed + s.m * 131)))
  const aLivrer = (s) => s.mois.orders + s.mois.carry // commandes reçues + retard reporté

  /** un jour ouvré : prod = pièces bonnes fabriquées ; cost = { materialPerUnit, labor, other } en € par jour */
  function jour(s, prod, cost) {
    const M = s.mois, p = P(s), E = s.E
    const o = (M.plannedOrders / JOURS) * clamp(1 + gauss(s, 'j') * 0.12, 0.5, 1.6)
    M.orders += o; s.backlog += o
    const avail = s.stock + prod, ship = Math.min(avail, s.backlog)
    s.backlog -= ship; s.stock = avail - ship
    M.shipped += ship; M.produced += prod
    const rev = ship * E.price, mat = prod * cost.materialPerUnit, hold = (s.stock * E.material * p.holdRate) / JOURS
    M.revenue += rev; M.materials += mat; M.labor += cost.labor; M.other += cost.other; M.hold += hold
    s.cash += rev - mat - cost.labor - cost.other - hold
    s.d++
    if (s.d >= JOURS) finMois(s)
    return s
  }

  function finMois(s) {
    const M = s.mois, p = P(s)
    M.lost = s.backlog * p.lostShare; s.backlog -= M.lost
    if (s.cash < 0) { const i = s.cash * p.overdraft; s.cash += i; M.oneoff += i; log(s, 'Intérêts du découvert : −' + Math.round(-i).toLocaleString('fr-FR') + ' €') }
    M.backlogEnd = s.backlog; M.stockEnd = s.stock; M.cashEnd = s.cash
    M.service = M.shipped / Math.max(1, M.orders + M.carry)
    M.result = M.revenue - M.materials - M.labor - M.other - M.hold + M.oneoff
    M.name = nomMois(s); M.year = annee(s)
    s.hist.push(M); if (s.hist.length > 36) s.hist.shift()
    s.m++; s.d = 0; ouvrirMois(s)
  }

  /** mouvement de trésorerie ponctuel (achat, revente, indemnités…) */
  function mouvement(s, label, amount) {
    s.cash += amount; s.mois.oneoff += amount
    log(s, label + ' : ' + (amount >= 0 ? '+' : '−') + Math.abs(Math.round(amount)).toLocaleString('fr-FR') + ' €')
  }

  /** bradage : une remise de 40 % ou plus vide tout le stock, moins n'en vend qu'une partie */
  function devis(s, disc) {
    const f = clamp(disc / s.P.liquidateAt, 0, 1), units = s.stock * f, cash = units * s.E.price * (1 - disc)
    return { units, cash, vsCost: cash - units * s.E.material }
  }
  function liquider(s, disc) {
    const q = devis(s, disc)
    if (q.units < 1) return q
    s.stock -= q.units; s.cash += q.cash; s.mois.revenue += q.cash; s.mois.bradage += q.cash
    log(s, 'Stock bradé à −' + Math.round(disc * 100) + ' % : ' + Math.round(q.units).toLocaleString('fr-FR') + ' pièces, +' + Math.round(q.cash).toLocaleString('fr-FR') + ' €')
    return q
  }

  FS.Carnet = { JOURS, MOIS, PARAMS, creer, jour, finMois, mouvement, devis, liquider, prevision, aLivrer, commandesParJour, nomMois, annee, demande }
})(typeof globalThis !== 'undefined' ? globalThis : window)
