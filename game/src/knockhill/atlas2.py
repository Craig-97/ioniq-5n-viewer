"""The atlas of boards and faces at twice the size, with its relief.  atlas2.py OUTDIR
Every mark of tex_misc.atlas() is drawn again at double scale; then tyres, belts, steel and concrete get a height, from which the normals follow. Writes circuit_atlas.jpg and gl_atlasn.jpg (normal x, y, gloss)."""
import sys,types,numpy as np,cv2,inspect,json
import tex_misc as M
from PIL import Image,ImageDraw,ImageFont
OUT=sys.argv[1]; K=2
class D2:
    def __init__(s,im): s.d=ImageDraw.Draw(im); s.on=im.size[0]==2048
    def _c(s,b): 
        if not s.on: return b
        if isinstance(b[0],(tuple,list)): return [(x*K,y*K) for x,y in b]
        return tuple(v*K for v in b)
    def rectangle(s,b,**k): b=s._c(b); b=(b[0],b[1],b[2]+(K-1)*s.on,b[3]+(K-1)*s.on); k['width']=k.get('width',1)*(K if s.on else 1); s.d.rectangle(b,**k)
    def polygon(s,b,**k): s.d.polygon(s._c(b),**k)
    def line(s,b,**k): k['width']=k.get('width',1)*(K if s.on else 1); s.d.line(s._c(b),**k)
    def ellipse(s,b,**k): s.d.ellipse(s._c(b),**k)
    def textbbox(s,*a,**k): return s.d.textbbox(*a,**k)
    def text(s,*a,**k): s.d.text(*a,**k)
class Big(Image.Image): pass
src=inspect.getsource(M.atlas)
src=src.replace("A=Image.new('RGB',(W,W),(120,120,120))","A=Image.new('RGB',(W*2,W*2),(120,120,120)); A_paste=A.paste; paste=lambda im,xy: A_paste(im.resize((im.size[0]*2,im.size[1]*2),Image.BICUBIC),(xy[0]*2,xy[1]*2))").replace('A.paste(Image.new(','A_paste(Image.new(').replace('A.paste(','paste(')
src=src.replace("x0,y0,x1,y1=box; f=F(size)","x0,y0,x1,y1=[v*2 for v in box]; size=size*2; dy=dy*2; f=F(size)").replace("ImageDraw.Draw","D2")
ns=dict(M.__dict__); ns.update(D2=D2); 
import re

