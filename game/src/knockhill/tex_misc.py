"""Tiling surface detail (R grass, G gravel, B asphalt; mean 0.5) and the atlas of boards, cladding and trackside faces. All drawn here."""
import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
from scipy.spatial import cKDTree
r=np.random.default_rng(7); N=1024
def norm(x,s=.16): x=(x-x.mean())/x.std(); return np.clip(.5+x*s,0,1)
def gb(x,s): p=int(4*s+2); return cv2.GaussianBlur(np.pad(x,p,mode='wrap').astype(np.float32),(0,0),s)[p:-p,p:-p]
def fn(cells,seed,o=1):
    out=0;a=1.
    for k in range(o):
        m=cells*2**k; q=np.random.default_rng(seed+k).standard_normal((m,m)).astype(np.float32); q=np.pad(q,4,mode='wrap'); s=N/m; b=cv2.resize(q,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); e=int(4*s); out=out+a*b[e:e+N,e:e+N]; a*=.6
    return out/out.std()
def stones(cells,jit=.95,seed=1):
    q=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(cells),np.arange(cells),indexing='ij'),-1).reshape(-1,2); p=(g+.5+(q.random(g.shape)-.5)*jit)/cells; t=cKDTree(p,boxsize=1.0000001); yy,xx=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij'); d,i=t.query(np.stack([yy.ravel(),xx.ravel()],1),k=2,workers=2); d*=cells; e=(d[:,1]-d[:,0]).reshape(N,N); tone=q.random(len(p))[i[:,0]].reshape(N,N); c=p[i[:,0]]; o=np.stack([yy.ravel(),xx.ravel()],1)-c; o=(o+.5)%1-.5; li=((o[:,0]*-.6+o[:,1]*-.7)*cells).reshape(N,N); return e,tone,li
def grass():
    I=np.full((N,N),.30,np.float32); q=r
    for i in range(52000):
        x,y=q.random(2)*N; L=q.uniform(14,42); a=q.normal(-np.pi/2,.75); b=q.normal(0,.5); v=float(np.clip(.28+.5*i/52000+q.normal(0,.13),.05,1)); pts=[]
        for t in(0,.35,.7,1): pts.append((x+np.cos(a+b*t)*L*t,y+np.sin(a+b*t)*L*t))
        pts=np.array(pts)
        for dx in((0,) if 50<x<N-50 else (-N,0,N)):
            for dy in((0,) if 50<y<N-50 else (-N,0,N)): cv2.polylines(I,[np.round((pts+[dx,dy])*8).astype(np.int32)],False,v,1 if i%3 else 2,cv2.LINE_AA,3)
    return norm(I-gb(I,60)*.6+.035*fn(9,2,3),.17)
def gravel():
    e,t,l=stones(120,seed=2); e2,t2,l2=stones(56,seed=3); a=(t*.55+l*.55)*np.clip(e*5,0,1)-.35*(e<.06); big=t2>.80; b=(t2-.45+l2*.8)*np.clip(e2*4,0,1); return norm(np.where(big&(e2>.10),b+.12,a)+.10*fn(10,5,3),.17)
def asphalt():
    e,t,l=stones(200,seed=4); fine=r.standard_normal((N,N)); a=np.clip(e*4,0,1)*(.45+.9*(t-.5)+.35*l)+.10*gb(fine,.7)*2; pale=(t>.93)*np.clip(e*4,0,1)*.7; return norm(a+pale+.12*fn(14,8,3)+.05*fn(5,9,1),.15)
