from liaisons import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.style.use('dark_background'); plt.rcParams.update({'font.size':10,'axes.facecolor':'#14171c','figure.facecolor':'#14171c','savefig.facecolor':'#14171c','axes.grid':True,'grid.color':'#333a44'})
C=['#4cc9f0','#ffb703','#ef476f']; L=lien(); g=lambda n,c:[k for k in L if k['mcu']==n and k['con']==c][0]
def tr(k,c,cm,r=None):
    s,o=monte(k,c,cm,r=r); f=D/'fig.cir'; f.write_text(s.fin('fig',c,[o]),encoding='utf8'); R=lance(f,D,verbose=False); assert R['ok']; r=lire(R['raw']); return r.x*1e9-1020,r['V(%s)'%o]
F,A=plt.subplots(2,2,figsize=(13,8))
a=A[0,0]
for c,q in zip(('rapide','typ','lent'),C): t,v=tr(g('PWM3_A_MCU','HT'),c,30); a.plot(t,v,color=q,label=c)
a.axhline(.7*3.3,ls='--',c='#aaa',lw=.8); a.axhline(.3*3.3,ls='--',c='#aaa',lw=.8); a.set(title='PWM_ht reçu par U3 (HT), nappe 30 cm, R14 = 100 Ω',xlim=(-20,600)); a.legend(title='broche du C2000')
a=A[0,1]
for r,q in zip((10,22,47),C[::-1]): t,v=tr(g('Stage1_EN_MCU','HV_IO'),'rapide',60,r); a.plot(t,v,color=q,label='%d Ω%s'%(r,' (actuel)' if r==10 else ''))
a.axhspan(.8,2,color='#fff',alpha=.08); a.set(title='Stage1_EN reçu par la carte HV, cas rapide, nappe 60 cm',xlim=(-5,90)); a.legend(title='R35'); a.text(60,1.3,'zone 0,8–2 V\n(indéterminée)',color='#bbb')
a=A[1,0]; exec(open(ICI/'ht_interne.py',encoding='utf8').read().split("A=[(n,s,d,c,0)")[0].split('Z=[]')[1])
carte(('PWM_PRI_OUT','U3.6',ISO,'typ',0)); r=lire(D/'ht_PWM_PRI_OUT_typ_0.raw')
s=N(); P=s.net('ht','PWM_PRI_OUT')
for p,q in zip(('U21.1','U23.1','U1.3'),C): a.plot(r.x*1e9-1020,r['V(%s)'%P[p]],color=q,label={'U21.1':'U21 horloge','U23.1':'U23 horloge','U1.3':'U1 driver'}[p])
a.axhspan(.8,2,color='#fff',alpha=.08); a.set(title='HT : PWM_PRI_OUT (112 mm, 6 circuits), cas typique',xlim=(-3,30)); a.legend()
a=A[1,1]
for R0,q in zip((4700,2200,1000),C[::-1]):
    r=lire(D/('i2c_%d_30.raw'%R0)); n=[x for x in open(D/('i2c_%d_30.cir'%R0)).read().split('.save')[1].split() if x.startswith('v(n')][0][2:-1]; a.plot(r.x*1e9-40,r['V(%s)'%n],color=q,label='%.1f kΩ'%(R0/1e3))
a.axhspan(.99,2.31,color='#fff',alpha=.08); a.set(title='SCL au bout de 30 cm de nappe selon R68/R69 (bande 30–70 %)',xlim=(-50,3000)); a.legend()
for a in A.flat: a.set_xlabel('ns'); a.set_ylabel('V')
F.tight_layout(); F.savefig(ICI/'signaux.png',dpi=110); (D/'fig.raw').unlink()
