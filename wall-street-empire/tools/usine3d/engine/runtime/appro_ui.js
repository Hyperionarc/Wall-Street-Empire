/*
 * Interface « Achats » et « Bureau d'études » (modèles purs : appro.js et bureau.js).
 * Le bureau d'études reste volontairement court : l'équipe, un niveau de CAO, l'assistant IA, le changement de série de la presse, et deux chiffres
 * de synthèse (références disponibles, coût mensuel). Pas de conception d'outillage pièce par pièce : le but est un produit final disponible.
 *
 *   FS.ApproUI.mount(app)   à appeler quand app.gestion.appro (état FS.Appro) et/ou app.gestion.bureau (état FS.Bureau) existent.
 *                           Pose deux boutons discrets à côté de la barre de temps (.gp-time) et deux panneaux, un seul ouvert à la fois.
 *                           Renvoie { update, open, close, el } (ou null si ni appro ni bureau : rien n'est affiché).
 *                           `update()` peut être appelé à chaque jour de jeu ; sinon l'écran relit les états à ~4 Hz.
 *   Partie PURE (testable sous Node : test_appro_ui.mjs) : formats, états des jauges, courbes, couleurs, libellés.
 *
 * Argent : les décisions du bureau d'études (recrutement, indemnités, logiciels, assistant IA) sont payées TOUT DE SUITE sur la
 * trésorerie (app.gestion.co, FS.Carnet.mouvement, avec libellé de journal). Pour ne pas les payer deux fois, la somme est retirée de
 * `bureau.sortie` (ce que Bureau.jour renverrait en dépenses au prochain jour). Les achats, eux, sont payés À LA RÉCEPTION par
 * Appro.jour (depenses) : passer une commande ne touche pas la trésorerie.
 * Tous les chiffres affichés viennent des modèles ; les coefficients de jeu sont des hypothèses, comme dans appro.js et bureau.js.
 */
