// Tests des parties pures de juice.js (compteurs, onde, seuils, alertes, nappe, plafond sonore). Sous Node : node test_juice.mjs
import fs from 'fs'
globalThis.FactorySkill = {}
new Function(fs.readFileSync(new URL('./engine/runtime/juice.js', import.meta.url).pathname, 'utf8'))()
const J = globalThis.FactorySkill.Juice
let ok = true
const t = (n, c, x) => { console.log((c ? 'OK  ' : 'KO  ') + n, x ?? ''); if (!c) ok = false }
t('chargement sous Node sans DOM ni three.js', !!J && typeof J.makeMeter === 'function')

/* ---- ordre du flux : une branche qui se rejoint */
const st = [{ id: 'a', after: [] }, { id: 'b', after: ['a'] }, { id: 'c', after: ['a'] }, { id: 'd', after: ['b', 'c'] }, { id: 'e', after: ['d'] }]
const fo = J.flowOrder(st), depth = Object.fromEntries(fo.map((x) => [x.id, x.depth]))
t('flowOrder : profondeurs du flux', depth.a === 0 && depth.b === 1 && depth.c === 1 && depth.d === 2 && depth.e === 3, JSON.stringify(depth))
t('flowOrder : ordre croissant', fo.map((x) => x.id).join('') === 'abcde')
t('flowOrder : tolère une référence inconnue et un cycle', J.flowOrder([{ id: 'x', after: ['zz'] }, { id: 'y', after: ['z'] }, { id: 'z', after: ['y'] }]).length === 3)

/* ---- hauteur du tintement : monotone avec le gain, bornée */
let mono = true, prev = 0
for (let g = -0.2; g <= 1; g += 0.01) { const p = J.pitchForGain(g).hz; if (p < prev - 1e-9) mono = false; prev = p }
t('pitchForGain : monotone et bornée', mono && J.pitchForGain(-1).hz === J.pitchForGain(0).hz && J.pitchForGain(5).hz === J.pitchForGain(0.6).hz && J.pitchForGain(5).hz < 2000, J.pitchForGain(0.05).hz.toFixed(0) + ' -> ' + J.pitchForGain(0.5).hz.toFixed(0) + ' Hz')
t('pitchForGain : NaN toléré', Number.isFinite(J.pitchForGain(NaN).hz))
const a1 = J.arpeggio(0.05, 4), a2 = J.arpeggio(0.5, 4)
t('arpeggio : ascendant, plus haut quand le gain est plus grand', a1.every((v, i) => i === 0 || v > a1[i - 1]) && a2[0] > a1[0] && a1.length === 4 && a2.length === 4, a1.map(Math.round) + ' / ' + a2.map(Math.round))
t('arpeggio : jamais plus de 5 notes', J.arpeggio(0.3, 99).length === 5 && J.arpeggio(0.3, 0).length === 1)

/* ---- livraison prévue */
t('serviceForecast : plafonné à 100 %, 0 si rien', J.serviceForecast(1200, 1000) === 1 && J.serviceForecast(500, 1000) === 0.5 && J.serviceForecast(0, 1000) === 0 && J.serviceForecast(10, 0) === 1)

