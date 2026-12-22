import numpy as np; from chk import read
cab,_=read('v/cabin_fit.glb'); T=np.array([0,-1673+40,44+35.])
def W(V): return np.stack([V[:,0],-V[:,2],V[:,1]],1)*1000-T       # to the wheel frame (true width)
S=[]
for k in ('d_top','d_band','d_dark','d_well','d_soft','trim_cloth'):
    if ('cabin',k) in cab:
        V,N,F,K=cab['cabin',k]; V=W(V); t=V[F]; u=np.random.default_rng(0).random((6,len(t),2)); u=np.where(u.sum(2)[...,None]>1,1-u,u); Q=np.concatenate([V]+[t[:,0]+a[:,:1]*(t[:,1]-t[:,0])+a[:,1:]*(t[:,2]-t[:,0]) for a in u]); S.append(np.c_[Q,np.full(len(Q),['d_top','d_band','d_dark','d_well','d_soft','trim_cloth'].index(k))])
S=np.vstack(S); np.save('dash_pts.npy',S)
car,_=read('car.glb'); 
Vg=[W(car[k][0]) for k in car if k==('glass_out','x_glass_f')][0]; Vf=W(car['shell','x_frit'][0])
for x in range(-760,761,40):
    m=(abs(S[:,0]-x)<8)&(S[:,3]<5); q=S[m]; g=Vg[abs(Vg[:,0]-x)<30]; 
    if len(q)==0: continue
    i=q[:,1].argmin(); y0=q[i,1]; top=[q[(abs(q[:,1]-(y0+d))<6),2].max() if (abs(q[:,1]-(y0+d))<6).any() else np.nan for d in (0,20,40,80)]; print(x,'dash front y %.0f z %.0f mat %d'%(q[i,1],q[i,2],q[i,3]),'top z behind',np.round(top),'glass base y %.0f z %.0f'%tuple(g[g[:,1].argmin(),1:]) if len(g) else '')
