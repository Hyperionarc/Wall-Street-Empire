// score.mjs : mesurer la qualité d'un réglage d'usine, de façon équitable (sous Node, sans navigateur).
//
//   import { creerBanc, simuler, evaluer, noter, reglageBase, reglageStandard, chargerReference } from './score.mjs'
//   const banc = creerBanc('textile')
//   const ref  = chargerReference(banc)                // scenarios/textile.ref.json (voir optimiseur.mjs)
//   const note = noter(banc, reglageStandard(banc), { ref })   // { global, axes:{marge,service,robustesse}, ... }
//
// Un RÉGLAGE est un objet JSON : { config, politique }
//   config    = { servers:{poste:emplacements}, robot:{poste:true}, shifts:2 }   (état de l'usine au mois 0)
//   politique = règle de réaction mensuelle (voir POLITIQUE0 : équipes, pilotage de la production, stock cible, bradage, machines)
//
// Simulation : 12 mois (ou N). L'usine est « vue » par l'oracle FS.forecast (cache par configuration, une seule fois par
// configuration, 100 à 150 ms l'appel) ; le monde est le carnet de commandes (carnet.js, graine donnée). Les décisions du
// réglage ne décalent jamais le calendrier de demande : mêmes graines = même monde pour tous.
//
// La journée d'usine est CELLE DU JEU : FS.Gestion.jourUsine (gestion.js) : capacité de l'oracle (rodage des robots interpolé), équipes (prime de nuit, fatigue),
// climat social, levier Production (pleine capacité / stock cible), bradage et son érosion du prix, achats et reventes de matériel. Aucune règle n'est
// recopiée ici : un changement de coefficient dans gestion.js ou carnet.js se voit tout de suite dans le score et dans l'optimiseur.
//
// Critère J (en €) = Σ flux de trésorerie mensuels (carnet.js : M.flux = résultat + amortissement + achats/reventes de matériel ; l'amortissement n'est PAS une sortie d'argent)
//                  + stock final valorisé au plus bas du coût matière et du prix de liquidation (prix x « clearance » 0,6 de gestion.js) : jamais de marge
//                    comptée sur du stock invendu + valeur de reprise des machines (55 % du prix d'achat)
//                  − pénalités de service (PEN × prix × pièces livrées en deçà de 95 % du carnet à livrer, chaque mois).
// Faillite (découvert au-delà du plafond de 1,5 M€ à un moment du parcours) : J retranché de 1 M€, une fois (la simulation va à son terme,
// pour que le score ne tombe pas d'une falaise).
//
// Score relatif (0 à 100, non plafonné) = (J − J_rien) / (J_réf − J_rien), sur les MÊMES graines, en agrégeant les graines
// (somme des écarts : une graine calme ne fausse pas le quotient). 0 = « ne rien toucher » ; 100 = « meilleure solution connue »
// (jamais un optimum mathématique : une politique fixe trouvée par recherche, qu'un joueur qui s'adapte peut dépasser).
// Tous les coefficients de ce fichier (pénalités, plafond de découvert, bruit de production) sont des HYPOTHÈSES DE JEU.
import fs from 'node:fs'
import vm from 'node:vm'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export const ICI = path.dirname(fileURLToPath(import.meta.url))

/** hypothèses d'évaluation (affichables dans la note) */
export const HYP = {
  seuilService: 0.95, // taux de service contractuel
  penalite: 0.2, // part du prix de vente perdue par pièce livrée en dessous du seuil
  plafondDecouvert: 1.5e6, // faillite si la trésorerie passe sous −plafond
  penaliteFaillite: 1e6, // retranchée de J, une fois, en cas de faillite (la simulation va à son terme : pas de falaise)
  // (l'aléa journalier de la capacité, ±3 %, est dans gestion.js : COEF.prod.bruit)
  graines: 8, // nombre de graines de notation par défaut
  mois: 12,
}

