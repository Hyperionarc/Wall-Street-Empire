import json, sys
A=json.load(open('out/mesures_avant.json')); B=json.load(open('out/mesures_apres.json'))
PXM=8.091
def m(v):
    c=v['calls'][-1]; z=c['t'][0]; d=v['d']; sc=c['h']/d[1]  # monde px par px image
    top=c['y']+d[3]*sc; bot=c['y']+d[5]*sc; yc=c['y']+d[8]*sc
    tz=lambda w: w*z   # écran
    ref=(v['ref']['y']-v['canvas'][1])
    # coordonnées canvas : y_ecran = c['t'][1]*y + t[3]
    sT=z*top+c['t'][3]; sB=z*bot+c['t'][3]; sY=z*yc+c['t'][3]
    return dict(h_ref=(ref-sT)/z/PXM, h_dalle=(sY-sT)/z/PXM, h_tot=(sB-sT)/z/PXM, top=sT, bot=sB, yc=sY, ref=ref, sx0=z*(c['x']+d[2]*(c['w']/d[0]))+c['t'][2], sx1=z*(c['x']+d[4]*(c['w']/d[0]))+c['t'][2], canvas=v['isCanvas'], w=c['w']*z, h=c['h']*z)
rows=[]
print('%-14s %-10s | h/dalle av->ap (m) | h/centre empr. av->ap | haut tot px av->ap | bas av->ap | yc av->ap' % ('nom','sprite'))
for k in A:
    a=m(A[k]); b=m(B[k])
    print('%-14s %-22s | %5.1f -> %5.1f (x%.2f) | %5.1f -> %5.1f | top %6.1f -> %6.1f | bot %6.1f -> %6.1f | ycdalle %6.1f -> %6.1f | ref %.0f  canvas=%s' % (k, A[k]['name'], a['h_dalle'], b['h_dalle'], b['h_dalle']/max(a['h_dalle'],.01), a['h_ref'], b['h_ref'], a['top'], b['top'], a['bot'], b['bot'], a['yc'], b['yc'], a['ref'], b['canvas']))
