import math
def sun(y,mo,d,h,mi,s,lat=56.131,lon=-3.505):
    import datetime as dt
    n=(dt.datetime(y,mo,d,h,mi,s)-dt.datetime(2000,1,1,12)).total_seconds()/86400; g=math.radians((357.529+.98560028*n)%360); q=280.459+.98564736*n; l=math.radians((q+1.915*math.sin(g)+.02*math.sin(2*g))%360); e=math.radians(23.439-3.6e-7*n)
    ra=math.atan2(math.cos(e)*math.sin(l),math.cos(l)); de=math.asin(math.sin(e)*math.sin(l)); gm=(18.697374558+24.06570982441908*n)%24; H=math.radians(gm*15+lon)-ra; p=math.radians(lat)
    al=math.asin(math.sin(p)*math.sin(de)+math.cos(p)*math.cos(de)*math.cos(H)); az=math.atan2(-math.sin(H),math.tan(de)*math.cos(p)-math.sin(p)*math.cos(H)); return math.degrees(az)%360,math.degrees(al)
for off in(0,): print('sun 15:09:02 az, el',sun(2026,11,20,15,9,2))
import numpy as np,sys; sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
from osm import *
D=np.load(KH+'track.npz'); print(D.files); C=D['C']; h=D['h']; n=len(h); t=np.roll(C,-1,0)-np.roll(C,1,0); hd=np.degrees(np.arctan2(t[:,0],-t[:,1]))%360; g=(np.roll(h,-3)-np.roll(h,3))/6*100
for s in range(640,850,10): print(s,'hd',round(hd[s]),'h',round(float(h[s]),2),'slope %',round(float(g[s]),1),'bank',[round(float(D[k][s]),3) for k in D.files if D[k].shape==(n,) and k in('bank','cross','cam')])
