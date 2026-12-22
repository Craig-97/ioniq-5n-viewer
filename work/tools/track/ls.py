import urllib.request,urllib.parse,re,sys,concurrent.futures as cf
B='https://srsp-open-data.s3.eu-west-2.amazonaws.com/?list-type=2&max-keys=1000&prefix='
def ls(p,d='&delimiter=/',cap=60):
    out=[];k=[];t=''
    for _ in range(cap):
        x=urllib.request.urlopen(B+urllib.parse.quote(p)+d+t,timeout=30).read().decode()
        out+=re.findall(r'<CommonPrefixes><Prefix>([^<]+)',x); k+=re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)',x)
        m=re.search(r'<NextContinuationToken>([^<]+)',x)
        if not m: break
        t='&continuation-token='+urllib.parse.quote(m.group(1))
    return out,k
def walk(p,depth):
    a,_=ls(p,cap=1); 
    if not a or depth==0: return [p]
    return [r for q in a for r in walk(q,depth-1)]
leaf=[]
a,_=ls('lidar/'); print([q[6:] for q in a])
with cf.ThreadPoolExecutor(8) as ex: leaf=[r for L in ex.map(lambda q:walk(q,5),a) for r in L]
print(len(leaf)); 
def probe(p):
    r=[]
    for t in ('NT09','NT0593','NT0693','NT0594','NT0694'):
        _,k=ls(p+t,'',2); r+=k
    return p,sorted(set(r))
with cf.ThreadPoolExecutor(8) as ex:
    for p,r in ex.map(probe,leaf):
        if r: print(p,len(r)); [print('   ',a[len(p):],int(b)//1000,'kB') for a,b in r[:12]]
