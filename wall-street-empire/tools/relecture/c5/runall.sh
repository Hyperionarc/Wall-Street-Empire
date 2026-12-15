#!/bin/bash
export NODE_PATH=/opt/node22/lib/node_modules
q() { node ind.js "$1" 2>&1 | tail -${2:-40}; echo; }
q '{"name":"tshirt","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"tshirt\",{scope:\"all\"});})()","pks":["tshirt"]}'
q '{"name":"toys plastique","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"toys\",{scope:\"all\"});})()","pks":["toys"]}'
q '{"name":"biscuits","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"biscuits\",{scope:\"all\"});})()","pks":["biscuits"]}'
q '{"name":"NON TESTE : oeufs (poules mangent du ble) ","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"eggs\",{scope:\"all\"});})()","pks":["eggs"]}'
q '{"name":"NON TESTE : lait a boire (vaches + ble + papier)","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"drinkmilk\",{scope:\"all\"});})()","pks":["drinkmilk"]}'
q '{"name":"NON TESTE : sneakers (tissu + papier + caoutchouc)","setup":"(()=>{const W=window.WSE,T=window.T;T.inP(\"port\");return W.quickProduce(\"sneakers\",{scope:\"all\"});})()","pks":["sneakers"]}'
