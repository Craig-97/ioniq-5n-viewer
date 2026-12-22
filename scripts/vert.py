import numpy as np,cv2,ba2,grid
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
P,cam,xL,xR,xc,pose,k28=ba2.unpack(np.load('../refs/ba2.npy'))
REG=dict(K54=[(720,95,1000,335),(1080,95,1440,335),(520,95,700,170)],K55=[(330,150,720,380),(1130,240,1330,410),(1480,230,1545,370),(800,230,880,360)])
for v,rs in REG.items():
    im=np.asarray(grid.small(v).convert('L')); S=im.shape[1]/1900; pts=[]
    for x0,y0,x1,y1 in rs:
        c=im[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]; c=cv2.createCLAHE(4,(8,8)).apply(c); L=cv2.createLineSegmentDetector().detect(c)[0].reshape(-1,4)/S
        for a,b,cc,d in L:
            if np.hypot(cc-a,d-b)>18 and abs(cc-a)<.06*abs(d-b): pts.append((a+x0,b+y0,cc+x0,d+y0))
    pts=np.array(pts); f,rv,t=cam[v]; R=Rot.from_rotvec(rv).as_matrix(); h=1267; w=np.hypot(pts[:,2]-pts[:,0],pts[:,3]-pts[:,1])
    A=np.c_[(pts[:,0]-950)/f,(pts[:,1]-h/2)/f,np.ones(len(pts))]; B=np.c_[(pts[:,2]-950)/f,(pts[:,3]-h/2)/f,np.ones(len(pts))]; n=np.cross(A,B); n/=np.linalg.norm(n,axis=1)[:,None]
    def g(p): d=np.array([np.sin(p[1]),np.sin(p[0]),np.cos(p[0])]); return (n@(R@d))*np.sqrt(w)*100
    o=least_squares(g,[0,0],loss='soft_l1',f_scale=1.); J=o.jac; cov=np.linalg.inv(J.T@J)*np.median(np.abs(g(o.x)))**2*2.2
    r=np.abs(n@(R@np.array([np.sin(o.x[1]),np.sin(o.x[0]),np.cos(o.x[0])])))
    print(v,len(pts),'vertical tilt (y per z) %.1f deg +- %.1f'%(np.degrees(o.x[0]),np.degrees(np.sqrt(cov[0,0]))),'roll %.1f'%np.degrees(o.x[1]),'med resid deg %.2f'%np.degrees(np.median(r)))
