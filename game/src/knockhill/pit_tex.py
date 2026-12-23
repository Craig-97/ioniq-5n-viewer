"""The pit lane's part of the road picture: tone of the asphalt with its repairs, rubber and oil, places that have gone old.  Two columns of 512 x 2048 (pit.XC, XS)."""
from ground import *
import pit
from pit import *
def bil2(A,x,y): return cv2.remap(A,np.mod(x,A.shape[1]-1).astype('f4'),np.mod(y,A.shape[0]-1).astype('f4'),cv2.INTER_LINEAR)
def columns():
    r=np.random.default_rng(17); j=np.arange(2048); u=np.concatenate([np.repeat((XC+c*XS+(j-8+.5)/2032*XS)[:,None],512,1) for c in(0,1)],1); l=np.tile(LAT0+((np.arange(512)-6+.5)/500*LATW)[None],(2048,2)); P=P2(u.ravel(),l.ravel()); q=(P-GA); a=(q@GE).reshape(u.shape); v=(q@GO).reshape(u.shape); ins=(v>.0)&(a>0)&(a<GL)
    x,z=P[:,0].reshape(u.shape),P[:,1].reshape(u.shape); n1=noise(1024,40,61,3); n2=noise(1024,9,62,3); N1=bil2(n1,x*6+900,z*6+900); N2=bil2(n2,x*7+900,z*7+900); nl=noise(2048,60,63,3); streak=bil2(nl,l*46+500,u*1.6)          # streaks along the lane
    tone=.5+.028*N1+.018*N2+.018*streak; rub=np.zeros(u.shape); old=np.zeros(u.shape); m=lambda a0,a1,b0,b1:(u>a0)&(u<a1)&(l>b0)&(l<b1)
    pave=lambda c0,w,d:d*np.exp(-((l-c0-.04*np.sin(u*.21))/w)**2); tone+=pave(10.2,.05,-.10)*((u>1975)&(u<L+80))+pave(13.75,.05,-.11)*((u>1968)&(u<L+100))+pave(17.3,.05,-.10)*((u>1970)&(u<L+90))          # joints between the passes of the paver
    def patch(u0,u1,l0,l1,t):
        """a repair: other tone, tarred edge, a little out of square"""
        global_=np.minimum(np.minimum(u-u0+.05*np.sin(l*1.3),u1-u+.06*np.sin(l)),np.minimum(l-l0+.04*np.sin(u*.9),l1-l)); k=global_>0; tone[k]=.5+t+.015*N2[k]+.01*streak[k]; e=np.abs(global_)<.10; tone[e]-=.085; old[k]*=.2
    age=np.clip(.35+.30*N1+.30*((l>12.5)&(u>1975)&(u<L+95))+.22*(ins),0,1); old=sm(.55,1.05,age)*.75
    for t in((1893,1899.5,8.0,10.4,-.05),(1934,1941,8.6,11.0,.05),(1957,1972,9.2,11.4,-.06),(1986,1990.5,8.4,11.6,.05),(2003.4,2006,12.6,15.2,-.07),(2017,2026.5,9.1,11.5,-.05),(L+5,L+13,13.4,17.6,-.06),(L+26,L+27.2,8.4,21.,-.08),(L+41,L+52,8.5,10.8,.05),(L+63,L+69,12.5,16.,-.06),(L+108,L+118,8.1,10.6,-.05),(L+143,L+144.1,6.9,10.6,-.08),(1984.5,1987.,16.0,19.,-.06),(2027,2033,15.8,18.4,.05)): patch(*t)
    for _ in range(70):                                                         # sealed cracks
        u0=r.uniform(1800,L+230); ln=r.uniform(3,16); l0=r.uniform(6,20); w=l0+.3*np.sin((u-u0)*r.uniform(.2,.8)+r.uniform(0,6)); tone-=.09*((u>u0)&(u<u0+ln))*np.exp(-((l-w)/.05)**2)
    for _ in range(26):
        l0=r.uniform(7,14); ln=r.uniform(1.5,5); u0=r.uniform(1840,L+190); w=u0+.25*np.sin((l-l0)*r.uniform(.6,2)+r.uniform(0,6)); tone-=.09*((l>l0)&(l<l0+ln))*np.exp(-((u-w)/.09)**2)
    # rubber: the two wheel tracks of the lane, wheelspin where cars leave their garage, turning marks into and out of the bays
    uu,la,_,_,_=lane(); lc=np.interp(u,uu,la)
    for sg in(-.8,.8): rub+=.26*np.exp(-((l-lc-sg)/.34)**2)*(.75+.5*streak)
    for _ in range(46):
        i=r.integers(NBAY); a0,b0=bay(i); c=a0+r.uniform(.25,.75)*(b0-a0); fu=float(frenet(G2(np.array([c]),np.array([0.])))[0][0]); out_=r.random()<.55; R=r.uniform(5.5,8.5); s0=r.uniform(.12,.34); wd=r.uniform(.055,.085)
        for sg in(-.8,.8):                                                      # quarter circles from the door into the direction of the lane, or in from it
            cx=fu+(R if out_ else -R); cl=18.4+r.uniform(-.6,.2); d=np.hypot(u-cx,l-cl)-(R+sg*.98); rub+=s0*np.exp(-(d/wd)**2)*(l<cl)*((u<cx) if out_ else (u>cx))*np.clip((l-(cl-R-1.5))/2,0,1)*(.7+.4*streak)
    for _ in range(12): u0=r.uniform(1980,L+60); ln=r.uniform(5,18); o=r.normal(0,.7); f=np.clip(1-(u-u0)/ln,0,1)*(u>u0); rub+=sum(.40*f*np.exp(-((l-lc-o-sg)/.10)**2) for sg in(-.8,.8))
    # oil and fluid: small dark spots with soft rings, most where cars stand
    for _ in range(420):
        if r.random()<.72: i=r.integers(NBAY); a0,b0=bay(i); c=G2(np.array([a0+r.uniform(.12,.88)*(b0-a0)]),np.array([r.choice([r.uniform(-3.2,-.5),r.uniform(.8,7.6)])])); f_=frame(c); u0,l0=float(f_[0][0]),float(f_[1][0])
        else: u0=r.uniform(1975,L+90); l0=r.uniform(12.3,19)
        c=0 if u0<XC+XS else 1; j0=int((u0-XC-c*XS)/XS*2032+8); i0=int((l0-LAT0)/LATW*500+6)+c*512; h=22; a_,b_=slice(max(0,j0-h),j0+h),slice(max(c*512,i0-h),min(c*512+512,i0+h)); rr=np.hypot(u[a_,b_]-u0,l[a_,b_]-l0)*(1+.22*N2[a_,b_]); w=r.uniform(.05,.28); rub[a_,b_]+=r.uniform(.25,.75)*np.exp(-(rr/w)**4); tone[a_,b_]-=.02*np.exp(-(rr/(w*1.8))**2)
    tone=np.where(ins,.5+.03*N1+.02*N2,tone); old=np.where(ins,old*.5,old); rub*=np.where(ins&(a>bay(PLAYER)[0])&(a<bay(PLAYER)[1]),.55,1); return np.stack([np.clip(tone,0,1),np.clip(rub,0,.95),np.clip(old,0,.9)],-1)
if __name__=='__main__': cv2.imwrite(KH+'out/pit_tex.png',(columns()[...,::-1]*255).astype('u1'))
