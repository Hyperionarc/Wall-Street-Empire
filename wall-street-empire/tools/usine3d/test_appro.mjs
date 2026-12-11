// node tools/usine3d/test_appro.mjs : approvisionnement (FS.Appro) et bureau d'études (FS.Bureau), sans navigateur
import fs from 'fs'
globalThis.FactorySkill = {}
const dir = new URL('./engine/runtime/', import.meta.url).pathname
const charge = (f) => new Function(fs.readFileSync(dir + f, 'utf8'))()
charge('carnet.js'); charge('appro.js'); charge('bureau.js')
const FS = globalThis.FactorySkill, A = FS.Appro, B = FS.Bureau, K = FS.Carnet
let ok = true; const t = (n, c, x) => { console.log((c ? 'OK  ' : 'KO  ') + n, x ?? ''); if (!c) ok = false }
const J = (o) => JSON.stringify(o)
const copie = (o) => JSON.parse(J(o))

/* ---- utilitaires de scénario : caoutchouc, 2000 pièces par jour x 0,4 kg = 800 kg/jour, de janvier ---- */
const CJ = 800
const rubber = (seed, patch, mois0) => { const s = A.exempleCaoutchouc({ seed, startMonth: mois0 || 0 }); if (patch) A.reglerStock(s, 'caoutchouc', patch); return s }
const tourne = (s, jours, besoins, cb) => { const R = []; for (let i = 0; i < jours; i++) { const r = A.jour(s, besoins || { prod: { joint: 2000 } }); R.push(r); if (cb) cb(s, r, i) } return R }
const nRupt = (R) => R.filter((r) => r.ruptures.length).length

console.log('--- Approvisionnement ---')

{ // 1. rupture quand les stocks tombent : plus de réappro, 5 jours de stock
  const s = rubber(7, { auto: false, niveau: CJ * 5 })
  const R = tourne(s, 10)
  const faits = R.map((r) => r.fait.joint || 0)
  t('rupture quand le stock ne couvre plus : 5 jours produits, puis arrêt', nRupt(R) === 5 && faits.slice(0, 5).every((x) => Math.abs(x - 2000) < 1e-6) && faits.slice(5).every((x) => x === 0), 'jours de rupture ' + nRupt(R))
  t('la rupture est signalée (manque, alerte, état de la vue)', R[9].manque.caoutchouc > 0 && A.alertes(s)[0].niveau === 'rupture' && A.vue(s)[0].etat === 'rupture')
  t('production partielle le jour où le stock ne suffit qu\'à moitié', (() => { const x = rubber(7, { auto: false, niveau: CJ * 1.5 }); const r = tourne(x, 2); return Math.abs(r[1].fait.joint - 1000) < 1e-6 && r[1].ruptures.length === 1 })())
  t('la consommation suit la nomenclature (0,4 kg par pièce)', Math.abs(R[0].conso.caoutchouc.qte - 800) < 1e-6)
}

