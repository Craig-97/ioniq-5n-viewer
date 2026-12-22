exec(open("fitF.py").read().split("for sx in (-1,1):")[0].replace("print({k","0 and print({k"))
import solve as Q
obs=[(np.array(J['pts'][Q.N[int(o[1])]]),o[3:5]) for o in Q.O if Q.Vw[int(o[0])]=='F' and Q.N[int(o[1])] not in ('btn_i','logo','pan_bi')]
X=np.array([a for a,b in obs]); U=np.array([b for a,b in obs]); c0=np.array(J['cams']['F'])
def solve_cam(f):
    def r(p): q=R.from_rotvec(p[:3]).apply(X-p[3:6]); return (np.stack([750+f*q[:,0]/q[:,2],500+f*q[:,1]/q[:,2]],1)-U).ravel()
    s=least_squares(r,np.r_[c0[:3],c0[3:6]+[0,(f-c0[6])*.877,0]],x_scale=[.01]*3+[20]*3); return np.r_[s.x,f,500],np.sqrt((s.fun.reshape(-1,2)**2).sum(1).mean())
for f in (1400,1700,2000,2300,2600,2900,3300):
    c,e=solve_cam(f); Rm_=R.from_rotvec(c[:3]); out=[]
    for sx in (-1,1):
        t=T[sx]; tgt=np.array([t['u'],t['t'],t['b']]); y0=c[4]-f*.4667; best=None
        for d0 in (y0-165,):
            for z0 in (-60,0,60):
                r=least_squares(lambda p:np.r_[feat(p,sx)-tgt,p[2]/6],[d0,z0,0],diff_step=1e-3,x_scale=[30,30,2]); best=r if best is None or r.cost<best.cost else best
        out.append((best.x.round(1),round(best.cost,1)))
    print(f,'cam',c[3:6].round(),'rms',e.round(2),out)
