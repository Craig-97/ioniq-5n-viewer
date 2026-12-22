import sys; sys.argv=['x']
from meas import *
print('grid',[(q,ground('dash1',*q)) for q in((470,470),(530,472),(520,484),(543,487),(620,427),(652,427),(692,452),(738,452),(708,491),(735,491),(740,422),(766,422),(828,433),(862,433),(828,438),(550,427),(940,487),(958,489),(1100,511),(1150,511),(1080,482),(1098,483))])
for x in(891,940,996):
    for y in(333,316):
        C,d=ray('nhd1',x,y); o=[]
        for nm,P,h in W['BA']:
            a=P[:-1,[0,2]]-C[[0,2]]; b=P[1:,[0,2]]-C[[0,2]]; N_=np.array([-d[2],d[0]]); u,v=a@N_,b@N_; k=np.where((np.sign(u)!=np.sign(v)))[0]
            for j in k:
                t=u[j]/(u[j]-v[j]); X=a[j]*(1-t)+b[j]*t; ds_=X@d[[0,2]]
                if ds_>2: o.append((nm,round(float(ds_),1),'h',round(float(C[1]+d[1]*ds_-(P[j,1]*(1-t)+P[j+1,1]*t)),2),(X+C[[0,2]]).round(1).tolist()))
        print('nhd1 sign ray',x,y,sorted(o,key=lambda q:q[1]))
im=r('xbBPRNTsHUA_maxres1'); print('pit colour BGR',im[395:420,60:140].reshape(-1,3).mean(0).round(),im[380:395,420:480].reshape(-1,3).mean(0).round(),'clad',im[352:365,860:880].reshape(-1,3).mean(0).round(),'banner',im[345:350,562:566].reshape(-1,3).mean(0).round())
n3=r('nhdEPkt4FVU_maxres3'); print('kerb blue',n3[470:480,55:75].reshape(-1,3).mean(0).round(),'white',n3[485:500,20:60].reshape(-1,3).mean(0).round(),'blue wall',n3[392:398,60:120].reshape(-1,3).mean(0).round()); n1=r('nhdEPkt4FVU_maxres1'); print('red',n1[530:545,120:135].reshape(-1,3).mean(0).round(),'green',n1[505:515,60:100].reshape(-1,3).mean(0).round(),'asphalt n1',n1[410:425,450:600].reshape(-1,3).mean(0).round()); z2=r('zpdY9j-MTD4_maxres2'); print('red z2',z2[372:380,760:800].reshape(-1,3).mean(0).round(),'blue z2',z2[372:378,690:705].reshape(-1,3).mean(0).round(),'fascia',z2[305:312,155:180].reshape(-1,3).mean(0).round()); z1=r('zpdY9j-MTD4_maxres1'); print('gravel',z1[400:480,60:200].reshape(-1,3).mean(0).round())