/* ---- compteur : défilement, fantôme, delta ~3 s, épisode prolongé */
const m = J.makeMeter({ eps: 0.5 })
t('compteur : première valeur sans animation', m.set(1000, 0) === false && m.view(0).value === 1000 && m.view(0).ghost === null)
t('compteur : petit bruit ignoré', m.set(1000.4, 10) === false)
t('compteur : un changement est signalé', m.set(1200, 100) === true)
let v0 = m.view(100), vmid = m.view(100 + 450), vend = m.view(100 + 900)
t('compteur : défile de 1000 vers 1200', v0.value === 1000 && vmid.value > 1000 && vmid.value < 1200 && Math.abs(vend.value - 1200) < 1e-9, vmid.value.toFixed(1))
t('compteur : fantôme = ancienne valeur, delta = +200', vmid.ghost === 1000 && vmid.delta === 200 && vmid.active)
t('compteur : défilement monotone', (() => { let p = 0, good = true; for (let x = 100; x <= 1000; x += 25) { const y = m.view(x).value; if (y < p - 1e-9) good = false; p = y } return good })())
t('compteur : delta visible ~3 s puis disparaît', m.view(100 + 2900).active && !m.view(100 + 3001).active && m.view(100 + 3100).ghost === null && m.view(100 + 3100).delta === 0)
// pendant l'épisode : nouveau changement -> le fantôme reste la valeur d'avant l'épisode, delta cumulé, délai prolongé
m.set(1500, 1000 + 3200); m.set(1400, 1000 + 3200 + 1000)
const vv = m.view(1000 + 3200 + 1500)
t('compteur : épisode prolongé, delta cumulé depuis la valeur d’avant', vv.ghost === 1200 && vv.delta === 200 && vv.active, 'ghost ' + vv.ghost + ' delta ' + vv.delta)
t('compteur : retour au point de départ -> delta nul', (() => { const q = J.makeMeter({}); q.set(10, 0); q.set(20, 5); q.set(10, 6); return q.view(7).delta === 0 })())
t('compteur : valeur NaN ignorée', m.set(NaN, 9e9) === false)
const mz = J.makeMeter({ tween: 0 }); mz.set(1, 0); mz.set(5, 1)
t('compteur : tween 0 = instantané', mz.view(1).value === 5)

/* ---- onde : seuils */
let s = J.waveStep(null, { out: 1000, bn: 'a' }); const first = s
t('onde : premier appel = référence, pas d’onde', !s.fire && s.state.ref === 1000)
s = J.waveStep(s.state, { out: 1040, bn: 'a' })
t('onde : +4 % sans changement de goulot -> rien', !s.fire && s.state.ref === 1000, s.gain.toFixed(3))
s = J.waveStep(s.state, { out: 1060, bn: 'a' })
t('onde : +6 % cumulés -> onde, référence relevée', s.fire && Math.abs(s.gain - 0.06) < 1e-9 && s.state.ref === 1060)
s = J.waveStep(first.state, { out: 1010, bn: 'b' })
t('onde : le goulot saute (+1 %) -> onde', s.fire && s.bnChanged && s.state.bn === 'b')
s = J.waveStep(first.state, { out: 1002, bn: 'b' })
t('onde : goulot change mais gain négligeable (+0,2 %) -> rien', !s.fire && s.bnChanged)
s = J.waveStep(first.state, { out: 900, bn: 'b' })
t('onde : goulot change et le débit baisse -> pas de fête', !s.fire && s.state.ref === 900)
s = J.waveStep(s.state, { out: 990, bn: 'b' })
t('onde : après une baisse, la remontée compte (+10 %)', s.fire, s.gain.toFixed(3))
t('onde : bn inconnu (null) conserve l’ancien', J.waveStep({ ref: 10, bn: 'a' }, { out: 10, bn: null }).state.bn === 'a')

