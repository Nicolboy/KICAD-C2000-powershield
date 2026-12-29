"Etape 0 : le banc contre des formules fermees, avant tout circuit reel."
import sys,pathlib; R=pathlib.Path(__file__).resolve().parents[3]; sys.path[:0]=[str(R/'.claude/skills/sim-spice/scripts'),str(R/'.claude/skills/sim-commun')]
from ngspice_run import lance; from simcommun import lire; import numpy as np; from modele import *
D=ICI/'runs'; D.mkdir(exist_ok=True)
def go(n,t): (D/(n+'.cir')).write_text(t,encoding='utf8'); r=lance(D/(n+'.cir'),D,verbose=False); assert r['ok'],r['diagnostic']; print(n,r['duree_s'],'s'); return lire(r['raw'])
# 1. RC pur : retard a 50 % = RC ln2
s=N(); s.l=['Vsrc src 0 PULSE(0 3.3 20n 10p 10p 500n 1u)','R1 src a 166','C1 a 0 100p']; r=go('e0_rc',s.fin('rc','typ',['a'],300)); t=r.x; v=r['V(a)']; i=np.argmax(v>1.65); d=np.interp(1.65,v[i-1:i+1],t[i-1:i+1])-20.005e-9; print('RC : %.3f ns attendu %.3f'%(d*1e9,166*.1*np.log(2)))
# 2. ligne ouverte 1 m, Rs 20 : premier palier et crete selon le diagramme de rebonds
s=N(); s.l=['Vsrc src 0 PULSE(0 3.3 20n 1n 1n 500n 1u)','R1 src a 20']; s.ligne('a','b',1000,ZN*TN/1e3,TN/ZN,10.); r=go('e0_ligne',s.fin('ligne','typ',['a','b'],60)); t=r.x*1e9
a=np.interp(24,t,r['V(a)']); b=np.interp(29,t,r['V(b)']); print('ligne : palier %.3f attendu %.3f ; bout ouvert %.3f attendu %.3f'%(a,3.3*ZN/(ZN+20),b,2*3.3*ZN/(ZN+20))); i=np.argmax(r['V(b)']>2.78); print('retard %.2f ns attendu %.2f'%(t[i]-20.5,TN))
