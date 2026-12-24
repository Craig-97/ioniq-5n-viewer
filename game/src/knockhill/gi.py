"""Path-traced light for the circuit, worked out once and stored.   usage: gi.py CIRCUIT.bin ATLAS.jpg OUTDIR
Writes  gl_light.jpg  1 m      light from sky and surroundings, RGB
        gl_geo.jpg    1 m      ground normal x and z, sun (0..1)
        gl_fine.jpg   0.25 m   tiles along the lap: sun, light from sky and surroundings (grey), wear of the turf
        gl.json                the tile table;  gl_props.npz / gl_trees.npz: light on everything that stands up"""
import sys; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]
import time,os
from concurrent.futures import ProcessPoolExecutor
from light import *
import struct,pit
T0=time.time(); JOBS=int(os.environ.get('JOBS',3)); FINE=.25; TM=32; PAD=8; TPX=int(TM/FINE); IMAX=1.6            # largest stored indirect light
LUM=np.array([.2126,.7152,.0722]); FOL=np.array([.040,.062,.022]); SEAMLESS=0
def load(fn):
    b=open(fn,'rb').read(); n=struct.unpack('<I',b[4:8])[0]; H=json.loads(b[12:12+n]); o=12+n; q=np.array(H['q']['lo']),np.array(H['q']['ext']); arr=lambda t,k: np.frombuffer(b,t,k[1],o+k[0]); M={}
    for m in H['meshes']:
        P=arr('<f4',m['pos']).reshape(-1,3) if m['raw'] else arr('<u2',m['pos']).reshape(-1,3)/65535*q[1]+q[0]; F=arr('<u4' if m['i32'] else '<u2',m['idx']).reshape(-1,3).astype(np.int64); e=dict(P=P,F=F)
        if 'uv' in m: e['uv']=arr('<u2',m['uv']).reshape(-1,2)/65535
        M[m['mat']+str(m['chunk'])]=e
    TR=np.concatenate([arr('<f4',t['data']).reshape(-1,8) for t in H['trees']]); return H,M,TR
def fib(n): i=np.arange(n)+.5; r=np.sqrt(i/n); t=np.pi*(1+5**.5)*i; return np.stack([r*np.cos(t),r*np.sin(t),np.sqrt(1-r*r)],1)
def frame(N):
    s=np.where(N[:,2]>=0,1.,-1.); q=-1/(s+N[:,2]); b=N[:,0]*N[:,1]*q; return np.stack([1+s*N[:,0]**2*q,s*b,-s*N[:,0]],1),np.stack([b,s+N[:,1]**2*q,-N[:,1]],1)
def skyl(d):
    """light from the sky by direction; the mean over a level surface is SKYC"""
    y=np.clip(d[:,1],0,1)[:,None]; g=np.clip(d@SUN,0,1)[:,None]; c=np.array([.62,.74,.92])*(1-y)**2+np.array([.36,.50,.80])*(1-(1-y)**2)+np.array([1.1,.95,.70])*g**6; return c/SKN*SKYC
SKN=1.; _d=fib(4000); _d=np.stack([_d[:,0],_d[:,2],_d[:,1]],1); SKN=skyl(_d).mean(0)/SKYC
_R={}
def caster(fn):
    if fn not in _R:
        from trimesh.ray.ray_pyembree import _EmbreeWrap as E; o=np.load(fn); _R[fn]=(E(o['V'],o['F'],100/np.linalg.norm(np.ptp(o['V'],0))),o['rad'])
    return _R[fn]
def sun_job(a):
    P,N,fn,spp,jit,lift,seed=a; R,_=caster(fn); r=np.random.default_rng(seed); n=len(P); v=np.zeros(n,'f4'); A=np.cross(SUN,[0,1.,0]); A/=np.linalg.norm(A); B=np.cross(SUN,A)
    for k in range(spp):
        q=.00465*np.sqrt(r.random(n)); t=r.random(n)*2*np.pi; D=SUN+A*(q*np.cos(t))[:,None]+B*(q*np.sin(t))[:,None]; O=P+N*.012; O[:,1]+=lift
        if jit: O=O+np.c_[r.random(n)-.5,np.zeros(n),r.random(n)-.5]*jit; O[:,1]-=((O[:,[0,2]]-P[:,[0,2]])*N[:,[0,2]]).sum(1)/np.maximum(N[:,1],.3)
        v+=R.run(O.astype('f4'),D.astype('f4'),query='OCCLUDED')<0
    return v/spp
