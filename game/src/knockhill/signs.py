"""Signs, coverings and paint as they stand in 2026, drawn after the user's own three videos of that year (only the few stills YouTube shows of them).
What the stills leave blurred was read off Knockhill's own photographs of 2025 and 2026; words that stay unreadable there are left out, not guessed. Cells are given in the atlas' 1024 grid; draw() works at any whole multiple of it."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
CELL={'stand0':(0,0,1024,64),'stand1':(0,64,1024,128),'stand2':(0,128,1024,192),'banner':(0,192,1024,296),'strath':(0,296,448,360),'john':(448,296,768,360),'red0':(768,296,1024,360),
 'blue':(512,448,1024,512),'turq':(0,768,512,832),'tarp':(512,768,1024,832),'sheet':(0,832,512,880),'cata':(512,832,704,880),'purple':(704,832,816,880),'red1':(816,832,1024,880),
 'ents':(0,880,320,928),'marker':(320,880,416,928),'wood':(416,880,608,928),'timber':(608,880,800,928),'cream':(800,880,1024,928),'jclark':(384,928,576,1024)}
SIGN=['stand0','stand1','stand2','banner','strath','john','red0','red1','cata','purple','ents','marker','jclark']      # printed boards
FN='/usr/share/fonts/truetype/'; FONT={'bold':FN+'liberation/LiberationSans-Bold.ttf','bi':FN+'liberation/LiberationSans-BoldItalic.ttf','narrow':FN+'liberation/LiberationSans-Bold.ttf','round':FN+'crosextra/Carlito-Bold.ttf','reg':FN+'liberation/LiberationSans-Regular.ttf'}
def word(im,box,t,fg,font='bold',shear=0.,blur=0.,heavy=0):
    """the word fills the box exactly (in pixels)"""
    x0,y0,x1,y1=[int(round(v)) for v in box]; f=ImageFont.truetype(FONT[font],160); b=f.getbbox(t,stroke_width=heavy); w,h=b[2]-b[0],b[3]-b[1]; p=int(abs(shear)*h)+2; g=Image.new('L',(w+2*p,h),0); ImageDraw.Draw(g).text((p-b[0],-b[1]),t,font=f,fill=255,stroke_width=heavy)
    if shear: g=g.transform(g.size,Image.AFFINE,(1,shear,-shear*h/2,0,1,0),Image.BICUBIC)
    g=g.resize((max(1,x1-x0),max(1,y1-y0)),Image.LANCZOS); m=Image.new('L',im.size,0); m.paste(g,(x0,y0)); 
    if blur: m=m.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.new('RGB',im.size,fg),(0,0),m)

def ring(im,cx,cy,r,t,fg=(250,250,250)):
    d=ImageDraw.Draw(im); d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=fg,width=max(2,int(r*.14))); word(im,(cx-r*.68,cy-r*.32,cx+r*.68,cy+r*.32),t,fg,'bold')
def stand(k):
    """the long board of the stand at the hairpin, 47.3 m by 1.1 m, metres along it read off the stills"""
    W,H=3072*k,64*k; s=W/47.3; X=(np.arange(W)+.5)/s; st=[(0,(22,140,208)),(5.5,(30,122,204)),(10.5,(92,92,190)),(14.2,(168,60,178)),(18,(205,48,160)),(27,(208,52,158)),(33,(186,74,186)),(36.2,(140,100,200)),(40,(40,130,212)),(47.3,(18,146,210))]
    c=np.stack([np.interp(X,[q[0] for q in st],[q[1][i] for q in st]) for i in range(3)],-1); im=Image.fromarray(np.repeat(c[None],H,0).astype(np.uint8)); y0,y1=H*.28,H*.74; wh=(250,250,250)
    ring(im,1.2*s,H*.5,H*.39,'AIIR'); word(im,(3.2*s,y0,13.9*s,y1),'SHIP & MARINE SPECIALISTS',wh,heavy=5); word(im,(15.*s,y0,26.6*s,y1+(y1-y0)*.17),'LIQUID WASTE MANAGEMENT',wh,heavy=5); ring(im,28.*s,H*.5,H*.36,'AIIR')
    word(im,(29.6*s,y0,35.2*s,y1),'01259 809885',wh,heavy=5); word(im,(36.6*s,y0,45.2*s,y1),'AIIR-ENVIRO.CO.UK',wh,heavy=5); ring(im,46.5*s,H*.5,H*.36,'AIIR'); return im
def banner(k):
    W,H=1024*k,104*k; im=Image.new('RGB',(W,H),(242,238,226)); R=(186,22,38); B=(28,28,30)
    word(im,(.033*W,.13*H,.433*W,.66*H),"BEATSON'S",R,'bi',.12,heavy=7); word(im,(.462*W,.28*H,.700*W,.66*H),'BUILDING',R,'bold',heavy=4); word(im,(.727*W,.28*H,.964*W,.66*H),'SUPPLIES',R,'bold',heavy=4); word(im,(.252*W,.75*H,.768*W,.95*H),'www.beatsons.co.uk',B,'bold')
    word(im,(.462*W,.07*H,.964*W,.185*H),'Alloa  ·  Cumbernauld  ·  Dunfermline  ·  Penicuik  ·  Stirling',B,'bold'); return im
def strath(k):
    W,H=448*k,64*k; im=Image.new('RGB',(W,H),(236,238,238)); word(im,(.035*W,.20*H,.405*W,.80*H),'Strathearn',(38,40,46),'narrow'); word(im,(.435*W,.17*H,.955*W,.80*H),'Pest Control',(196,24,44),'narrow'); return im
def john(k): return Image.new('RGB',(320*k,64*k),(236,238,238))      # free: the board is on the third page now
def red0(k):
    """red end of the pest controllers' board, a white curl running out of it"""
    W,H=256*k,64*k; im=Image.new('RGB',(W*2,H*2),(194,24,42)); d=ImageDraw.Draw(im)
    for r,w in((1.0,.16),(.62,.12)): d.arc((W*.9-r*H*1.9,H*1.15-r*H*1.0,W*.9+r*H*1.9,H*1.15+r*H*1.0),150,330,fill=(240,240,238),width=int(w*H))
    return im.resize((W,H),Image.LANCZOS)