exec(src,ns); ns['atlas'](OUT+'/a2_base.jpg')
UV=json.load(open(OUT+'/a2_base.json')); A=cv2.imread(OUT+'/a2_base.jpg')[...,::-1].astype('f4')/255.; H,W=A.shape[:2]; N=np.zeros((H,W,3),'f4'); N[...,:2]=.5; N[...,2]=.25; q=np.random.default_rng(12)
def cell(n): x0,y0,x1,y1=[v*2 for v in UV[n]]; return slice(y0,y1),slice(x0,x1)
def cub(h,w,a,b): return cv2.resize(q.standard_normal((a,b)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
def relief(h,k): gy_,gx_=np.gradient(h.astype('f4')); n=np.stack([-gx_*k,gy_*k,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)          # y up
def put(n,nr,gl): r=cell(n); N[r[0],r[1],0]=.5+.5*nr[...,0]; N[r[0],r[1],1]=.5+.5*nr[...,1]; N[r[0],r[1],2]=gl
# --- bare tyres, laid flat, three high: 6.1 m by 0.95 m
r=cell('tyres'); h,w=128,1024; X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); c=X*10; ci=np.floor(c).astype(int); dx=(c-ci)*2-1; ro=Y*3; ri=np.floor(ro).astype(int); dy=(ro-ri)*2-1; off=q.normal(0,.10,(3,11)); dx=np.clip(dx+off[ri,ci]*.5,-1.15,1.15); inn=np.abs(dx)<.985
cz=np.sqrt(np.clip(1-dx*dx,0,1)); ang=np.arcsin(np.clip(dx,-1,1)); tr=np.clip(np.cos(ang*46),-.1,.35)*(np.abs(dy)<.62); rb=np.clip(np.cos(dy*13),0,1)**3*(np.abs(dy)<.6)          # tread blocks and ribs
n=np.stack([dx*1.0+tr*.10,-np.sign(dy)*np.clip(np.abs(dy)-.45,0,1)**1.5*3.2,cz+.12],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); tone=q.uniform(.032,.075,(3,11))[ri,ci]; ao=np.clip(1-np.abs(dx)**7,0,1)*np.clip(1.08-np.abs(dy)**9,0,1)*(.45+.55*cz)
al=tone*(1-.45*(tr>.1))*(1-.35*rb)*(1+.55*np.clip(-dy,0,1)**3)+.018*np.clip(-dy-.5,0,1); dust=np.clip(cub(h,w,4,40)*.3+.25+.35*Y,0,1); al=al[...,None]*np.array([1,1,1.02])*(1-dust[...,None]*.4)+np.array([.105,.090,.066])*dust[...,None]*.33; al=al*np.where(inn,ao,.10)[...,None]; A[r]=np.clip(al,0,1)**(1/2.2); put('tyres',n,.22)
# --- conveyor belt bolted over the tyres: panels 1.5 m wide, it bellies out between the bolts
for name,base in(('belt',(.030,.030,.031)),('beltw',(.56,.55,.51))):
    r=cell(name); p=(X*4)%1; hb=6*np.sin(np.pi*p)**.5*np.sin(np.pi*np.clip(Y,0,1))**.5+cub(h,w,4,26)*1.6+cub(h,w,9,90)*.45; seam=np.minimum(p,1-p)<.008; hb-=4*(np.minimum(p,1-p)<.012); bolt=np.zeros((h,w),'f4')
    for k in range(4):
        for fx in(.06,.35,.65,.94):
            for fy in(.14,.82): cv2.circle(bolt,(int((k+fx)/4*w),int(fy*h)),4,1.,-1,cv2.LINE_AA)
    n=relief(cv2.GaussianBlur(hb+bolt*3,(0,0),.8),.16); g=cub(h,w,6,60); a=np.array(base,'f4')*(1+.16*g+.10*cub(h,w,20,240)*(name=='belt'))[...,None]; a=a*(1-bolt[...,None])+np.array([.20,.19,.18])*bolt[...,None]
    for _ in range(46 if name=='belt' else 22): x0=q.integers(0,w-90); y0=q.integers(8,h-10); cv2.line(a,(int(x0),int(y0)),(int(x0+q.integers(20,150)),int(np.clip(y0+q.normal(0,5),2,h-3))),[float(v) for v in(np.array([.085,.08,.075]) if name=='belt' else np.array([.10,.10,.10]))*q.uniform(.5,1.1)],1,cv2.LINE_AA)
    m=np.clip((Y-.52+.12*g)*2.1,0,1)**1.4*.72; a=a*(1-m[...,None])+np.array([.135,.112,.078])*m[...,None]; st=np.clip(cub(h,w,3,200),0,2)*.10*(1-Y); a*=(1-st*.8)[...,None]; a[seam]*=.25; A[r]=np.clip(a,0,1)**(1/2.2); put(name,n,.30)
# --- printed boards: vinyl, slightly wavy, dirt thrown up from below where they stand low, rain streaks
import signs
for name in signs.SIGN:
    r=cell(name); hh,ww=A[r].shape[:2]; low=name in('strath','john','red0','red1','ents','marker'); y=((np.arange(hh)+.5)/hh)[:,None]; wav=cub(hh,ww,3,max(6,ww//70))*(1.5 if low else .8)+cub(hh,ww,6,60)*.3; g=cub(hh,ww,6,60); fine=cub(hh,ww,30,300); a=A[r]**2.2; m=(np.clip((y-.70+.14*g+.05*fine)*2.,0,1)**1.6*.26 if low else np.clip(y-.8,0,1)*.4)+np.clip(g*.04+fine*.025,0,.16); st=np.clip(cub(hh,ww,2,150)*.07*(1-y*.5),0,.2)
    a=a*(1-m[...,None])*(1-st[...,None])+np.array([.125,.105,.075])*m[...,None]; A[r]=np.clip(a,0,1)**(1/2.2); put(name,relief(wav,.10),.55)
# --- coverings: painted wall, sheets over the tyres, wood
for name,kk in(('turq',.10),('blue',.16),('tarp',.17),('sheet',.14),('wood',.16),('timber',.20),('cream',.30)):
    a,hh,gl=signs.cover(name,2); r=cell(name); m=1.2*(np.random.default_rng(3).standard_normal(a.shape[:2])*.008); A[r]=np.clip(a+m[...,None],0,1); put(name,relief(cv2.GaussianBlur(hh.astype('f4'),(0,0),.8),kk),gl)
# --- cladding: height from the drawn ribs; steel, concrete
for name in('green','grey','white','dark','greenwin','doors','whitewin','glass','olive'):
    r=cell(name); L=cv2.GaussianBlur(A[r].mean(-1),(0,0),1.); L=L-cv2.GaussianBlur(L,(0,0),9); put(name,relief(L,9. if name!='glass' else 0.),.42 if name!='glass' else .92); hh,ww=L.shape; y=((np.arange(hh)+.5)/hh)[:,None]; st=np.clip(cub(hh,ww,3,90),0,2)*.13*(1-.6*y)+np.clip(cub(hh,ww,8,8)*.05,0,1); A[r]=A[r]*(1-st[...,None])
for name,k,gl in(('concrete',2.6,.18),('steel',1.2,.62)):
    r=cell(name); hh,ww=A[r].shape[:2]; f=cv2.GaussianBlur(q.standard_normal((hh,ww)).astype('f4'),(0,0),1.3)*2.2+cub(hh,ww,14,38)*.5; put(name,relief(f,.10*k),gl+.05*cub(hh,ww,6,10)); A[r]=np.clip(A[r]*(1+.05*f)[...,None],0,1)
for name in UV:
    if name[:2]=='c_': r=cell(name); N[r[0],r[1],2]=.86 if 'glass' in name else .62 if name in('c_silver','c_white','c_black','c_red','c_blue','c_navy') else .3
# worn kerb paint: tarmac shows through, black streaks of rubber, dust
for name in('c_kred','c_kwhite'):
    x0,y0,x1,y1=[v*2 for v in UV[name]]; r=(slice(y0-6,y1+6),slice(x0-6,x1+6)); hh,ww=A[r].shape[:2]; a=A[r]**2.2; g=cub(hh,ww,5,6)*.5+cub(hh,ww,14,16)*.35; fine=q.standard_normal((hh,ww)); wo=np.clip(g*.9+fine*.16-.42,0,1)*.95; ru=np.clip(cub(hh,ww,9,3)*.6-.35,0,1)*.6
    a=a*(1+.10*g+.05*fine)[...,None]*(1-wo[...,None])+np.array([.075,.072,.068])*wo[...,None]; a=a*(1-ru[...,None])+np.array([.03,.03,.03])*ru[...,None]; A[r]=np.clip(a,0,1)**(1/2.2); N[r[0],r[1],:]=np.dstack([.5+.5*relief(cv2.GaussianBlur(fine.astype('f4'),(0,0),1.),.35)[...,:2],np.full((hh,ww),.10)])
import pit_atlas
_a,_n,_c=pit_atlas.page(); A=np.concatenate([A,_a]); N=np.concatenate([N,_n]); UV.update(_c); import bld_atlas; _a,_n,_c=bld_atlas.page(); A=np.concatenate([A,_a]); N=np.concatenate([N,_n]); UV.update(_c); UV['_h']=[0,0,0,2048+bld_atlas.HU]; json.dump(UV,open(OUT+'/circuit_atlas.json','w'))          # second page: pit lane and garages
jp=[1,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444,cv2.IMWRITE_JPEG_OPTIMIZE,1]
cv2.imwrite(OUT+'/circuit_atlas.jpg',(np.clip(A,0,1)[...,::-1]*255+.5).astype(np.uint8),jp); jp[1]=84; cv2.imwrite(OUT+'/gl_atlasn.jpg',(np.clip(N,0,1)[...,::-1]*255+.5).astype(np.uint8),jp); cv2.imwrite(OUT+'/v3.jpg',(np.clip(np.concatenate([A[1500:,:1100],N[1500:,:1100]],1),0,1)[...,::-1]*255).astype(np.uint8))
