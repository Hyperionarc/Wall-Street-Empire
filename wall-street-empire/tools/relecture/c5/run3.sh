#!/bin/bash
export NODE_PATH=/opt/node22/lib/node_modules
q() { node ind.js "$1" 8 | grep -v "^  DC" ; echo; }
q '{"name":"PARTAGE : pain + pates (meme moulin, meme ferme de ble)","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");const a=W.quickProduce(\"bread\",{scope:\"all\"});const b=W.quickProduce(\"pasta\",{scope:\"all\"});return [a,b];})()","pks":["bread","pasta"]}'
q '{"name":"PARTAGE : jouets + poupees (meme plastique, meme puits)","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");const a=W.quickProduce(\"toys\",{scope:\"all\"});const b=W.quickProduce(\"dolls\",{scope:\"all\"});return [a,b];})()","pks":["toys","dolls"]}'
q '{"name":"DEUX usines de pain sur le meme moulin","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");const a=W.quickProduce(\"bread\",{scope:\"all\"});const f2=T.inP(\"f1\");const b=W.easyLaunch(f2,\"bread\");return [a,!!b,!!f2];})()","pks":["bread"]}'
q '{"name":"PLUSIEURS USINES : pain (chaine) + verre (sans amont a toi, importe) + magasins","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");T.inC(\"s1\");T.inC(\"s2\");const a=W.quickProduce(\"bread\",{scope:\"all\"});const f=T.inP(\"f1\");const g=W.easyLaunch(f,\"glassware\");return [a,!!g];})()","pks":["bread","glassware"]}'
q '{"name":"MAGASINS + chaine du pain + chaine des T-shirts","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");T.inC(\"s1\");T.inC(\"s2\");T.inC(\"s3\");const a=W.quickProduce(\"bread\",{scope:\"all\"});const b=W.quickProduce(\"tshirt\",{scope:\"all\"});return [a,b];})()","pks":["bread","tshirt"]}'