def red1(k): return Image.new('RGB',(208*k,48*k),(196,24,38))      # free
def cata(k):
    W,H=192*k,48*k; im=Image.new('RGB',(W,H),(240,243,243)); word(im,(.05*W,.20*H,.46*W,.66*H),'CATA',(24,84,168),'bi',.06,heavy=5); word(im,(.425*W,.20*H,.95*W,.66*H),'CLEAN',(28,138,74),'bi',.06,heavy=5)
    word(im,(.14*W,.76*H,.86*W,.86*H),'CLEANS   ·   PROTECTS   ·   RESTORES',(60,90,130),'bold'); return im
def purple(k): return Image.new('RGB',(112*k,48*k),(60,34,110))      # free
def ents(k):
    """only the end of the name shows in the owner's video, behind the mirror"""
    W,H=320*k,48*k; im=Image.new('RGB',(W,H),(190,26,42)); word(im,(.54*W,.24*H,.96*W,.74*H),'ENTS.COM',(248,240,238),'bold',heavy=4); return im
def marker(k): W,H=96*k,48*k; im=Image.new('RGB',(W,H),(242,243,242)); d=ImageDraw.Draw(im); d.rectangle((1,1,W-2,H-2),outline=(60,62,64),width=k); word(im,(.09*W,.24*H,.91*W,.76*H),'BRAKE',(20,20,22),'bi',.05,heavy=6); return im
def jclark(k):
    W,H=192*k,96*k; im=Image.new('RGB',(W,H),(30,27,30)); d=ImageDraw.Draw(im); w=(246,244,242); cx=.10*W; y=.5*H; b=int(.075*H)
    d.rectangle((.07*W,y-.20*H,.20*W,y-.20*H+b),fill=w); d.rectangle((.145*W,y-.20*H,.145*W+b*1.3,y+.16*H),fill=w); d.arc((.055*W,y-.06*H,.145*W+b*1.3,y+.25*H),0,180,fill=w,width=b); d.arc((.20*W,y-.20*H,.40*W,y+.25*H),65,295,fill=w,width=int(b*1.35)); d.rectangle((.215*W,y-.03*H,.31*W,y-.03*H+b),fill=w)
    word(im,(.46*W,.30*H,.90*W,.47*H),'John Clark',w,'bold'); word(im,(.46*W,.53*H,.95*W,.70*H),'Motor Group',w,'bold'); return im
