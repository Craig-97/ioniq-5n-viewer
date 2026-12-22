"""Where the suit's panels, seams and coloured parts lie, as functions of a point on the standing pattern. Left and right are alike except the zip flap."""
from pose import *; from bake import sm
class Cut:
    def __init__(s,B):
        h=B.h; s.S,s.E,s.H=h['upperarm01.L'],h['lowerarm01.L'],h['wrist.L']; s.a=nz(s.E-s.S); s.b=nz(s.H-s.E); s.m=nz(s.a*.55+np.array([.85,0,0])); s.p0=s.S+[-.006,0,0]
        s.o=nz(np.array([.70,.66,.05])-s.a*(np.array([.70,.66,.05])@s.a)); c=np.cross(s.a,s.b); s.o2=rodr(c,np.arctan2(np.linalg.norm(c),s.a@s.b))@s.o; s.dn=nz(np.array([0,1.,.30])); s.neck=h['neck01']; s.hip,s.knee,s.ank=h['upperleg01.L'],h['lowerleg01.L'],h['foot.L']; s.LU,s.LL=np.linalg.norm(s.E-s.S),np.linalg.norm(s.H-s.E)
        s.ia=[i for i,b in enumerate(B.B) if b.split('.')[0] in ('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or b.startswith(('finger','metac'))]; s.il=[i for i,b in enumerate(B.B) if b.split('.')[0] in ('upperleg01','upperleg02','lowerleg01','lowerleg02','foot')]
    def fold(s,P): return np.stack([np.abs(P[:,0]),P[:,1],P[:,2]],1),np.where(P[:,0]>=0,1,-1)
    def arm(s,p):
        """along the arm from the shoulder joint (m), sideways from the outer line (m), outward (m)"""
        q=p-s.S; t=q@s.a; r=p-s.E; u=r@s.b; k=sm(-.05,.05,(t-s.LU+u)/2)[:,None]; al=np.where(k[:,0]>=.5,s.LU+u,t); o=nz(s.o*(1-k)+s.o2*k); d=nz(s.a*(1-k)+s.b*k); ax=(s.S+s.a*np.clip(t,-.1,s.LU)[:,None])*(1-k)+(s.E+s.b*np.clip(u,0,1)[:,None])*k; w=p-ax; al=t*(1-k[:,0])+(s.LU+u)*k[:,0]; return al,(w*np.cross(d,o)).sum(1),(w*o).sum(1)
    def hole(s,p): return (p-s.p0)@s.m
    def zs(s,y): return np.interp(y,[.0,.2,.5,.6,.7],[.012,.02,.02,.032,.040])
    def collar(s,P): q=P-s.neck; return q@s.dn
    def waist(s,P): return P[:,1]-.215
    def leg(s,p):
        t=p[:,1]; x=np.interp(t,[s.ank[1],s.knee[1],s.hip[1]],[s.ank[0],s.knee[0],s.hip[0]]); z=np.interp(t,[s.ank[1],s.knee[1],s.hip[1]],[s.ank[2],s.knee[2],s.hip[2]]); return p[:,0]-x,p[:,2]-z
    def label(s,c,W):
        """per face: 0/1 sleeve upper/lower half, 2 front, 3 back, 4/5 leg front/back, 6 collar; +10 on the right side for sleeves and legs"""
        p,g=s.fold(c); wa=W[:,s.ia].sum(1); L=np.where(p[:,2]>s.zs(p[:,1]),2,3); r=np.linalg.norm(c-s.neck-(s.collar(c)[:,None]*s.dn),axis=1); L[(s.collar(c)>-.010)&(r<.12)]=6; legs=s.waist(c)<0; _,dz=s.leg(p); L[legs]=np.where(dz[legs]>0,4,5); al,lat,out=s.arm(p); arm=(s.hole(p)>0)&(wa>.30)&~(L==6); L[arm]=np.where(lat[arm]>0,0,1); side=(arm|legs)&(g<0); L[side]+=10; return L
    def seams(s,V,Q,W):
        c=V[Q].mean(1); L=s.label(c,W[Q].mean(1)); E=np.concatenate([Q[:,[i,(i+1)%4]] for i in range(4)]); f=np.tile(np.arange(len(Q)),4); u,inv,n=np.unique(np.sort(E,1),axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); o=np.argsort(inv,kind='stable'); st=np.r_[0,np.cumsum(n)][:-1]; a=f[o[st]]; b=f[o[np.minimum(st+1,len(o)-1)]]; two=n==2; la,lb=L[a],L[b]; m=V[u].mean(1); p,_=s.fold(m); al,lat,out=s.arm(p); dx,dz=s.leg(p)
        sl=(la%10<2)&(lb%10<2)&(la//10==lb//10); lg=np.isin(la%10,(4,5))&np.isin(lb%10,(4,5))&(la//10==lb//10); k=two&(la!=lb)&~(sl&(out>0))&~(lg&(dx>0)); return u,k,L
