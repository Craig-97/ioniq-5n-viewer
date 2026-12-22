import pickle,shapely,collections
D='/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/'
for k in ('infrastructure_far','water_far','land_cover_far'):
    R=pickle.load(open(D+k+'.pkl','rb')); print('==',k,len(R),collections.Counter((r.get('subtype'),r.get('class')) for r in R).most_common(40))
    for r in R:
        g=shapely.from_wkb(r['geometry']); c=g.centroid
        if (abs(c.x+3.5065)<.009 and abs(c.y-56.1295)<.0045) or r.get('class') in ('raceway','race_track') or 'wind' in str(r.get('source_tags')) and abs(c.x+3.5075)<.05:
            print('  ',r.get('subtype'),r.get('class'),(r.get('names') or {}).get('primary'),g.geom_type,round(g.length*80000),round(c.x,5),round(c.y,5),r.get('height'),dict(r['source_tags']) if r.get('source_tags') else '')
