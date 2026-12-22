"""the mirror housing on the passenger's side is swung further back than the driver's: angle about the upright pivot and shift, from its outline in S02 K67 G5 S01 (traced by eye in 6.5x crops)"""
import pickle,json,numpy as np,cv2,fit,sys; from scipy.optimize import minimize
C=json.load(open('fit.json'))['C']; H=json.load(open('hold2.json')); k_=1300/1288
T={'S02':((400,420),(0,515.2),[(525,541),(480,548),(420,558),(350,570),(290,585),(253,605),(220,640),(195,690),(183,730),(182,782),(200,810),(222,828),(232,848),(270,858)]),
 'K67':((520,415),(644,515.2),[(795,705),(760,725),(740,765),(737,800),(745,840),(775,895),(820,945),(830,712),(880,728),(918,738),(945,770),(970,850)]),
 'G5':((935,430),(644,2060.8),[(1000,2198),(1030,2225),(1048,2265),(1052,2290),(1045,2320)]),
 'S01':((575,500),(0,1545.6),[(200,1655),(150,1680),(118,1710),(100,1750),(97,1778)])}
Q={k:np.array([[(x-o[0])*k_/6.5+a[0],(y-o[1])*k_/6.5+a[1]] for x,y in p]) for k,(a,o,p) in T.items()}
W={'S02':1,'K67':1,'G5':.5,'S01':1}; L=pickle.load(open('p_mirror.pkl','rb'))[0::2]; hd=[p for p in L if not(len(p[2])==256)]; V=np.vstack([p[2] for p in hd]); n=np.cumsum([0]+[len(p[2]) for p in hd]); F=np.vstack([p[3]+a for p,a in zip(hd,n)]).astype(int); PV=np.array([945,742,0.])
def pose(V,q): a=np.radians(q[0]); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); return (V-PV)@R.T+PV+[q[1],q[2],0]
def cont(c,V_,o,z=12,sz=110):
    p=(fit.cam(np.repeat(np.array(c)[None],len(V_),0),V_)-o)*z; m=np.zeros((sz*z,sz*z),'u1')
    for t in (p*8).round().astype(np.int32)[F]: cv2.fillConvexPoly(m,t,255,cv2.LINE_8,3)
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); b=np.full(m.shape,255,'u1'); cv2.drawContours(b,cs,-1,0,1); return cv2.distanceTransform(b,cv2.DIST_L2,5)/z
def err(q,full=False):
    e={}
    for k in Q:
        o=Q[k].min(0)-12; D=cont(C[k],pose(V,q)*[-1,1,1],o); ij=((Q[k]-o)*12).round().astype(int).clip(0,D.shape[0]-1); e[k]=D[ij[:,1],ij[:,0]]
    return e if full else sum(W[k]*np.minimum(e[k],6).__pow__(2).mean() for k in e)
if __name__=='__main__':
    best=None
    for a0 in (0,10,20,-10):
        s=minimize(err,[a0,-5,5],method='Nelder-Mead',options=dict(initial_simplex=[[a0,-5,5],[a0+6,-5,5],[a0,5,5],[a0,-5,15]],xatol=.05,fatol=.001,maxiter=160)); print(a0,s.x.round(2),round(s.fun,3)); best=s if best is None or s.fun<best.fun else best
    for q in ([0,0,0],best.x): e=err(q,True); print(np.round(q,2),{k:'med %.2f max %.2f'%(np.median(v),v.max()) for k,v in e.items()})
    json.dump(best.x.tolist(),open('mirpose.json','w')); w=pose(V,best.x); print('outer x',w[:,0].max(),'true width half',w[:,0].max()*.988)
