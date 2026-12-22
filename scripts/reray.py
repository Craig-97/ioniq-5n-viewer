import numpy as np,pickle,curves as cu,cutfit as cf,cuttri as ct
from scipy.spatial.transform import Rotation as Rot
from scipy.optimize import brentq
d=pickle.load(open('../refs/cutba.pkl','rb')); R_=cu.basis(14,np.linspace(0,1,400))@d['C']['rt']; T_=cu.basis(14,np.linspace(0,1,400))@d['C']['tr']
up=R_[:150]; tp=T_[:150]; yr=lambda x:np.interp(abs(x),R_[:230,0],R_[:230,1]); yf=lambda x:np.interp(abs(x),T_[:240,0],T_[:240,1])
def ray(v,p):
    w=ct.cv(v); c=d['CAM'][w]; R=Rot.from_rotvec(c[1:4]).as_matrix(); a=(p[0]-950-c[8])/c[0]; b=(p[1]-cf.Hh[w]/2-c[9])/c[0]; r2=(a*a+b*b)*(c[0]/950)**2; g=1+c[7]*r2; q=np.array([a/g,b/g,1]); return -R.T@c[4:7],R.T@q
def hit(v,p,surf):
    e,q=ray(v,p); f=lambda t:e[1]+t*q[1]-surf(e[0]+t*q[0]); t0=(0-e[1])/q[1]; t=brentq(f,t0*.6,t0*1.4); X=e+t*q; return X*[ct.SD[v],1,1]
if __name__=='__main__':
    np.set_printoptions(precision=1,suppress=True,linewidth=200)
    ob=dict(K25=[(420,752),(427,730),(440,705),(455,665),(475,640),(530,615),(590,595),(650,580),(720,570),(800,566)],S12=[(1213,546),(1214,530),(1218,515),(1225,497),(1232,481)],U57R=[(1597,503),(1595,490),(1590,477),(1583,467),(1575,461),(1562,456.5),(1530,447.5),(1500,440),(1478,435.5)],K54L=[(451,428),(453,410),(460,400),(475,393),(500,388),(520,387)],K54R=[(750,428),(752,412),(745,400),(735,394),(720,392),(700,393),(680,394),(661,394)],U51=[(556,1128),(560,1085),(567,1045),(580,1010),(605,980)],G=[(1077,647),(1090,644),(1115,643.5),(1135,646)])
    for off in (0,-6): 
        print('surface rt',off)
        for v,p in ob.items(): print(v,np.array([hit(v,q,lambda x:yr(x)+off) for q in p])[:,[0,2]].tolist().__repr__() if 0 else ' '.join('(%.0f,%.0f)'%tuple(hit(v,q,lambda x:yr(x)+off)[[0,2]]) for q in p))
    print('front lip inner: surface tr+8')
    for v,p in dict(K25=[(290,610),(255,660),(215,720),(185,770)],G=[(1040,650),(1075,640),(1100,637),(1115,637.5),(1140,643),(1148,647),(1160,672),(1164,690)],U30=[(545,647),(575,550),(640,515),(700,503),(760,500),(840,510),(880,537),(940,570)],S12=[(1050,565),(1085,478),(1130,455),(1200,437),(1250,440),(1290,447),(1340,460)]).items(): print(v,' '.join('(%.0f,%.0f,%.0f)'%tuple(hit(v,q,lambda x:yf(x)+8)) for q in p))
