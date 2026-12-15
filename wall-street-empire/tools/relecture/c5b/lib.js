const { chromium } = require('playwright'); const fs = require('fs');
const URL = process.env.URL || 'http://localhost:8765/city.html';
const HELP = fs.readFileSync('/home/user/U2/wall-street-empire/tools/tests/lib.js', 'utf8').match(/const HELP = `([\s\S]*?)`;\nasync function inject/)[1];
async function open(opts = {}) {
  const b = await chromium.launch(); const pg = await (await b.newContext({ viewport: { width: opts.w || 1280, height: opts.h || 800 } })).newPage(); pg.errs = [];
  pg.on('pageerror', e => pg.errs.push('pageerror: ' + e.message)); pg.on('console', m => { if (m.type() === 'error') pg.errs.push('console: ' + m.text()); }); pg.on('dialog', d => d.dismiss());
  await pg.goto(opts.url || URL); await pg.waitForTimeout(800);
  await pg.evaluate(() => { const W = window.WSE; W.setSpeed(0); W.setCaste('industriel'); W.S.noEv = true; W.S.unlockAll = true; W.S.cash = 1e10; ['caste', 'hint', 'endscr', 'modesel', 'win'].forEach(i => { const e = document.getElementById(i); if (e) e.hidden = true; }); });
  await pg.addStyleTag({ content: '#modesel,#win,#endscr,#caste{display:none!important}' }); await pg.evaluate(HELP + '; 0'); pg.b = b; return pg;
}
module.exports = { open, HELP };
