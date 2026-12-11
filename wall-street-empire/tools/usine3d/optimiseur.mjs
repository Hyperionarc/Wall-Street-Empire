// optimiseur.mjs : recherche hors ligne de la « meilleure solution connue » d'un scénario (jamais « l'optimum mathématique »).
//
//   node optimiseur.mjs [preset ...] [--budget=40] [--sans-robot=12] [--graines=20] [--ecrire=0|1]
//
// Espace de recherche : une CONFIGURATION fixe (emplacements par poste, robotisation des postes manuels, équipes au mois 0)
// et une POLITIQUE (équipes adaptatives, production pilotée, stock cible, bradage, ajout/retrait de machine, voir score.mjs).
// Algorithme : descente par coordonnée (voisinages d'un poste = ±1, ±2, ±4 machines, robotisation avec re-dimensionnement ; une
// politique = un paramètre à la fois), avec redémarrages aléatoires (graine fixe : résultat reproductible), élimination
// progressive : peu de graines pendant la recherche, plus de graines pour départager les finalistes.
// Le critère est le même J que le score (score.mjs), moyenné sur des graines d'ENTRAÎNEMENT distinctes des graines de notation
// (1 à 8) : la référence n'est pas ajustée sur les mondes où l'on note les joueurs.
// Sortie : scenarios/<preset>.ref.json (réglage de référence, repères « rien » et « standard », variante sans robot, alertes).
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { creerBanc, simuler, evaluer, noter, reglageBase, reglageStandard, POLITIQUE0, HYP, cheminReference, ICI } from './score.mjs'

const clone = (o) => JSON.parse(JSON.stringify(o))
function mulberry32(a) { return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 } }

/** valeurs essayées pour chaque paramètre de politique */
export const ESPACE_POLITIQUE = {
  adaptEquipes: [false, true], eMin: [1, 2], eMax: [2, 3], tol: [0, 0.05, 0.1, 0.2], inertie: [0, 0.1, 0.25, 0.5],
  pilote: [false, true], cover: [0, 1, 2, 3, 4, 6, 9, 13, 18, 25], marge: [0, 0.02, 0.05, 0.1],
  brade: [0, 20, 40, 70], remiseMax: [0.1, 0.2, 0.3], ajout: [false, true], retrait: [false, true], patience: [1, 2, 3],
}

/**
 * Recherche. opt = { budgetMs, graines (entraînement : nombre), rapides (nombre), contraintes:{ robots:true, pilote:true, eMax:3 }, graine (de la recherche) }.
 * Renvoie { reglage, J, evaluations, ... }.
 */