/* ---- seuils de fin de mois */
const mois = (service, result, backlogEnd, name = 'mars') => ({ service, result, backlogEnd, name })
t('seuil : rien si mois moyen', J.milestones([mois(0.9, 1000, 500), mois(0.92, 900, 300)]).length === 0)
t('seuil : 100 % livré', J.milestones([mois(0.9, 1000, 500), mois(1, 900, 300)]).map((x) => x.kind).join() === 'service')
t('seuil : 99,6 % compte, 99 % non', J.milestones([mois(0.996, 0, 9)]).length === 1 && J.milestones([mois(0.99, 0, 9)]).length === 0)
t('seuil : record de résultat (strictement supérieur, positif)', J.milestones([mois(0.9, 1000, 5), mois(0.9, 1500, 5)]).some((x) => x.kind === 'record') && !J.milestones([mois(0.9, 1500, 5), mois(0.9, 1500, 5)]).some((x) => x.kind === 'record') && !J.milestones([mois(0.9, -500, 5), mois(0.9, -100, 5)]).some((x) => x.kind === 'record'))
t('seuil : pas de record au tout premier mois', !J.milestones([mois(0.9, 5000, 5)]).some((x) => x.kind === 'record'))
t('seuil : première fois sans retard', J.milestones([mois(0.9, 1, 400), mois(0.95, 1, 0.2)]).some((x) => x.kind === 'noLate'))
t('seuil : pas deux fois « première fois »', !J.milestones([mois(0.9, 1, 0), mois(0.95, 1, 0)]).some((x) => x.kind === 'noLate'))
const multi = J.milestones([mois(0.9, 1000, 400), mois(1, 2000, 0, 'avril')])
t('seuil : trois seuils d’un coup, textes en français', multi.length === 3 && multi[0].sub.startsWith('Avril') && multi.every((x) => x.title && x.sub), multi.map((x) => x.title).join(' | '))
t('seuil : historique vide', J.milestones([]).length === 0 && J.milestones(null).length === 0)

/* ---- alertes : courtes, jamais en boucle */
let g = J.makeAlertGate()
t('alerte : état déjà mauvais au départ -> silence', g.feed('m1', { down: true, starve: 0 }, 0) === null)
t('alerte : tant que la machine ne revient pas à la normale -> silence', g.feed('m1', { down: true, starve: 0 }, 100) === null)
g = J.makeAlertGate()
g.feed('m1', { down: false, starve: 0 }, 0)
t('alerte : une panne déclenche une fois', g.feed('m1', { down: true, starve: 0 }, 1) === 'down')
let n = 0; for (let k = 2; k < 600; k++) if (g.feed('m1', { down: true, starve: 0 }, k)) n++
t('alerte : pas répétée en boucle pendant une panne longue (600 s)', n === 0)
g.feed('m1', { down: false, starve: 0 }, 700)
t('alerte : réarmée après retour à la normale (délai de la machine écoulé)', g.feed('m1', { down: true, starve: 0 }, 701) === 'down')
g = J.makeAlertGate(); g.feed('m1', { down: false, starve: 0 }, 0); g.feed('m1', { down: true, starve: 0 }, 1); g.feed('m1', { down: false, starve: 0 }, 5)
t('alerte : une panne qui revient 15 s plus tard n’alerte pas encore (délai par machine), puis alerte', g.feed('m1', { down: true, starve: 0 }, 20) === null && g.feed('m1', { down: true, starve: 0 }, 60) === null && (g.feed('m1', { down: false, starve: 0 }, 61), g.feed('m1', { down: true, starve: 0 }, 62) === 'down'))
g = J.makeAlertGate(); g.feed('m1', { down: false, starve: 0 }, 0); g.feed('m2', { down: false, starve: 0 }, 0)
const k1 = g.feed('m1', { down: true, starve: 0 }, 10), k2 = g.feed('m2', { down: false, starve: 0.95 }, 12)
t('alerte : écart minimal entre deux alertes de machines différentes', k1 === 'down' && k2 === null)
t('alerte : un épisode étouffé par l’écart n’est pas rejoué plus tard (périmé)', g.feed('m2', { down: false, starve: 0.95 }, 17) === null)
g.feed('m2', { down: false, starve: 0.1 }, 18)
t('alerte : la machine affamée alerte au prochain épisode', g.feed('m2', { down: false, starve: 0.95 }, 30) === 'starved')
t('alerte : zone intermédiaire (0,5 .. 0,9) n’alerte pas et ne réarme pas', (() => { const q = J.makeAlertGate(); q.feed('x', { down: false, starve: 0.1 }, 0); return q.feed('x', { down: false, starve: 0.7 }, 50) === null })())
t('alerte : durée sonore et visuelle plafonnée à 2 s', J.CFG.ALERT_MAX_S <= 2 && J.envLen(J.ENV.alert) < J.CFG.ALERT_MAX_S)

