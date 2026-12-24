import sys,io,contextlib
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
src=open('/home/user/U2/assets/_apercus/audit/reaudit_plan_laiterie_axe/controle_independant_v2.py').read()
cut=src.index("for rad in (0.3,0.4,0.5):")
g={'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:cut],g)
test=g['test']
W11=[(28.4,33.6),(40.4,33.4)]; W12=[(28.4,34.8),(40.4,34.7)]
OTH=[(33.4,39.25),(25.9,43.2)]
for nm,W in (('v11',W11),('v12',W12)):
  for hw in (0.3,0.4):
    ex=[(x-hw,y-hw,x+hw,y+hw) for x,y in W+OTH]
    for rad in (0.3,0.4,0.5):
      res,bad,_,_=test(rad,extra=ex,starts='arriere')
      print(nm,'demi-cote',hw,'rayon',rad,'ruptures',len(bad),bad)
print('---')
import math
S=g['S']
for l in S.logettes():
    if l['bloc']==2 and l['i'] in (4,5,6) and l['rang'] in ('R2','R4'):
        p=S.point_arriere(l); print(l['rang'],l['i'],'pt arriere',tuple(round(x,2) for x in p),'d(v11)',[round(math.hypot(p[0]-w[0],p[1]-w[1]),2) for w in W11],'d(v12)',[round(math.hypot(p[0]-w[0],p[1]-w[1]),2) for w in W12])
res,bad,_,_=test(0.3,starts='arriere'); print('sans ouvrier: ruptures',len(bad))
ex=[(x-.3,y-.3,x+.3,y+.3) for x,y in W12]; 
for nm,ws in (('seul A1',W12[:1]),('seul A2',W12[1:])):
    ex=[(x-.3,y-.3,x+.3,y+.3) for x,y in ws]; r,b,_,_=test(0.3,extra=ex,starts='arriere'); print(nm,len(b),b)
# cherche decalage minimal : ouvriers a v=35.6
for dv in (1.2,1.6,2.0):
  W=[(28.4,33.6+dv),(40.4,33.4+dv)]; ex=[(x-.3,y-.3,x+.3,y+.3) for x,y in W]; r,b,_,_=test(0.3,extra=ex,starts='arriere'); print('v+',dv,W,len(b),b)
