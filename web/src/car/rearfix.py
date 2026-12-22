"""bumper corner edges measured in S34 and S43, checked in G5 -> rearfix.pkl"""
import pickle; from tri2p import *; from scipy.interpolate import make_splprep
f=lambda L:[(1220+x/17.38,700+y/17.38) for x,y in L]; g=lambda L:[(820+x/12.64,625+(y-1477)/12.64) for x,y in L]; h=lambda L:[(480+x/17.5,610+y/17.5) for x,y in L]
C34=f([(1062,270),(1040,345),(1025,395),(1010,440),(985,525),(955,605),(925,695),(895,775),(865,850),(830,920),(800,975),(770,1020),(740,1065),(695,1115),(650,1145),(600,1172),(500,1200),(350,1235),(130,1270)])
C43=g([(1075,1490),(1000,1530),(930,1575),(860,1630),(800,1700),(755,1775),(700,1850),(650,1930),(600,2020),(550,2100),(500,2180),(450,2250),(400,2310),(350,2355),(300,2390),(200,2420),(100,2435)])
O34=f([(1290,345),(1311,380),(1313,435),(1300,520),(1270,625),(1215,800),(1165,955),(1120,1050),(1060,1180),(1030,1235)])
O43=g([(1390,1612),(1290,1622),(1210,1645),(1150,1685),(1095,1740),(1050,1810),(1000,1900),(950,1990),(900,2085),(850,2175),(800,2265),(750,2355),(700,2445),(668,2490)])
OG=h([(1400,430),(1225,440),(1050,455),(960,470),(890,510),(840,570),(800,640),(760,740),(710,870),(655,1020),(600,1180),(545,1340),(525,1405)])   # outer side of the orange line in G5
def dense(L,n=40): L=np.array(L,float); return np.vstack([a+(b-a)*np.linspace(0,1,n,endpoint=False)[:,None] for a,b in zip(L[:-1],L[1:])]+[L[-1:]])
def rs(k,Q): Q=np.array(Q,float); o,d=ba.rays(D['C'][k],Q); return o,d/np.linalg.norm(d,axis=1)[:,None]
def curves(k1,L1,k2,L2,n=6):
    q1=dense(L1,n); q2=dense(L2,60); o1,d1=rs(k1,q1); o2,d2=rs(k2,q2); out=[]
    for d,q in zip(d1,q1):
        nn=np.cross(d,d2); nl=np.linalg.norm(nn,axis=1); gap=np.abs((nn@(o2-o1))/nl); i=int(gap.argmin())
        if gap[i]<1.5 and 0<i<len(q2)-1:
            A=np.stack([d,-d2[i],nn[i]],1); s=np.linalg.solve(A,o2-o1); out.append((o1+d*s[0]+o2+d2[i]*s[1])/2)
    return np.array(out)
if __name__=='__main__':
    np.set_printoptions(suppress=True,precision=1)
    c=curves('S43',C43,'S34',C34); o=curves('S43',O43,'S34',O34); og=curves('S43',O43,'G5',OG); print('cheek',len(c)); print(c[::5]); print('orange S34',len(o)); print(o[::5]); print('orange G5',len(og)); print(og[::5]); pickle.dump(dict(c=c,o=o,og=og),open('rearfix.pkl','wb'))
    P34=f([(720,1000),(690,1030),(650,1052),(600,1080),(500,1105),(360,1140),(330,1160),(210,1185)]); P43=g([(500,2130),(450,2190),(400,2235),(350,2258),(300,2270),(150,2274),(0,2274)])
    b=curves('S43',P43,'S34',P34); print('panel edge',len(b)); print(b[::4])
    R=pickle.load(open('rear4.pkl','rb')); A34=f([(65,130),(130,300),(180,430),(230,660),(255,880),(255,1000),(235,1120),(195,1195),(130,1270)]); print('arch photo',np.round(A34,1)); print('arR in S34',np.c_[pr('S34',R['arR'][::3]),R['arR'][::3,2]]); print('arR S43',pr('S43',R['arR'][::3]))
    for x in (820,835,850,870,890): 
        o_,d_=rs('S34',[A34[-1],A34[-2],A34[5]]); print(x,(o_+d_*((x-o_[0])/d_[:,0])[:,None]).round(1).tolist())
    print('ckB',np.c_[R['ckB'],pr('S34',R['ckB']),pr('S43',R['ckB'])][::6].round(1))