def atlas(path):
    W=1024; A=Image.new('RGB',(W,W),(120,120,120)); d=ImageDraw.Draw(A); F=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if b else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',s)
    UV={}
    def text(box,t,fg,size,stretch=1.,dy=0):
        x0,y0,x1,y1=box; f=F(size); b=d.textbbox((0,0),t,font=f); w,h=b[2]-b[0],b[3]-b[1]; im=Image.new('L',(w+8,h+8),0); ImageDraw.Draw(im).text((4-b[0],4-b[1]),t,font=f,fill=255); w2=min(int((w+8)*stretch),x1-x0-6); im=im.resize((w2,h+8),Image.LANCZOS); A.paste(Image.new('RGB',im.size,fg),(x0+(x1-x0-w2)//2,y0+(y1-y0-h-8)//2+dy),im)
    # belt-covered tyre walls 512 x 64 (black conveyor belt with bolts, scuffs), bare tyres 512 x 64, blue/white painted
    def belt(x,y,base,var,seams=128):
        q=np.random.default_rng(x+y); a=np.full((64,512,3),base,np.float32); a*=1+var*cv2.resize(q.standard_normal((8,24)).astype(np.float32),(512,64),interpolation=cv2.INTER_CUBIC)[...,None]; a*=(1+.05*q.standard_normal((64,512,1))); g=np.linspace(1.12,.72,64)[:,None,None]; a*=g
        for s in range(0,512,seams): a[:,s:s+3]*=.45; a[10:14,s+8:s+12]*=1.9; a[48:52,s+8:s+12]*=1.7
        for _ in range(14): k=q.integers(0,460); yy=q.integers(8,58); a[yy:yy+2,k:k+q.integers(20,50)]*=1.35
        a[54:]+=np.array([26,24,12])*np.linspace(0,1,10)[:,None,None]; A.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),(x,y))
    belt(0,384,(52,52,54),.14); UV['belt']=(0,384,512,448); belt(512,384,(214,214,208),.05); UV['beltw']=(512,384,1024,448)
    a=np.full((64,512,3),14,np.float32); q=np.random.default_rng(3)
    for row in range(3):
        for c in range(-1,9): cx=c*64+32*(row%2)+q.normal(0,3); cy=11+row*21; t=q.uniform(34,58); cv2.ellipse(a,(int(cx+32),int(cy)),(31,10),0,0,360,(t,t,t*1.02),-1,cv2.LINE_AA); cv2.ellipse(a,(int(cx+32),int(cy-3)),(29,5),0,180,360,(t*1.7,)*3,2,cv2.LINE_AA); cv2.ellipse(a,(int(cx+32),int(cy+6)),(30,4),0,0,180,(12,12,12),2,cv2.LINE_AA)
    A.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),(0,448)); UV['tyres']=(0,448,512,512)
    # claddings 256 x 128: sage green box profile, grey, white, dark; roller doors; windows
    def clad(x,y,c,name,w=256,h=128,pitch=8):
        g=np.zeros((h,w,3),np.float32); p=np.arange(w)%pitch; m=np.where(p<pitch*.5,1.04,.92); m=np.where(p==0,.80,m); g[:]=np.array(c)*m[None,:,None]; g*=np.linspace(1.03,.93,h)[:,None,None]; rs=np.random.default_rng(x+y); g*=1+.02*rs.standard_normal((h,w,1)); st=cv2.resize(rs.standard_normal((3,w//3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); g*=(1-.07*np.clip(st,0,2)*np.linspace(1,.25,h)[:,None])[...,None]; g[-10:]*=np.linspace(1,.72,10)[:,None,None]; A.paste(Image.fromarray(np.clip(g,0,255).astype(np.uint8)),(x,y)); UV[name]=(x,y,x+w,y+h)
    clad(0,512,(112,134,112),'green'); clad(256,512,(136,141,140),'grey'); clad(512,512,(206,206,200),'white'); clad(768,512,(60,64,68),'dark')
    # green wall with white windows (offices, race control)
    clad(0,640,(112,134,112),'greenwin')
    for x in(18,76,134,192): d.rectangle((x,678,x+46,728),fill=(236,236,232)); d.rectangle((x+3,681,x+43,725),fill=(58,74,88)); d.polygon([(x+3,681),(x+30,681),(x+8,725),(x+3,725)],fill=(108,128,146)); d.rectangle((x+22,681,x+24,725),fill=(236,236,232))
    clad(256,640,(136,141,140),'doors')
    for x in(268,352,436): d.rectangle((x,662,x+68,767),fill=(182,184,180)); [d.line((x,yy,x+68,yy),fill=(146,148,146)) for yy in range(668,767,6)]; d.rectangle((x-2,660,x+70,662),fill=(70,70,72)) 
    clad(512,640,(190,190,182),'whitewin')
    for x in(530,590,650,710): d.rectangle((x,680,x+40,726),fill=(90,92,94)); d.rectangle((x+2,682,x+38,724),fill=(66,82,96)); d.polygon([(x+2,682),(x+24,682),(x+6,724),(x+2,724)],fill=(120,140,156))
    # glazed control room, 256 x 128
    d.rectangle((768,640,1023,767),fill=(230,230,226)); d.rectangle((768,664,1023,734),fill=(52,66,78)); [d.rectangle((x,660,x+4,738),fill=(236,236,232)) for x in range(768,1024,42)]; d.polygon([(772,664),(900,664),(830,734),(772,734)],fill=(104,126,144)); [d.rectangle((x,660,x+4,738),fill=(236,236,232)) for x in range(768,1024,42)]; UV['glass']=(768,640,1024,768)
    # concrete 256x96, armco steel 256x32.., asphalt roof felt, orange, distance boards, flat colour swatches
    q=np.random.default_rng(9); fine=cv2.GaussianBlur(q.standard_normal((96,256)).astype(np.float32),(0,0),1.1)*2.4; run=cv2.resize(q.standard_normal((2,64)).astype(np.float32),(256,96),interpolation=cv2.INTER_CUBIC); lift=cv2.resize(q.standard_normal((6,3)).astype(np.float32),(256,96),interpolation=cv2.INTER_LINEAR)
    g=np.full((96,256,3),(150,149,143),np.float32); fall=np.linspace(1.,.15,96)[:,None]; g*=(1+.030*fine+.020*lift-.10*np.clip(run,0,2)*fall)[...,None]; g[:5]*=1.10; g[-20:]*=np.linspace(1,.62,20)[:,None,None]; g[-20:]*=1+np.array([.0,.02,-.06])*np.linspace(0,1,20)[:,None,None]; g[:,::128]*=.45; g[:,1::128]*=.7; g[:,2::128]*=1.08; A.paste(Image.fromarray(np.clip(g,0,255).astype(np.uint8)),(0,928)); UV['concrete']=(0,928,256,1024)
    g=np.full((96,128,3),(150,153,156),np.float32)*(1+.05*cv2.resize(q.standard_normal((6,10)).astype(np.float32),(128,96),interpolation=cv2.INTER_CUBIC)[...,None])*(1+.02*q.standard_normal((96,128,1))); A.paste(Image.fromarray(np.clip(g,0,255).astype(np.uint8)),(256,928)); UV['steel']=(256,928,384,1024)
    sw={'orange':(226,96,24),'black':(26,26,28),'roof':(92,96,98),'white':(232,232,228),'red':(176,28,30),'blue':(30,72,160),'yellow':(232,190,26),'brown':(84,68,52),'silver':(170,174,178),'darkglass':(38,46,54),'navy':(24,34,66),'greenp':(58,92,60),'canvas':(214,216,214),'charcoal':(54,56,60),'cream':(214,196,158),'galv':(128,122,112),'olive':(92,92,82)}
    for i,(k,c) in enumerate(sw.items()): x,y=(576+(i%8)*56,928+(i//8)*48) if i<14 else (0+(i-14)*56,362); d.rectangle((x,y,x+55,y+(47 if i<14 else 21)),fill=c); UV['c_'+k]=(x+14,y+12,x+42,y+36) if i<14 else (x+14,y+4,x+42,y+18)
    # olive wall with two white windows, 112 x 48 (medical centre)
    clad(912,976,(134,128,104),'olive',112,48,6)
    for x in(928,982): d.rectangle((x,985,x+28,1003),fill=(236,236,230)); d.rectangle((x+2,987,x+13,1001),fill=(62,72,80)); d.rectangle((x+15,987,x+26,1001),fill=(78,90,100))
    import signs; UV.update(signs.draw(A))
    A.save(path,quality=90,subsampling=0,optimize=True); import json; json.dump(UV,open(path.replace('.jpg','.json'),'w')); return UV
if __name__=='__main__':
    o=sys.argv[1]
    if 'atlas' in sys.argv or len(sys.argv)<3: atlas(o+'/circuit_atlas.jpg')
    if 'detail' in sys.argv or len(sys.argv)<3: Image.fromarray((np.stack([grass(),gravel(),asphalt()],-1)*255).astype(np.uint8)).save(o+'/circuit_detail.jpg',quality=68,subsampling=0,optimize=True)
