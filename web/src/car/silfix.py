import json,numpy as np
S=json.load(open('sil.json')); f=lambda k,c:S.__setitem__(k,[q for q in S[k] if c(q)])
c=[q for q in json.load(open('cant43.json')) if q[0]>=575]; S['S43:cant']=c
f('S01:bon',lambda q:q[0]>=428); f('S02:pil',lambda q:q[1]>388); f('S01:roof',lambda q:q[0]<948)
json.dump(S,open('sil.json','w'))
