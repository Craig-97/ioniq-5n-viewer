"""python apply.py <site folder>: puts the driver into the page: the edits of edits.json (each has to fit exactly once, else nothing is written), parts/driver.js and assets/driver.glb."""
import json,os,shutil,sys
H=os.path.dirname(os.path.abspath(__file__)); D=sys.argv[1]; T={}
for e in json.load(open(H+'/edits.json')):
    s=T.setdefault(e['file'],open(os.path.join(D,e['file'])).read()); n=s.count(e['old'])
    if n!=1: sys.exit(f"{e['file']}: found {n} times, nothing written: {e['old'][:120]}")
    T[e['file']]=s.replace(e['old'],e['new'])
os.makedirs(D+'/parts',exist_ok=True)
for f,s in T.items(): open(os.path.join(D,f),'w').write(s)
shutil.copy(H+'/out/driver.js',D+'/parts/driver.js'); shutil.copy(H+'/out/driver.glb',D+'/assets/driver.glb'); print('done:',*T)