/** politique de réaction par défaut = « ne rien toucher » : rien ne bouge, l'usine tourne à pleine capacité */
export const POLITIQUE0 = {
  adaptEquipes: false, // ajuster le nombre d'équipes chaque mois
  eMin: 1, eMax: 3, // bornes d'équipes (1x8 à 3x8)
  tol: 0.0, // on accepte une capacité jusqu'à tol en dessous du besoin avant de passer à l'équipe supérieure
  inertie: 0.15, // on garde l'équipe actuelle tant que la capacité ne dépasse pas le besoin de plus de 15 % (limite les embauches/licenciements)
  pilote: false, // true : la production est bridée au besoin (« produire jusqu'au stock cible »)
  cover: 0, // stock de produits finis visé en fin de mois, en jours de la demande prévue du mois suivant
  marge: 0, // marge de sécurité sur le programme de production (+x %)
  brade: 0, // seuil de bradage en jours de couverture (0 = jamais)
  remiseMax: 0.3, // remise maximale du bradage
  ajout: false, // ajouter une machine au goulot si la capacité manque durablement à 3x8
  retrait: false, // retirer une machine peu utilisée si la capacité est durablement en excès à l'équipe minimale
  patience: 2, // mois de constat avant d'ajouter ou de retirer
  maxMachines: 1.6, // plafond d'ajout : facteur sur le nombre d'emplacements de départ
}

const clone = (o) => JSON.parse(JSON.stringify(o))
const moyenne = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0)
const ecartType = (a) => { const m = moyenne(a); return Math.sqrt(moyenne(a.map((x) => (x - m) * (x - m)))) }

/* ------------------------------------------------------------------ banc d'essai : moteur + oracle */

/** charge le moteur dans un contexte vm (comme test_gestion.mjs) et le preset demandé ; renvoie le « banc » */
export function creerBanc(preset = 'textile', opt = {}) {
  const ctx = { console }
  ctx.globalThis = ctx
  vm.createContext(ctx)
  for (const f of ['des.js', 'gestion.js', 'carnet.js']) vm.runInContext(fs.readFileSync(path.join(ICI, 'engine/runtime', f), 'utf8'), ctx, { filename: f })
  const FS = ctx.FactorySkill
  let spec = null
  FS.define = (s) => { spec = s }
  vm.runInContext(fs.readFileSync(path.join(ICI, 'presets', preset + '.js'), 'utf8'), ctx, { filename: preset + '.js' })
  if (!spec) throw new Error('preset sans FactorySkill.define : ' + preset)
  const plan = FS.plan(spec), G = FS.Gestion, K = FS.Carnet
  const E = Object.assign({}, G.ECO0, spec.eco || {})
  const specSh = plan.cal.shifts
  const cacheMax = opt.cacheMax || 4000
  const cache = new Map()
  const stats = { appels: 0, ms: 0, hits: 0, maxMs: 0 }
  const cle = (cfg, niveau) => plan.stations.map((d) => d.id + ':' + cfg.servers[d.id] + (cfg.robot && cfg.robot[d.id] ? 'R' : '')).join('|') + (niveau ? '#rodage' : '') + ((cfg.shifts || 0) >= 3 ? '#3x8' : '')

  /**
   * l'oracle : FS.forecast (release 'capacity' : on mesure la CAPACITÉ, même si le préréglage lâche ses matières au rythme de la demande), une fois par
   * configuration. La sortie est proportionnelle au nombre d'équipes SAUF en 3x8 (usure des machines : mtbf réduit) ; niveau 1 = robots neufs (rodage).
   */
  function oracle(cfg, niveau = 0) {
    const k = cle(cfg, niveau)
    let r = cache.get(k)
    if (r) { stats.hits++; return r }
    const t0 = performance.now()
    const over = G.overrides(plan, { servers: cfg.servers, ct: {}, buffer: {}, robot: cfg.robot || {}, hr: Object.assign({}, G.HR0), shifts: cfg.shifts, rodage: niveau })
    r = FS.forecast(plan, over, { days: 4, warm: 0.4, release: 'capacity' })
    r._eco = {}
    const dt = performance.now() - t0
    stats.appels++; stats.ms += dt; stats.maxMs = Math.max(stats.maxMs, dt)
    cache.set(k, r)
    if (cache.size > cacheMax) cache.delete(cache.keys().next().value)
    return r
  }
  /** compte de résultat par jour pour (configuration, équipes), en régime établi et sans tension sociale */
  function eco(cfg, shifts) {
    const res = oracle(Object.assign({}, cfg, { shifts }))
    let e = res._eco[shifts]
    if (!e) e = res._eco[shifts] = G.economics(plan, spec, { servers: cfg.servers, robot: cfg.robot || {}, hr: Object.assign({}, G.HR0), shifts }, res)
    return e
  }
  const base = { servers: Object.fromEntries(plan.stations.map((d) => [d.id, d.servers])), robot: {}, shifts: specSh }
  const banc = {
    id: spec.id || preset, preset, FS, G, K, spec, plan, E, specSh, base, oracle, eco, stats, cle,
    memo: new Map(), // simulations déjà faites (clé : réglage + graine + mois)
    /** graine entière stable pour l'indice i (1, 2, 3…) : le « monde n° i » est le même pour tous les joueurs */
    semence: (i) => (Math.imul(i + 1, 2654435761) ^ Math.imul(spec.seed || 7, 40503)) >>> 0,
    /** pas d'ajout d'une machine à un poste (continuous : machines entières) */
    pas: (id) => Math.max(1, plan.byId[id].perMachine || 1),
  }
  return banc
}

