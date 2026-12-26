"""Third page of the atlas: what the buildings of the paddock are clad with, and their signs.  All drawn here after looking at photographs, nothing is cut from one.  page() -> colour, normal (x, y, gloss), cells; rows from y = 2048 units down."""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import pit_atlas as pa
from pit_atlas import txt,relief,cub
S=2; W=1024*S; HU=1016; H=HU*S; Y0=2048
CELL={'gclad':(0,0,256,128),'gsheet':(256,0,256,128),'brick':(512,0,256,128),'harl':(768,0,256,128),
 'roofg':(0,128,256,128),'roofl':(256,128,256,128),'gryclad':(512,128,256,128),'breeze':(768,128,128,128),'fasg':(896,128,128,64),'slate':(896,192,128,64),
 'racectl':(0,256,1024,72),
 's_paddock':(0,328,320,64),'s_cafebar':(320,328,192,56),'s_kinn':(512,328,256,72),'s_garry':(768,328,256,80),
 's_kart':(0,400,256,88),'s_kartred':(256,400,256,64),'s_checker':(512,408,256,96),'s_social':(768,408,256,48),'s_merch':(768,456,160,64),'s_scrut':(928,456,96,48),
 's_office':(0,488,192,40),'s_media':(192,488,192,32),'s_toilets':(384,504,128,32),'s_ladies':(512,504,96,32),'s_gents':(608,504,96,32),'s_time':(704,504,64,32),
 's_break':(0,528,192,64),'s_hot':(192,536,192,64),'s_lic':(384,536,192,64),'s_medic':(576,536,160,32),'s_recep':(576,568,96,24),'s_noentry':(736,536,64,80),'s_helmet':(672,568,64,24),
 's_gsg':(0,600,512,56),'s_wheels':(512,600,192,56),'oldwood':(800,520,224,64),'s_way':(704,616,96,88),'s_asm':(800,584,160,32),'greenchk':(800,616,128,64),'teal':(960,584,64,32),'s_wc':(928,616,96,32),'s_k':(928,648,48,48),'olive2':(976,648,48,48),'s_pad1':(0,656,48,48),
 's_aiirend':(0,704,512,80),'s_john':(512,704,400,52),'s_brk50':(912,704,52,52),'s_caber':(0,784,448,50),'s_jys':(0,960,512,54),'s_welc':(512,756,384,100),'s_main':(896,756,88,104),'s_aiir':(0,860,256,100),'s_mack':(256,860,224,72),'f_uk':(480,860,128,72),'f_sal':(608,860,128,72),'f_lion':(736,860,128,72)}
