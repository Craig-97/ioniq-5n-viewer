"""Full-face race helmet, no maker's shape: its outside is one distance r(direction) from a point between the ears, so that the light mesh and every texel are read from the same exact form.
Helmet frame, mm: x left, y up, z forward. Out: k/part_head.npz (with neck cloth and strap), k/tile_helmet.npz"""
from figure import *; from bake import *; from look import vn; from suit import box,g1,stitch,at,child,many,DARK,BLUE,RED
PX=int(os.environ.get('HELMETPX',1216)); TRI=int(os.environ.get('HELMETTRI',4300)); PITCH=5.
SILVER=lin(np.array([196,201,207])/255); SKY=lin(np.array([92,136,184])/255); BLK=lin(np.array([17,18,20])/255); RUB=lin(np.array([24,25,27])/255)
smin=lambda a,b,k:-k*np.logaddexp(-a/k,-b/k)
def se(p,c,s,e): q=np.abs((p-np.array(c))/np.array(s)); return ((q**e).sum(-1)**(1/e)-1)*min(s)
ybot=lambda x,z: -112-9*sm(20,130,z)+7*np.exp(-((z+5)/60)**2)*sm(40,95,np.abs(x))
def shell(p): 
    a=se(p,(0,12,-12),(124.5,122,150),2.25); b=se(p,(0,-64,42),(101,66,121),2.7); c=se(p,(0,-52,-40),(109,82,106),2.4); d=smin(smin(a,b,13.),c,16.)
    return -smin(-d,p[...,1]-ybot(p[...,0],p[...,2]),3.5)
def base(D):
    lo=np.full(len(D),40.); hi=np.full(len(D),230.)
    for _ in range(34): m=(lo+hi)/2; f=shell(D*m[:,None])<0; lo=np.where(f,m,lo); hi=np.where(f,hi,m)
    return (lo+hi)/2
# the eyeport as seen from the side: upper and lower edge over the angle round the head (0 = front)
def port(p):
    """signed distance-like number for the visor's outline (mm, inside negative) and its coordinates: a = way round (mm), v = height between the edges"""
    th=np.degrees(np.arctan2(np.abs(p[...,0]),p[...,2]+8)); s=th*2.15; up=np.interp(th,[0,30,60,85,100,112],[52,51,47,38,29,22]); dn=np.interp(th,[0,30,60,85,100,112],[-38,-37,-31,-20,-10,-3]); c,h=(up+dn)/2,(up-dn)/2; L=104*2.15; q=np.maximum(np.abs(p[...,1]-c)-h,0); r=12.; ex=s-(L-r*1.4); ey=np.abs(p[...,1]-c)-(h-r); return np.where(ex>0,np.hypot(np.maximum(ex,0)/1.4,np.maximum(ey,0))-r,np.abs(p[...,1]-c)-h),s,(p[...,1]-c)/h
