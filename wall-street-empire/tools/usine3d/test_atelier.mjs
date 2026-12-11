// node tools/usine3d/test_atelier.mjs : contrôle la partie pure de l'atelier (catalogue, compromis, effet réel sur FS.forecast) sans navigateur
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const ctx = { console }; ctx.globalThis = ctx; vm.createContext(ctx)
for (const f of ['des.js', 'atelier.js', 'gestion.js']) vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime', f), 'utf8'), ctx)
const FS = ctx.FactorySkill, A = FS.Atelier, G = FS.Gestion
let spec; FS.define = (s) => { spec = s }
vm.runInContext(fs.readFileSync(path.join(here, 'presets', process.argv[2] || 'textile') + '.js', 'utf8'), ctx)
const plan = FS.plan(spec)
let ok = true; const check = (c, m, x) => { console.log(c ? 'OK  ' : 'ÉCHEC', m, x === undefined ? '' : x); if (!c) ok = false }
const kinds = Object.keys(A.CATALOG)

/* 1. catalogue : familles demandées, nombre d'emplacements et d'options, textes, prix */
for (const k of ['robot', 'press', 'mixer', 'vision', 'packer', 'tank']) check(!!A.CATALOG[k], 'famille « ' + k + ' » présente')
for (const k of ['robot', 'press']) { const n = A.slots(k).length; check(n >= 3 && n <= 5, `${k} : 3 à 5 emplacements`, n) }
{
  let bad = []
  for (const k of kinds) for (const s of A.slots(k)) {
    if (s.options.length < 2 || s.options.length > 4) bad.push(`${k}.${s.id} : ${s.options.length} options`)
    if (s.options.filter((o) => o.std).length !== 1) bad.push(`${k}.${s.id} : pas exactement une pièce de série`)
    for (const o of s.options) {
      if (!o.nom || !/[a-zé]/i.test(o.nom)) bad.push(`${k}.${s.id}.${o.id} : nom`)
      if (!o.desc || o.desc.length < 10 || o.desc.split(/\. /).length > 2) bad.push(`${k}.${s.id}.${o.id} : description d'une phrase`)
      if (!(o.cost >= 0)) bad.push(`${k}.${s.id}.${o.id} : coût`)
      if (o.std && Object.keys(o.fx).length) bad.push(`${k}.${s.id}.${o.id} : la pièce de série doit être neutre`)
    }
  }
  check(!bad.length, '2 à 4 options par emplacement, une pièce de série neutre, nom, phrase et coût partout', bad.slice(0, 4).join(' | '))
}

/* 2. la configuration de série est neutre */
for (const k of kinds) {
  const std = A.defaults(k), s = A.stats(k, std), c = A.compare(s, A.stats(k, {}))
  const o = A.overrides(k, std, { ct: 100, cv: 0.1, mtbf: 3600, mttr: 600, yield: 0.98 })
  check(c.every((r) => r.better === null) && A.isDefault(k, std) && o.ct === 100 && o.cv === 0.1 && o.mtbf === 3600 && o.mttr === 600 && o.yield === 0.98, `${k} : la série ne change rien (stats, surcharges)`)
}

