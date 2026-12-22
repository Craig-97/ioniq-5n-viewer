"""Reads red, green, blue and near infrared of the six chosen scenes, 18 km square, into $KH/s2/stack.npz"""
import json,rasterio,numpy as np,os
from rasterio.windows import Window
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
B='/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/'; D=os.environ['KH']+'s2/'
cx,cy=468516.568,6220608.283; H=9000
want=['20230616','20260625','20250516','20260715','20250521','20230904']
R=[r[2] for r in json.load(open(D+'scan.json')) if any(w in r[2] for w in want) and r[0]>.99]
def g(a):
    p,b=a
    with rasterio.open(B+p+b+'.tif') as d:
        c0=round((cx-H-d.transform.c)/10); r0=round((d.transform.f-(cy+H))/10); x=d.read(1,window=Window(c0,r0,2*H//10,2*H//10)); return x,(d.transform.c+c0*10,d.transform.f-r0*10)
J=[(p,b) for p in R for b in ('B04','B03','B02','B08')]
with ThreadPoolExecutor(4) as ex: O=list(ex.map(g,J))
A=np.array([o[0] for o in O]).reshape(len(R),4,2*H//10,2*H//10); print(A.shape,O[0][1],[ (p[-26:],np.percentile(a[0],1),np.percentile(a[1],1),np.median(a[1])) for p,a in zip(R,A)])
np.savez_compressed(D+'stack.npz',A=A,org=np.array(O[0][1]),names=np.array(R))
