"""Construit les netlists ngspice a partir de cuivre.json. Lignes en cellules LC (6 mm carte, 10 mm nappe)."""
import json,math,pathlib,sys
ICI=pathlib.Path(__file__).resolve().parent; O=json.load(open(ICI/'cuivre.json')); NL=chr(10)
H,T,ER=.1,.035,4.5                                  # empilage lu dans shield.kicad_pcb (mm)
def micro(w):
    "microruban (Hammerstad) -> L nH/mm, C pF/mm"
    w=max(w,.2)+1.25*T/math.pi*(1+math.log(2*H/T)); u=w/H; f=(1+12/u)**-.5+(.04*(1-u)**2 if u<1 else 0); e=(ER+1)/2+(ER-1)/2*f
    z=60/math.sqrt(e)*math.log(8/u+u/4) if u<=1 else 120*math.pi/math.sqrt(e)/(u+1.393+.667*math.log(u+1.444))
    td=math.sqrt(e)/299.792458*1e3                   # ps/mm
    return z*td/1e3,td/z,z
ZN,TN=108.,4.86                                      # nappe S-G-S-G : 4,86 ns/m (3M) ; impedance estimee, balayee
COINS={'typ':dict(rh=66,rl=60,tr=2.5,v=3.3),'rapide':dict(rh=50,rl=48,tr=1.,v=3.45),'lent':dict(rh=96,rl=84,tr=6.,v=3.15)}
class N:
    def __init__(s): s.l=[];s.k=0
    def n(s): s.k+=1; return 'n%d'%s.k
    def e(s,t,*a): s.k+=1; s.l.append('%s%d %s'%(t,s.k,' '.join(map(str,a))))
    def ligne(s,a,b,L,lp,cp,pas):
        q=max(1,math.ceil(L/pas)); d=L/q; x=a
        for i in range(q):
            y=b if i==q-1 else s.n(); s.e('C',x,0,'%.5gp'%(cp*d/2)); s.e('L',x,y,'%.5gn'%(lp*d)); s.e('C',y,0,'%.5gp'%(cp*d/2)); x=y
    def net(s,carte,nom):
        "pose le cuivre d'un net, rend {pastille: noeud}"
        q=O[carte][nom]; m={}
        g=lambda i: m.setdefault(i,s.n())
        for a,c,L,w in q['aretes']:
            if a==c: continue
            lp,cp,_=micro(w); z=s.n(); s.e('R',g(a),z,.001+.002*L/max(w,.2)/10); s.ligne(z,g(c),L,lp,cp,6.)
        return {p:g(i) for p,i in q['pads'].items()}
    def pieces(s,carte,nom,P,rail='vdd',saut=()):
        "charges connues par reference : C, BAT54S, TP, connecteur vide"
        for p,x in P.items():
            r=p.split('.')[0]; v=O[carte][nom]['comp'][p][0]
            if r in saut or r[0] in 'RUQ': continue
            if r[0]=='C':
                y,z=s.n(),s.n(); s.e('C',x,y,{'100pF':'100p','100p':'100p','1n':'1n','1nF':'1n','100n':'100n','100nF':'100n'}[v]); s.e('R',y,z,.05); s.e('L',z,0,'0.9n')
            elif 'BAT54S' in v: s.e('D',x,rail,'BAT'); s.e('D',0,x,'BAT')
            elif r[0]=='J' or r[:2]=='TP': s.e('C',x,0,'1p')
    def source(s,x,coin,f=1e6,rs=None,tr=None):
        c=COINS[coin]; tr=tr or c['tr']; rs=rs or (c['rh']+c['rl'])/2; T0=1e9/f; y=s.n(); z=s.n()
        s.l+=['Vsrc src 0 PULSE(0 %g 20n %gn %gn %gn %gn)'%(c['v'],tr*1.25,tr*1.25,T0/2-tr*1.25,T0)]; s.e('R','src',z,rs); s.e('C',z,0,'5p'); s.e('L',z,x,'3n')
    def fin(s,titre,coin,sondes,tstop=2020):
        return NL.join(['* '+titre,'.model BAT D(Is=2u N=1.05 Rs=1.5 Cjo=13p Vj=0.4 M=0.4 BV=30 Tt=0)','Vdd vdd 0 %g'%COINS[coin]['v']]+s.l+['.options method=gear reltol=1e-4','.save v(src) '+' '.join('v(%s)'%x for x in sondes),'.tran 0.2n %dn 0 0.2n'%tstop,'.end',''])