/* ------------------------------------------------------------------ réglages de référence */

/** « ne rien toucher » : la configuration livrée, deux équipes, pleine capacité, aucune décision */
export function reglageBase(banc) {
  return { nom: 'ne rien toucher', config: clone(banc.base), politique: Object.assign({}, POLITIQUE0) }
}

/**
 * Réglage standard automatique : les formules du cours, sans recherche.
 *  - dimensionnement de chaque poste : CEIL(taux_entrant x cycle / (lot x dispo x utilisation cible)), utilisation cible 85 %
 *    (machines continues arrondies à la machine entière) ; 2x8, aucun robot ;
 *  - stock de sécurité : SS = z x σ x √L avec z = 1,65 (95 %), σ = écart-type de la demande mensuelle (écart-type de choc du carnet x demande),
 *    L = 1 mois (délai de réaction : on décide une fois par mois) ; il s'exprime en jours de la demande prévue ;
 *  - point de commande / « produire jusqu'au stock cible » : la production du mois = commandes + retard + SS − stock, bridée à la capacité.
 * Ne dépend pas de l'avenir. Calcul instantané (aucun appel à l'oracle n'est nécessaire pour le construire).
 */
export function reglageStandard(banc, p = {}) {
  const { plan, K, spec } = banc
  const util = p.util != null ? p.util : 0.85, z = p.z != null ? p.z : 1.65, L = p.L != null ? p.L : 1
  const servers = {}
  for (const d of plan.stations) {
    const pm = banc.pas(d.id)
    let n = Math.max(1, Math.ceil(d.need / util - 1e-9))
    if (pm > 1) n = Math.ceil(n / pm) * pm
    servers[d.id] = n
  }
  const vol = ((spec.carnet && spec.carnet.vol) != null ? spec.carnet.vol : K.PARAMS.vol)
  const cover = z * vol * Math.sqrt(L) * K.JOURS // SS / demande journalière = z σ_mensuel √L / (demande mensuelle / 22)
  return {
    nom: 'réglage standard',
    config: { servers, robot: {}, shifts: banc.specSh },
    politique: Object.assign({}, POLITIQUE0, { pilote: true, cover: Math.round(cover * 100) / 100 }),
    formules: { util, z, L, sigmaMensuel: vol, joursStockSecurite: cover },
  }
}

/* ------------------------------------------------------------------ simulation d'un réglage sur une graine */

const bruit = (seed, i) => { // nombre dans [0,1[ lié à (graine, jour) : indépendant des décisions
  let t = (seed ^ Math.imul(i + 1, 0x9e3779b1)) | 0
  t = Math.imul(t ^ (t >>> 15), 1 | t); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296
}

/**
 * Simule `mois` mois d'un réglage avec la graine n° `graine`. Renvoie les mesures :
 * J, marge (Σ résultats), service moyen, stock moyen, trésorerie minimale, robustesse (écart-type du service mensuel), faillite…
 */