export function optimiser(banc, opt = {}) {
  const t0 = performance.now(), budget = opt.budgetMs || 40000
  const rng = mulberry32(opt.graine || 12345)
  const C = Object.assign({ robots: true, pilote: true, eMax: 3 }, opt.contraintes || {})
  const nTrain = opt.graines || 20, nFast = opt.rapides || 5
  const train = Array.from({ length: nTrain }, (_, i) => 1001 + i), fast = train.slice(0, nFast)
  const { plan, G } = banc, ids = plan.stations.map((d) => d.id)
  const manuel = ids.filter((id) => G.isManual(plan.byId[id]))
  const ctK = G.ROBOT.ctK
  const unites = (id, n) => Math.max(1, Math.round(n / banc.pas(id)))
  const borne = (id) => { const u = banc.base.servers[id] / banc.pas(id); return { min: 1, max: Math.max(2, Math.ceil(u * 2.2)) } }
  let nEval = 0
  const J = (r, seeds) => {
    nEval++
    let t = 0
    for (const g of seeds) t += simuler(banc, r, { graine: g }).J
    return t / seeds.length
  }
  const out = () => performance.now() - t0 > 0.7 * budget // 70 % du temps à la recherche, 30 % à départager les finalistes
  const valide = (r) => {
    const p = r.politique
    if (!C.pilote && p.pilote) return false
    if (!C.robots && Object.values(r.config.robot).some(Boolean)) return false
    if (p.eMin > p.eMax || p.eMax > C.eMax || r.config.shifts > C.eMax) return false
    return true
  }

  const lent = () => banc.stats.appels > 3 && banc.stats.ms / banc.stats.appels > 400 // preset à oracle lent : voisinage réduit
  /* voisins d'un poste : (nombre de machines, robot) */
  function voisinsPoste(r, id) {
    const pm = banc.pas(id), B = borne(id), cur = r.config.servers[id], rob = !!r.config.robot[id], u = cur / pm, res = []
    const add = (nu, robot) => {
      nu = Math.max(B.min, Math.min(B.max, Math.round(nu)))
      if (nu === Math.round(u) && robot === rob) return
      if (robot && !manuel.includes(id)) return
      const x = clone(r); x.config.servers[id] = nu * pm
      if (robot) x.config.robot[id] = true; else delete x.config.robot[id]
      if (!res.some((y) => y.config.servers[id] === x.config.servers[id] && !!y.config.robot[id] === robot)) res.push(x)
    }
    for (const dlt of lent() ? [-2, -1, 1, 2] : [-4, -2, -1, 1, 2, 4]) add(u + dlt, rob)
    if (manuel.includes(id) && C.robots) {
      if (!rob) for (const dlt of [-2, -1, 0, 1, 2]) add(Math.ceil(u * ctK) + dlt, true)
      else for (const dlt of [-2, -1, 0, 1, 2]) add(Math.ceil(u / ctK) + dlt, false)
    }
    return res
  }
  function voisinsEquipes(r) {
    const res = []
    for (const n of [1, 2, 3]) if (n !== r.config.shifts && n <= C.eMax) { const x = clone(r); x.config.shifts = n; res.push(x) }
    return res
  }
  function voisinsPolitique(r, k) {
    const res = []
    for (const v of ESPACE_POLITIQUE[k]) if (v !== r.politique[k]) { const x = clone(r); x.politique[k] = v; if (valide(x)) res.push(x) }
    return res
  }
  const coordonnees = [
    ...ids.map((id) => ({ nom: 'poste ' + id, voisins: (r) => voisinsPoste(r, id), cout: true })),
    { nom: 'équipes', voisins: voisinsEquipes, cout: false },
    ...Object.keys(ESPACE_POLITIQUE).map((k) => ({ nom: 'politique ' + k, voisins: (r) => voisinsPolitique(r, k), cout: false })),
  ]
  const melange = (a) => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [b[i], b[j]] = [b[j], b[i]] } return b }

  /** descente par coordonnée jusqu'à ce qu'aucun voisin n'améliore (ou fin du budget) */
  function descente(r0, seeds, nomsTous) {
    let r = r0, j = J(r, seeds), tour = 0
    for (;;) {
      let mieux = false
      tour++
      for (const c of melange(coordonnees)) {
        if (out()) return { r, j }
        let bestV = null, bestJ = j + Math.abs(j) * 1e-9 + 1e-6
        for (const v of c.voisins(r)) {
          if (!valide(v)) continue
          const jv = J(v, seeds)
          if (jv > bestJ) { bestJ = jv; bestV = v }
        }
        if (bestV) { r = bestV; j = bestJ; mieux = true }
      }
      if (!mieux || tour > 12) return { r, j }
    }
  }

  /* points de départ */
  const std = reglageStandard(banc)
  const departs = []
  const mk = (r) => { r.nom = 'recherche'; return r }
  departs.push(mk(clone(std)))
  { const r = mk(clone(std)); r.politique.adaptEquipes = true; r.politique.cover = 6; r.config.servers = clone(banc.base.servers); departs.push(r) }
  { const r = mk(clone(reglageBase(banc))); r.politique.pilote = C.pilote; r.politique.cover = 3; departs.push(r) }
  if (!C.pilote) for (const r of departs) r.politique.pilote = false
  if (!C.robots) for (const r of departs) r.config.robot = {}
  function aleatoire(r0) {
    const r = clone(r0)
    for (const id of ids) if (rng() < 0.5) { const u = r.config.servers[id] / banc.pas(id); const B = borne(id); r.config.servers[id] = Math.max(B.min, Math.min(B.max, Math.round(u * (0.7 + rng() * 0.9)))) * banc.pas(id) }
    if (C.robots) for (const id of manuel) if (rng() < 0.35) { r.config.robot[id] = true; r.config.servers[id] = unites(id, r.config.servers[id] * ctK * (0.9 + 0.5 * rng())) * banc.pas(id) }
    r.config.shifts = 1 + Math.floor(rng() * C.eMax)
    for (const k of Object.keys(ESPACE_POLITIQUE)) if (rng() < 0.4) r.politique[k] = ESPACE_POLITIQUE[k][Math.floor(rng() * ESPACE_POLITIQUE[k].length)]
    if (r.politique.eMin > r.politique.eMax) r.politique.eMin = r.politique.eMax
    if (!C.pilote) r.politique.pilote = false
    if (r.politique.eMax > C.eMax) r.politique.eMax = C.eMax
    return r
  }

  const finalistes = []
  const trajectoire = []
  let restarts = 0
  while (!out()) {
    const depart = restarts < departs.length ? departs[restarts] : aleatoire(restarts % 2 ? departs[0] : (finalistes[0] ? finalistes[0].r : departs[0]))
    restarts++
    if (!valide(depart)) continue
    const { r, j } = descente(depart, fast)
    finalistes.push({ r, j })
    finalistes.sort((a, b) => b.j - a.j)
    trajectoire.push({ redemarrage: restarts, J: Math.round(j), s: Math.round((performance.now() - t0) / 100) / 10 })
  }
  // élimination progressive : les 3 meilleurs sont raffinés puis départagés sur toutes les graines d'entraînement
  const top = finalistes.slice(0, 3)
  const dl = t0 + budget
  const finalFin = []
  for (const f of top) {
    // descente finale sur l'ensemble d'entraînement, dans le temps restant
    let r = f.r, j = J(r, train), tour = 0
    for (;;) {
      let mieux = false; tour++
      for (const c of coordonnees) {
        if (performance.now() > dl) break
        let bestV = null, bestJ = j + Math.abs(j) * 1e-9 + 1e-6
        for (const v of c.voisins(r)) if (valide(v)) { const jv = J(v, train); if (jv > bestJ) { bestJ = jv; bestV = v } }
        if (bestV) { r = bestV; j = bestJ; mieux = true }
      }
      if (!mieux || tour > 6 || performance.now() > dl) break
    }
    finalFin.push({ r, j })
  }
  finalFin.sort((a, b) => b.j - a.j)
  // jamais moins bien que le réglage standard (sur le critère d'entraînement)
  const jStd = J(std, train)
  let best = finalFin[0]
  if (!best || best.j < jStd) best = { r: std, j: jStd }
  const reglage = clone(best.r); reglage.nom = 'meilleure solution connue'
  return {
    reglage, J: best.j, JStandard: jStd, graines: train, evaluations: nEval, redemarrages: restarts,
    appelsOracle: banc.stats.appels, msOracle: Math.round(banc.stats.ms), msTotal: Math.round(performance.now() - t0),
    trajectoire, finalistes: finalFin.map((f) => Math.round(f.j)),
  }
}

