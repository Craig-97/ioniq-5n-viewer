"""The race track itself: OpenStreetMap ways from the Daylight distribution (Overture leaves highway=raceway out).
$KH/ovt/dl.xml is the S3 listing of parquet/osm_features/release=v1.58/ in the bucket daylight-openstreetmap"""
import pyarrow.fs as fs,pyarrow.parquet as pq,os,re,time,math,pyarrow.compute as pc,pyarrow as pa,pickle
from concurrent.futures import ThreadPoolExecutor
pa.set_cpu_count(2)
S=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path=os.environ['SSL_CERT_FILE'])
s=open(os.environ['KH']+'ovt/dl.xml').read(); K=[k for k in re.findall(r'<Key>([^<]*)</Key>',s) if 'type=way' in k]
def qk(x,y,z): return ''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1))
n=2**15; X=lambda lon:int((lon+180)/360*n); Y=lambda lat:int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
T=[qk(x,y,15) for x in range(X(-3.516),X(-3.494)+1) for y in range(Y(56.1345),Y(56.1245)+1)]; print(T,flush=True); T=pa.array(T); t0=time.time()
out=[]; done=[0]
def job(k):
    for tr in range(4):
        try:
            f=pq.ParquetFile(S.open_input_file('daylight-openstreetmap/'+k),pre_buffer=True); H=[]
            for i in range(f.metadata.num_row_groups):
                q=f.read_row_group(i,columns=['quadkey'],use_threads=False)['quadkey']; m=pc.indices_nonzero(pc.is_in(q,value_set=T)).to_pylist()
                if m:
                    t=f.read_row_group(i,columns=['id','tags','min_lon','min_lat','max_lon','max_lat','linear_meters'],use_threads=False).take(m).to_pylist()
                    want=[j for j,r in enumerate(t) if any(a=='highway' and b=='raceway' for a,b in r['tags']) or any(a=='area:highway' or a=='attraction' for a,b in r['tags'])]
                    if want:
                        w=f.read_row_group(i,columns=['wkt'],use_threads=False)['wkt']
                        for j in want: t[j]['wkt']=w[m[j]].as_py()
                    H+=t
            out.extend(H); done[0]+=1; print(done[0],round(time.time()-t0),len(out),[ (r['id'],round(r['linear_meters'])) for r in H if 'wkt' in r],flush=True); pickle.dump(list(out),open(os.environ['KH']+'ovt/osmways.pkl','wb')); return
        except Exception as e: print('retry',k[-20:],str(e)[:200],flush=True); time.sleep(2)
with ThreadPoolExecutor(4) as ex: list(ex.map(job,K))
print('END')