def sky_job(a):
    P,N,fn,spp,seed=a; R,rad=caster(fn); n=len(P); A,B=frame(N); ph=np.random.default_rng(seed).random(n)*2*np.pi; c,s=np.cos(ph)[:,None],np.sin(ph)[:,None]; A,B=A*c+B*s,B*c-A*s; O=(P+N*.02).astype('f4'); o=np.zeros((n,3),'f4')
    for d in fib(spp):
        dr=A*d[0]+B*d[1]+N*d[2]; k=R.run(O,dr.astype('f4'),output=1)['primID']; m=k<0; o[~m]+=rad[k[~m]]; q=skyl(dr[m]); lo=dr[m][:,1]<0; q[lo]=[.13,.17,.08]; o[m]+=q
    return o/spp
def run(job,P,N,*a,step=120000):
    J=[(P[i:i+step],N[i:i+step],*a,i) for i in range(0,len(P),step)]
    with ProcessPoolExecutor(JOBS) as p: return np.concatenate(list(p.map(job,J)))
def run2(P,N,tmp,lift,step=120000):
    J=[(P[i:i+step],N[i:i+step],tmp+'/all0.npz',20,FINE*1.1,lift[i:i+step],i) for i in range(0,len(P),step)]
    with ProcessPoolExecutor(JOBS) as p: return np.concatenate(list(p.map(sun_job,J)))
def crowns(TR):
    """leaf clusters that stand in for the tree cards: they let as much sun through as a real crown"""
    q=np.random.default_rng(3); V=[]; cl=np.abs(frenet(TR[:,[0,2]])[1])
    for (x,y,z,h,w,t,ti,rn),c in zip(TR,cl):
        if t>5.5 or h<.8: continue
        n=420 if c<45 else 150 if c<110 else 60; con=t<2.5
        if t==5: h=h*2*.5; w=w*.9
        u=q.random(n); a=q.random(n)*2*np.pi; r=np.sqrt(q.uniform(.12,1,n))
        if t<1.5: yy_=h*(.06+.92*u**1.25); R=w*.36*(1-yy_/h)**.85+.06; ar=w*h*.30
        elif t<2.5: yy_=h*(.35+.62*u); R=w*.36*np.sqrt(np.clip(1-((yy_/h-.62)/.40)**2,.05,1)); ar=w*h*.36
        else:
            c0,hh=(.62,.37) if t<4.5 else (.46,.46); e=q.uniform(-1,1,n); yy_=h*(c0+hh*e); R=w*.44*np.sqrt(np.clip(1-e*e,.02,1)); ar=w*h*hh*1.35
        C_=np.stack([x+np.cos(a)*R*r,y+yy_,z+np.sin(a)*R*r],1); S=np.sqrt(2.9*ar/n)*q.uniform(.7,1.3,n); a1=q.standard_normal((n,3)); a1[:,1]*=.6; a1/=np.linalg.norm(a1,axis=1)[:,None]; a2=np.cross(a1,q.standard_normal((n,3))); a2/=np.linalg.norm(a2,axis=1)[:,None]
        V.append(np.stack([C_-a1*S[:,None]*.6-a2*S[:,None]*.4,C_+a1*S[:,None]*.6-a2*S[:,None]*.4,C_+a2*S[:,None]*.75],1))
        if t>=2 and t<4.5 and c<110: k=.018*h; V.append(np.array([[[x-k,y,z],[x+k,y,z],[x,y+h*.7,z]],[[x,y,z-k],[x,y,z+k],[x,y+h*.7,z]]]))
    return np.concatenate(V)