def cub(q,h,w,a,b): return cv2.resize(q.standard_normal((a,b)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
def cover(name,k):
    """walls' coverings: colour (0..1, as it looks), height for the relief, gloss"""
    x0,y0,x1,y1=CELL[name]; h,w=(y1-y0)*k,(x1-x0)*k; q=np.random.default_rng(len(name)*7+h+x0); X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h); g=cub(q,h,w,4,40); f=cub(q,h,w,h//3,w//3); o=np.ones((h,w,3),'f4')
    if name=='turq':                                   # painted concrete, chipped to the grey, joints every three metres
        a=o*np.array([.172,.600,.640]); a*=(1+.035*g+.02*f)[...,None]; ch=(cub(q,h,w,h//7,w//9)>2.35); a=np.where(ch[...,None],[.80,.82,.80],a); hh=f*.5-3*ch; a*=(1-.25*np.clip((Y-.86)*7,0,1))[...,None]; j=np.abs((X*2+.5)%1-.5)<.0012; a[j]*=.55; hh=hh-4*j; return a,hh*.5,.42
    if name=='blue':                                   # royal blue sheets over the tyres, orange at the far end is a separate piece
        p=(X*4)%1; b=5*np.sin(np.pi*p)**.5*np.sin(np.pi*Y)**.5+cub(q,h,w,4,40)*1.4+cub(q,h,w,10,120)*.4; a=o*np.array([.105,.235,.615])*(1+.10*g+.03*f)[...,None]; s=np.minimum(p,1-p)<.008; a[s]*=.45; sc=cub(q,h,w,12,160)>2.3; a=np.where(sc[...,None],a*.6+.3,a); return a,b-4*s,.50
    if name=='tarp':                                   # black sheeting tied over the tyres: hanging folds, creases running to the ties
        b=np.zeros((h,w),'f4')
        for i in range(110):
            cx=q.uniform(0,1); w_=q.uniform(.0014,.006); sl=q.normal(0,.05); am=q.uniform(.6,2.6)*k; y0_=q.uniform(-.1,.5); ln=q.uniform(.3,1.); d=(X-cx-sl*(Y-.1)); b+=am*np.exp(-(d/w_)**2)*np.clip((Y-y0_)*6,0,1)*np.clip((y0_+ln-Y)*5,0,1)
        for i in range(9): cx=(i+.5)/9+q.normal(0,.01); b-=3.*k*np.exp(-((X-cx)/.012)**2-((Y-.08)/.10)**2)
        b+=cub(q,h,w,5,48)*1.5*k; a=o*np.array([.118,.122,.130])*(1+.10*g)[...,None]; a+=(np.clip(cub(q,h,w,6,90)*.5,0,1)*.06)[...,None]; a+=(np.clip(b/(b.std()+1e-6)-1.1,0,2)*.055)[...,None]; d=np.clip((Y-.78+.1*g)*2.4,0,1)*.30; a=a*(1-d[...,None])+np.array([.36,.34,.29])*d[...,None]; return a,b*1.25,.46
    if name=='sheet':                                  # pale grey boards along the end of the infield wall
        p=(X*5)%1; s=np.minimum(p,1-p)<.012; a=o*np.array([.50,.51,.50])*(1+.055*g+.02*f+.05*np.floor(X*5%2))[...,None]; st=np.clip(cub(q,h,w,3,120),0,2)*.09*(1-Y*.4); a*=(1-st)[...,None]; d=np.clip((Y-.66+.12*g)*2.4,0,1)*.6; a=a*(1-d[...,None])+np.array([.36,.33,.27])*d[...,None]; a[s]*=.45; return a,cub(q,h,w,3,30)*1.6-4*s,.30
    if name=='wood':                                   # weathered plywood
        gr=cub(q,h,w,h//2,12)*.6+cub(q,h,w,h,30)*.4; a=o*np.array([.455,.375,.285])*(1+.09*gr+.20*cub(q,h,w,4,9)*.6)[...,None]; dk=np.clip(cub(q,h,w,5,12)-.2,0,1)*.35; a*=(1-dk)[...,None]; e=np.minimum(np.minimum(X,1-X)*w,np.minimum(Y,1-Y)*h)<1.5*k; a[e]*=.45; return a,gr*.4,.22
    if name=='timber':                                 # close-boarded fence, boards 15 cm wide, 4 m of it
        n_=26; c=np.floor(X*n_).astype(int); t=q.normal(0,.075,n_)[np.clip(c,0,n_-1)]; p=(X*n_)%1; s=np.minimum(p,1-p)<.05; gr=cub(q,h,w,6,w//2)*.05; a=o*np.array([.74,.60,.44])*(1+t+gr+.03*f)[...,None]; a[s]*=.42; r_=np.abs(Y-.16)<.012; a[r_]*=.8; a*=(1-.22*np.clip((Y-.75)*4,0,1))[...,None]; return a,(np.where(s,-2.5,0)+gr*6).astype('f4'),.18
    if name=='cream':                                  # box-profile cladding on the bridge's stair ends
        n_=22; p=(X*n_)%1; b=np.clip(np.minimum(p,1-p)*8-.8,0,1)*3.; a=o*np.array([.745,.755,.745])*(1+.02*f-.06*np.clip(cub(q,h,w,3,60),0,2)*Y)[...,None]; a*=np.where((p>.08)&(p<.14),.80,1.)[...,None]; return a,b,.45
def draw(A):
    """paste everything into the atlas picture; returns the cells"""
    k=A.size[0]//1024; st=stand(k)
    for i in range(3): A.paste(st.crop((i*1024*k,0,(i+1)*1024*k,64*k)),(0,64*k*i))
    for n in SIGN[3:]: A.paste(globals()[n](k),(CELL[n][0]*k,CELL[n][1]*k))
    for n in('turq','blue','tarp','sheet','wood','timber','cream'): A.paste(Image.fromarray((np.clip(cover(n,k)[0],0,1)*255).astype(np.uint8)),(CELL[n][0]*k,CELL[n][1]*k))
    return dict(CELL)
if __name__=='__main__':
    import sys; A=Image.new('RGB',(2048,2048),(120,120,120)); draw(A); A.save(sys.argv[1],quality=92)
