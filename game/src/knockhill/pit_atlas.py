"""Second page of the atlas: garages, pit wall, workshop furniture, vehicles.  Everything is drawn here, nothing is cut from a picture.  Used by atlas2.py: page() -> colour, normal (x, y, gloss) as float arrays of 2048 x 2048, and the cells.
Cell sizes are in the atlas' own units (1024 to the width; two points to a unit), rows from y = 1024 down."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S=2; W=H=1024*S
Fd='/usr/share/fonts/opentype/inter/InterDisplay-'; FT={'b':Fd+'Bold.otf','x':Fd+'Black.otf','xi':Fd+'BlackItalic.otf','m':Fd+'Medium.otf','sb':Fd+'SemiBold.otf','bi':Fd+'BoldItalic.otf','r':Fd+'Regular.otf','round':'/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf','ser':'/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf'}
# name: x, y, w, h in units on this page
CELL={'fas_logo':(0,0,512,136),'fas_bc':(512,0,512,136),'fas_sw':(0,136,512,136),'fas_plain':(512,136,512,136),
 'shutter':(0,272,256,128),'osb':(256,272,256,128),'ribin':(512,272,256,128),'soffit':(768,272,256,128),
 'bluewall':(0,400,256,96),'galvrib':(256,400,256,96),'rooftin':(512,400,256,96),'epoxy':(768,400,256,96),
 'chest':(0,496,128,128),'pegs':(128,496,192,128),'tyreside':(320,496,128,128),'tread':(448,496,64,128),'steelin':(512,496,128,128),'bench':(640,496,128,64),'socket':(640,560,64,64),'breaker':(704,560,64,64),'crate':(768,496,128,64),'mat':(768,560,128,64),'extsign':(896,496,64,64),'nosmoke':(960,496,64,64),'exitgreen':(896,560,128,32),'firepoint':(896,592,32,32),'clock':(928,592,32,32),'poster':(960,592,64,32),
 'sixty':(0,624,64,64),'pitlim':(64,624,128,64),'pitexit':(192,624,128,64),'num1':(320,624,32,32),'num2':(352,624,32,32),'num3':(384,624,32,32),'num4':(320,656,32,32),'num5':(352,656,32,32),'num6':(384,656,32,32),'lamp_g':(416,624,32,32),'lamp_r':(448,624,32,32),'lamp_off':(480,624,32,32),'tube':(416,656,96,16),'skyin':(416,672,96,16),
 'jclark2':(512,624,192,64),'paddockA':(704,624,160,64),'evsign':(864,624,64,64),'speed5':(928,624,96,64),
 'van':(0,688,320,120),'vanfront':(320,688,120,120),'vanrear':(440,688,120,120),'kartcentre':(560,688,232,48),'kinnairds':(560,736,232,48),'welcome':(792,688,132,96),'closed':(924,688,100,48),'cafe':(924,736,100,48),
 'trailer':(0,808,512,120),'trailerrear':(512,808,96,120),'awning':(608,808,160,120),'marquee':(768,808,256,120),
 'cabin':(0,928,192,96),'rust':(192,928,192,96),'gwall':(384,928,192,96),'steps':(576,928,96,96),'wheel':(672,928,96,96),'glassd':(768,928,64,48),'rubberb':(768,976,64,48),'cable':(832,928,32,48),'yellowp':(832,976,32,48),'redp':(864,928,32,48),'bluep':(864,976,32,48),'whitep':(896,928,32,48),'greyp':(896,976,32,48),'greenp2':(928,928,32,48),'orangep':(928,976,32,48),'blackp':(960,928,32,48),'alu':(960,976,32,48),'chrome':(992,928,32,48),'wood2':(992,976,32,48)}
_n=[0]
def rng(): _n[0]+=1; return np.random.default_rng(900+_n[0])
def cub(h,w,ny,nx,o=1):
    r=rng(); a=0; k=1.
    for i in range(o): m,n=max(2,ny*2**i),max(2,nx*2**i); a=a+k*cv2.resize(r.standard_normal((m,n)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC); k*=.55
    return a/(np.std(a)+1e-6)
def relief(hh,k): gx=cv2.Sobel(hh.astype('f4'),cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hh.astype('f4'),cv2.CV_32F,0,1,ksize=3)/8; n=np.stack([-gx*k,gy*k],-1); l=np.sqrt(1+(n**2).sum(-1,keepdims=True)); return n/l
def txt(im,xy,t,f,size,fg,anchor='lm',shear=0,stroke=0,sf=None):
    F=ImageFont.truetype(FT[f],int(size)); d=ImageDraw.Draw(im)
    if not shear: d.text(xy,t,font=F,fill=fg,anchor=anchor,stroke_width=stroke,stroke_fill=sf); return d.textlength(t,font=F)
    b=F.getbbox(t,stroke_width=stroke); w,h=b[2]-b[0]+8,b[3]-b[1]+8; p=int(abs(shear)*h)+4; g=Image.new('RGBA',(w+2*p,h),(0,0,0,0)); ImageDraw.Draw(g).text((p-b[0]+4,4-b[1]),t,font=F,fill=fg,stroke_width=stroke,stroke_fill=sf); g=g.transform(g.size,Image.AFFINE,(1,shear,-shear*h/2,0,1,0),Image.BICUBIC); im.paste(g,(int(xy[0]-(g.size[0]/2 if anchor[0]=='m' else p)),int(xy[1]-h/2)),g); return w
def page():
    A=np.full((H,W,3),.5,'f4'); N=np.zeros((H,W,3),'f4'); N[...,2]=.3
    def put(n,a,hh=None,k=.2,gl=.3):
        """a: 0..255 or 0..1 colours (display values), hh: relief in points"""
        x,y,w,h=[v*S for v in CELL[n]]; a=np.asarray(a,'f4'); a=a/255. if a.max()>1.5 else a
        if a.shape[:2]!=(h,w): a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); hh=None if hh is None else cv2.resize(hh.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)
        A[y:y+h,x:x+w]=np.clip(a,0,1); N[y:y+h,x:x+w,:2]=0 if hh is None else relief(hh,k); N[y:y+h,x:x+w,2]=gl
    def size(n): return CELL[n][3]*S,CELL[n][2]*S
    def grime(a,amt=.12,foot=.25):
        h,w=a.shape[:2]; y=((np.arange(h)+.5)/h)[:,None]; g=cub(h,w,6,max(6,w//60),2); st=np.clip(cub(h,w,2,w//8),0,2); f=1-amt*np.clip(.35+.4*g,0,1)-amt*.5*st*(1-.5*y); m=np.clip((y-.80+.05*g)*4,0,1)*foot; return a*f[...,None]*(1-m[...,None])+np.array([.36,.32,.26])*m[...,None]*.8
    # ---- fascia: dark anthracite boards 9.25 x 2.45 m, joints every 2.3 m, lettering as in the August 2026 still
    def fascia(n):
        h,w=[3*v for v in size(n)]; im=Image.new('RGB',(w,h),(43,49,53)); d=ImageDraw.Draw(im)
        if n=='fas_bc':
            cx,cy,R=w*.135,h*.50,h*.30
            for r,c in((1.,(232,234,235)),(.74,(43,49,53)),(.52,(232,234,235)),(.26,(43,49,53))): d.ellipse((cx-R*r,cy-R*r,cx+R*r,cy+R*r),fill=c)
            l=txt(im,(w*.245,h*.47),'blackcircles.com','b',h*.36,(236,238,238)); txt(im,(w*.245+l,h*.76),'click & fit® tyres','m',h*.15,(214,217,218),'rm')
        if n=='fas_sw': l=txt(im,(w*.055,h*.40),'THE SIMPLE WAY TO ','x',h*.178,(112,178,52)); txt(im,(w*.055+l,h*.40),'BUY NEW TYRES','x',h*.178,(236,238,238))
        if n in('fas_logo',):
            for i in range(9): x=w*(.05+.034*i); d.polygon([(x,h*.34),(x+w*.013,h*.34),(x+w*.028,h*.50),(x+w*.013,h*.66),(x,h*.66),(x+w*.015,h*.50)],fill=(112,178,52))
            for i in range(9): x=w*(.95-.034*i); d.polygon([(x,h*.34),(x-w*.013,h*.34),(x-w*.028,h*.50),(x-w*.013,h*.66),(x,h*.66),(x-w*.015,h*.50)],fill=(112,178,52))
            badge(im,(w*.5,h*.5),h*.72)
        h,w=size(n); a=np.asarray(im.resize((w,h),Image.LANCZOS),'f4')/255.; X=np.arange(w)[None]; hh=np.zeros((h,w),'f4')+cub(h,w,2,9)*2.2
        for q in range(1,4): e=np.abs(X-w*q/4); a[:,int(w*q/4)-1:int(w*q/4)+1]*=.55; hh=hh-3*(e<2)
        for x in np.linspace(12,w-12,17): [cv2.circle(a,(int(x),int(y)),3,(.33,.35,.36),-1,cv2.LINE_AA) for y in(9,h-9)]
        put(n,grime(a,.13,.06),hh,.10,.50)
    def badge(im,c,h):
        """the circuit's own badge: black plate, yellow field with KNOCKHILL in red italics, chequered top, white script line"""
        w=h*2.35; x,y=c; d=ImageDraw.Draw(im); d.rounded_rectangle((x-w*.5,y-h*.42,x+w*.5,y+h*.46),radius=h*.16,fill=(16,16,18),outline=(240,240,240),width=int(h*.03))
        for i in range(12):
            for j in range(2):
                if (i+j)%2==0: q=x-w*.30+i*w*.05; d.polygon([(q+h*.04,y-h*.40+j*h*.085),(q+w*.05+h*.04,y-h*.40+j*h*.085),(q+w*.05,y-h*.315+j*h*.085),(q,y-h*.315+j*h*.085)],fill=(245,245,245))
        d.rounded_rectangle((x-w*.465,y-h*.20,x+w*.465,y+h*.20),radius=h*.09,fill=(250,205,20)); f=h*.30
        while ImageFont.truetype(FT['xi'],int(f)).getlength('KNOCKHILL')>w*.86: f*=.97
        txt(im,(x,y),'KNOCKHILL','xi',f,(206,22,30),'mm',stroke=max(1,int(h*.012)),sf=(16,16,18)); txt(im,(x,y+h*.325),'Racing Circuit','ser',h*.18,(250,250,250),'mm')
    for n in('fas_logo','fas_bc','fas_sw','fas_plain'): fascia(n)
    # ---- roller shutter: 4.6 x 2.3 m, curved slats of 75 mm, dented and dusty galvanised steel
    h,w=size('shutter'); y=np.arange(h)[:,None]; p=h/30.; t=(y%p)/p; c=np.sin(np.pi*t)**.6; a=np.array([.60,.62,.63])*(.72+.30*c)[...,None]*np.ones((h,w,1)); a[(t<.10)[:,0]]*=.55; a*=(1+.05*cub(h,w,30,5)+.04*cub(h,w,5,7,3))[...,None]; put('shutter',grime(a,.16,.10),c*3.2+cub(h,w,3,8)*1.5,.55,.42)
    # ---- oriented strand board, 2 sheets of 2.44 x 1.22 m side by side in height: flakes in all directions, joints, screws
    h,w=size('osb'); r=rng(); a=np.full((h,w,3),(.60,.47,.31),'f4'); hh=np.zeros((h,w),'f4')
    for i in range(24000):
        x,yy=r.uniform(-20,w+20),r.uniform(-20,h+20); an=r.normal(0,.9); l=r.uniform(6,16); wd=r.uniform(1.6,4); c=np.array([.60,.47,.31])*r.uniform(.80,1.16)*np.array([1,r.uniform(.94,1.04),r.uniform(.82,1.1)]); u=np.array([np.cos(an),np.sin(an)]); v=np.array([-u[1],u[0]]); q=np.array([[x,yy]])+np.array([u*l+v*wd,u*l-v*wd*.6,-u*l-v*wd,-u*l+v*wd*.7])*.5; q=np.round(q*8).astype(np.int32); cv2.fillPoly(a,[q],c.tolist(),cv2.LINE_AA,3); cv2.fillPoly(hh,[q],float(r.uniform(0,2)),cv2.LINE_AA,3)
    a[h//2-1:h//2+1]*=.35; a[:,w-2:]*=.35; a[:,:1]*=.35
    for x in np.linspace(14,w-14,9): [cv2.circle(a,(int(x),int(v)),2,(.25,.24,.22),-1,cv2.LINE_AA) for v in(10,h*.25,h*.5-9,h*.5+9,h*.75,h-10)]
    put('osb',grime(a*1.12,.18,.22),hh,.35,.16)
    # ---- inside of the cladding and the roof: grey-green trapezoid sheet, seen in shade
    def ribs(n,col,pitch,amp,gl=.35,g=(.12,.2),flat=.55):
        h,w=size(n); x=np.arange(w)[None]; t=(x%pitch)/pitch; c=np.clip(np.minimum(t,1-t)/(.5-flat/2)*1.6,0,1)*np.ones((h,1)); a=np.array(col)*(.86+.14*c+.02*cub(h,w,8,20))[...,None]; e=np.minimum(np.abs(t-.06),np.abs(t-.94))<.03; a=np.where(np.broadcast_to(e,(h,w))[...,None],a*.72,a); put(n,grime(a,*g),c*amp,.5,gl)
    ribs('ribin',(.60,.64,.62),32,5.); ribs('soffit',(.62,.65,.65),40,5.,g=(.10,0)); ribs('galvrib',(.62,.65,.66),21,4.,.45,(.14,.2)); ribs('rooftin',(.70,.72,.72),30,5.,.5,(.16,0)); ribs('gwall',(.27,.40,.31),24,4.,.45,(.12,.25))
    # ---- the pit side of the wall: blue painted boards with posts, scuffed; 4.8 x 1.05 m
    h,w=size('bluewall'); a=np.full((h,w,3),(.075,.27,.55),'f4')*(1+.05*cub(h,w,4,14,3))[...,None]; r=rng(); hh=np.zeros((h,w),'f4')
    for q in range(4): x=int(w*q/4); a[:,x:x+3]*=.35; hh[:,x:x+3]-=3
    for v in(int(h*.33),int(h*.66)): a[v:v+2]*=.5; hh[v:v+2]-=2
    for _ in range(34): x0=r.integers(0,w-60); y0=r.integers(int(h*.2),h-8); cv2.line(a,(int(x0),int(y0)),(int(x0+r.integers(10,120)),int(y0+r.normal(0,4))),[(.05,.05,.055),(.45,.55,.68),(.02,.10,.24)][r.integers(3)],1,cv2.LINE_AA)
    for _ in range(22): cv2.circle(a,(int(r.integers(0,w)),int(r.integers(0,h))),int(r.integers(1,3)),(.40,.42,.42),-1,cv2.LINE_AA)
    put('bluewall',grime(a,.2,.4),hh,.5,.5)
    h,w=size('epoxy'); a=np.full((h,w,3),(.55,.57,.58),'f4')*(1+.03*cub(h,w,10,30,3))[...,None]; put('epoxy',a,None,0,.75)
    # ---- tool chest 0.7 m wide, seven drawers with full-width handles; red
    h,w=size('chest'); im=Image.new('RGB',(w,h),(150,18,20)); d=ImageDraw.Draw(im); ys=[.03,.14,.25,.36,.47,.62,.77,.97]; hh=np.zeros((h,w),'f4')
    for a0,b0 in zip(ys[:-1],ys[1:]):
        y0,y1=int(a0*h),int(b0*h); d.rectangle((8,y0+2,w-9,y1-2),fill=(172,22,24),outline=(70,8,10)); d.rectangle((12,y0+5,w-13,y0+13),fill=(176,178,180)); d.line((12,y0+13,w-13,y0+13),fill=(60,60,62),width=2); hh[y0+2:y1-2,8:w-9]=4; hh[y0+5:y0+13,12:w-13]=9
    txt(im,(w/2,h*.70),'WORKSHOP','xi',22,(238,238,238),'mm'); put('chest',grime(np.asarray(im,'f4')/255,.10,.05),hh,.35,.72)
    # ---- tools on a perforated panel, 1.8 x 1.2 m
    h,w=size('pegs'); im=Image.new('RGB',(w,h),(58,76,104)); d=ImageDraw.Draw(im)
    for x in range(8,w,14): [d.rectangle((x,v,x+4,v+4),fill=(28,38,54)) for v in range(8,h,14)]
    r=rng(); st=(196,199,202)
    for i in range(12): x=22+i*17; l=50+i*7; d.line((x,20,x,20+l),fill=st,width=5); d.ellipse((x-7,12,x+7,26),fill=st); d.ellipse((x-3,15,x+3,22),fill=(58,76,104)); d.ellipse((x-6,14+l,x+6,27+l),fill=st)
    for i,c in enumerate([(200,30,30),(200,30,30),(24,24,26),(24,24,26),(230,180,20),(230,180,20),(30,90,180)]): x=248+i*18; d.rounded_rectangle((x-6,16,x+6,56),4,fill=c); d.line((x,56,x,108+i*4),fill=st,width=4)
    for i in range(3): y0=160+i*28; d.line((20,y0,150+i*20,y0),fill=st,width=9); d.rectangle((10,y0-9,34,y0+9),fill=(60,60,64)); d.rounded_rectangle((110+i*20,y0-8,160+i*20,y0+8),5,fill=(24,24,26))
    d.arc((215,130,295,210),0,360,fill=(230,120,20),width=11); d.arc((222,137,288,203),0,360,fill=(200,95,10),width=5); d.line((330,140,330,236),fill=(150,100,50),width=9); d.rectangle((312,130,350,156),fill=(70,70,74)); d.line((362,140,362,230),fill=(210,40,30),width=8); d.rectangle((350,132,374,150),fill=(70,70,74))
    put('pegs',grime(np.asarray(im,'f4')/255,.08,0),None,0,.45)
    # ---- slick on a dark ten-spoke wheel from the side; the tread
    def wheel(n,slick,rim=(70,72,76),bg=(20,20,21),txt_=1):
        h,w=size(n); K=2; im=Image.new('RGB',(w*K,h*K),bg); d=ImageDraw.Draw(im); cx,cy,R=w*K/2,h*K/2,w*K/2-1; e=lambda q,c,**k:d.ellipse((cx-R*q,cy-R*q,cx+R*q,cy+R*q),fill=c,**k); e(1,(26,26,27)); e(.97,(34,34,35)); e(.80,(28,28,29)); e(.735,(16,16,17)); e(.71,rim); e(.655,(15,15,16))
        for i in range(10):
            t=i*2*np.pi/10; u=np.array([np.cos(t),np.sin(t)]); v=np.array([-u[1],u[0]]); q=[u*.14+v*.055,u*.67+v*.035,u*.67-v*.035,u*.14-v*.055]; d.polygon([(cx+a[0]*R,cy+a[1]*R) for a in q],fill=tuple(int(c*(1.1+.22*np.sin(t+4))) for c in rim))
        e(.17,tuple(int(c*.9) for c in rim)); e(.095,(24,24,26)); [d.ellipse((cx+np.cos(t)*R*.13-5,cy+np.sin(t)*R*.13-5,cx+np.cos(t)*R*.13+5,cy+np.sin(t)*R*.13+5),fill=(150,152,155)) for t in np.arange(5)*2*np.pi/5+.3]
        if txt_:
            for t0,s in((-np.pi/2,'GOODYEAR'),(np.pi/2,'EAGLE')):
                F=ImageFont.truetype(FT['xi'],int(R*.12)); st=.115
                for k,ch in enumerate(s): t=t0+(k-(len(s)-1)/2)*st; g=Image.new('L',(60,60),0); ImageDraw.Draw(g).text((30,30),ch,font=F,fill=255,anchor='mm'); g=g.rotate(-np.degrees(t)-90,Image.BICUBIC); im.paste((236,206,40),(int(cx+np.cos(t)*R*.885-30),int(cy+np.sin(t)*R*.885-30)),g)
        put(n,cv2.resize(np.asarray(im,'f4'),(w,h),interpolation=cv2.INTER_AREA),None,0,.35)
    wheel('tyreside',1); wheel('wheel',0,(128,131,136),(20,20,21),0)
    h,w=size('tread'); a=np.full((h,w,3),(.105,.105,.108),'f4')*(1+.06*cub(h,w,20,60,2))[...,None]; put('tread',a,cub(h,w,40,40),.2,.25)
    h,w=size('steelin'); a=np.full((h,w,3),(.27,.33,.30),'f4')*(1+.05*cub(h,w,6,6,3))[...,None]; put('steelin',grime(a,.15,0),None,0,.45)
    h,w=size('bench'); im=Image.new('RGB',(w,h),(150,122,84)); a=np.asarray(im,'f4')/255*(1+.10*cub(h,w,40,3,2)+.05*cub(h,w,5,9))[...,None]; a[:,::w//2]*=.6; r=rng(); [cv2.circle(a,(int(r.integers(w)),int(r.integers(h))),int(r.integers(3,14)),(.42,.33,.22),-1,cv2.LINE_AA) for _ in range(9)]; put('bench',cv2.GaussianBlur(a,(0,0),.7),cub(h,w,40,3),.2,.35)
    # ---- sockets: red 32 A three-phase and blue 16 A inlets above a double 13 A socket
    h,w=size('socket'); im=Image.new('RGB',(w,h),(206,208,206)); d=ImageDraw.Draw(im); d.rectangle((2,2,w-3,h-3),outline=(120,122,122),width=3)
    for x,c in((36,(196,24,26)),(92,(30,80,180))): d.ellipse((x-24,14,x+24,62),fill=tuple(int(v*.7) for v in c)); d.ellipse((x-20,18,x+20,58),fill=c); d.rectangle((x-20,14,x+20,24),fill=tuple(int(v*.85) for v in c))
    d.rounded_rectangle((18,78,110,116),5,fill=(246,246,244),outline=(150,150,150)); [(d.rectangle((x-3,84,x+3,92),fill=(20,20,20)),d.rectangle((x-13,100,x-6,104),fill=(20,20,20)),d.rectangle((x+6,100,x+13,104),fill=(20,20,20))) for x in(40,88)]; put('socket',np.asarray(im),None,0,.55)
    h,w=size('breaker'); im=Image.new('RGB',(w,h),(196,199,200)); d=ImageDraw.Draw(im); d.rectangle((3,3,w-4,h-4),outline=(110,112,114),width=3); d.rectangle((16,40,w-17,78),fill=(40,42,46)); [d.rectangle((20+i*12,46,29+i*12,72),fill=(228,228,226)) for i in range(8)]; [d.rectangle((23+i*12,50,26+i*12,60),fill=(30,30,34)) for i in range(8)]; d.polygon([(w-34,96),(w-20,118),(w-48,118)],fill=(250,210,20),outline=(20,20,20)); put('breaker',np.asarray(im),None,0,.5)
    h,w=size('crate'); im=Image.new('RGB',(w,h),(28,30,34)); d=ImageDraw.Draw(im); d.rectangle((0,0,w-1,10),fill=(168,171,174)); d.rectangle((0,h-11,w-1,h-1),fill=(168,171,174)); [d.rectangle((x,0,x+9,h-1),fill=(168,171,174)) for x in(0,w-10)]; [d.rectangle((x-13,h*.40,x+13,h*.66),fill=(150,153,156),outline=(60,60,62)) for x in(w*.27,w*.73)]; put('crate',grime(np.asarray(im,'f4')/255,.1,0),None,0,.5)
    h,w=size('mat'); a=np.full((h,w,3),(.105,.11,.12),'f4')*(1+.10*rng().standard_normal((h,w)).astype('f4')*.6)[...,None]; a[:8]=a[-8:]=(.05,.20,.44); put('mat',a,None,0,.12)
    # ---- small signs
    def sign(n,bg,f,gl=.55): h,w=size(n); im=Image.new('RGB',(w,h),bg); f(im,ImageDraw.Draw(im),w,h); put(n,grime(np.asarray(im,'f4')/255,.05,0),None,0,gl)
    def ext(im,d,w,h): d.rectangle((5,5,w-6,h-6),outline=(250,250,250),width=3); d.rounded_rectangle((46,40,72,112),6,fill=(250,250,250)); d.rectangle((52,28,66,40),fill=(250,250,250)); d.line((66,34,90,48,86,80),fill=(250,250,250),width=6)
    sign('extsign',(196,20,24),ext)
    def nos(im,d,w,h): d.rectangle((38,60,82,72),fill=(20,20,20)); d.rectangle((84,60,90,72),fill=(200,90,20)); d.ellipse((18,14,110,106),outline=(200,20,24),width=11); d.line((34,30,94,90),fill=(200,20,24),width=11); txt(im,(w/2,117),'NO SMOKING','b',13,(20,20,20),'mm')
    sign('nosmoke',(248,248,246),nos)
    def ex(im,d,w,h): txt(im,(w*.69,h/2),'Fire exit','b',34,(250,250,250),'mm'); d.rectangle((22,12,48,52),outline=(250,250,250),width=4); d.polygon([(56,24),(76,24),(76,14),(92,32),(76,50),(76,40),(56,40)],fill=(250,250,250))
    sign('exitgreen',(0,120,72),ex); sign('firepoint',(200,22,26),lambda im,d,w,h:(txt(im,(w/2,h*.36),'FIRE','x',22,(255,255,255),'mm'),txt(im,(w/2,h*.70),'POINT','x',18,(255,255,255),'mm')))
    def clk(im,d,w,h): d.ellipse((2,2,w-3,h-3),fill=(250,250,248),outline=(20,20,22),width=5); [d.line((w/2+np.cos(t)*21,h/2+np.sin(t)*21,w/2+np.cos(t)*25,h/2+np.sin(t)*25),fill=(20,20,20),width=2) for t in np.arange(12)*np.pi/6]; d.line((w/2,h/2,w/2+13,h/2-9),fill=(20,20,20),width=4); d.line((w/2,h/2,w/2-4,h/2+20),fill=(20,20,20),width=3)
    sign('clock',(107,117,112),clk); sign('poster',(250,205,20),lambda im,d,w,h:(d.rectangle((0,0,w,15),fill=(16,16,18)),txt(im,(w/2,8),'PIT LANE SAFETY','b',11,(250,250,250),'mm'),[d.line((12,24+i*8,w-12-(i*17)%40,24+i*8),fill=(60,55,20),width=3) for i in range(5)]))
    def six(im,d,w,h): d.ellipse((3,3,w-4,h-4),fill=(204,18,26)); d.ellipse((21,21,w-22,h-22),fill=(252,252,250)); txt(im,(w/2,h/2),'60','b',68,(16,16,18),'mm')
    sign('sixty',(206,208,208),six); sign('pitlim',(250,250,248),lambda im,d,w,h:(d.rectangle((4,4,w-5,h-5),outline=(16,16,18),width=5),txt(im,(w/2,h*.30),'PIT LANE','x',38,(16,16,18),'mm'),txt(im,(w/2,h*.66),'60 km/h MAX','x',34,(204,18,26),'mm')))
    sign('pitexit',(16,16,18),lambda im,d,w,h:(txt(im,(w/2,h*.33),'PIT EXIT','x',44,(250,205,20),'mm'),txt(im,(w/2,h*.72),'STOP ON RED','x',28,(250,250,250),'mm')))
    for i in range(1,7): sign(f'num{i}',(250,250,248),lambda im,d,w,h:(d.rectangle((2,2,w-3,h-3),outline=(16,16,18),width=3),txt(im,(w/2,h/2),str(i),'x',46,(16,16,18),'mm')))
    for n,c in(('lamp_g',(10,255,110)),('lamp_r',(255,60,40)),('lamp_off',(46,22,20))):
        h,w=size(n); y,x=np.mgrid[0:h,0:w]; q=np.hypot(x-w/2+.5,y-h/2+.5)/(w/2); a=np.where((q<.86)[...,None],np.array(c)/255.*(1.05-.35*q*q)[...,None]+(.25*np.exp(-(q/.45)**2))[...,None]*(n!='lamp_off'),.03); put(n,a,None,0,.8)
    h,w=size('tube'); a=np.ones((h,w,3),'f4')*(.98,.99,1.); put('tube',a,None,0,.3); h,w=size('skyin'); a=np.ones((h,w,3),'f4')*(.86,.90,.88)*(1+.05*cub(h,w,4,20))[...,None]; put('skyin',np.minimum(a,1),None,0,.3)
    sign('jclark2',(22,23,26),lambda im,d,w,h:(d.rounded_rectangle((26,30,96,98),8,outline=(245,245,245),width=9),txt(im,(118,46),'John Clark','sb',44,(245,245,245)),txt(im,(118,88),'Motor Group','sb',44,(245,245,245))))
    sign('paddockA',(28,60,40),lambda im,d,w,h:(d.rectangle((5,5,w-6,h-6),outline=(245,245,245),width=4),txt(im,(w/2,h*.34),'PADDOCK','x',46,(250,250,250),'mm'),txt(im,(w/2,h*.72),'PIT LANE   →','b',34,(250,205,20),'mm')))
    sign('evsign',(20,110,190),lambda im,d,w,h:(d.polygon([(70,14),(38,66),(60,66),(50,104),(90,50),(66,50)],fill=(250,250,250)),txt(im,(w/2,116),'EV CHARGING','b',14,(250,250,250),'mm')))
    sign('speed5',(250,250,248),lambda im,d,w,h:(d.ellipse((14,14,114,114),fill=(204,18,26)),d.ellipse((30,30,98,98),fill=(252,252,250)),txt(im,(64,64),'5','b',58,(16,16,18),'mm'),txt(im,(154,48),'MPH','b',26,(16,16,18),'mm'),txt(im,(154,82),'PADDOCK','b',14,(16,16,18),'mm')))
    # ---- panel van 5.9 m, seen from its left, driving to the left; front; rear.  Wheels are separate
    h,w=size('van'); im=Image.new('RGB',(w,h),(232,234,235)); d=ImageDraw.Draw(im); X=lambda m:m/5.9*w; Y=lambda m:h-m/2.4*h; d.rectangle((0,Y(.42),w,h),fill=(34,35,37)); d.rectangle((0,Y(.62),w,Y(.50)),fill=(44,45,48)); d.polygon([(X(.72),Y(1.42)),(X(1.30),Y(2.10)),(X(1.98),Y(2.10)),(X(1.98),Y(1.32)),(X(.95),Y(1.32))],fill=(24,30,36)); d.polygon([(X(1.05),Y(1.5)),(X(1.36),Y(2.02)),(X(1.6),Y(2.02)),(X(1.3),Y(1.5))],fill=(70,86,100)); [d.line((X(m),Y(.45),X(m),Y(2.2)),fill=(150,153,155),width=2) for m in(.95,2.08,3.32,5.86)]; d.line((X(2.1),Y(1.38),X(5.8),Y(1.38)),fill=(196,198,199),width=3); d.line((X(3.4),Y(2.18),X(5.8),Y(2.18)),fill=(150,153,155),width=2); [d.rounded_rectangle((X(m),Y(1.17),X(m+.2),Y(1.08)),3,fill=(40,42,44)) for m in(1.72,2.2)]; d.polygon([(0,Y(1.0)),(X(.35),Y(1.12)),(X(.52),Y(.82)),(0,Y(.75))],fill=(205,215,225)); d.rectangle((w-9,Y(1.55),w,Y(.75)),fill=(170,24,24)); d.rounded_rectangle((X(.92),Y(1.52),X(1.13),Y(1.22)),5,fill=(28,29,31)); put('van',grime(np.asarray(im,'f4')/255,.05,.16),None,0,.8)
    h,w=size('vanfront'); im=Image.new('RGB',(w,h),(232,234,235)); d=ImageDraw.Draw(im); X=lambda m:(m+1)/2*w; d.rectangle((0,Y2(.40,h),w,h),fill=(34,35,37)); d.polygon([(X(-.82),Y2(1.40,h)),(X(-.70),Y2(2.12,h)),(X(.70),Y2(2.12,h)),(X(.82),Y2(1.40,h))],fill=(24,30,36)); d.polygon([(X(-.3),Y2(1.42,h)),(X(-.1),Y2(2.1,h)),(X(.3),Y2(2.1,h)),(X(.1),Y2(1.42,h))],fill=(66,82,96)); d.rounded_rectangle((X(-.55),Y2(.98,h),X(.55),Y2(.62,h)),8,fill=(26,27,29)); [d.line((X(-.5),Y2(v,h),X(.5),Y2(v,h)),fill=(110,112,115),width=2) for v in(.70,.78,.86)]; [d.polygon([(X(s*.95),Y2(1.12,h)),(X(s*.62),Y2(1.02,h)),(X(s*.66),Y2(.80,h)),(X(s*.96),Y2(.84,h))],fill=(214,224,232)) for s in(-1,1)]; d.rectangle((X(-.28),Y2(.55,h),X(.28),Y2(.43,h)),fill=(246,246,240)); txt(im,(w/2,Y2(.49,h)),'KNOCKHILL','b',11,(16,16,16),'mm'); put('vanfront',grime(np.asarray(im,'f4')/255,.05,.15),None,0,.8)
    h,w=size('vanrear'); im=Image.new('RGB',(w,h),(230,232,233)); d=ImageDraw.Draw(im); d.rectangle((0,Y2(.40,h),w,h),fill=(34,35,37)); d.line((w/2,Y2(2.2,h),w/2,Y2(.45,h)),fill=(130,132,134),width=3); [d.rounded_rectangle((X(a),Y2(2.08,h),X(b),Y2(1.45,h)),7,fill=(28,34,40)) for a,b in((-.80,-.10),(.10,.80))]; [d.rectangle((X(a),Y2(1.5,h),X(b),Y2(.75,h)),fill=(178,24,24)) for a,b in((-1,-.90),(.90,1))]; d.rectangle((X(-.27),Y2(1.14,h),X(.27),Y2(1.02,h)),fill=(250,204,30)); txt(im,(w/2,Y2(1.08,h)),'KNOCKHILL','b',11,(16,16,16),'mm'); put('vanrear',grime(np.asarray(im,'f4')/255,.05,.15),None,0,.8)
    # ---- what a parked hatchback shows above and below its waist: painted white here, the mesh takes its colour from plain cells
    # ---- names on the buildings and boards by the road, for free roam
    GOLD=(250,205,20); WHITE=(248,248,246); DG=(24,44,34)
    sign('kartcentre',DG,lambda im,d,w,h:(d.rectangle((4,4,w-5,h-5),outline=WHITE,width=3),txt(im,(w/2,h/2+2),'KART CENTRE','xi',62,WHITE,'mm')))
    sign('kinnairds',(28,30,34),lambda im,d,w,h:(txt(im,(w/2,h*.42),'Kinnairds','ser',62,WHITE,'mm'),txt(im,(w/2,h*.84),'RESTAURANT AND BAR','b',17,GOLD,'mm')))
    sign('welcome',DG,lambda im,d,w,h:(d.rectangle((5,5,w-6,h-6),outline=WHITE,width=4),txt(im,(w/2,h*.24),'KNOCKHILL','xi',42,GOLD,'mm'),txt(im,(w/2,h*.44),'RACING CIRCUIT','b',26,WHITE,'mm'),[d.rectangle((14+k*12,h*.56+r*12,25+k*12,h*.56+r*12+11),fill=WHITE if (k+r)%2 else (12,12,12)) for k in range(20) for r in(0,1)],txt(im,(w/2,h*.84),'Track days  Karting','m',22,WHITE,'mm')))
    sign('closed',(204,18,26),lambda im,d,w,h:(d.rectangle((4,4,w-5,h-5),outline=WHITE,width=4),txt(im,(w/2,h*.33),'ROAD','x',38,WHITE,'mm'),txt(im,(w/2,h*.70),'CLOSED','x',38,WHITE,'mm')))
    sign('cafe',(28,30,34),lambda im,d,w,h:(txt(im,(w/2,h*.40),'CLUBHOUSE','x',28,WHITE,'mm'),txt(im,(w/2,h*.74),'Café and bar','m',24,GOLD,'mm')))
    # ---- race transporter 13.6 x 3.4 m: white box, blue sweep, lockers below
    h,w=[3*v for v in size('trailer')]; im=Image.new('RGB',(w,h),(236,238,239)); d=ImageDraw.Draw(im); d.polygon([(0,h*.62),(w*.45,h*.30),(w,h*.12),(w,h*.34),(w*.48,h*.52),(0,h*.80)],fill=(24,84,170)); d.polygon([(0,h*.82),(w*.5,h*.55),(w,h*.38),(w,h*.42),(w*.5,h*.60),(0,h*.86)],fill=(208,30,36)); [d.line((w*i/8,0,w*i/8,h*.80),fill=(198,200,202),width=6) for i in range(1,8)]; d.rectangle((0,h*.80,w,h),fill=(46,48,52)); [d.rounded_rectangle((w*(.03+.115*i),h*.825,w*(.03+.115*i)+w*.105,h*.975),12,fill=(176,179,182),outline=(70,72,75),width=3) for i in range(5)]; d.rounded_rectangle((w*.80,h*.10,w*.865,h*.80),18,outline=(120,122,125),width=8); d.rectangle((w*.812,h*.18,w*.853,h*.36),fill=(30,36,42)); put('trailer',grime(np.asarray(im,'f4')/255,.05,.10),None,0,.75)
    h,w=size('trailerrear'); im=Image.new('RGB',(w,h),(230,232,233)); d=ImageDraw.Draw(im); d.rectangle((6,6,w-7,h*.82),outline=(120,122,125),width=5); d.line((w/2,8,w/2,h*.82),fill=(120,122,125),width=4); d.rectangle((0,h*.86,w,h),fill=(40,42,45)); [d.rectangle((x,h*.885,x+34,h*.945),fill=(190,24,24)) for x in(8,w-43)]; put('trailerrear',grime(np.asarray(im,'f4')/255,.06,.1),None,0,.7)
    h,w=size('awning'); a=np.full((h,w,3),(.80,.81,.81),'f4')*(1+.05*cub(h,w,3,12,2))[...,None]; a[:,::w//4]*=.75; put('awning',grime(a,.08,.15),cub(h,w,3,14)*5,.25,.25)
    h,w=size('marquee'); a=np.full((h,w,3),(.90,.91,.91),'f4')*(1+.03*cub(h,w,2,18,2))[...,None]
    for i in range(4): x0=int(w*(i/4+.045)); x1=int(w*(i/4+.205)); a[int(h*.26):int(h*.66),x0:x1]=(.42,.48,.52); a[int(h*.26):int(h*.66),(x0+x1)//2-2:(x0+x1)//2+2]=.88; a[int(h*.45)-2:int(h*.45)+2,x0:x1]=.88; a[:,int(w*i/4):int(w*i/4)+5]*=.7
    put('marquee',grime(a,.08,.25),cub(h,w,3,16)*5,.2,.35)
    # ---- site cabin with window and door; rusty container; steps; loose cells
    h,w=size('cabin'); a=np.full((h,w,3),(.86,.86,.83),'f4'); a[:,::16]*=.90; im=Image.fromarray((a*255).astype('u1')); d=ImageDraw.Draw(im); d.rectangle((40,40,150,112),fill=(240,240,238)); d.rectangle((46,46,144,106),fill=(48,60,72)); d.polygon([(46,46),(104,46),(70,106),(46,106)],fill=(92,110,126)); d.rectangle((250,34,322,184),fill=(90,96,100),outline=(50,52,54),width=3); d.rectangle((262,50,310,100),fill=(48,60,72)); d.rectangle((0,0,w,10),fill=(70,74,78)); put('cabin',grime(np.asarray(im,'f4')/255,.12,.3),None,0,.4)
    h,w=size('rust'); g=cub(h,w,7,14,4); a=np.where((g>.25)[...,None],np.array([.47,.27,.18])*(1+.18*cub(h,w,20,40,2))[...,None],np.array([.56,.36,.29])*(1+.08*cub(h,w,20,40,2))[...,None]); x=np.arange(w)[None]; t=np.abs((x%24)/24-.5)*2; a=a*(.8+.2*np.clip(t*2-.5,0,1))[...,None]; put('rust',a,np.clip(t*3-1,0,1)*4*np.ones((h,1)),.5,.2)
    h,w=size('steps'); a=np.full((h,w,3),(.52,.51,.48),'f4')*(1+.08*cub(h,w,20,20,3))[...,None]; put('steps',grime(a,.2,.2),cub(h,w,30,30,2),.4,.2)
    for n,c,gl in(('glassd',(.10,.125,.15),.93),('rubberb',(.07,.07,.072),.3),('cable',(.09,.09,.095),.4),('yellowp',(.90,.72,.10),.55),('redp',(.72,.09,.09),.6),('bluep',(.07,.25,.55),.55),('whitep',(.90,.91,.91),.6),('greyp',(.46,.48,.50),.45),('greenp2',(.13,.36,.24),.5),('orangep',(.88,.36,.08),.5),('blackp',(.09,.09,.10),.5),('alu',(.70,.72,.74),.7),('chrome',(.80,.82,.84),.9),('wood2',(.60,.45,.28),.25)):
        h,w=size(n); put(n,np.ones((h,w,3),'f4')*np.array(c,'f4')*(1+.02*cub(h,w,6,6))[...,None],None,0,gl)
    N[...,:2]=N[...,:2]*.5+.5; return np.clip(A,0,1),np.clip(N,0,1),{k:[x,y+1024,x+w,y+h+1024] for k,(x,y,w,h) in CELL.items()}
def Y2(m,h): return h-m/2.4*h
if __name__=='__main__':
    import sys; A,N,_=page(); cv2.imwrite(sys.argv[1],(A[...,::-1]*255).astype('u1')); cv2.imwrite(sys.argv[1].replace('.','_n.'),(N[...,::-1]*255).astype('u1'))
