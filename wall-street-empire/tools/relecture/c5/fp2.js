const { chromium } = require('playwright');
const URL = 'http://localhost:8765/city.html';
const build = `(chains) => { const W = window.WSE, S = W.S, T = window.T; S.unlockAll = true; S.cash = 1e10; T.inP('port'); T.inC('s1'); T.inC('s2');
  chains.forEach(pk => W.quickProduce(pk, { scope: 'all' })); T.frz(); }`;
const fp = `() => { const S = window.WSE.S; const seen = new WeakSet(); const s = JSON.stringify(S, (k, v) => { if (typeof v === 'function') return undefined; if (v && typeof v === 'object') { if (seen.has(v)) return '[circ]'; seen.add(v); if (v instanceof Set) return [...v]; if (v instanceof Map) return [...v]; } if (typeof v === 'number' && !isFinite(v)) return 'NaN'; return v; });
  let h = 5381; for (let i = 0; i < s.length; i++) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; const keys = {}; for (const k in S) { try { const t = JSON.stringify(S[k], (kk, v) => (typeof v === 'function' ? undefined : (typeof v === 'number' && !isFinite(v)) ? 'NaN' : v)) || ''; let g = 5381; for (let i = 0; i < t.length; i++) g = ((g * 33) ^ t.charCodeAt(i)) >>> 0; keys[k] = g; } catch (e) { keys[k] = 'err'; } } return { len: s.length, h, cash: S.cash, day: S.day, keys, dump: window.__dump ? s : undefined, firms: String(JSON.stringify(S.firms, (kk, v) => (typeof v === "number" && !isFinite(v)) ? "NaN" : v)) }; }`;
async function run(display, dump) {
  const b = await chromium.launch(); const pg = await (await b.newContext({ viewport: { width: 1280, height: 800 } })).newPage(); const errs = [];
  pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.goto(URL); await pg.waitForTimeout(800);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; ['caste','hint','endscr'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.evaluate(`(function(){ const H = ${JSON.stringify(require('fs').readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js','utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1])}; (0,eval)(H); })()`);
  if (dump) await pg.evaluate(() => { window.__dump = 1; });
  const info = await pg.evaluate(`(${build})(['bread','tshirt','toys','biscuit'])`);
  let touched = 0;
  for (let d = 0; d < 60; d++) {
    await pg.evaluate(([display, d]) => { const W = window.WSE, T = window.T; T.frz(); W.step();
      if (display) { T.bldgs().forEach(c => { try { if (W.recOf(c) && W.recOf(c).out) { const bk = W.fac.book(c); W.fac.carnet(c); W.fac.advice(c, bk, W.recOf(c)); if (bk.chain) W.fac.chainTxt(bk.chain, 30, ' / mois'); } } catch (e) { throw e; } });
        if (d % 10 === 5) { W.vn.go('myb'); } } }, [display, d]);
    if (display && d % 10 === 5) await pg.waitForTimeout(150);
  }
  const r = await pg.evaluate(`(${fp})()`); r.errs = errs; await b.close(); return r;
}
function paths(o,p,out,d){ if(d>16) return; if(o&&typeof o==='object'){ for(const k in o) paths(o[k],p+'.'+k,out,d+1);} else out[p]=o; }
(async () => { const a = await run(true,1), c = await run(false,1), c2 = await run(false,1);
 { let i=0; const x=a.firms,y=c.firms; while(i<x.length&&x[i]===y[i]) i++; console.log('firms len',x.length,y.length,'1er écart',i, x.slice(Math.max(0,i-120),i+80),'|||',y.slice(Math.max(0,i-120),i+80)); }
 const pa={},pc={},pc2={}; paths(JSON.parse(a.dump),'S',pa,0); paths(JSON.parse(c.dump),'S',pc,0); paths(JSON.parse(c2.dump),'S',pc2,0);
 const dd=(x,y)=>Object.keys(x).filter(k=>x[k]!==y[k]&&!(typeof x[k]==='number'&&Math.abs(x[k]-y[k])<1e-12*Math.max(1,Math.abs(x[k]))));
 const g=dd(pc,pc2); console.log('B/B2 chemins', g.length, g.slice(0,12).map(k=>k+' '+pc[k]+' | '+pc2[k]));
 const noise=new Set(g); const h=dd(pa,pc).filter(k=>!noise.has(k)); console.log('A/B hors bruit', h.length, h.slice(0,20).map(k=>k+' '+pa[k]+' | '+pc[k]));
 const diff=(x,y)=>Object.keys(x.keys).filter(k=>x.keys[k]!==y.keys[k]); console.log('diff A/B', diff(a,c)); console.log('diff B/B2', diff(c,c2)); console.log('IDENTIQUE A=B', a.h === c.h && a.len === c.len, ' B=B2', c.h === c2.h); })();
