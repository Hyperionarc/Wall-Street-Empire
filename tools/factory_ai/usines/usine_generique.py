#!/usr/bin/env python3
"""Construction générique d'une usine f2 à partir du module de type (PLAN, EQ, BUILD, ACTEURS, decor) : coque -> équipements -> signalétique / marquages -> humains."""
import usine_commun as C
from usine_commun import FZ
import usine_equip as E


def hauteur_sol(e, mod):
    return 0.0 if (e['type'] in mod.EXTERIEUR or e['id'] in getattr(mod, 'EXTERIEUR_IDS', ())) else FZ


def construire(S, mod):
    import usine_coque as K
    K.coque(S)
    for e in mod.EQ:
        e = dict(e); e['z'] = e.get('z', hauteur_sol(e, mod))
        if e['type'] == 'camion': e['type'] = e['kind_c']; mod.BUILD['camion'](S, e)
        else: mod.BUILD[e['type']](S, e)
    mod.decor(S)
    humains(S, mod)
    S.reg('sol_hall', 'sol', 5.65, 4.2, FZ, 0, raison='plancher résine du hall, même teinte que la cour au pied des quais', teinte_sol='epoxy')
    return S


def humains(S, mod):
    eqd = {e['id']: e for e in mod.EQ}; mod.PLAN['acteurs'] = []
    for a in mod.ACTEURS:
        base, over = a['spec']; spec = E.acteur_spec(base, **dict(over, id=a['id']))
        if a.get('siege'):
            ch = eqd[a['siege']]; u, v, z = E.chariot_siege(dict(ch, z=FZ)); hd = ch['hd']
        else:
            u, v, z, hd = a['u'], a['v'], a['z'], a['hd']
        S.humain(a['id'], spec, a['pose'], u, v, z, hd, frame=a.get('frame', 0), ctx=a.get('ctx'), verbe=a['verbe'], poste=a['poste'], outil=a['outil'], tenue=a['tenue'], zone=a['zone'])
        mod.PLAN['acteurs'].append(dict(id=a['id'], u=u, v=v, z=z, verbe=a['verbe'], poste=a['poste'], metier=base, pose=a['pose'], outil=a['outil'], tenue=a['tenue']))


def decor_commun(S, extra_marquages=()):
    """Extincteurs, pictogrammes, passages piétons : identiques pour tous les types, positionnés pour ne pas masquer les machines."""
    hl = S.plan['hall']
    E.extincteur(S, 7.0, hl['v0'] + 0.35, FZ, +1, 'ext1', 'u'); E.extincteur(S, hl['u0'] + 0.35, 6.0, FZ, +1, 'ext2', 'v'); E.extincteur(S, 6.3, hl['v1'] - 0.35, FZ, -1, 'ext3', 'u')
    E.signal(S, 9.0, hl['v1'] - 0.31, FZ + 2.4, 'u', -1, 'issue', 'sig_issue_int'); E.signal(S, hl['u0'] + 0.31, 3.5, FZ + 1.7, 'v', +1, 'interdit', 'sig_interdit')
    E.bande_marquage(S, 1.9, 5.85, 10.5, 5.85, 0.1, 'marq_jaune', FZ); E.bande_marquage(S, 10.0, 5.85, 10.0, 3.6, 0.1, 'marq_jaune', FZ)
    E.passage_pieton(S, 2.4, 7.0, 90, 1.2, 1.4, FZ, 5); E.passage_pieton(S, 10.2, 5.2, 90, 1.2, 0.9, FZ, 4)