{ // 2. import d'urgence : prix x1,35, délai 3 jours, plus cher que d'attendre mais moins de jours d'arrêt
  const mk = (pol) => rubber(11, { auto: false, niveau: CJ * 2, politique: pol, four: 'caou_local' })
  const a = mk('attendre'), u = mk('urgence')
  // en attendant, on passe une commande locale (10 jours) au jour 0 ; l'urgence n'en passe aucune : elle réagit à la rupture
  A.commander(a, 'caoutchouc', 20000, { four: 'caou_local' })
  A.commander(u, 'caoutchouc', 20000, { four: 'caou_local' })
  const Ra = tourne(a, 30), pxs = []; const Ru = tourne(u, 30, null, (s2) => pxs.push(s2.mk.caoutchouc.px))
  const rec = Ru.flatMap((r) => r.receptions).find((x) => x.mode === 'urgence')
  t('l\'import d\'urgence se déclenche tout seul à la rupture', !!rec, rec ? 'jour ' + Ru.findIndex((r) => r.receptions.some((x) => x.mode === 'urgence')) : '')
  const jRec = Ru.findIndex((r) => r.receptions.some((x) => x.mode === 'urgence'))
  const jRupt0 = Ru.findIndex((r) => r.ruptures.length)
  t('délai de 3 jours : la rupture dure au moins ces jours-là, puis l\'import arrive', jRec - jRupt0 >= 3 - 1 && jRec - jRupt0 <= 4, 'rupture jour ' + jRupt0 + ', livraison jour ' + jRec)
  const oc = u.cmd.find((c) => c.urgence)
  t('prix d\'urgence = prix de référence x 1,35 x choc de marché du jour, figé', oc && Math.abs(oc.prix - 1.8 * 1.35 * Math.exp(pxs[oc.passee])) < 1e-9 && oc.arrivee - oc.passee === 3, oc ? 'x' + (oc.prix / 1.8).toFixed(3) + ' le jour ' + oc.passee : '')
  t('devis d\'urgence : exactement +35 % avant choc de marché, 3 jours', (() => { const d = A.devis(rubber(11), 'caoutchouc', 1000, { urgence: true }); return d.ok && d.delai === 3 && Math.abs(d.prixUnit / 1.8 - 1.35) < 1e-9 && d.mode === 'urgence' })())
  t('urgence : moins de jours de rupture que d\'attendre', nRupt(Ru) < nRupt(Ra), nRupt(Ru) + ' j contre ' + nRupt(Ra) + ' j')
  const eu = A.ecart(u).cumul, ea = A.ecart(a).cumul
  t('urgence : surcoût visible dans l\'écart prévu/réalisé, ventilé', eu.parMode.urgence > 0 && ea.parMode.urgence === 0 && eu.nUrg >= 1, 'PPV urgence +' + Math.round(eu.parMode.urgence) + ' €')
  const cu = eu.realise / Math.max(1, eu.prevu), ca = ea.realise / Math.max(1, ea.prevu)
  t('coût réalisé / prévu par kg consommé : l\'urgence coûte plus cher que d\'attendre, et dépasse le prévu', cu > ca && cu > 1.03, 'urgence ' + cu.toFixed(2) + ' / attendre ' + ca.toFixed(2) + ' du prévu')
}

{ // 3. saisonnalité du caoutchouc : creux de février à mai
  const dispos = []
  for (let mo = 0; mo < 12; mo++) { const s = rubber(3, null, mo); dispos.push(A.dispoFour(s, s.fours.caou_local)) }
  const creux = [1, 2, 3, 4].map((i) => dispos[i]), hors = [0, 5, 6, 7, 8, 9, 10, 11].map((i) => dispos[i])
  t('disponibilité du caoutchouc local basse de février à mai', Math.max(...creux) <= 0.4 && creux.every((x) => x < 0.5), creux.map((x) => x.toFixed(2)).join(' '))
  t('disponibilité haute hors creux (janvier, août à décembre >= 0,9)', [0, 7, 8, 9, 10, 11].every((i) => dispos[i] >= 0.9), dispos.map((x) => x.toFixed(1)).join(' '))
  const mars = rubber(3, null, 2), sept = rubber(3, null, 8)
  const dm = A.devis(mars, 'caoutchouc', 5000, { four: 'caou_local' }), ds = A.devis(sept, 'caoutchouc', 5000, { four: 'caou_local' })
  t('en basse saison : délai plus long (>= 18 j contre 10), prix plus haut, livraison partielle', dm.delai >= 18 && ds.delai === 10 && dm.prixUnit > ds.prixUnit * 1.1 && dm.fill < 1 && ds.fill === 1, 'mars ' + dm.delai + ' j, ' + dm.prixUnit.toFixed(2) + ' €, ' + Math.round(dm.fill * 100) + ' % livré ; septembre ' + ds.delai + ' j, ' + ds.prixUnit.toFixed(2) + ' €')
  t('l\'import reste disponible hors saison, à +35 % et 3 jours', (() => { const d = A.devis(mars, 'caoutchouc', 2000, { four: 'caou_import' }); return d.delai === 3 && d.fill === 1 && d.dispo === 1 && d.prime > 0.3 })())
  t('alerte avancée : la basse saison est annoncée le mois d\'avant', (() => { const s = rubber(3, null, 0); tourne(s, 5); return A.alertes(s).some((x) => x.niveau === 'saison') && !A.alertes(rubber(3, null, 7)).some((x) => x.niveau === 'saison') })())
  const lst = A.comparer(mars, 'caoutchouc', 5000)
  t('tableau comparatif : local, contrat (non signé), import, urgence', lst.length === 4 && lst.some((x) => x.ok === false) && lst.filter((x) => x.ok).length === 3)
  t('les ruptures de basse saison arrivent bien plus tôt qu\'en haute saison (même politique, stock de sécurité réduit)', (() => {
    const bas = rubber(3, { secu: CJ * 4, niveau: CJ * 8 }, 1), haut = rubber(3, { secu: CJ * 4, niveau: CJ * 8 }, 8)
    return nRupt(tourne(bas, 80)) > nRupt(tourne(haut, 80))
  })())
}

