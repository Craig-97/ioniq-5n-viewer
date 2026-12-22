"""windscreen: pillar inner edge, surface, frit, wipers -> scr1.pkl"""
from cfit import *; import pickle,ba
S=pickle.load(open('skin.pkl','rb')); b=S['body']; pil=b['V'][b['ids']['pil']]; bn=b['V'][b['ids']['bnR']]; r=S['roof']; rfE=r['V'][r['ids']['rfE']]
P0=np.array([[782,455,705],[690,870,968],[612,1118,1096.]]); P0=np.vstack([np.linspace(P0[0],P0[1],5)[:-1],np.linspace(P0[1],P0[2],4)])
L={'S01':[(885.4,548),(899.9,519.6),(910.2,499.8),(915.3,489.5),(920.1,480.1),(925.8,470.2),(932.5,459.4),(935.5,455.1),(937.5,452.7)],
'S02':[(1022.5,466.1),(1009.9,442.6),(1000.4,425),(990.1,408.9),(980.2,392.4),(970,377.4),(960.4,365.3),(954.9,358.7)],
'-K67':[(581.7,541.4),(586.1,510.2),(590.2,490),(594.7,469.9),(599.9,445.2),(605.3,422),(610.3,399.3),(616,377.6)],
'-S40':[(734.6,492),(725,472.3),(714.7,451.7),(704.4,432.4),(687.7,400),(672.3,376),(659.8,353.3),(647.3,334.2)]}
pin=cfit(L,P0,6,ax=1,name='pin'); 
print('pil',pil[::9].round().tolist()); print('ends of rfE',rfE[-1],'bnR',bn[0],bn[-1])
# surface z(x,y) polynomial through both edges, sag along the centre from the cabin's own glass
sag=lambda y:0
def T(P): x,y=np.abs(P[:,0])/700,(P[:,1]-700)/400; return np.stack([1+0*x,y,y*y,x*x,x*x*y,x**4,x*x*y*y,y**3],1)
Q=np.vstack([pin,rfE*[1,1,1]-[0,0,3]]); w=np.r_[np.ones(len(pin)),np.ones(len(rfE))]
A=T(Q); SI={'S34':[(478,578),(500,566),(520,555.8),(540,545.3),(560,534.5),(580,524.3),(600,514),(620,504),(640,494.8),(655,488.6)],'S55b':[(880,323),(900,333),(920,342.2),(940,351.5),(960,361),(980,371.8),(1000,383),(1020,395),(1040,408),(1052,414.8)]}
gx,gy=np.meshgrid(np.linspace(-640,640,33),np.linspace(60,1060,41),indexing='ij'); G0=np.stack([gx.ravel(),gy.ravel(),0*gx.ravel()],1); TG=T(G0)
def env(c,k):
    P=G0.copy(); P[:,2]=TG@c; q=fit.cam(np.repeat(np.array(C[k])[None],len(P),0),P).reshape(33,41,2); uv=np.array(SI[k]); out=[]
    for i in range(33): o=np.argsort(q[i,:,0]); out.append(np.interp(uv[:,0],q[i,o,0],q[i,o,1]))
    return np.min(out,0)-uv[:,1]
f=lambda c:np.r_[(A@c-Q[:,2])*.25,env(c,'S34')*4,env(c,'S55b')*4]
s=least_squares(f,np.linalg.lstsq(A,Q[:,2],rcond=None)[0],x_scale='jac'); c=s.x; rr=A@c-Q[:,2]; print('screen: pin',abs(rr[:len(pin)]).max().round(1),'rfE',abs(rr[len(pin):]).max().round(1),'mm; S34',env(c,'S34').round(1),'S55b',env(c,'S55b').round(1)); print('centre',[(y,round(float((T(np.array([[0,y,0.]]))@c)[0]))) for y in (150,300,450,668,850,1037)])
Z=lambda P:T(P)@c
def onz(ph,q,sg=1,off=0):
    o,d=ba.rays(C[ph],np.array(q,float)); d=d/np.linalg.norm(d,axis=1)[:,None]; o=o*[sg,1,1]; d=d*[sg,1,1]; t=np.full(len(d),1500. if ph!='S02' else 5000.)
    for _ in range(60): p=o+d*t[:,None]; g=p[:,2]-Z(p)-off; p2=p+d*5; g2=p2[:,2]-Z(p2)-off; t=t-g*5/(g2-g)
    return o+d*t[:,None]
if __name__=='__main__':
    f1=onz('S40',[(699.3,415.7),(710.2,435),(719.9,451.7),(728.9,463.3),(740.4,470.4),(752,472),(770,470.6),(800.2,465.9),(831.7,459.4),(858.7,453.4)],-1); print('frit S40',f1.round().tolist())
    f2=onz('K67',[(595.2,497.6),(594.7,507.6),(596.7,518.7),(600.2,524.3),(607.3,530.8),(620.4,535.9),(626.6,539.6),(649.4,545.4),(671,549.8),(695,554.4),(719,556.2),(743,556.8)],-1); print('frit K67 L',f2.round().tolist())
    f3=onz('K67',[(775,554.4),(805,551),(835,546.2),(865,538.4)]); print('frit K67 R',f3.round().tolist())
    f4=onz('S01',[(893.5,519.6),(927,461),(925.5,458),(915,457),(900,455.7),(880,454.3)]); print('frit S01',f4.round().tolist())
    w1=onz('K67',[(589,540.7),(605,546.5),(624,552.5),(640,558),(655,564.5),(673.5,574)],1,10); w2=onz('K67',[(677,574),(700,573),(720,572.3),(740,571.5),(745,571.5),(765,571.5),(795,571.8),(817.5,571)],1,10); print('blade1',w1.round().tolist()); print('blade2',w2.round().tolist())
    a1=onz('K67',[(642,561),(650,568),(660,573),(675,579),(688,583.5),(700,586.5)],1,25); a2=onz('K67',[(760,573),(765,576.5),(780,578),(800,580),(820,581.5)],1,25); print('arm1',a1.round().tolist()); print('arm2',a2.round().tolist())
    pickle.dump(dict(pin=pin,c=c,f1=f1,f2=f2,f3=f3,w1=w1,w2=w2,a1=a1,a2=a2),open('scr1.pkl','wb'))
