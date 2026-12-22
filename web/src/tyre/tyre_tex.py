"""Relief of the Continental SportContact 7, 275/35 R21, drawn from review photos (SOURCES.txt). python tyre_tex.py <assets folder>
tyre_side.jpg : half a turn of the outer sidewall, 4096 x 256: x = angle, clockwise as seen from outside; y = along the profile, bead at the bottom, shoulder at the top
tyre_tread.jpg: a fifth of a turn (12 blocks) of the tread, 2048 x 512: x the same, y = across, outer shoulder at the top
red = height, green = how matt and black (raised lettering, flag), blue = how open"""
import cv2,numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFont
H0=os.path.dirname(os.path.abspath(__file__))+'/'; OUT=sys.argv[1]+'/'
# ---------- sidewall
W,H=4096,256; LEN=93.; S=2                                   # LEN: length of the profile from bead to shoulder, mm (tyre.js uses the same)
PX=W/180.                                                    # pixels per degree
def Y(mm): return (H-mm/LEN*H)*S                             # mm from the bead -> row
MM=H/LEN*S                                                   # rows per mm
def hx(r): return W/(np.pi*r)*S                              # columns per mm at radius r
black=np.zeros((H*S,W*S),np.float32); raised=black.copy(); fine_=black.copy()
def put(dst,mask,deg,mm,h,r,wmm=None,mode='max'):
    """mask (0..1) with its foot at mm from the bead, h mm high; width from its own shape or wmm"""
    ys=int(round(h*MM)); w=wmm if wmm else mask.shape[1]/mask.shape[0]*h; xs=int(round(w*hx(r))); m=cv2.resize(mask,(xs,ys),interpolation=cv2.INTER_AREA if xs<mask.shape[1] else cv2.INTER_CUBIC); m=np.clip(m,0,1)
    y1=int(round(Y(mm))); x0=int(round(deg*PX*S)); xx=(np.arange(xs)+x0)%(W*S); dst[y1-ys:y1,xx]=np.maximum(dst[y1-ys:y1,xx],m); return w/(np.pi*r)*180
def text(s,bold=True,sx=1.,track=0):
    f=ImageFont.truetype(H0+('IstokWeb-Bold.ttf' if bold else 'IstokWeb-Regular.ttf'),220); x=20; im=Image.new('L',(200*len(s)+400,360)); d=ImageDraw.Draw(im)
    for c in s: d.text((x,20),c,255,font=f); x+=f.getlength(c)+track
    a=np.asarray(im)/255.; cx=np.where(a.max(0)>.5)[0]; f0=np.asarray(ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,20),'H',font=f)); top,bot=int(f0[1]),int(f0[3]); a=a[:,cx[0]:cx[-1]+1]; a=cv2.resize(a.astype(np.float32),None,fx=sx,fy=1,interpolation=cv2.INTER_AREA); return a.astype(np.float32),top,bot
def word(dst,s,deg,mm,cap,r,bold=True,sx=1.,track=0):
    """letters with capitals cap mm high standing at mm; returns the degrees used"""
    a,t,b=text(s,bold,sx,track); k=cap/(b-t); dn=int(min(a.shape[0]-b,.30*(b-t))); up=int(min(t,.12*(b-t))); m=a[t-up:b+dn]; return put(dst,m,deg,mm-dn*k,(b-t+dn+up)*k,r,wmm=m.shape[1]*k)
