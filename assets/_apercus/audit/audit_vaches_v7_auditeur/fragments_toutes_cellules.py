import sys,pickle,time; sys.path.insert(0,'.')
exec(open('cc.py').read().split("rob=[")[0])
ver=sys.argv[1]; d=json.load(open(D[ver]+'index.json')); L=[]; n=0; t=time.time()
for e in d['entrees']:
    dirs=e['directions']; fr=e['frames']
    for rb in e['robes']:
        fn=D[ver]+f"{e['espece']}_{e['pose']}_{rb}@4x.png"
        a=np.asarray(Image.open(fn).convert('RGBA'))[...,3]
        for ri,dn in enumerate(dirs):
            for f in range(fr):
                c=a[ri*448:(ri+1)*448,f*576:(f+1)*576]>128; n+=1
                cs=comps(c)
                for k in cs[1:]:
                    if k[0]>=6: L.append((e['espece'],e['pose'],rb,dn,f,k[0],round(k[1]),round(k[2])))
pickle.dump(L,open(f'frag_{ver}.pkl','wb'))
from collections import Counter
print(ver,'cellules',n,'fragments',len(L),'%.0fs'%(time.time()-t))
tot=Counter(); 
for e in d['entrees']: tot[(e['espece'],e['pose'])]+=len(e['robes'])*len(e['directions'])*e['frames']
c=Counter((x[0],x[1]) for x in L)
for k in tot: print(k,'cellules',tot[k],'avec fragment',len({(x[2],x[3],x[4]) for x in L if (x[0],x[1])==k}), 'taille med',sorted(x[5] for x in L if (x[0],x[1])==k)[len([1 for x in L if (x[0],x[1])==k])//2] if c[k] else '-')
