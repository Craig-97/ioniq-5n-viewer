exec(open("fitF.py").read().split("for sx in (-1,1):")[0].replace("print({k","0 and print({k"))
import solve as Q
obs=[(np.array(J['pts'][Q.N[int(o[1])]]),o[3:5]) for o in Q.O if Q.Vw[int(o[0])]=='F' and Q.N[int(o[1])] not in ('btn_i','logo','pan_bi')]
X=np.array([a for a,b in obs]); U=np.array([b for a,b in obs]); c0=np.array(J['cams']['F'])
def solve_cam(f):
    def r(p): q=R.from_rotvec(p[:3]).apply(X-p[3:6]); return (np.stack([750+f*q[:,0]/q[:,2],500+f*q[:,1]/q[:,2]],1)-U).ravel()
    s=least_squares(r,np.r_[c0[:3],c0[3:6]+[0,(f-c0[6])*.877,0]],x_scale=[.01]*3+[20]*3); return np.r_[s.x,f,500],np.sqrt((s.fun.reshape(-1,2)**2).sum(1).mean())

i=np.argmin(np.where(S[:,1]>165,S[:,0],1e9)); print('left end of the rear trim',S[i].round(), 'right', S[np.argmax(np.where(S[:,1]>165,S[:,0],-1e9))].round())
Z0=S[i]
for f in (2100,2300,2400,2500,2600,2700,2900):
    c,e=solve_cam(f); Rm_=R.from_rotvec(c[:3]); o=[]
    for sx,uv in ((-1,(1196,637)),(1,(416,612))):
        d=Rm_.inv().apply([(uv[0]-750)/f,(uv[1]-500)/f,1.]); X_=sx*(371-189); k=(X_-c[3])/d[0]; o.append((c[3:6]+k*d).round())
    print(f,'cam',c[3:6].round(),'rms',e.round(2),*o)
