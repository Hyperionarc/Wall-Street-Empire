import sys,json,math
sys.path.insert(0,'/home/user/U2/tools/factory_ai')
import scenes_laiterie_axe as SA
ci=SA.cam_int(); ce=SA._camera_ext()
print(type(ci), [a for a in dir(ci) if not a.startswith('_')][:20])
print(ci.p(33.4,47.2,0), ce.p(33.4,47.2,0))
import inventaire_ouvertures_laiterie as IV
att=IV.attendu(); print(len(att)); print(att[0])
