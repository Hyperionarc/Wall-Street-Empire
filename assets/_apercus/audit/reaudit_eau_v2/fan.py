import json,base64,numpy as np,sys
for mode in ['v2q3','v1']:
  for n in ['port_max','cote_nord','baie_marina','port_normal']:
    d=json.load(open(f'shots/{mode}_{n}_fl.json')); a=np.frombuffer(base64.b64decode(d['b64']),np.uint8).reshape(24,300,480,3).astype(np.int16)
    df=np.abs(np.diff(a,axis=0)).max(axis=3) # 23,300,480
    chg=(df>12)
    frac_changed=chg.mean(axis=(1,2))
    # frames with any change
    nz=(frac_changed>0.0005).sum()
    # sparkle: very bright pixels count
    lum=a.mean(axis=3); bright=(lum>235).mean(axis=(1,2))
    # per-pixel flip count of brightness>200 toggles
    # temporal std of luminance per pixel, mean over pixels
    tstd=lum.std(axis=0)
    print(mode,n,'q',d['q'],'frames changed %d/23'%nz,'mean frac px diff>12: %.4f'%frac_changed.mean(),'max %.4f'%frac_changed.max(),'bright>235 %.5f'%bright.mean(),'tstd mean %.2f'%tstd.mean(),'p99 %.1f'%np.percentile(tstd,99))
