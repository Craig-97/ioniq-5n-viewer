import pyarrow.fs as fs,pyarrow.parquet as pq,os,re,time,math,pyarrow.compute as pc
S=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path=os.environ['SSL_CERT_FILE'])
s=open('/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/dl.xml').read(); K=[k for k in re.findall(r'<Key>([^<]*)</Key>',s) if 'type=way' in k]
t=time.time(); f=pq.ParquetFile(S.open_input_file('daylight-openstreetmap/'+K[0]),pre_buffer=True)
q=f.read_row_group(0,columns=['quadkey'])['quadkey']; print(time.time()-t); print(q[:5].to_pylist()); print(pc.value_counts(pc.utf8_length(q)).to_pylist())
def qk(lat,lon,z):
    n=2**z; x=int((lon+180)/360*n); y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n); return ''.join(str(((x>>i)&1)+2*((y>>i)&1)) for i in range(z-1,-1,-1))
print(qk(56.1311,-3.5075,15))
