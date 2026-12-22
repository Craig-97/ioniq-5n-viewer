import sys,time; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from layout import *; import raceline as RL
D=np.load(KH+'track.npz'); h=D['h']; hb=D['hb']; hc=D['hc']
def limits():
    o=[]
    for sd in(1,-1): w=ED[sd][0]; o.append(hw-RL.HALF+np.where(w>.3,w-.05,-.10))
    return o
def ground(o,I):
    y=np.clip(o,-hw[I],hw[I]); H_=h[I]+hb[I]*y+hc[I]*y*y; dd=ds*(I[1]-I[0]); g=(np.roll(H_,-1,1)-np.roll(H_,1,1))/2/dd; vv=G1(np.gradient(g,axis=1)/dd,1.5,axis=1,mode='wrap'); return g,hb[I]+2*hc[I]*y,vv
if __name__=='__main__':
    RL.STAGES=None; lL,lR=limits(); t0=time.time(); res={}
    a=sys.argv[1:]; car=dict(RL.CAR); [car.update({x.split('=')[0]:float(x.split('=')[1])}) for x in a if x[:3]!='out']; out=[x[4:] for x in a if x[:4]=='out=']
    st=np.clip(D['rl'],-lR,lL); o,v,T=RL.best(C,lL,lR,ground,car,rounds=int(car.pop('rounds',90)),jerk=car.pop('jerk',60.)); s=np.arange(n); print(car,'time used',round(time.time()-t0,1)); i=[j for j in range(n) if v[j]==v[np.arange(j-25,j+26)%n].min()]; print('slow',[(j,round(v[j]*3.6),round(float(o[j]),1),round(float(hw[j]),1)) for j in i]); i=[j for j in range(n) if v[j]==v[np.arange(j-40,j+41)%n].max()]; print('fast',[(j,round(v[j]*3.6)) for j in i])
    tt=np.r_[0,np.cumsum(ds/v)]; print('10.7 to 1457:',round(np.interp(1457,s,tt[:-1])-np.interp(10.7,s,tt[:-1]),1),'middle-line length used')
    if out: np.savez(out[0],o=o,v=v,T=T)
    # where the tyres go: right and left outside edge against the road edge, at the kerbs
    for sd in(1,-1):
        for a,b in kerb_runs(sd): j=np.arange(int(a/ds),int(b/ds)); e=o[j]*sd+RL.HALF-hw[j]; q=j[e.argmax()]; print({1:'left ',-1:'right'}[sd],a,b,'tyre over the white line by at most',round(float(e.max()),2),'m at',q,'kerb',round(float(ED[sd][0][q]),2),'on the kerb for',int((e>.1).sum()),'m')
