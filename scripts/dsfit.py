"""How far the two blue stitch lines sit from where the photos show them: slide across the seam and look for the pair of blue peaks."""
import numpy as np,pickle,sys,geo,grid,curves as cu
geo.backrest(); CB=pickle.load(open('../refs/cutba.pkl','rb'))['CAM']; H=dict(B56=1267,S12=1267,G=1425,K25=1267); PH=geo.PATH
P1,N1,_=PH['bolster_crest_r']; P2,N2,_=PH['bolster_side_l']; s=geo.alen(P1); g=np.arange(20,s[-1]-20,6.); f=lambda A,S:np.stack([np.interp(g,S,A[:,i]) for i in range(3)],1)
P=f(P1,s); from scipy.spatial import cKDTree; Q=P2[cKDTree(P2).query(P)[1]]; D=np.linalg.norm(P-Q,axis=1); print('line spacing in model',D.min().round(1),np.median(D).round(1),D.max().round(1))
C=(P+Q)/2; B=(Q-P); B/=np.linalg.norm(B,axis=1)[:,None]                       # across the seam, outward
out={}
for v,mir in (('S12',1),('B56',1),('G',1),('S12',-1),('B56',-1),('G',-1)):
    im=np.asarray(grid.small(v),float); S=im.shape[1]/1900; c={**geo.CAM,**CB}[v]; T=np.arange(-18,18.1,.25); M=[]
    for k in range(-3,4): pass
    X=(C[:,None]+B[:,None]*T[None,:,None]).reshape(-1,3)*[mir,1,1]; u=cu.project(c,X,H[v]); u=np.asarray(u)[...,:2].reshape(len(C),len(T),2); tg=np.gradient(u[:,len(T)//2],axis=0); r=[]
    for i in range(len(C)):
        uu=u[i]*S
        if uu.min()<4 or (uu[:,0]>im.shape[1]-5).any() or (uu[:,1]>im.shape[0]-5).any(): continue
        pr=[]
        for a in np.linspace(-.9,.9,19): q=np.round((u[i]+tg[i]*a)*S).astype(int); ok=(q[:,0].clip(0,im.shape[1]-1),q[:,1].clip(0,im.shape[0]-1)); w=im[ok[1],ok[0]]; pr.append(w[:,2]-.5*(w[:,0]+w[:,1])+.25*w.mean(1))
        pr=np.mean(pr,0); pr=pr-np.convolve(np.pad(pr,20,'edge'),np.ones(41)/41,'valid'); best=(-1,0,0)
        for sp in np.arange(7.,12.6,.5):
            for d in np.arange(-11,11.1,.25):
                a,b=np.interp([d-sp/2,d+sp/2],T,pr); m=min(a,b)
                if m>best[0]: best=(m,d,sp)
        pxmm=np.linalg.norm(uu[-1]-uu[0])/36; r.append((g[i],C[i,2],best[1],best[2],best[0],pxmm,i))
    r=np.array(r); out[(v,mir)]=r
if __name__=='__main__':
    N=f(N1,s); a,b=[{int(q[6]):q for q in out[(v,1)] if q[4]>9 and q[5]>.9} for v in ('S12','B56')]; R=[]
    def J(v,i,d):
        c={**geo.CAM,**CB}[v]; X=np.array([C[i],C[i]+B[i],C[i]+N[i],C[i]+np.cross(B[i],N[i])]); u=np.asarray(cu.project(c,X,H[v]))[...,:2]; t=u[3]-u[0]; n=np.array([-t[1],t[0]])/np.hypot(*t); return (u[1]-u[0])@n,(u[2]-u[0])@n
    for i in range(len(C)):
        if i in a and i in b:
            j=np.array([J('S12',i,0),J('B56',i,0)]); y=np.array([j[0,0]*a[i][2],j[1,0]*b[i][2]]); W=np.array([[.05,0],[0,float(sys.argv[2]) if len(sys.argv)>2 else .5]]); A_=np.r_[j,W]; d=np.linalg.lstsq(A_,np.r_[y,0,0],rcond=None)[0]; R.append((g[i],C[i,2],*d,min(a[i][3],b[i][3]),abs(np.linalg.det(j))/np.linalg.norm(j[0])/np.linalg.norm(j[1])))
        elif i in b or i in a: q=b.get(i,a.get(i)); R.append((g[i],C[i,2],q[2],0,q[3],0))
    R=np.array(R); np.save('../refs/dsfit.npy',R)
    for z0 in range(340,-600,-20):
        q=R[(R[:,1]<=z0)&(R[:,1]>z0-20)]
        if len(q): print('z %5d  across %5.1f  outward %5.1f  spacing %.1f  angle %.2f n%d'%(z0-10,*np.median(q[:,2:],0),len(q)))

    if 'write' in sys.argv:
        import os; from scipy.ndimage import gaussian_filter1d; z=np.arange(310,-520,-5.); i=np.argsort(-R[:,1]); idx=np.array([np.abs(g-q).argmin() for q in R[:,0]]); V=B[idx]*R[:,2:3]+N[idx]*R[:,3:4]
        med=np.array([np.median(V[(np.abs(R[:,1]-q)<13)],0) if (np.abs(R[:,1]-q)<13).sum()>1 else [np.nan]*3 for q in z]); ok=~np.isnan(med[:,0]); med=np.stack([np.interp(-z,-z[ok],med[ok,k]) for k in range(3)],1); med*=np.clip(np.minimum((310-z)/50,(z+515)/30),0,1)[:,None]; med=gaussian_filter1d(med,2.2,axis=0)
        old=np.load('../refs/dsfix.npy') if os.path.exists('../refs/dsfix.npy') else np.c_[z,0*med]; new=np.c_[z,old[:,1:]+med]; np.save('../refs/dsfix.npy',new); print('largest move',np.linalg.norm(new[:,1:],axis=1).max().round(1),'mm, this round',np.linalg.norm(med,axis=1).max().round(1))