def blur(I,s): return cv2.GaussianBlur(I.astype('f4'),(0,0),s)
_UV=json.load(open(os.path.dirname(ARG[1])+'/circuit_atlas.json')) if len(ARG)>1 else None
def _incell(uv,c): x0,y0,x1,y1=_UV[c]; h=_UV['_h'][3]; return (uv[:,0]>x0/1024)&(uv[:,0]<x1/1024)&(uv[:,1]>y0/h)&(uv[:,1]<y1/h)
UVA_TUBE=lambda uv:_incell(uv,'tube'); UVA_SKY=lambda uv:_incell(uv,'skyin')
def lamps(P,N,tmp):
    """light of the lamps in the garages, straight on to a surface: too small to be found by the rays of sky_job2"""
    P=np.asarray(P,float); o=np.zeros((len(P),3)); f=KH+'pit_lamps.npy'
    if not os.path.exists(f): return o
    LM=np.load(f); r=P[:,[0,2]]-pit.GA; k=np.flatnonzero((np.abs(r@pit.GE-pit.GL/2)<pit.GL/2+9)&(r@pit.GO>-11)&(r@pit.GO<pit.GW+.3)&(P[:,1]<5)); R,_=caster(tmp+'/all0.npz')
    if not len(k): return o
    p,m=P[k]+np.asarray(N)[k]*.03,np.asarray(N)[k]; e=np.array([pit.GO[0],0,pit.GO[1]])
    for q in LM:
        for h in((-.45,.45) if q[6] else (-.8,0.,.8)):
            d=q[:3]+e*h-p; l=np.linalg.norm(d,axis=1)+1e-6; u=d/l[:,None]; g=np.where(u[:,1]>0,u[:,1],-.22*u[:,1])*np.clip((u*m).sum(1),0,1)/np.maximum(l,.35)**2; i=np.flatnonzero((g>2e-4)&(l<16))
            if not len(i): continue
            t=R.run(p[i].astype('f4'),u[i].astype('f4'),output=1); free=(t['primID']<0)|(t['tfar']/R.scale>l[i]-np.where(u[i,1]>0,.12,.35)); o[k[i[free]]]+=q[3:6]*(g[i[free]]/(2 if q[6] else 3))[:,None]
    return o
