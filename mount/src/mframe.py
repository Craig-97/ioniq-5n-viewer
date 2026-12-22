"""Mount frame M: origin on the clamp bolt, u outboard, v up, w rearward along the bolt. Fitted to the front and rear lips of the right-hand (x>0) opening."""
import numpy as np,pickle,json
V=lambda k:pickle.load(open('seatS.pkl','rb'))[k][0].astype(float)
def lip(name,sgn):
    v=V(name); out=[]
    for x in np.arange(70,164,4.):
        s=v[abs(v[:,0]-x)<1.2]; t=s[s[:,2]>8]; b=s[s[:,2]<2]
        out.append(t[np.argmin(t[:,1]*sgn)]); out.append(b[np.argmin(b[:,1]*sgn)])
    return np.array(out)
F=lip('trim_front',1); R=lip('trim_rear',-1)
def fit(P): c,*_=np.linalg.lstsq(np.c_[P[:,0]-116,P[:,2]-13,np.ones(len(P))],P[:,1],rcond=None); r=P[:,1]-np.c_[P[:,0]-116,P[:,2]-13,np.ones(len(P))]@c; return c,r
if __name__=='__main__':
    for n,P in (('front',F),('rear',R)): c,r=fit(P); print(n,'dy/dx %.3f dy/dz %.3f y0 %.2f'%tuple(c),'resid',r.min().round(1),r.max().round(1))
    print(np.c_[F[::2].round(1),F[1::2].round(1)][::3]); print(np.c_[R[::2].round(1),R[1::2].round(1)][::3])
n_=np.array([.24,1.,-.13]); W_=n_/np.linalg.norm(n_); U_=np.array([1.,0,0])-W_[0]*W_; U_/=np.linalg.norm(U_); V_=np.cross(U_,W_); V_=V_ if V_[2]>0 else -V_
c0=np.array([-.227,.136,40.06]); P0=np.array([114.,8.,12.5]); _t=(c0[2]+c0[0]*(P0[0]-116)+c0[1]*(P0[2]-13)-P0[1])/(n_[1]-c0[0]*n_[0]-c0[1]*n_[2]); O_=P0+_t*n_
B_=np.stack([U_,W_,V_])     # rows: u,w,v  -> M coords (u,w,v) used as part X,Y,Z
S2M=lambda X:(np.asarray(X)-O_)@B_.T
M2S=lambda X:np.asarray(X)@B_+O_
