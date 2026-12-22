"""lower door cladding, sill with orange strip, orange corner panel with the embossed N, flare vent fins -> p_sill.pkl"""
from panels import *; from badges import *; import ba; from tri import C; from skin import *
B=pickle.load(open('skin.pkl','rb'))['body']; L1=pickle.load(open('sill1.pkl','rb'))
def lowedge():
    V=B['V']; out=[]
    for l in loops_of(B['F']):
        q=V[l]; m=(q[:,2]<90)&(q[:,1]>443)&(q[:,1]<2600); 
        if m.sum()>20: r=q[m]; out.append(r[np.argsort(r[:,1])])
    r=max(out,key=len); return r
E0=lowedge(); 
def s34x(u,v,x): o,d=ba.rays(C['S34'],np.array([[u,v]],float)); return (o+d*((x-o[0])/d[0,0]))[0]
def line(q,x): p=np.array([s34x(u,v,x) for u,v in q]); return lambda y:np.interp(y,p[:,1],p[:,2])
zK=line([(518,774.4),(570,773.6),(700,772),(950,768.4),(1000,767.7)],913); zL=line([(497,781.2),(700,780.6),(975,780.2),(1026,780.2)],907); zT=line([(497,783.6),(700,783.2),(1025,782.4)],926); zB=line([(497,787),(700,786.6),(1025.5,785.6)],917); zU=line([(497,790.8),(700,790.6),(1026,791.6)],903)
xe=lambda y:np.interp(y,E0[:,1],E0[:,0]); ze=lambda y:np.interp(y,E0[:,1],E0[:,2])
xk=lambda y:np.interp(y,[440,540,900,1900,2300,2580],[922,916,913.5,913,911.5,911]); xl=lambda y:np.interp(y,[440,540,2300,2580],[902,898,896,896]); xo=lambda y:np.interp(y,[436,560,2300,2580],[930,926,926,928])
yS=lambda u,v,x=915:s34x(u,v,x)[1]
def gapy(q): p=np.array([s34x(u,v,915) for u,v in q]); p=p[np.argsort(p[:,2])]; return lambda z:np.interp(z,p[:,2],p[:,1])
g1=gapy([(523.4,757),(525.6,774),(526.2,781),(526.8,790)]); g2=gapy([(802.7,745),(803.4,751),(805.2,771),(806.3,781)])
t1,t2,t3,t4=[np.array(L1['tri'][k]) for k in('t1','t2','t3','t4')]; nt=unit(np.cross(t4-t3,t1-t3)); nt*=np.sign(nt[0]); 
diag=lambda z:t3[1]+(z-t3[2])*(t1[1]-t3[1])/(t1[2]-t3[2])
def rowsC(y):
    """cladding profile rows at stations y (arrays), top to bottom"""
    x0,z0=xe(y),ze(y); x1,z1=xk(y),zK(y); P=lambda x,z:np.stack([x,y,z],1); R=[P(x0-9,z0-2.),P(x0-1.4,z0-2.),P(x0-.3,z0-2.5),P(x0,z0-3.6)]
    for t in (.2,.4,.6,.8,.95): R.append(P(x0+(x1-x0)*t+4.0*np.sin(np.pi*t)*.8,z0-3.6+(z1-z0+3.6)*t))
    R+= [P(x1-.4,z1-1.2),P(x1-2.2,z1-3.)]; x2,z2=xl(y),zL(y); R+=[P(x2+(x1-x2)*.3-1,z1+(z2-z1)*.5),P(x2,z2+1.5),P(x2-1.,z2),P(x2-14,z2-1.)]; return R
def strip(M,fa,fb,mat='x_gloss',n=None,caps=(True,True),shift=0.):
    """panel between two edges y=fa(z), y=fb(z)"""
    n=n or 40; u=np.linspace(0,1,n); ym=np.linspace(0,1,n); R=None
    y0=np.linspace(450,2560,300); Z=np.array([r[:,2] for r in rowsC(y0)]); K=len(Z); out=[]
    for k in range(K):
        solve=lambda f:y0[np.argmin(np.abs(y0-f(Z[k])))] if callable(f) else f
        def root(f):
            if not callable(f): return f
            d=y0-f(Z[k]); i=np.where(d[:-1]*d[1:]<=0)[0]; i=i[0] if len(i) else np.argmin(np.abs(d)); i=min(i,len(y0)-2); return y0[i]-d[i]*(y0[i+1]-y0[i])/(d[i+1]-d[i])
        a,b=root(fa),root(fb); y=a+(b-a)*u; out.append(rowsC(y)[k])
    out=np.array(out); ed=1.1; o2=out.copy()
    # rounded ends: last column pair turned in
    a0,b0=out[:,:1]-[ [[2.0,0,0]] ],out[:,-1:]-[ [[2.0,0,0]] ]; a1,b1=out[:,:1]-[[[12.,0,0]]],out[:,-1:]-[[[12.,0,0]]]; a0[...,1]-=0; mid=out.copy(); mid[:,0,1]+=ed*0+1.2; mid[:,-1,1]-=1.2; G=np.concatenate([a1,a0,mid,b0,b1],1); V,F=grid(G); M.add('shell',mat,V,F,mir=True,deg=42); return out