{ // 4. déterminisme, indépendance
  const run = (seed, f) => { const s = rubber(seed); tourne(s, 120, null, f); return s }
  t('même graine, mêmes décisions : état identique à l\'octet', J(run(5)) === J(run(5)))
  t('graine différente : marché différent', J(run(5).mk) !== J(run(6).mk))
  // le marché ne dépend ni des commandes, ni de la politique, ni de la consommation du joueur
  const x = rubber(9, { auto: false }), y = rubber(9, { politique: 'urgence' }), z = rubber(9)
  tourne(x, 150, { prod: {} }); tourne(y, 150, { prod: { joint: 5000 } }, (s, r, i) => { if (i === 3) A.commander(s, 'caoutchouc', 30000, { four: 'caou_import' }) }); tourne(z, 150)
  t('marché (chocs de prix, pénuries) identique quelles que soient les décisions du joueur', J(x.mk) === J(y.mk) && J(y.mk) === J(z.mk), 'choc final ' + x.mk.caoutchouc.px.toFixed(4))
  t('les flux aléatoires sont distincts de ceux du carnet (même graine)', (() => { const c = K.creer({ seed: 9, demand: { perDay: 2000 }, eco: { price: 8, material: 5.6 } }, { perDay: 2000 }); return c.rs.d !== x.rs.caoutchouc && c.rs.j !== x.rs.caoutchouc })())
  // la demande (Carnet) ne dépend pas de l'approvisionnement, et inversement
  const demandes = (avecAppro, prod) => {
    const c = K.creer({ seed: 9, demand: { perDay: 2000 }, eco: { price: 8, material: 5.6, wage: 120 } }, { perDay: 2000 }), s = A.exempleCaoutchouc({ seed: c.seed })
    for (let i = 0; i < 22 * 6; i++) {
      let p = prod
      if (avecAppro) { const r = A.jour(s, { prod: { joint: prod } }); p = r.fait.joint || 0 }
      K.jour(c, p, { materialPerUnit: 0.7, labor: 8000, other: 3000 })
    }
    return { dem: c.hist.map((m) => m.plannedOrders), mk: s.mk }
  }
  const d1 = demandes(true, 2000), d2 = demandes(false, 1500), d3 = demandes(true, 900)
  t('demande du carnet identique avec ou sans approvisionnement, produisant plus ou moins', J(d1.dem) === J(d2.dem) && J(d2.dem) === J(d3.dem))
  t('marché de l\'appro identique que la production soit à 2000 ou 900 par jour', J(d1.mk) === J(d3.mk))
}

const p0 = () => { const x = A.exemplePlasturgie({ seed: 4 }); tourne(x, 30, { prod: { resine: 3200, piece: 9000 } }); return x }
{ // 5. sauvegarde / rechargement JSON : la suite est identique
  const a = rubber(21, { politique: 'urgence' }); tourne(a, 70)
  const b = copie(a); tourne(a, 90); tourne(b, 90)
  t('état entièrement sérialisable : rechargé puis poursuivi = identique', J(a) === J(b))
  const finis = (o) => o === null || typeof o !== 'object' ? (typeof o !== 'number' || Number.isFinite(o)) : Object.values(o).every(finis)
  t('aucun NaN / Infinity dans les états (JSON fidèle)', finis(a) && finis(p0()) , '')
  const p = A.exemplePlasturgie({ seed: 4 }); tourne(p, 40, { prod: { resine: 3200, piece: 9000 } })
  const q = copie(p); tourne(p, 40, { prod: { resine: 3200, piece: 9000 } }); tourne(q, 40, { prod: { resine: 3200, piece: 9000 } })
  t('idem pour l\'exemple plasturgie (naphta, résine, pièces)', J(p) === J(q))
}

