// node tools/usine3d/bench_plasturgie.mjs [preset] : chronomètre FS.forecast (4 jours) et vérifie que appro/bureau acceptent les champs déclaratifs du préréglage
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const ctx = { console }; ctx.globalThis = ctx; vm.createContext(ctx)
for (const f of ['des.js', 'gestion.js', 'carnet.js', 'appro.js', 'bureau.js']) vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime', f), 'utf8'), ctx)
const FS = ctx.FactorySkill; let spec; FS.define = (s) => { spec = s }
vm.runInContext(fs.readFileSync(path.join(here, 'presets', process.argv[2] || 'plasturgie') + '.js', 'utf8'), ctx)
const plan = FS.plan(spec)
console.log('capacité nominale (pièces/jour) :', Math.round(plan.perDay), '| jeton =', plan.perToken, 'pièces | stations :', plan.stations.map((s) => s.id + '×' + s.servers).join(' '))
let ok = true; const check = (c, m) => { console.log(c ? 'OK  ' : 'ÉCHEC', m); if (!c) ok = false }
// 1. temps et résultats de FS.forecast({days:4, warm:0.4})
const ms = [], res = []
for (let i = 0; i < 3; i++) { const t0 = performance.now(); res.push(FS.forecast(plan, {}, { days: 4, warm: 0.4 })); ms.push(performance.now() - t0) }
const r = res[0], ut = (id) => r.st[id].busy
console.log('forecast 4 j, 3 essais (ms) :', ms.map((x) => x.toFixed(0)).join(' / '))
console.log('sortie/jour', Math.round(r.perDay), '| goulot', r.bottleneck, '| rebut/jour', Math.round(r.scrapPerDay))
console.log('utilisation (busy) :', plan.stations.map((s) => s.id + ' ' + (100 * ut(s.id)).toFixed(0) + ' %').join(' | '))
console.log('actif (busy+panne) :', plan.stations.map((s) => s.id + ' ' + (100 * r.st[s.id].active).toFixed(0) + ' %').join(' | '))
check(Math.max(...ms) < 150, 'forecast < 150 ms sur les 3 essais (max ' + Math.max(...ms).toFixed(0) + ' ms)')
// 2. champs déclaratifs appro et bureau
if (spec.appro && spec.bureau) {
  const A = FS.Appro, B = FS.Bureau
  const a = A.creer(spec.appro, { seed: 5 }), b = B.creer(spec.bureau, { seed: 5 })
  check(Object.keys(a.arts).join() === 'naphta,resine', 'Appro.creer : articles ' + Object.keys(a.arts).join(','))
  const eq = B.effectif(b); check(eq.ingenieur === 1 && eq.dessinateur === 1, 'Bureau.creer : équipe ' + JSON.stringify(eq))
  // moules : Bureau.creer ne les instancie pas (signalé) ; on les crée par concevoir() puis on les force « en stock », comme le fera l'interface
  const ids = (spec.bureau.moules || []).map((m) => { const c = B.concevoir(b, m); if (!c.ok) throw new Error(c.raison); c.moule.etat = 'stock'; b.projets.length = 0; return c.moule.id })
  check(B.references(b) === ids.length, 'Bureau : ' + B.references(b) + ' références en stock')
  const kg = spec.appro.recettes.piece.in.resine, jour = Math.round(plan.perDay)
  let ruptures = 0, depA = 0, depB = 0, conso = 0
  const idm = ids[0]; B.monter(b, idm)
  for (let j = 0; j < 22; j++) {
    const ra = A.jour(a, { prod: { piece: jour * 0.85 } }); ruptures += ra.ruptures.length; depA += ra.depenses; conso += (ra.conso.resine || { qte: 0 }).qte
    const rb = B.jour(b, { pieces: { [idm]: jour * 0.85 } }); depB += rb.depenses
  }
  console.log('1 mois simulé : résine consommée', Math.round(conso), 'kg (', (conso / (jour * 0.85 * 22)).toFixed(3), 'kg/pièce) | ruptures', ruptures, '| achats+possession', Math.round(depA), '€ | bureau', Math.round(depB), '€')
  check(ruptures === 0, 'un mois à 85 % de la capacité sans rupture de matière')
  check(Math.abs(kg - 0.12 * 1.08 / 0.97) < 0.002, 'résine par pièce ' + kg + ' kg ≈ 120 g × 1,08 / 0,97')
}
process.exit(ok ? 0 : 1)
