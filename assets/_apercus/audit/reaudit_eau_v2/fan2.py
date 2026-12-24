import json,base64,numpy as np
for mode in ['v2q3','v1']:
  for n in ['port_max','cote_nord','baie_marina','port_normal']:
    d=json.load(open(f'shots/{mode}_{n}_fl.json')); a=np.frombuffer(base64.b64decode(d['b64']),np.uint8).reshape(24,300,480,3).astype(np.float32).mean(axis=3)
    out=[]
    for lag in (1,2,4,12):
      out.append('%.1f'%np.abs(a[lag:]-a[:-lag]).mean())
    # burst pattern: per-step mean abs diff
    st=np.abs(np.diff(a,axis=0)).mean(axis=(1,2))
    print(mode,n,'MAD lag1,2,4,12:',out,'steps',' '.join('%.0f'%x for x in st))
