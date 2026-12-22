import time,sys,numpy as np; t=time.time(); import dash; O=dash.parts(); print(len(O),sum(len(o[3]) for o in O if o[3] is not None),round(time.time()-t,1),'s')
from collections import Counter; c=Counter()
for o in O:
    if o[3] is not None: c[o[1]]+=len(o[3])
print(dict(c)); bad=[(o[1],i) for i,o in enumerate(O) if o[3] is not None and (len(o[3])==0 or not np.isfinite(o[2]).all())]; print('bad',bad)