def page():
    A=np.full((H,W,3),.5,'f4'); N=np.zeros((H,W,3),'f4'); N[...,2]=.3
    def put(n,a,hh=None,k=.2,gl=.3):
        x,y,w,h=[v*S for v in CELL[n]]; a=np.asarray(a,'f4'); a=a/255. if a.max()>1.5 else a
        if a.shape[:2]!=(h,w): a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
        A[y:y+h,x:x+w]=np.clip(a,0,1); N[y:y+h,x:x+w,:2]=0 if hh is None else relief(hh,k); N[y:y+h,x:x+w,2]=gl
    size=lambda n:(CELL[n][3]*S,CELL[n][2]*S)
    def worn(a,streak=.10,foot=.0):
        h,w=a.shape[:2]; y=((np.arange(h)+.5)/h)[:,None]; f=1-streak*np.clip(.4+.4*cub(h,w,5,9,3),0,1)-streak*.6*np.clip(cub(h,w,2,w//10),0,2)*(1-.4*y); m=np.clip((y-.86+.03*cub(h,w,3,20))*7,0,1)*foot; return a*f[...,None]*(1-m[...,None])+np.array([.33,.33,.27])*m[...,None]
    def ribs(n,col,period,face,depth,vert=True,streak=.10,gl=.42,foot=0.):
        """profiled steel sheet: flat pans and raised ribs, dark in the corner of each"""
        h,w=size(n); t=(np.arange(w if vert else h)+.5)/period%1; up=np.clip((.5-np.abs(t-.5)-(.5-face/2))*period/3.+.5,0,1); ed=np.exp(-((np.abs(t-.5)-face/2)*period/2.2)**2); sh=(.90+.10*up)*(1-.30*ed*(t>.5))*(1+.06*ed*(t<.5))
        sh=np.tile(sh[None],(h,1)) if vert else np.tile(sh[:,None],(1,w)); hh=np.tile(up[None],(h,1)) if vert else np.tile(up[:,None],(1,w)); a=np.array(col,'f4')*sh[...,None]; put(n,worn(a.astype('f4'),streak,foot),hh*depth+cub(h,w,3,8)*.5,.5,gl)
    # vertical green cladding 4 x 2 m, five ribs to the metre; horizontal sheets of the scrutineering bay; roofs with ribs running up the slope
    ribs('gclad',(.425,.515,.435),25.6,.42,5,True,.10,.42,.25); ribs('gsheet',(.415,.525,.435),32,.55,5,False,.12,.42); ribs('gryclad',(.60,.615,.62),25.6,.42,5,True,.12,.42,.3)
    ribs('roofg',(.300,.345,.305),25.6,.35,5,True,.16,.25); ribs('roofl',(.44,.54,.475),25.6,.35,5,True,.18,.32)
    h,w=size('fasg'); a=np.full((h,w,3),(.235,.295,.262),'f4'); put('fasg',worn(a,.16),cub(h,w,2,8)*.6,.4,.45)
    h,w=size('slate'); a=np.full((h,w,3),(.300,.315,.340),'f4'); put('slate',worn(a,.10),cub(h,w,2,8)*.6,.4,.5); h,w=size('teal'); put('teal',np.full((h,w,3),(.06,.46,.46),'f4'),None,0,.5); h,w=size('olive2'); put('olive2',np.full((h,w,3),(.36,.37,.29),'f4')*(1+.05*cub(h,w,4,6))[...,None],None,0,.3)
    # buff brick, 2.7 x 1.35 m: courses of 75 mm
    h,w=size('brick'); r=np.random.default_rng(5); a=np.full((h,w,3),(.60,.58,.53),'f4'); hh=np.zeros((h,w),'f4'); ch=h/18; cw=w/12
    for j in range(18):
        for i in range(-1,13):
            x0=int((i+.5*(j%2))*cw+2); x1=int((i+1+.5*(j%2))*cw-2); y0,y1=int(j*ch+2),int((j+1)*ch-1); q=np.random.default_rng(j*31+(i%12)); c=np.array([.66,.545,.40])*(1+q.normal(0,.08))+q.normal(0,.012,3)
            if x1>0 and x0<w: a[y0:y1,max(x0,0):x1]=c; hh[y0:y1,max(x0,0):x1]=3.
    put('brick',worn(a*(1+.05*cub(h,w,60,100))[...,None],.10),cv2.GaussianBlur(hh,(0,0),.9)+cub(h,w,60,120)*.35,.6,.12)
    h,w=size('harl'); g=cv2.GaussianBlur(r.standard_normal((h,w)).astype('f4'),(0,0),1.5); g/=g.std(); a=np.full((h,w,3),(.82,.79,.71),'f4')*(1+.045*g)[...,None]; put('harl',worn(a,.14,.35),g*1.3,.8,.08)
    # pierced screen blocks 290 mm square, four petals round a ring: the holes are painted dark
    h,w=size('breeze'); y,x=np.mgrid[0:h,0:w].astype('f4'); p=w/4; u,v=(x%p)/p*2-1,(y%p)/p*2-1; c=[np.hypot(u-a_,v-b_) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]; band=lambda d,r0,t:np.clip((t-np.abs(d-r0))*p/3,0,1); solid=np.maximum.reduce([band(d,1.,.21) for d in c]+[np.clip((np.maximum(np.abs(u),np.abs(v))-.90)*p/3,0,1)]); sh=1-.25*np.clip(np.roll(1-solid,4,0),0,1)
    a=np.where(solid[...,None]>.5,np.array([.66,.61,.52])*sh[...,None]*(1+.05*cub(h,w,40,40))[...,None],np.array([.055,.06,.055])*(1+1.2*v[...,None])); put('breeze',worn(a.astype('f4'),.10),cv2.GaussianBlur(solid.astype('f4'),(0,0),1.2)*7,.6,.1)
    h,w=size('oldwood'); r=np.random.default_rng(21); g=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),sigmaX=34,sigmaY=.9); g/=g.std(); g2=cv2.GaussianBlur(r.normal(0,1,(h,w)).astype('f4'),(0,0),sigmaX=60,sigmaY=6); g2/=g2.std(); a=np.array([.43,.40,.35],'f4')*(1+.13*g[...,None]+.10*g2[...,None]); a=np.where((g<-1.7)[...,None],a*.55,a); put('oldwood',np.clip(a,0,1),g*1.2,.3,.3)          # plank left out in the weather, grain along it
    h,w=size('greenchk'); a=np.zeros((h,w,3),'f4'); y,x=np.mgrid[0:h,0:w]; m=((x//(w//4)+y//(h//2))%2)==0; a[:]=np.where(m[...,None],(.10,.105,.11),(.40,.46,.33)); put('greenchk',worn(a,.1),((x%16)<3)*3.,.4,.35)
    # ---- signs
    WH=(244,245,244); DK=(34,37,41); SL=(66,71,80); GOLD=(250,190,20); RED=(196,26,32)
    def sign(n,bg,f,gl=.5,q=2,ribbed=False):
        h,w=size(n); im=Image.new('RGB',(w*q,h*q),bg); f(im,ImageDraw.Draw(im),w*q,h*q); a=np.asarray(im.resize((w,h),Image.LANCZOS),'f4')/255; put(n,worn(a,.05),None,0,gl)
    T=lambda t,f,s,c=WH,x=.5,y=.5,an='mm',sh=0:(lambda im,d,w,h:txt(im,(w*x,h*y),t,f,h*s,c,an,sh)); many=lambda *k:(lambda im,d,w,h:[z(im,d,w,h) for z in k]); box=lambda x0,y0,x1,y1,c,**k:(lambda im,d,w,h:d.rectangle((x0*w,y0*h,x1*w,y1*h),fill=c,**k)); badge=lambda x,y,s:(lambda im,d,w,h:mark(im,(x*w,y*h),h*s))
    def mark(im,c,h):
        w=h*2.35; x,y=c; d=ImageDraw.Draw(im)
        for i in range(12):
            for j in range(2):
                if (i+j)%2==0: q=x-w*.30+i*w*.05; d.polygon([(q+h*.04,y-h*.42+j*h*.09),(q+w*.05+h*.04,y-h*.42+j*h*.09),(q+w*.05,y-h*.33+j*h*.09),(q,y-h*.33+j*h*.09)],fill=WH)
        d.rounded_rectangle((x-w*.48,y-h*.21,x+w*.48,y+h*.21),radius=h*.09,fill=(250,205,20)); txt(im,(x,y),'KNOCKHILL','xi',h*.33,(200,20,28),'mm',0,int(h*.02),(20,20,20)); txt(im,(x,y+h*.36),'Racing Circuit','ser',h*.20,WH,'mm')
    # the long board over race control: black, dealer group on the left, the makes on the right as plain words
    def rc(im,d,w,h):
        d.rounded_rectangle((w*.030,h*.26,w*.066,h*.74),h*.12,outline=WH,width=int(h*.07)); txt(im,(w*.075,h*.50),'John Clark Motor Group','sb',h*.33,WH); txt(im,(w*.455,h*.33),'RACE','round',h*.40,WH,'mm'); txt(im,(w*.455,h*.68),'CONTROL','round',h*.40,WH,'mm')
        for i,t in enumerate(('ALPINE','AUDI','BMW','CUPRA','DACIA')): txt(im,(w*(.64+i*.083),h*.33),t,'sb',h*.17,WH,'mm')
        for i,t in enumerate(('MINI','NISSAN','RENAULT','SEAT','ŠKODA','VW')): txt(im,(w*(.625+i*.068),h*.68),t,'sb',h*.17,WH,'mm')
    sign('racectl',(27,29,32),rc); sign('s_paddock',SL,T('PADDOCK','sb',.78)); sign('s_cafebar',SL,many(box(.03,.14,.97,.86,WH),T('CAFE & BAR','sb',.50,SL)))
    ser=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',100)
    def kin(im,d,w,h):
        f=ser.font_variant(size=int(h*.40)); d.text((w/2,h*.34),'KINNAIRDS',font=f,fill=WH,anchor='mm'); txt(im,(w/2,h*.76),'B I S T R O','m',h*.18,WH,'mm'); d.line((w*.05,h*.76,w*.32,h*.76),fill=WH,width=int(h*.02)); d.line((w*.68,h*.76,w*.95,h*.76),fill=WH,width=int(h*.02))
    sign('s_kinn',(58,64,74),kin); sign('s_k',SL,lambda im,d,w,h:(d.rectangle((w*.2,h*.2,w*.8,h*.8),outline=WH,width=int(w*.05)),d.text((w/2,h/2),'K',font=ser.font_variant(size=int(h*.42)),fill=WH,anchor='mm')))
    def ga(im,d,w,h):
        for y0,y1,c in((.12,.20,DK),(.24,.42,RED),(.46,.56,WH),(.60,.70,DK),(.76,.88,DK)): d.rectangle((0,y0*h,w,y1*h),fill=c)
        d.rectangle((w*.15,0,w*.85,h),fill=(246,246,244)); txt(im,(w/2,h*.34),'GARRY STAGG','bi',h*.24,RED,'mm'); txt(im,(w/2,h*.74),'COMMENTARY TOWER','bi',h*.15,(40,52,78),'mm')
    sign('s_garry',(246,246,244),ga)
    def kr(im,d,w,h): d.polygon([(w*.60,h*.98),(w*.74,h*.98),(w*.97,h*.42),(w*.90,h*.28),(w*.62,h*.10),(w*.86,h*.34),(w*.86,h*.46)],fill=RED); txt(im,(w*.40,h*.20),'KNOCKHILL','xi',h*.20,DK,'mm'); txt(im,(w*.41,h*.55),'KARTING','xi',h*.50,RED,'mm',.12)
    sign('s_kart',(246,246,246),kr); sign('s_kartred',(38,46,42),many(T('KNOCKHILL KARTING','b',.32,(206,40,38),y=.36),T('On a gas','ser',.36,(206,40,38),y=.76)))
    def ck(im,d,w,h):
        for i in range(8):
            for j in range(3): c=WH if (i+j)%2 else (20,20,22); sk=h*.18; x0,x1=i*w/8,(i+1)*w/8; y0,y1=j*h/3,(j+1)*h/3; o=lambda y:(1-y/h)*sk*2-sk; d.polygon([(x0+o(y0),y0),(x1+o(y0),y0),(x1+o(y1),y1),(x0+o(y1),y1)],fill=c)
        d.rectangle((0,0,w*.05,h),fill=RED); d.rectangle((w*.95,0,w,h),fill=RED); d.rectangle((w*.36,h*.18,w*.64,h*.76),fill=(20,20,22)),mark(im,(w/2,h*.45),h*.5)
    sign('s_checker',(20,20,22),ck); sign('s_social',(28,30,33),many(badge(.42,.5,.95),lambda im,d,w,h:[(d.rounded_rectangle((x*w-h*.27,h*.23,x*w+h*.27,h*.77),h*.1,fill=c),txt(im,(x*w,h*.5),t,'b',h*.4,WH,'mm')) for x,c,t in((.07,(200,30,60),'▶'),(.17,(190,60,140),'O'),(.86,(50,90,170),'f'),(.95,(40,150,220),'t'))]))
    sign('s_merch',DK,many(T('OFFICIAL','x',.30,y=.32),T('MERCHANDISE','x',.27,y=.70))); sign('s_scrut',(24,25,27),many(T('SCRUTINEERING','b',.20,y=.36),T('BAY','b',.24,y=.68))); sign('s_office',DK,T('CIRCUIT OFFICE','x',.50)); sign('s_media',(120,126,128),T('MEDIA CENTRE','x',.72))
    for n,t in(('s_toilets','TOILETS'),('s_ladies','LADIES'),('s_gents','GENTS'),('s_medic','MEDICAL CENTRE'),('s_recep','RECEPTION'),('s_helmet','HELMET STORE')): sign(n,(26,30,29),T(t,'x',.50 if n!='s_helmet' else .3))
    sign('s_time',(24,25,27),T('TIMEKEEPERS','b',.28)); sign('s_break',SL,many(T('BREAKFAST','sb',.32,y=.32),T('& LUNCH','sb',.32,y=.68))); sign('s_hot',SL,many(T('HOT & COLD FOOD','sb',.27,y=.32),T('SIT IN & TAKEAWAY','sb',.27,y=.68))); sign('s_lic',SL,many(T('LICENCED','sb',.32,y=.32),T('BAR','sb',.32,y=.68)))
    sign('s_noentry',(246,246,244),many(box(0,0,1,.05,RED),box(0,.95,1,1,RED),box(0,0,.05,1,RED),box(.95,0,1,1,RED),T('STRICTLY','x',.13,RED,y=.18),T('NO','x',.17,RED,y=.36),T('ENTRY','x',.17,RED,y=.54),T('AUTHORISED','b',.075,DK,y=.74),T('PERSONS ONLY','b',.075,DK,y=.84)))
    def gsg(im,d,w,h): [d.rectangle((x+i*h/4,j*h/4,x+(i+1)*h/4,(j+1)*h/4),fill=WH if (i+j)%2 else DK) for x in(0,w-h*1.5) for i in range(6) for j in range(4)]; txt(im,(w*.27,h*.5),'GSG','xi',h*.86,(240,130,20),'mm'); txt(im,(w*.37,h*.33),'MOTORCYCLE','x',h*.33,WH); txt(im,(w*.37,h*.70),'PERFORMANCE','x',h*.33,WH)
    sign('s_gsg',DK,gsg); sign('s_wheels',(244,244,244),many(T('wheels','xi',.42,RED,y=.30,x=.45),T('around','xi',.42,DK,y=.68,x=.52)));
    sign('s_way',(24,25,27),many(badge(.5,.20,.34),T('RACE CONTROL','b',.10,y=.50),T('PITLANE','b',.10,y=.68),T('CIRCUIT OFFICE','b',.10,y=.86))); sign('s_asm',(246,246,244),T('ASSEMBLY AREA','x',.52,RED))
    def wc(im,d,w,h):
        for x,s in((.2,0),(.5,1),(.8,2)): d.ellipse((x*w-h*.09,h*.10,x*w+h*.09,h*.28),fill=WH); d.polygon([(x*w-h*(.06 if s!=2 else .10),h*.32),(x*w+h*(.06 if s!=2 else .10),h*.32),(x*w+h*(.12 if s!=2 else .22),h*.66),(x*w-h*(.12 if s!=2 else .22),h*.66)],fill=WH); d.rectangle((x*w-h*.08,h*.64,x*w+h*.08,h*.90),fill=WH)
    sign('s_wc',(84,88,92),wc); sign('s_pad1',(248,248,246),many(T('Paddock','b',.20,DK,y=.16),T('1','x',.72,RED,y=.60)))
    # ---- boards round the track and at the entrance (Knockhill's photographs of 2024 to 2026; the welcome board, the way-in sign and the flags as they stood in 2022)
    def fade(im,st):
        w,h=im.size; x=np.linspace(0,1,w); c=np.stack([np.interp(x,[q[0] for q in st],[q[1][i] for q in st]) for i in range(3)],-1); im.paste(Image.fromarray(np.repeat(c[None],h,0).astype('u1')))
    def aiir(im,d,x,y,r): d.ellipse((x-r,y-r,x+r,y+r),outline=WH,width=int(r*.10)); d.rectangle((x-r*1.02,y-r*.30,x+r*1.02,y+r*.30),fill=im.getpixel((int(x),int(y-r*.6)))); txt(im,(x,y),'AIIR','sb',r*.86,WH,'mm')
    def fit(im,d,x,y,t,f,s,wmax,c=WH,an='mm'): L=d.textlength(t,font=ImageFont.truetype(pa.FT[f],int(s))); txt(im,(x,y),t,f,s*min(1,wmax/L),c,an)
    def aend(im,d,w,h):
        fade(im,[(0,(24,104,200)),(.22,(90,60,180)),(.45,(190,34,150)),(.68,(150,50,170)),(1,(20,110,205))]); [txt(im,(w*.05,h*y),t,'sb',h*.21,WH) for y,t in((.18,'Ship & Marine'),(.38,'Specialists.'),(.60,'Liquid Waste'),(.80,'Management.'))]; aiir(im,d,w*.46,h*.5,h*.40); fit(im,d,w*.80,h*.32,'01259 809885','sb',h*.30,w*.34); fit(im,d,w*.80,h*.68,'AIIR-ENVIRO.CO.UK','sb',h*.30,w*.36)
    sign('s_aiirend',(90,60,180),aend)
    def apur(im,d,w,h):
        fade(im,[(0,(38,36,130)),(.35,(70,30,120)),(.7,(150,24,112)),(1,(58,40,150))]); aiir(im,d,w*.19,h*.5,h*.34); [fit(im,d,w*.66,h*y,t,'sb',h*s,w*.58) for y,t,s in((.22,'Ship & Marine Specialists,',.12),(.37,'Liquid Waste Management.',.12),(.60,'01259 809885',.15),(.78,'AIIR-ENVIRO.CO.UK',.14))]
    sign('s_aiir',(70,30,120),apur)
    def jy(im,d,w,h):
        fit(im,d,w*.03,h*.5,'JOHN YOUNG','x',h*.62,w*.40,(30,32,40),'lm'); g=Image.new('L',(w,h),0); txt(g,(w*.65,h*.5),'SIGNS','x',h*.98,255,'mm'); o=Image.new('L',(w,h),0); txt(o,(w*.65,h*.5),'SIGNS','x',h*.98,255,'mm',0,int(h*.05),255); im.paste((40,30,24),(0,0),o); c=np.linspace(0,1,h)[:,None,None]*np.array([-30,-95,-30])+np.array([246,176,48]); im.paste(Image.fromarray(np.repeat(c,w,1).astype('u1')),(0,0),g)
        d.rounded_rectangle((w*.90,h*.10,w*.985,h*.90),h*.16,fill=(30,62,120)); d.ellipse((w*.925,h*.26,w*.960,h*.74),outline=WH,width=int(h*.09))
    sign('s_john',(240,240,238),jy)
    # before the hairpin a red board hangs that no picture shows clearly; the coffee roasters' board hung right below it, the same length, in Knockhill's photograph of the fence
    def caber(im,d,w,h):
        D=(48,50,54); O=(232,128,62); fit(im,d,w*.115,h*.52,'CABER','b',h*.80,w*.29,D,'lm'); fit(im,d,w*.445,h*.52,'COFFEE','b',h*.80,w*.31,O,'lm'); fit(im,d,w*.775,h*.52,'C','b',h*.80,w*.1,O,'lm'); fit(im,d,w*.848,h*.40,'O','b',h*.46,w*.1,O,'lm'); d.rectangle((w*.850,h*.68,w*.883,h*.74),fill=O)
        def knot(x,k):       # ribbon: a loop over two crossed legs
            t=max(2,int(h*.06)); r=h*.15; d.ellipse((x-r,h*.12,x+r,h*.12+2*r),outline=D,width=t); d.line([(x-r*.8,h*.36),(x+r*1.25,h*.86)],fill=D,width=t); d.line([(x+r*.8,h*.36),(x-r*1.25,h*.86)],fill=D,width=t); d.line([(x-r*1.25,h*.84),(x+r*1.25*k,h*.84)],fill=D,width=t)
        knot(w*.052,0.); knot(w*.945,1.)
    sign('s_caber',(238,236,230),caber)
    # exit of Clark's: only "...ENTS.COM" of the board there can be seen in the owner's video; this one hangs under the stand of the same corner in Knockhill's photographs of 2025/26
    def jys(im,d,w,h):
        q=np.random.default_rng(3); [d.polygon([(x,h),(x+w*q.uniform(.03,.10),h*q.uniform(-.2,.5)),(x+w*q.uniform(.05,.16),h)],fill=(int(q.uniform(206,232)),int(q.uniform(52,92)),28)) for x in q.uniform(-.05,1,26)*w]
        def ol(x,y,t,s,c,o,k,W_): L=d.textlength(t,font=ImageFont.truetype(pa.FT['x'],int(s))); s*=min(1,W_/L); txt(im,(x,y),t,'x',s,c,'lm',0,int(h*k),o)
        ol(w*.03,h*.52,'JOHN YOUNG',h*.62,(42,40,44),WH,.045,w*.32); ol(w*.375,h*.50,'SIGNS',h*.92,(248,176,44),(30,24,22),.06,w*.24); txt(im,(w*.635,h*.80),'.co.uk','b',h*.24,WH); ol(w*.72,h*.30,'Signage',h*.34,WH,(60,20,14),.02,w*.2); ol(w*.72,h*.70,'Sports Trophies',h*.34,WH,(60,20,14),.02,w*.26)
    sign('s_jys',(216,50,26),jys); sign('s_brk50',(244,245,244),many(box(0,0,1,1,(60,62,64),),box(.03,.03,.97,.97,(244,245,244)),T('50','x',.66,(20,20,22))))
    def welc(im,d,w,h):
        fit(im,d,w*.275,h*.20,'WELCOME TO','b',h*.13,w*.3); fit(im,d,w*.275,h*.45,"SCOTLAND'S NATIONAL",'x',h*.22,w*.49); fit(im,d,w*.275,h*.72,'MOTORSPORT CENTRE','x',h*.22,w*.49); mark(im,(w*.77,h*.48),h*.72)
    sign('s_welc',(20,21,24),welc)
    def main(im,d,w,h):
        mark(im,(w*.5,h*.16),h*.20); fit(im,d,w*.5,h*.37,'MAIN','x',h*.13,w*.8); fit(im,d,w*.5,h*.50,'ENTRANCE','x',h*.13,w*.86); fit(im,d,w*.5,h*.76,'4x4','x',h*.15,w*.8)
        for y,s in((.63,-1),(.90,1)): a=w*.5; y*=h; d.rectangle((a-w*.18,y-h*.014,a+w*.18,y+h*.014),fill=WH); d.polygon([(a+s*w*.28,y),(a+s*w*.14,y-h*.045),(a+s*w*.14,y+h*.045)],fill=WH)
    sign('s_main',(22,24,26),main)
    sign('s_mack',WH,many(box(.018,.055,.982,.945,(18,58,140)),lambda im,d,w,h:(fit(im,d,w*.5,h*.31,'MACKENZIE','b',h*.38,w*.88),fit(im,d,w*.5,h*.70,'DRIVE','b',h*.38,w*.88))))
    def uk(im,d,w,h):
        B=(1,33,105); R=(200,16,46); L=lambda a,b,c,t:d.line([(a[0]*w,a[1]*h),(b[0]*w,b[1]*h)],fill=c,width=int(t*h)); [L(a,b,WH,.20) for a,b in(((0,0),(1,1)),((1,0),(0,1)))]
        for a,b,o in(((0,0),(.5,.5),1),((1,1),(.5,.5),-1),((1,0),(.5,.5),-1),((0,1),(.5,.5),1)): v=.035*(1 if a[1]==0 else 1)*o*(1 if a[0]==a[1] else 1); d.line([(a[0]*w,(a[1]+v)*h),(b[0]*w,(b[1]+v)*h)],fill=R,width=int(.066*h))
        d.rectangle((0,h*.333,w,h*.667),fill=WH); d.rectangle((w*.5-h*.167,0,w*.5+h*.167,h),fill=WH); d.rectangle((0,h*.4,w,h*.6),fill=R); d.rectangle((w*.5-h*.1,0,w*.5+h*.1,h),fill=R)
    sign('f_uk',(1,33,105),uk,.15); sign('f_sal',(0,94,184),lambda im,d,w,h:[d.line([(0,y0*h),(w,y1*h)],fill=WH,width=int(h*.2)) for y0,y1 in((0,1),(1,0))],.15)
    def lion(im,d,w,h):
        R=(196,18,34); [d.rectangle((w*.5-w*e,h*.5-h*f,w*.5+w*e,h*.5+h*f),outline=R,width=int(h*.022)) for e,f in((.465,.43),(.44,.385))]; X=lambda P:[(w*(.5+(x-.5)*.62),h*(.09+y*.82)) for x,y in P]      # a lion standing up, facing the pole
        d.polygon(X([(.40,.10),(.50,.05),(.60,.12),(.64,.26),(.62,.42),(.66,.58),(.74,.70),(.70,.86),(.76,.94),(.60,.94),(.62,.80),(.56,.70),(.46,.72),(.40,.82),(.42,.94),(.28,.94),(.32,.80),(.36,.64),(.44,.52),(.40,.44),(.28,.50),(.18,.46),(.20,.40),(.30,.42),(.40,.34),(.28,.32),(.18,.24),(.22,.19),(.32,.25),(.42,.25),(.34,.20)]),fill=R); d.line(X([(.64,.60),(.80,.56),(.82,.38),(.74,.28),(.80,.16),(.90,.14)]),fill=R,width=int(h*.045),joint='curve')
    sign('f_lion',(252,205,20),lion,.15)
    N[...,:2]=N[...,:2]*.5+.5; return np.clip(A,0,1),np.clip(N,0,1),{k:[x,y+Y0,x+w,y+h+Y0] for k,(x,y,w,h) in CELL.items()}
if __name__=='__main__':
    import sys; A,N,_=page(); cv2.imwrite(sys.argv[1],(A[...,::-1]*255).astype('u1'))
