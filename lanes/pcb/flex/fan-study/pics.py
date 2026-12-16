import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
src=open('check3d.py').read().split("# lane bounds")[0].replace('print(','(lambda *a:0)('); exec(src)
OR,FN="#e58a1f","#8a94a3"
fig,ax=plt.subplots(figsize=(13,6.6)); x,y=o.exterior.xy; ax.fill(x,y,fc=OR,ec="k",lw=.8)
for g in getattr(ns["stiff"],"geoms",[ns["stiff"]]): ax.fill(*g.exterior.xy,fc="#4a7",alpha=.8,ec="none")
ax.plot(*ns["cl"].xy,color="w",lw=.8,ls="--")
for u,n in zip((U1,U2,U3,U4),("bend 1 start","bend 1 end","bend 2 start","bend 2 end")): ax.plot([u,u],[-50,44],"r:",lw=1); ax.text(u,45,f"{n}\nU {u:.2f}",ha="right" if "start" in n else "left",va="bottom",fontsize=8,color="r")
for X_,Y_,t in((8,-22,"flat S, 102° corners,\nunder deck 1"),(78,-33,"vertical run, −y lane, 8 mm"),(163,-12,"top shelf"),(168,38.5,"J201 tip, ears,\npull tab (green: PI stiffener)")): ax.text(X_,Y_,t,fontsize=9,ha="center")
ax.set_aspect("equal"); ax.set_xlabel("U [mm] (0 at pack x −135)"); ax.set_ylabel("V = pack y [mm]"); ax.set_ylim(-52,58); ax.set_title(f"Flex tail 2, flat pattern: centreline {ns['cl'].length:.1f} mm, {o.area:.0f} mm²",loc="left"); ax.spines[["top","right"]].set_visible(False); fig.tight_layout(); fig.savefig("flat.png",dpi=110)
P3=np.load("pts3d.npy")
fig=plt.figure(figsize=(13,7)); a=fig.add_subplot(121,projection="3d")
def bx(a,b,c,al):
    x0,x1,y0,y1,z0,z1=b; v=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]); F=[[0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5]]
    a.add_collection3d(Poly3DCollection([v[i] for i in F],fc=c,ec="k",lw=.4,alpha=al))
bx(a,fan,FN,.35); bx(a,(-156,-118,-50,60,215.3,221.6),"#e8dca0",.25); bx(a,(-105,-95,-20,45,321.3,322.9),"#222",.6)
a.scatter(*P3.T,s=.6,c=OR,depthshade=False); a.set_xlim(-170,-95); a.set_ylim(-60,60); a.set_zlim(205,330); a.set_box_aspect((75,120,125)); a.view_init(18,-150); a.set_title("From the rear, −y side: fan (grey), deck 1 (tan), BMS (black)",fontsize=10); a.set_xlabel("x"); a.set_ylabel("y"); a.set_zlabel("z")
b=fig.add_subplot(122); b.scatter(P3[:,1],P3[:,2],s=1,c=OR); b.add_patch(plt.Rectangle((-29,230),80,80,fc=FN,ec="k",alpha=.5)); b.text(11,270,"80 mm fan",ha="center"); b.axhspan(215.3,221.6,color="#e8dca0",zorder=0); b.text(50,218,"deck 1",fontsize=8,va="center",ha="right")
b.annotate("6.0 mm",(-29,262),(-34.6,266),fontsize=9,ha="left",zorder=50); b.set_aspect("equal"); b.set_xlabel("pack y [mm]"); b.set_ylabel("pack z [mm]"); b.set_title("Rear view (y, z)",fontsize=10); b.set_xlim(-55,60); fig.tight_layout(); fig.savefig("path3d.png",dpi=100,bbox_inches="tight")
