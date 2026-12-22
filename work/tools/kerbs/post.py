import sys,json; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
P=json.load(open('/tmp/claude-0/s/702872811153/scratchpad/w_kh/poses.json'))
def proj(c,X):
    d=X-np.array(c['C']); x,y,z=d@np.array(c['R']),-d@np.array(c['U']),d@np.array(c['F']); r=np.hypot(x,y)/z; th=np.arctan(r); q=c['k']; rr=np.tan(th*q)/q if q else r; m=rr/np.maximum(r,1e-9); return 640+c['f']*x/z*m,360+c['f']*y/z*m,z
c=P['zpd2']; best=[]
S_,O=np.meshgrid(np.arange(1655,1715,.5),np.arange(0,5,.25),indexing='ij'); s=S_.ravel(); l=-(col(hw,s)+O.ravel()); p=at(s,l); X=np.c_[p[:,0],road_y(s,l),p[:,1]]; u,v,z=proj(c,X); d=np.hypot(u-754,v-343)+1e3*(z<0); j=np.argsort(d)[:5]; print('post near',[(round(float(s[i]),1),round(float(-l[i]-col(hw,s[i])),2),round(float(d[i]),1)) for i in j])
for n in('zpd2','nhd3'):
    c=P[n]; s=np.arange(1632,1701,2.); r=[]
    for o in(0.,1.25): l=-(col(hw,s)+o); p=at(s,l); X=np.c_[p[:,0],road_y(s,l),p[:,1]]; r.append(proj(c,X))
    print(n,[(int(a),int(b),int(e),int(f_),int(g)) for a,b,e,f_,g in zip(s,r[0][0],r[0][1],r[1][0],r[1][1])][::3])
