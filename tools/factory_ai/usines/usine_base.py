#!/usr/bin/env python3
"""Fond commun des plans f2 (coque, annexe, portes, escalier, voies) : les trois types d'usine partagent la MÊME empreinte (20 x 10 m) et le MÊME agencement réception / expédition sur la face +u,
seules changent la ligne de production (rangées A et B), la palette de façade et les équipements de cour. Sans bpy : importable par le vérificateur de flux."""

HALL = dict(u0=0.5, u1=10.8, v0=0.5, v1=7.9, eave=6.0, ridge=7.0, th=0.3)


def plan_f2(ident, nom, palette, points_extra=None, parking=(11.5, 15.9, 8.0, 10.0), jeu=None, echelle=None):
    pts = {'route': (19.7, 3.9), 'quai_D1': (11.5, 2.7), 'quai_D2': (11.5, 6.35), 'parking': (12.4, 8.4), 'vestiaire': (2.4, 8.35), 'sas_hall': (2.4, 7.2), 'sortie_issue': (9.0, 8.5), 'seuil_D1': (10.5, 2.7), 'seuil_D2': (10.5, 6.35)}
    pts.update(points_extra or {})
    return dict(
        id=ident, nom=nom, type_jeu='f2', emprise_cases=[2, 1], parcelle_m=[20, 10], haut_m=14.0, jeu=jeu or {}, echelle=echelle or {}, palette=palette,
        hall=dict(HALL), annexe=dict(u0=0.6, u1=4.4, v0=7.9, v1=9.8, h=3.2), parking=parking,
        portes_quai=[dict(id='D1', v=2.7, w=2.6, h=2.8, ouverte=True, role='réception des matières (camion T1)'), dict(id='D2', v=6.35, w=2.6, h=2.8, ouverte=True, role='expédition (camion T2)')],
        portes_pieton=[dict(id='Pint', u=2.4, w=0.95, h=2.15, face='+v', zone='hall', role='sas annexe -> hall'), dict(id='Pissue', u=9.0, w=1.0, h=2.15, face='+v', zone='hall', issue=True, role='issue de secours')],
        porte_annexe=dict(id='Pa', v=8.85, w=0.95, h=2.15, ouverte=True), escalier=[(4.4, 8.25), (6.5, 8.25), (6.5, 9.45), (4.4, 9.45)], points=pts)
