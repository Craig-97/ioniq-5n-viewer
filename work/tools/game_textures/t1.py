import sys; sys.argv=['x','out=/dev/null']; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
src=open('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/src/rl3.py').read().split("a=dict(x.split")[0]; exec(src)
from scipy.optimize import minimize
lL,lR=limits(.095,.5); lL2,lR2=limits(.095,2.)
for name,f in(('h',None),('l',None)):
    o=np.load(f'/tmp/claude-0/s/702872811153/scratchpad/w_kh/rl_{name}.npz')['o']; k_,d=RL.geometry(C,o[None],NL); g=ground(o[None],np.arange(n)); k_=G1(k_[0],2,mode='wrap')
    print(name,'s o radius bank% vert 1/km'); [print(j,round(o[j],1),round(1/k_[j]),round(g[1][0][j]*100,1),round(g[2][0][j]*1000,2)) for j in range(230,420,12)]
# the widest arc: least of the greatest curvature between a and b, as a free line inside the limits
def widest(a,b,lL,lR):
    J=np.arange(a-60,b+60); N=len(J); lat=NL[J]; c=C[J]; lo,hi=-lR[J],lL[J]
    from scipy.optimize import linprog
    o=np.zeros(N)
    for it in range(14):
        X=c+lat*o[:,None]; d1=(X[2:]-X[:-2])/2; l=np.hypot(*d1.T); d2=X[2:]-2*X[1:-1]+X[:-2]; k0=(d1[:,1]*d2[:,0]-d1[:,0]*d2[:,1])/l**3
        # linear in o: numeric slope
        A=np.zeros((N-2,N)); 
        for q,off in((0,0),(1,1),(2,2)):
            e=1e-4; Y=[c[i:N-2+i]+lat[i:N-2+i]*(o[i:N-2+i]+(e if i==off else 0))[:,None] for i in range(3)]; D1=(Y[2]-Y[0])/2; L_=np.hypot(*D1.T); D2=Y[2]-2*Y[1]+Y[0]; k1=(D1[:,1]*D2[:,0]-D1[:,0]*D2[:,1])/L_**3; A[np.arange(N-2),np.arange(N-2)+off]=(k1-k0)/e
        b0=k0-A@o; m=(J[1:-1]>=a)&(J[1:-1]<=b); A_=np.r_[np.c_[A[m],-np.ones(m.sum())],np.c_[-A[m],-np.ones(m.sum())]]; z=linprog(np.r_[np.zeros(N),1],A_ub=A_,b_ub=np.r_[-b0[m],b0[m]],bounds=[(max(x,p-1.5),min(y,p+1.5)) for x,y,p in zip(np.minimum(lo,o),np.maximum(hi,o),o)]+[(0,1)],method='highs'); 
        if z.x is None: print('none'); break
        o=z.x[:N]
    return 1/z.x[-1],dict(zip(J.tolist(),np.round(o,1).tolist()))
for nm,a,b,l,r_ in(('T1 alone',215,335,lL,lR),('T1 alone, on to the red strip',215,335,lL2,lR2),('T1 and the left after it',215,440,lL,lR),('same, red strip',215,440,lL2,lR2),('T3',455,560,lL,lR),('chicane',690,800,lL,lR),('Clark',1020,1130,lL,lR),('hairpin',1600,1760,lL,lR)): R_,o=widest(a,b,l,r_); print(nm,'radius',round(R_),[(j,o[j]) for j in range(a,b,15)])
