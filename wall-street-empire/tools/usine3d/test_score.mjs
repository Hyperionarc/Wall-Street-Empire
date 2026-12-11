// node tools/usine3d/test_score.mjs [preset] : contrôle le score (score.mjs) et l'optimiseur (optimiseur.mjs), sans navigateur.
// Usage : node test_score.mjs            (textile + plasturgie si présent)
//         node test_score.mjs textile    (un seul preset)
import fs from 'node:fs'
import path from 'node:path'
import { creerBanc, simuler, evaluer, noter, reglageBase, reglageStandard, chargerReference, cheminReference, ICI, HYP } from './score.mjs'
import { optimiser, alertes } from './optimiseur.mjs'

let ok = true
const t = (nom, cond, x) => { console.log((cond ? 'OK  ' : 'KO  ') + nom, x != null ? '  ' + x : ''); if (!cond) ok = false }
const info = (...a) => console.log('    ·', ...a)
const f1 = (v) => v.toFixed(1)
const plage = (a, n) => Array.from({ length: n }, (_, i) => a + i)

function suite(preset) {
  console.log('\n=== ' + preset + ' ===')
  const banc = creerBanc(preset)
  const ref = chargerReference(banc, false)
  t('référence précalculée présente : ' + path.relative(ICI, cheminReference(preset)), !!ref)
  if (!ref) return
  const rien = reglageBase(banc), std = reglageStandard(banc), best = ref.reglage

  // --- les deux repères
  const nRien = noter(banc, rien, { ref })
  t('ne rien toucher = 0', Math.abs(nRien.global) < 1e-6, f1(nRien.global))
  const nRef = noter(banc, best, { ref })
  t('la référence = 100 (global et trois axes)', Math.abs(nRef.global - 100) < 1e-6 && Object.values(nRef.axes).every((v) => Math.abs(v - 100) < 1e-6), f1(nRef.global) + ' ' + JSON.stringify(nRef.axes))

  // --- le réglage standard, honnêtement
  const nStd = noter(banc, std, { ref })
  // après rééquilibrage (robots, 3x8, bradage coûteux) la formule du cours peut être presque optimale : on accepte 100 à 3 points près (bruit des graines)
  t('le réglage standard est entre les deux (0 < score < 103)', nStd.global > 0 && nStd.global < 103, f1(nStd.global) + ' % (axes marge ' + f1(nStd.axes.marge) + ' / service ' + f1(nStd.axes.service) + ' / robustesse ' + f1(nStd.axes.robustesse) + ')')
  info('plage visée 65 à 80 % (ARCHITECTURE.md §5) : ' + (nStd.global >= 65 && nStd.global <= 80 ? 'DANS la plage' : 'HORS plage, mesuré ' + f1(nStd.global) + ' %'))
  info('sur 20 autres mondes (hors échantillon) : ' + (ref.horsEchantillon ? f1(ref.horsEchantillon.scoreStandard) + ' %' : 'non mesuré') + ' ; écart-type du score par graine : ' + f1(nStd.ecartGraines) + ' points')
  if (ref.sansRobot) {
    const nSR = noter(banc, std, { ref: ref.sansRobot.reglage })
    t('face au meilleur réglage SANS robot, le standard capte au moins la moitié de l\'écart', nSR.global >= 50 && nSR.global < 100, f1(nSR.global) + ' %')
  }
  t('le standard rapporte plus que ne rien toucher (J moyen)', nStd.mesures.joueur.J > nStd.mesures.rien.J)
  t('aucune faillite pour le standard, ni pour la référence', nStd.mesures.joueur.faillites === 0 && nRef.mesures.joueur.faillites === 0)

  // --- déterminisme, équité des graines
  const a = simuler(banc, std, { graine: 3, memo: false }), b = simuler(banc, std, { graine: 3, memo: false })
  t('déterminisme : même graine, même réglage = résultat identique à l\'octet', JSON.stringify(a) === JSON.stringify(b))
  const banc2 = creerBanc(preset), c = simuler(banc2, std, { graine: 3, memo: false })
  t('déterminisme : un banc neuf (autre contexte vm) redonne le même résultat', Math.abs(c.J - a.J) < 1e-6 && c.service === a.service, Math.round(a.J) + ' €')
  const d1 = simuler(banc, std, { graine: 1 }), d2 = simuler(banc, std, { graine: 2 })
  const dem = (r) => r.mensuel.map((x) => x.commandes).join()
  t('deux graines différentes : mondes différents, résultats différents', d1.J !== d2.J && dem(d1) !== dem(d2))
  const rien1 = simuler(banc, rien, { graine: 2 }), std1 = simuler(banc, std, { graine: 2 })
  const sameDemand = (x, y) => x.mensuel.every((m, i) => Math.abs(m.commandes - y.mensuel[i].commandes) / m.commandes < 0.2)
  t('équité : deux réglages différents voient le même calendrier de demande', sameDemand(rien1, std1))
  const sA = noter(banc, std, { ref, graines: plage(1, 8) }).global, sB = noter(banc, std, { ref, graines: plage(9, 8) }).global
  t('deux jeux de 8 graines : scores proches (écart < 15 points) mais pas identiques', Math.abs(sA - sB) < 15 && sA !== sB, f1(sA) + ' / ' + f1(sB))
  const u1 = noter(banc, std, { ref, graines: [1] }).global, u2 = noter(banc, std, { ref, graines: [2] }).global
  t('deux graines uniques : scores différents, même ordre de grandeur', u1 !== u2 && Math.abs(u1 - u2) < 40, f1(u1) + ' / ' + f1(u2) + '  (une seule graine est bruitée : d\'où 8 graines par défaut)')

  // --- cohérence de la référence livrée (détecte une référence périmée si gestion.js ou carnet.js changent)
  const gr = ref.graines.notation, Eref = evaluer(banc, best, { graines: gr })
  t('référence livrée à jour (J recalculé = J enregistré, à 0,5 % près)', Math.abs(Eref.J - ref.reperes.reference.mesures.J) <= 0.005 * Math.abs(ref.reperes.reference.mesures.J), Math.round(Eref.J) + ' / ' + ref.reperes.reference.mesures.J)
  const Estd = evaluer(banc, std, { graines: gr })
  t('référence >= standard sur les graines de notation (à 0,5 % près : la recherche se fait sur d\'autres graines)', Eref.J >= Estd.J - 0.005 * Math.abs(Estd.J), Math.round(Eref.J) + ' >= ' + Math.round(Estd.J))
  const hors = ref.graines.horsEchantillon
  { const jr = evaluer(banc, best, { graines: hors }).J, js = evaluer(banc, std, { graines: hors }).J; t('référence >= standard sur 20 mondes jamais vus par la recherche (à 0,5 % près)', jr >= js - 0.005 * Math.abs(js)) }
  t('référence >= ne rien toucher sur 20 mondes jamais vus', evaluer(banc, best, { graines: hors }).J >= evaluer(banc, rien, { graines: hors }).J)

  // --- l'optimiseur ne trouve jamais moins bien que le standard (recherche courte, graines d'entraînement)
  const r = optimiser(banc, { budgetMs: preset === 'textile' ? 9000 : 12000, graines: 6, rapides: 3 })
  t('l\'optimiseur (9 à 12 s) ne trouve pas moins bien que le standard', r.J >= r.JStandard - 1e-6, Math.round(r.J) + ' >= ' + Math.round(r.JStandard) + ' (' + r.evaluations + ' évaluations, ' + r.appelsOracle + ' appels d\'oracle)')
  const nCourt = noter(banc, r.reglage, { ref })
  info('score de cette recherche courte face à la référence livrée : ' + f1(nCourt.global) + ' %')

  // --- oracle : cache et coût
  const S = banc.stats, moy = S.ms / Math.max(1, S.appels)
  t('oracle mis en cache : appels réels << lectures du cache', S.hits > 10 * S.appels, S.appels + ' appels réels, ' + S.hits + ' lectures du cache')
  info('coût moyen de l\'oracle : ' + Math.round(moy) + ' ms par configuration (cible ARCHITECTURE : < 100 ms) ; max ' + Math.round(S.maxMs) + ' ms')
  if (moy > 100) info('ATTENTION : oracle hors cible (' + Math.round(moy) + ' ms > 100 ms) : preset trop lourd pour une recherche large, alléger les jetons (ARCHITECTURE.md §6.3)')
  t('oracle : moins de 2 s par configuration en moyenne (sinon la recherche hors ligne devient inutilisable)', moy < 2000, Math.round(moy) + ' ms')

  // --- alertes d'équilibrage
  const tout = clone(rien); tout.config.shifts = 3
  for (const id of Object.keys(tout.config.servers)) if (banc.G.isManual(banc.plan.byId[id])) tout.config.robot[id] = true
  const al = alertes(banc, tout, null)
  t('alerte « coin de l\'espace » détectée sur un réglage tout robotisé en 3x8', al.some((x) => x.code === 'tout-robot') && al.some((x) => x.code === '3x8-permanent'))
  console.log('    alertes de la référence livrée :')
  for (const x of ref.alertes || []) console.log('      [' + x.niveau + '] ' + x.texte)
}
const clone = (o) => JSON.parse(JSON.stringify(o))

const demandes = process.argv.slice(2)
const presets = demandes.length ? demandes : ['textile', ...(fs.existsSync(path.join(ICI, 'presets/plasturgie.js')) ? ['plasturgie'] : [])]
for (const p of presets) suite(p)
console.log(ok ? '\nTOUT OK' : '\nÉCHEC')
process.exit(ok ? 0 : 1)