def build(M):
    ya=448.; off=lambda f,d:(lambda z:f(z)+d)
    strip(M,ya,off(g1,-2.),n=8); strip(M,off(g1,2.),off(g2,-2.),n=34); 
    # rear door part ends parallel to the orange panel, a chamfer drops to it
    d1=lambda z:diag(z)-38; S=strip(M,off(g2,2.),d1,n=30); y=S[:,-1]; ch=[]
    q=y[3:]; w=unit(np.array([0,1,0.])); a=q; b=q+[-9,30,0]; c=q+[-9.5,33.5,0]; e=q+[-22,34,0]; V,F=grid(np.array([a+[-1.5,-.6,0],a+[-2.4,1.5,0],b,c,e])); M.add('shell','x_black',V,F[:,::-1],mir=True,deg=40)
    # dark layer behind everything
    y=np.linspace(446,2578,60); V,F=grid(np.array([np.stack([xe(y)-13,y,ze(y)+6],1),np.stack([xk(y)-13,y,zK(y)],1),np.stack([xl(y)-14,y,zL(y)-3],1)])); M.add('shell','x_dark',V,F,mir=True,deg=30)
    # sill: groove, orange strip, black lower part, floor edge. gap only at the wing
    def low(y0,y1,n):
        y=np.linspace(y0,y1,n); P=lambda x,z:np.stack([x,y,z],1); xt=xo(y); T,Bt,U=zT(y),zB(y),zU(y); xb=xt-9
        V,F=grid(np.array([P(xl(y)-15,zL(y)-3.5),P(xt-16,T+1.2),P(xt-2.,T+1.)])); M.add('shell','x_black',V,F,mir=True,deg=40)
        V,F=grid(np.array([P(xt-2.,T+1.),P(xt-.6,T+.5),P(xt,T-.8),P(xt-.4,T-3),P(xb+1,Bt+1),P(xb,Bt)])); M.add('shell','x_accent',V,F,mir=True,deg=50)
        V,F=grid(np.array([P(xb,Bt),P(xb-1.2,Bt-.2),P(xb-1.6,Bt-1.4),P(xb-7,U+6),P(xb-10,U+2),P(xb-16,U),P(xb-60,U-3),P(xb-190,U-3)])); M.add('shell','x_black',V,F,mir=True,deg=40)
        for i,fl in((0,1),(-1,0)): Q=np.array([p[i] for p in (P(xt-40,T),P(xt-2.,T+1.),P(xt,T-.8),P(xb,Bt),P(xb-7,U+6),P(xb-16,U),P(xb-190,U-3),P(xb-190,T))]); f=np.array([(0,k,k+1) for k in range(1,len(Q)-1)]); M.add('shell','x_black',Q,np.vstack([f,f[:,::-1]]),mir=True)
    yg=g1(-140.); low(438,yg-2,6); low(yg+2,2577,60)
    # orange corner panel, a touch proud, with rounded edges; N in relief
    c=(t1+t2+t3+t4)/4; m=np.stack([np.array([0,-1.,0]),np.array([0,0,1.]),nt]); m[0]=unit(np.cross(m[1],nt)); m[1]=np.cross(nt,m[0]); q=np.array([[(p-c)@m[0],(p-c)@m[1]] for p in (t3,t4,t2,t1)]); from loops import rnd; q=ccw(rnd(q,[4,3,4,9])); M.add('shell','x_accent',*slab(q,c+nt*2.,m,16,2.2,k=3),mir=True,deg=40)
    b=nbadge(62.); g=unary_union([b['sil'],b['red'],b['bar']]); p=np.array(L1['tri']['n']); p=p-nt*((p-c)@nt)
    M.add_plate=None; K=Model(); plate(K,'shell','x_accent#.42',g,p,nt,t=2.5,r=.4,sink=.4); 
    M.join(K); K2=Model(); plate(K2,'shell','x_accent#.42',g,p*[-1,1,1],nt*[-1,1,1],t=2.5,r=.4,sink=.4); M.join(K2)
    # satin strip above it, under the flare
    yy=np.linspace(t1[1]-12,2577,8); V,F=grid(np.array([np.stack([xe(yy)-9,yy,ze(yy)-2],1),np.stack([xe(yy)-1,yy,ze(yy)-2],1),np.stack([xe(yy)-.4,yy,ze(yy)-4],1),np.stack([np.interp(yy,[t1[1],t2[1]],[t1[0],t2[0]])+1,yy,0*yy+np.interp(yy,[t1[1],t2[1]],[t1[2],t2[2]])+3.5],1),np.stack([np.interp(yy,[t1[1],t2[1]],[t1[0],t2[0]])-14,yy,0*yy+t1[2]+3],1)])); M.add('shell','x_gloss',V,F,mir=True,deg=40)
    # inner wall towards the wheel, front and rear
    for y,fl in ((446.,1),(2578.,0)):
        zt=float(ze(y)); Q=np.array([[xe(y)-4,y,zt+4],[xk(y)-2,y,float(zK(y))],[xl(y)-6,y,float(zL(y))-6],[760,y,-150],[760,y,zt+4]],float); f=np.array([(0,k,k+1) for k in range(1,4)]); M.add('shell','x_black',Q,np.vstack([f,f[:,::-1]]),mir=True)
if __name__=='__main__':
    M=Model(); build(M); pickle.dump(M.P,open('p_sill.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris')
