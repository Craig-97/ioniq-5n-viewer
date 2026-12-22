"""blade, slot and lamp frame of the spoiler from G5 and S43 -> spfix.pkl"""
import numpy as np,pickle; from tri2p import ray,pr
np.set_printoptions(precision=1,suppress=True,linewidth=200)
def cur(g,s,step=1):
    """points on curve g (G5) matched on curve s (S43) along the epipolar line"""
    g=np.array(g,float); s=np.array(s,float); t=np.linspace(0,1,14); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(g,axis=0),axis=1))]; l/=l[-1]; G=np.stack([np.interp(t,l,g[:,i]) for i in (0,1)],1); u=np.linspace(0,1,2000); m=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s,axis=0),axis=1))]; m/=m[-1]; S=np.stack([np.interp(u,m,s[:,i]) for i in (0,1)],1); out=[]
    for q in G:
        o,d=ray('G5',q); ys=np.linspace(3100,3500,400); P=o+d*((ys-o[1])/d[1])[:,None]; p=pr('S43',P); D=np.linalg.norm(p[:,None,:]-S[None,::10],axis=2); i=np.unravel_index(D.argmin(),D.shape); out.append(np.r_[P[i[0]],D.min()])
    return np.array(out)
G=dict(top=[(597.5,357),(608,355.6),(620,354),(640,352.4),(660,351.1),(680,350.2),(700,349.4),(721,348.6)],bot=[(598.7,363),(610,361),(620,359.8),(640,357.7),(660,356.3),(680,355),(700,354),(721,353.3)],st=[(609.5,362.4),(640,359.5),(660,358.4),(680,357.4),(700,356),(721.5,354.8)],sb=[(612.5,366.5),(640,364.4),(660,363),(680,361.8),(700,360.8),(723,359.8)])
S=dict(top=[(861,323.5),(880,321.5),(900,320.6),(920,320.4),(940,320.8),(960,321.3),(976.5,321.8)],bot=[(863,330),(880,327.3),(900,325.8),(920,325),(940,325),(960,325),(975,325.3)],st=[(872,331),(900,329),(940,327.7),(975,328.5)],sb=[(866,336.5),(900,335.2),(940,334.8),(964,336)])
if __name__=='__main__':
    R={}
    for k in G: R[k]=cur(G[k],S[k]); print(k); print(R[k])
    from tri2p import tri
    for n,a,b in (('lamp top L',(730.5,353),(981,328.5)),('lamp bot L',(746,368.6),(991.5,346)),('lamp bot R',(755.5,368.6),(997.5,346)),('lamp top R',(772,353),(1012,330.5)),('V in top L',(721,348.6),(976.5,321.8)),('V top R',(779.5,348.6),(1022,326.3)),('housing L',(745.5,372),(990,349))): print(n,tri(('G5',a),('S43',b)))
    pickle.dump(R,open('spfix.pkl','wb'))
    V=pickle.load(open('rear1.pkl','rb')); print('TE',V['TE'][::8])
