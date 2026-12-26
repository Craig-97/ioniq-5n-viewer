"""Positions of trees, tufts and masts; the caster raster (0.5 m) that sun shadows are traced through. Writes KH/trees.npz and KH/caster.npz"""
from ground import *
from survey import LID
Z=np.load(KH+'height.npz'); GH=Z['H']; 
def gh(x,z): return bil(GH,np.asarray(x)-NX0-.5,np.asarray(z)-NZ0-.5)
def bil(A,px,py): s=np.shape(px); px=np.asarray(px,np.float32).reshape(1,-1); py=np.asarray(py,np.float32).reshape(1,-1); o=[cv2.remap(A,px[:,i:i+30000],py[:,i:i+30000],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for i in range(0,px.shape[1],30000)]; return np.reshape(np.concatenate(o,1),s)
def yy(x,z):
    """ground height anywhere: near raster inside the square, the wider survey and then the terrain tiles outside, blended over the last 40 m"""
    x=np.asarray(x,float); z=np.asarray(z,float); e=512-np.maximum(np.abs(x-45),np.abs(z-150)); w=sm(2,45,e); r=np.hypot(x-45,z-150); f=terrain(x,z)-Y0-r**2/(2*7.4e6); return np.where(e>1,gh(x,z)*w+f*(1-w),f)
def front_y(P,side):
    """height of the foot of a wall along its polyline, on the track side"""
    P=np.asarray(P,float); t=np.gradient(P,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1)*side; q=P+nn*.4; s,l,d=frenet(q); w=col(hw,s); return np.where(np.abs(l)<w,road_y(s,l),ground_y(q[:,0],q[:,1]))
CELLS=['spruceA','spruceB','pine','birch','round','bush','rush','mast']
def canopy():
    """Every crown the laser saw higher than 2 m: x, z, height, crown width.  Buildings, fences, wires, vehicles and boards are taken out first"""
    D_,(X0,Y1,r)=np.load(LID+'dsm_5.npz')['H'],np.load(LID+'dsm_5.npz')['org']; H_=np.load(LID+'dtm_5.npz')['H']; S=np.clip(D_-H_,0,40).astype(np.float32); k_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)); O=cv2.morphologyEx(S,cv2.MORPH_OPEN,k_); O=cv2.GaussianBlur(O,(0,0),1.3)
    pk=cv2.dilate(O,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); wide=cv2.dilate(O,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))); j,i=np.where((O>=pk-1e-6)&(O>1.7)&((O<7)|(O>=wide-1e-6))); h=S[np.clip(j,1,S.shape[0]-2),np.clip(i,1,S.shape[1]-2)]; h=np.maximum(h,O[j,i]*1.05); R_=EDT(O>np.maximum(1.,.0))*r; x,z=from_osgb(X0+(i+.5)*r,Y1-(j+.5)*r); return np.stack([x,z,h,R_[j,i]*2],1)
