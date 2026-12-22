from fits import *
P_=json.load(open(SC+'w_gfx/fits.json')); mid=LN['mid']; tt=np.roll(mid,-1,0)-np.roll(mid,1,0); tt=tt[:,[0,2]]; tt/=np.hypot(*tt.T)[:,None]; nl=np.stack([tt[:,1],-tt[:,0]],1)
hwL=np.hypot(*(LN['edge1']-mid)[:,[0,2]].T); hwR=np.hypot(*(LN['edge-1']-mid)[:,[0,2]].T)
def ray(k,x,y):
    p=P_[k]; C,R,U,Fw,f=pose(p); q=p[7]; u=(x-640)/f; v=(360-y)/f; r=np.hypot(u,v)
    r0=r if q in(0,1.) else np.tan(np.arctan(r*q)/q) if True else r                      # inverse of tan(k*atan r)/k
    s=r0/r if r>1e-6 else 1; d=Fw+R*u*s+U*v*s; return C,d/np.hypot(d[0],d[2])                # per metre on the flat
def wall(k,x,ys,lat,s0,s1):
    """where the ray of column x meets a line lat metres left of the middle (function of s, or number); heights above the road's middle there"""
    i=np.arange(int(s0),int(s1)); la=np.array([lat(q) for q in i]) if callable(lat) else np.full(len(i),float(lat)); X=mid[i%n][:,[0,2]]+nl[i%n]*la[:,None]; out=[]
    for y in ys:
        C,d=ray(k,x,y); v=X-C[[0,2]]; a=v@np.array([-d[2],d[0]]); fr=v@d[[0,2]]; j=np.where((np.sign(a[:-1])!=np.sign(a[1:]))&(fr[:-1]>1))[0]
        if len(j)==0: out.append(None); continue
        j=j[np.argmin(fr[j])]; dist=fr[j]; out.append((int(i[j]),round(float(la[j]),1),round(float(dist),1),round(float(C[1]+d[1]*dist-hgt(*X[j])),2),round(float(C[1]+d[1]*dist-mid[i[j]%n][1]),2)))
    return out
def ground(k,x,y):
    C,d=ray(k,x,y); t=np.linspace(2,250,5000); g=hgt(C[0]+d[0]*t,C[2]+d[2]*t); z=C[1]+d[1]*t; j=np.where(z<g)[0]
    if len(j)==0: return None
    X=np.array([C[0]+d[0]*t[j[0]],C[2]+d[2]*t[j[0]]]); i=np.argmin(np.hypot(*(mid[:,[0,2]]-X).T)); return int(i),round(float((X-mid[i,[0,2]])@nl[i]),1),round(float(t[j[0]]),1)
if __name__=='__main__':
    print('out: (s, lat, distance, height above ground, above road)')
    print('markers', [ground('dash3',*q) for q in((590,393),(604,393),(635,380),(641,380))],[wall('dash3',597,(386,393),7.+0*0,1460,1600)])
    pit=lambda q:hwL[q%n]+.55
    for x,ys in((0,(365,250)),(92,(365,345,295,262,223)),(300,(371,325,293)),(640,(385,378))): print('pit',x,wall('dash1',x,ys,pit,2036,2140))
    for x,ys in((540,(325,355,385)),(560,(329,356)),(700,(329,356,378)),(805,(331,358)),(826,(332,358)),(815,(358,383)),(898,(360,382))):
        C,d=ray('dash1',x,ys[0]); o=[]
        for y in ys:
            C,d=ray('dash1',x,y); i=91; X=mid[i,[0,2]]; v=X-C[[0,2]]; t_=(v@tt[i])/(d[[0,2]]@tt[i]); H=C+d*t_; o.append((round(float((H[[0,2]]-X)@nl[i]),1),round(float(H[1]-mid[i,1]),2)))
        print('bridge',x,o)
    for lat in(10,16): print('mast',lat,wall('dash1',212,(365,208),lat,2036,2140))
    b={nm:(P,h) for nm,P,h in W['BA']}; print({k:(v[0][0].round(),v[0][-1].round()) for k,v in b.items()})
