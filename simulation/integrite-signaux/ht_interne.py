"""Signaux logiques internes de la KICAD-HT + I2C + ADC (etude seule, carte non modifiee). python ht_interne.py"""
from liaisons import *
Z=[]
#  net, source, coins (Rs, front ns), recepteurs
ISO=dict(rapide=(35,.7),typ=(50,1.),lent=(150,3.)); LVC=dict(rapide=(12,.7),typ=(22,1.2),lent=(35,2.5))
NETS=[('PWM_PRI_OUT','U3.6',ISO),('/Polarisation/BIAS_BUF_IN','U10.6',ISO),('~{PRE_OCP}','U17.4',LVC),('~{PRE}','U26.4',LVC),('~{FAULT}','U24.3',LVC),('COMP','U16.1',LVC),('/Limitation_Courant/ARM','U25.4',LVC),('/Limitation_Courant/PWM_CONS_PRI','U4.6',ISO)]
def carte(a):
    net,src,D0,coin,serie=a; s=N(); P=s.net('ht',net); s.pieces('ht',net,P); rs,tr=D0[coin]; V=COINS[coin]['v']
    x=P[src]
    s.source(x,coin,rs=rs+serie,tr=tr); obs=[]
    for p,n in P.items():
        if p[0]=='U' and p!=src: s.e('C',n,0,'5p'); s.e('D',0,n,'DSI'); obs.append((p,n))
        if p=='R33.1': y=s.n(); s.e('R',n,y,'5.6k'); s.e('C',y,0,'100p')
        if p=='R16.1': y=s.n(); s.e('R',n,y,'8.2k'); s.e('C',y,0,'1n')
        if p=='R39.1': # R39 -> D3 -> C30 1 nF // R38 100k, deja charge
            y,z=s.n(),s.n(); s.e('R',n,y,'470'); s.l.append('DARM %s %s DSI'%(y,z)); s.e('C',z,0,'1n IC=2.6'); s.e('R',z,0,'100k')
    s.l.append('.model DSI D(Is=5n N=1.7 Rs=2 Cjo=1p Tt=0)')
    nom='ht_%s_%s_%g'%(net.split('/')[-1].strip('~{}'),coin,serie); f=D/(nom+'.cir'); f.write_text(s.fin(nom,coin,[n for _,n in obs]),encoding='utf8'); r=lance(f,D,verbose=False)
    if not r['ok']: return [dict(nom=nom,erreur=r['diagnostic'][:200])]
    R=lire(r['raw']); o=[dict(nom=nom,net=net.split('/')[-1],coin=coin,serie=serie,pin=p,**mesure(R,n,V)) for p,n in obs]; del R; return o
A=[(n,s,d,c,0) for n,s,d in NETS for c in d]+[(NETS[0]+(c,r)) for r in(22,33,47,68,100) for c in ISO]+[(NETS[i]+(c,r)) for i in(2,3,4) for r in(22,47) for c in LVC]
with ThreadPoolExecutor(8) as e: Z=[z for l in e.map(carte,A) for z in l]
json.dump(Z,open('resultats_ht.json','w'),indent=0); print(len(A),'cas',[z for z in Z if 'erreur' in z][:2])
for n in dict.fromkeys((z['net'],z['serie'],z['pin']) for z in Z if 'net' in z):
    l=[z for z in Z if (z.get('net'),z.get('serie'),z.get('pin'))==n]; print(*n,'dep %.0f sous %.0f mV'%(1e3*max(z['vmax']-z['v'] for z in l),1e3*min(z['vmin'] for z in l)),'recul %.0f'%(1e3*max(z['recul'] for z in l)),'retard %.1f-%.1f'%(min(z['dr'] for z in l),max(z['dr'] for z in l)),'front %.1f'%max(z['front'] for z in l),'vh %.2f'%min(z['vh']/z['v'] for z in l))
