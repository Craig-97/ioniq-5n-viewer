import sys,json; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *
from survey import lap_points
D=np.load(KH+'track.npz'); H=D['h']; rl=D['rl']; print('keys',D.files)
Q=lap_points(C,L,30); Q=Q[(Q[:,0]>640)&(Q[:,0]<900)&(np.abs(Q[:,1])<3.5)&(Q[:,5]>0)]
# survey: centre of the asphalt found without the model: brightness edges -> here edges from the model, so check by symmetric fit of dark band
t=np.roll(C,-2,0)-np.roll(C,2,0); hd=np.unwrap(np.arctan2(t[:,0],-t[:,1])); G=lambda a:G1(a,3); k=np.gradient(G(hd))*n/L
i=lambda s:int(s*n/L)
print('heading deg',{s:round(float(np.degrees(hd[i(s)])%360),1) for s in range(690,861,10)})
print('left turn',round(float(np.degrees(hd[i(755)]-hd[i(700)])),1),'min radius',round(1/np.abs(k[i(715):i(752)]).max(),1),'right turn',round(float(np.degrees(hd[i(815)]-hd[i(755)])),1),'min radius',round(1/np.abs(k[i(755):i(800)]).max(),1))
o=[]
for s in range(690,861,10):
    z=(np.abs(Q[:,0]-s)<1)&(np.abs(Q[:,1])<1); y=Q[z,2]; o.append((s,round(float(np.median(y)),2),round(float(H[i(s)]),2)))
print('columns 2 sample',Q[:3,2]); print('height survey / model',o)
b=o[0]; print('climb 700-860 survey',round(o[-1][1]-o[1][1],2),'model',round(o[-1][2]-o[1][2],2)); print('gradient % model',{s:round(float((H[i(s+8)]-H[i(s-8)])/16*100),1) for s in range(690,861,10)})
P={}
for s in(690,715,740,765,795):
    a=i(s); th=lambda q:C[q]+np.array([-(C[(q+1)%n]-C[q-1])[1]*-1,-(C[(q+1)%n]-C[q-1])[0]])/np.hypot(*(C[(q+1)%n]-C[q-1]))*0
    nl_=np.array([t[a,1],-t[a,0]])/np.hypot(*t[a]); p=C[a]+nl_*rl[a]; f=t[a]/np.hypot(*t[a]); g=(H[i(s+4)]-H[i(s-4)])/8; F=np.array([f[0],g,f[1]]); F/=np.linalg.norm(F); R=np.cross(F,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,F)
    P[f'c{s}']=dict(C=[float(p[0]),float(H[a]+1.35),float(p[1])],R=R.tolist(),U=U.tolist(),F=F.tolist(),f=620.,s=float(s),k=0)
J=json.load(open(SC+'w_kh/poses.json') if 'SC' in globals() else open('/tmp/claude-0/s/702872811153/scratchpad/w_kh/poses.json')); J.update(P); json.dump(J,open('/tmp/claude-0/s/702872811153/scratchpad/w_kh/poses.json','w'))
