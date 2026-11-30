import fe,numpy as np,tower17 as t
AL=(69e3,.33,2.7e-9); xin=t.STACK_L/2-t.EP_T; xo=t.STACK_L/2
for k in (.2,.25,.293,.33,.36):
    t.ROD_Z=[t.Z_CELL+97.75-k*185.5,t.Z_CELL+97.75+k*185.5]
    e=t.module_endplates()[0].solids()[1]; m=fe.mesh(e,7.,curv=0)
    fix=[(fe.nodes(m,lambda X,y=y,z=z:(np.abs(X[:,0]-xo)<.02)&(np.hypot(X[:,1]-y,X[:,2]-z)<6.0)),(1,)) for y in (-72,72) for z in t.ROD_Z]
    fix.append((fe.nodes(m,lambda X:(np.abs(X[:,1]+72)<3.4)&(np.abs(X[:,2]-t.ROD_Z[0])<3.4)),(2,3))); fix.append((fe.nodes(m,lambda X:(np.abs(X[:,1]-72)<3.4)&(np.abs(X[:,2]-t.ROD_Z[0])<3.4)),(3,)))
    ld,a=fe.face_load(m,lambda X:(np.abs(X[...,0]-xin)<.02)&(np.abs(X[...,1])<65)&(X[...,2]>t.Z_CELL)&(X[...,2]<t.Z_CBODY),(2940,0,0))
    u,s=fe.solve(m,*AL,fix,[ld]); ii=fe.nodes(m,lambda X:(np.abs(X[:,0]-xin)<.02)&(np.abs(X[:,1])<65)&(X[:,2]>t.Z_CELL)); v=u[ii,0]
    print(f"rod z = centre +-{k*185.5:.0f}: bow {v.max()-v.min():.3f} mm, 99.5 pct {np.percentile(s[m['used']],99.5):.0f} MPa, rods z {[round(z) for z in t.ROD_Z]}",flush=True)
