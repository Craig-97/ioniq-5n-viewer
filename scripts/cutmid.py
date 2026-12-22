import numpy as np,pickle,curves as cu,cutfit as cf,cuttri as ct,reray
d=pickle.load(open('../refs/cutba.pkl','rb')); ct.CAM.update(d['CAM'])
t1=lambda p:np.array([(1040+x*.59,700+y*.59) for x,y in p]); t3=lambda p:np.array([(1200+x*.2664,460+(y-1288)*.2664) for x,y in p])
# centre edges span both sides: treat with full-width curves (no mirroring): U51 left=+x ; U57R image right=-x -> use +x = image left ... single signed frame
def pj(v,X): return cu.project(d['CAM'][v],np.atleast_2d(X),cf.Hh[v])
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
def sym(ob,y0,z0,x1,n=6,lam=.2):
    B=cu.basis(n,np.linspace(0,1,150)); q0=np.c_[np.linspace(0,x1,n),np.full(n,y0),np.full(n,z0)].astype(float); PX=dict(U51=5.1,U57R=1.35)
    def f(x,rep=0):
        q=x.reshape(n,3); X=B@q; X=np.r_[X[::-1]*[-1,1,1],X]; r=[]; st={}
        for v,p in ob.items():
            p=cf.dens(p,3.); u=pj(v,X); _,k=cKDTree(u).query(p); a=np.clip(k-1,0,None); b=np.clip(k+1,None,len(u)-1); t=u[b]-u[a]; t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; e=u[k]-p; r.append((e[:,0]*-t[:,1]+e[:,1]*t[:,0])/PX[v]*np.sqrt(20/len(p))); st[v]=round(float(np.median(np.abs(r[-1]))),2)
        if rep: return st
        return np.concatenate(r+[lam*np.diff(q,2,axis=0).ravel(),10*np.r_[q[0,0],q[-1,0]-x1,q[1,1:]-q[0,1:]],(q-q0).ravel()*.01])
    o=least_squares(f,q0.ravel(),loss='soft_l1',f_scale=.5); return o.x.reshape(n,3),f(o.x,1)
np.set_printoptions(precision=1,suppress=True,linewidth=180); out={}
OB=dict(BB=(dict(U51=t1([(190,345),(250,320),(400,245),(500,195),(600,145),(700,90),(800,40),(870,10)]),U57R=t3([(305,1330),(450,1345),(600,1362),(750,1375),(860,1385)])),46,-2,52),
CC=(dict(U51=t1([(85,425),(200,372),(300,322),(400,268),(500,215),(600,160),(700,108),(800,60),(880,15)]),U57R=t3([(310,1342),(450,1357),(600,1376),(750,1390),(860,1399),(905,1403)])),47,-5,66),
SL=(dict(U51=t1([(300,440),(400,400),(500,360),(640,290),(700,262),(800,205)]),U57R=t3([(380,1415),(600,1435),(750,1450),(860,1462),(930,1470)])),50,-15,70))
for k,(o,y,z,x1) in OB.items(): q,r=sym(o,y,z,x1); out[k]=q; print(k,r); print(cu.basis(6,np.linspace(0,1,6))@q)
from reray import hit
for nm,v,p in [('plate L edge','K25',[(809.5,556.4),(834.8,711.2)]),('plate flat edge','K25',[(834.8,561.5),(858,708.3)]),('U30 edge','U30',[(947,578),(955,672)]),('S12 edge','S12',[(1329,474),(1337,560)]),('G flat edge','G',[(1050,655),(1050,693)])]: print(nm,[hit(v,q,lambda x:2.) for q in p],[hit(v,q,lambda x:0.) for q in p])
print('G rear edge of side wall @y38',[hit('G',q,lambda x:38.) for q in [(1077,648),(1078.5,684)]])
print('block verticals: y from base'); 
for nm,v,p,y in [('BF','U51',[(967,802),(975.8,845.4)],3),('BF','U57R',[(1478.4,435.6),(1471.3,477.2)],3),('PL','U51',[(1003,789.6),(1025.5,872.8)],18.3),('PL','U57R',[(1464.5,434.3),(1458,479)],18.3),('RC','U51',[(1090,781),(1107,840),(1122,906)],38),('RC','U57R',[(1441,435),(1436,470),(1432,485)],38)]: print(nm,v,[hit(v,q,lambda x:float(y)) for q in p])
print('TE top on y=-12'); print([hit('K25',q,lambda x:-12.) for q in [(393,662),(412,648),(460,628),(520,607),(580,592),(650,580),(720,570),(800,563)]]); print([hit('G',q,lambda x:-12.) for q in [(1077,647),(1090,644),(1115,643.5),(1135,646),(1148,652),(1155,665),(1160,680)]])
print('blue band K25 y-12',[hit('K25',q,lambda x:-12.) for q in [(370,630),(400,612),(500,590),(600,573),(700,562),(800,550)]])
print('front lip top centre: S12/U30 second lines on y=-22'); print([hit('S12',q,lambda x:-22.) for q in [(1277,431),(1290,447),(1340,460),(1300,462),(1330,470)]]); print([hit('U30',q,lambda x:-22.) for q in [(875,520),(880,537),(900,547),(940,566),(975,583)]])
pickle.dump(out,open('../refs/cutmid.pkl','wb'))
