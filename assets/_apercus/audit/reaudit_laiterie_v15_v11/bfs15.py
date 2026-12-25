import sys,io,contextlib,json,math
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
src=open('/home/user/U2/assets/_apercus/audit/reaudit_plan_laiterie_axe/controle_independant_v2.py').read()
cut=src.index("for rad in (0.3,0.4,0.5):")
g={'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:cut],g)
test=g['test']; S=g['S']
m=json.load(open('/home/user/U2/assets/phase2_hd_cloud/pilote/_meta/ferme_bovins_int_v15_meta.json'))
H=[(h[2],h[3],h[0],h[1]) for h in m['humains']]
for hw in (0.3,0.4):
  ex=[(x-hw,y-hw,x+hw,y+hw) for x,y,_,_ in H]
  for rad in (0.3,0.4,0.5):
    res,bad,_,_=test(rad,extra=ex,starts='arriere'); print('humains seuls demi-cote',hw,'rayon',rad,'ruptures',len(bad),bad)
# + vaches marche/recule/traite (corps 2.45x0.75)
mov=[v for v in m['vaches'] if v[3] in ('marche','recule')]
print('vaches mobiles',[(round(v[0],1),round(v[1],1),v[3]) for v in mov])
ex=[(x-.3,y-.3,x+.3,y+.3) for x,y,_,_ in H]
for v in mov:
    c,s=abs(math.cos(v[2])),abs(math.sin(v[2])); hx=1.22*c+.37*s; hy=1.22*s+.37*c
    ex.append((v[0]-hx,v[1]-hy,v[0]+hx,v[1]+hy))
for rad in (0.3,0.4,0.5):
    res,bad,_,_=test(rad,extra=ex,starts='arriere'); print('humains+vaches mobiles rayon',rad,'ruptures',len(bad),bad)
res,bad,_,_=test(0.3,starts='arriere'); print('sans rien',len(bad))
# distance nettoyeurs au point arriere des logettes
for l in S.logettes():
    p=S.point_arriere(l)
    for x,y,k,t in H:
        d=math.hypot(p[0]-x,p[1]-y)
        if d<1.8 and t in ('tuyau','travail_penche','brouette'): print('proche',l['rang'],l['bloc'],l['i'],'d',round(d,2),k,t)
print('dmin nettoyeurs->pts arriere:',min(math.hypot(S.point_arriere(l)[0]-x,S.point_arriere(l)[1]-y) for l in S.logettes() for x,y,k,t in H if (x,y) in ((28.4,36.4),(40.4,36.4))))
print('--- une vache mobile a la fois (rayon 0.3)')
for v in mov:
    c,s=abs(math.cos(v[2])),abs(math.sin(v[2])); hx=1.22*c+.37*s; hy=1.22*s+.37*c
    e=[(v[0]-hx,v[1]-hy,v[0]+hx,v[1]+hy)]
    res,bad,fa,fr=test(0.3,extra=e,starts='arriere'); print((round(v[0],1),round(v[1],1),v[3],round(v[2],2)),'ruptures',len(bad))
print('entree carrousel',S.point_entree_carrousel(),'sortie',S.point_sortie_carrousel())