export function simuler(banc, reglage, opt = {}) {
  const mois = opt.mois || HYP.mois, graine = opt.graine != null ? opt.graine : 1
  const mk = opt.memo === false ? null : JSON.stringify([reglage.config, reglage.politique, graine, mois, opt.debut || 0])
  if (mk && banc.memo.has(mk)) return banc.memo.get(mk)
  const { K, G, plan, spec, E, specSh } = banc
  const J = K.JOURS, seed = banc.semence(graine)
  const pol = Object.assign({}, POLITIQUE0, reglage.politique)
  const s = K.creer(spec, plan, { seed, startMonth: opt.debut || 0 })
  let cfg = clone(banc.base)
  const cible0 = Object.assign({ shifts: specSh }, clone(reglage.config || banc.base))
  cible0.robot = cible0.robot || {}
  const depart = banc.base.servers
  const decisions = []
  const mensuel = []
  let tresoMin = s.cash, faillite = false, deficit = 0, excedent = 0

  function changer(nouv, raison) { // achats, reventes, embauches, indemnités, climat social, rodage : EXACTEMENT comme gestion.commit()
    const d = G.changement(K, s, plan, spec, cfg, nouv, E.wage)
    if (d.buy || d.resale || d.hiring || d.severance) decisions.push({ m: s.m, t: raison, net: Math.round(d.net) })
    cfg = nouv
    tresoMin = Math.min(tresoMin, s.cash)
  }
  const S = { co: s } // état de l'entreprise : le score ne simule ni approvisionnement ni bureau d'études (matières payées à la production)

  for (let m = 0; m < mois; m++) {
    if (m === 0) changer(cible0, 'réglage initial')
    // ---- décisions du début de mois (le joueur voit : commandes du mois, retard, stock, prévision brouillée du mois suivant)
    let res = banc.oracle(cfg)
    // capacité par jour avec n équipes : la sortie de l'oracle (2x8) à l'échelle, fatigue et climat social compris ; en 3x8 l'usure fait un autre oracle
    const capJ = (n, r) => (r || banc.oracle(Object.assign({}, cfg, { shifts: n }))).perDay * n / specSh * G.climat(n, s.social.tension).prodK
    const D = s.mois.plannedOrders, Dn = K.prevision(s)
    const besoin = (D + s.backlog + (pol.cover * Dn) / J - s.stock) / J // pièces/jour à produire pour finir le mois au stock cible
    const ok = (n) => capJ(n) >= besoin * (1 - pol.tol)
    let n = cfg.shifts
    if (pol.adaptEquipes) {
      const trop = (x) => capJ(x) > besoin * (1 + pol.inertie)
      if (!ok(n) || trop(n) || n < pol.eMin || n > pol.eMax) {
        let k = pol.eMin
        while (k < pol.eMax && !ok(k)) k++
        n = k
      }
    }
    // ajout / retrait de machine après plusieurs mois de constat
    if (pol.ajout || pol.retrait) {
      const nMax = pol.adaptEquipes ? pol.eMax : n
      if (pol.ajout && n >= nMax && !ok(n)) deficit++; else deficit = 0
      if (pol.retrait && n <= pol.eMin && capJ(n) > besoin * (1 + 0.25) && besoin > 0) excedent++; else excedent = 0
      if (pol.ajout && deficit >= pol.patience) {
        const id = res.bottleneck, pm = banc.pas(id)
        if (cfg.servers[id] + pm <= Math.ceil(depart[id] * pol.maxMachines) + pm - 1) {
          const nv = clone(cfg); nv.servers[id] += pm; nv.shifts = n
          changer(nv, 'ajout machine : ' + id); res = banc.oracle(cfg); deficit = 0
        }
      } else if (pol.retrait && excedent >= pol.patience) {
        // le poste le moins chargé, s'il reste au moins une machine après retrait et que la capacité reste suffisante
        const cand = plan.stations.filter((d) => cfg.servers[d.id] - banc.pas(d.id) >= 1)
          .sort((a, b) => res.st[a.id].util - res.st[b.id].util)
        for (const d of cand.slice(0, 2)) {
          const nv = clone(cfg); nv.servers[d.id] -= banc.pas(d.id); nv.shifts = n
          const r2 = banc.oracle(nv)
          if (capJ(n, r2) >= besoin * 1.1) { changer(nv, 'retrait machine : ' + d.id); res = r2; excedent = 0; break }
        }
      }
    }
    if (n !== cfg.shifts) { const nv = clone(cfg); nv.shifts = n; changer(nv, 'équipes ' + n + 'x8') }
    if (pol.brade > 0 && s.stock > 1) {
      const exces = s.stock - (pol.brade * Dn) / J
      if (exces > 1) { const rem = Math.min(pol.remiseMax, (K.PARAMS.liquidateAt * exces) / s.stock); if (rem > 0.005) { K.liquider(s, rem); decisions.push({ m: s.m, t: 'bradage ' + Math.round(rem * 100) + ' %' }) } }
    }
    // ---- production du mois : la journée d'usine du jeu (levier Production : pleine capacité, ou produire jusqu'au stock cible)
    const robots = G.hasRobots ? G.hasRobots(cfg) : Object.values(cfg.robot || {}).some(Boolean)
    const jc = Object.assign({}, cfg, { prod: pol.pilote ? { mode: 'stock', cible: pol.cover, marge: pol.marge } : { mode: 'pleine' } })
    const m0 = s.m
    for (let d = 0; d < J; d++) {
      const r0 = banc.oracle(cfg, 0), r1 = robots && s.rodage > 1e-6 ? banc.oracle(cfg, 1) : null
      G.jourUsine(S, { plan, spec, cfg: jc, res0: r0, res1: r1, bruit: bruit(seed, m * J + d) })
      if (s.cash < tresoMin) tresoMin = s.cash
      if (s.cash < -HYP.plafondDecouvert) { faillite = true }
    }
    const M = s.hist[s.hist.length - 1]
    mensuel.push({ m: m0, equipes: cfg.shifts, service: M.service, resultat: M.result, flux: M.flux, stock: M.stockEnd, retard: M.backlogEnd, treso: M.cashEnd, commandes: M.orders, produit: M.produced, social: M.social, rodage: M.rodage, prix: M.prixMoyen })
  }
  // ---- mesures
  const H = s.hist
  let penal = 0
  for (const M of H) penal += HYP.penalite * E.price * Math.max(0, HYP.seuilService * (M.orders + M.carry) - M.shipped)
  const marge = H.reduce((a, M) => a + M.flux, 0) // flux de trésorerie : achats de matériel comptés le jour de l'achat, amortissement jamais
  const capexFin = G.snapshot(plan, spec, cfg)
  let valeurMachines = 0
  for (const id in capexFin.st) valeurMachines += capexFin.st[id].n * capexFin.st[id].unit * s.P.resale
  // stock final : le plus bas du coût matière et du prix de liquidation (principe de prudence : jamais de marge sur du stock invendu)
  const valeurStock = s.stock * Math.min(E.material, E.price * E.clearance)
  const serv = H.map((M) => M.service)
  const Jc = marge + valeurStock + valeurMachines - penal - (faillite ? HYP.penaliteFaillite : 0)
  const out = {
    graine, mois: H.length, J: Jc, profit: Jc + penal, marge, penalites: penal, valeurStock, valeurMachines,
    service: moyenne(serv), serviceMin: serv.length ? Math.min(...serv) : 0, robustesse: ecartType(serv),
    stockMoyen: moyenne(H.map((M) => M.stockEnd)), stockFin: s.stock, retardFin: s.backlog,
    tresoMin, tresoFin: s.cash, faillite, config: cfg, mensuel, decisions,
  }
  if (mk) { banc.memo.set(mk, out); if (banc.memo.size > 20000) banc.memo.delete(banc.memo.keys().next().value) }
  return out
}