# word mark, traced from the flat print of the maker's own mark
im=cv2.imread(H0+'logo_ref.jpg')[48:112,76:378].astype(np.float32); g=cv2.resize(im.max(2),None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC); g=cv2.GaussianBlur(g,(0,0),3.2); lo,hi=np.percentile(g,4),np.percentile(g,85); logo=np.clip((((hi+lo)/2-g)/(hi-lo)*6+.5),0,1); logo=logo[:, :]
n,lab,st,_=cv2.connectedComponentsWithStats((logo>.5).astype('u1')); keep=np.zeros_like(logo)
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a>500 and y<.80*logo.shape[0] and x>2 and x+w<logo.shape[1]-2: keep[lab==i]=1   # without the slogan below
logo=logo*cv2.dilate(keep,np.ones((7,7))); c=np.where(logo.max(0)>.5)[0]; r_=np.where(logo.max(1)>.5)[0]; logo=logo[r_[0]:r_[-1]+1,c[0]:c[-1]+1]; print('mark',logo.shape,round(logo.shape[1]/logo.shape[0],2))
R=326.
a0=2.; w1=put(black,logo.astype(np.float32),a0,32.,29.,R); print('Continental',round(w1,1),'deg')
a2=103.; w2=word(black,'SportContact',a2,39.5,23.,R,sx=.86); w3=word(black,'7',a2+w2+2.4,39.5,23.,R,sx=.86); print('SportContact 7',round(w2+w3+2.2,1),'deg')
# the flag: rows of slanted cells, close in the middle, breaking up towards both ends
rng=np.random.default_rng(7)
def flag(d0,d1,dense,lo=31.,hi=69.,rows=5,cw=1.55):
    rh=(hi-lo)/rows
    for i in range(int((d1-d0)/cw)):
        u=(i+.5)*cw/(d1-d0); p=dense(u)
        for j in range(rows):
            if (i+j)%2 and rng.random()>.10*p: continue
            if rng.random()>p: continue
            k=1. if p>.75 else .45+.55*rng.random(); wob=(rng.random()-.5)*.25*rh; x=d0+i*cw; y=lo+j*rh+wob; sl=.62; q=[(0,0),(k,0),(k,k),(0,k)]; P=[]
            for a,b in q: P.append(((x+a*cw*1.02+b*rh*.055*sl*rows/5+.9*np.sin(j*.9))*PX*S,Y(y+b*rh*1.02+a*rh*.20)))
            cv2.fillPoly(fine_,[np.round(np.array(P)*16).astype(np.int32)],1.,cv2.LINE_AA,4)
flag(44,101,lambda u:np.interp(u,[0,.22,.42,.66,.82,1],[.10,.55,1.,1.,.45,.10])); flag(146,178,lambda u:np.interp(u,[0,.4,1],[.06,.28,.50]))
black=np.maximum(black,fine_)
# small lettering by the rim protector and under the shoulder
w=word(raised,'275/35 ZR 21 (103 Y) EXTRA LOAD',46.,21.6,6.2,310.,sx=.92); word(raised,'CONTINENTAL',100.,22.,4.6,310.,False,.8)
word(raised,'MAX LOAD 875 KG (1929 LBS) AT 340 KPA (50 PSI) MAX PRESS',112.,22.4,3.6,310.,False,.92); word(raised,'STANDARD LOAD 340 KPA',2.,26.6,0.1,310.,False) if 0 else None
word(raised,'TREAD: 1 POLYESTER + 2 STEEL + 2 POLYAMIDE',5.,24.6,3.1,312.,False,.92); word(raised,'SIDEWALL: 1 POLYESTER',5.,20.4,3.1,309.,False,.92); word(raised,'RADIAL  TUBELESS',30.,22.,4.,310.,False,.95)
word(raised,'OUTSIDE',88.5,22.,5.2,310.); word(raised,'TWI',98.5,75.5,3.2,350.); word(raised,'TWI',8.5,75.5,3.2,350.)
def ring(deg,mm,d,s,cap):
    cx,cy=deg*PX*S,Y(mm); cv2.ellipse(raised,(int(cx),int(cy)),(int(d/2*hx(310)),int(d/2*MM)),0,0,360,1.,int(.55*MM),cv2.LINE_AA); a,t,b=text(s); k=cap/(b-t); word(raised,s,deg-(a.shape[1]*k)/(np.pi*310)*90,mm-cap/2,cap,310.)
ring(173.5,24.,9.,'E4',4.2)
yy=(H*S-np.arange(H*S)-.5)/MM; X=(np.arange(W*S)+.5)/(PX*S)          # mm from the bead, degrees
base=np.zeros((H*S,W*S),np.float32)
for mm,wd,ht in ((29.2,.5,.30),(71.6,.55,.34),(73.6,.4,.22),(80.2,.45,.24)): base+=(ht*np.exp(-((yy-mm)/wd)**2))[:,None]
hatch=(.5+.5*np.sin(X*np.pi*2/.36))[None]*((yy>29.5)&(yy<71))[:,None]                    # fine radial ribs of the flag
h=base+.62*np.where(fine_>0,fine_*(.72+.28*hatch),0)+.78*np.maximum(black-fine_,0)+.42*raised
lug=((X%1.5)<.62)[None]*((yy>83.5)&(yy<90.5))[:,None]*1.; h=h+cv2.GaussianBlur((lug*.22).astype(np.float32),(0,0),1.6)
h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.1); inv=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
occ=np.clip(1-1.5*np.maximum(cv2.GaussianBlur(h,(0,0),5)-h,0),.35,1); im=np.stack([np.clip(.12+inv(h)*.68,0,1),np.clip(inv(black)*1.+inv(raised)*.45,0,1),inv(occ)],2)
cv2.imwrite(OUT+'tyre_side.jpg',(im[...,::-1]*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,86,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
# ---------- tread: rows across (a = +118 outer shoulder .. -118), columns round
W,H,S=2048,512,2; WID=236.; TL=2*np.pi*361/5; p=np.array([1,1.09,.93,1,.9,1.1,1.05,.92,1,1.08,.95,.98]); p=p/p.sum()*TL; T0=np.r_[0,np.cumsum(p)]
kx=W*S/TL; ky=H*S/WID; D=np.zeros((H*S,W*S),np.float32)
def poly(P,dep):
    """polygon in (t, a) mm, cut dep deep (0..1 of 7 mm), repeated over the ends"""
    for o in (-TL,0,TL):
        q=np.array([((t+o)*kx,(118-a)*ky) for t,a in P]); 
        if q[:,0].max()<0 or q[:,0].min()>W*S: continue
        m=np.zeros_like(D); cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],float(dep),cv2.LINE_AA,4); np.maximum(D,m,out=D)
