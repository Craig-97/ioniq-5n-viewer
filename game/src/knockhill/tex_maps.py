"""Bakes the maps that belong to this place: near (albedo), class (hard / gravel distance, sunlight), land (lit colours), road (tone, rubber, sunlight)."""
from light import *
from PIL import Image
import sys
OUT=sys.argv[1] if len(sys.argv)>1 else KH+'out'
def save(a,n,q,ss=0): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{n}',quality=q,subsampling=ss,optimize=True)
def cloudshade(x,z): 
    """soft moving-cloud shadows, none near the circuit"""
    n1=noise(1024,120,77,3); c=bil(n1,np.asarray(x)/14.+512,np.asarray(z)/14.+512); r=np.hypot(np.asarray(x)-45,np.asarray(z)-190); return 1-.62*sm(.35,1.1,c)*sm(560,1100,r)
if __name__=='__main__':
    n=np.load(KH+'near.npz'); A,grav,hard=n['A'],n['grav'],n['hard']; H=GH; gz_,gx_=np.gradient(cv2.GaussianBlur(H,(0,0),1.)); Nn=np.stack([-gx_,np.ones_like(H),-gz_],-1); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True); nl=np.clip(Nn@SUN,0,1)
    P=np.stack([gx,H+.03,gz],-1).reshape(-1,3); v=np.concatenate([sunvis(P[i:i+262144],self_=.0) for i in range(0,len(P),262144)]).reshape(NW,NW); sunl=v*nl/SUN[1]*.62                 # .62 = flat ground in full sun
    # darkening at the foot of walls, barriers and under trees
    ch=cv2.resize(CH,(NW,NW),interpolation=cv2.INTER_AREA); th=cv2.resize(TH,(NW,NW),interpolation=cv2.INTER_AREA); ob=np.clip((ch-H)/2.,0,1); ob=np.where(ch<-500,0,ob); tb=np.clip((th-H)/6.,0,1); tb=np.where(th<-500,0,tb); ao=np.clip(1-.55*cv2.GaussianBlur(ob.astype(np.float32),(0,0),1.6)-.45*cv2.GaussianBlur(tb.astype(np.float32),(0,0),2.),.35,1)
    print('sunlit share',(v>.5).mean())
    save(np.sqrt(np.clip(A*ao[...,None],0,.30)/.30),'circuit_near.jpg',88)
    enc=lambda d: .5+np.clip(d,-4,4)/8*.98
    mow=1-sm(5,15,np.load(KH+'height.npz')['d']); save(np.stack([enc(hard),enc(grav),mow],-1),'circuit_class.jpg',90)
    l=np.load(KH+'land.npz'); lx,lz=np.meshgrid(LX0+(np.arange(LW)+.5)*LR,LZ0+(np.arange(LW)+.5)*LR); LH=l['H']; gz_,gx_=np.gradient(LH,LR); Nn=np.stack([-gx_*1.25,np.ones_like(LH),-gz_*1.25],-1); Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True); nl=np.clip(Nn@SUN,0,1)*cloudshade(lx,lz)
    la=l['A']*np.array([1.0,1.10,.92]); lit=la[...,:3]*(SUNC*nl[...,None]+SKYC*.95); save(np.sqrt(np.clip(lit,0,1.)),'circuit_land.jpg',88,2)
    # road
    W=2048; r=np.random.default_rng(4); col_=np.arange(W)//256; lat=((np.arange(W)%256)+.5-128)/128; jj=np.arange(W); s=(col_[None,:]+(jj[:,None]-8+.5)/2032.)*L/8; la=lat[None]*col(MW,s); hwv=col(hw,s); rlv=col(rl,s); kv=np.abs(col(G1(np.abs(k),14,mode='wrap'),s)); e=hwv-np.abs(la)
    def strips(sx,sy,seed):
        a=np.random.default_rng(seed).standard_normal((16256,256)).astype(np.float32); m=int(8*sy)+2; a=np.pad(a,((m,m),(0,0)),mode='wrap'); a=cv2.GaussianBlur(a,(0,0),sigmaX=sx*2,sigmaY=sy*2)[m:-m]      # one long strip that joins up with itself, cut into the eight columns
        return np.concatenate([a[(c*2032-8+np.arange(W))%16256] for c in range(8)],1)
    st=strips(1.2,60,1); st/=st.std(); bl=strips(9,40,2); bl/=bl.std(); fi=strips(.8,1.5,3); fi/=fi.std()
    acc=np.gradient(D['v'])/ds*D['v']; brake=np.clip(-col(G1(acc,8,mode='wrap'),s)/7.,0,1)
    dl=la-rlv; rub=.62*np.exp(-(dl/1.55)**2)*(.55+.45*np.clip(kv/.02,0,1)+.35*brake)+.30*np.exp(-((np.abs(dl)-.82)/.30)**2)*(.35+brake*.8); rub=np.clip(rub*(1+.16*st)+.10*np.clip(st-1.1,0,2)*np.exp(-(dl/3.2)**2),0,1)*np.clip((e-.05)/.7,0,1)
    tone=.5+.030*bl+.022*st+.02*fi
    # paving joints: the machine laid it in three passes; repairs; tar-sealed cracks
    for j,(q,w,a) in enumerate(((-1.75,.10,-.075),(1.72,.10,-.065))): tone+=a*np.exp(-((la-q-.05*np.sin(s*.05+j))/w)**2)*(.6+.4*(st>0))
    for _ in range(46):
        s0=r.uniform(0,L); ln=r.uniform(4,34); l0=r.uniform(-4,3); w=r.uniform(1.2,3.4); t=r.choice([-.075,-.05,.045,.06]); m=((s-s0)%L<ln)&(la>l0)&(la<l0+w); edge=((s-s0)%L<ln+.25)&((s-s0)%L>-.25)&(la>l0-.12)&(la<l0+w+.12)&~m; tone=np.where(m,tone+t,np.where(edge,tone-.05,tone))
    for _ in range(90):
        s0=r.uniform(0,L); ln=r.uniform(3,22); l0=r.uniform(-4.6,4.6); wob=l0+.35*np.sin((s-s0)*r.uniform(.2,.6)+r.uniform(0,6)); m=((s-s0)%L<ln); tone-=.10*m*np.exp(-((la-wob)/.09)**2)
    for _ in range(70):                                # skid marks in the braking zones
        i=r.choice(n_:=len(S),p=(np.clip(-G1(acc,8,mode='wrap'),.02,8)/np.clip(-G1(acc,8,mode='wrap'),.02,8).sum())); s0=S[i]; ln=r.uniform(8,40); off=r.normal(0,.9); fade=np.clip(1-((s-s0)%L)/ln,0,1)*((s-s0)%L<ln)
        for wv in(-.8,.8): rub+=.34*fade*np.exp(-((dl-off-wv)/.13)**2)
    dust=np.exp(-np.clip(e,0,9)/.55)*.055; tone+=dust; rub=np.clip(rub,0,1)
    # where the surface has gone old: in stretches, away from the repairs, more at the edges and in the braking zones
    age=.5+.42*G1(r.standard_normal(len(S)),18,mode='wrap')*np.sqrt(2*np.sqrt(np.pi)*18)*.55; old_=np.clip(col(age,s)+.10*bl+.12*np.clip(1-e/2.2,0,1)+.12*brake-.35*(np.abs(tone-.5)>.045),0,1); old_=sm(.66,.92,old_)
    import pit_tex; save(np.concatenate([np.stack([tone,rub,old_],-1),pit_tex.columns()],1),'circuit_road.jpg',86)
