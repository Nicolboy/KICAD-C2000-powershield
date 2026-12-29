"""orphelins.py carte : bouts de piste sans suite (meme noyes dans une zone), vias inutiles, doublons, morceaux dont le retrait ne coupe rien"""
import sys,pcbnew,collections
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; T=[t for t in b.GetTracks() if t.GetClass()!='PCB_VIA']; VI=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']; PN=collections.defaultdict(list); TN=collections.defaultdict(list); VN=collections.defaultdict(list)
for f in b.GetFootprints():
    for p in f.Pads(): PN[p.GetNetCode()].append(p)
for t in T: TN[t.GetNetCode()].append(t)
for v in VI: VN[v.GetNetCode()].append(v)
Z=[z for z in b.Zones() if not z.GetIsRuleArea()]
def appuis(t,q):
    l=t.GetLayer(); n=t.GetNetCode(); r=[]
    r+=[p for p in PN[n] if p.IsOnLayer(l) and p.HitTest(q)]; r+=[v for v in VN[n] if v.HitTest(q)]; r+=[u for u in TN[n] if u.m_Uuid.AsString()!=t.m_Uuid.AsString() and u.GetLayer()==l and u.HitTest(q)]; return r
def zone(l,n,q): return any(z.GetNetCode()==n and z.IsOnLayer(l) and z.HitTestFilledArea(l,q,0) for z in Z)
k=0
for t in T:
    for q in(t.GetStart(),t.GetEnd()):
        if not appuis(t,q): k+=1; print('BOUT',t.GetNetname(),b.GetLayerName(t.GetLayer()),'(%.3f,%.3f) long %.2f'%(q.x/m,q.y/m,t.GetLength()/m),'dans sa zone' if zone(t.GetLayer(),t.GetNetCode(),q) else 'EN L AIR',t.m_Uuid.AsString()[:8])
    if t.GetLength()<20000: k+=1; print('MIETTE',t.GetNetname(),t.GetStart().x/m,t.GetStart().y/m)
D=collections.Counter((t.GetNetCode(),t.GetLayer(),*sorted([(t.GetStart().x,t.GetStart().y),(t.GetEnd().x,t.GetEnd().y)])) for t in T); print('doublons exacts',sum(v-1 for v in D.values()))
for v in VI:
    q=v.GetPosition(); n=v.GetNetCode(); L=[l for l in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu) if zone(l,n,q) or any(u.GetLayer()==l and u.HitTest(q) for u in TN[n]) or any(p.IsOnLayer(l) and p.HitTest(q) for p in PN[n])]
    if len(L)<2: k+=1; print('VIA INUTILE',v.GetNetname(),'(%.2f,%.2f)'%(q.x/m,q.y/m),[b.GetLayerName(l) for l in L])
import math
for v in VI: # au moins deux couches franchement reliees : piste/pastille, ou couronne noyee dans la zone (4/8 au moins)
    q=v.GetPosition(); n=v.GetNetCode(); ok=0; D=[]
    for l in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu):
        if any(u.GetLayer()==l and u.HitTest(q) for u in TN[n]) or any(p.IsOnLayer(l) and p.HitTest(q) for p in PN[n]): ok+=1; continue
        s=sum(zone(l,n,pcbnew.VECTOR2I(int(q.x+2.9e5*math.cos(a*.785)),int(q.y+2.9e5*math.sin(a*.785)))) for a in range(8)); ok+=s>=5
        if s: D.append('%s %d/8'%(b.GetLayerName(l),s))
    if ok<2: k+=1; print('VIA MAL TENU',v.GetNetname(),'(%.2f,%.2f)'%(q.x/m,q.y/m),D)
print('TOTAL',k,'; pistes',len(T),'vias',len(VI))
