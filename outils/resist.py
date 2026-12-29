"""resist.py export.json : resistance continue des chemins de puissance (35 um externe, 17,5 um interne), grille 0,15 mm"""
import sys,json,numpy as np
from PIL import Image,ImageDraw
import scipy.sparse as sp; from scipy.sparse.linalg import spsolve; from scipy.sparse.csgraph import connected_components
d=json.load(open(sys.argv[1])); G=.15; X0,Y0=38.9,26.9; W,H=int(181/G),int(131/G); Rs=[.0172/35,.0172/17.5,.0172/17.5,.0172/35]
def res(net,A,B):
    M=[]
    for l in range(4):
        im=Image.new('1',(W,H)); dr=ImageDraw.Draw(im); P=lambda r:[((x-X0)/G,(y-Y0)/G) for x,y in r]
        for z in d['zone']:
            if z['net']==net and z['L']==l and not z['rule']:
                for o in z['fill']:
                    dr.polygon(P(o[0]),fill=1)
                    for h in o[1:]: dr.polygon(P(h),fill=0)
        for t in d['trk']:
            if t['net']==net and t['L']==l:
                a,b=P([t['a'],t['b']]); w=t['w']/G; dr.line([a,b],fill=1,width=max(1,round(w)))
                for q in(a,b): dr.ellipse([q[0]-w/2,q[1]-w/2,q[0]+w/2,q[1]+w/2],fill=1)
        for p in d['pads']:
            if p['net']==net and l in p['L']:
                for o in p['po']: dr.polygon(P(o[0]),fill=1)
        for v in d['via']:
            if v['net']==net: q=P([[v['x'],v['y']]])[0]; r=v['d']/2/G; dr.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=1)
        M.append(np.array(im))
    M=np.array(M); idx=-np.ones(M.shape,int); idx[M]=np.arange(M.sum()); n=int(M.sum()); I,J,V=[],[],[]
    for l in range(4):
        for s in((slice(None),slice(1,None)),(slice(1,None),slice(None))):
            a=idx[l][s]; b=idx[l][(slice(None),slice(None,-1)) if s[0]==slice(None) else (slice(None,-1),slice(None))]; k=(a>=0)&(b>=0); I+=list(a[k]);J+=list(b[k]);V+=[1/Rs[l]]*int(k.sum())
    for h in [(v['x'],v['y'],1/.0008) for v in d['via'] if v['net']==net]+[(p['x'],p['y'],1/.0002) for p in d['pads'] if p['net']==net and p['h']]:
        i,j=int((h[1]-Y0)/G),int((h[0]-X0)/G); q=[idx[l,i,j] for l in range(4) if idx[l,i,j]>=0]
        for a,b in zip(q,q[1:]): I.append(a);J.append(b);V.append(h[2])
    n0=n; 
    def nodes(R):
        o=[]
        for p in d['pads']:
            if p['net']==net and p['r']+'.'+p['n'] in R:
                l=p['L'][0]; a=[int((p['bb'][1]-Y0)/G)+1,int((p['bb'][3]-Y0)/G),int((p['bb'][0]-X0)/G)+1,int((p['bb'][2]-X0)/G)]; k=idx[l,a[0]:a[1],a[2]:a[3]]; o+=list(k[k>=0])
        return o
    for t,R in((n,A),(n+1,B)):
        for q in nodes(R): I.append(t);J.append(q);V.append(1e5)
    N=n+2; g=sp.coo_matrix((V+V,(I+J,J+I)),(N,N)).tocsr(); c,lab=connected_components(g); 
    if lab[n]!=lab[n+1]: return None
    k=np.where(lab==lab[n])[0]; g=g[k][:,k]; L=sp.diags(np.asarray(g.sum(1)).ravel())-g; o=int(np.where(k==n+1)[0][0]); s=int(np.where(k==n)[0][0]); keep=np.arange(len(k))!=o; r=np.zeros(len(k)); r[s]=1; x=spsolve(L.tocsr()[keep][:,keep].tocsc(),r[keep]); return 1000*x[s-(s>o)]
pads={}
for p in d['pads']: pads.setdefault(p['net'],set()).add(p['r']+'.'+p['n'])
q1=[x for x in pads['VBUS_OUT'] if x.startswith('Q1')]; T=[('VIN_PWR','USB-C -> Q1',['J15.A9','J15.B9'],[x for x in pads['VIN_PWR'] if x.startswith('Q1')]),('VBUS_OUT','Q1 -> J16',q1,['J16.1']),('VIN_PWR','USB-C -> FL3',['J15.A9','J15.B9'],['FL3.2']),('VIN_PWR','USB-C -> FL4',['J15.A9','J15.B9'],['FL4.2']),('GND_PRI','USB-C -> J16',[x for x in pads['GND_PRI'] if x.startswith('J15')],['J16.2'])]
for u in('U1.3','U10.3','U11.3','U12.3','U13.3'): T.append(('5V_ISO_SW','JP1 -> '+u,['JP1.1'],[u]))
for n in('5V_C2000','5V_ESP32'):
    c=[x for x in pads[n] if x[:2]=='JP']; e=[x for x in pads[n] if x[0]=='J' and x[1]!='P']; T.append((n,c[0]+' -> '+e[0],c,e))
for net,nom,A,B in T:
    try: r=res(net,A,B); print('%-10s %-16s %s'%(net,nom,'COUPE' if r is None else '%.2f mOhm'%r))
    except Exception as e: print(net,nom,'erreur',repr(e)[:80])