/* ---- nappe sonore */
const p0 = J.droneParams({ active: 0, total: 10, util: 0, down: 0 }), p5 = J.droneParams({ active: 5, total: 10, util: 0.5, down: 0 }), p9 = J.droneParams({ active: 9, total: 10, util: 0.9, down: 0 })
t('nappe : une couche par machine active', p0.layers === 0 && p5.layers === 5 && p9.layers === 9)
t('nappe : couches plafonnées', J.droneParams({ active: 99, util: 1 }).layers === J.CFG.MAX_LAYERS)
t('nappe : le tempo suit l’utilisation', p0.tempo < p5.tempo && p5.tempo < p9.tempo, p0.tempo.toFixed(2) + ' < ' + p5.tempo.toFixed(2) + ' < ' + p9.tempo.toFixed(2) + ' Hz')
const pc = J.droneParams({ active: 9, total: 10, util: 0.9, down: 1 }), pc3 = J.droneParams({ active: 7, total: 10, util: 0.9, down: 3 })
t('nappe : se fissure quand une machine cale (désaccord, son plus sourd, craquements)', pc.crack > 0 && p9.crack === 0 && pc.detune > p9.detune && pc.cutoff < p9.cutoff && pc3.crack > pc.crack && pc3.crack <= 1)
t('nappe : valeurs bornées même avec des entrées absurdes', (() => { const q = J.droneParams({ active: -3, util: 7, down: -2 }); return q.layers === 0 && q.tempo <= 4 && q.crack === 0 })())
let sum = 0; for (let i = 0; i < 12; i++) sum += J.layerGain(i, 12) ** 2
let sumFew = 0; for (let i = 0; i < 2; i++) sumFew += J.layerGain(i, 2) ** 2
t('nappe : l’énergie totale reste bornée quand les couches s’ajoutent', sum < 1.01 && sumFew < 1.01 && J.layerGain(5, 5) === 0, sum.toFixed(2))

/* ---- volume plafonné, muet */
let capOk = true; for (let i = -1; i <= 3; i += 0.05) if (J.masterGain(i, false) > J.CFG.MASTER_CAP + 1e-12 || J.masterGain(i, false) < 0) capOk = false
t('volume : jamais au-dessus du plafond', capOk && J.masterGain(1, false) === J.CFG.MASTER_CAP && J.CFG.MASTER_CAP <= 0.35)
t('volume : muet = 0, intensité 0 = 0, monotone', J.masterGain(1, true) === 0 && J.masterGain(0, false) === 0 && J.masterGain(0.5, false) < J.masterGain(0.8, false))
t('volume : NaN toléré', J.masterGain(NaN, false) === 0)

/* ---- enveloppes */
const E = J.ENV.chime
t('enveloppe : part de 0, pic à 1, retombe à ~0', J.envAt(E, 0) === 0 && J.envAt(E, E[1][0]) === 1 && J.envAt(E, 99) < 0.001 && J.envAt(E, 0.003) > 0 && J.envAt(E, 0.003) < 1)
t('enveloppes : toutes finissent sous 2 s', Object.values(J.ENV).every((e) => J.envLen(e) < 2))

/* ---- réglages mémorisés */
t('réglages : valeurs par défaut sûres', J.sanitizePrefs(null).intensity === J.CFG.DEFAULT_INTENSITY && !J.sanitizePrefs(undefined).muted)
t('réglages : bornés 0..1, junk toléré', J.sanitizePrefs({ intensity: 5 }).intensity === 1 && J.sanitizePrefs({ intensity: -2 }).intensity === 0 && J.sanitizePrefs({ intensity: 'abc' }).intensity === J.CFG.DEFAULT_INTENSITY && J.sanitizePrefs({ muted: 1 }).muted === true && J.sanitizePrefs('x').intensity === J.CFG.DEFAULT_INTENSITY)

console.log(ok ? 'TOUT OK' : 'ÉCHEC'); process.exit(ok ? 0 : 1)