def line(P,w,dep):
    P=np.array(P,float); d=np.gradient(P,axis=0); n=np.stack([-d[:,1],d[:,0]],1); n/=np.linalg.norm(n,axis=1)[:,None]; w=np.broadcast_to(np.asarray(w,float),(len(P),))[:,None]; poly(np.vstack([P+n*w/2,(P-n*w/2)[::-1]]),dep)
G=[(34.,5.6),(-8.,10.5),(-48.,11.),(-82.,8.6)]                                              # the four grooves are real shape in tyre.js: middle, width
for j in range(12):
    t,q=T0[j],p[j]; k=q/37.8
    # outer shoulder: leaf-shaped slot, a thin cut at the groove, widest past the middle, running out before the edge
    a=np.linspace(38.5,96,24); u=(a-38.5)/57.5; w=np.interp(u,[0,.10,.30,.55,.72,.88,1],[.9,1.0,2.6,5.2,5.6,2.9,.5])*k; c=t+q*.45+4.5*u-3.2*np.sin(np.pi*u); poly(np.vstack([np.c_[c+w*.32,a],np.c_[c-w*.68,a][::-1]]),1.)
    # second rib: straight thin cut right across, every other block
    if j%2==0: line([(t+q*.2,31.5),(t+q*.42,-3.)],1.5,.8)
    # middle rib: slanted cuts the other way, two for three blocks
    if j%3!=2: b=q*(.5 if j%3==0 else 1.0); line([(t+b+7.5,-13.),(t+b-3.,-43.)],[1.7,1.2],.8); line([(t+b+3.4,-26.),(t+b+1.2,-31.)],3.0,.5)
    # inner rib: thin cut with a step
    line([(t+q*.70,-53.),(t+q*.58,-62.),(t+q*.44,-64.5),(t+q*.28,-78.)],[1.5,1.7,1.7,1.3],.8)
    # inner shoulder: shorter leaf
    a=np.linspace(-87.5,-112,18); u=(-87.5-a)/24.5; w=np.interp(u,[0,.2,.5,.8,1],[1.2,3.0,4.6,3.2,1.2])*k; c=t+q*.55+3.*u; poly(np.vstack([np.c_[c+w*.35,a],np.c_[c-w*.65,a][::-1]]),1.)
aa=118-(np.arange(H*S)+.5)/ky; rng=np.random.default_rng(3)
soft=cv2.GaussianBlur(D,(0,0),2.2); wear=cv2.GaussianBlur(rng.normal(size=(H,W)).astype(np.float32),(0,0),1.1); wear=wear/np.abs(wear).max(); w2=cv2.GaussianBlur(np.hstack([wear]*3),(0,0),9)[:,W:2*W]; w2=w2/np.abs(w2).max()
inv=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); occ=1-.93*inv(cv2.GaussianBlur(D,(0,0),1.2))-.25*np.clip(inv(cv2.GaussianBlur(D,(0,0),10))-inv(D),0,1)
im=np.stack([np.clip(.96-.90*inv(soft)+.03*wear,0,1),np.clip(.5+.28*w2+.16*wear,0,1),np.clip(occ,0,1)],2)
cv2.imwrite(OUT+'tyre_tread.jpg',(im[...,::-1]*255+.5).astype('u1'),[cv2.IMWRITE_JPEG_QUALITY,84,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
for f in('tyre_side','tyre_tread'): print(f,os.path.getsize(OUT+f+'.jpg')//1024,'kB')
