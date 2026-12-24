// Les 12 captures de docs/ECART_REFERENCES_AAA.md : serveur  cd <racine du dépôt> && python3 -m http.server 8765 --bind 127.0.0.1 ,  puis  NODE_PATH=$(npm root -g) node tools/factory_ai/ecart_aaa/capture_12.js  (Playwright headless 1280x800, dpr 1 ; écrit des .png dans brut/, converties ensuite en .jpg q90)
const fs=require('fs'),path=require('path');
const R=require('path').resolve(__dirname,'..','..','..','wall-street-empire','tools','tests','lib.js');
process.env.WSE_URL='http://127.0.0.1:8765/wall-street-empire/city.html';
const L=require(R);
const OUT=require('path').resolve(__dirname,'..','..','..','wall-street-empire','assets','_apercus_jeu','ecart_aaa','brut'); fs.mkdirSync(OUT,{recursive:true});
(async()=>{
 const b=await L.browser(); const ctx=await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:1});
 const pg=await L.newPage({ctx,wait:1500,w:1280,h:800});
 await pg.addStyleTag({content:'#modesel,#win,#endscr,#caste,#hint,.toast,#evcard,#recap,#cine{display:none!important}'});
 await pg.evaluate(()=>{const W=window.WSE;W.showModes();W.startMode('round',{start:'moyenne'});W.S.noEv=true;W.setCaste('industriel');W.setSpeed(0);W.S.cash=5e9;W.S.unlockAll=true;['caste','hint','endscr','modesel','win'].forEach(i=>{const e=document.getElementById(i);if(e)e.hidden=true;});W.step();W.setTool('view');});
 await L.inject(pg);
 await pg.waitForTimeout(2000);
 const shot=async(n,z,x,y,wait)=>{await pg.evaluate(({z,x,y})=>{const W=window.WSE;W.setTool('view');W.zoomTo(z,innerWidth/2,innerHeight/2,{x,y});W.centerOn(x,y);},{z,x,y});await pg.waitForTimeout(wait||2500);await pg.screenshot({path:path.join(OUT,n+'.png')});console.log(n);};
 // pose de bâtiments
 const spots=await pg.evaluate(()=>{const W=window.WSE,S=W.S,N=W.N,T=window.T,o={};
  const tryAt=(key,x0,x1,y0,y1)=>{for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)if(!W.footprintError(x,y,key)&&W.place(x,y,key)){try{W.autoConnect(x,y);}catch(e){}return [x,y];}return null;};
  o.f2=tryAt('f2',66,90,52,84); o.f3=tryAt('f3',66,90,52,84); o.wh=tryAt('wh',66,90,52,84);
  // ferme
  const room=(x0,y0,m)=>{for(let y=y0;y<y0+m;y++)for(let x=x0;x<x0+m;x++){if(x>=N||y>=N)return false;const j=y*N+x,d=S.dep[j];if(W.ZONE[j]!==0||S.grid[j]||(d&&!W.CROPS[d.k])||(S.npcFarm&&S.npcFarm[j]))return false;}return true;};
  ['fwheat','fcattle','fchicken'].forEach(k=>{let best=null;for(let i=0;i<N*N;i++){const x=i%N,y=(i/N)|0;if(!room(x,y,(W.TYPES[k].w||2)+2)||W.footprintError(x,y,k))continue;const d=Math.abs(x-75)+Math.abs(y-69);if(!best||d<best[0])best=[d,x,y];}if(best&&W.place(best[1],best[2],k)){try{W.autoConnect(best[1],best[2]);}catch(e){}o[k]=[best[1],best[2],W.S.grid[best[2]*N+best[1]].w,W.S.grid[best[2]*N+best[1]].h];}});
  o.shop=tryAt('s2',14,44,14,44);
  for(let i=0;i<5;i++)W.step();
  return o;});
 console.log(JSON.stringify(spots));
 fs.writeFileSync(OUT+'/spots.json',JSON.stringify(spots));
 await shot('01_ville_large',0.42,30,30);
 await shot('02_ville_centre',0.8,31,31);
 await shot('03_ville_rue_proche',1.4,31,31,3000);
 const f=spots.f2||spots.f3; if(f) await shot('04_usine_ext',1.2,f[0]+1,f[1]+1,3000);
 const fm=spots.fcattle||spots.fwheat; if(fm) await shot('05_ferme_ext',1.0,fm[0]+fm[2]/2,fm[1]+fm[3]/2,3000);
 await shot('06_port_large',0.45,76,69,4000);
 await shot('07_port_proche',1.4,82,62,4000);
 // intérieurs
 const interior=async(n,sp,after)=>{await pg.evaluate(({sp})=>{window.WSE.closeBuilding();window.WSE.openBuilding(sp[0],sp[1]);},{sp});await pg.waitForTimeout(1500);await pg.evaluate(()=>{const b=document.querySelector('#bview .btabs button[data-act="tab:int"]');if(b)b.click();});await pg.waitForTimeout(2500);if(after)await after();await pg.screenshot({path:path.join(OUT,n+'.png')});console.log(n);};
 if(spots.fcattle) await interior('08_interieur_ferme',spots.fcattle);
 else if(spots.fwheat) await interior('08_interieur_ferme',spots.fwheat);
 if(spots.f2){ await interior('09_interieur_usine',spots.f2); }
 if(spots.f2){ await pg.evaluate(()=>{if(!window.WSE.imm.on)window.WSE.immEnter(null,'tab');});await pg.waitForTimeout(2500);await pg.screenshot({path:path.join(OUT,'10_usine_immersive.png')});console.log('10');await pg.evaluate(()=>window.WSE.immExit());await pg.waitForTimeout(900);await pg.evaluate(()=>window.WSE.closeBuilding());}
 // interface : fiche magasin sur la carte
 await shot('11_interface_carte',0.8,31,31,1500);
 if(spots.shop){await pg.evaluate(({sp})=>{window.WSE.centerOn(sp[0],sp[1]);window.WSE.openBuilding(sp[0],sp[1]);},{sp:spots.shop});await pg.waitForTimeout(1500);
  const tabs=await pg.evaluate(()=>[...document.querySelectorAll('#bview .btabs button')].map(b=>b.dataset.act+':'+b.textContent));console.log(tabs.join(' | '));
  const t=await pg.evaluate(()=>{const b=[...document.querySelectorAll('#bview .btabs button')].find(b=>b.dataset.act!=='tab:int');if(b){b.click();return b.dataset.act;}});await pg.waitForTimeout(800);}
 await pg.screenshot({path:path.join(OUT,'12_interface_fiche.png')});console.log('12');
 console.log('erreurs',pg.errs.slice(0,3));
 await L.closeBrowser();
})();
