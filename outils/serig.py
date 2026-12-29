"""serig.py entree sortie [valeur] : place chaque repere de composant (dessus) a cote de sa piece, sans toucher pastille, texte ou autre piece."""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; H=max(.8,b.GetDesignSettings().m_MinSilkTextHeight/1e6); O=[]  # obstacles x0,y0,x1,y1,poids
bx=lambda q,e=0:(q.GetLeft()/m-e,q.GetTop()/m-e,q.GetRight()/m+e,q.GetBottom()/m+e)
e=bx(b.GetBoardEdgesBoundingBox(),-.4)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.F_Mask) or p.IsOnLayer(pcbnew.F_Cu): O.append((*bx(p.GetBoundingBox(),.12),9))
    if f.IsFlipped(): continue
    c=f.GetCourtyard(pcbnew.F_CrtYd); small=len(f.Pads())<4 or f.GetReference()[0] in 'UQDFL'
    if c.OutlineCount() and f.GetReference() not in('U4',) and not f.GetReference().startswith(('MECH','G*')): O.append((*bx(c.BBox(),-.25),6))
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()!='PCB_TEXT': O.append((*bx(g.GetBoundingBox(),.17),4) if g.GetBoundingBox().GetWidth()<8*m and g.GetBoundingBox().GetHeight()<8*m else (0,0,0,0,0))
    for t in f.GetFields():
        if t.IsVisible() and t.GetLayer()==pcbnew.F_SilkS and t.GetText()!=f.GetReference(): O.append((*bx(t.GetBoundingBox(),.1),9))
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.F_SilkS: O.append((*bx(d.GetBoundingBox(),.1),9))
ov=lambda a,c:max(0,min(a[2],c[2])-max(a[0],c[0]))*max(0,min(a[3],c[3])-max(a[1],c[1]))
FIXE={'U1':(129.3,81.3)} if 'devkit' in b.GetFileName() or b.GetBoardEdgesBoundingBox().GetWidth()<40*m else {}
J=[]
for f in b.GetFootprints():
    r=f.Reference()
    if f.IsFlipped() or not r.IsVisible() or r.GetLayer()!=pcbnew.F_SilkS: continue
    n=f.GetReference(); 
    if n.startswith(('G*','MECH','H')): continue
    c=f.GetCourtyard(pcbnew.F_CrtYd); q=bx(c.BBox() if c.OutlineCount() else f.GetBoundingBox(False)); J.append((f,r,q)) if n not in FIXE else (r.SetPosition(pcbnew.VECTOR2I(*(int(v*m) for v in FIXE[n]))),r.SetTextAngleDegrees(0),r.SetTextSize(pcbnew.VECTOR2I(800000,800000)),r.SetTextThickness(120000),O.append((*bx(r.GetBoundingBox(),.1),9)))
pose={}
def cand(q,n):
    w,h=len(n)*.69*H/.8+.05,H+.1; cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2
    for rot in(0,90):
        W,Z=(w,h) if rot==0 else (h,w)
        for d in(.05,.35,.8,1.4,2.2):
            for s in(0,.5,-.5,1,-1,1.6,-1.6):
                for x,y in((q[0]-d-W/2,cy+s),(q[2]+d+W/2,cy+s),(cx+s,q[1]-d-Z/2),(cx+s,q[3]+d+Z/2)): yield x,y,rot,(x-W/2,y-Z/2,x+W/2,y+Z/2),d*1.2+abs(s)*.4+(.3 if rot else 0)
PR=[[o for o in O if o[0]<q[2]+7 and o[2]>q[0]-7 and o[1]<q[3]+7 and o[3]>q[1]-7] for f,r,q in J]; PV=[[j for j,(g,s,k) in enumerate(J) if j!=i and k[0]<q[2]+14 and k[2]>q[0]-14 and k[1]<q[3]+14 and k[3]>q[1]-14] for i,(f,r,q) in enumerate(J)]
for tour in range(3):
    for i,(f,r,q) in enumerate(J):
        best=None
        for x,y,rot,bb,k in cand(q,f.GetReference()):
            if bb[0]<e[0] or bb[1]<e[1] or bb[2]>e[2] or bb[3]>e[3]: continue
            s=k+sum(ov(bb,o)*o[4]*20 for o in PR[i] if o[0]<bb[2] and o[2]>bb[0] and o[1]<bb[3] and o[3]>bb[1])+sum(ov(bb,p[3])*150 for p in (pose[j] for j in PV[i] if j in pose))
            if best is None or s<best[0]: best=(s,x,y,bb,rot)
        pose[i]=(best[1],best[2],best[4],best[3],best[0])
for i,(f,r,q) in enumerate(J):
    x,y,rot,bb,s=pose[i]; r.SetTextSize(pcbnew.VECTOR2I(int(H*m),int(H*m))); r.SetTextThickness(120000); r.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER); r.SetKeepUpright(True); r.SetTextAngleDegrees(rot); r.SetPosition(pcbnew.VECTOR2I(round(x*m),round(y*m)))
print(len(J),'reperes ; genes :',' '.join('%s(%.0f)'%(J[i][0].GetReference(),p[4]) for i,p in pose.items() if p[4]>4.5))
pcbnew.SaveBoard(sys.argv[2],b,True)
