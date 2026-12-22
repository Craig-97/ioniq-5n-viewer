import sys,time; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; import raceline as RL
D=np.load(KH+'track.npz'); h=D['h']; hb=D['hb']; hc=D['hc']; s=np.arange(n)*ds
def limits(rise,extra):
    o=[]
    for sd in(1,-1):
        w=ED[sd][0]; ap=ED[sd][1]; e=np.arange(0,2.6,.05); lat=(hw[:,None]+e)*sd; S_=np.repeat(s[:,None],len(e),1); up=RL.surface(S_,lat)-(h[:,None]+hb[:,None]*lat+hc[:,None]*lat**2); ok=np.maximum.accumulate(up,1)<rise; mx=np.where(ok.all(1),e[-1],e[np.argmin(ok,1)]) # how far the middle of the tyre may go before it climbs too high
        q=np.minimum(w-.05+np.minimum(ap,extra),mx+.13); q=np.where(w>.3,np.maximum(q,-.1),-.10); q=np.minimum(q,G1(q,2,mode='wrap')+.1); o.append(hw-RL.HALF+q)
    return o
def ground(o,I):
    y=np.clip(o,-hw[I],hw[I]); H_=h[I]+hb[I]*y+hc[I]*y*y; dd=ds*(I[1]-I[0]); g=(np.roll(H_,-1,1)-np.roll(H_,1,1))/2/dd; vv=G1(np.gradient(g,axis=1)/dd,1.5,axis=1,mode='wrap'); return g,hb[I]+2*hc[I]*y,vv
a=dict(x.split('=') for x in sys.argv[1:]); out=a.pop('out'); st=a.pop('start',None); a={k_:float(v) for k_,v in a.items()}; lL,lR=limits(a.pop('rise',.095),a.pop('extra',.5)); rounds=int(a.pop('rounds',90)); jerk=a.pop('jerk',20.); wide=a.pop('wide',0); RL.PS=(a.pop('p0',60),a.pop('p1',200)); car=dict(RL.CAR,**a); t0=time.time(); start=None
if st: start=np.load(st)['o']
if wide:   # start from a line that enters every corner from the far outside
    A=start.copy()
    for s0,s1,sd in((150,262,1),(320,352,1),(425,490,1),(690,722,-1),(970,1048,1),(1560,1650,1)): w=np.clip(np.minimum(s-s0,s1-s)/18,0,1); w=w*w*(3-2*w); A=A*(1-w)+w*np.where(sd>0,lL,-lR)
    start=G1(A,5,mode='wrap')
o,v,T=RL.best(C,lL,lR,ground,car,rounds=rounds,jerk=jerk,start=start); np.savez(out,o=o,v=v,T=T); print(car,'T',round(T,2),'took',round(time.time()-t0)); mph=v*2.237
i=[j for j in range(n) if v[j]==v[np.arange(j-25,j+26)%n].min()]; print('slow mph',[(j,round(mph[j]),round(float(o[j]),1),round(float(hw[j]),1)) for j in i]); i=[j for j in range(n) if v[j]==v[np.arange(j-40,j+41)%n].max()]; print('fast mph',[(j,round(mph[j])) for j in i])
R=C+NL*o[:,None]; dR=np.hypot(*(np.roll(R,-1,0)-R).T); tt=np.r_[0,np.cumsum(dR/v)]; F=lambda x:np.interp(x,np.arange(n+1)*ds,tt); print('lap',round(tt[-1],2),'10.7-1457:',round(F(1457)-F(10.7),1),'after 22 s at',round(np.interp(F(10.7)+22,tt,np.arange(n+1)*ds)))
print('over the line:',' '.join(f"{'LR'[sd<0]}{a}-{b}:{max(float((o[j]*sd+.95-hw[j]).max()),-9):.2f}/{ED[sd][0][j].max():.1f}" for sd in(1,-1) for a,b in kerb_runs(sd) for j in[np.arange(int(a/ds),int(b/ds))]))
g=ground(o[None],np.arange(n)); k_,d_=RL.geometry(C,o[None],NL); b=RL.boost(G1(k_[0],2,mode='wrap'),d_[0],g[0][0],g[1][0],g[2][0],v,car); q=np.flatnonzero((b>0)&(np.roll(b,1)<=0)); print('boost pressed at',[(int(j),round(mph[j])) for j in q],'ends at',[int(j) for j in np.flatnonzero((b<0)&(np.roll(b,1)>0))],'ready again',[int(j) for j in np.flatnonzero((b==0)&(np.roll(b,1)<0))])
kb=np.arange(286,316); print('T1 kerb mph: first touch',round(mph[kb[(-o[kb]+.95>hw[kb])][0]]),'slowest',round(mph[kb].min(),1),'| radius',[(j,round(float(1/G1(k_[0],2,mode='wrap')[j]))) for j in(280,290,300,310)])
kmh=v*3.6; print('RESULT lap',round(tt[-1],2),'split',round(F(1457)-F(10.7),1),'top',round(mph[:220].max(),1),'T1',round(mph[kb[(-o[kb]+.95>hw[kb])][0]],1),round(mph[kb].min(),1),'22s at',round(np.interp(F(10.7)+22,tt,np.arange(n+1)*ds)),'corners',[round(mph[a:b_].min()) for a,b_ in((380,400),(500,530),(620,640),(740,780),(1050,1100),(1650,1700))])
