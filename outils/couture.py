"""couture.py carte_remplie sortie pas net... : vias de couture sur grille, la ou le net est plein sur F.Cu, B.Cu et une couche interne"""
import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); m=1e6; pas=float(sys.argv[3]); n=0; T=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']; H=[(p.GetPosition(),max(p.GetDrillSize().x/2,((p.GetBoundingBox().GetWidth()/2)**2+(p.GetBoundingBox().GetHeight()/2)**2)**.5)) for f in b.GetFootprints() for p in f.Pads()]; e=b.GetBoardEdgesBoundingBox()
for net in sys.argv[4:]:
    Z=[z for z in b.Zones() if z.GetNetname()==net and not z.GetIsRuleArea()]; c=b.FindNet(net).GetNetCode()
    def plein(l,x,y): return any(z.IsOnLayer(l) and all(z.HitTestFilledArea(l,pcbnew.VECTOR2I(int(x+dx*4.2e5),int(y+dy*4.2e5)),0) for dx,dy in((0,0),(1,0),(-1,0),(0,1),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7))) for z in Z)
    y=e.GetTop()+int(1.2*m)
    while y<e.GetBottom()-m:
        x=e.GetLeft()+int(1.2*m)
        while x<e.GetRight()-m:
            ok=None
            for dx,dy in((0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(2,0),(0,2),(-2,0),(0,-2)):
                X,Y=x+dx*7e5,y+dy*7e5; P=pcbnew.VECTOR2I(int(X),int(Y))
                L=[l for l in(pcbnew.F_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu,pcbnew.B_Cu) if plein(l,X,Y)]
                if len(L)<2 or pcbnew.B_Cu not in L: continue
                if any((v.GetPosition()-P).EuclideanNorm()<1.0e6 for v in T) or any((q-P).EuclideanNorm()<r+6e5 for q,r in H): continue
                # couches ou le net n'est pas plein : aucune piste d'un autre net a moins de 0,65 mm de l'axe
                if any(t.GetClass()!='PCB_VIA' and t.HitTest(P,650000) and t.GetNetCode()!=c for t in b.GetTracks()): continue
                if any(z.GetNetCode()!=c and any(z.IsOnLayer(l) and z.HitTestFilledArea(l,P,0) for l in(pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu)) for z in b.Zones() if not z.GetIsRuleArea()): continue
                ok=P; break
            if ok: v=pcbnew.PCB_VIA(b); v.SetPosition(ok); v.SetWidth(600000); v.SetDrill(300000); v.SetNetCode(c); b.Add(v); T.append(v); n+=1
            x+=int(pas*m)
        y+=int(pas*m)
pcbnew.SaveBoard(sys.argv[2],b,True); print(n,'vias de couture')
