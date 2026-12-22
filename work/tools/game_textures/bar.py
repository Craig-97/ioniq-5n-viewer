from rect import *
sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
def bar(k,x,ys,only=None,off=0.,mx=250):
    """nearest wall the ray of (x, y) meets: name, distance along the wall, distance, height above its foot"""
    out=[]
    for y in ys:
        C,d=ray(k,x,y); N_=np.array([-d[2],d[0]]); best=None
        for nm,P,h in W['BA']:
            if only and nm not in only: continue
            Q=P[:,[0,2]].astype(float); t=np.gradient(Q,axis=0); t/=np.hypot(*t.T)[:,None]; nn=np.stack([-t[:,1],t[:,0]],1); sgn=np.sign(np.median(((Q-mid[np.argmin(np.hypot(*(mid[:,None,[0,2]][:,0]-Q[len(Q)//2]).T)),[0,2]])*nn).sum(1))); Q=Q+nn*sgn*off
            cum=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; v=Q-C[[0,2]]; a=v@N_; f=v@d[[0,2]]
            for j in np.where(np.sign(a[:-1])!=np.sign(a[1:]))[0]:
                u=a[j]/(a[j]-a[j+1]); D=f[j]*(1-u)+f[j+1]*u
                if 1<D<mx and (best is None or D<best[2]): X=Q[j]*(1-u)+Q[j+1]*u; best=(nm,round(float(cum[j]*(1-u)+cum[j+1]*u),1),round(float(D),1),round(float(C[1]+d[1]*D-(P[j,1]*(1-u)+P[j+1,1]*u)),2),X.round(1).tolist())
        out.append(best)
    return out
if __name__=='__main__':
    for nm,P,h in W['BA']: print(nm,len(P),'len',round(float(np.hypot(*np.diff(P[:,[0,2]],axis=0).T).sum()),1),P[0].round(1),P[-1].round(1),h)
    print('nhd3 blue/orange'); [print(x,bar('nhd3',x,ys)) for x,ys in((0,(402,388)),(200,(393,381)),(440,(357,345)),(560,(343,334)),(575,(343,332)),(590,(342,332)),(640,(340,330)),(700,(338,328)),(900,(330,318)))]
    print('zpd2 wall under the stand'); [print(x,bar('zpd2',x,ys)) for x,ys in((150,(385,372)),(300,(380,365)),(600,(365,350)),(760,(355,345)))]
    print('zpd1 boards'); [print(x,bar('zpd1',x,ys,('L3',),2.0)) for x,ys in((2,(353,331)),(124,(342,323)),(158,(340,322)),(205,(336,321)),(264,(331,321)))]
    print('zpd1 far boards'); [print(x,bar('zpd1',x,ys,('L3',),5.0)) for x,ys in((247,(309,289)),(281,(309,289)),(287,(311,292)),(315,(310,292)))]
    from layout import height,Y0
    A=np.array([-360.8,-55.0]);B=np.array([-313.8,-50.7]);e=(B-A)/np.hypot(*(B-A)); o=np.array([e[1],-e[0]]); C0=mid[1700,[0,2]]; o=o if (C0-A)@o<0 else -o
    for t in(1,8,20,30,40,46): q=A+e*t; print('stand dsm at',t,'behind the front',[(d_,round(float(height(*(q+o*d_),'dsm')-Y0),2)) for d_ in(-2,-1,-.5,0,.5,1,2,4,6,8,10)],'ground in front',[(d_,round(float(height(*(q-o*d_))-Y0),2)) for d_ in(1,3,5,7,9)])
