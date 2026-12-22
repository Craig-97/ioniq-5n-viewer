"""Place one more photo from hand marks.  place.py NAME [fmin fmax]
marks.json: {photo: {point: [x,y]}} in the 1500 px wide frame; '-point' = the mirror-image item on the other side of the car.
Points come from pts.json (solved mm) or can be given inline in marks.json as "x,y,z": [px,py]. Result goes into cams.json."""
import json,sys,os,numpy as np,cv2; from scipy.optimize import least_squares; from scipy.spatial.transform import Rotation as Ro
H=os.path.dirname(os.path.abspath(__file__)); L=lambda f: json.load(open(f'{H}/{f}'))
def fit(n,f0=700,f1=3500):
    P=L('pts.json'); M=L(os.environ.get('MARKS','marks.json'))[n]; h=L('photos.json')[n]['h']; X=[];q=[];nm=[]
    for k,v in M.items():
        p=[float(a) for a in k.split(',')] if ',' in k else P.get(k.lstrip('-'))
        if p is None: print('unknown point',k); continue
        p=np.array(p,float)*([-1,1,1] if k[0]=='-' and ',' not in k else [1,1,1]); X.append(p); q.append(v); nm.append(k)
    X=np.array(X); q=np.array(q,float); best=None
    for f in np.geomspace(f0,f1,30):
        K=np.array([[f,0,750],[0,f,h/2],[0,0,1.]]); ok,r,t=cv2.solvePnP(X,q,K,None,flags=cv2.SOLVEPNP_SQPNP)
        if not ok: continue
        R=Ro.from_rotvec(r.ravel()); x0=np.r_[r.ravel(),-R.inv().apply(t.ravel()),f]
        def res(x):
            u=Ro.from_rotvec(x[:3]).apply(X-x[3:6]); return np.r_[(np.c_[750+x[6]*u[:,0]/u[:,2],h/2+x[6]*u[:,1]/u[:,2]]-q).ravel(),np.log(x[6]/1250)*3]
        s=least_squares(res,x0,x_scale=np.r_[[.01]*3,[10]*3,50],loss='soft_l1',f_scale=6)
        if (Ro.from_rotvec(s.x[:3]).apply(X-s.x[3:6])[:,2]>0).all() and f0*.8<s.x[6]<f1*1.2 and (best is None or s.cost<best.cost-1e-6): best=s
    e=np.linalg.norm(best.fun[:-1].reshape(-1,2),axis=1); print(n,'pos',best.x[3:6].round(),'f',best.x[6].round(),{a:round(float(b),1) for a,b in zip(nm,e)}); return [*best.x[:7],h/2,750,0]
if __name__=='__main__':
    c=fit(sys.argv[1],*[float(a) for a in sys.argv[2:4]]); J=L('cams.json'); J[sys.argv[1]]=c; json.dump(J,open(f'{H}/cams.json','w'),indent=0)
