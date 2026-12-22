import sys,json; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
D=np.load(KH+'track.npz'); H=D['h']; rl=D['rl']; p_='/tmp/claude-0/s/702872811153/scratchpad/w_kh/poses.json'; J=json.load(open(p_))
def look(nm,c,t_,f,s): c=np.array(c,float); F=np.array(t_,float)-c; F/=np.linalg.norm(F); R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); J[nm]=dict(C=c.tolist(),R=R.tolist(),U=np.cross(R,F).tolist(),F=F.tolist(),f=f,s=float(s),k=0)
def P(s,l,y): q=at(np.array([float(s)]),np.array([float(l)]))[0]; return [q[0],float(H[int(s/ds)%n])+y,q[1]]
look('ha',P(1655,16,9),P(1674,-10,0),900,1660); look('hb',P(1640,float(rl[int(1640/ds)]),1.35),P(1664,-3,0.6),700,1640); look('hc',P(1660,2,1.35),P(1682,-4,.4),700,1660); look('hd',P(1690,1,1.35),P(1720,4,.3),700,1690)
json.dump(J,open(p_,'w'))