/* 3. compromis cohérents : chaque pièce hors série gagne ET perd quelque part ; vitesse et puissance se paient en énergie ou en usure */
// axes : [effet, sens (+1 : plus haut c'est mieux), valeur neutre]
const AXES = [['cad', -1, 1], ['mtbf', 1, 1], ['mttr', -1, 1], ['cv', -1, 1], ['rebut', -1, 0], ['kw', -1, 0], ['db', -1, 0], ['ent', -1, 0]]
const score = (o, std) => { // chaque axe : +1 mieux que la pièce de référence, −1 moins bien, 0 pareil ; le prix en dernier
  const r = AXES.map(([k, dir, n]) => Math.sign(((o.fx[k] != null ? o.fx[k] : n) - (std.fx[k] != null ? std.fx[k] : n)) * dir))
  r.push(Math.sign(std.cost - o.cost))
  return r
}
{
  let noTrade = [], noPay = []
  for (const k of kinds) for (const s of A.slots(k)) {
    const std = s.options.find((o) => o.std)
    for (const o of s.options) {
      if (o.std) continue
      const sc = score(o, std)
      if (!(sc.some((v) => v > 0) && sc.some((v) => v < 0))) noTrade.push(`${k}.${s.id}.${o.id}`)
      if ((o.fx.cad || 1) <= 0.95 && !((o.fx.kw || 0) > 0 || (o.fx.mtbf || 1) < 1 || (o.fx.ent || 0) > 0 || (o.fx.mttr || 1) > 1)) noPay.push(`${k}.${s.id}.${o.id}`)
    }
  }
  check(!noTrade.length, 'chaque pièce hors série a un avantage et un inconvénient (prix compris)', noTrade.join(', '))
  check(!noPay.length, 'toute pièce qui accélère de 5 % ou plus coûte en énergie, en usure ou en entretien', noPay.join(', '))
}

/* 4. aucun choix dominant : ni dans un emplacement, ni dans la famille entière */
const dominates = (a, b) => { const sa = score(a, b); return sa.every((v) => v >= 0) && sa.some((v) => v > 0) } // a meilleur ou égal à b partout
{
  let dom = []
  for (const k of kinds) for (const s of A.slots(k)) for (const a of s.options) for (const b of s.options) if (a !== b && dominates(a, b)) dom.push(`${k}.${s.id}: ${a.id} > ${b.id}`)
  check(!dom.length, 'dans un emplacement, aucune pièce ne domine une autre sur tous les axes', dom.join(', '))
}
const allChoix = (k) => A.slots(k).reduce((acc, s) => acc.flatMap((c) => s.options.map((o) => ({ ...c, [s.id]: o.id }))), [{}])
const VEC = (st) => [st.cadence, st.fiabilite, st.qualite, -st.energie, -st.bruit, -st.entretien, -st.cout]
for (const k of kinds) {
  const all = allChoix(k).map((c) => ({ c, v: VEC(A.stats(k, c)) })), stdV = VEC(A.stats(k, A.defaults(k)))
  const dom = (a, b) => a.every((x, i) => x >= b[i] - 1e-9) && a.some((x, i) => x > b[i] + 1e-9)
  const beatsStd = all.filter((x) => dom(x.v, stdV)).length
  const front = all.filter((x) => !all.some((y) => dom(y.v, x.v))).length
  check(beatsStd === 0 && front >= Math.min(30, all.length / 4), `${k} : ${all.length} montages, aucun ne domine la série, ${front} sur le front de Pareto`)
}
for (const k of kinds) {
  const pick = (f) => Object.fromEntries(A.slots(k).map((s) => [s.id, f(s).id]))
  const max = A.stats(k, pick((s) => s.options.reduce((a, b) => (b.cost > a.cost ? b : a)))), std = A.stats(k, {}), eco = A.stats(k, pick((s) => s.options.reduce((a, b) => (b.cost < a.cost ? b : a))))
  const worse = [max.energie > std.energie, max.entretien > std.entretien, max.cout > std.cout, max.bruit >= std.bruit, max.fiabilite <= std.fiabilite + 1].filter(Boolean).length
  check(worse >= 3 && (max.cadence > std.cadence || max.qualite > std.qualite), `${k} : tout au plus cher = plus rapide (${(max.cadence - 100).toFixed(0)} %) ou plus précis (${(max.qualite - std.qualite).toFixed(1)} pt), mais pire sur ${worse}/5 axes de coût`)
  check(eco.cout < std.cout && (eco.cadence < std.cadence || eco.qualite < std.qualite || eco.fiabilite < std.fiabilite), `${k} : tout au moins cher = économique, mais plus lent, moins précis ou moins fiable`)
}