def trees():
    q=np.random.default_rng(21); out=[]; U=[]
    allw=unary_union([w for w in WOOD]); 
    def inwood(P): return shapely.contains_xy(allw,P[:,0],P[:,1])
    lines=unary_union([g for c in LINES for g in LINES[c]]+[b['g'] for b in BLD]+[PIT,LINK,RX,KART]+[g for _,g,_ in SEG]).buffer(2.2); shapely.prepare(lines); hardU=unary_union(GRITP+PADD+[PITL]); shapely.prepare(hardU)
    def grid(r0,r1,g):
        a=np.arange(-r1,r1,g); X,Zz=np.meshgrid(a,a); P=np.stack([X.ravel()+45,Zz.ravel()+150],1)+q.uniform(-.46*g,.46*g,(X.size,2)); r=np.hypot(P[:,0]-45,P[:,1]-150); return P[(r>=r0)&(r<r1)]
    def dark(P,sm_=0): c=sat(P[:,0],P[:,1]); nd=(c[:,3]-c[:,0])/(c[:,3]+c[:,0]+1e-4); return (c[:,1]<.052)&(nd>.45),c
    cn=canopy(); ms=[local_geom(r_['geometry']).centroid for r_ in rows('infrastructure_far') if r_['class'] in('communication_tower','generator','power_tower')]; cn=cn[~np.any([np.hypot(cn[:,0]-m_.x,cn[:,1]-m_.y)<(60 if m_.x<-900 else 12) for m_ in ms if abs(m_.x)<1300],0)&(cn[:,2]<26)]; inn=lambda P:(lambda E,N:(E>305430)&(E<307570)&(N>693130)&(N<694870))(*to_osgb(P[:,0],P[:,1])); cn=cn[inn(cn)]; bu=unary_union([b['g'].buffer(2.5) for b in BLD if near(b['g'],1500)]); shapely.prepare(bu); s,l,d=frenet(cn[:,:2]); cn=cn[~shapely.contains_xy(bu,cn[:,0],cn[:,1])&(np.abs(l)-col(hw,s)>12)]; hz_=np.maximum(np.abs(cn[:,0]-45),np.abs(cn[:,1]-150))<505
    Z_=np.load(KH+'near.npz'); on_=bil(Z_['hard'].astype(np.float32),cn[:,0]-NX0-.5,cn[:,1]-NZ0-.5)>-.6; cn=cn[~(hz_&on_&(cn[:,2]<5.5))]; nn_=cKDTree(cn[:,:2]); nb=np.array([len(v) for v in nn_.query_ball_point(cn[:,:2],11.)]); r=np.hypot(cn[:,0]-45,cn[:,1]-150); deep=nb>=17; u=q.random(len(cn)); keep=~(deep&(u<np.where(r<450,.25,np.where(r<700,.5,.66))))&~((r>620)&(cn[:,2]<3.2)&(u<.6)); cn,nb,deep,r=cn[keep],nb[keep],deep[keep],r[keep]; c=sat(cn[:,0],cn[:,1]); print('crowns in the survey',len(keep),'kept',len(cn))
    for (x,z,h,w0),cc,dp,m,rr in zip(cn,c,deep,nb,r):
        h=float(h)*1.04
        if h<3.0: t=q.choice([5,3,4],p=[.7,.15,.15]); w=np.clip(w0*1.5,h*.9,h*2.2)
        elif (cc[3]<.22 or m>=20) and q.random()<.85: t=q.choice([0,1,1,0,2],p=[.36,.30,.2,.08,.06]); w=np.clip(w0*1.25,h*.75,h*1.1)
        else: t=q.choice([3,4]); w=np.clip(w0*1.5,h*.7,h*1.25)
        if dp: w*=1.45 if rr<700 else 1.7
        out.append((x,z,h,w,t,q.uniform(.75,1.2)))
    for r0,r1,g in((620,1000,9.5),(1000,1700,18.),(1700,3400,29.)):                                         # beyond the cut-out: woods where the satellite picture is dark
        P=grid(r0,r1,g); P=P[~inn(P)]; dk,c=dark(P); iw=inwood(P); s,l,d=frenet(P); clear=np.abs(l)-col(hw,s)
        ok=dk&(iw|(clear>45))&(clear>17)&~shapely.contains_xy(lines,P[:,0],P[:,1])&~shapely.contains_xy(hardU,P[:,0],P[:,1])
        P=P[ok]; c=c[ok]
        if len(P)>50:                                                              # deep inside a wood only the crowns show: thin it out, widen what is left
            tk=cKDTree(P); nb=np.array([len(v) for v in tk.query_ball_point(P,g*2.6)]); deep=nb>np.pi*2.6**2*.80; ks=q.random(len(P))<np.where(deep,.40 if r0<1000 else .55,1.); P,c,deep=P[ks],c[ks],deep[ks]
        else: deep=np.zeros(len(P),bool)
        print('ring',r0,len(P)); con=(c[:,3]<.22)|(q.random(len(P))<.25)                   # conifers are darker in the near infrared
        # inside a dense wood only the outer rows and a thinned interior are needed
        for (x,z),k,cc,dp in zip(P,con,c,deep):
            if k: t=q.choice([0,1,1,0,2],p=[.36,.30,.2,.08,.06]); h=q.uniform(9.5,15.5)*(1 if t<2 else .85); w=h*(1.0 if t<2 else 1.)
            else: t=q.choice([3,4,5]); h=q.uniform(6,11) if t<5 else q.uniform(2.2,4); w=h*(1 if t<5 else 2.)
            if dp: w*=1.45
            if r0>=620: h*=1.05; w*=1.25 if r0<1000 else 1.45 if r0<1700 else 1.75
            out.append((x,z,h,w,t,q.uniform(.75,1.2)))
    n0=len(out); print('woods',n0)
    # hedges and road-side trees along the A823 and tracks
    for cl,g,_ in SEG:
        if cl in('unclassified','secondary','tertiary','primary') and near(g,900):
            for d_ in np.arange(0,g.length,9): 
                if q.random()<.33:
                    p=g.interpolate(d_); u=g.interpolate(min(d_+1,g.length)); v=np.array([u.x-p.x,u.y-p.y]); v/=np.hypot(*v)+1e-6; sd=q.choice([-1,1])
                    if inn(np.array([[p.x,p.y]]))[0]: continue
                    sd=sd; t=q.choice([5,5,3,4]); h=q.uniform(1.6,2.6) if t==5 else q.uniform(4,8); out.append((p.x-v[1]*sd*6,p.y+v[0]*sd*6,h,h*(2 if t==5 else 1),t,q.uniform(.8,1.15)))
    # the row of firs behind the stand at the hairpin: in the survey one unbroken strip up to 9 m high, in the stills a dark hedge over its roof; and the lone tree behind the boards before the hairpin, 2026 stills only
    P_x=lambda x:-402<x<-368
    fx,fz=np.meshgrid(np.arange(-430,-300,1.),np.arange(-230,-56,1.)); fh=height(fx,fz,'dsm')-height(fx,fz); have=np.array([[o_[0],o_[1]] for o_ in out]); rf=np.random.default_rng(5)
    for j in np.argsort(-fh.ravel()):
        hh=float(fh.ravel()[j])
        if hh<3.6: break
        if hh>16: continue
        if P_x(fx.ravel()[j]): hh*=1.32                                                                   # grown since the survey of 2020: they stand over the stand's roof in the dashcam still
        P_=np.array([fx.ravel()[j],fz.ravel()[j]])
        if np.hypot(*(have-P_).T).min()<2.2 or any(b['g'].distance(Point(*P_))<2 for b in BLD if near(b['g'],560)): continue
        have=np.vstack([have,P_]); out.append([P_[0],P_[1],hh*1.05,hh*rf.uniform(.55,.75),float(rf.choice([1.,1.,2.])),rf.uniform(.8,1.05)])
    # gorse on the bank behind the infield wall before the hairpin: low canopy in the survey, a closed thicket in the stills
    fx,fz=np.meshgrid(np.arange(-235,-60,1.5),np.arange(20,190,1.5)); fh=height(fx,fz,'dsm')-height(fx,fz); s_,l_,d_=frenet(np.c_[fx.ravel(),fz.ravel()]); ok_=(s_>1300)&(s_<1520)&(l_<-17.5)&(l_>-60); print('gorse canopy share',np.mean(fh.ravel()[ok_]>.7).round(3))
    for j in np.argsort(-fh.ravel()):
        hh=float(fh.ravel()[j])
        if hh<.75: break
        if hh>6 or not ok_[j]: continue
        P_=np.array([fx.ravel()[j],fz.ravel()[j]])+rf.uniform(-.6,.6,2)
        if np.hypot(*(have-P_).T).min()<1.9: continue
        have=np.vstack([have,P_]); out.append([P_[0],P_[1],max(1.1,hh*.75),max(2.4,hh*1.6),5.,rf.uniform(.8,1.1)])
    out.append([-364.5,28.6,5.4,4.6,4.,.95])
    # along the drive: no trunk closer to the tarmac than the fence, nothing between the road and the boards at its mouth (their spots: roam_props.entrance)
    import roads; T=np.array(out); R_=roads.DRIVE; i_=cKDTree(R_.C).query(T[:,:2])[1]; o_=((T[:,:2]-R_.C[i_])*R_.N[i_]).sum(1); a_=np.hypot(*(T[:,:2]-R_.C[i_]).T); u_=R_.u[i_]; w_=R_.hw[i_]+2.9; m_=(u_>2)&(u_<256)&(a_<np.abs(o_)+.8)&(np.abs(o_)<w_); T[m_,:2]+=R_.N[i_[m_]]*(np.sign(o_[m_])*(w_[m_]-np.abs(o_[m_])))[:,None]
    qa=np.random.default_rng(31); m_=(u_>2)&(u_<256)&(np.abs(o_)<14)&(a_<np.abs(o_)+.8)&(T[:,2]>5.2)&(qa.random(len(T))<np.where(o_>0,.82,.45)); T[m_,4]=qa.choice([0,1,2],int(m_.sum()),p=[.5,.35,.15]); T[m_,3]=T[m_,2]*qa.uniform(.58,.74,int(m_.sum()))      # pictures of the avenue: spruce and pine, most of all on the left
    T=T[~shapely.contains_xy(unary_union(roads.CLEAR),T[:,0],T[:,1])]; print('moved back from the drive',int(m_.sum())); out=T; T=np.array(out); s,l,d=frenet(T[:,:2]); keep=(np.abs(l)-col(hw,s)>12)&~((np.abs(l)<60)&shapely.contains_xy(hardU,T[:,0],T[:,1])); T=T[keep]
    k_=(T[:,0]<-225)&(T[:,1]>150)&(T[:,1]<395)&(T[:,2]>4.)&(T[:,4]<5)&(qa.random(len(T))<.88); T[k_,4]=qa.choice([0,1,2],int(k_.sum()),p=[.62,.22,.16]); T[k_,3]=T[k_,2]*qa.uniform(.42,.58,int(k_.sum()))      # the wood on the rally hillside: tall dark spruce in every picture
    # tufts of rushes and long grass on rough ground
    P=q.uniform([-420,-60],[500,470],(110000,2)); s,l,d=frenet(P); cl=np.abs(l)-col(hw,s); B=sides_tab(); bl=np.where(l>0,np.interp(s,S,B[1]),np.interp(s,S,B[-1])); ok=(cl>np.minimum(bl+1.2,60))&(cl<70)&~shapely.contains_xy(hardU,P[:,0],P[:,1])&~shapely.contains_xy(lines,P[:,0],P[:,1]); n1=noise(NW,30,8,2); f=bil(n1,P[:,0]-NX0,P[:,1]-NZ0); ok&=f>.10+.012*cl; P=P[ok]; pr=np.clip(1.3-cl[ok]/70,0,1); P=P[q.random(len(P))<pr][:9000]; R=np.array([(x,z,h,h*q.uniform(1.6,2.6),6,q.uniform(.7,1.2)) for (x,z),h in zip(P,q.uniform(.30,.75,len(P)))])
    # long grass the mower cannot reach, along the foot of every barrier
    fr=[]
    for b in barriers()[0]:
        if b['kind']=='pitwall': continue
        g=LineString(b['P']); sd=b['side']
        for d_ in np.arange(0,g.length,.62):
            if q.random()<.25: continue
            p=g.interpolate(d_); u=g.interpolate(min(d_+.5,g.length)); v=np.array([u.x-p.x,u.y-p.y]); v/=np.hypot(*v)+1e-6; o=q.uniform(.10,.38); h=q.uniform(.18,.46)*(1.25 if b['kind']=='armco' else 1); x,z=p.x-v[1]*sd*o,p.y+v[0]*sd*o; fr.append((x,z,h,h*q.uniform(2.0,3.2),6,q.uniform(.75,1.15)))
    fr=np.array(fr); fr=fr[~shapely.contains_xy(unary_union(GRITP+[PITL]).buffer(-.6),fr[:,0],fr[:,1])]; R=np.vstack([R,fr]); print('fringe',len(fr))
    # rushes in the ditch that crosses the rally stage, thickest beside the splash, and rough grass along the stage
    qr=np.random.default_rng(41); rx=qr.uniform(-277,-190,900); rz=251.2+qr.normal(0,1.5,900)+.6*np.sin(rx*.2); nr=np.abs(rx+221)<16; k_=nr|(qr.random(900)<.55); hh=np.where(nr,qr.uniform(.8,1.7,900),qr.uniform(.5,1.1,900)); R=np.vstack([R,np.c_[rx,rz,hh,hh*qr.uniform(.9,1.4,900),np.full(900,6.),qr.uniform(.75,1.1,900)][k_]])
    V_=roads.RALLY; i_=qr.integers(0,len(V_.C),2600); o_=(V_.hw[i_]+.9+qr.exponential(1.6,2600))*qr.choice([-1,1],2600); g_=V_.C[i_]+V_.N[i_]*o_[:,None]+qr.normal(0,.4,(2600,2)); hh=qr.uniform(.22,.6,2600); R=np.vstack([R,np.c_[g_,hh,hh*qr.uniform(1.7,2.8,2600),np.full(2600,6.),qr.uniform(.8,1.2,2600)]])
    M=np.array([(*np.array(local_geom(r['geometry']).centroid.coords[0]),h,h,7,1.) for r,h in zip([r for r in rows('infrastructure_far') if r['class']=='communication_tower' and abs(local_geom(r['geometry']).centroid.x+1050)<80],(32,46,42,28))])
    Z_=np.load(KH+'near.npz'); on=lambda P,m: np.maximum(bil(Z_['hard'].astype(np.float32),P[:,0]-NX0-.5,P[:,1]-NZ0-.5),bil(Z_['grav'].astype(np.float32),P[:,0]-NX0-.5,P[:,1]-NZ0-.5))>m; R=R[~on(R,-.25)]; ins=np.abs(T[:,:2]-[45,150]).max(1)<508; T=T[~(ins&on(T,-.8))]; print('extra',len(T)-n0,'tufts',len(R),'masts',len(M)); A=np.vstack([T,R,M]); y=yy(A[:,0],A[:,1]); i=np.abs(A[:,:2]-[45,150]).max(1)<460; i&=wall_off(A[:,:2])[0]<3.; y[i]=ground_y(A[i,0],A[i,1]); return np.c_[A,y]
