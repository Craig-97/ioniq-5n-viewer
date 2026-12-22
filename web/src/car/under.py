"""painted return lips of the wheel arches, liners, flat underside -> p_under.pkl"""
import pickle,numpy as np; from kit import *; from arch import edge; from scipy.ndimage import median_filter,gaussian_filter1d
def curve(yc):
    e=edge(yc,261); lo,hi=(-16,196) if yc==0 else (0,198); e=e[(e[:,0]>=lo)&(e[:,0]<=hi)]; t=e[:,0]; ok=np.isfinite(e[:,1])
    r=np.interp(t,t[ok],e[ok,1]); x=np.interp(t,t[ok],e[ok,2])
    paint=(t>9)&(t<139) if yc==0 else (t>39)&(t<172); r1=r.copy(); x1=x.copy()
    for m in (paint,t<=t[paint][0],t>=t[paint][-1]):
        i=np.where(m)[0]
        if len(i)<8: continue
        r1[i]=gaussian_filter1d(median_filter(r[i],9,mode='nearest'),1.2,mode='nearest'); x1[i]=gaussian_filter1d(median_filter(x[i],11,mode='nearest'),2,mode='nearest')
    return t,r1,x1,paint
def build(M):
    for yc in (0,3000):
        t,r,x,p=curve(yc); q=np.radians(t); P=lambda x,r,s=slice(None):np.stack([x[s],yc+r[s]*np.cos(q[s]),r[s]*np.sin(q[s])],1); R=lambda *rows:grid(np.stack(rows)); i=np.where(p)[0]; s=slice(i[0],i[-1]+1,3 if len(i)>90 else 2)
        # turned-in edge of the wing: 27 mm, ends in a small fold
        V,F=R(P(x-3.5,r+2.,s),P(x-5.,r+.2,s),P(x-7.,r-.4,s),P(x-27.,r-.4,s),P(x-28.,r+.3,s),P(x-28.,r+9,s)); M.add('shell','x_paint',V,F,mir=True,deg=50)
        for s2 in (slice(0 if yc==0 else 16,i[0]+1,3),slice(i[-1],None,3)):
            if len(q[s2])>2: V,F=R(P(x-5,r+3,s2),P(x-8,r+1,s2),P(x-28,r+1,s2),P(x-28,r+9,s2)); M.add('shell','x_black#.7',V,F,mir=True,deg=50)
        s=slice(0,None,5); r0=np.maximum(gaussian_filter1d(r,8,mode='nearest'),398 if yc==0 else 400); L=605.; X0=x*0+L
        V,F=R(P(x-20,r+4,s),P(x-29,r0+10,s),P(x-60,r0+19,s),P(x*0+880-40,r0+22,s),P(x*0+720,r0+20,s),P(X0+12,r0+16,s),P(X0,r0+4,s),P(X0,r0*.55,s),P(X0,r0*.2,s)); M.add('shell','x_black#.4',V,F,mir=True,deg=40)
        # wall between the liner and the floor
        a=P(X0,r0*.2)[s]; b=[(-470,-160),(0,-168),(470,-168)] if yc==0 else [(-470,-166),(-200,-148),(200,-110),(470,-88)]; Q=np.array([[L,yc,60]]+[[L,yc+u,w] for u,w in b]+[[L,yc+470,0],[L,yc-470,0]]); f=np.array([(0,k,k+1) for k in range(1,len(Q)-1)]+[(0,len(Q)-1,1)]); M.add('shell','x_black#.4',Q,f,mir=True,deg=5)
    def floor(st,mat='x_black#.6'):
        """stations (y, z, half width); edges turned up"""
        st=np.array(st,float); y,z,w=st.T; X_=lambda k,dz:np.stack([k*w,y,z+dz],1); w0=w; R=[np.stack([np.sign(k)*np.maximum(np.abs(k)*w-d,0),y,z+h],1) for k,d,h in ((-1,0,34),(-1,3,6),(-1,14,0),(-.5,0,0),(0,0,0),(.5,0,0),(1,14,0),(1,3,6),(1,0,34))]; V,F=grid(np.stack(R)); M.add('shell',mat,V,F,deg=45)
    floor([(-800,-140,560),(-740,-146,700),(-470,-160,800),(-434,-163,800)]); floor([(-440,-163,606),(0,-170,606),(446,-172,606)]); floor([(446,-172,775),(1500,-174,775),(2572,-172,775)]); floor([(2572,-168,606),(2800,-150,606),(3200,-112,606),(3436,-92,606)]); floor([(3432,-90,785),(3560,-86,785),(3640,-82,770)])
    for y0,y1,s in ((446,None,1),(2572,None,-1)):
        V=np.array([[-775,y0,-172],[775,y0,-172],[775,y0,-60],[-775,y0,-60]],float); M.add('shell','x_black#.6',V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]])
    V=np.array([[-800,3433,-92],[800,3433,-92],[815,3433,60],[-815,3433,60]],float); M.add('shell','x_black#.6',V,[[0,1,2],[0,2,3],[0,2,1],[0,3,2]])
    # battery cover and jacking strips give the flat floor some form
    for x in (-430,0,430): 
        l=np.array([(x-190,-560),(x+190,-560),(x+190,-2440),(x-190,-2440)],float); M.add('shell','x_black#.6',*slab(l,np.array([0,0,-178.]),np.array([[1.,0,0],[0,-1.,0],[0,0,-1.]])@np.diag([1,1,1]),6,3.,k=1),deg=40)
if __name__=='__main__':
    M=Model(); build(M); pickle.dump(M.P,open('p_under.pkl','wb')); print(sum(len(p[3]) for p in M.P),'tris')
