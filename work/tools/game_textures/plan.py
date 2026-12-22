import sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; import cv2
D=np.load(KH+'track.npz'); O=np.load('/tmp/claude-0/s/702872811153/scratchpad/w_kh/old/track_b4line.npz'); v=D['v']; o=D['rl']
def view(a,b,k,name):
    s=np.arange(a,b,.5); p=at(s,0*s); lo=p.min(0)-13; hi=p.max(0)+13; W,H=((hi-lo)*k).astype(int); J=np.full((H,W,3),(70,120,80),np.uint8); q=lambda p:np.round((p-lo)*k*16).astype(np.int32).reshape(-1,1,2)
    r=np.arange(a-25,b+25,.5); band=lambda l0,l1,c:cv2.fillPoly(J,[np.r_[q(at(r,l0(r))),q(at(r,l1(r)))[::-1]]],c,cv2.LINE_AA,4)
    for sd in(1,-1): band(lambda x:col(hw,x)*sd,lambda x:(col(hw,x)+col(ED[sd][0],x)+col(ED[sd][1],x))*sd,(90,90,215)); band(lambda x:col(hw,x)*sd,lambda x:(col(hw,x)+col(ED[sd][0],x))*sd,(200,170,60))
    band(lambda x:col(hw,x),lambda x:-col(hw,x),(88,86,84))
    for sd in(1,-1): cv2.polylines(J,[q(at(r,(col(hw,r)-.16)*sd))],False,(245,245,245),2,cv2.LINE_AA,4)
    cv2.polylines(J,[q(at(r,np.interp(r%L,np.arange(n+1)*L/n,np.r_[O['rl'],O['rl'][:1]])))],False,(150,150,150),2,cv2.LINE_AA,4)
    for x in r[:-1]: V=float(col(v,x))*3.6; c=cv2.applyColorMap(np.uint8([[np.clip((V-45)/150*255,0,255)]]),cv2.COLORMAP_TURBO)[0,0].tolist(); cv2.polylines(J,[q(at(np.array([x,x+.5]),col(o,np.array([x,x+.5]))))],False,c,4,cv2.LINE_AA,4)
    for sd in(1,-1): cv2.polylines(J,[q(at(r,col(o,r)+sd*.95))],False,(20,20,20),1,cv2.LINE_AA,4)
    for x in range(int(np.ceil(a/20)*20),b,20): p_=q(at(np.array([float(x)]),col(o,np.array([float(x)]))))[0,0]//16; cv2.putText(J,f'{round(float(col(v,x))*3.6)}',(int(p_[0])+8,int(p_[1])-8),0,.6,(255,255,255),2,cv2.LINE_AA)
    cv2.imwrite('/tmp/claude-0/s/702872811153/scratchpad/w_kh/'+name,J); print(name,J.shape)
view(225,430,7,'pl_t1.jpg'); view(690,850,9,'pl_ch.jpg'); view(1590,1770,9,'pl_hp.jpg'); view(1020,1190,9,'pl_cl.jpg')
