# survey geometry as 3D lines, for laying over photos
import sys,os; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill'); os.chdir('/home/user/ioniq5n-seat/web/src/knockhill')
import pickle,io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from layout import *
Q=np.arange(n)*ds; LN={}
def Yg(P): return np.array([float(height(p[0],p[1])) for p in P])-Y0 if False else height(P[:,0],P[:,1])-Y0
for sd in(1,-1):
    la=hw*sd; P=at(Q,la); LN[f'edge{sd}']=np.c_[P[:,0],Yg(P),P[:,1]]
    kw=ED[sd][0]+ED[sd][1]; P=at(Q,(hw+kw)*sd); LN[f'kerb{sd}']=np.where((kw>.15)[:,None],np.c_[P[:,0],Yg(P)+.03,P[:,1]],np.nan)
P=at(Q,0*Q); LN['mid']=np.c_[P[:,0],Yg(P),P[:,1]]
B,_=barriers(); BA=[]
for b in B: P=np.asarray(b['P']); y=Yg(P); BA.append((b['nm'],np.c_[P[:,0],y,P[:,1]],b['h']))
S_=[]
for b in BLD:
    c=np.array(b['g'].exterior.coords)
    if near(b['g'],545): y=Yg(c); S_.append((b['name'] or b['cls'] or '',np.c_[c[:,0],y,c[:,1]],float(b.get('top',y.max()+(b['h'] or 3)))))
g=4.; X=np.arange(-900,900,g); Z=np.arange(-900,900,g); XX,ZZ=np.meshgrid(X,Z); H=height(XX,ZZ)-Y0; HS=height(XX,ZZ,'dsm')-Y0
pickle.dump(dict(LN=LN,BA=BA,BL=S_,L=L,T=T,N=N if 'N' in globals() else None,hw=hw,X=X,Z=Z,H=H,HS=HS),open('/tmp/claude-0/s/702872811153/scratchpad/w_gfx/lines.pkl','wb')); print(n,L,len(BA),len(S_),np.isfinite(H).mean(), 'gravel',len(GRAVEL))