/* ------------------------------------------------------------------ alertes d'équilibrage */

/**
 * Cherche les « coins de l'espace » : leviers de la solution au bord de leur plage, ou « tout robotisé » / « tout au maximum ».
 * Un optimum qui colle aux bornes indique un coefficient mal réglé (ARCHITECTURE.md, piège 2).
 */
export function alertes(banc, reglage, ref) {
  const { plan, G } = banc, al = []
  const manuel = plan.stations.filter((d) => G.isManual(d)).map((d) => d.id)
  const rob = manuel.filter((id) => reglage.config.robot[id])
  if (manuel.length && rob.length === manuel.length) al.push({ code: 'tout-robot', niveau: manuel.length >= 2 ? 'haute' : 'moyenne', texte: 'Tous les postes manuels (' + rob.join(', ') + ') sont robotisés dans la meilleure solution : coin de l\'espace. Vérifier ROBOT (COEF.robot : capex, ctK, rodage, maintenance qualifiée) dans gestion.js.' })
  else if (rob.length) al.push({ code: 'robot-partiel', niveau: 'info', texte: 'Postes robotisés dans la meilleure solution : ' + rob.join(', ') + '.' })
  const hauts = [], bas = []
  for (const d of plan.stations) {
    const u = reglage.config.servers[d.id] / banc.pas(d.id), b = banc.base.servers[d.id] / banc.pas(d.id), max = Math.max(2, Math.ceil(b * 2.2))
    if (u >= max) hauts.push(d.id)
    if (u <= 1 && b > 1.5) bas.push(d.id)
  }
  if (hauts.length) al.push({ code: 'machines-au-plafond', niveau: 'haute', texte: 'Machines au plafond de recherche (2,2 x la base) sur : ' + hauts.join(', ') + '.' })
  if (bas.length) al.push({ code: 'machines-au-plancher', niveau: 'moyenne', texte: 'Une seule machine sur : ' + bas.join(', ') + ' (la base en a plus).' })
  const p = reglage.politique
  if (reglage.config.shifts === 3 && (!p.adaptEquipes || p.eMin === 3)) al.push({ code: '3x8-permanent', niveau: 'haute', texte: '3x8 en permanence : coin de l\'espace (coût de la main-d\'œuvre trop faible ou capacité trop chère ?).' })
  if (reglage.config.shifts === 1 && (!p.adaptEquipes || p.eMax === 1)) al.push({ code: '1x8-permanent', niveau: 'moyenne', texte: '1x8 en permanence.' })
  const top = ESPACE_POLITIQUE
  if (p.cover >= top.cover[top.cover.length - 1]) al.push({ code: 'stock-maximal', niveau: 'haute', texte: 'Stock cible au maximum de la plage (' + p.cover + ' jours) : stock de sécurité massif gagnant, coût de possession trop faible ?' })
  const E = banc.E, remiseRentable = 1 - E.material / E.price
  if (p.brade > 0) al.push({ code: 'brade-actif', niveau: remiseRentable > 0.4 ? 'haute' : 'moyenne', texte: 'Bradage actif dans la meilleure solution (seuil ' + p.brade + ' jours, remise jusqu\'à ' + Math.round(p.remiseMax * 100) + ' %).' })
  // coût de l'érosion du prix (carnet.js : bradeErosion, bradeRecup) : chaque pièce bradée fait perdre ≈ prix x érosion / récupération sur les ventes des mois suivants
  const KP = banc.K.PARAMS, coutErosion = E.price * (KP.bradeErosion || 0) / Math.max(0.05, KP.bradeRecup || 1)
  const gainBrade = E.price * (1 - KP.liquidateAt) - E.material
  if (gainBrade - coutErosion > 0) al.push({ code: 'brade-rentable', niveau: 'haute', texte: 'Une remise de ' + Math.round(banc.K.PARAMS.liquidateAt * 100) + ' % (liquidation totale) laisse un prix de ' + (E.price * (1 - KP.liquidateAt)).toFixed(2) + ' € > coût matière ' + E.material + ' € + érosion du prix ' + coutErosion.toFixed(2) + ' € : produire pour brader reste rentable. À corriger : érosion (carnet.js), prix / matière.' })
  else al.push({ code: 'brade-seuil', niveau: 'info', texte: 'Bradage : gain brut ' + (gainBrade).toFixed(2) + ' € par pièce à la liquidation totale, érosion du prix ' + coutErosion.toFixed(2) + ' € par pièce bradée : produire pour brader perd de l\'argent.' })
  return al
}

