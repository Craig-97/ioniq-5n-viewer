"""Cuts the suit into its panels and lays them flat. Out: k/suituv.npz"""
from panels import *; from bake import *; from look import *
if __name__=='__main__':
    B=Body(); z=np.load(K+'/pattern.npz'); V,Q,Wt=z['V'],z['Q'],z['W']; C=Cut(B); E,s,L=C.seams(V,Q,Wt)
    SC={0:1.22,1:1.22,2:1.,3:.72,4:.70,5:.70,6:1.25}
    uv,isl=unwrap(V,Q,(E,s),scale=lambda f:SC[int(np.bincount(L[f]%10).argmax())]); np.savez(K+'/suituv.npz',uv=uv,isl=isl,L=L)
    A=np.linalg.norm(np.cross(V[Q[:,2]]-V[Q[:,0]],V[Q[:,3]]-V[Q[:,1]]),axis=1)/2; d1,d2=uv[:,2]-uv[:,0],uv[:,3]-uv[:,1]; a=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/2; k=np.sqrt(a/A); print('islands',isl.max()+1,'filled',a.sum())
    for i in range(isl.max()+1): m=isl==i; print(i,'faces',m.sum(),'panel',np.bincount(L[m]).argmax(),'texel mm at 2048',np.round(1000/2048/np.quantile(k[m],[.02,.5,.98]),2))
    pal=np.array([[.2,.4,.9],[.2,.8,.9],[.9,.3,.2],[.9,.7,.2],[.3,.8,.3],[.7,.9,.3],[.8,.3,.8],[1,1,1],[0,0,0],[0,0,0],[.4,.2,.9],[.4,.9,.8],[0,0,0],[0,0,0],[.1,.5,.2],[.5,.6,.1]]); cu=V[Q].reshape(-1,3); qq=np.arange(len(cu)).reshape(-1,4); F=np.concatenate([qq[:,[0,1,2]],qq[:,[0,2,3]]]); col=np.repeat(pal[L],4,0); o=(cu,F,col)
    I=[shade([o],e,t,28,(620,800),ao=4) for e,t in (((0,.1,4),(0,0,0)),((3,.4,-2.6),(0,0,0)),((.5,1.2,1.4),(.1,.55,0)),((-2.2,.3,2),(0,0,0)))]; save(W+'/pics/panels.jpg',I,4)
    from PIL import Image,ImageDraw; im=Image.new('RGB',(1400,1400),(30,30,30)); d=ImageDraw.Draw(im)
    for q,l in zip(uv,L): d.polygon([tuple(p*1400) for p in q],fill=tuple(int(x*200) for x in pal[l]),outline=(20,20,20))
    im.save(W+'/pics/suituv.png')
