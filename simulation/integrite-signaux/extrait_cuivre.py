"""Python de KiCad. Lit les cartes et ecrit cuivre.json : pour chaque net, le graphe reel des pistes
(noeuds = pastilles, vias, embranchements ; aretes = longueur mm, largeur mm) et les pastilles. Lecture seule."""
import pcbnew,json,collections,os,sys
R=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),*['..']*3)); m=1e6
C=dict(sh='KICAD-C2000-powershield/shield.kicad_pcb',dk='KICAD-C2000-devkit/devkit_C_F28P550.kicad_pcb',ht='KICAD-HT/KICAD-HT.kicad_pcb')
def reseau(P,T):
    X=collections.defaultdict(set); E=[]
    for t in T:
        if t.GetClass()!='PCB_VIA': X[t.GetLayer()]|={(t.GetStart().x,t.GetStart().y),(t.GetEnd().x,t.GetEnd().y)}
    for v in T:
        if v.GetClass()=='PCB_VIA':
            q=(v.GetPosition().x,v.GetPosition().y); L=[l for l in list(X) if v.IsOnLayer(l)]
            for l in L: X[l].add(q)
            for l in L[1:]: E.append(((L[0],)+q,(l,)+q,1.6,0.))
    for t in T:
        if t.GetClass()=='PCB_VIA': continue
        a,c,l=t.GetStart(),t.GetEnd(),t.GetLayer(); d2=(c.x-a.x)**2+(c.y-a.y)**2; pts=[]
        for q in X[l]:
            u=((q[0]-a.x)*(c.x-a.x)+(q[1]-a.y)*(c.y-a.y))/d2 if d2 else 0
            if -1e-9<=u<=1+1e-9 and (a.x+u*(c.x-a.x)-q[0])**2+(a.y+u*(c.y-a.y)-q[1])**2<(6e4)**2: pts.append((u,q))
        pts.sort(); E+=[((l,)+q,(l,)+r,(v-u)*d2**.5/m,t.GetWidth()/m) for (u,q),(v,r) in zip(pts,pts[1:]) if q!=r]
    noms=set()
    for p in P:
        n='%s.%s'%(p.GetParentFootprint().GetReference(),p.GetNumber()); noms.add(n)
        for l in X:
            for q in X[l]:
                if p.IsOnLayer(l) and p.HitTest(pcbnew.VECTOR2I(*q)): E.append((n,(l,)+q,0.,0.))
    # fusion des aretes nulles puis des noeuds de passage
    par={}
    def f(x):
        while par.get(x,x)!=x: x=par[x]
        return x
    for a,c,L,w in E:
        if L==0:
            a,c=f(a),f(c)
            if a!=c: par[c]=a
    pads={n:f(n) for n in noms}; G=collections.defaultdict(list); A=[[f(a),f(c),L,w] for a,c,L,w in E if L>0 and f(a)!=f(c)]
    fixes=set(pads.values()); ch=True
    while ch:
        ch=False; G.clear()
        for i,(a,c,L,w) in enumerate(A): G[a].append(i); G[c].append(i)
        for n,I in G.items():
            if n in fixes: continue
            if len(I)==1: # bout court sans charge : garde en capacite, on l'attache
                continue
            if len(I)==2 and I[0]!=I[1]:
                (a,c,L,w),(d,e,M,z)=A[I[0]],A[I[1]]; x=c if a==n else a; y=e if d==n else d
                if x==y: continue
                A=[r for j,r in enumerate(A) if j not in I]+[[x,y,L+M,(w*L+z*M)/(L+M)]]; ch=True; break
    ids={}; k=lambda x: ids.setdefault(x,len(ids))
    return dict(aretes=[[k(a),k(c),round(L,2),round(w,3)] for a,c,L,w in A],pads={n:k(x) for n,x in pads.items()})
O={}
for nom,ch in C.items():
    b=pcbnew.LoadBoard(R+'/'+ch); P=collections.defaultdict(list); T=collections.defaultdict(list)
    for f in b.GetFootprints():
        for p in f.Pads(): P[p.GetNetname()].append(p)
    for t in b.GetTracks(): T[t.GetNetname()].append(t)
    O[nom]={}
    for n,l in P.items():
        if n and 2<=len(l)<=16 and T[n] and 'GND' not in n and 'unconnected' not in n:
            q=reseau(l,T[n]); q['comp']={'%s.%s'%(p.GetParentFootprint().GetReference(),p.GetNumber()):[p.GetParentFootprint().GetValue(),p.GetPinFunction()] for p in l}; O[nom][n]=q
json.dump(O,open('cuivre.json','w'),indent=0); print({k:len(v) for k,v in O.items()})
for c,n in(('dk','PWM3_A'),('sh','PWM3_A_MCU'),('sh','PWM_ht'),('ht','PWM_ht'),('ht','PWM_PRI_OUT')): print(n,O[c][n]['aretes'],O[c][n]['pads'])
