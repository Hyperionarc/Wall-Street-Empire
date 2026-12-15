#!/bin/bash
export NODE_PATH=/opt/node22/lib/node_modules
q() { node ind.js "$1" 8 | grep -v "^  DC" ; echo; }
for p in beefmeat yogurt sweater sausage readymeal petfood cheese; do
q '{"name":"'$p' (elevage)","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"'$p'\",{scope:\"all\"});})()","pks":["'$p'"]}'
done