{ // 6. stock de sécurité : évite la rupture mais coûte de la possession
  const essais = {}
  for (const jours of [0, 4, 12, 20]) {
    const s = rubber(5, { secu: CJ * jours }); const R = tourne(s, 264)
    essais[jours] = { rupt: nRupt(R), poss: A.ecart(s).cumul.possession, manque: Object.values(R).reduce((x, r) => x + (r.manque.caoutchouc || 0), 0), stock: A.valeurStocks(s) }
  }
  console.log('     (sécurité en jours -> jours de rupture / possession €) ' + Object.entries(essais).map(([k, v]) => k + ' j : ' + v.rupt + ' / ' + Math.round(v.poss)).join(' ; '))
  t('sans stock de sécurité : des ruptures au creux de récolte', essais[0].rupt >= 20, essais[0].rupt + ' j')
  t('12 jours de sécurité : plus aucune rupture sur l\'année', essais[12].rupt === 0 && essais[20].rupt === 0)
  t('la sécurité évite des jours de rupture (monotone)', essais[0].rupt > essais[4].rupt && essais[4].rupt > essais[12].rupt)
  t('mais elle coûte : possession et stock immobilisé plus élevés', essais[12].poss > essais[0].poss * 1.5 && essais[20].poss > essais[12].poss && essais[12].stock > essais[0].stock)
  t('le stock de sécurité suggéré croît avec le délai et baisse avec la fiabilité', (() => { const s = rubber(1, null, 2); const a = A.suggerer(s, 'caoutchouc', CJ, { four: 'caou_local' }), b = A.suggerer(s, 'caoutchouc', CJ, { four: 'caou_import' }); return a.secu > b.secu && a.pc > b.pc })())
}

{ // 7. délais respectés
  const s = A.exempleCaoutchouc({ seed: 2, startMonth: 8 }) // septembre : disponibilité pleine
  A.reglerStock(s, 'caoutchouc', { auto: false, niveau: CJ * 30 })
  s.fours.caou_local.fiab = 1 // sans retard aléatoire : le délai nominal est exact
  const c = A.commander(s, 'caoutchouc', 10000, { four: 'caou_local' }).commande
  const R = tourne(s, 14)
  const j = R.findIndex((r) => r.receptions.some((x) => x.id === c.id))
  t('une commande de 10 jours arrive exactement le jour 10, pas avant', j === 10 && R.slice(0, 10).every((r) => r.receptions.length === 0), 'jour ' + j)
  t('le prix est figé à la commande (le marché a bougé, pas le prix payé)', R[j].receptions[0].prix === c.prix && R[j].achats === c.livre * c.prix)
  t('payée à la réception, pas à la commande (BFR)', R.slice(0, 10).every((r) => r.achats === 0) && R[10].achats > 0)
  // fiabilité 50 % : jamais plus tôt, parfois plus tard, retard borné
  const u = A.exempleCaoutchouc({ seed: 2, startMonth: 8 }); A.reglerStock(u, 'caoutchouc', { auto: false, niveau: CJ * 30, max: 1e9 }); u.fours.caou_local.fiab = 0.5
  const cs = []; for (let i = 0; i < 40; i++) { const c2 = A.commander(u, 'caoutchouc', 5000, { four: 'caou_local', force: true }).commande; cs.push(c2); A.jour(u, { prod: {} }) }
  const dl = cs.map((c2) => c2.arrivee - c2.passee)
  t('fiabilité 50 % : jamais avant le délai, en retard dans ~la moitié des cas, retard borné', Math.min(...dl) === 10 && dl.filter((x) => x > 10).length >= 10 && dl.filter((x) => x > 10).length <= 30 && Math.max(...dl) <= 10 + 8, 'retards ' + dl.filter((x) => x > 10).length + '/40, max ' + Math.max(...dl))
  t('commande limitée par la place (stock plein : refus)', (() => { const v = rubber(1, { niveau: CJ * 44, max: CJ * 45 }); return A.commander(v, 'caoutchouc', 20000, { four: 'caou_local' }).ok === false })())
}

