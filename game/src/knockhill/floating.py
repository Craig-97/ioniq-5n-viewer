"""Do things stand on the ground?  Feet of walls, buildings, posts and trees against the finished ground and road mesh"""
import sys
from measure import *
H,arr=load(sys.argv[1]); G=np.concatenate([surface(H,arr,'ground'),surface(H,arr,'road')]); q=lambda P:onto(G,np.asarray(P,float))
def rep(n_,gap): gap=gap[np.isfinite(gap)]; print(f'{n_:26s}{len(gap):6d}  gap under the foot, m (minus = in the ground): 1 % {np.percentile(gap,1):+.2f}  50 % {np.median(gap):+.2f}  99 % {np.percentile(gap,99):+.2f}  largest {gap.max():+.2f}')
if __name__=='__main__':
    from place import front_y,ground_y,yy
    PR=np.concatenate([verts(H,arr,m) for m in H['meshes'] if m['mat']=='props'])
    for b in barriers()[0]:                                                                                   # lowest corner of the wall's face against the ground 12 cm in front of it
        P0=b['P'] if b['side']>0 else b['P'][::-1]; t=np.diff(P0,axis=0); t/=np.hypot(*t.T)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); K_=cKDTree(PR[:,[0,2]]); lo=np.array([PR[j,1].min() if (j:=K_.query_ball_point(p,.13)) else np.nan for p in P0]); g=np.concatenate([np.minimum(lo[:-1],lo[1:])*0+lo[:-1]*(1-f)+lo[1:]*f-q(P0[:-1]*(1-f)+P0[1:]*f+nn*.12) for f in(.02,.25,.5,.75,.98)]); rep('wall '+b['nm'],g); i=np.nanargmax(g)%len(t); print('      largest at s, lateral',np.round([v[0] for v in frenet(P0[i:i+1])[:2]],1)) if np.nanmax(g)>.03 else None
    for m in range(5):
        t=H['trees'][m]; d=arr('<f4',t['data']).reshape(-1,8); k_=np.abs(d[:,[0,2]]-[45,150]).max(1)<505; rep(f'plants {m}',(d[k_,1]-q(d[k_][:,[0,2]])))
    for k_,(P,h) in enumerate(fences()): pass
    P=np.concatenate([p for p,_ in fences()]); k_=np.abs(P-[45,150]).max(1)<490; P=P[k_]; rep('fences',ground_y(P[:,0],P[:,1])-.35-q(P))