def main(bin_,atlas,out):
    log=lambda *a: print('%5.0f s'%(time.time()-T0),*a,flush=True); H,M,TR=load(bin_); tmp=out+'/tmp_gi'; os.makedirs(tmp,exist_ok=True); near=np.maximum(np.abs(TR[:,0]-45),np.abs(TR[:,2]-150))<620; LV=crowns(TR[near]); at_=cv2.cvtColor(cv2.imread(atlas),cv2.COLOR_BGR2RGB)/255.; at_=cv2.GaussianBlur((at_**2.2).astype('f4'),(0,0),5)
    V=[];F=[];kind=[];off=0; pr=[k for k in M if k[:5]=='props']
    for k,m in M.items():
        if k[:4] in('road','grou','prop','land'):
            f=m['F']; c=m['P'][f].mean(1); 
            if k[:4]=='land': f=f[(np.abs(c-[45,0,150])[:,[0,2]].max(1)<1600)]
            V.append(m['P']);F.append(f+off);kind+=[k]*len(f);off+=len(m['P'])
    F.append(np.arange(len(LV)*3).reshape(-1,3)+off);V.append(LV.reshape(-1,3));kind+=['leaf']*len(LV); V=np.concatenate(V);F=np.concatenate(F);kind=np.array(kind); log('triangles',len(F),'leaves',len(LV)); isg=np.char.startswith(kind,'road')|np.char.startswith(kind,'grou'); isp=np.char.startswith(kind,'prop')
    np.savez(tmp+'/ground.npz',V=V,F=F[isg],rad=np.zeros((1,3),'f4')); np.savez(tmp+'/all0.npz',V=V,F=F,rad=np.zeros((1,3),'f4'))
    # heights as drawn, and smooth normals from the survey raster
    def ground(x,z):
        R,_=caster(tmp+'/ground.npz'); h=R.run(np.stack([x,np.full(len(x),160.),z],1).astype('f4'),np.repeat(np.array([[0,-1,0]],'f4'),len(x),0),output=1); y=160-h['tfar']/R.scale; b=h['primID']<0
        if b.any(): y[b]=gh(x[b],z[b])
        return y
    Hs=cv2.GaussianBlur(GH,(0,0),1.); gz_,gx_=np.gradient(Hs); s_,l_,d_=frenet(GP); onr=((np.abs(l_)<col(hw,s_)+.8)|shapely.contains_xy(pit.region(),GP[:,0],GP[:,1])).reshape(NW,NW); TN=np.stack([-gx_,np.ones_like(Hs),-gz_],-1); TN/=np.linalg.norm(TN,axis=-1,keepdims=True)
    # the road surface has its own height: slope from the drawn mesh there
    Y=ground(gx.ravel(),gz.ravel()).reshape(NW,NW); g2,g1=np.gradient(blur(Y,.8)); RN=np.stack([-g1,np.ones_like(Y),-g2],-1); RN/=np.linalg.norm(RN,axis=-1,keepdims=True); w=blur(onr.astype('f4'),1.)[...,None]; TN=TN*(1-w)+RN*w; TN/=np.linalg.norm(TN,axis=-1,keepdims=True)
    P=np.stack([gx.ravel(),Y.ravel(),gz.ravel()],1); N=TN.reshape(-1,3); sun=run(sun_job,P,N,tmp+'/all0.npz',12,1.,.08).reshape(NW,NW); log('sun, 1 m; share lit',sun.mean().round(3))
    # what every surface sends back: albedo times what falls on it
    Q=np.load(KH+'near.npz'); A=Q['A']*np.array([1.05,1.03,.95]); mg=np.clip(Q['grav']/.6+.5,0,1)[...,None]; mh=np.clip(Q['hard']/.6+.5,0,1)[...,None]; A=A*(1-mg)+np.array([.168,.145,.114])*mg; A=A*(1-mh)+np.array([.086,.0855,.085])*mh; A[onr]=[.070,.071,.073]
    RG=(A*(SUNC*(sun*np.clip(TN@SUN,0,1))[...,None]+SKYC*.85)).astype('f4'); rad=np.zeros((len(F),3),'f4'); c=V[F].mean(1); i=np.clip((c[:,0]-NX0).astype(int),0,NW-1); j=np.clip((c[:,2]-NZ0).astype(int),0,NW-1); rad[isg]=0
    n_=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n_/=np.linalg.norm(n_,axis=1)[:,None]+1e-9
    pi=np.flatnonzero(isp); UVv=np.concatenate([M[k]['uv'] for k in pr]); Fp=np.concatenate([M[k]['F']+o for k,o in zip(pr,np.r_[0,np.cumsum([len(M[k]['P']) for k in pr])[:-1]])]); uc=UVv[Fp].mean(1); W,W1=at_.shape[:2]; al=at_[np.clip((uc[:,1]*W).astype(int),0,W-1),np.clip((uc[:,0]*W1).astype(int),0,W1-1)]*.82
    vs=run(sun_job,c[pi],n_[pi],tmp+'/all0.npz',4,0,0); ES=SUNC*(vs*np.clip(n_[pi]@SUN,0,1))[:,None]; el=lamps(c[pi],n_[pi],tmp); rad[pi]=al*(ES+el+SKYC*(.35+.4*np.clip(n_[pi][:,1:2]+.3,0,1)))
    lf=np.flatnonzero(kind=='leaf'); vs=run(sun_job,c[lf]+SUN*.25,np.repeat(SUN[None],len(lf),0),tmp+'/all0.npz',1,0,0); rad[lf]=FOL*(SUNC*(.55*vs)[:,None]+SKYC*.40)
    ld=np.char.startswith(kind,'land'); rad[ld]=[.16,.19,.10]
    # large ground triangles send back what the raster says at the point that is hit; cut them up so that every piece is small
    big=np.flatnonzero(isg); G=V[F[big]]; gr=rad[big]; reg=[]; 
    np.savez(tmp+'/hit.npz',RG=RG)
    np.savez(tmp+'/all1.npz',V=V,F=F,rad=rad); np.save(tmp+'/isg.npy',isg)
    EL=lamps(P,N,tmp).reshape(NW,NW,3); E1=EL+run(sky_job2,P,N,tmp,40).reshape(NW,NW,3); log('sky and first bounce, 1 m'); RG=(A*(SUNC*(sun*np.clip(TN@SUN,0,1))[...,None]+E1)).astype('f4'); np.savez(tmp+'/hit.npz',RG=RG)
    pE=run(sky_job2,c[pi],n_[pi],tmp,48); rad[pi]=al*(ES+el+pE); np.savez(tmp+'/all1.npz',V=V,F=F,rad=rad); E2=EL+run(sky_job2,P,N,tmp,96).reshape(NW,NW,3); log('second bounce, 1 m; mean',E2.mean((0,1)).round(3)); E2=blur(E2,.8)
    enc=lambda x: np.sqrt(np.clip(x/IMAX,0,1)); save=lambda a,n,q: cv2.imwrite(out+'/'+n,(np.clip(a,0,1)[...,::-1]*255+.5).astype(np.uint8),[1,q,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,cv2.IMWRITE_JPEG_OPTIMIZE,1]); save(enc(E2),'gl_light.jpg',90); save(np.stack([.5+.5*TN[...,0]*1.4,.5+.5*TN[...,2]*1.4,sun],-1),'gl_geo.jpg',91)
    # ---- tiles along the lap
    nt=NW//TM; tc=np.stack(np.meshgrid(NX0+(np.arange(nt)+.5)*TM,NZ0+(np.arange(nt)+.5)*TM),-1).reshape(-1,2); sub=np.stack(np.meshgrid(np.arange(-15,16,5.),np.arange(-15,16,5.)),-1).reshape(-1,2); D_=np.stack([np.abs(frenet(tc+o)[1])-col(hw,frenet(tc+o)[0]) for o in sub]).min(0); PR_=pit.region().buffer(1.); T_=np.flatnonzero((D_<16.)|np.array([PR_.intersects(box(x-TM/2,z-TM/2,x+TM/2,z+TM/2)) for x,z in tc])); per=2016//(TPX+2*PAD); S_=TPX+2*PAD; rows_=int(np.ceil(len(T_)/per)); log('tiles',len(T_),'map',per*S_,'x',rows_*S_)
    u=(np.arange(S_)-PAD+.5)*FINE; PP=[]
    for t in T_: X,Z_=np.meshgrid(NX0+(t%nt)*TM+u,NZ0+(t//nt)*TM+u); PP.append(np.stack([X.ravel(),Z_.ravel()],1))
    p2=np.concatenate(PP); y=np.concatenate([ground(*p2[i:i+400000].T) for i in range(0,len(p2),400000)]); P3=np.c_[p2[:,0],y,p2[:,1]]; N3=np.stack([bil(TN[...,k].astype('f4'),p2[:,0]-NX0-.5,p2[:,1]-NZ0-.5) for k in range(3)],1); N3/=np.linalg.norm(N3,axis=1)[:,None]
    s,l,d=frenet(p2); LF=np.where((np.abs(l)-col(hw,s)<.6)&(d<20),.012,.09)
    sf=run2(P3,N3,tmp,LF); log('sun, 25 cm'); ef=(run(sky_job2,P3,N3,tmp,56)+lamps(P3,N3,tmp))@LUM; log('sky, 25 cm')
    s,l,d=frenet(p2); e=np.abs(l)-col(hw,s); sd=np.sign(l); kw=np.where(l>0,edge_lat(s,1),edge_lat(s,-1))-col(hw,s); r=e-kw; rl_=col(rl,s); gap=col(hw,s)-sd*rl_; n1=bil(noise(1024,9,51,3),(p2[:,0]*4)%1023,(p2[:,1]*4)%1023); n2=bil(noise(1024,60,52,2),(p2[:,0]*4)%1023,(p2[:,1]*4)%1023)
    use=np.clip(1.25-(gap-1.55)/2.2,0,1); wear=np.clip((1.15*np.exp(-np.clip(r,0,99)/(.28+.75*use))*(.30+.85*use)+.16*n1+.14*n2*use)*np.exp(-np.clip(r-2.5,0,99)/1.5),0,1); wear=np.where(r<0,0,wear)*np.where((l>0)&(s>964)&(s<1056),.3,1)*np.interp(np.where(l>0,col(ED[1][1],s),col(ED[-1][1],s)),(.2,.45),(1,.3))          # grass runs right up to the painted strips, and to the kerb before Clark's (June and August 2026)
    F_=np.zeros((rows_*S_,per*S_,3),'f4'); ef=np.sqrt(np.clip(ef/(IMAX*(LUM@SKYC)/(LUM@SKYC)),0,1)); tab=[]
    for k,t in enumerate(T_):
        a=slice(k*S_*S_,(k+1)*S_*S_); X=np.stack([sf[a],ef[a],wear[a]],-1).reshape(S_,S_,3).astype('f4'); X[...,1]=cv2.bilateralFilter(X[...,1],7,.10,1.8); r0,c0=k//per,k%per; F_[r0*S_:(r0+1)*S_,c0*S_:(c0+1)*S_]=X; tab.append([int(t%nt),int(t//nt),c0,r0])
    save(F_,'gl_fine.jpg',88); json.dump(dict(cells=nt,cell=TM,px=TPX,pad=PAD,w=per*S_,h=rows_*S_,tiles=tab,imax=IMAX),open(out+'/gl.json','w'),separators=(',',':'))
    # ---- things that stand up: every corner, sun and the rest apart
    o=0; res={}
    for k in pr:
        m=M[k]; f=m['F']; nn=np.zeros_like(m['P']); fn=np.cross(m['P'][f[:,1]]-m['P'][f[:,0]],m['P'][f[:,2]]-m['P'][f[:,0]]); [np.add.at(nn,f[:,i],fn) for i in range(3)]; nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9; cc=np.zeros_like(nn); ct=np.zeros(len(nn)); [np.add.at(cc,f[:,i],m['P'][f].mean(1)) for i in range(3)]; [np.add.at(ct,f[:,i],1) for i in range(3)]; cc/=ct[:,None]; q_=cc-m['P']; pp=m['P']+q_/np.maximum(np.linalg.norm(q_,axis=1),.2)[:,None]*.12+nn*.02
        res[k+'_s']=run(sun_job,pp,nn,tmp+'/all0.npz',10,0,0); e_=run(sky_job2,pp,nn,tmp,96)+lamps(pp,nn,tmp); e_[UVA_TUBE(m['uv'])]=IMAX; e_[_incell(m['uv'],'lamp_g')]=.75; e_[UVA_SKY(m['uv'])&(nn[:,1]<-.5)]=IMAX*.62; res[k+'_e']=e_; res[k+'_n']=nn
    np.savez(out+'/gl_props.npz',**res); log('props')
    # ---- crowns: sun and sky low and high
    q=TR; hh=q[:,3]*np.where((q[:,5]>4.5)&(q[:,5]<5.5),2,1); L_=[]
    for f in(.25,.8):
        p=np.c_[q[:,0],q[:,1]+hh*f,q[:,2]]; off=np.maximum(q[:,4]*.40,.12)[:,None]; r_=np.random.default_rng(1); v=0; UPN=np.repeat(np.array([[0,1.,0]]),len(p),0); far=np.maximum(np.abs(q[:,0]-45),np.abs(q[:,2]-150))>600
        for g in range(6): j_=r_.normal(0,.35,(len(p),3))*np.c_[q[:,4],hh*.25,q[:,4]]; v=v+run(sun_job,p+j_+SUN*off*1.1,UPN,tmp+'/all0.npz',2,0,0)/6
        e_=run(sky_job2,p+UPN*off*.3,UPN,tmp,48)@LUM/(LUM@SKYC); L_+=[np.where(far,1,v),np.where(far,.5+.4*f,e_)]
    np.savez(out+'/gl_trees.npz',xz=q[:,[0,2]],L=np.stack(L_,1)); log('trees',np.stack(L_,1).mean(0).round(3))
def sky_job2(a):
    """as sky_job, but the ground answers with the raster value at the point that was hit"""
    P,N,tmp,spp,seed=a; R,rad=caster(tmp+'/all1.npz'); key=tmp+str(os.path.getmtime(tmp+'/hit.npz'))
    if key not in _R: _R[key]=(np.load(tmp+'/hit.npz')['RG'],np.load(tmp+'/isg.npy'))
    RG,isg=_R[key]; n=len(P); A,B=frame(N); ph=np.random.default_rng(seed).random(n)*2*np.pi; c,s=np.cos(ph)[:,None],np.sin(ph)[:,None]; A,B=A*c+B*s,B*c-A*s; O=(P+N*.02).astype('f4'); o=np.zeros((n,3),'f4')
    for d in fib(spp):
        dr=A*d[0]+B*d[1]+N*d[2]; h=R.run(O,dr.astype('f4'),output=1); k=h['primID']; m=k<0; hit=np.flatnonzero(~m); k=k[hit]; v=rad[k]; g=isg[k]; q=hit[g]; H_=O[q]+dr[q]*(h['tfar'][q]/R.scale)[:,None]; v[g]=RG[np.clip((H_[:,2]-NZ0).astype(int),0,NW-1),np.clip((H_[:,0]-NX0).astype(int),0,NW-1)]; o[hit]+=v; q=skyl(dr[m]); lo=dr[m][:,1]<0; q[lo]=[.13,.17,.08]; o[m]+=q
    return o/spp
if __name__=='__main__': main(*ARG)
