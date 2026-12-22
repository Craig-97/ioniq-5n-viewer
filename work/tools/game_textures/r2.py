from rect import *
rows=[]
def wl(s0,s1,l,m=2): return at_(s0,l),at_(s1,l)
im=r('xbBPRNTsHUA_maxres1'); a,b=at_(90.6,24.),at_(90.6,-26.); y=float(mid[91,1]); rows.append(rectify('dash1',im,a,b,y-1.5,y+9,30))
z=r('zpdY9j-MTD4_maxres1'); import json
WLs=np.load(SC+'w_track/kh/walls.npz'); s_,l_=WLs['L3'].T; Lw=lambda q:float(np.interp(q,s_,l_))
def strip(k,im,s0,s1,off,y0,y1,ppm):
    q=np.arange(s0,s1,.05); X=np.array([at_(v,Lw(v)+off) for v in q]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))]; w=int(d[-1]*ppm); t=(np.arange(w)+.5)/ppm; x=np.interp(t,d,X[:,0]); zz=np.interp(t,d,X[:,1]); g=hgt(x,zz); h=int((y1-y0)*ppm); Y=(y1-(np.arange(h)+.5)/ppm)[:,None]; P=np.stack([np.repeat(x[None],h,0),g[None]+Y,np.repeat(zz[None],h,0)],-1).reshape(-1,3); u=np.nan_to_num(proj(P_[k],P),nan=-999).reshape(h,w,2).astype(np.float32); o=cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC)
    for m in range(0,int(d[-1])+1,2): cv2.putText(o,f'{m}/{np.interp(m,d,q):.0f}',(int(m*ppm),12),0,.4,(0,0,255),1); cv2.line(o,(int(m*ppm),0),(int(m*ppm),5),(0,0,255),1)
    return o
rows.append(strip('zpd1',z,1626,1656,2.0,-1.5,3.5,40)); rows.append(strip('zpd1',z,1640,1657,6.0,-1.5,5,40))
w=max(x.shape[1] for x in rows); cv2.imwrite(SC+'w_gfx/r2.jpg',np.concatenate([np.pad(x,((0,6),(0,w-x.shape[1]),(0,0))) for x in rows]))
