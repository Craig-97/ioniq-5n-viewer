from o2 import *
import json
i,P,top=LS['shelter68']; Q=P[:4]; d=[np.hypot(LN['mid'][:,0]-p[0],LN['mid'][:,2]-p[2]).min() for p in Q]; o=np.argsort(d)[:2]; fr=Q[o]; j=[np.argmin(np.hypot(LN['mid'][:,0]-p[0],LN['mid'][:,2]-p[2])) for p in fr]; fr=fr[np.argsort(j)]           # front corners: first the end met first on the lap
A,B=fr; T_=lambda p,y:np.array([[p[0],y,p[2]]]); ty=top+.65; print('stand front',A.round(1),B.round(1),'top',round(top,2),'at s',sorted(j),'len',round(np.linalg.norm(A-B),1))
F={}
K=lambda q,*a:([q],T_(*a))
_i=91; _m=LN['mid'][_i]; _t=LN['mid'][_i+1]-LN['mid'][_i-1]; _t=_t[[0,2]]/np.hypot(_t[0],_t[2]); _nl=np.array([_t[1],-_t[0]]); BQ=lambda la,h:np.array([[_m[0]+_nl[0]*la,_m[1]+h,_m[2]+_nl[1]*la]]); BR=[([(560,356)],BQ(14.5,4.3)),([(807,358)],BQ(-14.5,4.3))]
F['dash3']=('xbBPRNTsHUA_maxres3',(1450,0,0,-1,0,600,1.35,1.),[([(340,565),(440,490),(520,440),(600,398),(640,378)],seg('edge1',1440,1640)),([(1280,503),(1100,457),(950,425),(800,391)],seg('edge-1',1440,1600)),K((831,341),A,ty),K((953,337),B,ty)],[1,1,1,1,1,1,0,1])
F['dash1']=('xbBPRNTsHUA_maxres1',(2050,1.3,-3,-1,0,679,1.35,1.02),[([(0,550),(200,492),(420,436),(640,385)],seg('edge1',2036,2140)),([(1280,488),(1100,455),(900,415),(760,388)],seg('edge-1',2040,2140)),*BR],[1,1,1,1,1,0,0,0])
F['nhd3']=('nhdEPkt4FVU_maxres3',(1614,0,33.6,2.4,-3.8,508.6,1.315,1.),[([(870,430),(760,415),(660,397),(628,383),(640,367),(700,350)],seg('kerb-1',1620,1700)),([(150,435),(85,480),(0,560)],seg('edge1',1600,1650)),K((637,283),A,ty),K((637,326),A,A[1]+.6)],[1,1,1,1,1,0,0,1])
F['zpd1']=('zpdY9j-MTD4_maxres1',(1592,0,25.8,-3,-5.8,440,1.32,1.),[([(760,352),(640,342),(575,333),(640,308)],seg('edge-1',1590,1690)),K((694,252),A,ty),K((972,247),B,ty)],[1,1,1,1,1,0,0,1])
F['zpd2']=('zpdY9j-MTD4_maxres2',(1665,0,25.8,-3,-5.8,440,1.32,1.),[([(850,385),(720,392),(660,383),(690,362),(750,352)],seg('kerb-1',1670,1760)),([(0,437),(170,419),(340,393)],seg('edge1',1660,1720)),K((145,300),A,ty),K((702,291),B,ty)],[1,1,1,1,1,0,0,1])
F['nhd1']=('nhdEPkt4FVU_maxres1',(1125,0,33.6,2.4,-3.8,508.6,1.315,1.),[([(380,400),(520,400),(900,410),(1190,441)],seg('edge-1',1125,1250)),([(196,430),(185,520),(180,610)],seg('edge1',1120,1200))],[1,1,1,1,1,0,0,0])
F['nhd2']=('nhdEPkt4FVU_maxres2',(1400,0,33.6,2.4,-3.8,508.6,1.315,1.),[([(370,421),(480,434),(620,457)],seg('edge-1',1390,1480)),([(0,505),(100,460),(200,410)],seg('edge1',1395,1500))],[1,1,1,1,1,0,0,0])
if __name__=='__main__':
    out={}; ims=[]
    for k in sys.argv[1:] or F:
        q,p0,feat,free=F[k]; best=None
        for ds_ in ((-40,-20,0,20,40) if k!='dash1' else (0,)):
            p,e=fit((p0[0]+ds_,)+p0[1:],feat,free); c=np.sum(np.minimum(np.array(e)**2,2500)); best=(c,p,e) if best is None or c<best[0] else best
        c,p,e=best; out[k]=[float(v) for v in p]; print(k,np.round(p,2),'px off',np.round(np.abs(e[:sum(len(f[0]) for f in feat)]),0)); I=draw(r(q),p); cv2.putText(I,k,(500,100),0,2,(0,255,255),3); ims.append(I)
    old=json.load(open(SC+'w_gfx/fits.json')) if __import__('os').path.exists(SC+'w_gfx/fits.json') else {}; old.update(out); json.dump(old,open(SC+'w_gfx/fits.json','w'))
    while len(ims)%2: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(SC+'w_gfx/fits.jpg',np.vstack([np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)]))
