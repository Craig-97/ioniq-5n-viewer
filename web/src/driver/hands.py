"""The left race glove: the gripping hand of figure.py with a leather skin, sewn on the outside, and a gauntlet over the sleeve. The right one is its mirror image. Out: k/part_gloves.npz, k/tile_glove.npz"""
from figure import *; from bake import *; from look import vn; from suit import child,at,box,g1,stitch,many,NAVY,DARK,BLUE,RED
CUFF=.060; PX=int(os.environ.get('GLOVEPX',832))
def base(g):
    B=g.B; h=B.h; w0=h['wrist.L']; d=nz(w0-h['lowerarm01.L']); t=(B.V-w0)@d; arm=B.W[:,[i for i,b in enumerate(B.B) if b.endswith('.L') and (b.startswith(('lowerarm','wrist','finger','metac')))]].sum(1)>.5
    k=arm&(t>-CUFF-.002); q=B.Q[k[B.Q].all(1)]; u,i=np.unique(q,return_inverse=True); Q=i.reshape(-1,4); V=B.V[u]; W=B.W[u]; e=np.sort(np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]),1); ue,c=np.unique(e,axis=0,return_counts=True); bv=np.unique(ue[c==1]); V=V.copy(); V[bv]-=((V[bv]-w0)@d+CUFF)[:,None]*d; return V,Q,W,bv,w0,d
def smooth(V,Q,n,lam=.5,mu=-.53,fix=None):
    from scipy.sparse import coo_matrix; E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]); A=coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(V),)*2).tocsr(); A.data[:]=1; D=np.asarray(A.sum(1)).ravel()[:,None]; V=V.copy(); V0=V.copy()
    for _ in range(n):
        for l in (lam,mu): V=V+l*((A@V)/D-V)
        if fix is not None: V[fix]=V0[fix]
    return V