PIV=np.array([0,-6.,-6.])
rib=lambda d,a,b: sm(b,a,d)                                                      # 1 inside a, 0 outside b
def form(p,colour=False):
    """extra distance outward (mm) at the plain shell's point p; with colour: also colour, roughness"""
    x,y,z=p.T; ax=np.abs(x); d,s,v=port(p); h=np.zeros(len(p)); side=ax>70; bott=y-ybot(ax,z)
    ry,rz=y-PIV[1]-14,z-PIV[2]; rp=np.hypot(ry,rz); top=y>30; rim=sm(5,12,bott)
    # visor: lies on the shell, thin edge, a rubber seal in a groove round it
    vis=rib(d,-.9,.4); gas=rib(np.abs(d-2.6),1.6,2.4); h+=2.6*rib(d,-1.4,.5)-1.4*gas; vv=np.clip(v,-1,1)
    # hinge covers
    pv=side*rib(rp,20.5,22.); h+=side*(4.6*rib(rp,17.,22.)**.8*(vis*0+1)-1.1*rib(np.abs(rp-13.5),.5,1.4)-1.6*rib(np.abs(ry*.8+rz*.6),1.0,1.7)*rib(rp,7.4,8.4)+.9*rib(rp,8.2,9.4))
    # lift tab under the visor's lower edge, on both sides of the middle
    tb=box(s,y,78.,np.interp(78/2.15,[30,60],[-37,-31])+1.5,8.5,4.2,3.); tab=rib(tb,-.6,.6); h+=4.6*rib(tb,-2.4,.6)
    # chin bar: a wide mouth vent with ribs, and one slot each side
    def scoop(u,w,cu,cw,hu,hw,r,depth,lip,n=0,k=0):
        b=box(u,w,cu,cw,hu,hw,r); o=rib(b,-1.6,.2); H=-depth*o+lip*np.exp(-((b-2.0)/2.2)**2)
        if n: H=H+o*depth*.75*rib(np.abs(((u-cu)/k+.5)%1-.5)*k,.9,1.7)
        return H,o,b
    front=(z>40)&(y<-38); h1,o1,b1=scoop(ax,y+0*z,0,-74,31,8.0,6,8.5,1.7,1,11.); h2,o2,b2=scoop(s,y-.10*(s-110),112,-72,17,4.6,4,7.,1.4); h+=front*(h1+h2); vents=front*np.maximum(o1,o2)
    # crease that runs along the chin bar
    h+=(z>-20)*(y<-40)*sm(20,45,s)*1.7*np.exp(-((y+56-.07*(s-60))/3.2)**2)*np.sign(1.)*sm(200,150,s)
    # brow vents: two scoops above the visor
    br=(z>10)&(y>40); az=np.degrees(np.arctan2(ax,z+8)); w=y-72+.0*ax; h3,o3,b3=scoop(ax,w,38,0,12.5,3.6,3.4,7.,2.4); h+=br*h3; vents=np.maximum(vents,br*o3)
    # top intakes: long low humps with an opening in front
    tp=y>75; lx=ax-40-.05*z; bz=box(lx,z,0,-14,11.5,31,11); hump=rib(bz,-7.,1.0); op=rib(box(lx,z,0,15,7.5,3.4,2.4),-.8,.3); h+=tp*(6.2*hump*sm(-48,8,z)-6.*op); vents=np.maximum(vents,tp*op)
    # tail: the shell ends in a small spoiler with a hollow and an outlet below it
    bk=sm(-32,-66,z); lipy=34+.10*ax; t=y-lipy; tail=bk*sm(105,55,ax); h+=tail*(11.*np.exp(-np.maximum(t,0)/26.)*rib(-t,0.,5.5)*1.0-3.*np.exp(-((t+13)/8.)**2)); so=box(ax,y,34,14,16,3.,2.6); o5=bk*rib(so,-1.,.2); h+=-6.*o5; vents=np.maximum(vents,o5)
    # a fine step that parts the shell from the chin bar behind the hinge
    h+=side*(z<-26)*(-.0)
    # edge: rubber lip, then the padding goes up inside
    edge=rib(np.abs(bott-4.2),3.2,4.6); h+=1.5*edge; h=h*np.where(bott<1.5,0,1)+0
    if not colour: return h
    col=np.tile(SILVER,(len(p),1)); ro=np.full(len(p),.17); put=lambda m,c,r:(col.__setitem__(slice(None),col*(1-m[:,None])+c*m[:,None]),ro.__setitem__(slice(None),ro*(1-m)+r*m))
    e=.35; w0=19.5-.03*(z<-40)*0; upz=(d>4); band=rib(ax,w0-e,w0+e); put(band,SKY,.17); put(rib(np.abs(ax-24.2),1.7-e,1.7+e),RED,.17)
    sw=(z<20)&side; yy=y-(-34+.16*(-z-20)); k=sm(-.6,.6,-34-z-1.5*yy)*sm(-150,-112,z)*(ax>30); put(rib(np.abs(yy),6.5*sm(-150,-60,z)-e,6.5*sm(-150,-60,z)+e)*k,SKY,.17); put(rib(np.abs(yy-11*sm(-150,-60,z)),1.2,1.9)*k,RED,.17)
    put(vents,BLK*.55,.8); put(o3*0+br*rib(b3,2.2,3.0)*(1-o3),BLK*1.6,.42); put(front*rib(b1,2.4,3.2)*(1-o1),BLK*1.6,.42); put(tp*rib(bz,-1.2,-.2)*(1-op),BLK*1.6,.42)
    put(rib(np.abs(d-1.2),1.6,2.4),RUB,.75); put(vis*1.,lin(np.array([15,17,21])/255)*np.ones(3),.045); put(vis*rib(np.abs(d+1.3),.6,1.3),BLK,.35); put(tab,BLK*1.4,.4)
    put(pv,BLK*1.9,.34); put(side*rib(np.abs(rp-13.5),.4,1.3),BLK*.6,.6); put(side*rib(rp,8.2,9.2),lin(np.array([128,131,136])/255),.32); put(edge*(bott<9),RUB,.8); put((bott<2.2)*1.,BLK*.8,.95); return h,col,ro
