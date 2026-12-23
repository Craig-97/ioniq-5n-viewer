"""Contact sheet of views from the car round the lap.  views.py OUT.jpg MODE   (MODE: fwd, back, or JSON of views)"""
import sys,json,subprocess,cv2,numpy as np,os
out,mode=sys.argv[1:3]; d=os.path.dirname(out)+'/v/'; os.makedirs(d,exist_ok=True); W,H=960,540
if mode in('fwd','back'):
    S=[-14,150,262,345,470,590,720,820,1010,1100,1220,1300,1440,1580,1650,1720,1800,1960]
    V={f'{mode}{i:02d}':dict(s=s,fov=62,w=W,h=H,yaw=0 if mode=='fwd' else 180,eye=[0,1.2,0]) for i,s in enumerate(S)}
else: V=json.loads(mode); [v.setdefault('w',W) or v.setdefault('h',H) for v in V.values()]
r=subprocess.run(['node','shots.cjs',d,json.dumps(V)],capture_output=True,text=True,env={**os.environ,'NODE_PATH':'/opt/node-tools/node_modules'}); print('\n'.join(l for l in r.stdout.splitlines() if 'log' in l[:4] or 'rror' in l or 'warn' in l or 'ERR' in l),r.stderr[-500:])
I=[]
for k,v in V.items(): i=cv2.imread(d+k+'.jpg'); cv2.putText(i,f"{k} s={v.get('s')}",(8,20),0,.5,(0,0,0),3); cv2.putText(i,f"{k} s={v.get('s')}",(8,20),0,.5,(255,255,255),1); I.append(i)
c=int(sys.argv[3]) if len(sys.argv)>3 else 3
while len(I)%c: I.append(np.zeros_like(I[0]))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