{ // 8. contrat, intermédiaires, flux
  const s = A.exemplePlasturgie({ seed: 8 })
  t('plasturgie : naphta (matière) et résine (intermédiaire), 3 fournisseurs chacun', s.arts.naphta.type === 'matiere' && s.arts.resine.type === 'intermediaire' && Object.keys(s.fours).length === 6)
  const R = tourne(s, 30, { prod: { resine: 3150, piece: 9000 } })
  const r0 = R[0]
  t('la granuleuse transforme le naphta en résine (1,08 kg par kg), la presse consomme la résine', Math.abs(r0.conso.naphta.qte - 3150 * 1.08) < 1e-6 && Math.abs(r0.conso.resine.qte - 9000 * 0.35) < 1e-6 && Math.abs(r0.fait.resine - 3150) < 1e-6)
  t('conservation : niveau initial + reçu (+ produit) = consommé + niveau final, pour le naphta et la résine', (() => {
    const z = A.exemplePlasturgie({ seed: 8 }), n0 = z.stocks.naphta.niveau, r0 = z.stocks.resine.niveau
    let prod = 0; tourne(z, 30, { prod: { resine: 3150, piece: 9000 } }, (s2, r) => { prod += r.fait.resine || 0 })
    const cn = z.cum.art.naphta, cr = z.cum.art.resine
    return Math.abs(n0 + cn.recu - cn.conso - z.stocks.naphta.niveau) < 1e-6 && Math.abs(r0 + cr.recu + prod - cr.conso - z.stocks.resine.niveau) < 1e-6
  })())
  // intermédiaire : le stock de résine découple la granuleuse de la presse
  const g = A.exemplePlasturgie({ seed: 8 }); A.reglerStock(g, 'resine', { auto: false, niveau: 3150 * 2 })
  const Rg = tourne(g, 6, { prod: { piece: 9000 } })
  t('stock intermédiaire : la presse tourne 2 jours sur le stock de résine, puis s\'arrête faute de granulés', Rg.slice(0, 2).every((r) => r.fait.piece > 8999) && Rg[2].fait.piece === 0 && Rg[2].ruptures.indexOf('resine') >= 0)
  const h = A.exemplePlasturgie({ seed: 8 }); A.reglerStock(h, 'resine', { auto: false, niveau: 0, max: 3150 * 1.5 })
  const Rh = tourne(h, 2, { prod: { resine: 6000 } })
  t('stock aval plein : la granuleuse est bloquée par la place disponible', Rh[0].bloque.resine > 0 && h.stocks.resine.niveau <= 3150 * 1.5 + 1e-6)
  t('le coût de la résine fabriquée hérite du CUMP du naphta (1,08 x 0,62 = 0,67 €/kg)', (() => { const x = A.exemplePlasturgie({ seed: 8 }); A.reglerStock(x, 'resine', { auto: false, niveau: 0 }); A.jour(x, { prod: { resine: 1000 } }); return Math.abs(x.stocks.resine.cump - 0.62 * 1.08) < 1e-9 })())
  const f = A.flux(s, 'resine')
  t('flux : débit lissé, couverture (loi de Little), rotation, en route', f.debit > 0 && f.couverture > 0 && f.rotation > 0 && Math.abs(f.couverture - f.niveau / f.debit) < 1e-9)
  // contrat : prix -8 %, priorité en pénurie, volume ferme payé même sans besoin
  const c = rubber(1, null, 2), d1 = A.devis(c, 'caoutchouc', 5000, { four: 'caou_local' })
  t('contrat non signé : refusé ; une fois signé, prix -8 % sur la référence', A.devis(c, 'caoutchouc', 5000, { four: 'caou_contrat' }).ok === false && (A.signer(c, 'caou_contrat'), Math.abs(A.devis(c, 'caoutchouc', 5000, { four: 'caou_contrat' }).prixUnit - 1.8 * 0.92) < 1e-9))
  const dc = A.devis(c, 'caoutchouc', 5000, { four: 'caou_contrat' })
  t('contrat en basse saison : meilleure disponibilité, délai plus court, prix inférieur au spot', dc.dispo > d1.dispo && dc.delai < d1.delai && dc.prixUnit < d1.prixUnit, 'contrat ' + dc.delai + ' j à ' + dc.prixUnit.toFixed(2) + ' ; spot ' + d1.delai + ' j à ' + d1.prixUnit.toFixed(2))
  const e = rubber(1, { auto: false, niveau: CJ * 5 }, 8); A.signer(e, 'caou_contrat')
  const Re = tourne(e, 44, { prod: {} })
  t('volume ferme payé même sans besoin (take-or-pay), chaque mois', Re.reduce((x, r) => x + r.penalites, 0) > 2 * 0.6 * CJ * 22 * 1.8 * 0.92 * 0.99, 'pénalités ' + Math.round(Re.reduce((x, r) => x + r.penalites, 0)) + ' €')
  // marché de chocs : une pénurie annoncée puis effective (préavis)
  const p = rubber(3, null, 8); let annonce = null
  tourne(p, 264 * 3, null, (s2, r, i) => { if (!annonce && s2.mk.caoutchouc.ev) annonce = { i, ev: copie(s2.mk.caoutchouc.ev) } })
  t('des pénuries aléatoires surviennent, annoncées avec préavis, offre à 30-60 %', !!annonce && annonce.ev.debut - annonce.ev.annonce === 22 && annonce.ev.dispo >= 0.3 && annonce.ev.dispo <= 0.6, annonce ? 'jour ' + annonce.i + ', offre ' + Math.round(annonce.ev.dispo * 100) + ' %, ' + (annonce.ev.fin - annonce.ev.debut) + ' j' : '')
  t('mode difficile (préavis 0) : la pénurie est sans annonce', (() => { const q = A.exempleCaoutchouc({ seed: 3, startMonth: 8, params: { preavis: 0 } }); let a2 = null; tourne(q, 264 * 3, null, (s2) => { if (!a2 && s2.mk.caoutchouc.ev) a2 = copie(s2.mk.caoutchouc.ev) }); return a2 && a2.debut === a2.annonce })())
  const ec = A.ecart(s)
  t('écart prévu/réalisé : prévu = consommation x valeur, réalisé = CUMP consommé', ec.cumul.prevu > 0 && Math.abs(ec.cumul.ecart - (ec.cumul.realise - ec.cumul.prevu)) < 1e-6)
  t('bilan mensuel clos à la fin du 22e jour', s.hist.length === 1 && s.hist[0].nom === 'janvier' && s.m === 1 && A.bilan(s).achats > 0)
}

