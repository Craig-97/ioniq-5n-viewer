import pickle
R=pickle.load(open('/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/osmways.pkl','rb')); print(len(R))
for r in sorted(R,key=lambda r:('wkt' not in r,r['id'])):
    t=dict(r['tags'])
    if 'wkt' in r: c=r['wkt'][12:-1].split(', '); print(r['id'],round(r['linear_meters'] or 0),t,len(c),c[0],c[-1])
    elif not({'power','landuse'}&set(t)) and -3.514<r['min_lon']<-3.497 and 56.1255<r['min_lat']<56.133: print(r['id'],round(r['linear_meters'] or 0),{k:v for k,v in t.items() if k not in('source',)},(round(r['min_lon'],5),round(r['min_lat'],5),round(r['max_lon'],5),round(r['max_lat'],5)))
