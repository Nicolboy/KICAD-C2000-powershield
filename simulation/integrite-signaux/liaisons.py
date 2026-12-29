"""Toutes les voies numeriques devkit C <-> shield <-> nappe <-> carte fille a 1 MHz.
python liaisons.py temoin | tout   -> resultats.json"""
import sys,pathlib,time; R=pathlib.Path(__file__).resolve().parents[3]; sys.path[:0]=[str(R/'.claude/skills/sim-spice/scripts'),str(R/'.claude/skills/sim-commun')]
from ngspice_run import lance; from simcommun import lire; import numpy as np; from concurrent.futures import ThreadPoolExecutor; from modele import *
D=ICI/'runs'; D.mkdir(exist_ok=True)
JN={'J1':'ADC1','J2':'ADC2','J3':'PWM','J4':'GPIO','J13':'LOGIC','J14':'COM','J20':'HV_IO','J21':'HT'}
ENTREES={'~{FAULT_MCU}','UART_RX_MCU','SPI_SOMI_MCU','CAN_RX_MCU','ADC_8_MCU'}
SORTIES='PWM1_A PWM1_B PWM2_A PWM2_B PWM3_A PWM3_B PWM4_A PWM4_B Stage1_EN Stage2_EN HV_EN Discharge UART_TX SPI_CLK SPI_SIMO SPI_STE CAN_TX CMP_OUT CLB_OUT'.split()
def lien():
    out=[]
    for net in [x+'_MCU' for x in SORTIES]+sorted(ENTREES):
        q=O['sh'][net]; jd=[p for p in q['pads'] if p.split('.')[0] in('J17','J18')][0]
        rs=[p for p in q['pads'] if p[0]=='R'][0]; val=float(q['comp'][rs][0].rstrip('R')); o=[n for n,z in O['sh'].items() if n!=net and any(p.split('.')[0]==rs.split('.')[0] for p in z['pads'])][0]
        ro=[p for p in O['sh'][o]['pads'] if p.split('.')[0]==rs.split('.')[0]][0]
        pin={'J17':'J1','J18':'J2'}[jd.split('.')[0]]+'.'+jd.split('.')[1]; dn=[n for n,z in O['dk'].items() if pin in z['pads']][0]
        for j in O['sh'][o]['pads']:
            if j.split('.')[0] in JN: out.append(dict(mcu=net,dk=dn,jd=jd,pin=pin,rs=rs,ro=ro,val=val,ext=o,j=j,con=JN[j.split('.')[0]],sens='entree' if net in ENTREES else 'sortie'))
    return out
def monte(k,coin,cm,f=1e6,r=None):
    s=N(); dk=s.net('dk',k['dk']); s.pieces('dk',k['dk'],dk); sh=s.net('sh',k['mcu']); s.pieces('sh',k['mcu'],sh); ex=s.net('sh',k['ext']); s.pieces('sh',k['ext'],ex)
    s.e('L',dk[k['pin']],sh[k['jd']],'5n'); s.e('R',sh[k['rs']],ex[k['ro']],r or k['val']); a=s.n(); s.e('L',ex[k['j']],a,'5n'); b=s.n(); s.ligne(a,b,cm*10,ZN*TN/1e3,TN/ZN,10.)
    mcu=[x for p,x in dk.items() if p.startswith('U1.')][0]
    if k['con']=='HT':
        n=[n for n,z in O['ht'].items() if 'J2.'+k['j'].split('.')[1] in z['pads']][0]; h=s.net('ht',n); s.pieces('ht',n,h,saut=('J2',)); s.e('L',b,h['J2.'+k['j'].split('.')[1]],'5n')
        rec=[x for p,x in h.items() if p[0] in 'UQ'][0]; ci=40. if any(p[0]=='Q' for p in h) else 4.
    else: rec=s.n(); lp,cp,_=micro(.25); s.ligne(b,rec,50,lp,cp,6.); ci=10.
    if k['sens']=='sortie': s.source(mcu,coin,f); s.e('C',rec,0,'%gp'%ci); s.e('R',rec,0,'100k'); obs=rec
    else: s.source(rec,coin,f,rs={'typ':50,'rapide':30,'lent':90}[coin],tr={'typ':1.5,'rapide':.8,'lent':4}[coin]); s.e('C',mcu,0,'6p'); obs=mcu
    return s,obs
