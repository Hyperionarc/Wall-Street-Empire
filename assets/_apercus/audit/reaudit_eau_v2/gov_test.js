const fs=require('fs'); const src=fs.readFileSync('gov.js','utf8'); const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function sim(label,dtf,costf,q0,secs){ const W2={on:true,lastT:0,ema:16,ms:0,lowN:0,hiN:0,lowT:0,qT:0,q:q0,stat:{frames:0,down:0},cost:0}; const W2Q0=3;
  const f=new Function('W2','W2Q0','clamp',src+';return eau2Govern;')(W2,W2Q0,clamp); let now=1000; const qs=[]; 
  for(let t=0;t<secs*1000;){ const dt=dtf(t); now+=dt; t+=dt; W2.cost=costf(t); f(now); if(Math.round(t)%5000<dt) qs.push(W2.q); }
  console.log(label.padEnd(66),'q final',W2.q,'baisses',W2.stat.down,'| q toutes les 5 s',qs.join(','));
}
sim('machine rapide : 16 ms/image, cout eau 3 ms',()=>16.7,()=>3,3,120);
sim('machine rapide : 16 ms/image, cout eau moyen 9 ms (calque 25 ms / 3,5 images)',()=>16.7,t=>(Math.floor(t/16.7)%4==0)?25:3.5,3,120);
sim('machine moyenne : 22 ms/image, cout 5 ms',()=>22,()=>5,3,120);
sim('machine lente : 45 ms/image, cout 12 ms',()=>45,()=>12,3,120);
sim('machine saturee : 330 ms/image (3 i/s)',()=>330,()=>60,3,120);
sim('lente puis rapide (60 s lente, 120 s rapide, cout 3 ms)',t=>t<60000?45:16.7,t=>t<60000?12:3,3,180);
sim('palier 0 : eau rapide 16 ms, cout 0',()=>16.7,()=>0,0,120);
