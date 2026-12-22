import pickle,shapely
R=pickle.load(open('/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/segment_near.pkl','rb'))
for r in R:
    g=shapely.from_wkb(r['geometry']); n=(r.get('names') or {}).get('primary') if r.get('names') else None
    c=g.centroid
    if r['class'] in('raceway',) or (abs(c.x+3.5075)<.012 and abs(c.y-56.131)<.007): print(r['class'],r.get('subclass'),n,len(g.coords),round(g.length*80000),round(c.x,5),round(c.y,5),r.get('road_surface'),r.get('sources')[0]['record_id'] if r.get('sources') else '')