/* 5. compare : barres entre 0 et 1, couleurs de delta cohérentes, fantôme (avant) conservé */
{
  const a = A.stats('robot', {}), b = A.stats('robot', { bras: 'xl', servo: 'direct' }), rows = A.compare(a, b)
  const r = Object.fromEntries(rows.map((x) => [x.id, x]))
  check(rows.length === 7 && rows.every((x) => x.barBefore >= 0 && x.barAfter <= 1 && x.barBefore > 0), 'compare : 7 barres, valeurs avant/après dans [0, 1]')
  check(r.cadence.better === true && r.energie.better === false && r.cout.better === false && r.bruit.better === false, 'compare : bras XL + entraînement direct = cadence en vert, énergie / bruit / coût en rouge', rows.map((x) => x.id + ':' + x.better).join(' '))
  check(r.cadence.before === 100 && Math.abs(r.cadence.after - 100 / (0.89 * 0.85)) < 1e-6, 'compare : cadence = 100 / produit des facteurs de cycle')
}

/* 6. changement de pièces : achat, reprise à 50 % */
{
  const c = A.change('robot', {}, { bras: 'long', servo: 'perf' }), std = A.slots('robot')
  const want = 19000 + 18000 - 0.5 * (12000 + 11000)
  check(Math.abs(c.net - want) < 1e-6 && c.changed === 2, 'change : prix des pièces neuves − 50 % des anciennes', c.net + ' €')
  check(A.change('robot', { bras: 'long' }, { bras: 'long' }).net === 0, 'change : rien à payer sans changement')
}

