import re,hashlib,urllib.parse,subprocess,sys,os,time,html
W=sys.argv[1]; names=set()
for f in sys.argv[3:]:
    for m in re.findall(r'href="/wiki/File:([^"]*)"',open(f,encoding='utf8').read()): names.add(urllib.parse.unquote(html.unescape(m)))
out=sys.argv[2]; os.makedirs(out,exist_ok=True)
for n in sorted(names):
    if n.lower().endswith(('.svg','.webm','.ogv')): continue
    h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n)
    u=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{W}px-{q}'+('.jpg' if n.lower().endswith(('.tif','.tiff')) else '')
    o=f'{out}/{h[:8]}.jpg'
    if os.path.exists(o): continue
    r=subprocess.run(['curl','-sS','-A','track-builder/1.0','-o',o,'-w','%{http_code}',u],capture_output=True,text=True).stdout
    if open(o,'rb').read(2)!=b'\xff\xd8': os.remove(o)
    print(r,h[:8],n,flush=True); time.sleep(2.2 if r=="200" else 6)
