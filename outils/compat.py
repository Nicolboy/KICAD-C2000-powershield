"""compat.py origine nouvelle : ce qui doit rester identique (contour, connecteurs, trous, nets de chaque pastille, liste des pieces)"""
import sys,pcbnew
A,B=[pcbnew.LoadBoard(p) for p in sys.argv[1:3]]; m=1e6; err=[]
bb=lambda b:[round(getattr(b.GetBoardEdgesBoundingBox(),k)()/m,3) for k in('GetLeft','GetTop','GetRight','GetBottom')]
if bb(A)!=bb(B): err.append('contour %s %s'%(bb(A),bb(B)))
fa,fb=[{f.GetReference():f for f in b.GetFootprints()} for b in(A,B)]
if set(fa)!=set(fb): err.append('pieces %s'%(set(fa)^set(fb)))
nj=np=0; dep=[]
for r,f in fa.items():
    g=fb.get(r)
    if g is None: continue
    pa,pb=[sorted((p.GetNumber(),p.GetNetname()) for p in q.Pads()) for q in(f,g)]; np+=len(pa)
    if pa!=pb: err.append('nets '+r)
    if f.GetValue()!=g.GetValue() or f.GetFPIDAsString()!=g.GetFPIDAsString(): err.append('%s : %s/%s -> %s/%s'%(r,f.GetValue(),f.GetFPIDAsString(),g.GetValue(),g.GetFPIDAsString()))
    if r[0] in 'JH' or r.startswith(('MECH','SW','U4','D1')) and r in('U4','MECH1','MECH2') :
        nj+=1; k=lambda q:sorted((p.GetNumber(),round(p.GetPosition().x/1e4),round(p.GetPosition().y/1e4)) for p in q.Pads())
        if k(f)!=k(g) or f.IsFlipped()!=g.IsFlipped(): err.append('position '+r)
print(len(fa),'pieces,',np,'pastilles comparees,',nj,'connecteurs/trous a la meme place'); print('ECARTS :',err or 'aucun'); fl=lambda b:sum(1 for f in b.GetFootprints() if f.IsFlipped() and any(p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD for p in f.Pads())); print('CMS dessous : %d -> %d'%(fl(A),fl(B)))
print('vias %d -> %d ; pistes %.0f -> %.0f mm'%(*[sum(1 for t in b.GetTracks() if t.GetClass()=='PCB_VIA') for b in(A,B)],*[sum(t.GetLength() for t in b.GetTracks() if t.GetClass()!='PCB_VIA')/m for b in(A,B)]))