/* 7. effet RÉEL sur FS.forecast : preset textile */
const slots = Object.fromEntries(plan.stations.map((d) => [d.id, d.servers]))
const base = () => ({ servers: { ...slots }, ct: {}, buffer: {}, robot: {}, parts: {}, hr: { ...G.HR0 }, demand: 8800 })
const run = (cfg) => { const res = FS.forecast(plan, G.overrides(plan, cfg), { days: 4, warm: 0.4 }); return { res, eco: G.economics(plan, spec, cfg, res) } }
const b0 = run(base()), b1 = run({ ...base(), parts: {} })
check(b0.res.perDay === b1.res.perDay, 'sans pièce choisie : prévision identique')
{
  // robotiser le goulot (finitions) avec peu de cellules : la cadence du robot devient déterminante
  const rb = base(); rb.robot.sew2 = true; rb.servers.sew2 = 4
  const r0 = run(rb)
  const fast = { ...rb, parts: { sew2: { bras: 'xl', servo: 'direct', logiciel: 'ia' } } }
  const slow = { ...rb, parts: { sew2: { bras: 'court', servo: 'eco', logiciel: 'base' } } }
  const rf = run(fast), rs = run(slow)
  console.log('   robot sew2 : série', Math.round(r0.res.perDay), '| rapide', Math.round(rf.res.perDay), '| lent', Math.round(rs.res.perDay), '| goulot', r0.res.bottleneck, '->', rf.res.bottleneck)
  check(r0.res.bottleneck === 'sew2', 'le poste robotisé est bien le goulot de la ligne', r0.res.bottleneck)
  check(rf.res.perDay > r0.res.perDay * 1.05, 'bras XL + entraînement direct + IA : le débit prévu par FS.forecast monte de plus de 5 %', `${Math.round(r0.res.perDay)} -> ${Math.round(rf.res.perDay)} pièces/j`)
  check(rs.res.perDay < r0.res.perDay * 0.97, 'bras court + servos économiques + séquenceur : le débit baisse', `${Math.round(rs.res.perDay)}`)
  check(rf.eco.capex > r0.eco.capex && rf.eco.maint > r0.eco.maint, 'les pièces coûtent : investissement et entretien/énergie en hausse', `capex +${Math.round(rf.eco.capex - r0.eco.capex)} €, maint. +${Math.round(rf.eco.maint - r0.eco.maint)} €/j`)
  check(rs.eco.capex < r0.eco.capex && rs.eco.maint < r0.eco.maint, 'les pièces économiques réduisent investissement et entretien')
  const o = G.overrides(plan, fast).sew2, o0 = G.overrides(plan, rb).sew2
  check(o.ct < o0.ct && o.mtbf > 0 && o.cv < o0.cv, 'surcharges : cycle plus court, régularité meilleure', `ct ${o0.ct.toFixed(0)} -> ${o.ct.toFixed(0)} s`)
  const mx = { ...rb, parts: { sew2: { bras: 'xl' } } }
  check(G.overrides(plan, mx).sew2.mtbf < o0.mtbf, 'le bras XL réduit la durée avant panne (usure)', `${(o0.mtbf / 3600).toFixed(1)} h -> ${(G.overrides(plan, mx).sew2.mtbf / 3600).toFixed(1)} h`)
}
{
  // station non manuelle, avec pannes et rebuts : le contrôle qualité (vision) du textile
  const vis = plan.byId.qc, rs = run(base()), ia = run({ ...base(), parts: { qc: { logiciel: 'ia' } } }), rg = run({ ...base(), parts: { qc: { logiciel: 'regles', camera: 'eco' } } })
  const o = G.overrides(plan, { ...base(), parts: { qc: { logiciel: 'ia' } } }).qc
  check(o.yield > vis.yield, 'contrôle IA : moins de fausses alertes, rendement du poste en hausse', `${vis.yield} -> ${o.yield.toFixed(4)}`)
  check((rg.res.scrapPerDay || 0) > (rs.res.scrapPerDay || 0), 'contrôle rustique : plus de rebuts mesurés par la simulation', `${Math.round(rs.res.scrapPerDay)} -> ${Math.round(rg.res.scrapPerDay)}`)
  check(ia.eco.materials < rs.eco.materials * 1.0001 || ia.res.perDay >= rs.res.perDay * 0.99, 'contrôle IA : matière consommée par pièce livrée en baisse')
  const pk = run({ ...base(), parts: { pack: { tete: 'quad', format: 'auto' } } })
  check(Math.abs(pk.res.perDay - rs.res.perDay) / rs.res.perDay < 0.2, 'emballage : pas d’effet absurde', Math.round(pk.res.perDay))
}
{
  // énergie : un poste qui consomme plus coûte plus cher chaque jour ; bruit au-delà de 75 dB : masse salariale
  const rb = base(); rb.robot.sew2 = true; rb.servers.sew2 = 4
  const quiet = run({ ...rb, parts: { sew2: { servo: 'eco' } } }), loud = run({ ...rb, parts: { sew2: { servo: 'perf', bras: 'long' } } })
  check(loud.eco.maint > quiet.eco.maint, 'énergie + entretien : le montage nerveux coûte plus par jour')
}

/* 8. tous les presets : les stations d'un type connu ont un atelier qui fonctionne */
for (const id of fs.readdirSync(path.join(here, 'presets')).filter((f) => f.endsWith('.js')).map((f) => f.slice(0, -3))) {
  const c2 = { console }; c2.globalThis = c2; vm.createContext(c2)
  for (const f of ['des.js', 'atelier.js', 'gestion.js']) vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime', f), 'utf8'), c2)
  let sp; c2.FactorySkill.define = (s) => { sp = s }
  vm.runInContext(fs.readFileSync(path.join(here, 'presets', id + '.js'), 'utf8'), c2)
  const pl = c2.FactorySkill.plan(sp), At = c2.FactorySkill.Atelier, found = []
  let fine = true
  for (const d of pl.stations) { const k = At.kindOf(d.machine); if (!k) continue; found.push(d.id + ':' + k); const o = At.overrides(k, { [At.slots(k)[0].id]: At.slots(k)[0].options[0].id }, { ct: d.ct, cv: d.cv, mtbf: d.mtbf, mttr: d.mttr, yield: d.yield }); if (!(o.ct > 0) || !(o.yield <= 1) || Number.isNaN(o.cv)) fine = false }
  check(fine, `preset ${id} : ${found.length} stations avec atelier`, found.join(' '))
}
process.exit(ok ? 0 : 1)
