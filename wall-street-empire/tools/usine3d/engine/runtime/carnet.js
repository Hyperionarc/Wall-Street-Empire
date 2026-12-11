/*
 * Carnet de commandes : le « monde » dans lequel l'usine tourne, mois par mois.
 *  - demande mensuelle vivante : saisonnalité + chocs persistants + événements (pic de commandes, client qui réduit) ;
 *  - carnet, retard cumulé (backlog), stock de produits finis, trésorerie ;
 *  - si l'usine dépasse le carnet, le surplus devient du stock (qui coûte) ; si elle reste en dessous, le retard grossit ;
 *  - bradage du stock, mouvements de trésorerie ponctuels (achat, revente de machine, indemnités…).
 * Modèle PUR : l'état est un objet JSON (sauvegarde, rejeu), les fonctions le font évoluer. Deux flux aléatoires séparés
 * (demande / aléas du jour) : les décisions du joueur ne décalent jamais le scénario de demande, donc deux joueurs
 * avec la même graine vivent la même demande.
 *
 * Trésorerie et résultat sont DEUX choses (pas de double compte) :
 *  - un achat de machine sort de la trésorerie le jour de l'achat (`mouvement(…, 'capex')`, rubrique M.capex) mais n'est pas une charge ;
 *  - l'amortissement (cost.amort) figure au résultat comptable M.result mais n'est PAS une dépense de trésorerie ;
 *  - M.flux = flux de trésorerie du mois = résultat + amortissement + achats/reventes de matériel (c'est lui que le score additionne).
 * L'état porte aussi trois mémoires qui s'amortissent avec le temps : le CLIMAT SOCIAL (s.social.tension, 0 à 1 : monte quand on licencie
 * ou remplace des personnes), le RODAGE des robots (s.rodage, 1 = cellules neuves, 0 = rodées) et l'ÉROSION DU PRIX (s.eros : les clients
 * attendent les soldes après un bradage). Leurs effets sur la production et les coûts sont calculés dans gestion.js.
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
    // ---- mémoires qui s'amortissent (HYPOTHÈSES DE JEU) ----
    socialChoc: 1.5, // climat social : tension += 1,5 x (part des effectifs licenciée ou remplacée) ; 20 % de départs = 0,3 ; plafond 1
    socialDemiVie: 3, // la tension perd la moitié de sa valeur en 3 mois
    rodageMois: 4, // une cellule robotisée neuve est « rodée » après 4 mois (le rodage décroît linéairement de 1 à 0)
    bradeErosion: 0.2, // chaque bradage apprend aux clients à attendre les soldes : érosion du prix += 0,2 x (volume bradé / carnet du mois), quelle que soit la remise
    bradeRecup: 0.3, // 30 % de l'érosion se résorbe à chaque fin de mois (demi-vie ≈ 2 mois) ; plafond 35 % de baisse
    bradeMax: 0.35,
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

  const blank = () => ({ orders: 0, carry: 0, shipped: 0, produced: 0, revenue: 0, materials: 0, labor: 0, other: 0, amort: 0, hold: 0, oneoff: 0, capex: 0, lost: 0, bradage: 0, bradeUnits: 0,
    achats: 0, matPrevu: 0, approFrais: 0, bureau: 0, jRupt: 0, rupt: {}, prixMoyen: 0, social: 0, rodage: 0 })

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
      t: 0, social: { tension: 0 }, rodage: 0, eros: 0,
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

  /** met à niveau un état sauvegardé avant l'ajout des mémoires (social, rodage, érosion du prix) */
  function ensure(s) {
    if (!s.social) s.social = { tension: 0 }
    if (s.rodage == null) s.rodage = 0
    if (s.eros == null) s.eros = 0
    if (s.t == null) s.t = s.m * JOURS + s.d
    return s
  }
  /** prix de vente du jour : le prix de base moins l'érosion due aux bradages récents */
  const prixNet = (s) => s.E.price * (1 - clamp(s.eros || 0, 0, 0.9))

  /**
   * un jour ouvré : prod = pièces bonnes fabriquées ;
   * cost = { materialPerUnit, labor, other, amort?, … } en € par jour.
   *  - other : charges payées en trésorerie (entretien, énergie, en-cours, frais fixes) ; amort : amortissement (résultat seulement, JAMAIS en trésorerie) ;
   *  - matières : par défaut payées à la production (prod x materialPerUnit). Si cost.matReal est fourni (approvisionnement, appro.js) : matReal = coût
   *    réalisé des matières CONSOMMÉES (charge), matPrevu = coût standard de ces mêmes quantités, achats = matières payées À LA RÉCEPTION (trésorerie) ;
   *  - approFrais : possession des stocks de matière et pénalités de contrat ; bureau : dépenses du bureau d'études ; rupt : { article: 1 } des ruptures du jour.
   */
  function jour(s, prod, cost) {
    ensure(s)
    const M = s.mois, p = P(s), E = s.E
    const o = (M.plannedOrders / JOURS) * clamp(1 + gauss(s, 'j') * 0.12, 0.5, 1.6)
    M.orders += o; s.backlog += o
    const avail = s.stock + prod, ship = Math.min(avail, s.backlog)
    s.backlog -= ship; s.stock = avail - ship
    M.shipped += ship; M.produced += prod
    const px = prixNet(s), rev = ship * px
    const real = cost.matReal != null, mat = real ? cost.matReal : prod * cost.materialPerUnit, achats = cost.achats != null ? cost.achats : mat
    const hold = (s.stock * E.material * p.holdRate) / JOURS
    const amort = cost.amort || 0, bureau = cost.bureau || 0, frais = cost.approFrais || 0
    M.revenue += rev; M.materials += mat; M.labor += cost.labor; M.other += cost.other; M.amort += amort; M.hold += hold
    M.achats += achats; M.matPrevu += real ? (cost.matPrevu != null ? cost.matPrevu : mat) : mat; M.bureau += bureau; M.approFrais += frais
    M.prixMoyen += px / JOURS
    if (cost.rupt) { let r = 0; for (const a in cost.rupt) { M.rupt[a] = (M.rupt[a] || 0) + 1; r = 1 }; M.jRupt += r }
    s.cash += rev - achats - cost.labor - cost.other - hold - bureau - frais // l'amortissement n'est pas une sortie d'argent
    // mémoires : le climat social et le rodage s'estompent, jour après jour
    s.social.tension *= Math.pow(0.5, 1 / (p.socialDemiVie * JOURS))
    if (s.social.tension < 1e-4) s.social.tension = 0
    s.rodage = Math.max(0, s.rodage - 1 / (p.rodageMois * JOURS))
    s.d++; s.t++
    if (s.d >= JOURS) finMois(s)
    return s
  }

  function finMois(s) {
    ensure(s)
    const M = s.mois, p = P(s)
    M.lost = s.backlog * p.lostShare; s.backlog -= M.lost
    if (s.cash < 0) { const i = s.cash * p.overdraft; s.cash += i; M.oneoff += i; log(s, 'Intérêts du découvert : −' + Math.round(-i).toLocaleString('fr-FR') + ' €') }
    M.backlogEnd = s.backlog; M.stockEnd = s.stock; M.cashEnd = s.cash
    M.service = M.shipped / Math.max(1, M.orders + M.carry)
    M.result = M.revenue - M.materials - M.labor - M.other - M.amort - M.hold - M.bureau - M.approFrais + M.oneoff // résultat comptable (amortissement inclus, achats de matériel exclus)
    M.flux = M.revenue - M.achats - M.labor - M.other - M.hold - M.bureau - M.approFrais + M.oneoff + M.capex // flux de trésorerie du mois
    M.social = s.social.tension; M.rodage = s.rodage; M.erosFin = s.eros
    M.name = nomMois(s); M.year = annee(s)
    s.hist.push(M); if (s.hist.length > 36) s.hist.shift()
    if (s.eros > 0.005) log(s, 'Les clients attendent les soldes : prix de vente −' + (s.eros * 100).toFixed(1).replace('.', ',') + ' % (se résorbe peu à peu)')
    s.eros = s.eros * (1 - p.bradeRecup); if (s.eros < 0.002) s.eros = 0
    s.m++; s.d = 0; ouvrirMois(s)
  }

  /**
   * mouvement de trésorerie ponctuel (achat, revente, indemnités…).
   * kind : 'capex' (achat ou revente de matériel : sort/entre de la trésorerie, jamais une charge) ou 'autre' (charge ou produit du mois).
   * Par défaut déduit de l'étiquette : « Achat… », « Revente… », « Atelier… » = capex.
   */
  function mouvement(s, label, amount, kind) {
    ensure(s)
    kind = kind || (/^(Achat|Revente|Atelier)/.test(label) ? 'capex' : 'autre')
    s.cash += amount
    if (kind === 'capex') s.mois.capex += amount; else s.mois.oneoff += amount
    log(s, label + ' : ' + (amount >= 0 ? '+' : '−') + Math.abs(Math.round(amount)).toLocaleString('fr-FR') + ' €')
  }
  /** note au journal (texte libre) */
  const note = (s, t) => log(s, t)

  /** bradage : une remise de 40 % ou plus vide tout le stock, moins n'en vend qu'une partie */
  function devis(s, disc) {
    const f = clamp(disc / s.P.liquidateAt, 0, 1), units = s.stock * f, cash = units * prixNet(s) * (1 - disc)
    return { units, cash, vsCost: cash - units * s.E.material }
  }
  function liquider(s, disc) {
    ensure(s)
    const q = devis(s, disc)
    if (q.units < 1) return q
    const p = P(s)
    s.stock -= q.units; s.cash += q.cash; s.mois.revenue += q.cash; s.mois.bradage += q.cash; s.mois.bradeUnits += q.units
    // les clients attendent les soldes : érosion du prix proportionnelle au volume bradé (et à la profondeur de la remise)
    s.eros = clamp(s.eros + p.bradeErosion * (q.units / Math.max(1, s.mois.plannedOrders)), 0, p.bradeMax)
    log(s, 'Stock bradé à −' + Math.round(disc * 100) + ' % : ' + Math.round(q.units).toLocaleString('fr-FR') + ' pièces, +' + Math.round(q.cash).toLocaleString('fr-FR') + ' €')
    return q
  }

  /* ---- mémoires : climat social, rodage ---- */
  /** licenciement ou remplacement de personnes : part = fraction des effectifs concernée (0 à 1) → la tension monte */
  function tensionSociale(s, part, pourquoi) {
    ensure(s)
    if (!(part > 0)) return s.social.tension
    const avant = s.social.tension
    s.social.tension = clamp(avant + P(s).socialChoc * part, 0, 1)
    if (s.social.tension >= 0.4 && avant < 0.4) log(s, 'Climat social tendu' + (pourquoi ? ' (' + pourquoi + ')' : '') + ' : absentéisme, rotation et productivité se dégradent pendant quelques mois.')
    return s.social.tension
  }
  /** installation de cellules robotisées : part = fraction du parc robotisé qui est neuve (0 à 1) ; le rodage remonte */
  function robotiser(s, part) {
    ensure(s)
    if (part > 0) s.rodage = clamp(s.rodage + part * (1 - s.rodage), 0, 1)
    return s.rodage
  }

  /**
   * production demandée aujourd'hui (pièces) : pol = { mode: 'pleine' | 'stock', cible (jours de commandes), marge }.
   *  - 'pleine' : l'usine tourne à pleine capacité ;
   *  - 'stock'  : « produire jusqu'au stock cible » (order-up-to) : production = min(capacité, cible + retard + commandes du jour − stock).
   *    Les jours de couverture s'appliquent à la demande du mois, qui glisse vers la prévision du mois suivant au fil des jours.
   */
  function besoin(s, pol, cap) {
    if (!pol || pol.mode !== 'stock') return cap
    const M = s.mois, dJ = M.plannedOrders / JOURS, w = clamp(s.d / JOURS, 0, 1)
    const ref = (1 - w) * dJ + w * (prevision(s) / JOURS)
    return Math.min(cap, Math.max(0, ((pol.cible || 0) * ref + s.backlog + dJ - s.stock) * (1 + (pol.marge || 0))))
  }

  FS.Carnet = { JOURS, MOIS, PARAMS, creer, ensure, jour, finMois, mouvement, note, devis, liquider, tensionSociale, robotiser, besoin, prixNet, prevision, aLivrer, commandesParJour, nomMois, annee, demande }
})(typeof globalThis !== 'undefined' ? globalThis : window)
