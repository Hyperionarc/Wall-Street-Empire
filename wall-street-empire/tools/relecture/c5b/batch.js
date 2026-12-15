// Relecteur n2 (cycle 1, changement 5, commit a17892d) : scripts jetables de mesure independante. Usage : NODE_PATH=/opt/node22/lib/node_modules node batch.js E_yogurt (serveur : python3 -m http.server 8765 --directory wall-street-empire)
const M = require('./measure.js');
// helpers injected in setup strings
const mk = (parts, extra = '') => `(()=>{const W=window.WSE,T=window.T;T.inP('port');${extra}const r=[];${parts.map(p => p.startsWith('2:') ? `{const f2=T.inP('f1');r.push(!!W.easyLaunch(f2,'${p.slice(2)}'));}` : `r.push(W.quickProduce('${p}',{scope:'${(p.includes('@') ? p.split('@')[1] : 'all')}'}));`.replace(`'${p}'`, `'${p.split('@')[0]}'`)).join('')}return r;})()`;
const SC = {
  // elevage : une chaine chacune
  ...Object.fromEntries(['eggs','drinkmilk','yogurt','cheese','beefmeat','chicken','porkmeat','lambmeat','sausage','sweater','readymeal','petfood','chocolate','leathershoes','jacket','bag','couture'].map(p => ['E_' + p, mk([p])])),
  // partages
  S_bread_pasta: mk(['bread', 'pasta']), S_toys_dolls: mk(['toys', 'dolls']), S_bread3: mk(['bread', '2:bread', '2:bread']),
  S_bread3_pasta: mk(['bread', '2:bread', '2:bread', 'pasta']), S_cattle3: mk(['yogurt', 'beefmeat', 'leathershoes']), S_cattle_milk2: mk(['yogurt', 'cheese']),
  S_eggs_chicken: mk(['eggs', 'chicken']), S_pig2: mk(['porkmeat', 'sausage']), S_bread_pasta_bis_tshirt: mk(['bread', 'pasta', 'biscuit', 'tshirt']),
  // magasins
  M_bread_tshirt: mk(['bread', 'tshirt'], "T.inC('s1');T.inC('s2');T.inC('s3');"), M_yogurt_beef: mk(['yogurt', 'beefmeat'], "T.inC('s1');T.inC('s2');"),
  // amont importe en partie (scope main / fac)
  P_bread_main: mk(['bread@main']), P_biscuit_main: mk(['biscuit@main']), P_tshirt_main: mk(['tshirt@main']), P_yogurt_main: mk(['yogurt@main']), P_sweater_main: mk(['sweater@main']), P_toys_main: mk(['toys@main']), P_readymeal_main: mk(['readymeal@main']),
};
module.exports = SC;
if (require.main === module) (async () => { const names = process.argv.slice(2); const days = +process.env.DAYS || 45, snaps = +process.env.SNAPS || 10; const sum = [];
  for (const n of names) { try { const r = await M.scenario(n, SC[n], days, snaps); sum.push(M.report(r)); } catch (e) { console.log('== ' + n + ' EXC ' + e.message); } }
  console.log('\nRESUME'); sum.forEach(s => console.log(s.name.padEnd(26), 'max', s.mx.toFixed(2), '% moy', s.mean.toFixed(2), '% conserv', s.kmax.toFixed(3))); })();
