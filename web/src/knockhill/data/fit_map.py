"""Lays the published circuit map (points from map_points.js) over the OpenStreetMap lap: scale, turn and shift by least squares"""
import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..'))
from osm import *; import json
from scipy.spatial import cKDTree
S=json.load(open(KH+'wiki/map.json')); 
for i,p in enumerate(S): a=np.array(p['o']); print(i,round(p['L']),a.min(0).round(),a.max(0).round(),re.findall(r'stroke:[^;]*;|stroke-width:[^;]*;',p['st']))
P,t=lap(); C=np.r_[P,P[:1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; s=np.arange(0,d[-1],1.); L=np.stack([np.interp(s,d,C[:,k]) for k in(0,1)],1)
best=max(range(len(S)),key=lambda i:np.ptp(np.array(S[i]['o'])[:,0])*('stroke:black' in S[i]['st'] or 1)); 
M=np.array(S[int(sys.argv[1]) if len(sys.argv)>1 else best]['o']); Z=lambda a:a[:,0]+1j*a[:,1]
m=Z(M); l=Z(L); T=cKDTree(L); a=-1*(205/356); b=l.mean()-a*m.mean()
for it in range(200):
    w=a*m+b; dd,j=T.query(np.stack([w.real,w.imag],1)); q=l[j]; k=dd<np.percentile(dd,85); mm=m[k].mean(); qq=q[k].mean(); a=(np.conj(m[k]-mm)*(q[k]-qq)).sum()/(abs(m[k]-mm)**2).sum(); b=qq-a*mm
print('scale',abs(a),'rot',np.degrees(np.angle(a)),'rms',np.sqrt((dd**2).mean()),'max',dd.max()); w=a*m+b; np.save(KH+'svg_local.npy',np.stack([w.real,w.imag],1)); np.save(KH+'svg_ab.npy',np.array([a,b]))
fl=a*(767+650j)+b; print('start flag',fl)
