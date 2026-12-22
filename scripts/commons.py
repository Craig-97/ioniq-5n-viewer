import re,html,urllib.parse,subprocess,os,time,sys
t=open('html/cmcat.html',errors='ignore').read()
u={}
for a,b in re.findall(r'/wikipedia/commons/thumb/(\w/\w\w)/([^/"\s]*Alcantara[^/"\s]*)/',t):
    n=urllib.parse.unquote(html.unescape(b)); q=urllib.parse.quote(n)
    u[n]=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{a}/{q}/1920px-{q}'
bad=0
for n,x in sorted(u.items()):
    f='commons/'+re.search(r'\((\d+)\)',n)[1]+'.jpg'
    if os.path.exists(f): continue
    r=subprocess.run(['curl','-sSL','--max-time','60','-A','seat-reference-fetch/1.0','-o',f,'-w','%{http_code} %{size_download}',x],capture_output=True,text=True)
    if not r.stdout.startswith('200'):
        os.path.exists(f) and os.remove(f); bad+=1; print(f,r.stdout,r.stderr[:80])
        if bad>=3: print('stop'); break
    time.sleep(1.2)
