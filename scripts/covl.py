import sys,numpy as np,pickle,curves as cu,cutfit as cf,cuttri as ct,grid
from PIL import Image,ImageDraw
d=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else '../refs/cutba.pkl','rb')); COL=dict(tr=(255,60,60),rt=(255,60,255),GP=(0,255,0),RD=(255,255,0),CR=(0,255,255),CI=(80,140,255),CL=(255,140,0),PA=(255,120,200),TE=(160,255,160),RE=(255,255,255))
def ov(v,side,x0,y0,x1,y1,W=1500,g=.5):
    w=ct.cv(v); k={'U57R':'U57','K54L':'K54'}.get(w,w); im=Image.open(grid.R+grid.V[k]).convert('RGB'); s=im.width/1900; z=W/(x1-x0); c=im.crop([round(a*s) for a in (x0,y0,x1,y1)]).resize((W,round((y1-y0)*z)),Image.LANCZOS); a=np.asarray(c).astype(float)/255; a=np.clip(a/np.percentile(a.mean(2),98),0,1)**g; c=Image.fromarray((a*200).astype('uint8')); D=ImageDraw.Draw(c); P=lambda X:[((u-x0)*z,(q-y0)*z) for u,q in cu.project(d['CAM'][w],np.atleast_2d(X)*[side,1,1],cf.Hh[w])]
    for n,q in list(d['C'].items())+list(d['Q'].items()): D.line(P(cu.basis(len(q),np.linspace(0,1,200))@q),fill=COL[n],width=2); D.text(P((cu.basis(len(q),[.5])@q))[0],n,fill=COL[n])
    for n,X in d['X'].items(): u,q=P(X)[0]; D.ellipse([u-5,q-5,u+5,q+5],outline=(255,0,0),width=2); D.text((u+7,q-5),n,fill=(255,255,255))
    return c
if __name__=='__main__':
    L=[('U51',1,440,760,1180,1240),('U51',-1,1500,380,1840,780),('U57R',-1,1420,415,1625,545),('K54L',1,425,372,545,452),('K25',-1,130,470,860,850),('U30',-1,500,460,980,730),('S12',-1,1015,410,1345,615),('G',1,1030,620,1180,715)]
    for i,a in enumerate(L): ov(*a).save(f'../refs/g/ov{i}.jpg')
