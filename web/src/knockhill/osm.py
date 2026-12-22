"""Raceway ways from OpenStreetMap (ODbL), joined into one lap in driving order. Also the shape of the published map (SVG), fitted onto them."""
import numpy as np,pickle,re
from geo import *
LAP=[170005851,170005882,170005879,170005865,170005855,170005848,170005872,170005859,170005884,170005876,170005857,170005850,170005860,170005853,170005871]
W={r['id']:r for r in pickle.load(open(KH+'ovt/osmways.pkl','rb'))}
def way(i): c=np.array([[float(v) for v in p.split()] for p in re.findall(r'-?[\d.]+ -?[\d.]+',W[i]['wkt'])]); return np.stack(to_local(c[:,0],c[:,1]),1)+MAP
def lap():
    P=[];tag=[]
    for i in LAP:
        w=way(i); P+=list(w if not P else w[1:]); tag.append((len(P)-1,dict(W[i]['tags']).get('name')))
    P=np.array(P); assert np.hypot(*(P[0]-P[-1]))<.5; return P[:-1],tag
def svgpath():
    s=open(KH+'wiki/map.svg').read()
    out=[]
    for m in re.finditer(r'<path\b[^>]*>',s): 
        t=m.group(0); d=re.search(r'\sd="([^"]*)"',t); st=re.search(r'style="([^"]*)"',t); out.append((d.group(1),(st.group(1) if st else '')[:160],re.search(r'transform="([^"]*)"',t)))
    return out
if __name__=='__main__':
    P,t=lap(); print(len(P),t); d=np.hypot(*(np.roll(P,-1,0)-P).T); print('length',d.sum())
    for d,s,tr in svgpath(): print(len(d),d[:50],s[:110],tr and tr.group(1))
    print(re.findall(r'<g[^>]*transform[^>]*>',open(KH+'wiki/map.svg').read()))
