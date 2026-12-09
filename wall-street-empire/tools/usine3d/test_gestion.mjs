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
const base = () => ({ servers: { ...slots }, ct: {}, buffer: {}, robot: {}, hr: { ...G.HR0 } })
const show = (n, r) => console.log(n.padEnd(34), 'sortie', String(Math.round(r.res.perDay)).padStart(6), '| marge', String(Math.round(r.eco.margin)).padStart(7), '€ | salaires', String(Math.round(r.eco.labor)).padStart(6), '| effectif', r.eco.heads.toFixed(1).padStart(5), '| invest.', (r.eco.capex / 1e6).toFixed(2), 'M€ | goulot', r.res.bottleneck)
let ok = true; const check = (c, m) => { console.log(c ? 'OK  ' : 'ÉCHEC', m); if (!c) ok = false }
console.log('hr neutre ×', G.hrEffects(G.HR0).mult)
check(Math.abs(G.hrEffects(G.HR0).mult - 1) < 1e-9, 'politique RH neutre = multiplicateur 1')
const b = run(base()); show('base', b)
const hi = base(); hi.hr = { wr: 1.25, bonus: 0.05, leave: 5 }; const rh = run(hi); show('salaire +25 %, prime 5 %, congés +5', rh)
const lo = base(); lo.hr = { wr: 0.85, bonus: 0, leave: 0 }; const rl = run(lo); show('salaire −15 %', rl)
const rb = base(); rb.robot.sew1 = true; const r1 = run(rb); show('robotiser couture (7 postes)', r1)
const rb2 = base(); rb2.robot.sew1 = true; rb2.servers.sew1 = 4; const r2 = run(rb2); show('robotiser couture, 4 cellules', r2)
const more = base(); more.servers.sew1 += 1; const rm = run(more); show('+1 poste de couture (pas le goulot)', rm)
const fin = base(); fin.servers.sew2 += 2; const rf = run(fin); show('+2 postes de finitions (le goulot)', rf)
const bot = base(); bot.servers.sew2 += 2; bot.servers.sew1 += 1; bot.servers.press += 1; const rt = run(bot); show('+2 finitions +1 couture +1 repassage', rt)
check(rm.eco.margin < b.eco.margin, 'ajouter une machine hors goulot fait baisser la marge')
check(rf.res.perDay > b.res.perDay && rf.eco.margin > b.eco.margin, 'renforcer le goulot augmente sortie et marge')
check(b.eco.margin > 0, 'la ligne de base est rentable')
check(b.eco.out < plan.perDay, 'la base ne couvre pas la demande (il y a du marché à prendre)')
check(r2.eco.labor < b.eco.labor, 'robotiser réduit les salaires')
check(r2.eco.capex > b.eco.capex, 'robotiser demande un investissement')
check(rh.eco.labor > b.eco.labor, 'monter les salaires coûte')
check(rl.res.perDay < b.res.perDay * 1.02, 'baisser les salaires ne donne pas plus de production')
process.exit(ok ? 0 : 1)