def mesure(r,x,v,f=1e6):
    t=r.x*1e9; T0=1e9/f; y=r['V(%s)'%x]; s=r['V(src)']; g=np.arange(T0,2*T0,.1); y=np.interp(g+0,t,y); s=np.interp(g,t,s); d=s>v/2
    a=20.+T0; q=lambda z: z*v
    m=(g>=a); n=(g>=a+T0/2-1)
    def cr(u,sel,niv): # premier franchissement definitif et nombre de franchissements
        w=u[sel]; h=g[sel]; c=np.where(np.diff((w>niv).astype(int))!=0)[0]; return (h[c[0]],len(c)) if len(c) else (np.nan,0)
    M=m&(g<a+T0/2-2); B=n
    rise,k1=cr(y,M,q(.7)); r3,_=cr(y,M,q(.3)); fall,k2=cr(y,B,q(.3)); f7,_=cr(y,B,q(.7)); r1,_=cr(y,M,q(.1)); r9,_=cr(y,M,q(.9))
    _,k3=cr(y,M,q(.5)); _,k4=cr(y,B,q(.5))
    def recul(u,h): # plus grand retour en arriere (V) pendant que le signal est entre 30 et 70 %
        c=np.maximum.accumulate(u) if h else np.minimum.accumulate(u); e=(c-u) if h else (u-c); b=(u>q(.3))&(u<q(.7)); return float(e[b].max()) if b.any() else 0.
    rec=max(recul(y[M],1),recul(y[B],0))
    # marge aux seuils LVC/C2000 : plus bas niveau apres le premier passage a 2,0 V ; plus haut apres le premier passage a 0,8 V
    u,w=y[M],y[B]; bh=float(u[np.argmax(u>2.0):].min()) if (u>2).any() else 0.; bl=float(w[np.argmax(w<.8):].max()) if (w<.8).any() else 9.
    return dict(creux_haut=round(bh,2),bosse_bas=round(bl,2),recul=round(rec,3),vh=round(float(y[M][-50:].mean()),3),vmax=round(float(y.max()),3),vmin=round(float(y.min()),3),tr=float(round(r9-r1,1)),dr=float(round(rise-a,1)),df=float(round(fall-a-T0/2,1)),front=float(round(rise-r3,1)),croise=max(k1,k2,k3,k4),v=v)
def un(a):
    k,coin,cm=a[:3]; r0=a[3] if len(a)>3 else None; nom='%s_%s_%s_%d'%(k['mcu'].strip('~{}'),k['con'],coin,cm)+('_R%g'%r0 if r0 else ''); s,o=monte(k,coin,cm,r=r0); p=D/(nom.replace('{','').replace('}','').replace('~','')+'.cir'); p.write_text(s.fin(nom,coin,[o]),encoding='utf8'); r=lance(p,D,verbose=False)
    if not r['ok']: return dict(nom=nom,erreur=r['diagnostic'][:200])
    q=mesure(lire(r['raw']),o,COINS[coin]['v']); pathlib.Path(r['raw']).unlink(); return dict(nom=nom,net=k['mcu'],con=k['con'],sens=k['sens'],coin=coin,cm=cm,r=r0 or k['val'],t=r['duree_s'],**q)
if __name__=='__main__':
    L=lien(); print(len(L),'liaisons')
    if sys.argv[1]=='temoin':
        k=[k for k in L if k['mcu']=='PWM3_A_MCU' and k['con']=='HT'][0]; print(k); [print(un((k,c,30))) for c in COINS]
    elif sys.argv[1]=='essais':
        A=[(k,c,cm,r) for k in L for r in (10,22,47,68,100) for c in COINS for cm in (10,30,60) if (k['val']<50 and k['con'] in('HV_IO','HT'))]
        with ThreadPoolExecutor(8) as e: Z=list(e.map(un,A))
        json.dump(Z,open('essais_R.json','w'),indent=0); print(len(Z),[z for z in Z if 'erreur' in z][:2])
        for n in sorted({z['net'] for z in Z}):
            for r in (10,22,47,68,100):
                l=[z for z in Z if z['net']==n and z['r']==r]; print(n,r,'depassement %.0f mV'%(1e3*max(z['vmax']-z['v'] for z in l)),'recul %.0f mV'%(1e3*max(z['recul'] for z in l)),'retard %.0f-%.0f ns'%(min(z['dr'] for z in l),max(z['dr'] for z in l)))
    else:
        t=time.time(); A=[(k,c,cm) for k in L for c in COINS for cm in (10,30,60)]
        with ThreadPoolExecutor(8) as e: Z=list(e.map(un,A))
        json.dump(Z,open('resultats.json','w'),indent=0); print(len(Z),'cas en %.0f s'%(time.time()-t),'erreurs',[z for z in Z if 'erreur' in z][:3])
