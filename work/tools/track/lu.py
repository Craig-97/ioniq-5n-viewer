import pickle,shapely,glob,os,collections
D='/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/'
for k in ('land_use_far','land_far','land_cover_far','water_far','infrastructure_far'):
    if not os.path.exists(D+k+'.pkl'): continue
    R=pickle.load(open(D+k+'.pkl','rb')); print('==',k,len(R),collections.Counter((r.get('subtype'),r.get('class')) for r in R).most_common(30))
    for r in R:
        g=shapely.from_wkb(r['geometry']); c=g.centroid
        if (abs(c.x+3.5075)<.009 and abs(c.y-56.1295)<.006) or (r.get('class') in('raceway','track') and abs(c.x+3.5075)<.02):
            n=(r.get('names') or {}).get('primary'); print('  ',r.get('subtype'),r.get('class'),n,g.geom_type,round(g.length*80000),round(c.x,5),round(c.y,5),r.get('surface'),dict(r['source_tags']) if r.get('source_tags') else '')
R=pickle.load(open(D+'building_far.pkl','rb')); print('== building')
for r in R:
    g=shapely.from_wkb(r['geometry']); c=g.centroid
    if abs(c.x+3.5075)<.009 and abs(c.y-56.1295)<.006: print('  ',r.get('subtype'),r.get('class'),(r.get('names') or {}).get('primary'),r.get('height'),r.get('num_floors'),round(g.area*62000*111000),'m2',round(c.x,5),round(c.y,5),r.get('roof_color'),r.get('facade_color'),r.get('sources')[0]['dataset'])
