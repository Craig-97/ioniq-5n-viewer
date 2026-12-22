from mirpose import *
from scipy.spatial.transform import Rotation as Ro
P0=np.array([945,742,740.])
def pose(V,q): return (V-P0)@Ro.from_euler('zyx',q[:3],degrees=True).as_matrix().T+P0+np.array(q[3:6])
def err(q,full=False,only=None):
    e={}
    for k in only or Q:
        o=Q[k].min(0)-12; D=cont(C[k],pose(V,q)*[-1,1,1],o); ij=((Q[k]-o)*12).round().astype(int).clip(0,D.shape[0]-1); e[k]=D[ij[:,1],ij[:,0]]
    return e if full else sum(W[k]*np.minimum(e[k],6).__pow__(2).mean() for k in e)+.002*(q[1]**2+q[2]**2)
if __name__=='__main__':
    q0=[6.6,0,0,-15,14,0]; S=np.array([q0]+[[q0[j]+(d if i==j else 0) for j in range(6)] for i,d in enumerate((6,4,4,8,8,6))]); s=minimize(err,q0,method='Nelder-Mead',options=dict(initial_simplex=S,xatol=.05,fatol=.002,maxiter=700)); print(s.x.round(2),s.fun,s.nit)
    e=err(s.x,True); print({k:'med %.2f max %.2f'%(np.median(v),v.max()) for k,v in e.items()}); json.dump(s.x.tolist(),open('mirpose2.json','w')); w=pose(V,s.x); print('outer x',w[:,0].max()*.988,'z',w[:,2].min(),w[:,2].max())
    R=[]
    for k in Q:
        o=Q[k].min(0)-12; import ph; b=(o[0],o[1],o[0]+100,o[1]+80); a,z,_=ph.crop(k,b,650,.4); a=a.copy()
        for q,col in (([0]*6,(0,255,255)),(s.x,(0,0,255))):
            p=(fit.cam(np.repeat(np.array(C[k])[None],len(V),0),pose(V,q)*[-1,1,1])-o)*z; m=np.zeros(a.shape[:2],'u1')
            for t in (p*8).round().astype(np.int32)[F]: cv2.fillConvexPoly(m,t,255,cv2.LINE_8,3)
            cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(a,cs,-1,col,1)
        for t in (Q[k]-o)*z: cv2.circle(a,tuple(t.round().astype(int).tolist()),3,(0,255,0),1)
        R.append(a)
    cv2.imwrite('m1.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]))
