"""I2C, echantillonnage ADC, commande de Q5 par VODA1275, fronts vus par la carte HV selon R serie."""
from liaisons import *
def run(nom,t): f=D/(nom+'.cir'); f.write_text(t,encoding='utf8'); r=lance(f,D,verbose=False); assert r['ok'],(nom,r['diagnostic']); return lire(r['raw'])
O_={}
# I2C : tirage R sur le shield, drain ouvert cote MCU, capteur 10 pF + 30 pF de carte fille au bout de la nappe
for R0 in (4700,2200,1000):
    for cm in (10,30,60):
        s=N(); dk=s.net('dk','I2C_SCL'); sh=s.net('sh','I2C_SCL_MCU'); s.pieces('sh','I2C_SCL_MCU',sh); ex=s.net('sh','I2C_SCL')
        s.e('L',dk['J2.27'],sh['J18.27'],'5n'); s.e('R',sh['R21.2'],ex['R21.1'],100); a=s.n(); s.ligne(ex['J4.15'],a,cm*10,ZN*TN/1e3,TN/ZN,10.); s.e('C',a,0,'40p'); s.e('R','vdd',sh['R68.2'],R0)
        m=dk['U1.47']; s.l+=['Vsrc src 0 PULSE(3.3 0 20n 20n 20n 4u 9u)','S1 %s 0 src 0 SW1'%m,'.model SW1 SW(Ron=84 Roff=10Meg Vt=1.65 Vh=0.3)']; s.e('C',m,0,'6p')
        r=run('i2c_%d_%d'%(R0,cm),s.fin('i2c','typ',[a,m],6000)); t=r.x*1e9; y=r['V(%s)'%a]
        g=np.arange(0,6000,1.); u=np.interp(g,t,y); O_['i2c_%d_%d'%(R0,cm)]=u.tolist()[::10]
        w=u[30:4035]; f=lambda q: (np.argmax(w>q*3.3) if (w>q*3.3).any() else np.nan)
        print('I2C R=%d nappe %d cm : VOL %.2f V, montee 30-70%% %.0f ns'%(R0,cm,u[10],f(.7)-f(.3)))
# ADC : Cs=100 pF, R serie 100, Ron 1k (1.7k ref interne), Ch=4 pF ; duree d'acquisition pour 1/2 LSB (4096)
for nom,Rs in (('ampli direct',0),('AMC + 100',100),('470 (I_Shunt)',470),('NTC 10k//10k',5000)):
    s=N(); s.l+=['Vsrc src 0 PULSE(0 3.3 10n 1n 1n 20u 40u)','Va in 0 3','Ra in ad %g'%(Rs+100+1),'Cs ad 0 116p IC=3','S1 ad x src 0 SW1','.model SW1 SW(Ron=1000 Roff=1000Meg Vt=1.65 Vh=0.3)','Ch x 0 4p IC=0','Rx x 0 1T']
    t_=s.fin('adc','typ',['x'],20000).replace('0 0.2n','0 1n uic'); r=run('adc_%d'%Rs,t_); t=r.x*1e9; e=np.abs(r['V(x)']-3*1); fin=r['V(x)'][-1]; e=np.abs(r['V(x)']-fin); i=np.where(e>3/8192)[0][-1]; print('ADC source %-15s : acquisition mini %.0f ns (1/2 LSB)'%(nom,t[i]-10.5))
# VODA1275 : I LED = (Vcc - VF)/R35 ; Isc proportionnel (fiche p.2 : 12 min / 20 typ / 30 max uA a 10 mA)
print('VODA1275 / Q5 : VGS = min(Voc, Isc.R73)')
for R35 in (150,100,68,47):
    L=[]
    for c,v,vf,kk in (('typ',3.3,2.65,2.0),('pire',3.15,2.95,1.2)):
        i=(v-vf)/(R35+5)*1e3; L.append('%s I=%.1f mA Isc=%.1f uA -> VGS(1M)=%.1f V VGS(10M)=%.1f V'%(c,i,i*kk,min(i*kk,14 if c=='pire' else 19),min(i*kk*10,14 if c=='pire' else 19)))
    print('  R35=%d :'%R35,' | '.join(L),'| Imax %.0f mA'%((3.45-2.4)/(R35+1)*1e3))
# fronts HV
L=[k for k in lien() if k['con']=='HV_IO' and k['mcu'].startswith('PWM')]
A=[(k,c,cm,r) for k in L for c in COINS for cm in (10,30,60) for r in (47,68,100)]
with ThreadPoolExecutor(8) as e: Z=list(e.map(un,A))
json.dump(Z,open('fronts_hv.json','w'),indent=0)
for r in (47,68,100):
    for c in COINS: l=[z for z in Z if z['r']==r and z['coin']==c]; print('PWM vers HV R=%d %s : front %.1f ns/V, depassement %.0f mV, rebond %.0f mV'%(r,c,max(z['front']/(.4*z['v']) for z in l),1e3*max(z['vmax']-z['v'] for z in l),1e3*max(z['recul'] for z in l)))