/** liste des indices de graines : [1..n] par défaut, ou le tableau fourni */
export const listeGraines = (g) => (Array.isArray(g) ? g : Array.from({ length: g || HYP.graines }, (_, i) => i + 1))

/** moyenne des mesures sur plusieurs graines */
export function evaluer(banc, reglage, opt = {}) {
  const gr = listeGraines(opt.graines), runs = gr.map((g) => simuler(banc, reglage, { mois: opt.mois, graine: g }))
  const f = (k) => moyenne(runs.map((r) => r[k]))
  return {
    graines: gr, runs, J: f('J'), profit: f('profit'), marge: f('marge'), service: f('service'), serviceMin: f('serviceMin'), robustesse: f('robustesse'),
    stockMoyen: f('stockMoyen'), tresoMin: Math.min(...runs.map((r) => r.tresoMin)), tresoMinMoyenne: f('tresoMin'), penalites: f('penalites'),
    faillites: runs.filter((r) => r.faillite).length,
  }
}

/* ------------------------------------------------------------------ score relatif */

/** (x − x0) / (x* − x0) en % ; si le repère ne se distingue pas du point zéro, 100 si on fait au moins aussi bien, sinon 0 */
function relatif(x, x0, xs, plusEstMieux) {
  const sg = plusEstMieux ? 1 : -1, den = sg * (xs - x0), num = sg * (x - x0)
  if (Math.abs(den) < 1e-9) return num >= -1e-9 ? 100 : 0
  return (100 * num) / den
}
/**
 * Score d'un axe. Mode « relatif » (0 = ne rien toucher, 100 = référence) quand la référence fait mieux que « ne rien toucher »
 * d'au moins `min` sur cet axe. Sinon (cas du service : « ne rien toucher » surproduit et livre tout, la référence arbitre
 * entre service et marge), le zéro n'existe pas : mode « échelle » = 100 si on égale la référence, moins 100 par `echelle` d'écart (plancher 0).
 */
