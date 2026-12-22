import sys; sys.argv=['x']
from meas import *
sys.path.insert(0,'/home/user/ioniq5n-seat/web/src/knockhill')
WLs={k:v for k,v in np.load('/tmp/claude-0/s/702872811153/scratchpad/w_track/kh/walls.npz').items()}
def off(nm,o): s,l=WLs[nm].T; sg=1 if l.mean()>0 else -1; return lambda q:float(np.interp(q,s,l)+sg*o)
print('walls',{k:(round(float(v[0,0])),round(float(v[-1,0])),round(float(np.median(v[:,1])),1)) for k,v in WLs.items()})
print('pit posts',[wall('dash1',x,(330,),pit if 0 else (lambda q:hwL[q%n]+.7),2050,2160)[0] for x in(67,143,200,228,298,360,410,447,478,503)])
b=off('L3',2.0); print('zpd1 boards at the fence',[(x,wall('zpd1',x,ys,b,1600,1700)) for x,ys in((2,(353,331)),(62,(349,326)),(124,(342,323)),(158,(340,322)),(205,(336,321)),(264,(331,321)))])
b=off('L3',5.0); print('cataclean',[(x,wall('zpd1',x,ys,b,1600,1760)) for x,ys in((247,(309,289)),(281,(309,289)),(287,(311,292)),(315,(310,292)))])
print('zpd1 kerb',[ground('zpd1',*q) for q in((345,425),(330,430),(312,520),(340,540),(260,600),(300,700),(160,640))])
print('zpd1 wall foot',[ground('zpd1',*q) for q in((0,385),(100,375),(200,355),(300,333))])
print('nhd3 kerb L',[ground('nhd3',*q) for q in((150,435),(115,437),(100,480),(20,505),(60,560),(0,540),(0,640))],'gravel edge',[ground('nhd3',*q) for q in((200,410),(150,430))])
print('nhd3 blue wall',[wall('nhd3',x,(y0,y1),off('L3',-.3),1630,1720) for x,y0,y1 in((0,402,388),(100,398,384),(200,393,381),(440,357,345),(580,343,332))]); print('nhd3 blue end s',[wall('nhd3',x,(340,),off('L4',-.3) if x>500 else off('L3',-.3),1640,1760) for x in(400,470,520,560,590,600)])
print('nhd3 kerb R',[ground('nhd3',*q) for q in((870,430),(845,440),(660,397),(626,383),(640,367),(700,350),(655,372),(705,353))])
print('zpd2 red strip',[ground('zpd2',*q) for q in((660,385),(715,392),(740,390),(830,383),(710,362),(745,352),(770,362),(850,385))])
print('nhd1 kerb',[ground('nhd1',*q) for q in((203,452),(178,452),(190,480),(200,500),(172,490),(135,520),(100,548),(185,640),(90,718))],'green',[ground('nhd1',*q) for q in((0,518),(0,572),(90,488),(90,520),(172,457),(172,470))])
print('nhd1 sign',[(nm,[wall('nhd1',x,(333,316),off(nm,o),1160,1560) for x in(560,700,891,960,996)]) for nm,o in(('R3',2.),('R3',20.),('L3',2.))]); print('nhd1 grass/gravel',[ground('nhd1',*q) for q in((520,372),(700,372),(860,350),(1000,340),(520,400),(860,398),(500,388))])
print('nhd2 wall',[(x,wall('nhd2',x,ys,off('R4',.3),1409,1560)) for x,ys in((375,(402,390)),(500,(403,389)),(600,(408,386)),(735,(410,378)),(830,(412,374)),(925,(410,370)),(1030,(410,365)),(1090,(415,365)),(1200,(425,362)))])
print('dash3 rail',[wall('dash3',x,ys,off('L3',7.),1457,1660) for x,ys in((60,(385,352)),(230,(362,352)),(480,(362,358)))],'wall R',[wall('dash3',x,ys,off('R4',-.3),1457,1700) for x,ys in((888,(390,371)),(1280,(415,382)))])
