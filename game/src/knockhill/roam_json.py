"""Writes roam.json for the game: roam_json.py OUT.json.  What a car or a walker can run into away from the lap (trees, fences, the edge of the modelled land), the roads for the map, the kart track."""
import sys,json
from layout import *
from layout import fences
import roads
r2=lambda a,k=2:[[round(float(v),k) for v in p] for p in a]
T=np.load(KH+'trees.npz')['T']; t=T[(np.abs(T[:,:2]-[45,150]).max(1)<508)&(T[:,4]<5.5)]; R=roads.region(); near_=np.hypot(t[:,0]-45,t[:,1]-150); big=t[:,2]>3.; t=t[big]
S=[(P,h,'fence') for P,h in fences()]
e=503.; B=[[45-e,150-e],[45+e,150-e],[45+e,150+e],[45-e,150+e],[45-e,150-e]]
V=roads.RALLY; K=roads.KARTR; i=np.arange(0,len(K.C)); from scipy.ndimage import gaussian_filter1d
lines=dict(a823=(roads.A823.C,roads.A823.hw),drive=(roads.DRIVE.C,roads.DRIVE.hw)); near=lambda P:np.abs(np.asarray(P)-[45,150]).max()<505
J=dict(note='made by game/src/knockhill/roam_json.py; circuit metres',trees=[[round(float(a),1),round(float(b),1),round(float(np.clip(.05*h,.12,.32)),2)] for a,b,h in t[:,:3]],walls=[dict(name=n,h=round(float(h),2),p=r2(P)) for P,h,n in S]+[dict(name='edge',h=9,p=B)],
 roads=[dict(name=k,w=round(float(np.mean(w)*2),1),p=r2(C[::4],1)) for k,(C,w) in lines.items()],hard=[r2(np.array(g.simplify(.5).exterior.coords),1) for g in roads.HARD],kerbs=[r2(np.array(g.exterior.coords)) for g in roads.kerbs()],paint=[r2(np.array(g.exterior.coords)) for g in roads.runoff()],kart=dict(p=[[round(float(c[0]),2),round(float(y),2),round(float(c[1]),2),round(float(w),2),round(float(b),4)] for c,y,w,b in zip(K.C,K.Y,K.hw,K.b)],length=round(K.len,2),line=34),
 rally=dict(p=[[round(float(c[0]),2),round(float(y),2),round(float(c[1]),2),round(float(w),2),round(float(b),4)] for c,y,w,b in zip(V.C,V.Y,V.hw,V.b)],length=round(V.len,2),line=0,splash=list(roads.SPLASH),gravel=roads.GRAV,mud=roads.MUD,links=[r2(np.array(g.simplify(.6).exterior.coords),1) for g in roads.LINKS+roads.YARD]),
 buildings=[r2(np.array(b['g'].simplify(.5).exterior.coords),1) for b in BLD if np.abs(np.array(b['g'].centroid.coords[0])-[45,150]).max()<505])
json.dump(J,open(sys.argv[1],'w'),separators=(',',':')); print({k:len(v) for k,v in J.items()})