def build():
    g=Figure(); B=g.B; H=g.H; V,Q,W,bv,w0,d=base(g); print('hand quads',len(Q)); R,P,_=g.at(0.)
    V=smooth(V,Q,3,fix=bv); V1,Q1,W1=subdiv(V,Q,W); X1=B.skin(R,P,V1,W1); X1=smooth(X1,Q1,2); t=(V1-w0)@d; lat=(V1-w0)@H.lat; nn=(V1-w0)@H.n
    # leather thickness; the gauntlet stands off over the sleeve, drawn in at the wrist
    tip=W1[:,[i for i,b in enumerate(B.B) if b.startswith('finger') and b.endswith('.L')]].sum(1); off=np.where(tip>.5,.0014,.0019); off=np.interp(t,[-CUFF,-.045,-.030,-.016,-.004,.012],[.0112,.0104,.0092,.0068,.0042,.0019])*(t<.012)+off*(t>=.012); N1=vn(X1,tris(Q1)); N0=vn(V1,tris(Q1)); wr=.0009*np.sin(t/.0075*2*np.pi)*np.exp(-((t+.002)/.013)**2)
    X=X1+N1*(off+wr)[:,None]; X=smooth(X,Q1,1)
    # panels: palm and back. Each finger has its own back
    own=W1.argmax(1); names=np.array(B.B)[own]; back=np.zeros_like(V1); bk=-H.n; rx=np.zeros_like(V1)
    for b in np.unique(names):
        m=names==b; dd=nz(B.t[b]-B.h[b]) if b.startswith('finger') else H.d; k=bk
        if b.startswith('finger1'): k=nz(np.cross(dd,nz(H.hinge))); k=k if k@(-H.n*.4+H.lat)>0 else -k
        k=nz(k-dd*(k@dd)); back[m]=k; rx[m]=dd
    fb=(N0*back).sum(1); fl=fb[Q1].mean(1)
    lab=(fl>(-.12)).astype(int)
    # even out the border: each face takes the vote of its neighbours a few times
    E=np.concatenate([Q1[:,[i,(i+1)%4]] for i in range(4)]); f=np.tile(np.arange(len(Q1)),4); u,inv=np.unique(np.sort(E,1),axis=0,return_inverse=True); inv=inv.ravel(); o=np.argsort(inv,kind='stable'); n=np.bincount(inv); st=np.r_[0,np.cumsum(n)][:-1]; a=f[o[st]]; b2=f[o[np.minimum(st+1,len(o)-1)]]; two=n==2
    for _ in range(12): s=lab*1.2; np.add.at(s,a[two],lab[b2[two]]); np.add.at(s,b2[two],lab[a[two]]); c=np.full(len(Q1),1.2); np.add.at(c,a[two],1); np.add.at(c,b2[two],1); lab=(s/c>.5).astype(int)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for _ in range(3):                                        # no small patches
        k=two&(lab[a]==lab[b2]); nc,cc=connected_components(coo_matrix((np.ones(k.sum()),(a[k],b2[k])),shape=(len(Q1),)*2),False); sz=np.bincount(cc)
        big=[np.where((np.bincount(cc,lab)/sz>.5)==v)[0] for v in (0,1)]; keep=[x[np.argmax(sz[x])] for x in big]; bad=~np.isin(cc,keep); lab[bad]=1-lab[bad]
    seam=two&(lab[a]!=lab[b2]); uv,isl=unwrap(X,Q1,(u,seam),margin=.012,rot='ANY'); print('islands',isl.max()+1,'faces',len(Q1)); src,Q2,uvv=split(Q1,uv); F=tris(Q2); NL=vn(X,tris(Q1)); S=PX; tid,bc=raster(uvv,F,S,S); m=tid>=0; T=tid[m]; b=bc[m].astype(float); nq=len(Q1); q=T%nq; two_=T>=nq; s=np.where(two_,b[:,1],b[:,1]+b[:,2]); tt=np.where(two_,b[:,1]+b[:,2],b[:,2])
    f2,q2=many(X,Q1,2); n2=vn(f2,tris(q2)); ch=child(q,s,tt,nq,2); Nf=nz(at(n2,q2,*ch)); lin2=lambda A:at(A,Q1,q,s,tt); P0=lin2(V1); A3=np.linalg.norm(np.cross(X[Q1[:,2]]-X[Q1[:,0]],X[Q1[:,3]]-X[Q1[:,1]]),axis=1)/2; d1,d2=uv[:,2]-uv[:,0],uv[:,3]-uv[:,1]; print('mm per texel',np.round(1000/S*np.sqrt(np.median(A3/(np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/2))),2))
    # the seam between the panels: the border of the faces, evened out
    from scipy.spatial import cKDTree; ph=np.zeros(len(X)); ct=np.zeros(len(X)); 
    for i in range(4): np.add.at(ph,Q1[:,i],lab*1.); np.add.at(ct,Q1[:,i],1.)
    ph/=ct; A_=coo_matrix((np.ones(2*len(u)),(np.r_[u[:,0],u[:,1]],np.r_[u[:,1],u[:,0]])),shape=(len(X),)*2).tocsr(); dg=np.asarray(A_.sum(1)).ravel()
    for _ in range(3): ph=.5*ph+.5*(A_@ph)/dg
    qe=np.stack([Q1,np.roll(Q1,-1,1)],-1); fa,fb_=ph[qe[...,0]]-.5,ph[qe[...,1]]-.5; cr=fa*fb_<0; tt_=np.where(cr,fa/(fa-fb_+1e-12),0)[...,None]; pe=X[qe[...,0]]*(1-tt_)+X[qe[...,1]]*tt_; ok=cr.sum(1)==2; pr=pe[ok][cr[ok]].reshape(-1,2,3); pts=np.concatenate([pr[:,0]*(1-k)+pr[:,1]*k for k in np.linspace(0,1,12)]); Xt=lin2(X); phi=lin2(ph[:,None])[:,0]; ds,_=cKDTree(pts).query(Xt); L=(phi>.5).astype(int); tx=(P0-w0)@d; lx=(P0-w0)@H.lat; nx=(P0-w0)@H.n; hh=np.zeros(len(q)); col=np.tile(DARK*1.0,(len(q),1)); rough=np.full(len(q),.62)
    al=(P0*lin2(rx)).sum(1)
    def put(k,c): col[:]=col*(1-k[:,None])+c*k[:,None]
    e=.0006; bkk=(L==1); fing=lin2(tip[:,None])[:,0]
    put(bkk*1.,NAVY*1.0); rough[bkk]=.80
    # palm: suede with printed grip
    r3=np.sqrt(3); a1=al/.0052; a2=lx/.0052; hx=np.minimum(np.hypot((a1+.5)%1-.5,(a2/r3+.25)%.5*0+((a2/r3+.5)%1-.5)*r3),np.hypot((a1)%1-.5,((a2/r3)%1-.5)*r3)); gr=(L==0)*sm(.36,.30,hx)*(tx>.035)*sm(.002,.004,ds); hh+=.0004*gr; put((L==0)*1.,lin(np.array([30,31,34])/255)); put(gr*.8,lin(np.array([14,15,17])/255)); rough=np.where(L==0,.92-.45*gr,rough)
    # seams on the outside: a raised lip with stitches beside it
    seamz=(tx>.004)*1.; hh+=seamz*(.0011*g1(ds,.0011)-.0004*g1(ds-.0024,.0008)); hh+=seamz*stitch(ds,al+lx,.0029,.0030)*.8; put(seamz*sm(.0012,.0006,ds)*.65,BLUE*.55)
    # back of the hand: a ribbed stretch piece over the knuckles, a padded shield, creases at the finger joints
    kn=(P0-B.h['finger3-1.L'])@H.d; wid=np.abs(lx-(B.h['finger3-1.L']-w0)@H.lat*.5); nof=(~np.char.startswith(names[Q1[q,0]].astype(str),'finger1')); k=bkk*nof*sm(e,-e,box(kn,lx,-.014,.004,.011,.034,.006)); put(k,DARK); hh+=k*(.0012*np.abs(np.sin(np.pi*kn/.0046))-.0007)
    sh=box(kn,lx,-.050,.003,.0175,.024,.009); k=bkk*nof*sm(e,-e,sh); hh+=bkk*nof*(.0019*sm(.0016,-.0016,sh)-.0007*g1(sh-.0016,.001)); put(k,DARK*1.2); put(bkk*nof*sm(e*.7,-e*.7,np.abs(sh+.0012)-.0012),BLUE); put(bkk*nof*sm(e*.7,-e*.7,np.abs(sh+.0052)-.0008),RED); hh+=k*stitch(-sh,kn+lx,.0024,.003); rough=np.where(k>.5,.7,rough)
    for j in (2,3):
        for f_ in FI: jp=B.h[f'finger{f_}-{j}.L']; dj=nz(B.t[f'finger{f_}-{j}.L']-jp); r=(P0-jp); a_=r@dj; k=(names[Q1[q,0]]==f'finger{f_}-{j}.L')|(names[Q1[q,0]]==f'finger{f_}-{j-1}.L'); k=k*bkk*np.exp(-(a_/.010)**2); hh+=k*.0009*np.sin(2*np.pi*a_/.0052)
    for f_ in FI:                                              # a thin padded strip on each finger's back
        jp=B.h[f'finger{f_}-1.L']; dj=nz(B.t[f'finger{f_}-1.L']-jp); k=(names[Q1[q,0]]==f'finger{f_}-1.L')*bkk; a_=(P0-jp)@dj; ss=nz(np.cross(dj,-H.n)); c_=(P0-jp)@ss; bx=box(a_,c_,.022,0,.0095,.0048,.003); hh+=k*.0013*sm(.0012,-.0012,bx); put(k*sm(e,-e,bx),DARK)
    # wrist: elastic gathers, a strap, the bound edge of the gauntlet
    ang=np.arctan2(nx,lx)*.034; hh+=.0007*np.sin(2*np.pi*ang/.0060)*np.exp(-((tx+.004)/.008)**2); sp=np.abs(tx+.030)-.0095; k=sm(e,-e,sp); hh+=.0016*sm(.0010,-.0010,sp)-.0006*g1(sp-.0014,.001); put(k,DARK*1.3); hh+=k*stitch(-sp,ang,.0022,.003); ed=tx+CUFF; put(sm(.0065,.0058,ed),BLUE); hh+=.0008*sm(.0068,.0056,ed)-.0007*g1(ed-.0072,.0009); hh+=stitch(ed,ang,.0092,.003); put(((L==0)|(L==1))*0.,DARK)
    hh+=.00022*noise(P0,420.,5)+.00012*noise(P0,900.,6)
    XL,NLs=X[src],NL[src]; ku,FL=thin(XL,NLs,F,uvv,int(os.environ.get('GLOVETRI',5000))); XL,NLs,uvl,srl=XL[ku],NLs[ku],uvv[ku],src[ku]; im,Hh,_=relief2(XL,NLs,FL,uvl,pad(picture(m,Nf),m),pad(picture(m,hh),m),m)
   
    # occlusion between the fingers, rim included
    rim=np.load(K+'/rim.npz'); O=ao(Xt[::4]+Nf[::4]*.0006,Nf[::4],join([(X,tris(Q1)),(rim['V'],rim['F'])]),n=40,far=.05,bias=.0006); O=cKDTree(Xt[::4]).query(Xt,k=4)[1] if 0 else np.interp(np.arange(len(Xt)),np.arange(0,len(Xt),4),O); Oi=np.zeros((S,S)); Oi[m]=O; Oi=gf(pad(Oi,m),1.6); c=np.zeros((S,S,3)); c[m]=col*(1+.10*noise(P0,60.,1)+.06*noise(P0,190.,2))[:,None]*(np.clip(Oi[m],0,1)**.75)[:,None]*cavity(Hh)[m][:,None]; c=pad(c,m); ro=np.zeros((S,S)); ro[m]=rough; ro=pad(ro,m); im[...,2]=gf(ro,.5)
    np.savez(K+'/tile_glove.npz',n=im.astype('f4'),c=c.astype('f4'))
    # inside of the cuff's edge: a second skin that goes back in, so the opening has a thickness
    be=np.unique(u[n==1]); wi=lambda x:x
    w=np.zeros((len(V1),2)); w[:,0]=sm(-.022,.004,t); w[:,1]=1-w[:,0]; VV=np.concatenate([XL,XL*[-1,1,1]]); NN=np.concatenate([NLs,NLs*[-1,1,1]]); n_=len(XL); FF=np.concatenate([FL,FL[:,[0,2,1]]+n_]); W4=np.zeros((2*n_,4)); W4[:n_,:2]=w[srl]; W4[n_:,2:]=w[srl]
    np.savez(K+'/part_gloves.npz',name='gloves',mat='kit',V=VV,N=NN,F=FF,uv=np.concatenate([uvl,uvl]),W=W4,bones=np.array(['wrist.L','lowerarm02.L','wrist.R','lowerarm02.R']),tile='glove'); print('gloves',len(VV),'verts',len(FF),'tris')
    return XL,FL,lab,im,c
if __name__=='__main__':
    from look import *; X,Q1,lab,im,c=build(); z=np.load(K+'/rim.npz'); s=np.load(K+'/suit.npz'); parts=[(X,Q1,np.array([.75,.55,.45])),(z['V'],z['F'],(.12,.12,.13)),(s['P'][4],tris(s['Q']),(.13,.2,.42))]; ce=np.array([.165,.73,.62]); I=[shade(parts,ce+np.array(e),ce,30,(700,700),sun=(.4,1,-.8)) for e in ((-.35,.3,-.35),(.35,.2,-.35),(.1,.15,.5),(.4,-.1,.2))]
    from PIL import Image
    for a in (im,srgb(c)): I.append((np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('u1')).resize((700,700)))))
    save(W+'/pics/glove.jpg',I,3)
