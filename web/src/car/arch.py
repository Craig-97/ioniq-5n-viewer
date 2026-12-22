"""opening of the wheel arches as seen from the side: smallest radius of the shell per angle, and the x of that edge"""
import pickle,numpy as np
def edge(yc,n=180):
    V=[]
    for f in ('side','front','rear','sill'):
        for p in pickle.load(open(f'p_{f}.pkl','rb')):
            if p[1] in ('x_dark',): continue
            v=np.asarray(p[2]); f_=np.asarray(p[3]); m=(v[:,1]>yc-620)&(v[:,1]<yc+620)&(v[:,0]>780)
            if m.any():
                g=f_[m[f_].any(1)]; a=v[g].reshape(-1,3); V.append(a); 
                for t in (.25,.5,.75): 
                    for i,j in((0,1),(1,2),(2,0)): V.append(v[g[:,i]]*(1-t)+v[g[:,j]]*t)
    V=np.vstack(V); V=V[V[:,0]>860]; y,z=V[:,1]-yc,V[:,2]; r=np.hypot(y,z); th=np.degrees(np.arctan2(z,y)); out=[]
    for k in np.linspace(-40,220,n):
        d=np.abs((th-k+180)%360-180)<1.2; d&=(r>330)
        if d.sum()==0: out.append((k,np.nan,np.nan)); continue
        i=np.where(d)[0]; j=i[r[i].argmin()]; out.append((k,r[j],V[j,0]))
    return np.array(out)
if __name__=='__main__':
    for yc in (0,3000):
        e=edge(yc,53); print(yc); print(' '.join(f'{a:.0f}:{b:.0f}/{c:.0f}' for a,b,c in e))
