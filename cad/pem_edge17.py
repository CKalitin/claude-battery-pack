"""PEM hardware holes on the release DXFs: centre-to-cut-edge and centre-to-bend-line distances (docs/maker-rules.md PEM rows). Run from cad/."""
import ezdxf, math, sys, collections
from ezdxf import path as zpath
D="../versions/v17-option-d/scs_dxf/"
SIZES={"S-M3-0":(4.25,4.36),"FH-M3-10":(3.05,3.10),"FH-M4-12":(4.02,4.06)}
def segs(e):
    try:
        p=zpath.make_path(e); pts=list(p.flattening(0.02))
        return [((a.x,a.y),(b.x,b.y)) for a,b in zip(pts,pts[1:])]
    except Exception: return []
def dseg(c,s):
    (x1,y1),(x2,y2)=s; dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((c[0]-x1)*dx+(c[1]-y1)*dy)/L))
    return math.hypot(c[0]-x1-t*dx,c[1]-y1-t*dy)
for part in ("body_half_A","body_half_B","plate_rear","lid","plate_front"):
    msp=ezdxf.readfile(D+part+".dxf").modelspace()
    layers=collections.Counter(e.dxf.layer for e in msp)
    holes=[(e.dxf.center.x,e.dxf.center.y,2*e.dxf.radius) for e in msp if e.dxftype()=="CIRCLE"]
    other=[e for e in msp if e.dxftype()!="CIRCLE"]
    bend=[s for e in other if "BEND" in e.dxf.layer.upper() for s in segs(e)]
    outl=[s for e in other if "BEND" not in e.dxf.layer.upper() for s in segs(e)]
    print(part, dict(layers))
    for name,(lo,hi) in SIZES.items():
        for (x,y,d) in holes:
            if lo<=d<=hi:
                de=min(dseg((x,y),s) for s in outl); db=min((dseg((x,y),s) for s in bend),default=float('nan'))
                print(f"   {name} Ø{d:.2f} at ({x:.1f},{y:.1f}): C/L to cut edge {de:.2f}, to bend line {db:.2f}")
