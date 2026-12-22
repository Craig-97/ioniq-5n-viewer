import numpy as np, pickle, sys
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import cKDTree
import cushion as cs, curves as cu, traces, ba2
from concurrent.futures import ProcessPoolExecutor
F=traces.F; F.update(cB=('B56',500,730,.633333),c13=('S13',400,930,.586667),c56=('U56',0,0,1.266667),c55=('U55',0,0,1.266667))
RAW=[('cc','cB',1,'d',[(265,577),(390,556),(500,546),(600,544),(700,554),(800,587),(870,617),(940,630),(1030,627),(1130,615)]),
('cc','cB',-1,'d',[(175,125),(230,85),(300,55),(380,45),(450,47),(520,70),(600,110),(680,155),(750,190),(830,230),(870,262),(905,290)]),
('cc','c13',1,'d',[(298,98),(230,135),(180,190),(145,250),(122,310),(112,380),(108,460),(105,565)]),
('cc','c13',-1,'d',[(1140,90),(1190,110),(1240,160),(1275,215),(1295,280),(1302,350),(1303,450),(1302,565)]),
('cc','c56',1,'d',[(715,718),(650,735),(590,765),(540,800),(510,840),(485,890),(460,950),(440,998)]),
('cc','c55',1,'d',[(685,715),(620,705),(560,710),(500,735),(440,790),(390,840),(340,890)]),
('cd','cB',1,'d',[(205,648),(300,635),(400,625),(500,612),(600,603),(680,605),(750,622),(820,652),(900,685),(970,695),(1040,690),(1090,670),(1120,640)]),
('cd','cB',-1,'n',[(795,205),(830,225),(870,250)]),
('cd','c13',1,'d',[(95,200),(60,270),(42,350),(32,430),(27,565)]),
('cd','c13',-1,'d',[(1310,170),(1345,230),(1368,290),(1375,350),(1378,420)]),
('cd','c55',-1,'n',[(955,920),(880,935),(820,965),(780,998)]),
('ci','cB',-1,'d',[(205,122),(270,148),(340,175),(430,205),(520,235),(600,265),(680,290),(780,287),(850,287),(905,290)]),
('ci','c13',1,'d',[(300,98),(301,180),(298,260),(295,350),(291,450),(288,565)]),
('ci','c13',-1,'d',[(1133,90),(1133,180),(1135,300),(1137,450),(1138,565)]),
('ci','c56',1,'d',[(700,720),(660,780),(620,840),(580,900),(540,960),(512,998)]),
('ci','c55',1,'d',[(685,717),(640,750),(580,790),(510,840),(440,890),(400,930)]),
('cs','cB',-1,'d',[(280,150),(320,180),(370,220),(420,245),(500,275),(580,305),(650,335),(710,355)]),
('cs','cB',1,'d',[(390,553),(430,520),(480,500),(540,500),(600,510),(680,525),(760,545),(825,560)]),
('cs','c13',1,'d',[(301,180),(350,195),(400,235),(440,295),(460,360),(466,430),(467,565)]),
('cs','c13',-1,'d',[(1133,180),(1090,200),(1040,240),(1000,290),(980,340),(968,420),(962,565)]),
('cs','c56',1,'d',[(682,765),(690,800),(693,840),(680,880),(650,940),(620,998)]),
('cs','c56',-1,'d',[(1040,962),(990,970),(950,985),(920,998)]),
('cs','c55',1,'d',[(645,752),(625,790),(595,830),(550,870),(490,910),(410,940)]),
('cs','c55',-1,'d',[(890,885),(820,895),(770,915),(720,945),(690,975),(670,998)]),
('ct','cB',0,'d',[(680,290),(695,320),(715,360),(740,405),(770,455),(800,505),(825,560),(850,597)]),
('cl','cB',-1,'d',[(710,355),(800,348),(880,345),(950,350),(975,360)]),
('cl','cB',1,'d',[(825,560),(900,540),(980,527),(1050,523),(1090,523)]),
('cu','cB',1,'d',[(170,718),(240,732),(330,728),(430,712),(530,697),(620,693),(700,702),(780,728),(850,755),(915,765)]),
('cb','cB',1,'n',[(168,770),(250,800),(350,818),(450,822),(550,812),(700,800),(800,785),(920,765),(1010,745),(1060,720),(1100,690),(1130,650)]),
('cp','cB',1,'n',[(265,575),(230,592),(205,635),(175,690),(165,740),(163,770)]),
('ff','cB',-1,'n',[(205,122),(150,130),(100,150),(75,180)]),
('ft','c13',0,'n',[(300,98),(325,75),(400,62),(550,52),(750,47),(900,50),(1050,60),(1115,65),(1133,90)]),
]
SP=dict(cc=(10,'o'),cd=(10,'o'),ci=(9,'o'),cs=(8,'o'),ct=(5,'c'),cl=(4,'o'),cu=(7,'o'),cb=(8,'o'),cp=(5,'o'),ff=(4,'o'),ft=(7,'c'))
# init in cushion-ish car axes: (x, forward distance from backrest junction, height rel. junction)
IN=dict(cc=[(165,500,55),(215,440,75),(240,350,85),(245,250,70),(240,120,40),(215,0,20)],cd=[(200,500,25),(250,440,45),(280,350,55),(285,250,40),(280,120,0),(250,0,-10)],
 ci=[(150,505,45),(160,400,45),(160,300,30),(160,150,5),(165,0,0)],cs=[(150,440,50),(120,400,45),(100,330,35),(98,250,20),(95,150,5)],ct=[(0,170,0),(90,165,3),(160,150,8)],cl=[(95,150,5),(95,70,0),(95,-10,0)],
 cu=[(205,440,30),(255,390,50),(283,290,62),(285,180,30),(272,80,0)],cb=[(205,440,0),(255,385,-5),(281,280,-10),(285,180,-15),(280,60,10),(262,0,25)],cp=[(185,438,82),(200,446,55),(206,440,0)],ff=[(183,423,84),(172,452,68),(163,468,40),(160,472,10)],ft=[(0,440,105),(100,438,105),(175,424,90)])
