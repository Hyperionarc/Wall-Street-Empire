// Génère une sauvegarde 96×96 « ancienne partie avancée » avec un ancien build (avant baie de plaisance et aéroport d'angle).
// Usage : NODE_PATH=... node genfix.js <city.html> <lib.js du même build> <sortie.json>
const path = require('path'), fs = require('fs');
process.env.WSE_URL = 'file://' + path.resolve(process.argv[2]);
const L = require(path.resolve(process.argv[3]));
(async () => {
  const pg = await L.newPage({ wait: 1500 }); await L.setup(pg, { cash: 5e9 }); await L.inject(pg);
  const r = await pg.evaluate(() => {
    const W = window.WSE, S = W.S, N = W.N, T = window.T, log = [];
    S.noEv = true;
    // ville : logements, commerces, bureaux ; port : port, usines, entrepôt ; campagne : mines, fermes, puits, scierie
    const city = ['res', 'res', 'res', 'res', 'res', 'res', 's1', 's2', 's2', 's3', 'bank', 'tech', 'hq', 'immo', 'btp'];
    city.forEach(k => { const c = T.inC(k); log.push(k + (c ? '@' + c.x + ',' + c.y : ':x')); });
    ['f1', 'f1', 'f2', 'wh', 'foundry', 'plant'].forEach(k => { const c = T.inP(k); log.push(k + (c ? '@' + c.x + ',' + c.y : ':x')); });
    Object.entries({ miron: 'iron', mcoal: 'coal', well: 'oil', mcopper: 'copper', fwheat: 'wheat', logging: 'wood', qgravel: 'gravel', fcorn: 'corn' }).forEach(([k, g]) => { const c = T.onDep(k, g); log.push(k + (c ? '@' + c.x + ',' + c.y : ':x')); });
    { const p = T.put('port', 78, 92, 56, 84); log.push('port' + (p ? '@' + p.x + ',' + p.y : ':x')); }
    // quelques bâtiments dans la future baie (x 77-85, y 17-23) et au bord sud de la carte : ils doivent rester (ce sont les tiens)
    const b1 = T.put('res', 79, 84, 19, 22); log.push('baie:' + (b1 ? b1.t + '@' + b1.x + ',' + b1.y : 'x'));
    const b2 = T.put('wh', 40, 60, 90, 96); log.push('sud:' + (b2 ? b2.t + '@' + b2.x + ',' + b2.y : 'x'));
    try { for (let i = 0; i < 4; i++) W.cityExtend(50 + i * 6, 20); } catch (e) { log.push('ext:' + e.message); }
    T.stepN(220, true);
    S.cash = 50e6; W.save();
    return { log, day: S.day, cash: S.cash, n: T.bldgs().length, rivals: (S.rivals || []).length };
  });
  console.log(JSON.stringify(r));
  const s = await pg.evaluate(() => localStorage.getItem('wse-city-v8'));
  fs.writeFileSync(process.argv[4], s); console.log('octets', s.length, 'erreurs', pg.errs.length, pg.errs.slice(0, 3).join(' | '));
  await L.closeBrowser();
})();
