// node tools/usine3d/test_gestion.mjs : contrôle la couche de gestion sans navigateur
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const ctx = { console }; ctx.globalThis = ctx; vm.createContext(ctx)
for (const f of ['des.js', 'gestion.js']) vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime', f), 'utf8'), ctx)
const FS = ctx.FactorySkill; let spec; FS.define = (s) => { spec = s }
vm.runInContext(fs.readFileSync(path.join(here, 'presets', process.argv[2] || 'textile') + '.js', 'utf8'), ctx)
const plan = FS.plan(spec), G = FS.Gestion
const run = (cfg) => { const res = FS.forecast(plan, G.overrides(plan, cfg), { days: 4, warm: 0.4 }); return { res, eco: G.economics(plan, spec, cfg, res) } }
const slots = Object.fromEntries(plan.stations.map((d) => [d.id, d.servers]))
// ids propres à chaque préréglage : poste manuel robotisable (hors goulot), goulot, nombre de cellules après robotisation, renfort combiné
const HINTS = {
  textile: { manual: 'sew1', bn: 'sew2', bnPlus: 2, robotN: 4, combo: { sew2: 2, sew1: 1, press: 1 } },
  plasturgie: { manual: 'depose', bn: 'press', bnPlus: 1, robotN: 4, combo: { press: 1, depose: 1, qc: 1 } },
}
const H = HINTS[spec.id] || HINTS.textile, nm = (id) => plan.byId[id].name
const base = () => ({ servers: { ...slots }, ct: {}, buffer: {}, robot: {}, hr: { ...G.HR0 }, demand: Math.round(plan.perDay * 1.35 / 100) * 100 }) // demande « illimitée » : on mesure la capacité
const show = (n, r) => console.log(n.padEnd(34), 'sortie', String(Math.round(r.res.perDay)).padStart(6), '| marge', String(Math.round(r.eco.margin)).padStart(7), '€ | salaires', String(Math.round(r.eco.labor)).padStart(6), '| effectif', r.eco.heads.toFixed(1).padStart(5), '| invest.', (r.eco.capex / 1e6).toFixed(2), 'M€ | goulot', r.res.bottleneck)
let ok = true; const check = (c, m) => { console.log(c ? 'OK  ' : 'ÉCHEC', m); if (!c) ok = false }
console.log('hr neutre ×', G.hrEffects(G.HR0).mult)
check(Math.abs(G.hrEffects(G.HR0).mult - 1) < 1e-9, 'politique RH neutre = multiplicateur 1')
const b = run(base()); show('base', b)
const hi = base(); hi.hr = { wr: 1.25, bonus: 0.05, leave: 5 }; const rh = run(hi); show('salaire +25 %, prime 5 %, congés +5', rh)
const lo = base(); lo.hr = { wr: 0.85, bonus: 0, leave: 0 }; const rl = run(lo); show('salaire −15 %', rl)
const rb = base(); rb.robot[H.manual] = true; const r1 = run(rb); show(`robotiser ${nm(H.manual)} (${slots[H.manual]} postes)`, r1)
const rb2 = base(); rb2.robot[H.manual] = true; rb2.servers[H.manual] = H.robotN; const r2 = run(rb2); show(`robotiser ${nm(H.manual)}, ${H.robotN} cellules`, r2)
const more = base(); more.servers[H.manual] += 1; const rm = run(more); show(`+1 ${nm(H.manual)} (pas le goulot)`, rm)
const fin = base(); fin.servers[H.bn] += H.bnPlus; const rf = run(fin); show(`+${H.bnPlus} ${nm(H.bn)} (le goulot)`, rf)
const bot = base(); for (const id in H.combo) bot.servers[id] += H.combo[id]; const rt = run(bot); show('renfort combiné ' + Object.entries(H.combo).map(([id, n]) => '+' + n + ' ' + id).join(' '), rt)
check(b.res.bottleneck === H.bn, `le goulot de la base est ${nm(H.bn)} (trouvé : ${b.res.bottleneck})`)
check(rm.eco.margin < b.eco.margin, 'ajouter une machine hors goulot fait baisser la marge')
check(rf.res.perDay > b.res.perDay && rf.eco.margin > b.eco.margin, 'renforcer le goulot augmente sortie et marge')
check(b.eco.margin > 0, 'la ligne de base est rentable')
check(b.eco.out < plan.perDay * 1.25, 'au pic de fin d’année (×1,25) la base ne suffit pas : il faudra s’adapter')
check(r2.eco.labor < b.eco.labor, 'robotiser réduit les salaires')
check(r2.eco.capex > b.eco.capex, 'robotiser demande un investissement')
check(rh.eco.labor > b.eco.labor, 'monter les salaires coûte')
check(rl.res.perDay < b.res.perDay * 1.02, 'baisser les salaires ne donne pas plus de production')
{ // équipes et trésorerie immédiate
  const c3 = { ...base(), shifts: 3 }, r3 = run(c3)
  check(Math.abs(r3.eco.out / b.eco.out - 1.5) < 0.01 && r3.eco.labor > b.eco.labor * 1.4, '3x8 : production x1,5 et masse salariale proportionnelle')
  const less = { ...base(), servers: { ...slots, [H.manual]: slots[H.manual] - 1 } }
  const cd = G.cashDelta(plan, spec, base(), less, { resale: 0.55, hiring: 0.4, severance: 1.5 }, 120)
  check(cd.resale > 0 && cd.severance > 0 && cd.buy === 0, 'retirer une machine : revente encaissée + indemnités payées (' + Math.round(cd.resale) + ' / ' + Math.round(cd.severance) + ' €)')
  const more = { ...base(), servers: { ...slots, [H.manual]: slots[H.manual] + 1 } }
  const cd2 = G.cashDelta(plan, spec, base(), more, { resale: 0.55, hiring: 0.4, severance: 1.5 }, 120)
  check(cd2.buy > 0 && cd2.hiring > 0 && cd2.resale === 0, 'ajouter une machine : achat + embauche')
  }
process.exit(ok ? 0 : 1)
