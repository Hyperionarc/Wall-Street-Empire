// node tools/usine3d/test_appro_ui.mjs : parties pures de l'interface Achats / Bureau d'études (formats, jauges, courbes, couleurs, effets des logiciels)
import fs from 'fs'
globalThis.FactorySkill = {}
const dir = new URL('./engine/runtime/', import.meta.url).pathname
const charge = (f) => new Function(fs.readFileSync(dir + f, 'utf8'))()
charge('carnet.js'); charge('appro.js'); charge('bureau.js'); charge('appro_ui.js')
const FS = globalThis.FactorySkill, U = FS.ApproUI, A = FS.Appro, B = FS.Bureau
let ok = true; const t = (n, c, x) => { console.log((c ? 'OK  ' : 'KO  ') + n, x ?? ''); if (!c) ok = false }
const sp = (s) => String(s).replace(/[  ]/g, ' ') // espaces insécables des formats français -> espace normal

console.log('--- Interface Achats / Bureau : parties pures ---')
t('sous Node, pas de DOM : l\'interface n\'est pas montée, mount absent', typeof U.mount === 'undefined' && typeof U.jauge === 'function')

// formats
t('fmtN : séparateur de milliers français, arrondi, valeurs absentes', sp(U.fmtN(12345.6)) === '12 346' && U.fmtN(null) === '—' && U.fmtN(NaN) === '—' && U.fmtN(-0.2) === '0')
t('fmtDec : virgule décimale, pas de « −0 »', U.fmtDec(3.14159, 2) === '3,14' && U.fmtDec(-0.001, 1) === '0,0' && U.fmtDec(2) === '2,0')
t('fmtEur : signe moins typographique et symbole €', sp(U.fmtEur(-1500)) === '−1 500 €' && sp(U.fmtEur(0.4)) === '0 €' && sp(U.fmtEur(75000)) === '75 000 €')
t('fmtPrix : 2 décimales sous 10 €, 1 au-dessus', U.fmtPrix(0.62) === '0,62 €' && U.fmtPrix(12.34) === '12,3 €')
t('fmtPct / fmtPctSigne', U.fmtPct(0.254) === '25 %' && U.fmtPct(0.254, 1) === '25,4 %' && U.fmtPctSigne(0.08) === '+8 %' && U.fmtPctSigne(-0.35) === '−35 %' && U.fmtPctSigne(0) === '+0 %')
t('fmtSigne', sp(U.fmtSigne(-1200, U.fmtEur)) === '−1 200 €' && sp(U.fmtSigne(50, U.fmtEur)) === '+50 €')
t('fmtJours : décimale sous 10 jours', U.fmtJours(3.94) === '3,9 j' && U.fmtJours(22.4) === '22 j' && U.fmtJours(null) === '—')
t('echeance en français', U.echeance(0) === 'aujourd’hui' && U.echeance(1) === 'demain' && U.echeance(6) === 'dans 6 j')
t('esc neutralise le HTML', U.esc('<a href="x">&') === '&lt;a href=&quot;x&quot;&gt;&amp;')

// jauge : état -> couleur, repères
{
  const base = { niveau: 20000, max: 80000, pc: 30000, secu: 6000, etat: 'ok' }
  const j = U.jauge(base)
  t('jauge : remplissage = niveau / capacité, repères aux bonnes positions', Math.abs(j.fill - 0.25) < 1e-9 && Math.abs(j.pc - 0.375) < 1e-9 && Math.abs(j.secu - 0.075) < 1e-9 && Math.abs(j.max - 1) < 1e-9, JSON.stringify(j))
  t('jauge : classe de couleur = état', ['ok', 'bas', 'critique', 'rupture', 'surstock'].every((e) => U.jauge(Object.assign({}, base, { etat: e })).cls === e))
  const sur = U.jauge({ niveau: 100000, max: 80000, pc: 30000, secu: 6000, etat: 'surstock' })
  t('jauge : surstock = barre pleine et capacité repérée avant la fin', sur.fill === 1 && sur.max < 1 && sur.depasse)
  const nm = U.jauge({ niveau: 5000, max: null, pc: 9000, secu: 2000, etat: 'bas' })
  t('jauge : sans capacité, échelle fondée sur le point de commande ; tout reste dans [0, 1]', nm.max === null && nm.fill > 0 && nm.fill < 1 && nm.pc < 1 && nm.secu < nm.pc)
  const vide = U.jauge({ niveau: 0, max: 0, pc: 0, secu: 0, etat: 'rupture' })
  t('jauge : pas de division par zéro', vide.fill === 0 && isFinite(vide.pc))
}

