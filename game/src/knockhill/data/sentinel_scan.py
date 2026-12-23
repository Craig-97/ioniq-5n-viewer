"""Lists Sentinel-2 L2A scenes over the circuit and ranks them by how clear they are.  $KH ends in a slash"""
import subprocess,re,rasterio,numpy as np,sys,json,os
from rasterio.windows import from_bounds
from concurrent.futures import ThreadPoolExecutor
from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='25')
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/'
T=Transformer.from_crs(4326,32630,always_xy=True); cx,cy=T.transform(-3.5065,56.1295); print(cx,cy)
P=[]
for y in (2023,2024,2025,2026):
    for m in (5,6,7,8,9):
        s=subprocess.run(['curl','-sS',f'{B}?list-type=2&delimiter=/&prefix=sentinel-s2-l2a-cogs/30/V/VH/{y}/{m}/'],capture_output=True,text=True).stdout
        P+=re.findall(r'<Prefix>(sentinel-s2-l2a-cogs/30/V/VH/\d+/\d+/[^<]+/)</Prefix>',s)
print(len(P),flush=True)
def f(p):
    try:
        with rasterio.open('/vsicurl/'+B+p+'SCL.tif') as d:
            r=6000; a=d.read(1,window=from_bounds(cx-r,cy-r,cx+r,cy+r,d.transform),boundless=True,fill_value=0); r=1500; b=d.read(1,window=from_bounds(cx-r,cy-r,cx+r,cy+r,d.transform),boundless=True,fill_value=0)
            ok=lambda q:float(np.isin(q,(4,5,6,7)).mean())
            return ok(b),ok(a),p
    except Exception as e: return -1,-1,p+str(e)[:80]
with ThreadPoolExecutor(8) as ex: R=sorted(ex.map(f,P),reverse=True)
json.dump(R,open(os.environ['KH']+'s2/scan.json','w'))
for r in R[:40]: print(r)
