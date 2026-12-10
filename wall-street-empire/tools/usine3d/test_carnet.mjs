import fs from 'fs'
globalThis.FactorySkill = {}
new Function(fs.readFileSync('' + new URL('./engine/runtime/carnet.js', import.meta.url).pathname + '','utf8'))()
const K = globalThis.FactorySkill.Carnet
const spec = { seed:23, demand:{perDay:7000}, eco:{price:8,material:5.6,wage:120} }
const cost = {materialPerUnit:5.6, labor:30000, other:8000}
let ok = true; const t=(n,c,x)=>{ console.log((c?'OK  ':'KO  ')+n, x??''); if(!c) ok=false }
const run = (P, mois=12) => { const s = K.creer(spec,{perDay:7000}); for (let i=0;i<22*mois;i++) K.jour(s,P,cost); return s }
const a=run(5500), b=run(7000), c=run(8500)
const sv = (s)=> s.hist.reduce((x,m)=>x+m.service,0)/s.hist.length
t('sous la demande : service bas, retard', sv(a)<0.7 && a.backlog>0, sv(a).toFixed(2)+' / retard '+Math.round(a.backlog))
t('au niveau : service élevé', sv(b)>0.85, sv(b).toFixed(2))
t('au-dessus : service ~100 % et stock', sv(c)>0.99 && c.stock>0, sv(c).toFixed(2)+' / stock '+Math.round(c.stock))
t('demande identique quelles que soient les décisions', JSON.stringify(a.hist.map(m=>m.plannedOrders))===JSON.stringify(c.hist.map(m=>m.plannedOrders)))
const s2 = JSON.parse(JSON.stringify(run(7000,3))); for (let i=0;i<22*3;i++) K.jour(s2,7000,cost)
const s3 = run(7000,6)
t('sauvegarde/rechargement JSON : même suite', Math.round(s2.cash)===Math.round(s3.cash), Math.round(s2.cash)+' = '+Math.round(s3.cash))
const q=K.devis(c,0.2), q2=K.devis(c,0.4)
t('bradage 20 % : moitié du stock ; 40 % : tout', Math.abs(q.units-c.stock/2)<1 && Math.abs(q2.units-c.stock)<1, Math.round(q.units)+' / '+Math.round(q2.units))
t('bradage à 40 % sous le coût matière (vsCost<0)', q2.vsCost<0, Math.round(q2.vsCost))
const cash0=c.cash; K.liquider(c,0.2); t('liquider encaisse et réduit le stock', c.cash>cash0)
t('prévision brouillée mais proche', Math.abs(K.prevision(b)/K.demande(b,b.m+1).orders-1)<=0.081)
console.log(ok?'TOUT OK':'ÉCHEC'); process.exit(ok?0:1)