{ // 9. vue pour l'écran et 3D
  const s = rubber(1, { niveau: CJ * 6 }); tourne(s, 1)
  const v = A.vue(s)[0]
  t('vue : état, niveau, couverture, prochaine livraison, disponibilité du fournisseur', ['ok', 'bas', 'critique', 'rupture', 'surstock'].includes(v.etat) && v.couverture > 0 && v.dispo > 0 && v.remplissage >= 0)
}

console.log('--- Bureau d\'études ---')

{
  const src = fs.readFileSync(dir + 'bureau.js', 'utf8') + fs.readFileSync(dir + 'appro.js', 'utf8')
  t('aucun nom de marque dans l\'assistant IA (pas « Claude »)', !/claude/i.test(src))
  const s = B.creer({}, { seed: 3 }), spec = { nom: 'Boîtier A', cx: 2, cavites: 4, materiau: 'acier' }
  const d0 = B.devis(s, spec), dCao = B.devis(s, spec, { cao: 2 }), dIA = B.devis(s, spec, { ia: true }), dTout = B.devis(s, spec, { cao: 2, ia: true })
  t('CAO 3D + simulation réduit le délai d\'étude et les essais', dCao.delaiEtude < d0.delaiEtude && dCao.essais < d0.essais && dCao.vie > d0.vie, d0.delaiEtude + ' j -> ' + dCao.delaiEtude + ' j')
  t('l\'assistant IA réduit le délai et le coût d\'étude (imputé)', dIA.delaiEtude < d0.delaiEtude * 0.7 && dIA.etudeImputee < d0.etudeImputee * 0.7, d0.delaiEtude + ' j -> ' + dIA.delaiEtude + ' j')
  t('IA : plus de risque de reprise, sauf si la simulation le contient', dIA.risqueReprise > d0.risqueReprise && dTout.risqueReprise < dIA.risqueReprise)
  t('délai total = étude + fabrication + essais', d0.delaiTotal === d0.delaiEtude + d0.delaiFab + d0.delaiEssai && dTout.delaiTotal < d0.delaiTotal)
  const sans = B.creer({}, { seed: 3, equipe: { ingenieur: 1, dessinateur: 0 } })
  t('sans dessinateur : conception impossible', B.concevoir(sans, spec).ok === false && B.devis(sans, spec).bloque === 'aucun dessinateur')
  const gros = B.creer({}, { seed: 3, equipe: { ingenieur: 2, dessinateur: 3 } })
  t('plus de monde : étude plus rapide (plafonnée à 2 ingénieurs et 3 dessinateurs par projet)', B.devis(gros, spec).delaiEtude < d0.delaiEtude * 0.6 && B.devis(B.creer({}, { equipe: { ingenieur: 5, dessinateur: 9 } }), spec).delaiEtude === B.devis(gros, spec).delaiEtude)
}