// états réels du modèle -> jauge cohérente
{
  const s = A.exemplePlasturgie({ seed: 5 })
  const v0 = A.vue(s)[0]
  t('les cinq états ont un libellé, une couleur et une explication', ['ok', 'bas', 'critique', 'rupture', 'surstock'].every((e) => U.ETATS[e] && U.ETATS[e].nom && U.ETATS[e].cls === e && U.ETATS[e].tip.length > 20))
  A.reglerStock(s, 'naphta', { niveau: 0 })
  const vr = A.vue(s).find((x) => x.art === 'naphta')
  t('un stock vide donne la jauge « rupture » (rouge)', vr.etat === 'rupture' && U.jauge(vr).cls === 'rupture' && U.jauge(vr).fill === 0)
  A.reglerStock(s, 'naphta', { niveau: s.stocks.naphta.secu * 0.5 })
  t('sous la sécurité : « critique »', A.vue(s).find((x) => x.art === 'naphta').etat === 'critique')
  void v0
}

// couverture
t('couvertureNiveau', U.couvertureNiveau(null) === 'na' && U.couvertureNiveau(1.5) === 'bad' && U.couvertureNiveau(5) === 'warn' && U.couvertureNiveau(20) === 'ok' && U.couvertureNiveau(90) === 'haut')

// courbe de disponibilité sur 12 mois
{
  const s = A.exempleCaoutchouc({ seed: 3, startMonth: 0 })
  const prev = A.previsions(s, 'caoutchouc', 12), c = U.courbe(prev, 100, 24)
  t('courbe : 12 points, dans le cadre, mois de récolte basse repérés', c.pts.length === 12 && c.pts.every((p) => p.x >= 0 && p.x <= 100 && p.y >= 0 && p.y <= 24) && c.nBas === 4 && c.min === 0.3, 'bas ' + c.nBas + ' min ' + c.min)
  t('courbe : une disponibilité plus haute est dessinée plus haut (y plus petit)', c.pts[0].y < c.pts[2].y)
  const svg = U.sparkSVG(prev, 100, 24)
  t('sparkSVG : svg valide avec ligne, aire, point du mois courant et zones basses', svg.startsWith('<svg') && svg.includes('polyline') && svg.includes('class="now"') && (svg.match(/class="lo"/g) || []).length === 4)
  t('dispoTexte liste les 12 mois', U.dispoTexte(prev).split(' · ').length === 12 && U.dispoTexte(prev).startsWith('janvier 100 %'))
  t('courbe vide ne plante pas', U.courbe([], 100, 24).pts.length === 0 && U.sparkSVG([], 100, 24).startsWith('<svg'))
}

// bureau : coûts d'équipe, effets des logiciels
{
  const b = B.creer({}, { seed: 4 })
  t('coutRecrutement = mois de salaire du cabinet', Math.abs(U.coutRecrutement(b.P, 'ingenieur') - 0.8 * 5400) < 1e-6)
  const nI = b.equipe.filter((p) => p.role === 'ingenieur').length
  const cl = U.coutLicenciement(b, 'ingenieur')
  t('coutLicenciement = indemnité (1,5 mois) du dernier embauché ; 0 si personne', Math.abs(cl - 1.5 * b.equipe.filter((p) => p.role === 'ingenieur').pop().salaire) < 1e-6 && nI >= 1 && U.coutLicenciement(B.creer({}, { equipe: {} }), 'ingenieur') === 0)
  const f0 = U.effetsConception(b.P, 0, false), f2 = U.effetsConception(b.P, 2, false), fIA = U.effetsConception(b.P, 0, true)
  t('effets : DAO 2D sans IA = aucun gain, risque de base (5 %)', Math.abs(f0.gain) < 1e-9 && Math.abs(f0.risque - 0.05) < 1e-9, JSON.stringify(f0))
  t('effets : la CAO 3D + simulation accélère les études et réduit le risque de reprise', f2.gain > f0.gain && f2.risque < f0.risque, JSON.stringify(f2))
  t('effets : l\'assistant IA accélère encore mais augmente le risque de reprise', fIA.gain > f0.gain && fIA.risque > f0.risque, JSON.stringify(fIA))
  t('effets : même risque que le devis du modèle (Bureau.devis)', [0, 1, 2].every((n) => [false, true].every((ia) => Math.abs(U.effetsConception(b.P, n, ia).risque - B.devis(b, { cx: 2, cavites: 4, materiau: 'acier' }, { cao: n, ia }).risqueReprise) < 1e-12)))
  t('classeEcart : un coût au-dessus du prévu est mauvais', U.classeEcart(1200) === 'neg' && U.classeEcart(-800) === 'pos' && U.classeEcart(0.2) === '')
}

console.log(ok ? '\nTOUT OK' : '\nÉCHECS')
process.exit(ok ? 0 : 1)
