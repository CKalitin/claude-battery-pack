"""Printable labels for the pack: docs/build-plan/labels.pdf, US Letter, print at 100 %. Run: ~/.venvs/cad/bin/python docs/build-plan/make_labels.py"""
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D=os.path.dirname(os.path.abspath(__file__)); MM=1/25.4
L=[(3,"40 A MAX","until the temperature run has passed\nNot more, not even for seconds","#ffd84d"),
   (2,"____ A MAX","Tested on: ______________\nRoom up to ____ °C","#ffffff"),
   (1,"12 V LiFePO4","14.6 V max\nNever connect another battery here","#ffffff"),
   (1,"CHARGER ONLY","Wall power in: GFCI outlet only\nNever from this pack's own outlet","#ffffff")]
fig=plt.figure(figsize=(8.5,11)); ax=fig.add_axes([0,0,1,1]); ax.set_xlim(0,8.5); ax.set_ylim(0,11); ax.axis("off")
W,H=80*MM,38*MM; k=0
ax.text(.75,10.45,"Pack labels. Print at 100 %. Cut on the lines. Clear tape over the paper.",fontsize=11)
for n,big,small,c in L:
    for _ in range(n):
        x=.75+(k%2)*(W+.35); y=10.1-H-(k//2)*(H+.3); k+=1
        ax.add_patch(plt.Rectangle((x,y),W,H,fc=c,ec="black",lw=1.5))
        ax.text(x+W/2,y+H*.68,big,ha="center",va="center",fontsize=23,weight="bold"); ax.text(x+W/2,y+H*.26,small,ha="center",va="center",fontsize=9.5,linespacing=1.35)
y=10.1-4*H-3*.3-.7; ax.plot([.75,.75+100*MM],[y,y],color="black",lw=1.5); ax.text(.75,y-.22,"This line is 100 mm long. If yours isn't, the print is scaled.",fontsize=10)
fig.savefig(f"{D}/labels.pdf"); fig.savefig("/tmp/claude-1001/s/865490562701/scratchpad/labels.png",dpi=70)
