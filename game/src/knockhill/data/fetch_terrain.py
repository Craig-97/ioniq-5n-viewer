"""Terrain Tiles (AWS open data, terrarium PNG) round the circuit.  usage: fetch_terrain.py $KH/terr"""
import math,subprocess,os,sys
out=sys.argv[1]
def t(lat,lon,z): n=2**z; return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def get(z,x,y):
    o=f'{out}/{z}_{x}_{y}.png'
    if not os.path.exists(o): subprocess.run(['curl','-sS','-f','-o',o,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png'])
lat,lon=56.1311,-3.5075
for z,km in ((15,2.2),(13,7),(11,45)):
    d=km*1000; dl=d/111320; dn=d/(111320*math.cos(math.radians(lat)))
    x0,y0=t(lat+dl,lon-dn,z); x1,y1=t(lat-dl,lon+dn,z); c=0
    for x in range(int(x0),int(x1)+1):
        for y in range(int(y0),int(y1)+1): get(z,x,y); c+=1
    print(z,int(x0),int(x1),int(y0),int(y1),c,flush=True)