function axe(x, x0, xs, plus, min, echelle) {
  const sg = plus ? 1 : -1
  if (sg * (xs - x0) > min) return { score: relatif(x, x0, xs, plus), mode: 'relatif' }
  return { score: Math.max(0, Math.min(100, 100 - (100 * Math.max(0, sg * (xs - x))) / echelle)), mode: 'echelle' }
}

/**
 * Note un réglage : score global (0 = « ne rien toucher », 100 = meilleure solution connue) et trois axes séparés.
 *  opt.ref : réglage de référence (ou objet de chargerReference) ; opt.graines : nombre ou liste ; opt.mois.
 *  Le global est relatif au critère J ; les trois axes sont séparés : marge (profit avant pénalités de service), taux de service moyen,
 *  robustesse (écart-type du service mensuel, moins il est grand, mieux c'est). Le global n'est pas plafonné : plus de 100 est possible
 *  (un joueur qui s'adapte peut battre une politique fixe), et moins de 0 aussi (pire que ne rien toucher).
 */
export function noter(banc, reglage, opt = {}) {
  const ref = opt.ref && opt.ref.reglage ? opt.ref.reglage : opt.ref
  if (!ref) throw new Error('noter : opt.ref (réglage de référence) manquant, voir chargerReference() ou optimiseur.mjs')
  const gr = listeGraines(opt.graines), z = reglageBase(banc)
  const A = evaluer(banc, reglage, { graines: gr, mois: opt.mois }), Z = evaluer(banc, z, { graines: gr, mois: opt.mois }), R = evaluer(banc, ref, { graines: gr, mois: opt.mois })
  const ax = {
    marge: axe(A.profit, Z.profit, R.profit, true, 1e-3 * Math.abs(R.profit) + 1, 0.1 * Math.abs(R.profit) + 1),
    service: axe(A.service, Z.service, R.service, true, 0.01, 0.05),
    robustesse: axe(A.robustesse, Z.robustesse, R.robustesse, false, 0.005, 0.05),
  }
  const parGraine = gr.map((g, i) => ({ graine: g, score: relatif(A.runs[i].J, Z.runs[i].J, R.runs[i].J, true) }))
  const global = relatif(A.J, Z.J, R.J, true)
  return {
    global,
    affiche: Math.max(0, Math.min(100, global)), // pour un affichage borné
    axes: { marge: ax.marge.score, service: ax.service.score, robustesse: ax.robustesse.score },
    modeAxes: { marge: ax.marge.mode, service: ax.service.mode, robustesse: ax.robustesse.mode },
    parGraine,
    ecartGraines: ecartType(parGraine.map((x) => x.score)),
    mesures: { joueur: resume(A), rien: resume(Z), reference: resume(R) },
    hypotheses: { ...HYP, graines: gr.length, mois: opt.mois || HYP.mois },
    degenere: Math.abs(R.J - Z.J) < 1e-6,
  }
}
const resume = (E) => ({ J: E.J, marge: E.marge, service: E.service, serviceMin: E.serviceMin, robustesse: E.robustesse, stockMoyen: E.stockMoyen, tresoMin: E.tresoMin, penalites: E.penalites, faillites: E.faillites })

/* ------------------------------------------------------------------ références précalculées */

export const cheminReference = (id) => path.join(ICI, 'scenarios', id + '.ref.json')

/** lit scenarios/<preset>.ref.json ; renvoie { reglage, ... } ou null si absent */
export function chargerReference(banc, strict = true) {
  const f = cheminReference(banc.preset)
  if (!fs.existsSync(f)) { if (strict) throw new Error('référence absente : ' + f + ' (lancer node optimiseur.mjs ' + banc.preset + ')'); return null }
  return JSON.parse(fs.readFileSync(f, 'utf8'))
}
