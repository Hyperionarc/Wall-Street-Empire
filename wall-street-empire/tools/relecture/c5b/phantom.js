const M = require('./measure.js');
(async () => { const tests = {
 'ferme exportatrice + boulangerie tout importe': `(()=>{const W=window.WSE,T=window.T;T.inP('port');const farm=T.depBuild?T.depBuild('fwheat','wheat'):null;const f=T.inP('f1');W.easyLaunch(f,'bread');return [!!farm,!!f];})()`,
 'pain scope fac (tout importe) + ferme de ble posee a cote': `(()=>{const W=window.WSE,T=window.T;T.inP('port');W.quickProduce('bread',{scope:'fac'});const farm=T.depBuild('fwheat','wheat');return !!farm;})()`,
 'pain + verrerie importee': `(()=>{const W=window.WSE,T=window.T;T.inP('port');W.quickProduce('bread',{scope:'all'});const f=T.inP('f1');return !!W.easyLaunch(f,'glassware');})()`,
 }; for (const [k, s] of Object.entries(tests)) { const r = await M.scenario(k, s, 40, 4); const l = r.out[r.out.length - 1]; console.log('==', k, 'setup', JSON.stringify(r.ok), 'err', r.errs.length); l.res.forEach(x => console.log('  ', x.pk, 'chaine', x.chain, 'usine', x.cs, 'rows', x.nRows, x.head)); console.log('   ecart somme/S.fin', (100*Math.abs(l.tot-l.ref)/Math.max(1,Math.abs(l.ref))).toFixed(2),'% abs', Math.round(l.tot-l.ref), 'ref', Math.round(l.ref), 'oth', JSON.stringify(l.othN)); } })();
