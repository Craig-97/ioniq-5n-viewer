"""Overture Maps (OpenStreetMap contributors and others) around the circuit -> one pickle per theme: list of dicts with WKB geometry.
usage: fetch_overture.py OUTDIR [name ...]     needs pyarrow; reads only the row groups whose bbox statistics overlap"""
import sys,os,time,pickle,json,urllib.parse
import pyarrow.fs as fs,pyarrow.dataset as ds,pyarrow.compute as pc
out=sys.argv[1]; rel='release/2026-12-16.0'
box={'near':(-3.535,56.115,-3.480,56.147),'far':(-3.62,56.07,-3.39,56.19)}
kw=dict(anonymous=True,region='us-west-2')
if os.environ.get('HTTPS_PROXY'): kw['proxy_options']=os.environ['HTTPS_PROXY']
if os.environ.get('SSL_CERT_FILE'): kw['tls_ca_file_path']=os.environ['SSL_CERT_FILE']
S=fs.S3FileSystem(**kw)
jobs=[('transportation','segment','near'),('buildings','building','far'),('base','land_use','far'),('base','land','far'),('base','land_cover','far'),('base','water','far'),('base','infrastructure','far'),('transportation','segment','far')]
want=sys.argv[2:]
for th,ty,b in jobs:
    k=f'{ty}_{b}'
    if want and k not in want: continue
    w,s,e,n=box[b]; t=time.time()
    d=ds.dataset(f'overturemaps-us-west-2/{rel}/theme={th}/type={ty}/',filesystem=S,format='parquet')
    f=(pc.field('bbox','xmin')<e)&(pc.field('bbox','xmax')>w)&(pc.field('bbox','ymin')<n)&(pc.field('bbox','ymax')>s)
    fr=[]
    for fg in d.get_fragments():
        try: fr+=[x for x in fg.split_by_row_group(f)]
        except Exception as x: print('skip',fg.path,x)
    rows=[]
    for x in fr: rows+=x.to_table(filter=f).to_pylist()
    pickle.dump(rows,open(f'{out}/{k}.pkl','wb')); print(k,len(fr),'groups',len(rows),'rows',round(time.time()-t,1),'s',flush=True)
