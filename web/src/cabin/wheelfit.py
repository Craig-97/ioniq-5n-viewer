import numpy as np; from q import *; from scipy.optimize import least_squares; import solve as Q
T=dict(C=dict(t=97,b=970,l=725,r=1603),B=dict(t=143,b=977,l=625,r=1388),A=dict(t=30,b=838,l=328,r=955),H=dict(t=183,b=600,l=355,r=703))
a=np.linspace(0,2*np.pi,180,endpoint=False); b=np.linspace(0,2*np.pi,16,endpoint=False)
def tor(x0,y0,z0,lean,Rr,r): 
    ca=np.stack([np.cos(a),0*a,np.sin(a)],1)[:,None]; p=ca*(Rr+r*np.cos(b))[None,:,None]+np.array([0,1,0])*(r*np.sin(b))[None,:,None]; p=p.reshape(-1,3); t=np.radians(lean); return np.stack([p[:,0],p[:,1]*np.cos(t)-p[:,2]*np.sin(t),p[:,1]*np.sin(t)+p[:,2]*np.cos(t)],1)+[x0,y0,z0]
def res(p):
    P=tor(*p); o=[]
    for v,d in T.items():
        c=np.array(J['cams'][v]); q=R.from_rotvec(c[:3]).apply(P-c[3:6]); u=750+c[6]*q[:,0]/q[:,2]; w=c[7]+c[6]*q[:,1]/q[:,2]; x0,y0,k=Q.CR[v]
        L,Rg,t,bb=x0+d['l']/k,x0+d['r']/k,y0+d['t']/k,y0+d['b']/k
        if Q.MIR[v]<0: L,Rg=1500-Rg,1500-L
        o+=[u.min()-L,u.max()-Rg,w.min()-t,w.max()-bb]
    return np.array(o)
s=least_squares(res,[376,-690,680,22,166,16.5],x_scale=[5,5,5,2,3,2],diff_step=1e-3); print(s.x.round(1),'outer dia',2*(s.x[4]+s.x[5]),res(s.x).round(1))