def surf(D,colour=False):
    r=base(D); p=D*r[:,None]; o=form(p,colour); h=o[0] if colour else o
    # the hollow at the bottom: inside the edge the padding rises
    ed=p[:,1]-ybot(p[:,0],p[:,2]); flat=ed<1.2; q=np.hypot(p[:,0]/82,(p[:,2]-4)/104); inn=sm(1.02,.82,q)*flat; r2=r+h-inn*np.minimum(46,r*.4); return (D*r2[:,None],)+(o[1:] if colour else ())
def normals(D,e=.0022):
    a=np.where(np.abs(D[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]); u=nz(np.cross(a,D)); v=np.cross(D,u); P=[surf(nz(D+s*e*w))[0] for s,w in ((1,u),(-1,u),(1,v),(-1,v))]; return nz(np.cross(P[0]-P[1],P[2]-P[3]))
def snap(D,step):
    """corners that lie near a sharp outline are moved onto it, so that edges come out clean"""
    f1_=lambda D: port(D*base(D)[:,None])[0]
    def f2_(D): p=D*base(D)[:,None]; r=np.hypot(p[:,1]-PIV[1]-14,p[:,2]-PIV[2]); return np.where(np.abs(p[:,0])>70,r,99.)
    for fn,mid,lo,hi in ((f1_,-.45,-1.5,.6),(f1_,2.0,1.2,3.0),(f2_,19.5,17.,22.)):
        a=np.where(np.abs(D[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]); u=nz(np.cross(a,D)); v=np.cross(D,u); e=.002; d=fn(D); k=(np.abs(d-mid)<step*150*1.1)&(np.abs(D[:,0])>.004); Dk,uk,vk=D[k],u[k],v[k]; gu=(fn(nz(Dk+e*uk))-fn(nz(Dk-e*uk)))/(2*e); gv=(fn(nz(Dk+e*vk))-fn(nz(Dk-e*vk)))/(2*e); g2=gu*gu+gv*gv+1e-6; t=np.where(d[k]<mid,lo,hi); st=(t-d[k])/g2; mv=st[:,None]*(gu[:,None]*uk+gv[:,None]*vk); l=np.linalg.norm(mv,axis=1); mv*=np.minimum(1,step*1.1/(l+1e-9))[:,None]; D=D.copy(); D[k]=nz(Dk+mv)
    return D
def neck(g,Xb,Rm,O,uvb):
    """the hood's neck between collar and helmet, and the chin strap"""
    B=g.B; Wn=B.W[:,[i for i,b in enumerate(B.B) if b.startswith(('neck','head','jaw','spine01'))]].sum(1); L=(Xb-O)@Rm*1000; k=(Wn>.5)&(L[:,1]<-55)&(L[:,1]>-215)&(np.abs(L[:,0])<85); q=B.Q[k[B.Q].all(1)]; u,i=np.unique(q,return_inverse=True); Q=i.reshape(-1,4); V=Xb[u]; Vs,Qs,_=subdiv(V,Q); from hands import smooth; N=vn(Vs,tris(Qs)); Vs=smooth(Vs+N*.003,Qs,6); Fs=tris(Qs); N=vn(Vs,Fs); ku,F2=thin(Vs,N,Fs,np.zeros((len(Vs),2)),700,wn=.2); V,N=Vs[ku],N[ku]; c=V.mean(0); th=np.abs(np.arctan2(V[:,0],V[:,2]-c[2]+.0))/np.pi; y=V[:,1]; uv=np.stack([.02+.96*th,.03+.94*np.clip((y.max()-y)/.20,0,1)],1)
    c_=np.array([[78,-96,2],[70,-112,8],[52,-127,15],[26,-134,20],[0,-136,21.]]); c_=np.concatenate([c_,c_[-2::-1]*[-1,1,1]]); from scipy.interpolate import CubicSpline; t=np.linspace(0,1,25); cs=CubicSpline(np.linspace(0,1,len(c_)),c_); C=cs(t); T=nz(cs(t,1)); wd=np.tile([0,.18,1.],(25,1)); wd=nz(wd-T*(wd*T).sum(1)[:,None]); nn=np.cross(T,wd); P=[];NN=[]; 
    for a,b_ in ((-10,.9),(10,.9),(10,-.9),(-10,-.9)): P.append(C+wd*a+nn*b_); NN.append(nz(nn*b_*2+wd*a*.03))
    P=np.concatenate(P); NN=np.concatenate(NN); f=[]
    for r in range(4):
        a=np.arange(24)+25*r; b_=np.arange(24)+25*((r+1)%4); f+=[np.stack([a,a+1,b_+1],1),np.stack([a,b_+1,b_],1)]
    f=np.concatenate(f); nf=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); 
    if ((nf*NN[f].mean(1)).sum(1)).sum()<0: f=f[:,::-1]
    return (V,N,F2,uv,np.clip(sm(-190,-90,(V-O)@Rm[:,1]*1000),0,1)),(P/1000@Rm.T+O,NN@Rm.T,f,np.tile(uvb,(len(P),1)))
def neck_tile():
    h,w=128,384; v,u=np.meshgrid((np.arange(h)+.5)/h,(np.arange(w)+.5)/w,indexing='ij'); X_mm=u*200; Y=v*200; r=np.sin(2*np.pi*X_mm/2.6); s=np.sin(2*np.pi*(Y/2.2+.25*np.sign(r))); n=np.stack([.5+.20*np.cos(2*np.pi*X_mm/2.6),.5+.10*s,np.full_like(u,.93)],-1); c=lin(np.array([128,131,137])/255)*(1+.10*r[...,None])*(.94+.06*s[...,None]); np.savez(K+'/tile_neck.npz',n=n.astype('f4'),c=c.astype('f4'))
def frame_(g):
    """helmet frame -> D with the wheel straight"""
    B=g.B; R,P,_=g.at(0.); X=B.skin(R,P); own=np.array(B.B)[B.W.argmax(1)]; hd=X[B.W[:,[B.ix[b] for b in B.B if b in('head','jaw') or b.startswith(('special','oris','oculi','orbi','levator','temporalis','risorius','tongue','eye'))]].sum(1)>.6]; lo,hi=hd.min(0),hd.max(0); print('head box',np.round(lo,3),np.round(hi,3)); O=np.array([0,hi[1]+.038-.134,(lo[2]+hi[2])/2+.002]); return rodr(X_,np.radians(PITCH)),O,X
X_=np.array([1.,0,0])
def build():
    g=Figure(); B=g.B; Rm,O,Xb=frame_(g); print('helmet centre',np.round(O,3)); n=int(os.environ.get('HN',230))
    # half a sphere of directions, x >= 0: grid that is dense where the parts are
    th=np.linspace(0,np.pi,n*2+1); ph=np.r_[np.linspace(0,np.pi,int(n*1.35)+1)]; T_,Ph=np.meshgrid(th,ph,indexing='ij'); D=np.stack([np.sin(Ph)*np.sin(T_),np.cos(Ph),np.sin(Ph)*np.cos(T_)],-1); a,b=T_.shape; ids=np.arange(a*b).reshape(a,b); ids[:,0]=ids[0,0]; ids[:,-1]=ids[0,-1]; Q=np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],-1).reshape(-1,4); Dv=D.reshape(-1,3); Dv[np.abs(Dv[:,0])<1e-9,0]=0; Dv=snap(Dv,np.pi/(2*n)); V,=surf(Dv); N=normals(Dv); N[Dv[:,0]==0,0]=0; N=nz(N); F=tris(Q); 
    F=F[[len(set(t))==3 for t in F.tolist()]]; u,i=np.unique(F,return_inverse=True); F=i.reshape(-1,3); V,N,Dv=V[u],N[u],Dv[u]; f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); s=np.sign(((f*N[F].mean(1)).sum(1)).sum()); F=F if s>0 else F[:,::-1]; lock=Dv[:,0]==0
    k,FL=thin(V/1000,N,F,np.zeros((len(V),2)),TRI,wn=.35); VL,NL,DL=V[k],N[k],Dv[k]; print('half helmet',len(F),'->',len(FL))
    # smooth normals of the light mesh rather than the exact ones at a corner on an edge
    NL=nz(.5*vn(VL,FL)+.5*NL); NL[DL[:,0]==0,0]=0; NL=nz(NL)
    # lay flat: one cut along the bottom's border
    ed=VL[:,1]-ybot(VL[:,0],VL[:,2]); q4=np.concatenate([FL,FL[:,2:]],1); fb=ed[FL].max(1)<3.2; E=np.concatenate([FL[:,[0,1]],FL[:,[1,2]],FL[:,[2,0]]]); fi=np.tile(np.arange(len(FL)),3); ue,inv,cn=np.unique(np.sort(E,1),axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); o=np.argsort(inv,kind='stable'); st=np.r_[0,np.cumsum(cn)][:-1]; fa,fc=fi[o[st]],fi[o[np.minimum(st+1,len(o)-1)]]; seam=(cn==2)&(fb[fa]!=fb[fc])
    uvq,isl=unwrap(VL,q4,(ue,seam),scale=lambda f:.45 if fb[f].mean()>.5 else 1.,margin=.008,rot='ANY'); src,Q2,uv=split(q4,uvq); FF=Q2[:,:3]; S=PX; tid,bc=raster(uv,FF,S,S); m=tid>=0; w=bc[m].astype(float); t=tid[m]; Dt=nz((DL[src][FF[t]]*w[...,None]).sum(1)); print('islands',isl.max()+1,'texels',m.sum(),'corners',len(src)); Pt=(VL[src][FF[t]]*w[...,None]).sum(1); Dt=nz(Pt); Ps,col,ro=surf(Dt,True); Nf=normals(Dt); area=np.linalg.norm(np.cross(VL[FL[:,1]]-VL[FL[:,0]],VL[FL[:,2]]-VL[FL[:,0]]),axis=1).sum()/2; print('mm per texel',round(np.sqrt(area/m.sum()),2))
    h=np.zeros(len(Pt)); h+=.006*noise(Ps/1000,900.,3); im,H,_=relief2(VL[src]/1000,NL[src],FF,uv,pad(picture(m,Nf),m),pad(picture(m,h/1000),m),m,blur=.3,tilt=.08)
    # dirt and shade in the recesses
    full=(np.concatenate([V,V*[-1,1,1]])/1000,np.concatenate([F,F[:,::-1]+len(V)])); A=ao(Ps/1000+Nf*.0006,Nf,full,n=48,far=.03,bias=.0008); Ai=gf(pad(picture(m,A),m),.8); c=pad(picture(m,col*(np.clip(Ai[m],0,1)**1.1)[:,None]*(1+.012*noise(Ps/1000,30.,4))[:,None]),m); rr=pad(picture(m,ro),m); im[...,2]=rr
    np.savez(K+'/tile_helmet.npz',n=im.astype('f4'),c=c.astype('f4')); W3=lambda P:P/1000@Rm.T+O; Vh=np.concatenate([VL[src],VL[src]*[-1,1,1]]); Nh=np.concatenate([NL[src],NL[src]*[-1,1,1]]); Fh=np.concatenate([FF,FF[:,::-1]+len(src)]); blk=uv[FF[(VL[FL].mean(1)[:,1]-ybot(VL[FL].mean(1)[:,0],VL[FL].mean(1)[:,2]))<1.][5]].mean(0) if 1 else 0; (nV,nN,nF,nu,nw),(sV,sN,sF,su)=neck(g,Xb,Rm,O,blk); neck_tile(); a_,b_=len(Vh),len(nV)
    # two pictures: helmet and neck; the sheet puts them in their places
    W2=np.zeros((a_+b_+len(sV),2)); W2[:,0]=1; W2[a_:a_+b_,0]=nw; W2[a_:a_+b_,1]=1-nw; np.savez(K+'/part_head.npz',name='head',mat='kit',V=np.concatenate([W3(Vh),nV,sV]),N=np.concatenate([Nh@Rm.T,nN,sN]),F=np.concatenate([Fh,nF+a_,sF+a_+b_]),uv=np.concatenate([uv,uv,nu,su]),W=W2,bones=np.array(['head','still']),tile='helmet',tile2='neck',from2=a_,to2=a_+b_); print('neck',len(nF),'strap',len(sF)); np.savez(K+'/helmetD.npz',V=W3(Vh),N=Nh@Rm.T,F=Fh,uv=np.concatenate([uv,uv]),O=O,R=Rm); print('helmet',len(Vh),len(Fh)); return W3(Vh),Fh,im,c,Xb
if __name__=='__main__':
    from look import *; V,F,im,c,Xb=build(); s=np.load(K+'/suit.npz'); st=np.load(K+'/seat.npz'); B=Body(); O=np.array([0,.97,.2]); h=np.load(K+'/helmetD.npz'); C=c[np.clip((h['uv'][:,1]*PX).astype(int),0,PX-1),np.clip((h['uv'][:,0]*PX).astype(int),0,PX-1)]; C=np.clip(C*1.2,0,1); parts=[(V,F,C,h['N']),(s['P'][4],tris(s['Q']),(.05,.08,.16)),(st['V']+[0,0,.1],st['F'],(.2,.2,.21)),(Xb,B.F,(.6,.5,.4))]
    I=[shade(parts,O+np.array(e),O,30,(800,800),sun=(.5,1,.6),ao=20) for e in ((.75,.1,.1),(.5,.15,.65),(-.1,.2,.85),(.3,.6,.4),(.5,.3,-.65),(.1,-.35,.7))]
    save(W+'/pics/helmet.jpg',I,3); from PIL import Image; Image.fromarray((np.concatenate([np.clip(im,0,1),srgb(c)],1)*255).astype('u1')).save(W+'/pics/helmet_uv.png')
