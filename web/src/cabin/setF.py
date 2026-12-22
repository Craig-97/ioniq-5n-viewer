exec(open("fitF.py").read().split("for sx in (-1,1):")[0].replace("print({k","0 and print({k"))
import solve as Q
obs=[(np.array(J['pts'][Q.N[int(o[1])]]),o[3:5]) for o in Q.O if Q.Vw[int(o[0])]=='F' and Q.N[int(o[1])] not in ('btn_i','logo','pan_bi')]
X=np.array([a for a,b in obs]); U=np.array([b for a,b in obs]); c0=np.array(J['cams']['F'])
def solve_cam(f):
    def r(p): q=R.from_rotvec(p[:3]).apply(X-p[3:6]); return (np.stack([750+f*q[:,0]/q[:,2],500+f*q[:,1]/q[:,2]],1)-U).ravel()
    s=least_squares(r,np.r_[c0[:3],c0[3:6]+[0,(f-c0[6])*.877,0]],x_scale=[.01]*3+[20]*3); return np.r_[s.x,f,500],np.sqrt((s.fun.reshape(-1,2)**2).sum(1).mean())

c,e=solve_cam(2500); J['cams']['F']=c.tolist(); json.dump(J,open('solve.json','w'))
