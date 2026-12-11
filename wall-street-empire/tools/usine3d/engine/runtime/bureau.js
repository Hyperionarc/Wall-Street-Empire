/*
 * Bureau d'études (plasturgie) : ingénieurs, dessinateurs, logiciel de CAO, assistant IA de conception, MOULES.
 *
 * MODÈLE (pur, comme carnet.js et appro.js) : l'état est un objet JSON ; unité de temps = le jour ouvré (22 par mois) ;
 * `jour(etat, usage)` est à appeler une fois par jour. Aucun aléa à état : les rares tirages (compétence d'une recrue, reprise de
 * conception) sont des HACHAGES de la graine, de l'identifiant et du jour : les décisions du joueur ne décalent jamais le scénario.
 *
 *  - ÉQUIPE : deux métiers spécifiques, `ingenieur` (conçoit la pièce et le moule) et `dessinateur` (dessine, détaille).
 *    Recruter coûte (cabinet : x mois de salaire), prend du temps (délai en jours), et la recrue arrive avec une compétence
 *    tirée entre 0,8 et 1,2 (les meilleurs coûtent plus cher). Capacité d'étude = heures productives x compétence.
 *  - CAO : 3 niveaux (DAO 2D, 3D paramétrique, 3D + simulation d'injection) : achat, licence mensuelle par poste, formation
 *    (le niveau ne joue qu'après `formation` jours), heures d'étude réduites, essais de moule réduits, moule plus durable.
 *  - ASSISTANT IA DE CONCEPTION (sans nom de marque) : automatise une grande part du dessin et un peu de la conception ;
 *    achat + abonnement par poste. COMPROMIS : plus de risques d'erreur de conception (reprise de 25 % des heures), très
 *    atténué par la simulation (CAO niveau 2).
 *  - MOULES : chaque conception est un projet (`concevoir`) : étude (heures ingénieur + dessin, en parallèle, plafonnées par projet)
 *    → fabrication externe (délai, acompte 40 % puis solde) → essais → moule EN STOCK. Un moule a un coût, une durée de vie en
 *    coups, une usure, un entretien (en retard : usure x1,5), un état (conception, fabrication, stock, monté, maintenance, hs),
 *    un coût de stockage mensuel. Plus de références = plus de moules à stocker et à changer.
 *  - PRESSE : changer de moule (changement de série) fait perdre des heures ; le changement rapide (option de presse) les réduit ;
 *    `capacitePresse` donne le multiplicateur de capacité à appliquer à la cadence de la presse.
 *
 * HYPOTHÈSES DE JEU : TOUS les coefficients (PARAMS) sont des hypothèses de jeu à CALIBRER, pas des données du métier. Ordres de
 * grandeur visés : moule 30 à 150 k€, étude de 4 à 10 semaines, fabrication de 3 à 8 semaines, vie de 25 000 coups (aluminium
 * prototype) à 1,5 million de coups (acier trempé). À signaler à l'écran avant tout usage pédagogique.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const JOURS = 22
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))
  const arrondi = (x, n) => Math.round(x * Math.pow(10, n || 0)) / Math.pow(10, n || 0)

  const PARAMS = {
    heuresJour: 7, productif: 0.85, // heures par jour et part réellement consacrée aux études (réunions, essais, imprévus)
    parIng: 2, parDes: 3, // un projet absorbe au plus 2 ingénieurs et 3 dessinateurs en parallèle
    postes: {
      ingenieur: { nom: 'Ingénieur moules', salaire: 5400, delai: 44, recrutement: 0.8 }, // €/mois chargé ; délai en jours ouvrés ; cabinet = 0,8 mois
      dessinateur: { nom: 'Dessinateur-projeteur', salaire: 3700, delai: 22, recrutement: 0.5 },
    },
    licenciement: 1.5, // indemnité en mois de salaire
    // niveaux de CAO : heures = base x vitesse ; essais = coût et durée d'essais x essais ; vie = durée de vie du moule x vie
    cao: [
      { nom: 'DAO 2D', achat: 0, licence: 0, vitesse: 1, essais: 1, vie: 1, rebut: 1 },
      { nom: 'CAO 3D paramétrique', achat: 15000, licence: 420, vitesse: 0.78, essais: 0.8, vie: 1.05, rebut: 0.9 },
      { nom: 'CAO 3D + simulation d\'injection', achat: 75000, licence: 1500, vitesse: 0.62, essais: 0.45, vie: 1.15, rebut: 0.5 },
    ],
    formation: { cao: 10, ia: 5 }, // jours avant que le niveau acheté soit utilisable
    ia: { achat: 30000, licence: 900, dessin: 0.5, ing: 0.85, erreur: 0.07 }, // dessin -50 %, conception -15 %, +7 pts de risque de reprise
    erreurBase: 0.05, erreurSimu: [1, 0.8, 0.35], // probabilité de reprise = (erreurBase + ia.erreur) x erreurSimu[niveau de CAO]
    reprise: 1.25, // une reprise rajoute 25 % d'heures d'étude
    // conception d'un moule : heures = base x complexité^1,3 x (1 + k x log2(empreintes))
    heures: { ing: 50, des: 110, kIng: 0.12, kDes: 0.2, expCx: 1.3 },
    outillage: { base: 14000, expCx: 1.1, expCav: 0.65 }, // coût de fabrication = base x cx^1,1 x empreintes^0,65 x matière
    materiaux: {
      alu: { nom: 'Aluminium (prototype, petite série)', cout: 0.45, vie: 25000, fab: 15 },
      acier: { nom: 'Acier pré-traité', cout: 1, vie: 500000, fab: 30 },
      trempe: { nom: 'Acier trempé (grande série)', cout: 1.7, vie: 1500000, fab: 42 },
    },
    acompte: 0.4, // part payée au lancement de la fabrication
    essaiPart: 0.1, essaiJours: 5, // essais de mise au point : 10 % du coût, 5 jours (x facteur d'essais de la CAO)
    entretienPart: 0.05, entretienJours: 2, entretienTous: 0.1, // entretien : 5 % du coût, 2 jours, à faire tous les 10 % de la vie
    retardUsure: 1.5, // moule entretenu en retard : usure x1,5
    stockage: 40, // € par mois et par moule en stock ou monté (rayonnage, graissage)
    rebutBase: 0.004, rebutUsure: 0.05, rebutRetard: 0.01, // taux de rebut du moule : base + montée au-delà de 60 % d'usure + entretien en retard
    chgtHeures: 4, chgtFacteur: [1, 0.45, 0.15], // changement de moule : 4 h ; changement rapide niveau 1 : x0,45 ; niveau 2 : x0,15
  }

  const mix = (x) => { let t = (x | 0) + 0x6d2b79f5; t = Math.imul(t ^ (t >>> 15), 1 | t); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
  const alea = (s, cle, n) => mix((mix(s.sa + Math.imul(n + 1, 0x9e3779b1) + cle) * 4294967296) | 0)
  function log(s, t) { s.journal.unshift({ m: s.m, d: s.d, t }); if (s.journal.length > 40) s.journal.pop() }
  const eur = (x) => Math.round(x).toLocaleString('fr-FR') + ' €'

  /* ================== création ================== */
  /** opt = { seed, equipe: { ingenieur: 1, dessinateur: 1 }, params } ; l'équipe de départ est en poste, compétence 1 */
  function creer(spec, opt) {
    spec = spec || {}; opt = opt || {}
    const seed = opt.seed != null ? opt.seed : (spec.seed || 1) * 7919 + 13
    const s = {
      v: 1, seed, sa: (mix(seed ^ 0xb07ea0) * 4294967296) >>> 0, t: 0, m: 0, d: 0,
      P: Object.assign({}, PARAMS, spec.bureau || {}, opt.params || {}),
      equipe: [], recrutements: [], nr: 0, cao: { niveau: 0, prochain: null }, ia: { actif: false, prochain: null },
      projets: [], moules: {}, nm: 0, np: 0, presses: { p1: { moule: null, chgt: 0, changements: 0, heuresPerdues: 0 } },
      sortie: 0, journal: [], hist: [], mois: { salaires: 0, licences: 0, stockage: 0, outillage: 0, essais: 0, entretien: 0, recrutement: 0, logiciels: 0, indemnites: 0, heuresIng: 0, heuresDes: 0, dispoIng: 0, dispoDes: 0, livres: 0 },
    }
    const eq = opt.equipe || spec.equipe || { ingenieur: 1, dessinateur: 1 }
    for (const role in eq) for (let i = 0; i < eq[role]; i++) s.equipe.push({ id: ++s.nr, role, competence: 1, salaire: s.P.postes[role].salaire, depuis: 0 })
    return s
  }

  /* ================== équipe, CAO, IA ================== */
  const effectif = (s) => { const e = { ingenieur: 0, dessinateur: 0 }; s.equipe.forEach((p) => e[p.role]++); return e }
  const caoNiveau = (s) => s.cao.niveau
  const iaActive = (s) => s.ia.actif

  /** lance un recrutement ciblé : coût immédiat (cabinet), arrivée après `delai` jours, compétence tirée à l'embauche */
  function recruter(s, role, n) {
    const def = s.P.postes[role]
    if (!def) return { ok: false, raison: 'métier inconnu' }
    n = n || 1
    let cout = 0
    for (let i = 0; i < n; i++) {
      const id = ++s.nr, u = alea(s, 11, id)
      const c = { id, role, competence: arrondi(0.8 + 0.4 * u, 2), salaire: Math.round(def.salaire * (0.85 + 0.3 * u)), arrivee: s.t + def.delai }
      s.recrutements.push(c); cout += def.recrutement * c.salaire
    }
    depenser(s, 'recrutement', cout)
    log(s, 'Recrutement lancé : ' + n + ' ' + def.nom + ' (arrivée dans ' + def.delai + ' jours, cabinet ' + eur(cout) + ')')
    return { ok: true, cout, arrivee: s.t + def.delai, n }
  }
  /** licencie les n dernières recrues du métier : indemnité en mois de salaire */
  function licencier(s, role, n) {
    n = n || 1; let cout = 0, k = 0
    for (let i = s.equipe.length - 1; i >= 0 && k < n; i--) if (s.equipe[i].role === role) { cout += s.P.licenciement * s.equipe[i].salaire; s.equipe.splice(i, 1); k++ }
    if (k) { depenser(s, 'indemnites', cout); log(s, 'Licenciement : ' + k + ' ' + s.P.postes[role].nom + ' (indemnités ' + eur(cout) + ')') }
    return { ok: k > 0, n: k, cout }
  }
  function depenser(s, rubrique, x) { s.sortie += x; s.mois[rubrique] = (s.mois[rubrique] || 0) + x }

  /** achète un niveau de CAO (0 à 2) : paie la différence d'achat, utilisable après la formation */
  function acheterCAO(s, niveau) {
    const L = s.P.cao
    if (niveau < 0 || niveau >= L.length) return { ok: false, raison: 'niveau inconnu' }
    const cible = s.cao.prochain ? s.cao.prochain.niveau : s.cao.niveau
    if (niveau <= cible) return { ok: false, raison: 'niveau déjà acquis' }
    const cout = L[niveau].achat - L[cible].achat
    depenser(s, 'logiciels', cout)
    s.cao.prochain = { niveau, dispo: s.t + s.P.formation.cao }
    log(s, 'Logiciel acquis : ' + L[niveau].nom + ' (' + eur(cout) + '), opérationnel dans ' + s.P.formation.cao + ' jours (formation)')
    return { ok: true, cout, dispo: s.t + s.P.formation.cao }
  }
  /** active ou coupe l'assistant IA de conception (achat à la première activation, abonnement par poste ensuite) */
  function activerIA(s, on) {
    if (on === false) { s.ia.actif = false; s.ia.prochain = null; log(s, 'Assistant IA de conception désactivé'); return { ok: true, cout: 0 } }
    if (s.ia.actif || s.ia.prochain) return { ok: false, raison: 'déjà actif' }
    const cout = s.ia.paye ? 0 : s.P.ia.achat
    s.ia.paye = true; s.ia.prochain = { dispo: s.t + s.P.formation.ia }
    if (cout) depenser(s, 'logiciels', cout)
    log(s, 'Assistant IA de conception : intégration ' + eur(cout) + ', opérationnel dans ' + s.P.formation.ia + ' jours')
    return { ok: true, cout, dispo: s.t + s.P.formation.ia }
  }
  const licencesMois = (s) => {
    const postes = s.equipe.length, c = s.P.cao[s.cao.prochain ? s.cao.prochain.niveau : s.cao.niveau].licence
    return postes * (c + (s.ia.actif || s.ia.prochain ? s.P.ia.licence : 0))
  }

  /* ================== devis de conception ================== */
  const nbCap = (s, role, over) => {
    let h = 0
    for (const p of s.equipe) if (p.role === role) h += p.competence * s.P.heuresJour * s.P.productif
    return over && over[role] != null ? over[role] * s.P.heuresJour * s.P.productif : h
  }
  /**
   * coût et délai d'un moule SANS le lancer. spec = { nom, piece, cx: 1..3, cavites: 1..32, materiau: 'alu'|'acier'|'trempe' }
   * over = { cao: niveau, ia: bool, ingenieur: n, dessinateur: n } : variantes « et si ? » (garage du bureau d'études)
   * → { ok, heures{ing,des}, delaiEtude, delaiFab, delaiEssai, delaiTotal, outillage, essais, etudeImputee, cash, vie, rebut, bloque? }
   */
  function devis(s, spec, over) {
    over = over || {}
    const P = s.P, cx = clamp(spec.cx || 2, 1, 3), cav = clamp(Math.round(spec.cavites || 2), 1, 32), mat = P.materiaux[spec.materiau || 'acier']
    if (!mat) return { ok: false, raison: 'matière de moule inconnue' }
    const nivC = over.cao != null ? over.cao : s.cao.niveau, cao = P.cao[nivC], ia = over.ia != null ? over.ia : s.ia.actif
    const f = Math.pow(cx, P.heures.expCx), lg = Math.log2(cav)
    const hIng = P.heures.ing * f * (1 + P.heures.kIng * lg) * cao.vitesse * (ia ? P.ia.ing : 1)
    const hDes = P.heures.des * f * (1 + P.heures.kDes * lg) * cao.vitesse * (ia ? P.ia.dessin : 1)
    const pErr = (P.erreurBase + (ia ? P.ia.erreur : 0)) * P.erreurSimu[nivC]
    const capI = nbCap(s, 'ingenieur', over), capD = nbCap(s, 'dessinateur', over)
    const plafI = P.parIng * P.heuresJour * P.productif, plafD = P.parDes * P.heuresJour * P.productif
    const vI = Math.min(capI, plafI), vD = Math.min(capD, plafD)
    const bloque = vI <= 0 ? 'aucun ingénieur' : vD <= 0 ? 'aucun dessinateur' : null
    const delaiEtude = bloque ? null : Math.ceil(Math.max(hIng / vI, hDes / vD))
    const outillage = P.outillage.base * Math.pow(cx, P.outillage.expCx) * Math.pow(cav, P.outillage.expCav) * mat.cout
    const essais = outillage * P.essaiPart * cao.essais
    const delaiFab = Math.ceil(mat.fab * (0.7 + 0.3 * cx)), delaiEssai = Math.max(1, Math.ceil(P.essaiJours * cao.essais))
    const taux = (P.postes.ingenieur.salaire * hIng + P.postes.dessinateur.salaire * hDes) / (JOURS * P.heuresJour) // € imputés (salaires déjà payés chaque mois)
    return {
      ok: true, bloque, heures: { ing: hIng, des: hDes }, delaiEtude, delaiFab, delaiEssai, delaiTotal: bloque ? null : delaiEtude + delaiFab + delaiEssai,
      outillage, essais, etudeImputee: taux, cash: outillage + essais, coutTotal: outillage + essais + taux, vie: Math.round(mat.vie * cao.vie), rebutBase: P.rebutBase * cao.rebut, risqueReprise: pErr, cao: nivC, ia, cavites: cav, cx,
      enFile: s.projets.filter((p) => p.phase === 'etude').length,
    }
  }
  /** compare les options de logiciel (CAO 0, 1, 2, avec et sans IA) pour une même pièce : tableau pour l'écran */
  function comparerOptions(s, spec) {
    const L = []
    for (let n = 0; n < s.P.cao.length; n++) for (const ia of [false, true]) L.push(Object.assign({ option: s.P.cao[n].nom + (ia ? ' + assistant IA' : '') }, devis(s, spec, { cao: n, ia })))
    return L
  }

  /** lance la conception d'un moule : un projet suit l'étude, la fabrication, les essais. → { ok, projet, moule, devis } */
  function concevoir(s, spec) {
    const dv = devis(s, spec)
    if (!dv.ok) return dv
    if (dv.bloque) return { ok: false, raison: 'Impossible de concevoir : ' + dv.bloque, devis: dv }
    const id = 'M' + (++s.nm), pid = ++s.np
    const reprise = alea(s, 29, pid) < dv.risqueReprise
    const k = reprise ? s.P.reprise : 1
    const mat = s.P.materiaux[spec.materiau || 'acier']
    const projet = { id: pid, moule: id, phase: 'etude', debut: s.t, resteIng: dv.heures.ing * k, resteDes: dv.heures.des * k, reprise, fabReste: dv.delaiFab, essaiReste: dv.delaiEssai, outillage: dv.outillage, essais: dv.essais }
    s.projets.push(projet)
    s.moules[id] = {
      id, nom: spec.nom || ('Moule ' + id), piece: spec.piece || spec.nom || id, cx: dv.cx, cavites: dv.cavites, materiau: spec.materiau || 'acier', matNom: mat.nom,
      cout: dv.outillage + dv.essais, vie: dv.vie, rebutBase: dv.rebutBase, coups: 0, eq: 0, depuisEntretien: 0, etat: 'conception', projet: pid, entretiens: 0, maintReste: 0, pieces: 0,
    }
    log(s, 'Conception lancée : ' + s.moules[id].nom + ' (étude ' + dv.delaiEtude + ' j, fabrication ' + dv.delaiFab + ' j, outillage ' + eur(dv.outillage) + ')')
    return { ok: true, projet, moule: s.moules[id], devis: dv }
  }

  /* ================== moules : état, usure, entretien ================== */
  const usure = (m) => clamp(m.eq / m.vie, 0, 1)
  const retardEntretien = (s, m) => m.depuisEntretien >= m.vie * s.P.entretienTous
  /** taux de rebut dû au moule (base + usure avancée + entretien en retard) */
  function rebut(s, id) {
    const m = s.moules[id]; if (!m) return 0
    const u = usure(m)
    return m.rebutBase + s.P.rebutUsure * Math.max(0, u - 0.6) / 0.4 + (retardEntretien(s, m) ? s.P.rebutRetard : 0)
  }
  /** état de tous les moules, pour l'écran : coups, vie, usure, reste, rebut, entretien dû, coût de stockage, avancement du projet */
  function etatDesMoules(s) {
    return Object.keys(s.moules).map((id) => {
      const m = s.moules[id], p = s.projets.find((x) => x.id === m.projet)
      const avance = p ? (p.phase === 'etude' ? 'étude' : p.phase === 'fabrication' ? 'fabrication (' + p.fabReste + ' j)' : 'essais (' + p.essaiReste + ' j)') : null
      return {
        id, nom: m.nom, piece: m.piece, etat: m.etat, phase: avance, materiau: m.materiau, cavites: m.cavites, cout: m.cout, coups: m.coups, vie: m.vie, usure: usure(m),
        resteCoups: Math.max(0, Math.round((m.vie - m.eq) / (retardEntretien(s, m) ? s.P.retardUsure : 1))), rebut: rebut(s, id), entretienDu: retardEntretien(s, m), depuisEntretien: m.depuisEntretien,
        stockage: ['stock', 'monte', 'maintenance'].indexOf(m.etat) >= 0 ? s.P.stockage : 0,
      }
    })
  }
  /** nombre de références disponibles (moules en stock, montés ou en maintenance) : ce que le commerce peut vendre */
  const references = (s) => Object.keys(s.moules).filter((id) => ['stock', 'monte', 'maintenance'].indexOf(s.moules[id].etat) >= 0).length

  /** entretien préventif d'un moule en stock : coût et immobilisation, remet à zéro le compteur d'entretien */
  function entretenir(s, id) {
    const m = s.moules[id]
    if (!m || m.etat !== 'stock') return { ok: false, raison: 'le moule doit être démonté et en stock' }
    const cout = m.cout * s.P.entretienPart
    depenser(s, 'entretien', cout)
    m.etat = 'maintenance'; m.maintReste = s.P.entretienJours; m.depuisEntretien = 0; m.entretiens++
    log(s, 'Entretien du moule ' + m.nom + ' : ' + eur(cout) + ', indisponible ' + s.P.entretienJours + ' jours')
    return { ok: true, cout, jours: s.P.entretienJours }
  }

  /* ================== presse : changement de série ================== */
  /** règle une presse : { chgt: 0 (standard) | 1 | 2 (changement rapide) } */
  function reglerPresse(s, pid, patch) { s.presses[pid] = Object.assign(s.presses[pid] || { moule: null, chgt: 0, changements: 0, heuresPerdues: 0 }, patch); return s.presses[pid] }
  const heuresChangement = (s, pid) => s.P.chgtHeures * s.P.chgtFacteur[clamp((s.presses[pid] || {}).chgt || 0, 0, s.P.chgtFacteur.length - 1)]
  /** monte un moule en stock sur la presse (démonte l'ancien : un changement de série) → { ok, heures } */
  function monter(s, id, pid) {
    pid = pid || 'p1'
    const m = s.moules[id], p = s.presses[pid]
    if (!p) return { ok: false, raison: 'presse inconnue' }
    if (!m || m.etat !== 'stock') return { ok: false, raison: m ? 'moule indisponible (' + m.etat + ')' : 'moule inconnu' }
    if (p.moule) { const o = s.moules[p.moule]; if (o.etat === 'monte') o.etat = 'stock' }
    const h = heuresChangement(s, pid)
    m.etat = 'monte'; p.moule = id; p.changements++; p.heuresPerdues += h
    return { ok: true, heures: h }
  }
  /** démonte le moule d'une presse (retour en stock) */
  function demonter(s, pid) { pid = pid || 'p1'; const p = s.presses[pid]; if (p && p.moule) { const m = s.moules[p.moule]; if (m.etat === 'monte') m.etat = 'stock'; p.moule = null; return true } return false }
  /**
   * effet des changements de série sur la capacité d'une presse. opt = { changementsParJour, heuresOuvertes (défaut 16 : 2x8) }
   * → { mult (à appliquer à la cadence), heuresParChangement, heuresPerdues }
   */
  function capacitePresse(s, pid, opt) {
    opt = opt || {}
    const h = heuresChangement(s, pid || 'p1'), perdu = (opt.changementsParJour || 0) * h, ouvert = opt.heuresOuvertes || 16
    return { mult: clamp(1 - perdu / ouvert, 0, 1), heuresParChangement: h, heuresPerdues: perdu }
  }
  /** taille de série minimale pour que le changement ne dépasse pas `partMax` (5 %) du temps de production de la série (pièces) */
  function serieMin(s, pid, opt) {
    opt = opt || {}
    const h = heuresChangement(s, pid || 'p1'), part = opt.partMax || 0.05, cad = opt.cadenceHeure || 600
    return Math.ceil((h / part) * cad)
  }

  /* ================== un jour ================== */
  /**
   * UN JOUR. usage = { pieces: { idMoule: pièces moulées aujourd'hui } } (ou { coups: { idMoule: coups } }).
   * → { depenses (€ du jour : salaires, licences, stockage, + tout ce qui a été décidé depuis le dernier jour), detail, evenements[], utilisation { ing, des },
   *     mouleHS[] (moules arrivés en fin de vie), livres[] (moules terminés) }
   */
  function jour(s, usage) {
    usage = usage || {}
    const P = s.P, res = { t: s.t, evenements: [], livres: [], mouleHS: [], detail: {} }
    // arrivées de recrues, formations terminées
    for (let i = s.recrutements.length - 1; i >= 0; i--) {
      const c = s.recrutements[i]
      if (c.arrivee <= s.t) { s.equipe.push({ id: c.id, role: c.role, competence: c.competence, salaire: c.salaire, depuis: s.t }); s.recrutements.splice(i, 1); res.evenements.push(P.postes[c.role].nom + ' arrivé (compétence ' + c.competence + ')') }
    }
    if (s.cao.prochain && s.t >= s.cao.prochain.dispo) { s.cao.niveau = s.cao.prochain.niveau; s.cao.prochain = null; res.evenements.push('Logiciel opérationnel : ' + P.cao[s.cao.niveau].nom) }
    if (s.ia.prochain && s.t >= s.ia.prochain.dispo) { s.ia.actif = true; s.ia.prochain = null; res.evenements.push('Assistant IA de conception opérationnel') }
    // fabrication externe puis essais
    for (const p of s.projets) {
      const m = s.moules[p.moule]
      if (p.phase === 'fabrication') { p.fabReste--; if (p.fabReste <= 0) { p.phase = 'essai'; const solde = p.outillage - p.paye + p.essais; depenser(s, 'outillage', p.outillage - p.paye); depenser(s, 'essais', p.essais); res.evenements.push('Moule livré par l\'outilleur : ' + m.nom + ', essais en cours (solde ' + eur(solde) + ')') } }
      else if (p.phase === 'essai') { p.essaiReste--; if (p.essaiReste <= 0) { p.phase = 'termine'; m.etat = 'stock'; s.mois.livres++; res.livres.push(m.id); res.evenements.push('Moule prêt : ' + m.nom + ' (' + m.cavites + ' empreintes, vie ' + Math.round(m.vie / 1000) + ' k coups)') } }
    }
    // étude : heures de la journée, projets dans l'ordre d'arrivée
    let hI = nbCap(s, 'ingenieur'), hD = nbCap(s, 'dessinateur'); const dI = hI, dD = hD
    const plafI = P.parIng * P.heuresJour * P.productif, plafD = P.parDes * P.heuresJour * P.productif
    for (const p of s.projets) {
      if (p.phase !== 'etude') continue
      const ai = Math.min(p.resteIng, hI, plafI), ad = Math.min(p.resteDes, hD, plafD)
      p.resteIng -= ai; p.resteDes -= ad; hI -= ai; hD -= ad
      if (p.resteIng <= 1e-9 && p.resteDes <= 1e-9) {
        p.phase = 'fabrication'; const m = s.moules[p.moule], ac = p.outillage * P.acompte
        depenser(s, 'outillage', ac); p.paye = ac
        res.evenements.push('Étude terminée : ' + m.nom + (p.reprise ? ' (reprise de conception nécessaire, +' + Math.round((P.reprise - 1) * 100) + ' % d\'heures)' : '') + ' ; fabrication lancée, acompte ' + eur(ac))
      }
    }
    s.mois.heuresIng += dI - hI; s.mois.heuresDes += dD - hD; s.mois.dispoIng += dI; s.mois.dispoDes += dD
    s.projets = s.projets.filter((p) => p.phase !== 'termine') // un projet terminé survit dans son moule (état 'stock')
    // moules : usure, maintenance
    const usageCoups = {}
    for (const id in usage.pieces || {}) { const m = s.moules[id]; if (m) usageCoups[id] = (usageCoups[id] || 0) + usage.pieces[id] / m.cavites }
    for (const id in usage.coups || {}) usageCoups[id] = (usageCoups[id] || 0) + usage.coups[id]
    for (const id in s.moules) {
      const m = s.moules[id]
      if (m.etat === 'maintenance') { m.maintReste--; if (m.maintReste <= 0) { m.etat = 'stock'; res.evenements.push('Entretien terminé : ' + m.nom) } }
      const c = usageCoups[id] || 0
      if (c > 0 && m.etat === 'monte') {
        const k = retardEntretien(s, m) ? P.retardUsure : 1 // en retard d'entretien AVANT ce jour
        m.coups += c; m.depuisEntretien += c; m.pieces += c * m.cavites
        m.eq += c * k
        if (m.eq >= m.vie) { m.etat = 'hs'; const pr = Object.keys(s.presses).find((k) => s.presses[k].moule === id); if (pr) s.presses[pr].moule = null; res.mouleHS.push(id); res.evenements.push('Moule hors service (fin de vie) : ' + m.nom) }
      }
    }
    // dépenses du jour
    const lic = licencesMois(s) / JOURS, sal = s.equipe.reduce((x, p) => x + p.salaire, 0) / JOURS
    const sto = Object.keys(s.moules).filter((id) => ['stock', 'monte', 'maintenance'].indexOf(s.moules[id].etat) >= 0).length * P.stockage / JOURS
    s.mois.salaires += sal; s.mois.licences += lic; s.mois.stockage += sto
    res.detail = { salaires: sal, licences: lic, stockage: sto, decisions: s.sortie }
    res.depenses = sal + lic + sto + s.sortie; s.sortie = 0
    res.utilisation = { ing: dI > 0 ? (dI - hI) / dI : 0, des: dD > 0 ? (dD - hD) / dD : 0 }
    res.evenements.forEach((e) => log(s, e))
    s.t++; s.d++
    if (s.d >= JOURS) { s.hist.push(Object.assign({ m: s.m }, s.mois)); if (s.hist.length > 36) s.hist.shift(); s.m++; s.d = 0; for (const k in s.mois) s.mois[k] = 0 }
    return res
  }

  /** synthèse pour l'écran : équipe, recrutements en cours, logiciels, projets, moules, coûts mensuels */
  function etat(s) {
    const e = effectif(s)
    return {
      effectif: e, recrutements: s.recrutements.map((c) => ({ role: c.role, arrivee: c.arrivee, jours: c.arrivee - s.t, competence: c.competence })),
      cao: s.P.cao[s.cao.niveau].nom, caoProchain: s.cao.prochain ? { nom: s.P.cao[s.cao.prochain.niveau].nom, jours: s.cao.prochain.dispo - s.t } : null,
      ia: s.ia.actif, iaProchain: s.ia.prochain ? s.ia.prochain.dispo - s.t : null,
      coutMensuel: { salaires: s.equipe.reduce((x, p) => x + p.salaire, 0), licences: licencesMois(s), stockage: references(s) * s.P.stockage },
      projets: s.projets.map((p) => ({ moule: p.moule, phase: p.phase, resteIng: p.resteIng, resteDes: p.resteDes, fabReste: p.fabReste, essaiReste: p.essaiReste })),
      moules: etatDesMoules(s), references: references(s),
    }
  }

  FS.Bureau = { JOURS, PARAMS, creer, effectif, recruter, licencier, acheterCAO, activerIA, devis, comparerOptions, concevoir, jour, etatDesMoules, etat, rebut, entretenir, references,
    reglerPresse, monter, demonter, capacitePresse, serieMin, heuresChangement, caoNiveau, iaActive }
})(typeof globalThis !== 'undefined' ? globalThis : window)
