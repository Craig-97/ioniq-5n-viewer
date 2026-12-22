import numpy as np,json,cv2,ph
S=8; b=(430,330,1070,640); im=np.asarray(ph.crop('G5',b,(b[2]-b[0])*S,.3)[0],float); im=cv2.GaussianBlur(im,(0,0),S*.6); g=im.max(2)-0
# background is dark and smooth; the paint is lighter and blue: use blue minus local background
B=im[...,0]
def edge(v,side,x0,x1):
    y=int((v-b[1])*S); r=B[y-3:y+4].mean(0); d=np.gradient(r)*(1 if side<0 else -1); i0,i1=int((x0-b[0])*S),int((x1-b[0])*S); seg=d[i0:i1]; bg=np.median(r[i0:i0+30] if side<0 else r[i1-30:i1])
    k=int(np.clip(seg.argmax(),1,len(seg)-2))
    a,m,c=seg[k-1],seg[k],seg[k+1]; o=.5*(a-c)/(a-2*m+c+1e-9); return b[0]+(i0+k+o+.5)/S
rows=np.arange(346,585,3.); L=[];R=[]
gl=lambda v:np.interp(v,[346,360,380,400,440,470,480,484,488,520,545,585],[602,590,572,553.5,528.4,514.5,510,507.6,507.5,486.2,473.5,469])
gr=lambda v:np.interp(v,[346,360,380,400,440,470,478,482,486,520,545,585],[904,917,935,952,978,990.5,994.6,995.9,996.2,1019,1031,1035])
for v in rows:
    L.append((edge(v,-1,gl(v)-5,gl(v)+4),v)); R.append((edge(v,1,gr(v)-4,gr(v)+5),v))
L,R=np.array(L),np.array(R); np.set_printoptions(precision=1,suppress=True,linewidth=200)
for a,bb in zip(L,R): print(a[1],a[0].round(1),bb[0].round(1),'w',(bb[0]-a[0]).round(1),'mid',((bb[0]+a[0])/2).round(1))
json.dump(dict(L=L.tolist(),R=R.tolist()),open('silg5.json','w'))
o=ph.crop('G5',b,1920,.25)[0].copy(); z=1920/(b[2]-b[0])
for q in np.vstack([L,R]): cv2.circle(o,(int((q[0]-b[0])*z),int((q[1]-b[1])*z)),2,(0,255,0),-1)
cv2.imwrite('m1.jpg',o)
