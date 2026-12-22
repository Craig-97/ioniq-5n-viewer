"""bonnet chamfer: its upper and lower edge as two 3D curves from five photos -> bcr2.pkl (wheel frame, mm)"""
import numpy as np,cv2,pickle; from ph import crop; from prj import pr; from scipy.interpolate import PchipInterpolator as PC,make_interp_spline as MS; from scipy.optimize import least_squares
np.set_printoptions(precision=1,suppress=True,linewidth=200)
U={'S01':[(690,614.5),(700,609),(720,597.5),(740,586.5),(760,577.5),(780,570.5),(800,564.5),(820,560),(840,556.5),(860,553),(880,550)],
 'S02':[(1021,541),(1024,531),(1028,521),(1033,509),(1037,498),(1040.5,488)],
 'K67':[(892.5,768),(895,755),(899.5,737),(903,722),(906,708),(909,690),(911.5,670),(913.5,650),(915.3,625),(916.6,600)],
 'S40':[(1090,446.5),(1100,453.5),(1110,461.5),(1120,470.5),(1130,480.5),(1140,491),(1150,503.5),(1160,518),(1170,533.5),(1176,544)],
 'S34':[(320,601.5),(340,596),(360,592.5),(380,590),(400,588.2),(420,587),(440,585.2),(460,583.7)]}
L={'S01':[(700,610.5),(720,600.5),(740,591),(760,582.5),(780,575.5),(800,570.5),(820,566.5),(840,563.2),(860,560),(880,556.5)],
 'S02':[(1023,539),(1027,530),(1033,518),(1038,507.5),(1042,497.5),(1045,489)],
 'K67':[(897.5,748),(902,732),(906.5,714),(910.3,692),(913.3,670),(915.6,650),(917.6,625),(919.3,600)],
 'S34':[(290,609.5),(300,607),(320,602.8),(340,599.7),(360,597),(380,594.6),(400,593),(420,591.6),(440,590.4)]}
def snap(k,q,w=2.2):
    """move marks along the normal to the strongest step"""
    q=np.array(q,float); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.c_[-t[:,1],t[:,0]]; b=(q[:,0].min()-9,q[:,1].min()-9,q[:,0].max()+9,q[:,1].max()+9); W=int((b[2]-b[0])*8); a,_,_=crop(k,b,W,0); g=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),3); s=a.shape[1]/(b[2]-b[0]); d=np.linspace(-w,w,89); o=[]
    for i,(p,nn,tt) in enumerate(zip(q,n,t)):
        pr_=0
        for e in np.linspace(-2.5,2.5,21): c=((p+tt*e)[None]+nn*d[:,None]-[b[0],b[1]])*s; pr_=pr_+cv2.remap(g,c[:,0].astype(np.float32)[None],c[:,1].astype(np.float32)[None],1)[0]
        gr=np.abs(np.gradient(pr_))*np.exp(-(d/1.6)**2); j=gr.argmax(); o.append(d[j])
    o=np.array(o); m=np.array([np.median(o[max(0,i-1):i+2]) for i in range(len(o))]); return q+n*m[:,None],m
Y0,Y1=-722.,440.; KN=np.array([Y0,-600,-450,-300,-150,50,250,Y1]); ys=np.linspace(Y0,Y1,240)
cur=lambda p:np.stack([MS(KN,p[:8],3)(ys),ys,MS(KN,p[8:],3)(ys)],1)
def dist(k,C,q):
    c=pr(k,C); a,b=c[:-1],c[1:]; d=b-a; t=np.clip(((q[:,None]-a)*d).sum(2)/(d**2).sum(1),0,1); r=q[:,None]-a-d*t[...,None]; i=np.linalg.norm(r,axis=2).argmin(1); r=r[np.arange(len(q)),i]; n=np.c_[-d[i,1],d[i,0]]; n/=np.linalg.norm(n,axis=1)[:,None]; return (r*n).sum(1),i
if __name__=='__main__':
    import json; b=np.array(json.load(open('bcr.json')))[::-1]; x0=np.r_[np.interp(KN,b[:,1],b[:,0]),np.interp(KN,b[:,1],b[:,2])]; x0[[0,8]]=[615,433]; out={}
    for nm,D in (('U',U),('L',L)):
        Q={k:snap(k,q) for k,q in D.items()}; print(nm,'snap',{k:(np.abs(v[1]).mean().round(2),np.abs(v[1]).max().round(2)) for k,v in Q.items()})
        def f(p): C=cur(p); d2=np.r_[np.diff(p[:8],2),np.diff(p[8:],2)]; return np.concatenate([dist(k,C,v[0])[0] for k,v in Q.items()]+[d2*.004]+([] if nm=='U' else [(C[0]-out['U'][0])*.3]))
        r=least_squares(f,x0,loss='soft_l1',f_scale=.8); C=cur(r.x); out[nm]=C; x0=r.x
        for k,v in Q.items(): e=dist(k,C,v[0])[0]; print('  ',k,'mean abs %.2f max %.2f px'%(np.abs(e).mean(),np.abs(e).max()),e.round(1))
    pickle.dump(out,open('bcr2.pkl','wb')); i=np.arange(0,240,22); print(np.c_[out['U'][i],out['L'][i]]); print('old x,z at y',np.c_[ys[i],np.interp(ys[i],b[:,1],b[:,0]),np.interp(ys[i],b[:,1],b[:,2])])
