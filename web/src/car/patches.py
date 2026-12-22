import json,pickle,sys,numpy as np; unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); from skin import *; from loops import rnd
def side(h=16):
    s=Patch('side',lambda P:np.stack([P[:,1],P[:,2]-.35*P[:,0]],1),h); a=s.add
    a('bon3',rev=True); a('flR'); a([X['flJ'],X['dfB']]); a('cla')
    hb=np.array(json.load(open('hand.json'))['S43']['br2']); o,d=ba.rays(D['C']['S43'],hb); zz=np.array([404,369,325,270,215,160.]); xx=np.array([978,974,969,965,961,957.]); br2=o+d*((xx-o[0])/d[:,0])[:,None]; br2[0]=X['brG']; br2=np.vstack([br2,br2[-1]+(br2[-1]-br2[-2])*1.75]); br2[-1]=[948,br2[-1][1]+0,62]; s.br2=br2
    a([X['flE'],br2[-1]],name='flBot'); a([br2[-1],X['arB']],name='flBot'); a('ar2',rev=True); a('ar1',rev=True); a('qr3',rev=True); a('qr2',rev=True); a('qr1',rev=True)
    a([X['tgT'],X['tgSu']],h=30,tol=2); 
    T=curve('tgu',4); i=np.linalg.norm(T-X['tgSu'],axis=1).argmin(); a(T[:i].tolist()+[X['tgSu']],rev=True); a('fin',rev=True); a('spo2',rev=True); a('spo1',rev=True); a('dit2',rev=True); a('pil',rev=True)
    # window
    a([X['dfT'],X['pjA']]); a('dl1'); a('dl2'); a('belt',rev=True); s.holes=[np.array([770,1500,900.])]
    a('sU',crease=(.02,.05)); a('sL',crease=(.02,.05)); a('zc',crease=(.3,.05,.05)); a('cr1',crease=.05); a('cr2',crease=.05); a('cr3',crease=.05); a('rf1',crease=.02); a('rf2',crease=.02); a('br',crease=.05); a(br2,crease=.05,w=.3,name='br2')
    for n in ('dfg','dmg1','dmgs','dmg2','dmg3','drg1','drgs','drg2','drg3','pilj'): a(n,crease=1.)
    J=json.load(open('loops.json'))
    for n,r,hh in (('h1',(9,9,9,9),7),('h2',(9,7,9,9),7),('cd',(14,18,16,40,6),9)):
        L=rnd(J[n],r); L=np.vstack([L,L[:1]]); s.ids['@'+n]=a(L,w=.2,crease=1.,h=hh,tol=1.5,name='@'+n)
    v=np.array(J['vent']); rf=curve('rf2',3); e0=rf[np.linalg.norm(rf-v[0],axis=1).argmin()]; e1=rf[np.linalg.norm(rf-v[6],axis=1).argmin()]; L=rnd(np.vstack([v[1:6]]),(12,60,60,30,25))
    from scipy.interpolate import make_splprep
    s.ids['@vent']=a(np.vstack([e0,L[1:-1],e1]),w=.2,crease=1.,h=9,tol=6,name='@vent')
    s.mesh(); s.sil=[outline('G5:qt',1,out=(-1,-.4)),outline('G5:-qt',-1,out=(1,-.4)),outline('S02:pil',1,out=(1,-.6)),outline('S02:-pil',-1,out=(-1,-.6)),outline('G5:fl',1,out=(-1,-.3)),outline('G5:-fl',-1,out=(1,-.3)),outline('S01:qt',1,out=(.2,-1),trim=(4,None)),outline('S43:cant',1,out=(-.5,-1))]
    return s
def flare(h=16):
    s=Patch('flare',lambda P:np.stack([P[:,1],P[:,2]-.35*P[:,0]],1),h); a=s.add
    a('bon2'); a('flR'); a('claF'); a('af',rev=True); a([X['afA'],X['bfA']]); a([X['bfA'],X['fbT']]); a('flF',rev=True); a('bf',crease=.05); s.mesh()
    s.sil=[outline('S02:wing',1,out=(1,-.3),trim=(4,-1)),outline('S02:-wing',-1,out=(-1,-.3),trim=(4,-1))]; return s
def fang(h=16):
    s=Patch('fang',lambda P:np.stack([.8*P[:,0]+.6*P[:,1],P[:,2]],1),h); a=s.add
    a('lat'); a('bon1'); a('flF'); a('fa2'); a([X['faB2'],X['faB1']]); a('fa1',rev=True); return s.mesh()