;(function (root) {
  'use strict'
  const FS = (root.FactorySkill = root.FactorySkill || {})
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v))

  /* ===================== partie pure ===================== */
  const nf0 = new Intl.NumberFormat('fr-FR', { maximumFractionDigits: 0 })
  const ok = (v) => v != null && isFinite(v)
  const fmtN = (v) => (ok(v) ? nf0.format(Math.round(v) || 0) : '—')
  const fmtDec = (v, n) => (ok(v) ? Number(v).toFixed(n == null ? 1 : n).replace('.', ',').replace(/^-(?=0[,.]?0*$)/, '') : '—')
  const fmtEur = (v) => (ok(v) ? (Math.round(v) < 0 ? '−' : '') + nf0.format(Math.abs(Math.round(v))) + ' €' : '—')
  const fmtPrix = (v) => (ok(v) ? fmtDec(v, v < 10 ? 2 : 1) + ' €' : '—') // prix unitaire
  const fmtSigne = (v, f) => (v < 0 ? '−' : '+') + f(Math.abs(v))
  const fmtPct = (x, n) => (ok(x) ? fmtDec(x * 100, n == null ? 0 : n) + ' %' : '—')
  const fmtPctSigne = (x, n) => (ok(x) ? (x < -0.0005 ? '−' : '+') + fmtDec(Math.abs(x) * 100, n == null ? 0 : n) + ' %' : '—')
  const fmtJours = (j) => (ok(j) ? (j < 10 ? fmtDec(j, 1) : fmtN(j)) + ' j' : '—')
  const echeance = (j) => (j <= 0 ? 'aujourd’hui' : j === 1 ? 'demain' : 'dans ' + fmtN(j) + ' j')
  const maj = (t) => String(t || '').charAt(0).toUpperCase() + String(t || '').slice(1)
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])

  /** états d'un article (Appro.vue(...).etat) : libellé, classe de couleur, explication */
  const ETATS = {
    ok: { nom: 'Correct', cls: 'ok', tip: 'Le stock est au-dessus du point de commande : rien à faire.' },
    bas: { nom: 'Sous le point de commande', cls: 'bas', tip: 'Le stock est passé sous le point de commande : une commande part automatiquement (si le réappro automatique est actif). Il reste de la marge avant la rupture.' },
    critique: { nom: 'Sous la sécurité', cls: 'critique', tip: 'Le stock est entré dans le stock de sécurité, la réserve prévue pour les retards et les pénuries. Il faut agir : la rupture est proche.' },
    rupture: { nom: 'Rupture', cls: 'rupture', tip: 'Plus rien en stock : la production qui utilise cette matière s’arrête (ou passe par l’import d’urgence, si la politique le prévoit).' },
    surstock: { nom: 'Surstock', cls: 'surstock', tip: 'Le stock dépasse la capacité de stockage : de l’argent immobilisé, et des frais de possession pour rien.' },
  }
  const MODES = { contrat: 'Contrat', spot: 'Spot', import: 'Import', urgence: 'Urgence' }

  /** géométrie d'une jauge de stock : v = élément de Appro.vue. Toutes les positions sont des parts (0 à 1) de la barre. */
  function jauge(v) {
    const niveau = Math.max(0, v.niveau || 0), pc = Math.max(0, v.pc || 0), secu = Math.max(0, v.secu || 0), max = v.max != null ? v.max : null
    const echelle = Math.max(1, max != null ? Math.max(max, niveau) : Math.max(niveau, pc * 2, secu * 3) * 1.08, pc * 1.04, secu * 1.04)
    return { echelle, fill: clamp(niveau / echelle, 0, 1), secu: clamp(secu / echelle, 0, 1), pc: clamp(pc / echelle, 0, 1), max: max != null ? clamp(max / echelle, 0, 1) : null, etat: v.etat, cls: (ETATS[v.etat] || ETATS.ok).cls, depasse: max != null && niveau > max }
  }
  /** couverture en jours : niveau d'alerte (null = pas de consommation mesurée) */
  const couvertureNiveau = (j) => (j == null ? 'na' : j < 3 ? 'bad' : j < 7 ? 'warn' : j > 60 ? 'haut' : 'ok')

  /** mini-courbe des mois à venir (Appro.previsions) dans un cadre w x h : points, aire, mois de récolte basse (< 60 %) */
  function courbe(prev, w, h) {
    const n = prev.length, dx = n > 1 ? (w - 4) / (n - 1) : 0
    const pts = prev.map((p, i) => ({ x: 2 + i * dx, y: h - 2 - clamp(p.dispo, 0, 1) * (h - 4), dispo: p.dispo, nom: p.nom, bas: p.dispo < 0.6 }))
    const f = (p) => p.x.toFixed(1) + ',' + p.y.toFixed(1)
    return {
      pts, dx, ligne: pts.map(f).join(' '), nBas: pts.filter((p) => p.bas).length, min: n ? Math.min.apply(null, prev.map((p) => p.dispo)) : 1,
      aire: n ? 'M' + pts[0].x.toFixed(1) + ',' + h + ' L' + pts.map(f).join(' L') + ' L' + pts[n - 1].x.toFixed(1) + ',' + h + ' Z' : '',
    }
  }
  function sparkSVG(prev, w, h) {
    const c = courbe(prev, w, h), cur = c.pts[0]
    return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="Disponibilité sur ${prev.length} mois">` +
      c.pts.map((p) => (p.bas ? `<rect class="lo" x="${(p.x - c.dx / 2).toFixed(1)}" y="0" width="${c.dx.toFixed(1)}" height="${h}"/>` : '')).join('') +
      `<path class="ar" d="${c.aire}"/><polyline class="ln" points="${c.ligne}"/>` + (cur ? `<circle class="now" cx="${cur.x.toFixed(1)}" cy="${cur.y.toFixed(1)}" r="2.6"/>` : '') + '</svg>'
  }
  const dispoTexte = (prev) => prev.map((p) => p.nom + ' ' + fmtPct(p.dispo)).join(' · ')

  /** couleur d'un écart de coût : un coût réalisé AU-DESSUS du prévu est mauvais */
  const classeEcart = (v, eps) => (Math.abs(v) <= (eps || 0.5) ? '' : v > 0 ? 'neg' : 'pos')
  /** coût estimé d'un recrutement (cabinet) et d'un licenciement pour un métier, au salaire nominal / du dernier embauché */
  const coutRecrutement = (P, role) => P.postes[role].recrutement * P.postes[role].salaire
  function coutLicenciement(b, role) {
    for (let i = b.equipe.length - 1; i >= 0; i--) if (b.equipe[i].role === role) return b.P.licenciement * b.equipe[i].salaire
    return 0
  }

  /** effet des logiciels sur les études : gain de temps moyen (CAO, puis assistant IA) et probabilité de reprise d'une étude (comme Bureau.devis) */
  function effetsConception(P, niveauCao, ia) {
    const cao = P.cao[niveauCao] || P.cao[0]
    return { gain: 1 - cao.vitesse * (ia ? (P.ia.ing + P.ia.dessin) / 2 : 1), risque: (P.erreurBase + (ia ? P.ia.erreur : 0)) * P.erreurSimu[Math.min(niveauCao, P.erreurSimu.length - 1)] }
  }

  FS.ApproUI = { fmtN, fmtDec, fmtEur, fmtPrix, fmtSigne, fmtPct, fmtPctSigne, fmtJours, echeance, esc, ETATS, MODES, jauge, couvertureNiveau, courbe, sparkSVG, dispoTexte, classeEcart, coutRecrutement, coutLicenciement, effetsConception }

  if (typeof document === 'undefined') return

  /* ===================== interface ===================== */
  const $ = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild }
  const setHTML = (el, h) => { if (el && el._h !== h) { el.innerHTML = h; el._h = h } }
  const setText = (el, t) => { if (el && el.textContent !== t) el.textContent = t }
  const setAttr = (el, k, v) => { if (el && el.getAttribute(k) !== v) el.setAttribute(k, v) }
  const tip = (t) => ` title="${esc(t)}"`
  const unite = (u) => (u === 'u' ? '' : ' ' + u)

  const BOUTONS = `<span class="ap-sep"></span><button class="fs-btn ap-bt" data-ap="achats" title="Achats : stocks de matières, commandes, fournisseurs et contrats. Le point rouge signale une alerte (rupture, stock bas, pénurie annoncée)…">Achats<i class="ap-dot" hidden></i></button><button class="fs-btn ap-bt" data-ap="bureau" title="Bureau d’études : équipe, logiciel de CAO, assistant IA de conception et changement de série sur la presse.">Bureau d’études</button>`

  function mount(app) {
    const G = app && app.gestion
    if (!G || (!G.appro && !G.bureau)) return null
    if (app.approUI) return app.approUI
    const Appro = FS.Appro, Bureau = FS.Bureau, K = FS.Carnet
    const A0 = () => (Appro && G.appro) || null // état d'appro (relu à chaque fois : une sauvegarde chargée le remplace)
    const B0 = () => (Bureau && G.bureau) || null
    if (!A0() && !B0()) return null

    const ui = { open: null, armed: null, sigArts: '', qty: {}, toastT: 0 }

    /* ---- panneau ---- */
    const panel = $(`<div class="fs-card ap-panel" hidden role="dialog" aria-label="Achats et bureau d’études">
      <div class="ap-head"><div><div class="fs-lab" data-k="kicker"></div><h3 data-k="titre"></h3></div><div class="ap-sub" data-k="sub"></div><button class="ap-x" data-act="close" title="Fermer le panneau (touche Échap)">fermer</button></div>
      <div class="ap-body">
        <div data-p="achats" hidden>
          <div class="ap-alerts" data-k="alertes"></div>
          <div class="ap-arts" data-k="arts"></div>
          <div class="ap-sect"><div class="ap-st"${tip('Ce que les matières consommées ont VRAIMENT coûté, comparé au coût prévu (le « standard » de chaque article). L’écart a plusieurs causes : prix d’achat différent du prévu (selon le type de fournisseur), coût de possession du stock, pénalités de contrat.')}>Coût prévu / réalisé ⓘ</div><div data-k="cout"></div></div>
          <div class="ap-sect"><div class="ap-st"${tip('Les derniers événements d’approvisionnement : commandes d’urgence, bulletins de pénurie, contrats signés, pénalités.')}>Journal des achats ⓘ</div><div class="ap-log" data-k="journal"></div></div>
        </div>
        <div data-p="bureau" hidden>
          <div class="ap-bgrid">
            <div class="ap-sect"><div class="ap-st"${tip('Deux métiers : les ingénieurs conçoivent, les dessinateurs dessinent et détaillent. Il faut les deux pour développer de nouvelles références. Un recrutement coûte (cabinet) et prend des semaines.')}>Équipe ⓘ</div><div data-k="equipe"></div></div>
            <div class="ap-sect"><div class="ap-st"${tip('Quand la presse passe d’une référence à une autre, on change de moule (l’outillage qui donne sa forme à la pièce) : la presse est immobilisée pendant le changement. L’équipement de changement rapide réduit ce temps perdu ; la capacité de la presse en tient compte.')}>Changement de série ⓘ</div><div data-k="presse"></div></div>
          </div>
          <div class="ap-sect"><div class="ap-st"${tip('Le logiciel de CAO et l’assistant IA accélèrent les études. L’assistant va plus vite mais augmente le risque d’erreur, donc de reprise.')}>Outils de conception ⓘ</div><div data-k="outils"></div></div>
          <div class="ap-sect"><div class="ap-pres" data-k="synth"></div></div>
        </div>
      </div>
      <div class="ap-toast" data-k="toast" hidden></div>
    </div>`)
    document.body.appendChild(panel)
    const Q = (k) => panel.querySelector(`[data-k="${k}"]`)
    const secAchats = panel.querySelector('[data-p="achats"]'), secBureau = panel.querySelector('[data-p="bureau"]')

    /* ---- boutons à côté de la barre de temps ---- */
    const holder = $('<span class="ap-btns"></span>')
    holder.innerHTML = BOUTONS
    const btnA = holder.querySelector('[data-ap="achats"]'), btnB = holder.querySelector('[data-ap="bureau"]')
    if (!A0()) btnA.hidden = true
    if (!B0()) btnB.hidden = true
    function place(essai) {
      const bar = document.querySelector('.gp-time')
      if (bar) { while (holder.firstChild) bar.appendChild(holder.firstChild); holder.remove(); return }
      if (essai < 25) { setTimeout(() => place(essai + 1), 200); return }
      const solo = $('<div class="gp-time ap-solo"></div>') // pas de barre de temps : un petit bandeau à nous
      while (holder.firstChild) solo.appendChild(holder.firstChild)
      document.body.appendChild(solo)
    }
    place(0)
    const bouton = (id) => document.querySelector(`[data-ap="${id}"]`)
    document.addEventListener('click', (e) => { const b = e.target.closest && e.target.closest('[data-ap]'); if (b && document.contains(b)) toggle(b.dataset.ap) })
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && ui.open) close() })

    function open(which) {
      if (which === 'achats' && !A0()) return
      if (which === 'bureau' && !B0()) return
      ui.open = which; ui.armed = null
      panel.hidden = false
      secAchats.hidden = which !== 'achats'; secBureau.hidden = which !== 'bureau'
      setText(Q('kicker'), which === 'achats' ? 'Approvisionnement' : 'Équipe et outils')
      setText(Q('titre'), which === 'achats' ? 'Achats' : 'Bureau d’études')
      for (const id of ['achats', 'bureau']) { const b = bouton(id); if (b) b.classList.toggle('on', id === which) }
      document.body.classList.add('ap-open')
      update()
    }
    function close() {
      ui.open = null; panel.hidden = true; document.body.classList.remove('ap-open')
      for (const id of ['achats', 'bureau']) { const b = bouton(id); if (b) b.classList.remove('on') }
    }
    const toggle = (w) => (ui.open === w ? close() : open(w))

    /* ---- messages et confirmations en deux temps ---- */
    function toast(txt, kind) {
      const el = Q('toast'); el.hidden = false; el.className = 'ap-toast ' + (kind || ''); el.textContent = txt; el.title = 'Cliquez pour fermer ce message.'
      clearTimeout(ui.toastT); ui.toastT = setTimeout(() => { el.hidden = true }, 6000)
    }
    const estArme = (key) => !!ui.armed && ui.armed.key === key && Date.now() < ui.armed.until
    function confirmer(key) {
      if (estArme(key)) { ui.armed = null; return true }
      ui.armed = { key, until: Date.now() + 4000 }
      update()
      setTimeout(() => { if (ui.armed && ui.armed.key === key && Date.now() >= ui.armed.until) { ui.armed = null; update() } }, 4100)
      return false
    }
    /** bouton d'action ; `key` ⇒ confirmation en deux temps (« Confirmer ? »), utile quand ça engage de l'argent ou du temps */
    function btn(label, attrs, o) {
      o = o || {}
      const armed = o.key && estArme(o.key)
      return `<button class="fs-btn ap-b${o.cls ? ' ' + o.cls : ''}${armed ? ' armed' : ''}" ${attrs}${o.key ? ` data-key="${esc(o.key)}"` : ''}${o.tip ? tip(armed ? 'Cliquez encore pour confirmer. ' + o.tip : o.tip) : ''}${o.off ? ' disabled' : ''}>${armed ? 'Confirmer ?' : label}</button>`
    }
    /** paiement immédiat sur la trésorerie, sans le payer une seconde fois au prochain Bureau.jour */
    function payer(libelle, cout) {
      if (!(cout > 0) || !G.co || !K || !K.mouvement) return false
      K.mouvement(G.co, libelle, -cout)
      if (B0()) B0().sortie = Math.max(0, B0().sortie - cout)
      return true
    }
    const decouvert = (cout) => (G.co && G.co.cash - cout < 0 ? ' La trésorerie passe en négatif : découvert, avec intérêts.' : '')

    /* ================= ACHATS ================= */
    const art = (a) => panel.querySelector(`.ap-art[data-a="${a}"]`)
    const fournisseursDe = (s, a) => Object.keys(s.fours).map((k) => s.fours[k]).filter((f) => f.art === a)

    function buildAchats(s) {
      const sig = Object.keys(s.arts).join('|')
      if (sig === ui.sigArts) return
      ui.sigArts = sig
      const box = Q('arts'); box._h = null
      box.innerHTML = Object.keys(s.arts).map((a) => {
        const st = s.stocks[a], hi = Math.max(1, Math.round(st.max || Math.max(st.ema * 45, st.niveau * 1.2, 1000))), pas = Math.max(1, Math.round(hi / 250))
        const sl = (k, lab, t, mx, auto) => `<div class="ap-sl"${tip(t)}><label>${lab}</label><input class="fs-range" type="range" data-k="${k}" data-a="${a}" min="0" max="${Math.round(mx)}" step="${pas}" value="0"><output data-k="${k}O"></output>${auto ? `<button class="fs-btn ap-mini" data-act="${k}Auto" data-a="${a}"${tip(auto)}>Auto</button>` : '<span></span>'}</div>`
        return `<section class="ap-art" data-a="${a}">
          <header class="ap-ah"><div><b data-k="nom"></b> <i class="ap-type" data-k="type"></i></div><div class="ap-chips" data-k="chips"></div><span class="ap-etat" data-k="etat"></span></header>
          <div class="ap-g" data-k="gauge"><div class="ap-gtop"><b class="ap-niv" data-k="niv"></b><span class="ap-gpct" data-k="gpct"></span></div>
            <div class="ap-track"><i class="ap-fill" data-k="fill"></i><u class="ap-m secu" data-k="mSecu"></u><u class="ap-m pc" data-k="mPc"></u><u class="ap-m max" data-k="mMax"></u></div>
            <div class="ap-leg" data-k="leg"></div></div>
          <div class="ap-facts">
            <div class="ap-f" data-k="fCouv"><span class="fs-lab">Couverture</span><b></b><small></small></div>
            <div class="ap-f" data-k="fRoute"><span class="fs-lab">En route</span><b></b><small></small></div>
            <div class="ap-f" data-k="fDispo"><span class="fs-lab">Offre du fournisseur</span><b></b><small></small><span class="ap-spark" data-k="spark"></span></div>
            <div class="ap-f" data-k="fPrix"><span class="fs-lab">Prix aujourd’hui</span><b></b><small></small></div>
            <div class="ap-f" data-k="fCump"><span class="fs-lab">Coût du stock</span><b></b><small></small></div>
            <div class="ap-f" data-k="fRot"><span class="fs-lab">Rotation</span><b></b><small></small></div>
          </div>
          <div class="ap-ctrl">
            <div class="ap-row">
              <label class="ap-chk"${tip('Réapprovisionnement automatique : dès que (stock + commandes en route) passe sous le point de commande, une commande part chez le fournisseur habituel. Décoché : vous commandez tout vous-même.')}><input type="checkbox" data-k="auto" data-a="${a}"> Réappro automatique</label>
              <div class="ap-seg" data-k="pol"${tip('Que faire quand le stock est à zéro ? « Attendre » : la production s’arrête jusqu’à la prochaine livraison. « Import d’urgence » : on commande tout de suite 5 jours de consommation à l’import, 35 % plus cher, livrés en 3 jours : la rupture dure moins longtemps mais coûte plus.')}><button class="fs-btn" data-act="pol" data-a="${a}" data-v="attendre">Attendre</button><button class="fs-btn" data-act="pol" data-a="${a}" data-v="urgence">Import d’urgence</button></div>
              <label class="ap-sel"${tip('Fournisseur habituel : celui des commandes automatiques. Un contrat n’apparaît qu’une fois signé.')}><span>Habituel</span><select data-k="four" data-a="${a}"></select></label>
              <button class="fs-btn ap-sugg" data-act="sugg" data-a="${a}"${tip('Calcule pour vous un stock de sécurité et une quantité de commande adaptés au fournisseur habituel (délai, fiabilité, saison) pour un niveau de service d’environ 95 %. Le point de commande passe en automatique.')}>Suggérer</button>
            </div>
            ${sl('secu', 'Sécurité', 'Stock de sécurité : la réserve qu’on ne veut jamais entamer. Elle absorbe les retards de livraison et les hausses de consommation. Plus elle est haute, moins on risque la rupture, mais plus on immobilise d’argent.', hi * 0.6)}
            ${sl('pc', 'Point de commande', 'Point de commande : quand (stock + commandes en route) passe sous ce niveau, on commande. En automatique : consommation lissée × délai de livraison attendu + stock de sécurité. Un nombre fixe le fige.', hi, 'Revenir au calcul automatique : consommation × délai + stock de sécurité.')}
            ${sl('qte', 'Quantité', 'Quantité de chaque commande automatique. En automatique : 10 jours de consommation (au moins le lot minimum du fournisseur). Grosse quantité = moins de commandes mais plus de stock.', hi * 0.6, 'Revenir à 10 jours de consommation.')}
            <div class="ap-note" data-k="sugNote" hidden></div>
          </div>
          <details class="ap-det" open><summary${tip('Les offres des fournisseurs pour la quantité demandée : contrat (prix négocié, engagement mensuel ferme), spot (prix du marché), import (toujours disponible, +35 %), import d’urgence. Le prix est figé à la commande ; la commande est payée à la réception.')}>Offres et commande manuelle ⓘ</summary>
            <div class="ap-qrow"><label${tip('Quantité à commander à la main. Arrondie au lot minimum du fournisseur. Les offres ci-dessous sont chiffrées pour cette quantité.')}><span class="fs-lab">Quantité à commander</span><input type="number" min="1" step="1" data-k="qty" data-a="${a}"> <small>${esc(s.arts[a].unite)}</small></label><button class="fs-btn ap-mini" data-act="qtyFill" data-a="${a}"${tip('Reprendre la quantité de commande automatique.')}>= quantité auto</button></div>
            <div class="ap-offres" data-k="offres"></div>
          </details>
        </section>`
      }).join('') || '<div class="ap-vide">Aucun article à approvisionner.</div>'
    }

    function paintAchats() {
      const s = A0(); if (!s) return
      buildAchats(s)
      const vues = Object.fromEntries(Appro.vue(s).map((v) => [v.art, v]))
      for (const a in s.arts) paintArt(s, a, vues[a])
      paintAlertes(s)
      paintCout(s)
      setHTML(Q('journal'), s.journal.slice(0, 6).map((j) => `<div><small>${esc(Appro.MOIS[(s.m0 + j.m) % 12].slice(0, 4))}. j${j.d}</small> ${esc(j.t)}</div>`).join('') || '<div><small>Rien à signaler.</small></div>')
    }

    function paintAlertes(s) {
      const L = Appro.alertes(s), ico = { rupture: '■', critique: '▲', penurie: '◆', saison: '◇', bas: '●', surstock: '○' }
      const nom = { rupture: 'Rupture', critique: 'Sécurité entamée', penurie: 'Pénurie', saison: 'Saison basse', bas: 'Stock bas', surstock: 'Surstock' }
      const tipN = { rupture: 'La matière manque : la production s’arrête.', critique: 'Le stock de sécurité est entamé.', penurie: 'Une pénurie (annoncée ou en cours) réduit l’offre et fait monter les prix spot.', saison: 'La récolte ou la production du fournisseur habituel va baisser le mois prochain : délais plus longs, offre réduite.', bas: 'Sous le point de commande : une commande doit partir.', surstock: 'Au-dessus de la capacité de stockage.' }
      const top = L.slice(0, 5)
      setHTML(Q('alertes'), L.length
        ? top.map((x) => `<div class="ap-al ${x.niveau}" data-act="goto" data-a="${esc(x.art)}"${tip(tipN[x.niveau] + ' Cliquez pour aller à l’article.')}><b>${ico[x.niveau]} ${nom[x.niveau]}</b><span>${esc(x.msg)}</span></div>`).join('') + (L.length > top.length ? `<div class="ap-al more">… et ${L.length - top.length} autre${L.length - top.length > 1 ? 's' : ''} alerte${L.length - top.length > 1 ? 's' : ''}.</div>` : '')
        : `<div class="ap-al calme"${tip('Aucune rupture, aucun stock sous le point de commande, aucune pénurie annoncée.')}><b>✓ Aucune alerte</b><span>Les approvisionnements sont sous contrôle.</span></div>`)
    }

    const busy = (el) => !!el && (el === document.activeElement || el.dataset.drag === '1')

    function paintArt(s, a, v) {
      const root = art(a); if (!root || !v) return
      const k = (n) => root.querySelector(`[data-k="${n}"]`)
      const st = s.stocks[a], A = s.arts[a], u = unite(A.unite), g = jauge(v), E = ETATS[v.etat] || ETATS.ok, fl = Appro.flux(s, a)
      const f = Appro.fournisseurParDefaut(s, a), prev = Appro.previsions(s, a, 12)
      setText(k('nom'), v.nom)
      setText(k('type'), v.type === 'intermediaire' ? 'produit intermédiaire' : 'matière première')
      setAttr(k('type'), 'title', v.type === 'intermediaire' ? 'Produit intermédiaire : stocké ici, et soit acheté, soit fabriqué sur place par une recette (ex. granulés à partir du naphta).' : 'Matière première : achetée à des fournisseurs, consommée par la production.')
      const ev = s.mk[a].ev, chips = []
      if (v.penurie) chips.push(`<span class="ap-chip bad"${tip('Une pénurie est en cours : l’offre locale est réduite et le prix spot monte. L’import reste disponible (+35 %).')}>Pénurie en cours</span>`)
      else if (v.annonce && ev) chips.push(`<span class="ap-chip warn"${tip('Une pénurie a été annoncée (bulletin) : elle commencera dans ce délai. Il est encore temps de constituer du stock ou de signer un contrat.')}>Pénurie ${echeance(ev.debut - s.t)}</span>`)
      if (f && f.local && f.saison[(s.m0 + s.m) % 12] < 0.6) chips.push(`<span class="ap-chip warn"${tip('C’est la basse saison du fournisseur habituel (récolte basse) : offre réduite, délais allongés.')}>Basse saison</span>`)
      setHTML(k('chips'), chips.join(''))
      const et = k('etat'); setText(et, E.nom); et.className = 'ap-etat ' + E.cls; setAttr(et, 'title', E.tip)
      setAttr(k('gauge'), 'title', `Niveau du stock : ${fmtN(v.niveau)}${u} (${v.max ? fmtPct(v.remplissage) + ' de la capacité' : 'capacité non limitée'}).\nTrait rouge : stock de sécurité (${fmtN(v.secu)}${u}).\nTrait noir : point de commande (${fmtN(v.pc)}${u}).\nFin de la barre : capacité de stockage${v.max ? ' (' + fmtN(v.max) + u + ')' : ''}.\nCouleur : vert correct, jaune sous le point de commande, orange sous la sécurité, rouge rupture, bleu surstock.`)
      setText(k('niv'), fmtN(v.niveau) + u)
      setText(k('gpct'), v.max ? fmtPct(v.remplissage) + ' de la capacité' : '')
      const fill = k('fill'); fill.style.width = (g.fill * 100).toFixed(1) + '%'; fill.className = 'ap-fill ' + g.cls
      k('mSecu').style.left = (g.secu * 100).toFixed(1) + '%'; k('mPc').style.left = (g.pc * 100).toFixed(1) + '%'
      const mx = k('mMax'); mx.hidden = g.max == null || g.max > 0.995; mx.style.left = g.max == null ? '100%' : (g.max * 100).toFixed(1) + '%'
      setHTML(k('leg'), `<span class="secu">Sécurité ${fmtN(v.secu)}${u}${st.ema > 1e-9 ? ' (' + fmtJours(v.secu / st.ema) + ')' : ''}</span><span class="pc">Commande à ${fmtN(v.pc)}${u}${typeof st.pc === 'number' ? '' : ' (auto)'}</span>${v.max ? `<span class="max">Capacité ${fmtN(v.max)}${u}</span>` : ''}`)

      const cv = couvertureNiveau(v.couverture), put = (id, big, small, title, cls) => { const c = k(id); setText(c.querySelector('b'), big); setText(c.querySelector('small'), small); setAttr(c, 'title', title); c.className = 'ap-f' + (cls ? ' ' + cls : '') }
      put('fCouv', v.couverture == null ? '—' : fmtJours(v.couverture), st.ema > 1e-9 ? 'à ' + fmtN(st.ema) + u + ' par jour' : 'pas de consommation',
        `Couverture : combien de jours de production le stock actuel permet de tenir, au rythme de consommation lissé${st.ema > 1e-9 ? ' (' + fmtN(st.ema) + u + ' par jour)' : ''}. Sous 3 jours : rupture proche. Au-dessus de 60 jours : de l’argent dormant. (C’est aussi le temps que met une unité à traverser le stock : loi de Little.)`, cv === 'bad' ? 'bad' : cv === 'warn' ? 'warn' : '')
      const cmds = s.cmd.filter((c) => c.art === a && c.etat === 'enCours').sort((x, y) => x.arrivee - y.arrivee)
      put('fRoute', v.enRoute > 0 ? fmtN(v.enRoute) + u : 'rien', v.prochaine ? 'prochaine ' + echeance(v.prochaine.jours) + ' · ' + fmtN(v.prochaine.qte) + u : 'aucune commande en cours',
        'Quantité commandée mais pas encore reçue. Elle est payée à la réception, au prix figé le jour de la commande.' + (cmds.length ? '\n' + cmds.map((c) => '• ' + fmtN(c.livre) + u + ' ' + echeance(Math.max(0, c.arrivee - s.t)) + ' (' + (MODES[c.mode] || c.mode).toLowerCase() + ', ' + fmtPrix(c.prix) + '/' + A.unite + (c.retard ? ', retard ' + c.retard + ' j' : '') + ')').join('\n') : ''))
      put('fDispo', v.dispo == null ? '—' : fmtPct(v.dispo), f ? f.nom : 'aucun fournisseur',
        `Part de l’offre du fournisseur habituel réellement disponible aujourd’hui (saison × pénurie éventuelle). Sous 50 %, les livraisons sont réduites et les délais s’allongent.\nCourbe : disponibilité de ce fournisseur sur les 12 prochains mois, le point est ce mois-ci, les zones rouges sont les mois de récolte basse.\n${dispoTexte(prev)}`, v.dispo != null && v.dispo < 0.5 ? 'bad' : v.dispo != null && v.dispo < 0.8 ? 'warn' : '')
      setHTML(k('spark'), sparkSVG(prev, 118, 24))
      const pr = v.prixSpot != null && v.valeur ? v.prixSpot / v.valeur - 1 : 0
      put('fPrix', v.prixSpot != null ? fmtPrix(v.prixSpot) + '/' + A.unite : '—', 'prévu ' + fmtPrix(v.valeur) + ' · ' + fmtPctSigne(pr, 1),
        `Prix proposé aujourd’hui par le fournisseur habituel, face au prix prévu (le « standard » de l’article : ${fmtPrix(v.valeur)} par ${A.unite}). Pour le spot : marché + tension saisonnière + pénurie. Le prix est figé le jour de la commande.`, pr > 0.15 ? 'bad' : pr > 0.05 ? 'warn' : pr < -0.03 ? 'good' : '')
      put('fCump', fmtPrix(v.cump) + '/' + A.unite, 'vs prévu ' + fmtPctSigne(v.ecartPct, 1),
        'Coût moyen pondéré du stock (CUMP) : le prix moyen payé pour ce qui est en stock. Une matière achetée cher reste chère dans le stock tant qu’elle n’est pas consommée. C’est ce coût qui entre dans le « réalisé ».', v.ecartPct > 0.05 ? 'warn' : '')
      put('fRot', v.rotation == null ? '—' : '× ' + fmtDec(v.rotation, 1) + ' /an', 'stock : ' + fmtEur(fl.valeur),
        'Rotation : combien de fois le stock est renouvelé en un an, au rythme actuel. Haute = peu d’argent immobilisé (juste-à-temps, mais fragile) ; basse = gros stock. Valeur du stock : niveau × coût moyen.')

      // réglages : on ne réécrit jamais un champ que l'on est en train de manipuler
      const au = k('auto'); if (!busy(au) && au.checked !== !!st.auto) au.checked = !!st.auto
      root.querySelectorAll('[data-act="pol"]').forEach((b) => b.classList.toggle('on', b.dataset.v === (st.politique || 'attendre')))
      const sel = k('four'), opts = fournisseursDe(s, a).filter((x) => x.actif).map((x) => `<option value="${esc(x.id)}">${esc(x.nom)} (${(MODES[x.mode] || x.mode).toLowerCase()})</option>`).join('')
      if (!busy(sel)) { if (sel._h !== opts) { sel.innerHTML = opts; sel._h = opts } if (f && sel.value !== f.id) sel.value = f.id }
      const sl = (n, val, out, auto) => { const el = k(n); if (!busy(el)) el.value = Math.round(val); setText(k(n + 'O'), out); const b = root.querySelector(`[data-act="${n}Auto"]`); if (b) { b.classList.toggle('on', auto); b.disabled = auto } }
      sl('secu', st.secu, fmtN(st.secu) + u + (st.ema > 1e-9 ? ' · ' + fmtJours(st.secu / st.ema) : ''), false)
      sl('pc', v.pc, (typeof st.pc === 'number' ? '' : 'auto · ') + fmtN(v.pc) + u, typeof st.pc !== 'number')
      const qAuto = typeof st.qte !== 'number', qEff = qAuto ? Math.max(f ? f.lot : 1, st.ema * s.P.jourCycle) : st.qte
      sl('qte', qEff, (qAuto ? 'auto · ' : '') + fmtN(qEff) + u, qAuto)

      // commande manuelle
      const qi = k('qty')
      if (ui.qty[a] == null) ui.qty[a] = Math.max(1, Math.round(qEff))
      if (!busy(qi) && Number(qi.value) !== ui.qty[a]) qi.value = ui.qty[a]
      const qty = Math.max(1, Number(ui.qty[a]) || 1)
      setHTML(k('offres'), offresHTML(s, a, qty, v))
    }

    function offresHTML(s, a, qty, v) {
      const A = s.arts[a], fs = fournisseursDe(s, a), liste = Appro.comparer(s, a, qty), u = ' ' + A.unite
      const vivantes = liste.map((d, i) => ({ d, f: fs[i] || null })).filter((x) => x.d.ok && x.d.mode !== 'urgence' && x.d.livre > 0)
      const meilleurPrix = vivantes.length ? vivantes.reduce((m, x) => (x.d.prixUnit < m.d.prixUnit ? x : m)).d.four : null
      const plusRapide = vivantes.length ? vivantes.reduce((m, x) => (x.d.delai < m.d.delai ? x : m)).d.four : null
      const st = s.stocks[a], place = st.max != null ? Math.max(0, st.max - st.niveau - Appro.enRoute(s, a)) : null
      const rows = liste.map((d, i) => {
        const f = fs[i] || null, id = f ? f.id : 'urgence'
        const mode = d.ok ? d.mode : f ? f.mode : 'urgence'
        const tags = (id === v.fournisseur ? `<i class="ap-tag"${tip('Fournisseur habituel : celui des commandes automatiques.')}>habituel</i>` : '') + (id === meilleurPrix && vivantes.length > 1 ? `<i class="ap-tag good"${tip('Le prix unitaire le plus bas parmi les offres disponibles.')}>meilleur prix</i>` : '') + (id === plusRapide && vivantes.length > 1 ? `<i class="ap-tag good"${tip('Le délai de livraison le plus court parmi les offres (hors urgence).')}>plus rapide</i>` : '')
        const nom = `<td class="ap-o-n"><span class="ap-mode ${mode}"${tip(mode === 'contrat' ? 'Contrat : prix négocié (−8 %), priorité de livraison en cas de pénurie, mais volume mensuel ferme à payer même sans besoin.' : mode === 'spot' ? 'Spot : prix du marché au jour le jour, sans engagement, mais sensible aux chocs et aux saisons.' : mode === 'import' ? 'Import : toujours disponible (même en pénurie locale), mais 35 % plus cher et délai court.' : 'Import d’urgence : 5 jours de consommation, livrés en 3 jours, 35 % plus cher que le prévu. À réserver aux ruptures.')}>${MODES[mode] || mode}</span> <span>${esc(f ? f.nom : 'Import d’urgence')}</span> ${tags}</td>`
        if (!d.ok) { // contrat non signé : on montre ses conditions, pas un devis
          const px = Appro.prixFour(s, f), disp = Appro.dispoFour(s, f)
          return `<tr class="ap-o off">${nom}<td>${fmtPrix(px)}<small class="${px < A.valeur ? 'pos' : 'neg'}">${fmtPctSigne(px / A.valeur - 1, 0)}</small></td><td>${fmtN(f.delai)} j<small>nominal</small></td><td>${fmtPct(disp)}</td><td colspan="2" class="ap-o-e"${tip('Engagement ferme : ce volume est dû chaque mois et payé même si vous n’en avez pas besoin (take-or-pay), au prix de contrat.')}>engagement ${fmtN(f.engage)}${u}/mois</td><td class="ap-o-a">${btn('Signer', `data-act="sign" data-four="${esc(f.id)}"`, { key: 'sign:' + f.id, tip: 'Signer le contrat « ' + f.nom + ' » : prix −8 %, priorité de livraison, mais ' + fmtN(f.engage) + ' ' + A.unite + ' par mois payés même sans besoin.' })}</td></tr>`
        }
        const partiel = d.fill < 1, trop = place != null && d.livre > place + 1e-6
        return `<tr class="ap-o">${nom}
          <td${tip('Prix unitaire figé à la commande, et écart avec le prix prévu (' + fmtPrix(A.valeur) + ').')}>${fmtPrix(d.prixUnit)}<small class="${d.prime > 0.02 ? 'neg' : d.prime < -0.02 ? 'pos' : ''}">${fmtPctSigne(d.prime, 0)}</small></td>
          <td${tip('Délai de livraison (allongé en basse saison)' + (d.retardPossible ? '. Fiabilité ' + fmtPct(d.fiab) + ' : jusqu’à +' + d.retardPossible + ' j de retard possible.' : '.'))}>${fmtN(d.delai)} j<small>${d.retardPossible ? 'retard jusqu’à +' + d.retardPossible + ' j' : 'fiable'}</small></td>
          <td${tip('Part de l’offre disponible chez ce fournisseur aujourd’hui.')}>${fmtPct(d.dispo)}</td>
          <td${tip(partiel ? 'Sous 50 % de disponibilité, la livraison est réduite : vous ne recevrez qu’une partie de la quantité commandée (et ne paierez que cela).' : 'Quantité reçue (arrondie au lot minimum du fournisseur : ' + (f ? fmtN(f.lot) : '1') + u + ').')}>${fmtN(d.livre)}${trop ? `<small class="neg" title="${esc('La place libre dans le stock (capacité − niveau − commandes en route) est de ' + fmtN(place) + u + ' : la commande sera réduite pour ne pas dépasser la capacité de stockage.')}">place : ${fmtN(place)}</small>` : partiel ? `<small class="neg">partiel ${fmtPct(d.fill)}</small>` : `<small>lot ${f ? fmtN(f.lot) : 1}</small>`}</td>
          <td${tip('Total payé à la réception : quantité livrée × prix figé.')}><b>${fmtEur(d.total)}</b></td>
          <td class="ap-o-a">${btn('Commander', `data-act="cmd" data-a="${a}" data-four="${esc(id)}"`, { cls: mode === 'urgence' ? 'warn' : '', tip: 'Passer la commande de ' + fmtN(qty) + u + ' chez ce fournisseur : arrivée ' + echeance(d.delai) + ', payée à la réception.' })}${mode === 'contrat' ? btn('Résilier', `data-act="unsign" data-four="${esc(id)}"`, { key: 'unsign:' + id, cls: 'ap-link', tip: 'Résilier le contrat : on perd le prix et la priorité de livraison, mais plus d’engagement mensuel.' }) : ''}</td></tr>`
      }).join('')
      return `<table class="ap-ot"><thead><tr><th>Offre</th><th>Prix</th><th>Délai</th><th>Dispo</th><th>Livré</th><th>Total</th><th></th></tr></thead><tbody>${rows}</tbody></table>`
    }

    function paintCout(s) {
      const E = Appro.ecart(s), m = E.mois, c = E.cumul
      const tPrev = 'Coût prévu : ce que les matières consommées devaient coûter au prix standard de chaque article.', tReal = 'Coût réalisé : ce que les matières consommées ont réellement coûté (coût moyen pondéré du stock au moment de la consommation).'
      const ligne = (nom, x, t) => `<tr${tip(t)}><th>${nom}</th><td>${fmtEur(x.prevu)}</td><td>${fmtEur(x.realise)}</td><td class="${classeEcart(x.ecart)}"><b>${fmtSigne(x.ecart, fmtEur)}</b></td><td class="${classeEcart(x.ecart)}">${x.prevu ? fmtPctSigne(x.ecartPct, 1) : '—'}</td></tr>`
      const ventil = (nom, a, b, t) => `<tr${tip(t)}><th>${nom}</th><td class="${classeEcart(a)}">${fmtSigne(a, fmtEur)}</td><td class="${classeEcart(b)}">${fmtSigne(b, fmtEur)}</td></tr>`
      const T = (x) => x.parMode
      setHTML(Q('cout'), `<div class="ap-cgrid">
        <table class="ap-ct"><thead><tr><th></th><th${tip(tPrev)}>Prévu</th><th${tip(tReal)}>Réalisé</th><th${tip('Écart = réalisé − prévu. En rouge : on a dépensé plus que prévu ; en vert : moins.')}>Écart</th><th></th></tr></thead><tbody>
          ${ligne('Ce mois', m, 'Matières consommées depuis le début du mois en cours.')}${ligne('Depuis le début', c, 'Cumul depuis le début de la partie.')}</tbody></table>
        <table class="ap-ct ap-vt"><thead><tr><th${tip('D’où vient l’écart d’achat ? Chaque ligne est (prix payé − prix prévu) × quantité reçue, selon le type de fournisseur ; plus la possession du stock et les pénalités de contrat. Positif = surcoût.')}>Ventilation de l’écart ⓘ</th><th>Ce mois</th><th>Depuis le début</th></tr></thead><tbody>
          ${ventil('Contrat', T(m).contrat, T(c).contrat, 'Écart de prix sur les livraisons reçues au titre des contrats (prix négocié −8 % : normalement une économie).')}
          ${ventil('Spot', T(m).spot, T(c).spot, 'Écart de prix sur les achats au prix du marché : chocs de prix et tension saisonnière.')}
          ${ventil('Import', T(m).import, T(c).import, 'Surcoût des achats à l’import (prix de référence +35 %).')}
          ${ventil('Import d’urgence', T(m).urgence, T(c).urgence, 'Surcoût des imports d’urgence déclenchés par une rupture' + (m.nUrg ? ' (' + m.nUrg + ' ce mois)' : '') + '.')}
          ${ventil('Possession du stock', m.possession, c.possession, 'Coût de possession du stock : 1,5 % de sa valeur par mois (entrepôt, assurance, argent immobilisé).')}
          ${ventil('Pénalités de contrat', m.penalites, c.penalites, 'Volume ferme d’un contrat non prélevé, payé quand même en fin de mois (take-or-pay).')}
        </tbody></table></div>
        <div class="ap-cfoot"><span${tip('Achats reçus (payés) depuis le début du mois.')}>Achats du mois : <b>${fmtEur(m.achats)}</b></span><span${tip('Valeur des stocks de tous les articles, au coût moyen pondéré : de la trésorerie immobilisée (besoin en fonds de roulement).')}>Stocks : <b>${fmtEur(Appro.valeurStocks(s))}</b></span><span${tip('Jours où au moins une matière a manqué ce mois-ci.')}>Jours de rupture : <b>${fmtN(m.jRupt)}</b></span></div>`)
    }

    /* ================= BUREAU D'ÉTUDES ================= */
    const CHGT_PAR_JOUR = 2 // hypothèse affichée : deux changements de série par jour sur 16 h d'ouverture
    const ROLES = { ingenieur: { pluriel: 'Ingénieurs', nom: 'ingénieur' }, dessinateur: { pluriel: 'Dessinateurs', nom: 'dessinateur' } }
    const CAO_COURT = ['DAO 2D', 'CAO 3D', 'CAO 3D + simulation']
    const NOMS_CHGT = ['Standard', 'Rapide 1', 'Rapide 2']
    const idPresse = (b) => Object.keys(b.presses)[0] || 'p1'
    /** capacité de la presse si elle était réglée au niveau i de changement rapide */
    const capaciteNiveau = (b, i) => { const pid = idPresse(b); return Bureau.capacitePresse(Object.assign({}, b, { presses: { [pid]: { chgt: i } } }), pid, { changementsParJour: CHGT_PAR_JOUR }) }
    /** bouton d'un choix à trois états (changement de série, CAO) ; `key` ⇒ confirmation en deux temps */
    function choix(act, i, titre, detail, o) {
      const armed = o.key && estArme(o.key)
      return `<button class="fs-btn${o.on ? ' on' : ''}${armed ? ' armed' : ''}" data-act="${act}" data-v="${i}"${o.key ? ` data-key="${esc(o.key)}"` : ''}${o.tip ? tip(armed ? 'Cliquez encore pour confirmer. ' + o.tip : o.tip) : ''}${o.off ? ' disabled' : ''}><b>${armed ? 'Confirmer ?' : esc(titre)}</b><small>${esc(detail)}</small></button>`
    }

    function paintBureau() {
      const b = B0(); if (!b) return
      const E = Bureau.etat(b), P = b.P, cm = E.coutMensuel

      /* équipe : un seul bloc */
      setHTML(Q('equipe'), Object.keys(ROLES).map((r) => {
        const def = P.postes[r], R = ROLES[r], n = E.effectif[r], recs = E.recrutements.filter((x) => x.role === r), cR = coutRecrutement(P, r), cL = coutLicenciement(b, r)
        return `<div class="ap-role"><div class="ap-rn"><b>${R.pluriel}</b><small${tip('Salaire chargé par mois et par personne ; chaque recrue arrive avec une compétence tirée entre 0,8 et 1,2, et un salaire proportionnel.')}>${fmtEur(def.salaire)} /mois</small></div>
          <div class="ap-rc"${tip('Effectif en poste : leurs heures productives font avancer les études.')}><b>${n}</b>${recs.length ? `<small class="ap-rec"${tip('Recrutement en cours : le cabinet est déjà payé ; la recrue arrive à la date indiquée.')}>+${recs.length} en route : ${recs.map((x) => fmtN(x.jours) + ' j').join(', ')}</small>` : '<small>en poste</small>'}</div>
          <div class="ap-bb">${btn('− Licencier', `data-act="lic" data-role="${r}"`, { key: 'lic:' + r, off: n === 0, tip: 'Licencier le dernier embauché : indemnité de ' + fmtN(P.licenciement) + ' mois de salaire, soit environ ' + fmtEur(cL) + ', payée tout de suite.' + (n === 1 ? ' Attention : sans ' + R.nom + ', plus aucune nouvelle référence ne peut être étudiée.' : '') })}
          ${btn('+ Recruter · ≈ ' + fmtEur(cR), `data-act="rec" data-role="${r}"`, { cls: 'go', tip: 'Recruter via un cabinet : environ ' + fmtEur(cR) + ' (' + fmtDec(def.recrutement, 1) + ' mois de salaire, payés tout de suite). La recrue arrive dans ' + def.delai + ' jours ouvrés. Il faut au moins un ingénieur et un dessinateur.' })}</div></div>`
      }).join(''))

      /* outils de conception : un niveau de CAO, un assistant IA */
      const cur = b.cao.niveau, nxt = b.cao.prochain, cible = nxt ? nxt.niveau : cur
      const caoBtns = P.cao.map((c, n) => {
        const cout = c.achat - P.cao[cible].achat, nom = CAO_COURT[n] || c.nom
        const detail = n === cur ? 'en service' : nxt && n === nxt.niveau ? 'formation : ' + fmtN(E.caoProchain ? E.caoProchain.jours : 0) + ' j' : n < cible ? 'dépassé' : fmtEur(cout)
        return choix('cao', n, nom, detail, { key: n > cible ? 'cao:' + n : '', on: n === cible, off: n <= cible, tip: c.nom + ' : études plus rapides, licence ' + fmtEur(c.licence) + ' par poste et par mois.' + (n > cible ? ' Achat de ' + fmtEur(cout) + ', payé tout de suite, puis ' + P.formation.cao + ' jours de formation.' + decouvert(cout) : '') })
      }).join('')
      const iaOn = b.ia.actif || !!b.ia.prochain, ia1 = estArme('ia1')
      const fx = effetsConception(P, cible, iaOn), attente = !!nxt || !!b.ia.prochain // effets une fois les formations terminées
      setHTML(Q('outils'), `<div class="ap-tools">
          <div class="ap-seg ap-seg3" data-k="cao"${tip('Niveau du logiciel de CAO : il se rachète vers le haut, jamais vers le bas. Le nouveau niveau sert après ' + P.formation.cao + ' jours de formation.')}>${caoBtns}</div>
          <label class="ap-chk ap-ia"${tip('Assistant IA de conception : il accélère encore le dessin (−' + Math.round((1 - P.ia.dessin) * 100) + ' %) et un peu la conception (−' + Math.round((1 - P.ia.ing) * 100) + ' %), mais ajoute +' + Math.round(P.ia.erreur * 100) + ' points de risque d’erreur, donc de reprise. Intégration ' + (b.ia.paye ? 'déjà payée (gratuit à réactiver)' : fmtEur(P.ia.achat) + ', payée tout de suite') + ', puis ' + fmtEur(P.ia.licence) + ' par poste et par mois.')}><input type="checkbox" data-k="ia"${iaOn ? ' checked' : ''}> Assistant IA de conception <small>${iaOn ? (b.ia.prochain ? 'intégration : ' + fmtN(E.iaProchain) + ' j' : 'actif') : ia1 ? 'cliquez encore pour confirmer (' + fmtEur(P.ia.achat) + ')' : b.ia.paye ? 'gratuit à réactiver' : fmtEur(P.ia.achat) + ' à l’intégration'}</small></label>
        </div>
        <div class="ap-fx${fx.risque > 0.1 ? ' warn' : ''}"${tip('Effet des réglages actuels : l’assistant IA et les logiciels de CAO font gagner du temps sur les études ; l’assistant augmente le risque de reprise (+' + Math.round((P.reprise - 1) * 100) + ' % d’heures), que la simulation de CAO 3D atténue.')}>${fx.gain < 0.005 ? 'Études à la vitesse de base' : 'Études environ <b>' + fmtPct(fx.gain) + '</b> plus rapides'}${attente ? ' (une fois la formation terminée)' : ''} · risque de reprise <b>${fmtPct(fx.risque, 1)}</b>${fx.risque > 0.1 ? ' : à surveiller' : ''}.</div>`)

      /* presse : changement de série en 3 boutons, avec la capacité qui en résulte */
      const pid = idPresse(b), pr = b.presses[pid] || {}, H = P.chgtHeures, F = P.chgtFacteur
      setHTML(Q('presse'), `<div class="ap-seg ap-seg3" data-k="chgt"${tip('Changement de série : changer de moule sur la presse (une autre référence) l’immobilise, ' + fmtDec(H, 1) + ' h en standard. Un équipement de changement rapide réduit ce temps (rapide 1 : ' + fmtDec(H * F[1], 1) + ' h ; rapide 2 : ' + fmtDec(H * F[2], 1) + ' h) et rend du temps de presse. Dans cette version le réglage est sans coût.')}>${F.map((f, i) => { const c = capaciteNiveau(b, i); return choix('chgt', i, NOMS_CHGT[i] || 'Niveau ' + i, fmtDec(H * f, 1) + ' h · × ' + fmtDec(c.mult, 2), { on: i === (pr.chgt || 0), tip: 'Un changement dure ' + fmtDec(H * f, 1) + ' h. À ' + CHGT_PAR_JOUR + ' changements par jour sur 16 h d’ouverture, la presse garde ' + fmtPct(c.mult) + ' de sa capacité (' + fmtDec(c.heuresPerdues, 1) + ' h perdues par jour).' }) }).join('')}</div>
        <div class="ap-hint">Capacité de la presse après changements de série (hypothèse : ${CHGT_PAR_JOUR} par jour, 16 h d’ouverture). Sert à ajuster la cadence.</div>`)

      /* synthèse : références disponibles, coût mensuel */
      setHTML(Q('synth'), `${E.references > 0 ? `<div${tip('Références disponibles : ce que le commerce peut vendre. Elles viennent du travail du bureau d’études.')}><span class="fs-lab">Références disponibles</span><b>${E.references}</b></div>` : ''}
        <div${tip('Coût mensuel du bureau : salaires, licences des logiciels (par poste) et stockage des outillages. Prélevé chaque jour sur la trésorerie.')}><span class="fs-lab">Coût mensuel du bureau</span><b>${fmtEur(cm.salaires + cm.licences + cm.stockage)}</b><small>salaires ${fmtEur(cm.salaires)} · logiciels ${fmtEur(cm.licences)}${cm.stockage ? ' · stockage ' + fmtEur(cm.stockage) : ''}</small></div>`)
    }

    /* ================= boucle de mise à jour ================= */
    function paintHead() {
      const s = A0(), b = B0()
      const jour = s ? Appro.nomMois(s) + ' · jour ' + Math.min(Appro.JOURS, s.d + 1) + ' / ' + Appro.JOURS : b ? 'jour ' + Math.min(Bureau.JOURS, b.d + 1) : ''
      const cash = G.co ? ' · trésorerie ' + fmtEur(G.co.cash) : ''
      const el = Q('sub'); setText(el, maj(jour) + cash); el.classList.toggle('neg', !!(G.co && G.co.cash < 0))
      setAttr(el, 'title', 'Date de jeu et trésorerie : les achats sont payés à la réception ; les décisions du bureau d’études (recrutements, logiciels, assistant IA) tout de suite.')
    }
    function paintDots() {
      const s = A0()
      if (s) {
        const L = Appro.alertes(s), d = btnA.querySelector('.ap-dot'), grave = L.filter((x) => x.niveau === 'rupture' || x.niveau === 'critique').length
        d.hidden = L.length === 0; d.classList.toggle('hot', grave > 0)
        setAttr(btnA, 'title', 'Achats : stocks de matières, commandes, fournisseurs et contrats.' + (L.length ? '\n' + L.length + ' alerte' + (L.length > 1 ? 's' : '') + (grave ? ' dont ' + grave + ' grave' + (grave > 1 ? 's' : '') + ' (rupture ou stock de sécurité entamé)' : '') + ' : ' + L[0].msg : '\nAucune alerte.'))
      }
    }
    function update() {
      paintDots()
      if (!ui.open) return
      paintHead()
      if (ui.open === 'achats') paintAchats(); else paintBureau()
    }
    const timer = setInterval(() => { if (!document.hidden) update() }, 250)

    /* ================= actions ================= */
    function setSlider(el) {
      const s = A0(), a = el.dataset.a, k = el.dataset.k, v = Math.round(Number(el.value))
      if (!s || !s.stocks[a]) return
      Appro.reglerStock(s, a, { [k]: v })
    }
    panel.addEventListener('input', (e) => {
      const el = e.target
      if (el.matches('input[type="range"][data-a]')) { setSlider(el); update(); return }
      if (el.matches('input[data-k="qty"]')) { ui.qty[el.dataset.a] = Math.max(1, Number(el.value) || 1); update(); return }
    })
    panel.addEventListener('change', (e) => {
      const el = e.target, s = A0()
      if (el.matches('input[data-k="auto"]')) { Appro.reglerStock(s, el.dataset.a, { auto: el.checked }); toast(el.checked ? 'Réappro automatique activé.' : 'Réappro automatique coupé : vous commandez à la main.'); update() }
      else if (el.matches('select[data-k="four"]')) { Appro.reglerStock(s, el.dataset.a, { four: el.value }); update() }
      else if (el.matches('input[data-k="ia"]')) {
        const b = B0(), on = el.checked
        if (on && !b.ia.paye && !confirmer('ia1')) { el.checked = false; return } // première intégration payante : confirmation en deux temps
        const r = Bureau.activerIA(b, on)
        if (!r.ok) { toast(r.raison || 'Impossible.', 'bad'); el.checked = !on; update(); return }
        if (on) { payer('Bureau d’études : assistant IA de conception (intégration)', r.cout); toast(`Assistant IA de conception : ${r.cout ? 'intégration ' + fmtEur(r.cout) + ', ' : ''}opérationnel après ${b.P.formation.ia} jours.`, 'ok') } else toast('Assistant IA coupé.')
        update()
      }
    })
    // un curseur en cours de manipulation n'est jamais réécrit (voir `busy`)
    panel.addEventListener('pointerdown', (e) => { if (e.target.matches && e.target.matches('input[type="range"]')) e.target.dataset.drag = '1' })
    const finDrag = () => panel.querySelectorAll('input[data-drag]').forEach((x) => delete x.dataset.drag)
    document.addEventListener('pointerup', finDrag); document.addEventListener('pointercancel', finDrag)

    panel.addEventListener('click', (e) => {
      if (e.target.closest('.ap-toast')) { Q('toast').hidden = true; return }
      const t = e.target.closest('[data-act]'); if (!t || t.disabled) return
      const act = t.dataset.act, a = t.dataset.a, s = A0(), b = B0()
      const key = t.dataset.key
      if (key && !confirmer(key)) return
      switch (act) {
        case 'close': close(); break
        case 'goto': { const c = art(a); if (c) c.scrollIntoView({ behavior: 'smooth', block: 'start' }); break }
        case 'pol': Appro.reglerStock(s, a, { politique: t.dataset.v }); toast(t.dataset.v === 'urgence' ? 'En cas de rupture, un import d’urgence partira tout seul (+35 %, 3 jours).' : 'En cas de rupture, on attendra la prochaine livraison.'); break
        case 'pcAuto': Appro.reglerStock(s, a, { pc: 'auto' }); break
        case 'qteAuto': Appro.reglerStock(s, a, { qte: 'auto' }); break
        case 'qtyFill': { const st = s.stocks[a], f = Appro.fournisseurParDefaut(s, a); ui.qty[a] = Math.max(1, Math.round(typeof st.qte === 'number' ? st.qte : Math.max(f ? f.lot : 1, st.ema * s.P.jourCycle))); break }
        case 'sugg': {
          const sg = Appro.suggerer(s, a), u = unite(s.arts[a].unite)
          if (!sg) { toast('Pas de fournisseur : rien à suggérer.', 'bad'); break }
          Appro.reglerStock(s, a, { secu: Math.round(sg.secu), pc: 'auto', qte: Math.round(sg.qte) })
          ui.qty[a] = Math.round(sg.qte)
          const n = art(a).querySelector('[data-k="sugNote"]'); n.hidden = false
          n.textContent = `Suggéré (service ≈ 95 %, ${sg.four.replace(/_/g, ' ')}, délai moyen ${fmtJours(sg.delai)}) : sécurité ${fmtN(sg.secu)}${u} (${fmtJours(sg.joursSecu)} de consommation), point de commande ${fmtN(sg.pc)}${u} (automatique), quantité ${fmtN(sg.qte)}${u}.`
          break
        }
        case 'cmd': {
          const qty = Math.max(1, Number(ui.qty[a]) || 1), id = t.dataset.four, urg = id === 'urgence'
          const r = Appro.commander(s, a, qty, urg ? { urgence: true } : { four: id })
          if (!r.ok) { toast('Commande impossible : ' + (r.raison || 'refusée') + '.', 'bad'); break }
          const c = r.commande, u = unite(s.arts[a].unite)
          toast(`Commande n° ${c.id} : ${fmtN(c.livre)}${u} de ${s.arts[a].nom} à ${fmtPrix(c.prix)}, arrivée ${echeance(c.arrivee - s.t)}${c.retard ? ' (retard annoncé)' : ''} ; ${fmtEur(c.livre * c.prix)} payés à la réception.`, 'ok')
          break
        }
        case 'sign': Appro.signer(s, t.dataset.four); toast('Contrat signé : prix −8 %, priorité de livraison, mais volume ferme chaque mois.', 'ok'); break
        case 'unsign': Appro.resilier(s, t.dataset.four); toast('Contrat résilié.'); break
        case 'chgt': { const n = Number(t.dataset.v); for (const p of Object.keys(b.presses).length ? Object.keys(b.presses) : ['p1']) Bureau.reglerPresse(b, p, { chgt: n }); toast('Changement de série : ' + fmtDec(Bureau.heuresChangement(b, idPresse(b)), 1) + ' h par changement.'); break }
        case 'rec': {
          const r = Bureau.recruter(b, t.dataset.role, 1)
          if (!r.ok) { toast(r.raison || 'Recrutement impossible.', 'bad'); break }
          payer('Bureau d’études : recrutement (' + ROLES[t.dataset.role].nom + ', cabinet)', r.cout)
          toast(`Recrutement lancé : ${ROLES[t.dataset.role].nom}, arrivée dans ${b.P.postes[t.dataset.role].delai} jours ; cabinet ${fmtEur(r.cout)}.`, 'ok'); break
        }
        case 'lic': {
          const r = Bureau.licencier(b, t.dataset.role, 1)
          if (!r.ok) { toast('Personne à licencier.', 'bad'); break }
          payer('Bureau d’études : indemnités de licenciement (' + ROLES[t.dataset.role].nom + ')', r.cout)
          toast(`Licenciement : indemnités ${fmtEur(r.cout)}.`); break
        }
        case 'cao': {
          const n = Number(t.dataset.v), r = Bureau.acheterCAO(b, n)
          if (!r.ok) { toast(r.raison || 'Achat impossible.', 'bad'); break }
          payer('Bureau d’études : achat ' + b.P.cao[n].nom, r.cout)
          toast(`${b.P.cao[n].nom} acheté (${fmtEur(r.cout)}) : opérationnel après ${b.P.formation.cao} jours de formation.`, 'ok'); break
        }
        default: return
      }
      update()
    })

    const api = { update, open, close, el: panel, ui }
    app.approUI = api
    update()
    return api
  }

  FS.ApproUI.mount = mount
})(typeof globalThis !== 'undefined' ? globalThis : window)