{ // recrutement, logiciel, IA : délais et coûts
  const s = B.creer({}, { seed: 6 })
  const r = B.recruter(s, 'dessinateur', 2)
  t('recrutement : coût immédiat (cabinet) et arrivée après 22 jours', r.ok && r.cout > 0 && r.arrivee === 22)
  const ev0 = B.effectif(s).dessinateur
  let dep = 0; const evts = []
  for (let i = 0; i < 25; i++) { const x = B.jour(s, {}); dep += x.depenses; x.evenements.forEach((e) => evts.push([i, e])) }
  t('les recrues arrivent au jour 22 avec une compétence entre 0,8 et 1,2', ev0 === 1 && B.effectif(s).dessinateur === 3 && s.equipe.filter((p) => p.id > 2).every((p) => p.competence >= 0.8 && p.competence <= 1.2) && evts.some(([i]) => i === 22), J(s.equipe.map((p) => p.competence)))
  t('les dépenses du jour incluent salaires, licences et décisions (recrutement)', dep > r.cout && dep < r.cout + 25 * (2 * 4600 + 3 * 3700) / 22 * 1.5)
  const c = B.acheterCAO(s, 2), ia = B.activerIA(s)
  t('CAO 3D + simulation : achat payé, formation de 10 jours avant effet', c.ok && c.cout === 75000 && B.caoNiveau(s) === 0)
  for (let i = 0; i < 11; i++) B.jour(s, {})
  t('après la formation, le niveau est actif ; l\'IA l\'est après 5 jours', B.caoNiveau(s) === 2 && B.iaActive(s) && B.etat(s).cao.indexOf('simulation') > 0 && ia.cout === 30000)
  t('licences mensuelles par poste (CAO + assistant IA)', B.etat(s).coutMensuel.licences === s.equipe.length * (1500 + 900))
  t('on ne rachète pas un niveau déjà acquis', B.acheterCAO(s, 1).ok === false && B.activerIA(s).ok === false)
  const l = B.licencier(s, 'dessinateur', 1)
  t('licenciement : indemnité en mois de salaire', l.ok && l.cout > 1.4 * 3000)
}

