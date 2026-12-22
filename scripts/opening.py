"""The see-through opening as it looks straight on to the backrest, both sides, traced from the finished mesh at 0.1 mm -> ../out/sheets/opening.json"""
import pickle,json,numpy as np,cv2,geo
M=pickle.load(open('../refs/mesh.pkl','rb')); A=(geo.TILT*geo.Rp).as_matrix(); b=-A@geo.J0-[0,0,geo.FLOOR]; S=lambda W:(np.asarray(W)-b)@A
K=10; X0,Z0,X1,Z1=-200,-45,200,70; im=np.zeros(((Z1-Z0)*K,(X1-X0)*K),np.uint8)
for m in M:
    if not m['name'].startswith(('trim','centre_block','insert','headrest','bolster','rear_shell')): continue
    v=S(m['v']); p=np.round((np.c_[v[:,0]-X0,Z1-v[:,2]])*K*16).astype(np.int32)
    for f in m['f']:
        q=p[list(f)]; 
        if (q[:,0].max()<0) or q[:,0].min()>im.shape[1]*16 or q[:,1].max()<0 or q[:,1].min()>im.shape[0]*16: continue
        cv2.fillPoly(im,[q],255,shift=4)
C,_=cv2.findContours(255-im,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); out=[]
for c in C:
    a=cv2.contourArea(c)/K**2
    if a<500: continue
    q=c[:,0]/K; q=np.c_[q[:,0]+X0,Z1-q[:,1]]; 
    k=np.exp(-.5*(np.arange(-8,9)/3.)**2); k/=k.sum(); q=np.stack([np.convolve(np.r_[q[-8:,i],q[:,i],q[:8,i]],k,'valid') for i in(0,1)],1)[::4]; out.append(q.round(2).tolist()); print('hole',round(a),'mm2  x',q[:,0].min().round(1),q[:,0].max().round(1),' z',q[:,1].min().round(1),q[:,1].max().round(1))
tr=np.asarray(geo.tr); rt=np.asarray(geo.rt); half=lambda t:np.r_[t[:,[0,2]],(t[::-1,[0,2]]*[-1,1])].round(2)[::3].tolist()
json.dump(dict(holes=out,front=half(tr),rear=half(rt)),open('../out/sheets/opening.json','w'))