def chamfer(s,a):
    """the narrow facet along the bonnet's shoulder: two measured edges that meet at the front lip"""
    B=pickle.load(open('bcr2.pkl','rb')); U,L=B['U'],B['L']; P=np.array(s.P); near=lambda q:P[np.linalg.norm(P-q,axis=1).argmin()]
    f=near(U[0]+[-3,0,0]); u=resamp3(np.vstack([f,U[(U[:,1]>f[1]+9)&(U[:,1]<420)],[near([802.3,431.7,688.7])]]),11); a(u,w=4000.,crease=.02,name='bcU')
    i=np.linalg.norm(u-L[8],axis=1).argmin(); e=near([820,386,660.]); a(resamp3(np.vstack([u[i],L[(L[:,1]>u[i][1]+14)&(L[:,1]<e[1]-9)],e]),11),w=4000.,crease=.02,name='bcL')
def resamp3(P,h):
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,l[-1],max(2,int(round(l[-1]/h))+1)); return np.stack([np.interp(t,l,P[:,i]) for i in range(3)],1)
def bonnet(h=16):
    s=Patch('bonnet',lambda P:np.stack([P[:,0]-.5*P[:,2],P[:,1]+.2*P[:,2]],1),h); s.sym=True; a=s.add
    a('bnF',rev=True); a('bon1'); a('bon2'); a('bon3'); a('bnR'); chamfer(s,a); c0,c1=X['bnRc'].copy(),X['bnFc'].copy(); c0[0]=c1[0]=0
    y=np.linspace(0,1,30); mid=c0[None]*(1-y)[:,None]+c1[None]*y[:,None]; mid[:,2]+=60*np.sin(np.pi*y)**.8; ids=a(mid,w=0.,tol=3)
    EM=np.array([[-778,421],[-745,453],[-710,479],[-676,505.5]])   # centre line measured on the emblem in four photos
    for i in ids:
        s.P[i][0]=0
        if -770<s.P[i][1]<-672: s.P[i][2]=np.interp(s.P[i][1],EM[:,0],EM[:,1]); s.w[i]=400.
    s.mesh(); s.sil=[outline('S34:bon',1,out=(-.4,-1),trim=(1,None),w=2),outline('S01:bon',-1,out=(-.4,-1),trim=(1,None)),outline('S02:wing',1,out=(1,-.3),trim=(None,7)),outline('S02:-wing',-1,out=(-1,-.3),trim=(None,7))]; return s
def roof(h=16):
    """roof and spoiler top in one"""
    import pickle as pk; R=pk.load(open('rear1.pkl','rb')); s=Patch('roof',lambda P:np.stack([P[:,0]*.94-P[:,2]*.35,P[:,1]],1),h); s.sym=True; a=s.add
    a('rfE',rev=True); a('dit1'); a([X['spRi'],X['spRt']]); a('spo1'); a('spo2'); T=R['TE']; TE=lambda x:np.array([x,np.interp(x,T[:,0],T[:,1]),np.interp(x,T[:,0],T[:,2])])
    WG=pk.load(open('wedge.pkl','rb')); spE=WG[-1].copy(); N1=np.array([100,3364,1118.]); tl=np.array([74,3343,1105.]); xs=np.linspace(496,120,12); bl=np.array([TE(x)-[0,np.interp(x,[100,514],[21,46]),-5] for x in xs]); bl[:,0]=xs
    a(np.vstack([X['spJ'],WG[1:]]),name='wedge',w=400.); a(np.vstack([spE,bl,N1]),name='TEb',w=100.); a([N1,tl]); c0=np.array([0,3343,1105.]); a([tl,c0]); s.TE=T
    c1=X['rfc'].copy(); c1[0]=0; y=np.linspace(0,1,60); yy=c0[1]+(c1[1]-c0[1])*y; mid=np.stack([0*y,yy,np.interp(yy,[1037,1150,1377,1739,2120,2492,2770,3343],[1121,1152,1199,1232,1240,1222,1191,1105])],1); mid[-1]=c1; ids=a(mid,w=0.,tol=3)
    for i in ids: s.P[i][0]=0
    zc=lambda x,y:np.interp(y,[2770,3343],[1192,1118])-((x/560)**2)*np.interp(y,[2700,3240],[30,18])
    a([[540,2765,1164],[545,3000,1135],[533,3150,1115.]],crease=.4,name='ridge'); a([N1,[52,3118,zc(52,3118)]],crease=.03,w=.3,name='sp1'); a([tl,[52,3118,zc(52,3118)]],crease=.03,w=.3,name='sp2')
    j=np.vstack([[[0,2776,1191]],R['joint'][2:-2],[[540,2765,1164]]]); a(j,crease=1.,w=.3,name='@joint')
    B=R['blade']; f=R['lipf']; L=np.vstack([B[::3],[[527,2893,1150],[540,2868,1152]],[[532,2838,1156]],f[::-3],[[30,2905,1176],[33,2960,1172]]]); L=rnd(L[:, :],8,2); a(np.vstack([L,L[:1]]),crease=1.,w=.2,h=10,name='@slot',tol=2)
    s.mesh(); s.sil=[outline('S34:roof',1,out=(0,-1),trim=(None,-4),w=2),outline('S34:roof2',1,out=(0,-1),w=2),outline('S55b:roof',-1,out=(0,-1),w=2),outline('S55b:roof2',-1,out=(0,-1),w=2),outline('S02:roof',1,out=(0,-1),w=1),outline('S01:roof',-1,out=(0,-1),trim=(4,-1)),outline('S34:spo',1,out=(0,-1),w=2),outline('S55b:spo',-1,out=(0,-1),w=2)]; return s