/* ------------------------------------------------------------------ programme principal */

function arg(nom, def) { const a = process.argv.find((x) => x.startsWith('--' + nom + '=')); return a ? Number(a.split('=')[1]) : def }

export function produireReference(preset, o = {}) {
  const banc = creerBanc(preset)
  const budget = (o.budget != null ? o.budget : 40) * 1000, budgetSR = (o.sansRobot != null ? o.sansRobot : 12) * 1000
  const t0 = performance.now()
  const R = optimiser(banc, { budgetMs: budget, graines: o.graines || 20 })
  const SR = budgetSR > 0 && Object.values(R.reglage.config.robot).some(Boolean)
    ? optimiser(banc, { budgetMs: budgetSR, graines: o.graines || 20, contraintes: { robots: false }, graine: 777 })
    : null
  const gr = Array.from({ length: HYP.graines }, (_, i) => i + 1)
  const rien = reglageBase(banc), std = reglageStandard(banc)
  const ref = R.reglage
  const mes = (r) => { const e = evaluer(banc, r, { graines: gr }); return { J: Math.round(e.J), marge: Math.round(e.marge), service: +e.service.toFixed(4), serviceMin: +e.serviceMin.toFixed(3), robustesse: +e.robustesse.toFixed(4), stockMoyen: Math.round(e.stockMoyen), tresoMin: Math.round(e.tresoMin), penalites: Math.round(e.penalites), faillites: e.faillites } }
  const sc = (r) => { const n = noter(banc, r, { ref, graines: gr }); return { global: +n.global.toFixed(1), axes: Object.fromEntries(Object.entries(n.axes).map(([k, v]) => [k, +v.toFixed(1)])), ecartGraines: +n.ecartGraines.toFixed(1) } }
  const scVs = (r, rf) => +noter(banc, r, { ref: rf, graines: gr }).global.toFixed(1)
  const horsEch = Array.from({ length: 20 }, (_, i) => 2001 + i)
  const out = {
    version: 1, preset, genere: new Date().toISOString().slice(0, 10),
    avertissement: 'Meilleure solution connue par recherche (descente par coordonnée + redémarrages), pas un optimum mathématique. Coefficients du jeu = hypothèses.',
    hypotheses: HYP,
    graines: { entrainement: R.graines, notation: gr, horsEchantillon: horsEch },
    reglage: ref,
    reperes: {
      rien: { reglage: rien, mesures: mes(rien) },
      standard: { reglage: std, mesures: mes(std), score: sc(std), scoreFaceSansRobot: SR ? scVs(std, SR.reglage) : null },
      reference: { mesures: mes(ref), score: sc(ref) },
    },
    horsEchantillon: (() => { // robustesse du classement sur 20 autres mondes
      const e = (r) => evaluer(banc, r, { graines: horsEch }).J
      const jr = e(rien), js = e(std), jf = e(ref)
      return { J: { rien: Math.round(jr), standard: Math.round(js), reference: Math.round(jf) }, scoreStandard: +((100 * (js - jr)) / (jf - jr)).toFixed(1) }
    })(),
    sansRobot: SR ? { reglage: SR.reglage, mesures: mes(SR.reglage), score: sc(SR.reglage) } : null,
    alertes: alertes(banc, ref, R),
    recherche: { evaluations: R.evaluations, redemarrages: R.redemarrages, appelsOracle: R.appelsOracle, msOracle: R.msOracle, ms: Math.round(performance.now() - t0), trajectoire: R.trajectoire, JEntrainement: Math.round(R.J), JStandardEntrainement: Math.round(R.JStandard), finalistes: R.finalistes },
  }
  return { banc, out }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const presets = process.argv.slice(2).filter((x) => !x.startsWith('--'))
  if (!presets.length) presets.push('textile')
  for (const p of presets) {
    if (!fs.existsSync(path.join(ICI, 'presets', p + '.js'))) { console.log('preset absent : ' + p); continue }
    const t = Date.now()
    let res
    try { res = produireReference(p, { budget: arg('budget', 40), sansRobot: arg('sans-robot', 12), graines: arg('graines', 20) }) } catch (e) { console.log('ÉCHEC ' + p + ' : ' + e.message); continue }
    const o = res.out
    if (arg('ecrire', 1)) { fs.mkdirSync(path.dirname(cheminReference(p)), { recursive: true }); fs.writeFileSync(cheminReference(p), JSON.stringify(o, null, 1) + '\n') }
    console.log(`== ${p} (${((Date.now() - t) / 1000).toFixed(1)} s, ${o.recherche.evaluations} évaluations, ${o.recherche.appelsOracle} appels d'oracle)`)
    console.log('  rien      ', JSON.stringify(o.reperes.rien.mesures))
    console.log('  standard  ', JSON.stringify(o.reperes.standard.mesures), JSON.stringify(o.reperes.standard.score))
    console.log('  référence ', JSON.stringify(o.reperes.reference.mesures))
    console.log('  hors échantillon', JSON.stringify(o.horsEchantillon))
    console.log('  config    ', JSON.stringify(o.reglage.config), '\n  politique ', JSON.stringify(o.reglage.politique))
    if (o.sansRobot) console.log('  sans robot', JSON.stringify(o.sansRobot.mesures), JSON.stringify(o.sansRobot.score), JSON.stringify(o.sansRobot.reglage.config))
    for (const a of o.alertes) console.log('  ALERTE [' + a.niveau + '] ' + a.texte)
  }
}
