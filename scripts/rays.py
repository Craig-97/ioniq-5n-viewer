from side import *
C,CAM,Pp=pickle.load(open('../refs/curves.pkl','rb')); f=lambda n,P:print(n,' '.join('(%.0f,%.0f,%.0f)'%tuple(a) for a in P))
def ats(cam,uv,h,x=None,y=None,pl=None):
    o,d=ray(cam,uv) if h==1267 else rayh(cam,uv,h); i,v=(0,x) if x is not None else (1,y); t=(v-o[i])/d[:,i]; return o+t[:,None]*d
def rayh(c,uv,h):
    R=Rot.from_rotvec(c[1:4]).as_matrix(); u=(np.array(uv,float)-[950+c[8],h/2+c[9]])/c[0]; r2=(u**2).sum(1)*(c[0]/950)**2; u=u/(1+c[7]*r2)[:,None]; d=np.c_[u,np.ones(len(u))]@R; return -R.T@c[4:7],d
if __name__=='__main__':
    sr=sb([(1460,400),(1290,600),(1000,920),(720,1310),(600,1500),(545,1700),(530,1900),(530,1960)])
    for x in (228,238,246): f('sr seat x=%d'%x,ats(CAM['B56'],sr,1267,x=x))
    sil=cb_([(175,125),(110,150),(70,200),(55,260),(52,330),(55,400),(60,550),(80,640),(100,700),(105,840)])
    for x in (-150,0,150): f('front sil level x=%d'%x,B(sil,x))
    bk=cb_([(607,20),(672,0),(700,78),(712,110),(645,140),(610,42)])
    for x in (-270,-300,-330): f('buckle level x=%d'%x,B(bk,x))
    # S13 buckle: crop c13 px
    c13=[(400+.586667*a,930+.586667*b) for a,b in [(1378,425),(1465,440),(1465,470),(1370,465)]]; o,d=rayh(CM['S13'],c13,1267); o2=Rp.apply(o-J0); d2=Rp.apply(d)
    for x in (-270,-300,-330): f('buckle S13 x=%d'%x,o2+((x-o2[0])/d2[:,0])[:,None]*d2)
    # N logo from G on plane y=-1.2
    N=lambda p:[(960+.043333*a,665+.043333*b) for a,b in p]
    out=[(220,1018),(283,432),(330,408),(400,398),(460,400),(520,415),(580,445),(640,485),(690,525),(735,548),(750,500),(775,298),(790,290),(838,275),(850,215),(862,210),(1145,137),(1158,190),(1333,148),(1262,785),(1040,835),(960,852),(890,845),(820,820),(740,775),(640,720),(580,690),(545,682),(522,688),(490,962)]
    red=[(790,318),(866,302),(845,480),(832,550),(810,590),(780,605),(752,595)]; blk=[(1117,240),(1278,200),(1208,758),(1040,800)]
    L={k:ats(CAM['G'],N(p),1425,y=-1.3)[:,[0,2]] for k,p in dict(out=out,red=red,blk=blk).items()}
    for k,v in L.items(): print(k,np.round(v,1).tolist())
    pickle.dump(L,open('../refs/logo.pkl','wb'))