if __name__=='__main__':
    X['rfc'][0]=0; out={}; W=dict(body=(.004,.05,.5),roof=(.004,.05,.15),jw=(15.,),hw=(2.,),tan=(1.,0.))
    for a in sys.argv[1:]: k,v=a.split('='); W[k]=v if k=='out' else tuple(float(q) for q in v.split(','))
    B=weld('body',[side(),flare(),fang(),bonnet()]); 
    for n,c in (('bon3',1),('bon2',.02),('flR',.02),('flF',.02),('bon1',.02)): setcrease(B,n,c)
    # panel corners: hold the joints of the lines where they were measured
    HW=dict(flR=25,bon3=8,bon2=8,dfg=4,fa1=30,fa2=30,bf=30,af=30,br=30,cla=8,claF=8,ar1=10,ar2=10,flF=10,spo2=10,fin=10,drg1=12,drg3=8,drgs=8,qr3=8)   # free edges and corners: held in depth too
    hwk=W.pop('hw',(1.,))[0]
    for n,k in HW.items():
        if n in B.ids:
            for i in B.ids[n]: B.w[i]=max(B.w[i],k*hwk)
    JW=W.pop('jw',(120.,))[0]; J_={}
    for n in list(B.ids):
        if n in CV and len(CV[n][1])>1:
            for k,i in ((CV[n][1][0],B.ids[n][0]),(CV[n][1][-1],B.ids[n][-1])):
                for i_ in (B.ids[n][0],B.ids[n][-1]):
                    if k in X and np.linalg.norm(np.array(B.P[i_])-X[k])<2: J_[i_]=k
    for i in J_: B.w[i]=max(B.w[i],JW)
    B.J=J_
    for p in (B,roof()):
        if p.name=='roof':
            for n in ('spo1','spo2'):
                jj=np.array(B.ids[n]); q0=np.array([B.P[j] for j in jj])
                for i in p.ids[n]: p.P[i]=B.V[jj[np.linalg.norm(q0-p.P[i],axis=1).argmin()]].copy(); p.w[i]=5e4
                p.ids[n+'_']=p.ids.pop(n)
        p.wt=W.get('tan',(0,0))[p.name=='roof']; wc,wd,ws=W[p.name]; p.solve(it=1,wc=.3,wd=0,ws=0); p.solve(it=8,wc=wc,wd=wd,ws=ws); check(p)
        out[p.name]=dict(sg=getattr(p,'sg',None),V=p.V,F=p.F,crease=p.crease,nb=p.nb,ids=p.ids,part=getattr(p,'part',None))
    V=B.V; r=sorted(((np.linalg.norm(V[i]-X[k]),k) for i,k in B.J.items()),reverse=True); print('corners off mm: med %.1f'%np.median([a for a,_ in r]),' '.join('%s %.0f'%(k,a) for a,k in r[:10]))
    K=B.hinges(); fnm=lambda f:unit(np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]])); N=fnm(B.F); he={}
    for f_,t in enumerate(B.F):
        for a_,b_ in ((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): he.setdefault((min(a_,b_),max(a_,b_)),[]).append(f_)
    q=np.array([np.degrees(np.arccos(np.clip(N[v[0]]@N[v[1]],-1,1))) for k,v in he.items() if len(v)==2 and B.crease.get(k,1.)>=.99]); print('bend per edge deg: med %.2f p95 %.2f p99 %.2f max %.1f'%(np.median(q),*np.percentile(q,[95,99]),q.max()))
    pickle.dump(out,open(W.get('out','skin.pkl') if isinstance(W.get('out','skin.pkl'),str) else 'skin.pkl','wb'))
