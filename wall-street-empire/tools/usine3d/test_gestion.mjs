// node tools/usine3d/test_gestion.mjs : contrôle la couche de gestion sans navigateur
import fs from 'node:fs'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const here = path.dirname(fileURLToPath(import.meta.url))
const ctx = { console }; ctx.globalThis = ctx; vm.createContext(ctx)
for (const f of ['des.js', 'carnet.js', 'appro.js', 'bureau.js', 'gestion.js']) vm.runInContext(fs.readFileSync(path.join(here, 'engine/runtime', f), 'utf8'), ctx)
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
  const ratio = r3.eco.out / b.eco.out
  check(ratio > 1.25 && ratio < 1.5 && r3.eco.labor > b.eco.labor * 1.45, `3x8 : capacité x${ratio.toFixed(2)} (au lieu de x1,5 : fatigue de nuit, usure) et masse salariale x${(r3.eco.labor / b.eco.labor).toFixed(2)} (prime de nuit)`)
  const less = { ...base(), servers: { ...slots, [H.manual]: slots[H.manual] - 1 } }
  const cd = G.cashDelta(plan, spec, base(), less, { resale: 0.55, hiring: 0.4, severance: 1.5 }, 120)
  check(cd.resale > 0 && cd.severance > 0 && cd.buy === 0, 'retirer une machine : revente encaissée + indemnités payées (' + Math.round(cd.resale) + ' / ' + Math.round(cd.severance) + ' €)')
  const more = { ...base(), servers: { ...slots, [H.manual]: slots[H.manual] + 1 } }
  const cd2 = G.cashDelta(plan, spec, base(), more, { resale: 0.55, hiring: 0.4, severance: 1.5 }, 120)
  check(cd2.buy > 0 && cd2.hiring > 0 && cd2.resale === 0, 'ajouter une machine : achat + embauche')
}
const K = FS.Carnet
{ // conséquences : rodage, maintenance qualifiée, climat social
  check(G.ROBOT.capex >= 150000, 'robot : capex réaliste (≥ 150 k€ par cellule, trouvé ' + G.ROBOT.capex / 1000 + ' k€)')
  const rb = base(); rb.robot[H.manual] = true; rb.servers[H.manual] = H.robotN
  const neuf = run({ ...rb, rodage: 1 }), rode = run({ ...rb, rodage: 0 })
  check(neuf.res.perDay < rode.res.perDay * 0.99 || neuf.res.scrapPerDay > rode.res.scrapPerDay, `rodage : robots neufs moins productifs que rodés (${Math.round(neuf.res.perDay)} contre ${Math.round(rode.res.perDay)} par jour)`)
  check(r2.eco.tech > 0 && b.eco.tech === 0, 'maintenance qualifiée : une équipe de techniciens apparaît avec les robots (' + Math.round(r2.eco.tech) + ' €/jour)')
  const t0 = run({ ...base(), social: 0 }), t1 = run({ ...base(), social: 1 })
  check(t1.eco.out < t0.eco.out * 0.9 && t1.eco.labor > t0.eco.labor, `climat social tendu : production ${Math.round(t0.eco.out)} -> ${Math.round(t1.eco.out)}, salaires ${Math.round(t0.eco.labor)} -> ${Math.round(t1.eco.labor)} (rotation)`)
  const c3 = run({ ...base(), shifts: 3 }), c3u = FS.forecast(plan, G.overrides(plan, { ...base(), shifts: 3 }), { days: 4, warm: 0.4 }), c2u = FS.forecast(plan, G.overrides(plan, base()), { days: 4, warm: 0.4 })
  check(c3u.perDay <= c2u.perDay, 'usure en 3x8 : capacité par équipe égale ou inférieure à la 2x8 (' + Math.round(c3u.perDay) + ' contre ' + Math.round(c2u.perDay) + ')')
  // changement : licencier ou remplacer des personnes fait monter la tension, des cellules neuves relancent le rodage
  const co = K.creer(spec, plan), after = base(); after.robot[H.manual] = true; after.servers[H.manual] = H.robotN
  const cash0 = co.cash, d = G.changement(K, co, plan, spec, base(), after, 120)
  check(co.social.tension > 0.05 && co.rodage > 0 && co.cash < cash0 && co.mois.capex < 0, `robotiser : tension ${co.social.tension.toFixed(2)}, rodage ${co.rodage.toFixed(2)}, achat en trésorerie (${Math.round(co.mois.capex)} €), indemnités en charges (${Math.round(co.mois.oneoff)} €)`)
  const t = co.social.tension; for (let i = 0; i < 22 * 3; i++) K.jour(co, 1000, { materialPerUnit: 1, labor: 0, other: 0 })
  check(co.social.tension < t * 0.6 && co.rodage < 0.3, `la tension (${t.toFixed(2)} -> ${co.social.tension.toFixed(2)}) et le rodage (-> ${co.rodage.toFixed(2)}) décroissent avec le temps`)
}
{ // double compte : l'achat sort de la trésorerie ; l'amortissement figure au résultat mais n'est pas une dépense de trésorerie
  const co = K.creer(spec, plan), c0 = co.cash
  K.mouvement(co, 'Achat : test', -100000)
  check(co.cash === c0 - 100000 && co.mois.capex === -100000 && co.mois.oneoff === 0, 'achat : -100 000 € en trésorerie, rubrique investissement (pas une charge)')
  const c1 = co.cash; K.jour(co, 0, { materialPerUnit: 0, labor: 0, other: 0, amort: 500 })
  check(co.cash === c1 + 0 - co.mois.hold && co.mois.amort === 500, 'amortissement : au résultat (500 €), jamais retiré de la trésorerie')
  for (let i = 0; i < 21; i++) K.jour(co, 0, { materialPerUnit: 0, labor: 0, other: 0, amort: 500 })
  const M = co.hist[0]
  check(Math.abs(M.flux - (M.result + M.amort + M.capex)) < 1e-6, 'flux de trésorerie = résultat + amortissement + investissements')
}
{ // levier Production : min(capacité, besoin), matières seulement pour ce qui est produit
  const mk = (prod) => { const co = K.creer(spec, plan); co.stock = (co.mois.plannedOrders / 22) * 6; return { co, cfg: { ...base(), prod }, res0: run(base()).res } }
  const a = mk({ mode: 'pleine' }), b2 = mk({ mode: 'stock', cible: 3, marge: 0 })
  const ra = G.jourUsine({ co: a.co }, { plan, spec, cfg: a.cfg, res0: a.res0, bruit: 0.5 }), rb = G.jourUsine({ co: b2.co }, { plan, spec, cfg: b2.cfg, res0: b2.res0, bruit: 0.5 })
  check(ra.fait > rb.fait && rb.fait <= rb.cap + 1e-6, `piloter au stock cible : production ${Math.round(rb.fait)} < pleine capacité ${Math.round(ra.fait)} (besoin plafonné par la capacité)`)
  check(b2.co.mois.materials < a.co.mois.materials, 'matières consommées et payées seulement pour ce qui est produit')
  for (let i = 0; i < 22 * 3; i++) G.jourUsine({ co: b2.co }, { plan, spec, cfg: b2.cfg, res0: b2.res0, bruit: 0.5 })
  const dj = b2.co.mois.plannedOrders / 22
  check(b2.co.stock < dj * 8, `stock piloté : ${Math.round(b2.co.stock)} ${spec.product.unit} (cible 3 j = ${Math.round(3 * dj)})`)
}
{ // bradage : l'érosion du prix suit les volumes bradés, puis se résorbe
  const co = K.creer(spec, plan); co.stock = co.mois.plannedOrders * 0.3
  const p0 = K.prixNet(co); K.liquider(co, 0.3)
  check(co.eros > 0.01 && K.prixNet(co) < p0, `bradage : prix de vente −${(co.eros * 100).toFixed(1)} % les mois suivants`)
  const e0 = co.eros; for (let i = 0; i < 22 * 3; i++) K.jour(co, 0, { materialPerUnit: 0, labor: 0, other: 0 })
  check(co.eros < e0 * 0.5, 'l\'érosion du prix se résorbe')
}
if (spec.appro && FS.Appro && FS.Bureau) { // approvisionnement et bureau d'études dans la boucle quotidienne
  const co = K.creer(spec, plan), ap = FS.Appro.creer(spec.appro, { seed: co.seed, startMonth: co.m0 }), bu = FS.Bureau.creer(spec.bureau, { seed: co.seed })
  const cfg = { ...base(), prod: { mode: 'stock', cible: 5, marge: 0 } }, res0 = run(base()).res
  let ach = 0, mat = 0, rupt = 0
  for (let i = 0; i < 22 * 6; i++) { const r = G.jourUsine({ co, appro: ap, bureau: bu }, { plan, spec, cfg, res0, bruit: 0.5 }); ach += r.appro ? r.appro.achats : 0; rupt += r.appro && r.appro.ruptures.length ? 1 : 0 }
  const M = co.hist[co.hist.length - 1]
  check(co.hist.length === 6 && M.achats > 0 && M.matPrevu > 0 && M.materials > 0, `appro : matières payées à la réception (achats ${Math.round(M.achats)} €) distinctes des matières consommées (${Math.round(M.materials)} €), prévu ${Math.round(M.matPrevu)} €`)
  check(M.bureau > 0, `bureau d'études : salaires et licences dans la boucle (${Math.round(M.bureau)} €/mois)`)
  { const bq = JSON.parse(JSON.stringify(bu)); FS.Bureau.reglerPresse(bq, 'p1', { chgt: 2 }); check(G.pressMult(bq, 2, 8) > G.pressMult(bu, 2, 8), 'changement rapide de moule : la cadence des presses remonte') }
  const js = JSON.stringify({ co, ap, bu }); check(JSON.stringify(JSON.parse(js)) === js, 'tout l\'état (carnet, appro, bureau) est du JSON pur')
  console.log('    ruptures sur 6 mois :', rupt, 'jours ; stock matières', Math.round(FS.Appro.valeurStocks(ap)), '€ ; changements de série', bu.presses.p1.changements, '; cadence presses x' + G.pressMult(bu, 2, 8).toFixed(3))
}
process.exit(ok ? 0 : 1)