def sides_tab(): return {sd:v-hw for sd,v in BTAB.items()}
def height_of(b):
    nm=b['name'] or ''; a=b['area']; 
    if b['h']: return max(2.6,b['h'])
    return {'Race Control':6.4,'Media Centre':4.2,'Medical Centre':3.6,'Kinnairds Restaurant':4.4,'Circuit Office':6.2,'Champions’ Clubhouse':4.4,'Scrutineering':4.6,'Commentary Tower':7.6,'Timekeepers':3.0}.get(nm,{'shelter':3.8,'garages':4.0,'garage':4.2,'industrial':5.2,'hut':2.8}.get(b['cls'],2.5 if a<40 else 3.4 if a<200 else 4.5))
if __name__=='__main__':
    T=trees(); np.savez(KH+'trees.npz',T=T); print('trees',len(T),np.bincount(T[:,4].astype(int)))
    R=2; w=NW*R; X,Zz=np.meshgrid(NX0+(np.arange(w)+.5)/R,NZ0+(np.arange(w)+.5)/R); G=cv2.resize(GH,(w,w),interpolation=cv2.INTER_LINEAR); CH=np.full((w,w),-999.,np.float32); q=lambda c:np.round((np.asarray(c)-[NX0,NZ0])*R*16-8).astype(np.int32).reshape(-1,1,2)
    for b in BLD:
        if near(b['g'],540): m=np.zeros((w,w),np.uint8); cv2.fillPoly(m,[q(b['g'].exterior.coords)],1,cv2.LINE_8,4); p=np.array(b['g'].exterior.coords); CH[m>0]=float(gh(p[:,0],p[:,1]).max())+height_of(b)
    for b in barriers()[0]:
        p=np.array(LineString(b['P']).segmentize(3.).coords); fr=front_y(p,b['side'])
        for i in range(len(p)-1): m=np.zeros((w,w),np.uint8) if i==0 else m*0; cv2.polylines(m,[q(p[i:i+2])],False,1,1 if b['kind']=='pitwall' else 2,cv2.LINE_8,4); y0_,y1_=max(0,int((p[i:i+2,1].min()-NZ0)*R)-4),int((p[i:i+2,1].max()-NZ0)*R)+4; x0_,x1_=max(0,int((p[i:i+2,0].min()-NX0)*R)-4),int((p[i:i+2,0].max()-NX0)*R)+4; u=CH[y0_:y1_,x0_:x1_]; u[m[y0_:y1_,x0_:x1_]>0]=np.maximum(u[m[y0_:y1_,x0_:x1_]>0],(fr[i]+fr[i+1])/2+b['h'])
    TH=np.full((w,w),-999.,np.float32)
    for x,z,h,wd,t,_,y in T:
        i,j=(x-NX0)*R,(z-NZ0)*R
        if t>6 or not(-10<i<w+10 and -10<j<w+10): continue
        asp={0:.52,1:.70,2:.62,3:.70,4:1.,5:.9,6:.8}[int(t)]; rad=wd*asp*.5*R*.85; a0,a1=int(max(0,i-rad)),int(min(w,i+rad+2)); b0,b1=int(max(0,j-rad)),int(min(w,j+rad+2))
        if a1<=a0 or b1<=b0: continue
        yy_,xx_=np.mgrid[b0:b1,a0:a1]; d=np.hypot(xx_-i,yy_-j)/max(rad,.6); top=y+h*(1-d) if t<2 else y+h*np.sqrt(np.clip(1-d*d*.8,0,1)); TH[b0:b1,a0:a1]=np.where(d<1,np.maximum(TH[b0:b1,a0:a1],top),TH[b0:b1,a0:a1])
    np.savez_compressed(KH+'caster.npz',CH=CH.astype(np.float32),TH=TH.astype(np.float32))