USEU=len(sys.argv)>1
def main():
    with ProcessPoolExecutor(4) as ex: T=list(ex.map(traces.snap,[r for r in RAW if USEU or r[1] not in ('c55','c56')]))
    C2,CAM2,P=pickle.load(open('../refs/curves.pkl','rb')); base=cs.solve()
    if True:
        import cv2; f0=1100; D={**cs.S13,**cs.S13ex}; X=np.array([[cs.M[k][0],0,cs.M[k][1]] for k in D],float); uv=np.array(list(D.values()),float); K=np.array([[f0,0,950],[0,f0,633.5],[0,0,1]],float); ok,rv,t=cv2.solvePnP(X,uv,K,None,flags=cv2.SOLVEPNP_IPPE); rv,t=cv2.solvePnPRefineLM(X,uv,K,None,rv,t); base['S13']=np.r_[f0,rv.ravel(),t.ravel(),0,0,0]
    # pose params
    x=ba2.unpack(np.load('../refs/ba2.npy')); pB=x[5][('B56','L')]; phi=pB[2]; J0=np.array([0,C2['ch'][-1][1]-20,C2['ch'][-1][2]]) # junction
    Rp=Rot.from_euler('x',phi) # seat frame -> level seat axes (Y rearward, Z up)
    def lev2seat(p): # (x,fwd,up) level -> seat frame
        p=np.array(p,float); return Rp.inv().apply(np.stack([p[:,0],-p[:,1],p[:,2]],1))+J0
    C={k:cu.reparam(lev2seat(IN[k]),SP[k][0]) for k in IN}
    C0={k:v.copy() for k,v in C.items()}
    TH={v:np.r_[base[v][:7],0,0] for v in ('S13','U55','U56')}; pose=dict(S13=np.array([pB[0]*1000,pB[1]*1000-40,phi]),U=np.array([pB[0]*1000,pB[1]*1000-40,phi]))
    xs=dict(S13=x[2],U55=-x[2],U56=-x[2]); pk=dict(S13='S13',U55='U',U56='U')
    def cam(v,th,ps):
        R0=ba2.seatR(ps[2],0,0); Rc=Rot.from_rotvec(th[1:4]); return np.r_[th[0],(Rc*R0).as_rotvec(),Rc.apply([xs[v],ps[0],ps[1]])+th[4:7],0,th[7],th[8]]
    # initial y,z of each photo by scan on traces
    names=list(SP); off={};o=0
    for k in names: off[k]=o; o+=3*SP[k][0]
    vs=['S13','U55','U56']; ov={v:o+9*i for i,v in enumerate(vs)}; op={'S13':o+27,'U':o+30}; N=o+33
    ST=np.array([20,.01,.01,.01,10,10,10.,10,10]); SPp=np.array([10,10,.02]); TH0={v:t.copy() for v,t in TH.items()}; D=300
    Bd={k:cu.basis(SP[k][0],np.linspace(0,1,D)) for k in names}; cs.Hh['B56']=1267
    disp=dict(S13=({**cs.S13,**cs.S13ex},cs.S13cl,0),U55=(cs.U55,cs.U55c,678),U56=(cs.U56,cs.U56c,678))
    IT=120
    for it in range(IT):
        A=np.zeros((N,N)); g=np.zeros(N); st={}
        for v,c,s,p in T:
            X=Bd[c]@C[c]
            Xs=np.concatenate([X,X*cu.MIR]) if s==0 else (X if s>0 else X*cu.MIR); sg=np.r_[np.ones(D),-np.ones(D)] if s==0 else np.full(D,float(s)); ix=np.r_[np.arange(D),np.arange(D)] if s==0 else np.arange(D)
            K=CAM2['B56'] if v=='B56' else cam(v,TH[v],pose[pk[v]]); u,JX=cu.project(K,Xs,cs.Hh[v],True); d,k=cKDTree(u).query(p)
            tan=np.gradient(u[:D],axis=0) if s!=0 else np.concatenate([np.gradient(u[:D],axis=0),np.gradient(u[D:],axis=0)]); tn=tan[k]; tn/=np.linalg.norm(tn,axis=1)[:,None]+1e-12; n=np.stack([-tn[:,1],tn[:,0]],1); e=u[k]-p; end=(ix[k]==0)|(ix[k]==D-1)
            sig=max(1.5,60*.93**it); 
            for comp,nn,wt,sel in (('n',n,1.,np.ones(len(k),bool)),('t',tn,.15,end)):
                if not sel.any(): continue
                kk=k[sel]; n_=nn[sel]; r=(e[sel]*n_).sum(1); w=wt/(1+(r/sig/2)**2)**2
                Hh_=(JX[kk]*n_[:,:,None]).sum(1)*np.stack([sg[kk],np.ones(len(kk)),np.ones(len(kk))],1); J=(Bd[c][ix[kk]][:,:,None]*Hh_[:,None,:]).reshape(len(kk),-1); idx=off[c]+np.arange(3*SP[c][0])
                if v!='B56':
                    u0=cu.project(K,Xs[kk],cs.Hh[v]); Jv=np.zeros((len(kk),12))
                    for j in range(9): t=TH[v].copy(); t[j]+=ST[j]*1e-3; Jv[:,j]=((cu.project(cam(v,t,pose[pk[v]]),Xs[kk],cs.Hh[v])-u0)*n_).sum(1)/1e-3
                    for j in range(3): t=pose[pk[v]].copy(); t[j]+=SPp[j]*1e-3; Jv[:,9+j]=((cu.project(cam(v,TH[v],t),Xs[kk],cs.Hh[v])-u0)*n_).sum(1)/1e-3
                    J=np.concatenate([J,Jv],1); idx=np.r_[idx,ov[v]+np.arange(9),op[pk[v]]+np.arange(3)]
                A[np.ix_(idx,idx)]+=J.T@(J*w[:,None]); g[idx]+=J.T@(w*r)
                if comp=='n': st.setdefault((c,v),[]).append(np.abs(r))
        for v in vs:
            Dp,Dc,sh=disp[v]; X=np.array([[cs.M[k][0],0,cs.M[k][1]] for k in Dp]+[[cs.Mc[k][0]+sh,0,cs.Mc[k][1]] for k in Dc]); uv=np.array(list(Dp.values())+list(Dc.values())); full=lambda t:cu.project(np.r_[t[:7],0,t[7:]],X,cs.Hh[v]); u0=full(TH[v]); r=(u0-uv).ravel(); J=np.zeros((len(r),9))
            for j in range(9): t=TH[v].copy(); t[j]+=ST[j]*1e-3; J[:,j]=(full(t)-u0).ravel()/1e-3
            w=(20 if v=='S13' else 6)/(1+(r/max(3,40*.93**it))**2)**2; idx=ov[v]+np.arange(9); A[np.ix_(idx,idx)]+=J.T@(J*w[:,None]); g[idx]+=J.T@(w*r); st[('disp',v)]=[np.abs(r)]
            i=ov[v]; pf=(20/(150 if v=='S13' else 60))**2*3; A[i,i]+=pf; g[i]+=pf*(TH[v][0]-TH0[v][0])/20; pp=(10/(70 if v=='S13' else 3))**2*3; A[i+7,i+7]+=pp; g[i+7]+=pp*TH[v][7]/10; A[i+8,i+8]+=pp; g[i+8]+=pp*TH[v][8]/10
        for kp in ('S13','U'):
            i=op[kp]+2; A[i,i]+=30; g[i]+=30*(pose[kp][2]-phi)/.02
            for j in (0,1): A[op[kp]+j,op[kp]+j]+=1e-3
        lam=.012
        for c in names:
            n=SP[c][0]; D2=np.diff(np.eye(n),2,axis=0); D3=np.diff(np.eye(n),3,axis=0) if n>3 else D2
            for ax in range(3):
                idx=off[c]+3*np.arange(n)+ax
                for M_,l in ((D2,lam),(D3,2.5*lam)): A[np.ix_(idx,idx)]+=M_.T@M_*l; g[idx]+=l*M_.T@(M_@C[c][:,ax])
            if SP[c][1]=='c':
                big=1e3; a=off[c]; A[a,a]+=big; g[a]+=big*C[c][0,0]
                for ax in (1,2):
                    p1=a+3+ax; p0=a+ax; r=C[c][1,ax]-C[c][0,ax]; A[p1,p1]+=big; A[p0,p0]+=big; A[p1,p0]-=big; A[p0,p1]-=big; g[p1]+=big*r; g[p0]-=big*r
        for c,wx,wy in (('cu',.2,.003),('cb',.2,.003),('cp',.03,.03),('ff',.01,.01),('ft',.003,.003)):
            for ax,w in ((0,wx),(1,wy),(2,wy)):
                i=off[c]+3*np.arange(SP[c][0])+ax; A[i,i]+=w; g[i]+=w*(C[c][:,ax]-C0[c][:,ax])
        # soft joins: cs start on ci; ct/cl/cs meeting; damping
        def join(c1,i1,c2,t2,w=.5):
            B=cu.basis(SP[c2][0],np.array([t2]))[0]; 
            for ax in range(3):
                idx=np.r_[off[c1]+3*(i1%SP[c1][0])+ax,off[c2]+3*np.arange(SP[c2][0])+ax]; J=np.r_[1,-B]; r=C[c1][i1,ax]-B@C[c2][:,ax]; A[np.ix_(idx,idx)]+=np.outer(J,J)*w; g[idx]+=J*r*w
        join('cl',0,'cs',1.); join('cp',0,'cc',0.); join('ff',0,'ci',0.); join('ft',-1,'ci',0.,.1); 
        A[np.arange(N),np.arange(N)]+=np.r_[np.full(o,1e-5),np.full(33,1e-6)]+(3e-2 if it<40 else 0)
        dx=-np.linalg.solve(A,g); sc=min(1,50/np.abs(dx[:o]).max(),2/np.abs(dx[o:]).max())
        for c in names: C[c]=C[c]+sc*dx[off[c]:off[c]+3*SP[c][0]].reshape(-1,3)
        for v in vs: TH[v]=TH[v]+sc*dx[ov[v]:ov[v]+9]*ST
        for kp in ('S13','U'): pose[kp]=pose[kp]+sc*dx[op[kp]:op[kp]+3]*SPp
    for c in names+['disp']: print(c,' '.join(f"{v}:{np.median(np.concatenate(r)):.2f}/{np.percentile(np.concatenate(r),90):.1f}" for (cc,v),r in st.items() if cc==c))
    for v in vs: R=Rot.from_rotvec(TH[v][1:4]).as_matrix(); print(v,'f %.0f'%TH[v][0],'eye',np.round(-R.T@TH[v][4:7]),'pp',np.round(TH[v][7:]))
    print({k:np.round(p,3) for k,p in pose.items()},'B56',np.round(pB,3))
    inv=lambda X:(lambda q:np.stack([q[:,0],-q[:,1],q[:,2]],1))(Rp.apply(X-J0))
    for c in names: print(c,' '.join('(%.0f,%.0f,%.0f)'%tuple(a) for a in inv(cu.basis(SP[c][0],np.linspace(0,1,9))@C[c])))
    CM={v:cam(v,TH[v],pose[pk[v]]) for v in vs}; CM['B56']=CAM2['B56']; pickle.dump((C,CM,T,phi,J0),open('../refs/cushion.pkl','wb'))
    import grid; from PIL import Image,ImageDraw
    for v,(x0,y0,x1,y1) in dict(B56=(500,730,1450,1267),S13=(380,930,1300,1267),U56=(400,850,1500,1268),U55=(200,850,1300,1268)).items():
        grid.crop(v,x0,y0,x1,y1,'/tmp/_.jpg',grid=False); im=Image.open('/tmp/_.jpg'); z=1500/(x1-x0); d=ImageDraw.Draw(im)
        for c in names:
            X=Bd[c]@C[c]
            for m in (1,-1): u=(cu.project(CM[v],X*[m,1,1],cs.Hh[v])-[x0,y0])*z; d.line([tuple(a) for a in u],fill=(255,60,60) if m>0 else (60,220,255),width=2)
        im.save(f'../refs/g/cf_{v}.jpg',quality=87)
if __name__=='__main__': main()
