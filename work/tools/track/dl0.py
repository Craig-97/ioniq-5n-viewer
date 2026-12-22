import pyarrow.fs as fs,pyarrow.parquet as pq,os,re
S=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ['HTTPS_PROXY'],tls_ca_file_path=os.environ['SSL_CERT_FILE'])
s=open('/tmp/claude-0/s/702872811153/scratchpad/kh/ovt/dl.xml').read(); K=[k for k in re.findall(r'<Key>([^<]*)</Key>',s) if 'type=way' in k]
print(K[:2],len(K))
f=pq.ParquetFile(S.open_input_file('daylight-openstreetmap/'+K[0])); print(f.schema_arrow); m=f.metadata; print(m.num_rows,m.num_row_groups)
for i in range(min(3,m.num_row_groups)):
    g=m.row_group(i)
    for j in range(g.num_columns):
        c=g.column(j); print(c.path_in_schema,c.total_compressed_size,c.statistics and (c.statistics.min,c.statistics.max) if c.path_in_schema!='wkt' else '')