{ // conception → moule, usure, entretien, changement de série
  const s = B.creer({}, { seed: 3 }), spec = { nom: 'Boîtier A', cx: 2, cavites: 4, materiau: 'acier' }
  const dv = B.devis(s, spec), c = B.concevoir(s, spec)
  t('concevoir lance un projet ; le moule est « en conception » avec son coût et sa vie', c.ok && s.moules.M1.etat === 'conception' && s.moules.M1.vie === 500000 && B.references(s) === 0)
  let dep = 0, j = 0, livre = null
  for (; j < 200 && !livre; j++) { const r = B.jour(s, {}); dep += r.depenses; if (r.livres.length) livre = j }
  t('moule livré en stock après étude + fabrication + essais (reprise éventuelle +25 % d\'étude)', livre != null && livre >= dv.delaiTotal - 1 && livre <= dv.delaiTotal - 1 + 14 && s.moules.M1.etat === 'stock' && B.references(s) === 1, 'prévu ' + dv.delaiTotal + ' j, livré jour ' + livre)
  t('l\'outillage est payé : acompte 40 % puis solde ; le coût total du moule est décaissé exactement', Math.abs(s.mois.outillage + s.mois.essais + s.hist.reduce((x, h) => x + h.outillage + h.essais, 0) - s.moules.M1.cout) < 1e-6)
  t('la reprise de conception est tirée de la graine : insensible aux autres décisions (recrutement)', (() => { const a = B.creer({}, { seed: 3 }), b = B.creer({}, { seed: 3 }); B.recruter(b, 'ingenieur', 1); B.jour(b, {}); const x = [], y = []; for (let i = 0; i < 80; i++) { x.push(B.concevoir(a, spec).projet.reprise); y.push(B.concevoir(b, spec).projet.reprise) } return J(x) === J(y) && x.some((v) => v) && x.some((v) => !v) })())
  // usure
  const m = s.moules.M1, mon = B.monter(s, 'M1')
  t('monter un moule : changement de série, 4 h perdues sur une presse standard', mon.ok && mon.heures === 4 && m.etat === 'monte')
  B.jour(s, { pieces: { M1: 4 * 100000 } }) // 100 000 coups
  const e1 = B.etatDesMoules(s)[0]
  t('usure : coups = pièces / empreintes ; reste de vie au rythme d\'usure actuel', e1.coups === 100000 && Math.abs(e1.usure - 0.2) < 1e-9 && e1.resteCoups === Math.round(400000 / 1.5), JSON.stringify({ coups: e1.coups, usure: e1.usure }))
  t('entretien dû après 10 % de la vie : rebut en hausse, usure x1,5', e1.entretienDu === true && e1.rebut > m.rebutBase)
  const avant = m.eq; B.jour(s, { pieces: { M1: 4 * 1000 } })
  t('entretien en retard : usure accélérée x1,5', Math.abs(m.eq - avant - 1500) < 1e-6)
  t('entretenir exige un moule démonté', B.entretenir(s, 'M1').ok === false)
  B.demonter(s); const ent = B.entretenir(s, 'M1')
  t('entretien : coût 5 % du moule, immobilisation 2 jours, compteur remis à zéro', ent.ok && Math.abs(ent.cout - m.cout * 0.05) < 1e-6 && m.etat === 'maintenance' && m.depuisEntretien === 0)
  B.jour(s, {}); B.jour(s, {})
  t('après l\'entretien, le moule revient en stock', m.etat === 'stock' && !B.etatDesMoules(s)[0].entretienDu)
  // fin de vie
  B.monter(s, 'M1')
  let hs = false
  for (let i = 0; i < 60 && !hs; i++) { if (B.etatDesMoules(s)[0].entretienDu) { B.demonter(s); B.entretenir(s, 'M1'); B.jour(s, {}); B.jour(s, {}); B.monter(s, 'M1') } const r = B.jour(s, { pieces: { M1: 4 * 60000 } }); hs = r.mouleHS.length > 0 }
  t('fin de vie : le moule passe hors service et libère la presse', hs && m.etat === 'hs' && s.presses.p1.moule === null && B.monter(s, 'M1').ok === false)
  t('rebut croît avec l\'usure avancée', (() => { const x = B.creer({}, { seed: 1 }); B.concevoir(x, spec); x.moules.M1.etat = 'stock'; x.moules.M1.vie = 1000; const r0 = B.rebut(x, 'M1'); x.moules.M1.eq = 900; x.moules.M1.depuisEntretien = 0; return B.rebut(x, 'M1') > r0 + 0.02 })())
  // changement de série et capacité de presse
  const p = B.creer({}, { seed: 1 })
  const std = B.capacitePresse(p, 'p1', { changementsParJour: 1 })
  B.reglerPresse(p, 'p1', { chgt: 2 })
  const rap = B.capacitePresse(p, 'p1', { changementsParJour: 1 })
  t('changement de série : 1 par jour coûte 25 % de capacité (4 h sur 16 h) ; le changement rapide niveau 2 n\'en coûte que ~4 %', Math.abs(std.mult - 0.75) < 1e-9 && rap.mult > 0.95 && rap.heuresParChangement < 1, std.mult.toFixed(2) + ' -> ' + rap.mult.toFixed(3))
  t('plus de références à changer : la capacité baisse, et la série minimale monte avec la durée du changement', B.capacitePresse(p, 'p1', { changementsParJour: 3 }).mult < rap.mult && (() => { B.reglerPresse(p, 'p1', { chgt: 0 }); const a = B.serieMin(p, 'p1'); B.reglerPresse(p, 'p1', { chgt: 2 }); return a > B.serieMin(p, 'p1') * 5 })())
}

{ // sérialisation et déterminisme du bureau
  const mk = () => { const s = B.creer({}, { seed: 12 }); B.concevoir(s, { nom: 'A', cx: 3, cavites: 8, materiau: 'trempe' }); B.recruter(s, 'ingenieur', 1); B.activerIA(s); return s }
  const a = mk(); for (let i = 0; i < 70; i++) B.jour(a, {})
  const b = copie(a); for (let i = 0; i < 90; i++) { B.jour(a, {}); B.jour(b, {}) }
  t('bureau : état JSON rechargé puis poursuivi = identique', J(a) === J(b))
  const c = mk(), d = mk(); for (let i = 0; i < 160; i++) { B.jour(c, {}); B.jour(d, {}) }
  t('bureau : déterminisme par graine', J(c) === J(d))
}

console.log(ok ? 'TOUT OK' : 'ÉCHEC'); process.exit(ok ? 0 : 1)
